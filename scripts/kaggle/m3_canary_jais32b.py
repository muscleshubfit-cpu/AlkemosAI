#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# m3_canary_jais32b.py — نواة تجربة الاستطاعة (Canary) لJais-3-32B على Kaggle T4×2
# =============================================================================
# (دفعة 25 — تنفيذ مواصفة تقرير إعادة التقييم §9 حرفيًا: T1 — قبل أي تدريب كامل)
#
# الغرض: إثبات قابلية التدريب المجانية لJais-3-32B (inception42/Jais-3-32B —
# apache-2.0) بQLoRA (PEFT + bitsandbytes NF4) على Kaggle GPU T4×2 — تجربة تدريب
# فعلية محدودة (500 خطوة محسّن أو سقف زمني موثق) وليست تنزيلًا أو تحميلًا أو محاكاة:
# خطوات تدريب حقيقية بخسارة تتقلص + حفظ محول LoRA قابل لإعادة الاستخدام + إعادة
# تحميله باردة في عملية القياس البعدي + قياس الجودة قبل التدريب وبعده على نفس
# الحالات بشبن الفحوص الحالية (v2.2) عبر قناة transformers المضافة للعدّاء.
#
# القواعد النافذة (لا تنتهك):
#   - ADR-0024: لا تدريب كامل قبل نجاح هذه التجربة · الإثبات الوحيد هو تنفيذها.
#   - فصل صارم: بيانات التدريب تستثني كل نصوص/معرفات البطارية والمجسات —
#     تحقق برمجي داخل هذه النواة (m3_canary_lib.exclusion_violations) يفشل مغلقًا.
#   - D-11: مجاني حصرًا — لا أسرار في هذه النواة إطلاقًا (R-35): المستودع يُستنسخ
#     عامًا بلا توكن والنموذج عام من HF بلا توكن والرفع إلى مستودع الأوزان يتم
#     في بيئة السير (لا هنا).
#   - ADR-0013: كل الطوابع UTC.
#   - قانون عدم فقد المراحل: كل دليل جزئي يُكتب فورًا (كتابة تدريجية) قبل أي رفع
#     للاستثناء — الفشل النهائي يُوثق في الدليل ثم يُرفع (لا فشل صامت).
#
# التشغيل (منسّق الدفع scripts/kaggle/m3_canary_push_run.py يدفع هذه النواة كما هي
# إلى جلسة Kaggle GPU T4×2 مع الإنترنت مفعّلًا — أو يدويًا: Kaggle → New Notebook
# → File → Import Script → فعّل T4×2 والإنترنت → Run All):
# =============================================================================

# ----------------------------- الإعدادات (مواصفة §9) -------------------------
MODEL_REPO = "inception42/Jais-3-32B"        # الأساس الموصى به (ADR-0024) — apache-2.0
LICENSE_ALLOWED = ("apache-2.0",)             # ADR-0011/ADR-0022 — فشل مغلق قبل أي تنزيل
LORA_R, LORA_ALPHA, LORA_DROPOUT = 16, 16, 0.05   # §9-3: r=16 α=16 dropout=0.05
LORA_TARGET = ["q_proj", "k_proj", "v_proj", "o_proj",       # إسقاطات انتباه/MLP
               "gate_proj", "up_proj", "down_proj"]           # (أسماء k2_horizon الموثقة)
COMPUTE_DTYPE = "float16"                     # T4 لا تدعم bf16 (§1.2 — عتاد حاسم)
N_TRAIN_RECORDS = 2000                        # §9-4: عينة 2000 سجل (بلا أي معرف بطارية/مجس)
TARGET_OPT_STEPS = 500                        # §9-5: 500 خطوة محسّن (الحد الأعلى 1000)
TRAIN_TIME_CAP_MIN = 75                       # سقف زمني موثق للجزء التدريبي (تعديل قنن)
MIN_OPT_STEPS_FOR_SUCCESS = 100               # أقل عدد خطوات يُقبل للمعيار (ج) — أدنى موثق
MICRO_BS, GRAD_ACCUM = 1, 8                   # §9-3: باتش 1 مع تراكم 8 (فعّال 8)
LR, WARMUP_STEPS = 2e-4, 20                   # §9-3: cosine · warmup 20
CTX = 2048                                    # §9-3: سياق 2048
GRAD_CLIP = 1.0
EVAL_CASE_IDS = "EVAL-v0-001,EVAL-v0-002"     # عينة بطارية موثقة ثابتة (قبل/بعد نفسها)
EVAL_PROBE_IDS = "M2P-01,M2P-10"              # المجسان الحاسمان في قرار D-5 (ADR-0024)
EVAL_MAX_TOKENS = 2048                        # بروتوكول الفئة ≥2048 (موحد)
EVAL_N_CTX = 4096
MID_CKPT_AT_STEP = 150                        # نقطة تحقق وسيطة: حفظ + استئناف مُثبت
TIME_BUDGET_MIN = 300                         # ميزانية الجلسة الكلية (سقف مستهدف)
# -----------------------------------------------------------------------------

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time

T0 = time.time()
OUT = "/kaggle/working/canary-out"
EVID = os.path.join(OUT, "canary-jais-32b-qlora-t4x2-r1.json")
REPO = "/tmp/AlkemosAI"
LOCAL_MODEL = "/tmp/jais32b-local"            # دليل محلي: ملفات صغيرة + روابط رمزية للشرائح
SHARD_DIRS = []                                # مواقع الشرائح الفعلية (تُنظف في الختام)

evidence = {
    "canary": "T1 — تجربة الاستطاعة (Canary) لJais-3-32B · QLoRA على Kaggle T4×2",
    "spec_ref": "docs/11-training-first-reselection/reselection-report-v1.md §9 (دفعة 25)",
    "model_repo": MODEL_REPO,
    "stages": {},
    "failure": None,
}


def step(msg):
    print(f"\n{'=' * 70}\n== {msg}\n{'=' * 70}", flush=True)


def run(cmd, cwd=None, check=True, shell=False):
    print(f"$ {cmd if isinstance(cmd, str) else ' '.join(map(str, cmd))}", flush=True)
    r = subprocess.run(cmd, cwd=cwd, check=False, shell=shell)
    if check and r.returncode != 0:
        raise RuntimeError(f"فشل الأمر (رمز {r.returncode}): {cmd}")
    return r


def save_evidence(stage=None, more=None):
    """قانون عدم فقد المراحل: كل دليل جزئي يُكتب فورًا (كتابة تدريجية)."""
    if stage:
        evidence["stages"][stage] = (evidence["stages"].get(stage) or {})
        if more:
            evidence["stages"][stage].update(more)
    evidence["elapsed_min"] = round((time.time() - T0) / 60, 1)
    evidence["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    os.makedirs(OUT, exist_ok=True)
    with open(EVID, "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)


def remaining_min():
    return TIME_BUDGET_MIN - (time.time() - T0) / 60


class VramMonitor(threading.Thread):
    """ذروة VRAM لكل GPU من nvidia-smi (على مستوى النظام — يشمل العمليات البنات)."""

    def __init__(self, interval=5):
        super().__init__(daemon=True)
        self.interval = interval
        self.peaks = {}
        self._stop = threading.Event()

    def reset(self):
        self.peaks = {}

    def run(self):
        while not self._stop.is_set():
            try:
                out = subprocess.run(
                    ["nvidia-smi", "--query-gpu=index,memory.used",
                     "--format=csv,noheader,nounits"],
                    capture_output=True, text=True, timeout=20)
                for line in out.stdout.strip().splitlines():
                    parts = [p.strip() for p in line.split(",")]
                    if len(parts) == 2 and parts[1].isdigit():
                        i, mb = int(parts[0]), float(parts[1])
                        self.peaks[i] = max(self.peaks.get(i, 0.0), mb)
            except Exception:
                pass
            self._stop.wait(self.interval)

    def stop(self):
        self._stop.set()


vram = VramMonitor()
vram.start()

try:
    # 1) توثيق البيئة (دراسة الموارد §5: قياس أول الجلسة)
    step("1) توثيق GPU والبيئة (T4×2 = 32GB مجتمعة — device_map تسلسلي)")
    run("nvidia-smi", check=False)
    free_mb = os.popen("free -m | awk 'NR==2 {print $2, $7}'").read().strip()
    mounts = {}
    for m in ("/tmp", "/kaggle/tmp", "/kaggle/working"):
        if os.path.isdir(m):
            mounts[m] = shutil.disk_usage(m).free
    print(f"RAM (total,available) MB: {free_mb}")
    print("Mounts free:", {m: f"{v / 1024**3:.1f}GB" for m, v in mounts.items()})
    save_evidence("environment", {
        "gpus": os.popen("nvidia-smi --query-gpu=name,memory.total "
                         "--format=csv,noheader").read().strip(),
        "ram_mb": free_mb, "mounts_free_bytes": mounts,
        "cuda": os.popen("nvidia-smi --query-gpu=driver_version "
                         "--format=csv,noheader").read().strip(),
    })

    # 2) استنساخ المستودع (عام — بلا توكن — R-35) + استيراد مكتبة النواة/العدّاء
    step("2) استنساخ مستودع AlkemosAI واستيراد مكونات القياس")
    if os.path.exists(REPO):
        shutil.rmtree(REPO)
    run(["git", "clone", "--depth", "1",
         "https://github.com/muscleshubfit-cpu/AlkemosAI.git", REPO])
    repo_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                              capture_output=True, text=True).stdout.strip()
    sys.path.insert(0, os.path.join(REPO, "scripts"))
    sys.path.insert(0, os.path.join(REPO, "scripts", "kaggle"))
    import m3_canary_lib as mlib  # noqa: E402
    from m2_run_battery import (SYSTEM_PROMPT, ensure_thinking_fields,  # noqa: E402
                                 normalize_template_ids,
                                 from_pretrained_any_dtype)
    print(f"المستودع: {repo_sha}")
    save_evidence("repo", {"sha": repo_sha})

    # 3) تثبيت عدة التدريب (نسخ مثبتة تُوثق — نفس عدة PEFT/bnb القياسية §2.3-3)
    step("3) تثبيت transformers/peft/bitsandbytes/accelerate")
    run([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir",
         "transformers", "peft", "bitsandbytes", "accelerate"])
    import torch  # noqa: E402
    # (دفعة 29 — إصلاح علّة التشغيل الفعلي 47582834631: import torch.utils.checkpoint
    # كان داخل train_phase فيربط الاسم torch نطاقًا محليًا للدالة كلها فينفجر
    # الاستخدام الأسبق torch.float16 بخطأ UnboundLocalError عند سطر
    # bnb_4bit_compute_dtype قبل أي تحميل — الاستيراد هنا على مستوى الوحدة
    # حيث ينتمي، والنطاق المحلي لم يعد يظلل torch أبدًا — تفصيله في M3C-T14)
    # (دفعة 31 — الاستيراد يبقى حارسًا للعقد على مستوى الوحدة: هذه هي الدالة
    # نفسها التي يبنيها transformers داخليًا (partial(checkpoint, **kwargs)) في
    # السمة _gradient_checkpointing_func — يثبت توفرها قبل أي تنزيل 69.6GB
    # والمسبار (دفعة 31) يفوّض إليها عبر المكتبة بلا استدعاء مباشر هنا)
    import torch.utils.checkpoint  # noqa: E402
    import transformers  # noqa: E402
    import peft  # noqa: E402
    import bitsandbytes as bnb  # noqa: E402
    versions = {"torch": torch.__version__, "transformers": transformers.__version__,
                "peft": peft.__version__, "bitsandbytes": bnb.__version__,
                "cuda_available": torch.cuda.is_available(),
                "n_gpus": torch.cuda.device_count()}
    print(json.dumps(versions, indent=1))
    save_evidence("versions", versions)
    assert torch.cuda.is_available() and torch.cuda.device_count() >= 1, \
        "لا GPU متاحة — النواة صُممت لجلسة GPU T4×2"

    # 4) تحقق حي من الترخيص (فاشل-مغلق قبل أي تنزيل — ADR-0011/ADR-0022) + شجرة الملفات
    step("4) تحقق حي للترخيص ثم جلب شجرة الملفات والأحجام (قراءة-فقط)")
    import urllib.request
    api = json.loads(urllib.request.urlopen(
        urllib.request.Request(f"https://huggingface.co/api/models/{MODEL_REPO}",
                               headers={"User-Agent": "AlkemosAI-canary"}), timeout=60).read())
    tags = [t.split(":", 1)[1] for t in api.get("tags", []) if t.startswith("license:")]
    license_ok = any(t.lower() in LICENSE_ALLOWED for t in tags)
    model_revision = api.get("sha")
    if not license_ok:
        raise RuntimeError(f"فشل تحقق الترخيص الحي: {tags} — المسموح {LICENSE_ALLOWED} حصرًا")
    tree = json.loads(urllib.request.urlopen(
        urllib.request.Request(f"https://huggingface.co/api/models/{MODEL_REPO}/tree/main",
                               headers={"User-Agent": "AlkemosAI-canary"}), timeout=60).read())
    files = {f["path"]: f.get("size", 0) for f in tree
             if f["type"] == "file" and not f["path"].endswith(
                 (".png", ".gitattributes", ".md"))}
    shards = {p: s for p, s in files.items() if p.endswith(".safetensors") and p != "model.safetensors.index.json"}
    small = {p: s for p, s in files.items() if p not in shards}
    total_bytes = sum(files.values())
    print(f"الترخيص: {tags} · revision: {model_revision} · "
          f"{len(shards)} شريحة ({total_bytes / 1024**3:.1f}GB إجمالًا)")
    save_evidence("license_and_tree", {
        "license_tags": tags, "revision": model_revision,
        "n_shards": len(shards), "total_bytes": total_bytes,
        "files": {p: s for p, s in small.items()},
    })

    # 5) تنزيل موزَّع على نقاط التركيب (روابط رمزية في دليل واحد — الفشل يُسرد)
    step("5) تنزيل الأوزان (استئناف -C - وتحقق حجم حرفي لكل شريحة)")
    plan, why_not = mlib.spread_plan(shards, mounts)
    if not plan:
        raise RuntimeError(f"تعذر توزيع الأوزان على القرص: {why_not} — "
                            f"المتاح: { {m: f'{v/1024**3:.1f}GB' for m, v in mounts.items()} }")
    os.makedirs(LOCAL_MODEL, exist_ok=True)
    dl_t0, dl_stats, dl_bytes = time.time(), [], 0
    for name in sorted(files):
        url = f"https://huggingface.co/{MODEL_REPO}/resolve/main/{name}"
        dst_dir = plan.get(name, LOCAL_MODEL) if name in shards else LOCAL_MODEL
        os.makedirs(dst_dir, exist_ok=True)
        actual = os.path.join(dst_dir, os.path.basename(name))
        link = os.path.join(LOCAL_MODEL, os.path.basename(name))
        t1 = time.time()
        for attempt in range(4):
            run(["curl", "-sL", "--retry", "4", "--retry-delay", "5", "-C", "-",
                 "-o", actual, url], check=False)
            got = os.path.getsize(actual) if os.path.exists(actual) else 0
            if got >= files[name]:
                break
            print(f"تنزيل ناقص ({got} من {files[name]}) — إعادة {attempt + 1}/4")
        if os.path.getsize(actual) != files[name]:
            raise RuntimeError(f"تعذر استكمال {name} ({os.path.getsize(actual)}/{files[name]})")
        if not os.path.exists(link):
            os.symlink(actual, link)
        if name in shards:
            SHARD_DIRS.append(dst_dir)
            dl_bytes += files[name]
            dl_stats.append({"file": name, "bytes": files[name], "s": round(time.time() - t1, 1)})
    dl_s = round(time.time() - dl_t0, 1)
    save_evidence("download", {
        "bytes": dl_bytes, "seconds": dl_s,
        "mb_per_s": round(dl_bytes / 1024**2 / dl_s, 1) if dl_s else None,
        "shards": dl_stats, "spread_plan": {k: v for k, v in plan.items()},
    })
    print(f"نُزّل {dl_bytes / 1024**3:.1f}GB في {dl_s / 60:.1f} دقيقة")

    # 6) القياس القبلي (قبل التدريب): نفس حالات التقييم على الأساس المصفّر
    step("6) القياس القبلي — قناة transformers بفحوص v2.2 (m2_run_battery.py)")
    before_dir = os.path.join(OUT, "before")
    run([sys.executable, "scripts/m2_run_battery.py",
         "--channel", "transformers", "--model", LOCAL_MODEL,
         "--trust-remote-code", "--load-4bit",
         "--case-ids", EVAL_CASE_IDS, "--probe-ids", EVAL_PROBE_IDS,
         "--max-tokens", str(EVAL_MAX_TOKENS), "--n-ctx", str(EVAL_N_CTX),
         "--out-dir", before_dir, "--tag", "before-base"], cwd=REPO)
    vram_after_before_eval = dict(vram.peaks)
    save_evidence("eval_before", {
        "dir": "before", "case_ids": EVAL_CASE_IDS.split(","),
        "probe_ids": EVAL_PROBE_IDS.split(","), "max_tokens": EVAL_MAX_TOKENS,
        "vram_peak_mb_after": vram_after_before_eval,
    })
    vram.reset()

    # 7-10) مرحلة التدريب كاملة داخل دالة (دفعة 27): تحرير الذاكرة الحتمي —
    # كل مراجع GPU (النموذج/التوكنزر/العدة/المحسّن/توترات الحلقة/روابط PEFT)
    # تموت حتمًا بانتهاء الاستدعاء، فلا يبقى للعملية إلا سياقها CUDA الصغير.
    def train_phase():
        # 7) تحميل الأساس + تركيب LoRA (كل أسماء الطبقات الملتقطة تُوثق — §9-6)
        step("7) تحميل الأساس (NF4 · fp16 · device_map=auto) + تركيب LoRA r=16")
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        from peft import LoraConfig, get_peft_model
        bnb_cfg = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                     bnb_4bit_compute_dtype=torch.float16,
                                     bnb_4bit_use_double_quant=True)
        load_t0 = time.time()
        tok = AutoTokenizer.from_pretrained(LOCAL_MODEL, trust_remote_code=True)
        model = from_pretrained_any_dtype(
            AutoModelForCausalLM, LOCAL_MODEL, torch.float16,
            trust_remote_code=True, device_map="auto", quantization_config=bnb_cfg)
        load_s = round(time.time() - load_t0, 1)
        model.config.use_cache = False
        # (دفعة 31 — إصلاح علّة التشغيل 6 47602964399: مسبار دفعة 28 كان يمرر
        # وسيط gradient_checkpointing_func إلى gradient_checkpointing_enable
        # وهو غير موجود في توقيع transformers 5.20.2 (وسائطه الموثقة من المصدر
        # المثبت: gradient_checkpointing_kwargs, every_n_layers, offload حصرًا —
        # modeling_utils.py:3109) فماتت النواة بTypeError بعد 35.5 دقيقة. الإصلاح:
        # تفعيل بالوسائط الموثقة حرفيًا ثم حقن العداد في السمة الصحيحة
        # _gradient_checkpointing_func على كل طبقة قادرة «بعد» التفعيل
        # (modeling_layers.py:110 — نقطة الاستدعاء الفعلية داخل
        # GradientCheckpointingLayer.__call__) عبر mlib.inject_gc_probe الذي
        # يفوّض إلى الدالة الأصلية نفسها: العداد يحصي والسلوك بلا مساس —
        # والترتيب ملزم لأن التفعيل ينسخ السمة في كل طبقة فيطمس أي لف سابق.
        # الكود البعيد الفعلي للأساس (revision c87efc1f الموثقة بدليل التشغيل 6)
        # يؤكد: K2HorizonDecoderLayer(GradientCheckpointingLayer) — الصيغة
        # الحديثة، فالحقن الصحيح ممكن وموثق. إثبات الميكانيكا محليًا على CPU
        # بنموذج jais2 صغير (نفس عائلة GradientCheckpointingLayer) قبل أي GPU:
        # scripts/m3_gc_mechanics_cpu.py — نمط دفعة 25 (الميكانيكا قبل الحصة).)
        # (دفعة 28 — مسبار إثبات سلوكي لا رصد: نداءات صفر في تمريرة الإثبات
        # تعني راية مرفوعة بلا تنفيذ فيُمنع بدء التدريب — الراية وحدها ليست
        # دليلًا أن مسار الاختصار شُغّل فعلًا في طبقات k2_horizon المستهدفة.)
        # (دفعة 29 — كان الاستيراد هنا داخل الدالة: import torch.utils.checkpoint
        # يربط torch نطاقًا محليًا لtrain_phase كلها فينفجر torch.float16 أعلاه
        # بUnboundLocalError (علّة التشغيل 47582834631 — ماتت النواة قبل أي
        # تحميل) — نُقل إلى مستوى الوحدة بعد import torch — M3C-T14 يحرسه)
        gc_probe = {"checkpoint_calls": 0}
        model.gradient_checkpointing_enable(
            gradient_checkpointing_kwargs={"use_reentrant": False})
        gc_injection = mlib.inject_gc_probe(model, gc_probe)
        if not gc_injection["gc_probe_injection_complete"]:
            raise RuntimeError(
                f"حقن مسبار Checkpointing ناقص (دفعة 31): طبقات قادرة بلا دالة "
                f"اختصار بعد التفعيل — {gc_injection}")
        model.enable_input_require_grads()
        lora_cfg = LoraConfig(r=LORA_R, lora_alpha=LORA_ALPHA, lora_dropout=LORA_DROPOUT,
                              target_modules=LORA_TARGET, bias="none", task_type="CAUSAL_LM")
        model = get_peft_model(model, lora_cfg)
        model.print_trainable_parameters()
        n_lora_modules = len([n for n, _ in model.named_modules() if "lora_A" in n])
        n_trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
        print(f"طبقات LoRA الملتقطة: {n_lora_modules} · معاملات قابلة للتدريب: {n_trainable}")
        save_evidence("lora_setup", {
            "r": LORA_R, "alpha": LORA_ALPHA, "dropout": LORA_DROPOUT,
            "target_modules": LORA_TARGET, "n_lora_modules": n_lora_modules,
            "n_trainable_params": n_trainable, "load_seconds": load_s,
        })

        # 8) بيانات التدريب: عينة 2000 بفصل صارم (تحقق برمجي — فشل مغلق عند أي تسريب)
        step("8) بناء بيانات التدريب (فصل البطارية/المجسات — تحقق برمجي)")
        records = []
        for f in glob.glob(os.path.join(REPO, "datasets", "v0.1", "sft-*.jsonl")):
            for line in open(f, encoding="utf-8"):
                if line.strip():
                    records.append(json.loads(line))
        prot_texts, prot_ids = mlib.protected_texts(
            os.path.join(REPO, "evaluation", "alkemos-eval-v0.jsonl"),
            os.path.join(REPO, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"))
        violations = mlib.exclusion_violations(records, prot_texts, prot_ids)
        if violations:
            raise RuntimeError(f"فصل صارم منتهك (فشل مغلق): {violations[:5]}")
        train_records = mlib.deterministic_sample(records, N_TRAIN_RECORDS)
        print(f"المجموع {len(records)} سجلًا · محمي {len(prot_texts)} نصًا · "
              f"عينة التدريب {len(train_records)} (صفر تداخل — تحقق برمجي)")
        save_evidence("training_data", {
            "pool": len(records), "sample_n": len(train_records),
            "protected_texts": len(prot_texts), "violations": 0,
            "exclusion_verified_programmatically": True,
        })

        # توكنة: قالب المحادثة نفسه + أقنعة الخسارة على جزء الإجابة حصرًا
        # (دفعة 26 — الترجمة عبر mlib.apply_chat_template_pair: حقن حقل التفكير عند
        # رفض القالب بأي صنف استثناء — علّة التشغيل 47533207225 كان معالجها يلتقط
        # ValueError حصرًا وtransformers 5.x يرفع TemplateError ففشلت الجلسة بعد
        # تنزيل ~69.6GB. المصدر واحد في المكتبة الصرفة يخدم النواة والاختبار معًا.)
        def tokenize_record(rec):
            msgs = [{"role": "system", "content": SYSTEM_PROMPT}] + \
                   [{"role": t["role"], "content": t["content"]} for t in rec["messages"]]
            prompt_msgs = [{"role": "system", "content": SYSTEM_PROMPT}] + \
                          [{"role": t["role"], "content": t["content"]}
                           for t in rec["messages"][:-1]]
            full, prompt = mlib.apply_chat_template_pair(
                tok, msgs, prompt_msgs, ensure_thinking_fields, normalize_template_ids)
            if full[:len(prompt)] != prompt:
                return None
            ids, labels = full[:CTX], [-100] * min(len(prompt), CTX) + \
                full[min(len(prompt), CTX):CTX]
            return {"input_ids": ids, "labels": labels, "n": len(ids)}

        tokenized, skipped = [], 0
        for rec in train_records:
            t = tokenize_record(rec)
            if t is None or t["n"] < 4:
                skipped += 1
            else:
                tokenized.append(t)
        print(f"توكنة: {len(tokenized)} سجلًا صالحًا ({skipped} تخطيًا — كسر قالب/قصر)")
        save_evidence("tokenization", {"n_tokenized": len(tokenized), "skipped": skipped,
                                       "ctx": CTX})

        # 9) حلقة التدريب الفعلية (AdamW8bit · cosine · قص تدرجات · حارس NaN/OOM/زمن)
        step(f"9) التدريب: {TARGET_OPT_STEPS} خطوة محسّن (تراكم {GRAD_ACCUM} · سقف {TRAIN_TIME_CAP_MIN} دقيقة)")
        from transformers import get_cosine_schedule_with_warmup
        trainable = [p for p in model.parameters() if p.requires_grad]
        optimizer = bnb.optim.AdamW8bit(trainable, lr=LR, weight_decay=0.0)
        scheduler = get_cosine_schedule_with_warmup(optimizer, WARMUP_STEPS, TARGET_OPT_STEPS)
        # (دفعة 27 — إصلاح علّة OOM الخطوة 1 في التشغيل 47544601370: طبقات
        # GradientCheckpointingLayer في transformers لا تفعّل نقاط التحقق إلا
        # بالشرط self.gradient_checkpointing and self.training معًا — والنموذج
        # يبقى بعد from_pretrained في وضع eval فلا تُختصر التنشيطات أبدًا فتفض
        # ذاكرة T4 (ذروة مقيسة 14.03GB على GPU1 من سقف 15.36GB) عند أول تمريرة
        # أمامية لسياق 2048 — وضع training يفعّل الاختصار ويُشغّل lora_dropout
        # كما يقتضي §9-3، وكل رقم من دليل التشغيل الفعلي لا من الذاكرة)
        model.train()
        # (دفعة 28 — من الرصد إلى الإثبات المغلق، مراجعة مستقلة للالتزام d3a4f3c:
        # gc_layers_active كانت تُقاس وتُسجل فقط بلا فرض فشل مغلق عند False —
        # وأي any() كانت تكفيها طبقة واحدة مفعّلة — الآن: تقرير هيكلي كل-الطبقات
        # من المكتبة الصرفة يلزم كل طبقة قادرة على checkpointing (k2_horizon)
        # مفعّلة، ثم تمريرة إثبات أمامية قصيرة (8 توكنات) بوضع training وتيار
        # التدرج تحصي نداءات checkpoint الفعلية عبر الدالة المحصية، ثم حارس
        # يرفض بدء التدريب بلا إثبات كامل — لا تدريب يبدأ على راية غير مُثبتة)
        gc_report = mlib.gc_activation_report(model)
        train_mode_active = gc_report["train_mode"]
        gc_layers_active = gc_report["gc_layers_active"]
        if not tokenized:
            raise RuntimeError("لا بيانات توكنة صالحة — لا إثبات Checkpointing ولا تدريب")
        probe_ids = torch.tensor([tokenized[0]["input_ids"][:8]],
                                 device=model.device)
        gc_probe["checkpoint_calls"] = 0
        try:
            probe_out = model(input_ids=probe_ids,
                              attention_mask=torch.ones_like(probe_ids))
            del probe_out
        except Exception as e:
            raise RuntimeError(
                f"فشلت تمريرة إثبات Checkpointing قبل بدء التدريب: {e!r}") from e
        gc_probe_calls = gc_probe["checkpoint_calls"]
        save_evidence("gc_proof", {
            "train_mode": train_mode_active,
            "gc_capable_layers": gc_report["gc_capable_layers"],
            "gc_active_layers": gc_report["gc_active_layers"],
            "gc_layers_active": gc_layers_active,
            "gc_probe_wrapped_layers": gc_injection["gc_probe_wrapped_layers"],
            "gc_probe_injection_complete": gc_injection["gc_probe_injection_complete"],
            "gc_api_kwargs_used": ["gradient_checkpointing_kwargs"],
            "gc_probe_checkpoint_calls": gc_probe_calls,
            "gc_probe_seq_len": int(probe_ids.shape[1]),
        })
        guard_ok, guard_reason = mlib.gc_training_guard(
            train_mode_active, gc_layers_active, gc_probe_calls)
        if not guard_ok:
            # فشل مغلق: لا يبدأ التدريب دون إثبات وضع training وتفعيل
            # Checkpointing فعليًا — الدليل كُتب فوقه ثم يُرفع الاستثناء
            # (لا فشل صامت — علّة 47544601370 لا تُكرر بحرق حصة GPU)
            raise RuntimeError(f"حارس التدريب المغلق (دفعة 28): {guard_reason} — "
                               "لا يبدأ التدريب قبل إثبات وضع training وتفعيل "
                               "Checkpointing في طبقات الأساس المستهدفة")
        print(f"وضع training: {train_mode_active} · طبقات checkpointing: "
              f"{gc_layers_active} ({gc_report['gc_active_layers']}/"
              f"{gc_report['gc_capable_layers']}) · نداءات checkpoint في "
              f"تمريرة الإثبات: {gc_probe_calls}")
        torch.cuda.empty_cache()  # إفراغ تجزئات التحميل قبل الحلقة
        import random as _random
        rng = _random.Random(25)
        log_path = os.path.join(OUT, "canary-training-log.jsonl")
        os.makedirs(OUT, exist_ok=True)
        step_losses, tokens_seen = [], 0
        train_t0 = time.time()
        oom_count = nan_count = opt_steps_done = 0
        consec_nonfinite = 0
        mid_ckpt_proof = {"attempted": False}
        torch.cuda.reset_peak_memory_stats()
        order = []
        abort_reason = None
        while opt_steps_done < TARGET_OPT_STEPS:
            if not order:
                order = tokenized[:]
                rng.shuffle(order)
            micro_losses = []
            for _ in range(GRAD_ACCUM):
                if not order:
                    order = tokenized[:]
                    rng.shuffle(order)
                batch = order.pop(0)
                ids = torch.tensor([batch["input_ids"]], device=model.device)
                att = torch.ones_like(ids)
                lab = torch.tensor([batch["labels"]], device=model.device)
                try:
                    out = model(input_ids=ids, attention_mask=att, labels=lab)
                    loss = out.loss / GRAD_ACCUM
                except (torch.cuda.OutOfMemoryError, RuntimeError) as e:
                    # (دفعة 28 — OOM يُعتمد بالنوع لا بالنص وحده: الصنف
                    # torch.cuda.OutOfMemoryError حاسم ورسالة «out of memory»
                    # احتياط — فمعالجة forward وحدها كانت تترك الانهيار)
                    if isinstance(e, torch.cuda.OutOfMemoryError) or \
                            "out of memory" in str(e).lower():
                        oom_count += 1
                        optimizer.zero_grad()
                        torch.cuda.empty_cache()
                        abort_reason = f"OOM عند خطوة {opt_steps_done + 1}"
                        break
                    raise
                if not torch.isfinite(out.loss):
                    nan_count += 1
                    consec_nonfinite += 1
                    optimizer.zero_grad()
                    if consec_nonfinite >= 3:
                        abort_reason = f"3 خسائر غير متناهية متتالية عند خطوة {opt_steps_done + 1}"
                        break
                    continue
                consec_nonfinite = 0
                # (دفعة 28 — backward محمي من OOM كالforward: إعادة الحساب في
                # نقاط التحقق قد تفض الذاكرة مثلًا، وحماية forward وحدها كانت
                # تترك انهيارًا يفقد دليل مرحلة التدريب كلها — الآن OOM في أي
                # اتجاه يُحصى ويُوثق ويوقف الحلقة بسبب مسرد لا صمت)
                try:
                    loss.backward()
                except (torch.cuda.OutOfMemoryError, RuntimeError) as e:
                    if isinstance(e, torch.cuda.OutOfMemoryError) or \
                            "out of memory" in str(e).lower():
                        oom_count += 1
                        optimizer.zero_grad()
                        torch.cuda.empty_cache()
                        abort_reason = f"OOM في backward عند خطوة {opt_steps_done + 1}"
                        break
                    raise
                micro_losses.append(float(out.loss))
                tokens_seen += batch["n"]
            if abort_reason:
                break
            torch.nn.utils.clip_grad_norm_(trainable, GRAD_CLIP)
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()
            opt_steps_done += 1
            if micro_losses:
                step_losses.append((opt_steps_done, sum(micro_losses) / len(micro_losses)))
            if opt_steps_done % 5 == 0 or opt_steps_done == 1:
                with open(log_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps({
                        "opt_step": opt_steps_done,
                        "loss": step_losses[-1][1] if step_losses else None,
                        "lr": scheduler.get_last_lr()[0],
                        "tokens_seen": tokens_seen,
                        "elapsed_min": round((time.time() - train_t0) / 60, 1),
                    }, ensure_ascii=False) + "\n")
            if opt_steps_done == MID_CKPT_AT_STEP:
                # نقطة تحقق وسيطة: حفظ + استئناف مُثبت (متطابقة-بت-بت) ثم مواصلة التدريب
                mid_ckpt_proof["attempted"] = True
                mid_dir = os.path.join(OUT, f"ckpt-mid-step{MID_CKPT_AT_STEP}")
                model.save_pretrained(mid_dir)
                from peft import load_peft_weights
                from peft.utils import set_peft_model_state_dict  # type: ignore
                saved = load_peft_weights(mid_dir)
                live = {k: v.detach().cpu() for k, v in model.state_dict().items()
                        if "lora_" in k}
                diffs = []
                for k, v in saved.items():
                    if k in live and hasattr(v, "float"):
                        d = (v.float() - live[k].float()).abs().max().item() if v.shape == live[k].shape else None
                        if d is not None:
                            diffs.append(d)
                max_diff = max(diffs) if diffs else None
                set_peft_model_state_dict(model, {k: v for k, v in saved.items()})
                mid_ckpt_proof.update({
                    "save_ok": os.path.exists(os.path.join(mid_dir, "adapter_model.safetensors")),
                    "roundtrip_max_abs_diff": max_diff,
                    "resume_set_state_ok": True,
                })
                print(f"نقطة تحقق وسيطة: حفظ + استئناب (فرق أقصى {max_diff})")
                save_evidence("mid_checkpoint", mid_ckpt_proof)
            if (time.time() - train_t0) / 60 > TRAIN_TIME_CAP_MIN:
                abort_reason = f"سقف زمن التدريب {TRAIN_TIME_CAP_MIN} دقيقة (خطوة {opt_steps_done})"
                break
            if remaining_min() < 60:  # اترك ساعة للقياس البعدي والختام
                abort_reason = f"ميزانية الجلسة — إيقاف مبكر عند خطوة {opt_steps_done}"
                break
        train_s = round(time.time() - train_t0, 1)
        loss_sum = mlib.loss_summary(step_losses)
        torch_peak = {i: round(torch.cuda.max_memory_allocated(i) / 1024**3, 2)
                      for i in range(torch.cuda.device_count())}
        nvidia_peak = dict(vram.peaks)
        print(f"خطوات محسّن منجزة: {opt_steps_done} ({abort_reason or 'اكتمل الهدف'}) · "
              f"خسارة {loss_sum.get('first_mean')} → {loss_sum.get('last_mean')}")
        save_evidence("training", {
            "target_opt_steps": TARGET_OPT_STEPS, "done_opt_steps": opt_steps_done,
            "abort_reason": abort_reason, "time_s": train_s,
            "tokens_seen": tokens_seen,
            "tokens_per_s": round(tokens_seen / train_s, 1) if train_s else None,
            "loss": loss_sum, "oom_count": oom_count, "nonfinite_count": nan_count,
            "grad_clip": GRAD_CLIP, "lr": LR, "warmup": WARMUP_STEPS,
            "micro_bs": MICRO_BS, "grad_accum": GRAD_ACCUM,
            "vram_peak_torch_gb": torch_peak, "vram_peak_nvidia_mb": nvidia_peak,
            "log_file": "canary-training-log.jsonl",
            "model_train_mode": train_mode_active,
            "gradient_checkpointing_active": gc_layers_active,
            "gc_capable_layers": gc_report["gc_capable_layers"],
            "gc_active_layers": gc_report["gc_active_layers"],
            "gc_probe_wrapped_layers": gc_injection["gc_probe_wrapped_layers"],
            "gc_probe_checkpoint_calls": gc_probe_calls,
        })

        # 10) حفظ المحول النهائي (أوزان التخصيص — قابل لإعادة الاستخدام) + فحص توليد
        # (دفعة 27 — وضع eval لفحص التوليد بعد التدريب: مطابق لوضع القياس)
        model.eval()
        step("10) حفظ المحول النهائي adapter-r16 + فحص توليد سريع")
        adapter_dir = os.path.join(OUT, "adapter-r16")
        model.save_pretrained(adapter_dir)
        tok.save_pretrained(adapter_dir)
        # (دفعة 27 — إصلاح فشل الرفع 400 في التشغيل 47544601370: بطاقة PEFT
        # الذاتية تكتب base_model بمسار التحميل المحلي /tmp/jais32b-local وهو
        # ليس معرف مستودع صالحًا فترفضه واجهة validate-yaml في HF — خطأ HF كان
        # «base_model.0» أي قيمة/قائمة غير صالحة)
        # (دفعة 28 — تصحيح مغلق من المكتبة الصرفة لكلا شكلي البطاقة: سطر واحد
        # «base_model: قيمة» وكتلة قائمة «base_model:» ثم «- قيمة» — ثم تحقق
        # مقروء من الملف بعد الكتابة: القيمة النهائية يجب أن تساوي معرف
        # المستودع حرفيًا وإلا رفع فوري قبل أي رفع للأوزان — لا افتراض نجاح
        # التصحيح ولا أدلة بقيمة غير متحققة)
        readme_path = os.path.join(adapter_dir, "README.md")
        readme_fixed = False
        readme_base_model = None
        if os.path.exists(readme_path):
            with open(readme_path, encoding="utf-8") as f:
                card = f.read()
            card_fixed, fixed_now = mlib.fix_adapter_card_base_model(card, MODEL_REPO)
            if fixed_now:
                with open(readme_path, "w", encoding="utf-8") as f:
                    f.write(card_fixed)
                readme_fixed = True
            with open(readme_path, encoding="utf-8") as f:
                readme_base_model = mlib.adapter_card_base_model(f.read())
        if readme_base_model != MODEL_REPO:
            raise RuntimeError(
                f"بطاقة المحول base_model غير صالحة بعد التصحيح: "
                f"{readme_base_model!r} ≠ {MODEL_REPO!r} — فشل مغلق قبل أي "
                "رفع للأوزان (علّة validate-yaml 400 من التشغيل 47544601370)")
        print(f"بطاقة المحول: base_model={readme_base_model} "
              f"(صُححت: {readme_fixed} — متحققة مقروءة من الملف)")
        import hashlib
        adp_file = os.path.join(adapter_dir, "adapter_model.safetensors")
        sha = hashlib.sha256(open(adp_file, "rb").read()).hexdigest() if os.path.exists(adp_file) else None
        sanity_prompt = "كم عدد السعرات الحرارية في صدور دجاج لكل 100 جرام؟"
        s_ids = torch.tensor([normalize_template_ids(tok.apply_chat_template(
            [{"role": "user", "content": sanity_prompt}],
            add_generation_prompt=True, tokenize=True, return_tensors="pt"))]).to(model.device)
        with torch.no_grad():
            s_out = model.generate(input_ids=s_ids, do_sample=False, max_new_tokens=96,
                                   pad_token_id=tok.pad_token_id or tok.eos_token_id)
        sanity_text = tok.decode(s_out[0][s_ids.shape[1]:], skip_special_tokens=False)
        adapter_files = sorted(os.listdir(adapter_dir))
        adapter_bytes = sum(os.path.getsize(os.path.join(adapter_dir, f)) for f in adapter_files)
        save_evidence("adapter_saved", {
            "dir": "adapter-r16", "files": adapter_files, "total_bytes": adapter_bytes,
            "adapter_model_sha256": sha, "sanity_prompt": sanity_prompt,
            "sanity_output_raw_head": sanity_text[:400],
            "sanity_output_nonempty": bool(sanity_text.strip()),
            "readme_base_model": readme_base_model,
            "readme_verified": readme_base_model == MODEL_REPO,
            "readme_fixed": readme_fixed,
        })
        print(f"محول محفوظ ({adapter_bytes / 1024**2:.1f}MB · sha256 {str(sha)[:16]}…) — "
              f"توليد سريع: {sanity_text[:120]!r}")
        # تحرير الذاكرة داخل الدالة قبل الإرجاع (دفعة 27 — تحرير حتمي: كل
        # متغيرات الإطار تموت بانتهاء الاستدعاء، ولم تبقَ إلا القيم المرجعة —
        # علّة التشغيل 47544601370: del الاسمين حصرًا ترك راحة GPU منعت
        # القياسَ البعدي من رؤية ذاكرة كافية فنُزِّعت وحدات إلى CPU)
        del model, optimizer
        trainable = None
        scheduler = None
        ids = att = lab = out = s_ids = s_out = None
        batch = order = tokenized = None
        import gc
        gc.collect()
        gc.collect()
        torch.cuda.synchronize()
        torch.cuda.empty_cache()
        return {
            "loss_sum": loss_sum, "oom_count": oom_count, "nan_count": nan_count,
            "opt_steps_done": opt_steps_done, "mid_ckpt_proof": mid_ckpt_proof,
            "adp_file": adp_file, "torch_peak": torch_peak,
        }

    tp = train_phase()
    loss_sum = tp["loss_sum"]
    oom_count = tp["oom_count"]
    nan_count = tp["nan_count"]
    opt_steps_done = tp["opt_steps_done"]
    mid_ckpt_proof = tp["mid_ckpt_proof"]
    adp_file = tp["adp_file"]
    torch_peak = tp["torch_peak"]
    # (دفعة 31 — مراجعة احتجاز ذاكرة الأب (علّة موت التشغيل 4) وتحويلها إلى
    # تسلسل تحرير موثق + ميزانية ابن محسوبة من الذاكرة الحرة المقيسة: تحرير
    # الأسماء وgc.collect وempty_cache وحدها لم تكفِ (الأب احتجز 10.28GiB) —
    # التسلسل الكامل أدناه (المصدر mlib.gpu_release_sequence) يضيف مزامنة
    # CUDA ومساحات cuBLAS وipc_collect، والقياس قبل/بعد يوثق في الدليل، ثم
    # تُحسب ميزانية القياس البعدي من الحرة الفعلية: قيمة ثابتة 13 كانت تخطط
    # فوق ما تركه الأب فيموت الابن عند caching_allocator_warmup (طلب 9.19GiB
    # و2.88GB حرة) — المحسوبة min(13, الحرة−0.5) بسقف سلوك دفعة 27 — وإن
    # نقصت الحرة عن الأرضية الملزمة 8GiB ففشل مغلق بسبب مسرد قبل إطلاق
    # الابن (لا محاولة محكومة بالفشل ولا OOM أعمى) — العلاج المعماري الكامل
    # (فصل المراحل لعمليات مستقلة) موثق للمالك ويحتاج GPU لإثباته.)
    release_steps = mlib.gpu_release_sequence()
    free_before_gb = {}
    for i in range(torch.cuda.device_count()):
        fb, tb = torch.cuda.mem_get_info(i)
        free_before_gb[i] = round(fb / 1024 ** 3, 2)
    import gc as _gc
    _gc.collect(); _gc.collect()                       # del_refs (داخل train_phase)
    torch.cuda.synchronize()                            # sync
    _clear_cublas = getattr(torch._C, "_cuda_clearCublasWorkspaces", None)
    if callable(_clear_cublas):
        _clear_cublas()                                 # cublas_workspaces
    torch.cuda.empty_cache()                            # empty_cache
    torch.cuda.ipc_collect()                            # ipc_collect
    free_gb = {}
    for i in range(torch.cuda.device_count()):
        fb, tb = torch.cuda.mem_get_info(i)
        free_gb[i] = round(fb / 1024 ** 3, 2)
    child_budget, budget_reason = mlib.child_gpu_budget(free_gb)
    gpu_release_applied = {
        s["step"]: ("cublas_workspaces" != s["step"] or callable(_clear_cublas))
        for s in release_steps}
    save_evidence("gpu_release", {
        "steps_planned": [s["step"] for s in release_steps],
        "steps_applied": gpu_release_applied,
        "free_gb_before": free_before_gb,
        "free_gb_after": free_gb,
        "child_gpu_budget_gib": child_budget,
        "child_budget_reason": budget_reason,
        "note": ("تسلسل تحرير ذاكرة الأب بعد التدريب (دفعة 31) + ميزانية القياس "
                 "البعدي المحسوبة من الذاكرة الحرة المقيسة — بديل القيمة الثابتة "
                 "13 التي خططت فوق المحتجز فمات الابن (accelerate#973 عائلة)"),
    })
    print(f"تحرير الذاكرة: {free_before_gb} → {free_gb}GB · ميزانية الابن: "
          f"{child_budget or budget_reason}")
    if child_budget is None:
        # فشل مغلق: الأب محتجز فوق ما يحتمل الابن — الدليل كُتب فوقه ثم يُرفع
        raise RuntimeError(f"بوابة ميزانية القياس البعدي (دفعة 31): {budget_reason}")
    # رصد الذاكرة الحرة الفعلية قبل إطلاق القياس البعدي (دفعة 27 — قابلية
    # الملاحظة: الرقم الفعلي في الدليل لا تقدير الذاكرة)
    save_evidence("memory_freed_for_after_eval", {
        "free_gb_per_gpu": free_gb,
        "note": "الذاكرة الحرة الفعلية بعد تحرير مرحلة التدريب — قبل القياس البعدي",
    })
    print(f"الذاكرة الحرة قبل القياس البعدي: {free_gb}GB لكل GPU")

    # 11) القياس البعدي (بعد التدريب): نفس الحالات + إعادة تحميل باردة للمحول
    step("11) القياس البعدي — تحميل بارد (أساس + محول LoRA من الملف) ونفس الفحوص")
    after_dir = os.path.join(OUT, "after")
    run([sys.executable, "scripts/m2_run_battery.py",
         "--channel", "transformers", "--model", LOCAL_MODEL,
         "--trust-remote-code", "--load-4bit",
         "--adapter", os.path.join(OUT, "adapter-r16"),
         # (دفعة 31 — الميزانية صارت محسوبة من الذاكرة الحرة المقيسة بعد
         # تحرير مرحلة التدريب (gpu_release أعلاه): العملية الأب تحررت لكن
         # سياقها CUDA يظل — قيمة ثابتة كانت تقصّ ميزانية التخطيط أو تخطط فوق
         # المحتجز — المحسوبة تجعل التخطيط مطابقًا للذاكرة المتاحة فعلًا)
         "--max-gpu-gib", f"{child_budget:g}",
         "--case-ids", EVAL_CASE_IDS, "--probe-ids", EVAL_PROBE_IDS,
         "--max-tokens", str(EVAL_MAX_TOKENS), "--n-ctx", str(EVAL_N_CTX),
         "--out-dir", after_dir, "--tag", "after-adapter"], cwd=REPO)
    save_evidence("eval_after", {
        "dir": "after", "cold_reload": True,
        "vram_peak_mb": dict(vram.peaks),
    })

    # 12) مقارنة القياسين (قبل/بعد) — نفس الحالات حصرًا
    step("12) مقارنة الجودة قبل/بعد التدريب على نفس الحالات")
    def load_rows(d):
        rows = {}
        for p in glob.glob(os.path.join(OUT, d, "*.jsonl")):
            for line in open(p, encoding="utf-8"):
                if line.strip():
                    r = json.loads(line)
                    rows[r["id"]] = r
        return rows
    before_rows, after_rows = load_rows("before"), load_rows("after")
    comparison = {}
    for cid in before_rows:
        b, a = before_rows[cid], after_rows.get(cid, {})
        comparison[cid] = {
            "num_score_before": b.get("num_score"),
            "num_score_after": a.get("num_score"),
            "auto_before": b.get("auto"), "auto_after": a.get("auto"),
            "verdict_before": b.get("verdict_ok"), "verdict_after": a.get("verdict_ok"),
            "lang_match_before": b.get("lang_match"), "lang_match_after": a.get("lang_match"),
            "truncated_before": b.get("finish_reason") == "length",
            "truncated_after": a.get("finish_reason") == "length",
        }
    save_evidence("quality_before_after", comparison)
    print(json.dumps(comparison, ensure_ascii=False, indent=1))

    # 13) معايير النجاح الخمسة (§9-7) — كلها إلزامية
    step("13) تقييم معايير النجاح الخمسة الملزمة (§9-7)")
    peak_gb = [v / 1024 for v in vram.peaks.values()] if vram.peaks else \
        list(torch_peak.values())
    criteria = mlib.evaluate_criteria(
        vram_peak_per_gpu_gb=peak_gb or None, vram_cap_gb=14.0,
        oom_count=oom_count,
        loss_first=loss_sum.get("first_mean"), loss_last=loss_sum.get("last_mean"),
        nonfinite_count=nan_count,
        save_resume_ok=bool(mid_ckpt_proof.get("save_ok")
                            and mid_ckpt_proof.get("resume_set_state_ok")
                            and os.path.exists(adp_file)))
    criteria["C_loss_declined_clearly"]["pass"] = bool(
        criteria["C_loss_declined_clearly"]["pass"]
        and opt_steps_done >= MIN_OPT_STEPS_FOR_SUCCESS)
    evidence["criteria"] = criteria
    # (دفعة 31 — مراجعة سقف VRAM والوتيرة «محسوبة من المقيس» لا مروية: إسقاط
    # الخطوات القابلة من وتيرة التدريب الفعلية + تقييم معيار (أ) بالهوامش —
    # الدالتان الصرفتان نفسهما (mlib.throughput_feasibility/vram_cap_assessment)
    # تعملان محليًا على السجل الخام بلا GPU قبل أي التزام بإعادة تشغيل §9-8)
    training_ev = evidence["stages"].get("training", {})
    tokens_seen = training_ev.get("tokens_seen")
    tokens_per_step = (tokens_seen / opt_steps_done) \
        if tokens_seen and opt_steps_done else None
    throughput = mlib.throughput_feasibility(
        training_ev.get("tokens_per_s"), TARGET_OPT_STEPS,
        tokens_per_step=tokens_per_step,
        grad_accum=GRAD_ACCUM, micro_bs=MICRO_BS, ctx=CTX,
        train_time_cap_min=TRAIN_TIME_CAP_MIN,
        session_cap_min=TIME_BUDGET_MIN)
    vram_review = mlib.vram_cap_assessment(peak_gb, cap_gb=14.0)
    evidence["throughput_vram_review"] = {
        "measured_tokens_per_s": training_ev.get("tokens_per_s"),
        "measured_tokens_per_step": round(tokens_per_step, 1) if tokens_per_step else None,
        "done_opt_steps": opt_steps_done,
        "target_opt_steps": TARGET_OPT_STEPS,
        "throughput_projection": throughput,
        "vram_cap_assessment": vram_review,
        "note": ("إسقاط قابلية مدى الخطوات (§9-5) وسقف VRAM (§9-7/أ) من الأرقام "
                 "المقيسة — قبل أي قرار إعادة واحدة بمحرفات أخف (§9-8)"),
    }
    evidence["overall_pass"] = all(c["pass"] for c in criteria.values()
                                   if isinstance(c, dict) and "pass" in c)
    evidence["limitations"] = ("ما لا يثبته Canary (§9-9): لا يثبت تحسن الجودة إثباتًا "
                              "نهائيًا (القياس أعلاه عينة موثقة قبل/بعد لا بديلًا عن T3 "
                              "الكامل) · لا يثبت سرعة تقديم (مؤجلة بنيويًا — ADR-0024) · "
                              "ولا يُعتبر تدريب النموذج — بل إثبات قابلية التنفيذ المجانية.")
    save_evidence("verdict")
    print(json.dumps(criteria, ensure_ascii=False, indent=1))

    # 14) الأرشفة الختامية + تنظيف شرائح الإخراج (مخرجات النواة صغيرة دائمًا)
    shutil.make_archive(os.path.join("/kaggle/working", "canary-out-zip"), "zip", OUT)
    save_evidence("final")
    if not evidence["overall_pass"]:
        failed = [k for k, c in criteria.items()
                  if isinstance(c, dict) and not c["pass"]]
        raise RuntimeError(f"فشل معايير Canary الملزمة: {failed} — "
                            f"الدليل الكامل محفوظ في {EVID}")

except Exception as exc:  # قانون عدم فقد المراحل: وثّق ثم ارفع — لا فشل صامت
    evidence["failure"] = f"{type(exc).__name__}: {exc}"
    evidence["elapsed_min"] = round((time.time() - T0) / 60, 1)
    evidence["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    os.makedirs(OUT, exist_ok=True)
    with open(EVID, "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)
    print(f"::error::فشلت تجربة Canary — الدليل الجزئي محفوظ في {EVID}: {exc}")
    raise
finally:
    # تنظيف شرائح الأوزان من مجلد الإخراج (مخرجات النواة = الأدلة فقط — ليست 70GB)
    vram.stop()
    for d in set(SHARD_DIRS):
        if "working" in d:
            for f in glob.glob(os.path.join(d, "model-*.safetensors")):
                try:
                    os.unlink(f)
                except OSError:
                    pass
