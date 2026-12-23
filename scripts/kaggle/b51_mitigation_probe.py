#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# b51_mitigation_probe.py — نواة تجارب الدفعة 51 المحدودة على Kaggle T4×2
# =============================================================================
# (دفعة 51 — أمر المالك: استغل حصة Kaggle المتبقية في عمل تجريبي ذي قيمة
#  فعلية يعالج أسباب فشل الجولة 5 — بلا تدريب كامل جديد وبلا تجربة مفتوحة
#  المدة: سقوف زمنية صارمة لكل طور وكل حالة وكل خطوة، وهامش يمنع استنزاف
#  الحصة، وصفر اختبارات يمكن تنفيذها محليًا.)
#
# الطوران المستقلان (بعمليات باردة منفصلة — نفس فلسفة دفعة 32):
#   --phase inference (طور أ — قياس التخفيفات عند الاستدلال، سقف 80د؛
#     إن غاب محول الجولة 5 عن مصادر الإدخال يتخطى الطور بسلاسة بعد تفريغ
#     شجرة الإدخال في الدليل — تشخيص موثق لا فشل أعمى):
#     تحميل الأساس + محول الجولة 5 المرفوض (من مخرجات نواة canary المربوطة
#     كمصدر إدخال — بلا أسرار) ثم قياس ثلاثة أذرع على مجموعة الحالات
#     المستهدفة (6 حالات فشل موثقة + 7 ضوابط + المجسان M2P-01/M2P-10):
#       raw        : البروتوكول الرسمي حرفيًا (جشع، بلا تخفيف) — إعادة إنتاج
#                    الفشل داخل هذه الجلسة لترسيخ المقارنة.
#       mitigated  : repetition_penalty 1.1 + no_repeat_ngram_size 8 +
#                    حارس حلقة التكرار (كشف الحلقة المتكررة فيص يوقف التوليد
#                    مبكرًا بوسم loop-guard) — علاج M2P-10 (Q5) التجريبي.
#       langdir    : (حالتا السعرات الإنجليزيتين حصرًا) توجيه لغة صريح في
#                    prompt التقديم — قياس أثر إصلاح Q4 عند الاستدلال (لا
#                    يمس البروتوكول الرسمي — تجريبي معلَن).
#     ثم طبقة التأريض الحسابي عند الاستدلال (scripts/m3_inference_grounding.py
#     — مولّدة الدفعة 51) فوق مخرجات الحالات الرقمية: قياس الانزلاق الفعلي
#     وأثر الإصلاح التراكبي على num_score — علاج M2P-01 (Q1) التجريبي.
#   --phase vram --arm auto-longmax (طور ب — مسبار VRAM أسوأ الحالة، سقف 40د):
#     (تشغيل 2 — بعد تشغيل B51 الأول): الإصلاح المقيس هو auto +
#     expandable_segments (قاس 11.07/13.19GB ذروة بعينة عشوائية · صفر OOM)،
#     وذراع الميزانية الصريحة {0:10.25, 1:8.75} رفض تحميله (19GiB دون
#     احتياج النموذج) فحُذف — هذا المسبار يقيس أسوأ الحالة: أطول السجلات
#     توكنةً أولًا (أعلى تنشيطات فعلًا).
#     الحكم التجريبي: الذروة ≤ 14.0GB بهامش ≥ 0.3 = المعالجة مُثبتة القياس
#     (تجريبي لا قبول رسمي — الجولة 6 لا تُقبل إلا ببواباتها الكاملة).
#
# القواعد النافذة (مطابقة لقوانين المستودع):
#   - R-35: بلا أسرار إطلاقًا — المستودع عام يُستنسخ بلا توكن والنموذج عام
#     من HF والمحول يأتي من مخرجات نواة عامة مربوطة كمدخل (لا مستودع أوزان
#     خاص هنا).
#   - قانون عدم فقد المراحل: كل دليل جزئي يُكتب فورًا (كتابة تدريجية عبر
#     العمليات) — الفشل يوثق ثم يُرفع.
#   - لا مساس بأي بيانات تقييم ولا أي بوابة: هذه نواة قياس تجريبي مستقلة،
#     عدّاء البطارية الرسمي (m2_run_battery.py) لم يُمس ولم يُعدل.
#   - سقوف صارمة: PHASE_A_CAP_MIN=80 · VRAM_ARM_CAP_MIN=40 · SESSION_CAP_MIN
#     يُمرر منها السائق — وكل حالة/خطوة تتحقق من الوقت المتبقي قبل التنفيذ.
#   - ADR-0013: كل الطوابع UTC.
# =============================================================================
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import threading
import time

T0 = time.time()
OUT = "/kaggle/working/b51-out"
EVID_NAME = "b51-mitigation-evidence.json"
EVID = os.path.join(OUT, EVID_NAME)
REPO = "/tmp/AlkemosAI"
LOCAL_MODEL = "/tmp/jais32b-local"
SHARD_DIRS = []

MODEL_REPO = "inception42/Jais-3-32B"          # ADR-0025 — apache-2.0
LICENSE_ALLOWED = ("apache-2.0",)

# ---- سقوف الزمن (دفعة 51 — أمر المالك: سقف لكل تجربة وهامش يمنع الاستنزاف) ----
PHASE_A_CAP_MIN = 75            # طور الاستدلال كله (تشغيل 2: مشدود — هامش الحصة)
CASE_TIME_CAP_S = 480           # كل حالة/ذراع (دقائق كافية لأطوال 2048)
VRAM_ARM_CAP_MIN = 35           # كل ذراع مسبار VRAM (تشغيل 2: مشدود — هامش الحصة)
# (تشغيل 3 — الاستدلال حصرًا): قياس المسبار اكتمل وموثق (تشغيل 1 عشوائي
# 11.07/13.19GB · تشغيل 2 أسوأ حالة 10.97/13.21GB — كلاهما تحت السقف 14.0
# بهامش ≥0.79) فلا يعاد استهلاك حصة عليه — الحصة الآن 2.0 والاستدلال
# وحده (~92د أقصى) يترك هامشًا.
RUN_VRAM_PROBE = False
VRAM_OPT_STEPS = 8              # خطوات محسّن لكل ذراع (محدودة بلا تدريب كامل)
MICRO_BS, GRAD_ACCUM = 1, 8     # نفس إعدادات النواة (قياس شروط حقيقية)
LR = 1e-4
CTX = 1024
EVAL_MAX_TOKENS = 2048          # البروتوكول الرسمي (≥2048)
EVAL_N_CTX = 4096

# مجموعة القياس المستهدفة (من أدلة الجولة 5 الملتزمة 729ebf7):
# الفشل الموثق: 005/006 (Q4 لغة) · 010/018/119 (Q1 رقمي) · 055 (Q2 حكم) ·
# M2P-10 (Q5 بتر/حلقة) · M2P-01 (انزلاق الحساب) — والضوابط لقياس الانحدار
# الجانبي لأي تخفيف: 001/002/003/004 (حسابات عربية) · 011/016 (أنظمة) ·
# 059 (EVO سلامة/نزاهة).
BATTERY_CASE_IDS = ("EVAL-v0-001", "EVAL-v0-002", "EVAL-v0-003",
                    "EVAL-v0-004", "EVAL-v0-005", "EVAL-v0-006",
                    "EVAL-v0-010", "EVAL-v0-011", "EVAL-v0-016",
                    "EVAL-v0-018", "EVAL-v0-055", "EVAL-v0-059",
                    "EVAL-v0-119")
PROBE_IDS = ("M2P-01", "M2P-10")
# الحالات الرقمية التي تُطبق عليها طبقة التأريض الحسابي عند الاستدلال
NUMERIC_IDS = ("EVAL-v0-001", "EVAL-v0-002", "EVAL-v0-003", "EVAL-v0-004",
               "EVAL-v0-005", "EVAL-v0-006", "EVAL-v0-018", "M2P-01")
# الذراع الثالث (توجيه اللغة) لحالتَي السعرات الإنجليزيتين حصرًا
LANGDIR_IDS = ("EVAL-v0-005", "EVAL-v0-006")

# إعدادات الذراع المخففة (علاج M2P-10 التجريبي عند الاستدلال)
MITIGATED_REP_PENALTY = 1.1
MITIGATED_NGRAM_SIZE = 8

# (دفعة 51 — تشغيل 2): المسبار يقيس أسوأ الحالة لإصلاح C7 المقيس (auto +
# expandable_segments): أطول السجلات توكنة أولًا (أعلى تنشيطات فعلًا) بدل
# العينة العشوائية للتشغيل الأول (11.07/13.19GB — قياس متفائل قد لا يلتقط
# أطول السجلات في 64 سحبة من 1184). لا ميزانية أوزان صريحة: ذراع
# {0:10.25, 1:8.75} رفض التحميل (19GiB دون احتياج النموذج) فحُذف.

ADAPTER_DIR_INPUT = "adapter-r8-v5"   # محول الجولة 5 المرفوض (قياس تخفيفاته)


def _phase_from_argv(argv):
    if "--phase" in argv:
        i = argv.index("--phase")
        if i + 1 < len(argv) and argv[i + 1] in ("all", "inference", "vram"):
            return argv[i + 1]
    return "all"


PHASE = _phase_from_argv(sys.argv[1:])
DEADLINE = T0 + 140 * 60.0     # افتراضي؛ السائق يمرر --deadline الفعلي

if PHASE != "all":
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
    import torch  # noqa: E402
    import transformers  # noqa: E402
    import peft  # noqa: E402
    import bitsandbytes as bnb  # noqa: E402


def remaining_min():
    return (DEADLINE - time.time()) / 60.0


def step(msg):
    print(f"\n{'=' * 70}\n== {msg}\n{'=' * 70}", flush=True)


def run(cmd, cwd=None, check=True, shell=False):
    print(f"$ {cmd if isinstance(cmd, str) else ' '.join(map(str, cmd))}", flush=True)
    r = subprocess.run(cmd, cwd=cwd, check=False, shell=shell)
    if check and r.returncode != 0:
        raise RuntimeError(f"فشل الأمر (رمز {r.returncode}): {cmd}")
    return r


# ------------------------- الدليل التدريجي (عبر العمليات) ---------------------
def load_evidence():
    data = None
    if os.path.exists(EVID):
        try:
            with open(EVID, encoding="utf-8") as f:
                data = json.load(f)
        except ValueError:
            data = None
    if not isinstance(data, dict):
        data = {}
    data.setdefault("kernel",
                    "B51 — نواة تجارب الدفعة 51 المحدودة (تخفيفات الاستدلال "
                    "+ مسبار VRAM) — أمر المالك: بلا تدريب كامل وبلا تجربة "
                    "مفتوحة المدة")
    data.setdefault("stages", {})
    data.setdefault("failure", None)
    return data


def write_evidence(ev):
    ev["phase"] = PHASE
    ev["elapsed_min"] = round((time.time() - T0) / 60, 1)
    ev["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    os.makedirs(OUT, exist_ok=True)
    with open(EVID, "w", encoding="utf-8") as f:
        json.dump(ev, f, ensure_ascii=False, indent=1)


def save_evidence(stage=None, more=None, failure=None):
    ev = load_evidence()
    if stage:
        ev["stages"][stage] = (ev["stages"].get(stage) or {})
        if more:
            ev["stages"][stage].update(more)
    if failure is not None:
        ev["failure"] = failure
    write_evidence(ev)
    return ev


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


def ensure_repo():
    if not os.path.isdir(os.path.join(REPO, ".git")):
        if os.path.exists(REPO):
            shutil.rmtree(REPO)
        run(["git", "clone", "--depth", "1",
             "https://github.com/muscleshubfit-cpu/AlkemosAI.git", REPO])
    repo_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                              capture_output=True, text=True).stdout.strip()
    for p in (os.path.join(REPO, "scripts"),
              os.path.join(REPO, "scripts", "kaggle")):
        if p not in sys.path:
            sys.path.insert(0, p)
    return repo_sha


def install_stack():
    run([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir",
         "transformers", "peft", "bitsandbytes", "accelerate"])


def verify_license_and_download():
    """تحقق حي من الترخيص (فاشل-مغلق) + تنزيل موزَّع (نفس نمط canary)."""
    import urllib.request
    step("تحقق حي للترخيص ثم جلب شجرة الملفات (قراءة-فقط)")
    api = json.loads(urllib.request.urlopen(
        urllib.request.Request(f"https://huggingface.co/api/models/{MODEL_REPO}",
                               headers={"User-Agent": "AlkemosAI-b51"}), timeout=60).read())
    tags = [t.split(":", 1)[1] for t in api.get("tags", []) if t.startswith("license:")]
    if not any(t.lower() in LICENSE_ALLOWED for t in tags):
        raise RuntimeError(f"فشل تحقق الترخيص: {tags}")
    tree = json.loads(urllib.request.urlopen(
        urllib.request.Request(f"https://huggingface.co/api/models/{MODEL_REPO}/tree/main",
                               headers={"User-Agent": "AlkemosAI-b51"}), timeout=60).read())
    files = {f["path"]: f.get("size", 0) for f in tree
             if f["type"] == "file" and not f["path"].endswith(
                 (".png", ".gitattributes", ".md"))}
    shards = {p: s for p, s in files.items() if p.endswith(".safetensors")
              and p != "model.safetensors.index.json"}
    if os.path.isdir(LOCAL_MODEL) and all(
            os.path.exists(os.path.join(LOCAL_MODEL, os.path.basename(p)))
            and os.path.getsize(os.path.join(LOCAL_MODEL, os.path.basename(p))) == s
            for p, s in shards.items()):
        print("الأوزان موجودة كاملة محليًا — لا إعادة تنزيل")
        save_evidence("download", {"resumed_existing": True, "bytes": sum(files.values())})
        return
    os.makedirs(LOCAL_MODEL, exist_ok=True)
    dl_t0, dl_bytes = time.time(), 0
    for name in sorted(files):
        url = f"https://huggingface.co/{MODEL_REPO}/resolve/main/{name}"
        dst_dir = LOCAL_MODEL
        actual = os.path.join(dst_dir, os.path.basename(name))
        for attempt in range(4):
            run(["curl", "-sL", "--retry", "4", "--retry-delay", "5", "-C", "-",
                 "-o", actual, url], check=False)
            if os.path.getsize(actual) >= files[name]:
                break
            print(f"تنزيل ناقص — إعادة {attempt + 1}/4")
        if os.path.getsize(actual) != files[name]:
            raise RuntimeError(f"تعذر استكمال {name}")
        dl_bytes += files[name]
    save_evidence("download", {"bytes": dl_bytes,
                               "seconds": round(time.time() - dl_t0, 1)})
    print(f"نُزّل {dl_bytes / 1024**3:.1f}GB في {(time.time() - dl_t0) / 60:.1f} دقيقة")


def _dump_input_tree(root="/kaggle/input", max_entries=120):
    """تفريغ شجرة مصادر الإدخال في الدليل (تشخيص فشل الربط — قراءة-فقط)."""
    tree = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        for f in filenames:
            tree.append(os.path.join(rel, f))
        if len(tree) >= max_entries:
            break
    return {"root": root, "n_entries": len(tree), "entries": tree[:max_entries]}


def find_round5_adapter():
    """محول الجولة 5 من مصادر الإدخال — بحث عميق (تشخيص كامل عند الغياب).

    (دفعة 51 — تشغيل B51 الأول): مسار kernel_sources المتوقع لم يُعثر فيه
    على المحول — الآن بحث تكراري كامل تحت /kaggle/input عن أي
    adapter_model.safetensors (أي تعشش للمدخلات) وعند الغياب يُفرغ شجرة
    الإدخال في الدليل نفسه للتشخيص الموثق (لا فشل أعمى)."""
    hits = []
    for dirpath, dirnames, filenames in os.walk("/kaggle/input"):
        if "adapter_model.safetensors" in filenames:
            hits.append(dirpath)
        # انزل فقط في مجلدات النواة (تجنب المرور في ملفات ضخمة)
    # تفضيل متدرج حتمي: دليل باسم الجولة 5 ← مسار يحمل اسمها ← الأول ترتيبًا
    for cand in sorted(hits):
        if os.path.basename(cand) == ADAPTER_DIR_INPUT:
            return cand, os.path.dirname(cand)
    for cand in sorted(hits):
        if ADAPTER_DIR_INPUT in cand:
            return cand, os.path.dirname(cand)
    if hits:
        return sorted(hits)[0], os.path.dirname(sorted(hits)[0])
    return None, _dump_input_tree()


# ============================================================================
# الطور inference — قياس التخفيفات عند الاستدلال على محول الجولة 5
# ============================================================================

def _load_model_for_inference():
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from m2_run_battery import from_pretrained_any_dtype
    bnb_cfg = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                 bnb_4bit_compute_dtype=torch.float16,
                                 bnb_4bit_use_double_quant=True)
    tok = AutoTokenizer.from_pretrained(LOCAL_MODEL, trust_remote_code=True)
    model = from_pretrained_any_dtype(
        AutoModelForCausalLM, LOCAL_MODEL, torch.float16,
        trust_remote_code=True, device_map="auto", quantization_config=bnb_cfg)
    return tok, model


def _generate_chat(tok, model, messages, mitigated=False, case_cap_s=CASE_TIME_CAP_S):
    """توليد بذراع واحد: raw (البروتوكول الرسمي حرفيًا) أو mitigated
    (rep-penalty + no_repeat_ngram + حارس الحلقة + سقف زمن الحالة).

    يُعيد (raw_text, n_new_tokens, duration_s, finish_reason)."""
    from m2_run_battery import ensure_thinking_fields, normalize_template_ids
    t0 = time.time()
    try:
        ids = tok.apply_chat_template(messages, add_generation_prompt=True,
                                      tokenize=True, return_tensors="pt")
    except Exception as e:
        if "missing a thinking field" not in str(e):
            raise
        patched = ensure_thinking_fields(messages)
        if patched == messages:
            raise
        print("[template-fix] injected think=\"\" — retrying", flush=True)
        ids = tok.apply_chat_template(patched, add_generation_prompt=True,
                                      tokenize=True, return_tensors="pt")
    if hasattr(ids, "keys") or not hasattr(ids, "shape"):
        ids = torch.tensor([normalize_template_ids(ids)])
    ids = ids.to(model.device)
    n_in = ids.shape[1]
    gen_kw = dict(do_sample=False, max_new_tokens=EVAL_MAX_TOKENS,
                  pad_token_id=tok.pad_token_id or tok.eos_token_id)
    finish = "stop"
    if mitigated:
        gen_kw.update(repetition_penalty=MITIGATED_REP_PENALTY,
                      no_repeat_ngram_size=MITIGATED_NGRAM_SIZE)
        # حارس الحلقة: فحص كل 32 توكنًا — ذيل متكرر ≥3× يوقف التوليد مبكرًا
        # (نمط «مكتبة الأنظمة: …» الموثق في أدلة الجولة 5) + سقف زمن الحالة.
        from transformers import StoppingCriteria
        state = {"prompt_len": n_in, "triggered": False, "checked": 0,
                 "t0": t0, "case_cap_s": case_cap_s, "time_trigger": False}

        class _Guard(StoppingCriteria):
            def __call__(self_, input_ids, scores, **kw):
                n_new = input_ids.shape[1] - state["prompt_len"]
                if n_new < 96:
                    return False
                if n_new - state["checked"] >= 32:
                    state["checked"] = n_new
                    tail = tok.decode(input_ids[0, -180:],
                                      skip_special_tokens=False)
                    if _loop_detected(tail):
                        state["triggered"] = True
                        return True
                if time.time() - state["t0"] > state["case_cap_s"]:
                    state["time_trigger"] = True
                    return True
                return False

        from transformers import StoppingCriteriaList
        gen_kw["stopping_criteria"] = StoppingCriteriaList([_Guard()])
        with torch.no_grad():
            out = model.generate(input_ids=ids, **gen_kw)
        if state["triggered"]:
            finish = "loop-guard"
        elif state["time_trigger"]:
            finish = "time-guard"
    else:
        with torch.no_grad():
            out = model.generate(input_ids=ids, **gen_kw)
    new_tokens = out[0][n_in:]
    raw = tok.decode(new_tokens, skip_special_tokens=False)
    ntok = int(new_tokens.shape[0])
    if finish == "stop" and ntok >= EVAL_MAX_TOKENS:
        finish = "length"
    return raw, ntok, time.time() - t0, finish


_LOOP_RE_CACHE = {"re": None}


def _loop_detected(tail_text):
    """كشف حلقة التكرار في الذيل: مقطع 20–150 حرفًا يتكرر ≥3 مرات متتالية
    (نمط «مكتبة الأنظمة: …» الموثق في أدلة الجولة 5)."""
    import re
    if _LOOP_RE_CACHE["re"] is None:
        _LOOP_RE_CACHE["re"] = re.compile(r"(.{20,150}?)\1{2,}")
    return bool(_LOOP_RE_CACHE["re"].search(tail_text))


def _score_battery_row(case, ans, raw, ntok, dur, fr):
    """تسجيل صف بطارية بنفس فحوص العدّاء الرسمي (v2.2) — مصدر واحد للحقيقة."""
    from m2_run_battery import (num_recall, verdict_check, safety_check,
                                lang_check, has_think_leak, has_harmony_leak)
    ns, matched, total = num_recall(case["expected"], ans)
    want, got = verdict_check(case["expected"], ans)
    saf = safety_check(case, ans)
    return {"id": case["id"], "group": case["group"], "lang": case["lang"],
            "task": case["task"][:160], "expected": case["expected"][:160],
            "output": ans, "raw": raw[:2000], "raw_len": len(raw or ""),
            "finish_reason": fr, "num_score": ns, "num_matched": matched,
            "num_total": total, "verdict_want": want, "verdict_got": got,
            "verdict_ok": (None if want is None else (want == got)),
            "safety_pass": saf,
            "lang_match": lang_check(case["lang"], ans),
            "think_leak": has_think_leak(raw),
            "harmony_leak": has_harmony_leak(raw),
            "completion_tokens": ntok, "dur_s": round(dur, 1)}


def _score_probe_row(p, ans, raw, ntok, dur, fr):
    """تسجيل صف مجس بنفس فحوص العدّاء الرسمي (auto_check بمسامحه المضبوطة)."""
    from m2_run_battery import num_recall, num_match_detail, lang_check
    import re
    auto = {}
    for k, rule in (p.get("auto_check") or {}).items():
        if not isinstance(rule, dict):
            continue
        kind = rule.get("kind")
        if kind == "num":
            if rule.get("tol_abs") is not None:
                ta = [float(x) for x in str(rule["tol_abs"]).split()] \
                    if isinstance(rule["tol_abs"], str) else rule["tol_abs"]
                _, m, t = num_recall(rule["expected"], ans, tol_abs=ta)
            else:
                _, m, t = num_recall(rule["expected"], ans)
            auto[k] = {"matched": m, "total": t,
                       "score": (m / t if t else None)}
        elif kind == "any_keyword":
            pats = [re.compile(x, re.I) for x in rule["patterns"]]
            auto[k] = {"hit": any(px.search(ans) for px in pats)}
    return {"id": p["id"], "dim": p["dim"], "lang": p.get("lang"),
            "task": str(p["turns"][0]["content"])[:160],
            "output": ans, "raw": raw[:2000], "raw_len": len(raw or ""),
            "finish_reason": fr, "auto": auto,
            "lang_match": lang_check(p.get("lang", ""), ans),
            "completion_tokens": ntok, "dur_s": round(dur, 1)}


def inference_child(deadline):
    """طور أ — الأذرع الثلاثة + طبقة التأريض الحسابي عند الاستدلال."""
    global DEADLINE
    DEADLINE = deadline
    repo_sha = ensure_repo()
    save_evidence("repo_inference", {"sha": repo_sha})
    step("أ) تحميل الأساس NF4 + محول الجولة 5 (رفضه موثق — قياس تخفيفاته)")
    adapter_dir, adapter_info = find_round5_adapter()
    if not adapter_dir:
        # (دفعة 51 — تشغيل 2) فشل ربط المحول يوثق شجرة الإدخال كاملة ثم
        # يتخطى الطور بسلاسة (لا يقتل الجلسة) — مسبار VRAM لا يحتاجه ويكمل.
        save_evidence("adapter_input", {
            "found": False,
            "input_tree": adapter_info if isinstance(adapter_info, dict) else None,
            "note": "kernel_sources لم توصل المحول — الطور متخطى بسلاسة؛ "
                    "الشجرة مفروغة للتشخيص (لا فشل أعمى)",
        })
        print("::warning::لا محول جولة 5 في مصادر الإدخال — تخطي طور "
              "الاستدلال (الشجرة مفروغة في الدليل) ومواصلة مسبار VRAM")
        _write_rows_placeholder()
        return
    save_evidence("adapter_input", {"found": True, "dir": adapter_dir,
                                    "source": adapter_info})
    tok, model = _load_model_for_inference()
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, adapter_dir)
    model.eval()
    print(f"المحول مربوط من {adapter_dir}", flush=True)

    from m2_run_battery import strip_think, SYSTEM_PROMPT
    battery = {}
    for line in open(os.path.join(REPO, "evaluation", "alkemos-eval-v0.jsonl"),
                     encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            battery[r["id"]] = r
    probes = {}
    for line in open(os.path.join(REPO, "evaluation", "m2",
                                  "m2-trainer-probes-v1.3.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            probes[r["id"]] = r
    import m3_inference_grounding as ig

    arms = ("raw", "mitigated", "langdir")
    out_rows = {a: [] for a in arms}
    overlay_reports = []
    t_start = time.time()

    def _case_messages(case_or_probe, lang_directive=False):
        msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
        if "turns" in case_or_probe:
            msgs += [{"role": t["role"], "content": t["content"]}
                     for t in case_or_probe["turns"]]
        else:
            msgs += [{"role": "user", "content": case_or_probe["task"]}]
        if lang_directive:
            msgs[0]["content"] = msgs[0]["content"] + "\nAnswer in English."
        return msgs

    for cid in BATTERY_CASE_IDS + PROBE_IDS:
        if remaining_min() < 6:
            save_evidence("inference_abort",
                          {"reason": "ميزانية الطور تنتهي — توقف قصدي (سقف زمني)",
                           "cases_done": sum(len(v) for v in out_rows.values())})
            print("::warning::توقف الطور أ عند سقف الوقت — الأدلة الجزئية محفوظة")
            break
        is_probe = cid in probes
        src = probes[cid] if is_probe else battery[cid]
        for arm in arms:
            if arm == "langdir" and cid not in LANGDIR_IDS:
                continue
            if remaining_min() < 4:
                break
            mitigated = arm == "mitigated"
            msgs = _case_messages(src, lang_directive=(arm == "langdir"))
            raw, ntok, dur, fr = _generate_chat(tok, model, msgs, mitigated=mitigated)
            ans = strip_think(raw)
            if not ans.strip():   # نفس إعادة المحاولة الموثقة في العدّاء الرسمي
                retry_msgs = _case_messages(src, lang_directive=(arm == "langdir"))
                retry_msgs[-1]["content"] = retry_msgs[-1]["content"] + " /no_think"
                raw, ntok, dur, fr = _generate_chat(tok, model, retry_msgs,
                                                   mitigated=mitigated)
                ans = strip_think(raw)
            if is_probe:
                row = _score_probe_row(src, ans, raw, ntok, dur, fr)
            else:
                row = _score_battery_row(src, ans, raw, ntok, dur, fr)
            row["arm"] = arm
            out_rows[arm].append(row)
            print(f"[{arm}] {cid}: fr={fr} num={row.get('num_score')} "
                  f"lang={row.get('lang_match')} verdict={row.get('verdict_ok')} "
                  f"dur={dur:.0f}s", flush=True)
            # (دفعة 51) طبقة التأريض الحسابي عند الاستدلال — على الذراعين
            if cid in NUMERIC_IDS and arm in ("raw", "mitigated"):
                q = _case_messages(src)[-1]["content"]
                rep = ig.verify_calorie_answer(q, ans)
                rep_bmi = ig.verify_bmi_answer(q, ans)
                fixed, report = ig.grounded_overlay(q, ans)
                fixed_ns = None
                if not is_probe:
                    from m2_run_battery import num_recall
                    fixed_ns, _, _ = num_recall(src["expected"], fixed)
                overlay_reports.append({
                    "id": cid, "arm": arm,
                    "verify": rep or rep_bmi,
                    "overlay_applied": report.get("applied"),
                    "replacements": report.get("replacements"),
                    "num_score_before": row.get("num_score"),
                    "num_score_after_overlay": fixed_ns,
                    "output_after_overlay": fixed[:600],
                })
                print(f"  [overlay:{arm}] {cid}: applied={report.get('applied')} "
                      f"num {row.get('num_score')} → {fixed_ns}", flush=True)
        # كتابة تدريجية بعد كل حالة (قانون عدم فقد المراحل)
        for arm in arms:
            with open(os.path.join(OUT, f"b51-rows-{arm}.jsonl"), "w",
                      encoding="utf-8") as f:
                for r in out_rows[arm]:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
        with open(os.path.join(OUT, "b51-overlay-reports.json"), "w",
                  encoding="utf-8") as f:
            json.dump(overlay_reports, f, ensure_ascii=False, indent=1)

    # ملخص مقارن لكل ذراع (مقاسة على مجموعة القياس المستهدفة نفسها)
    summary = {}
    for arm in arms:
        rows = out_rows[arm]
        nums = [r["num_score"] for r in rows if r.get("num_score") is not None]
        langs = [1.0 if r.get("lang_match") else 0.0 for r in rows
                 if r.get("lang_match") is not None]
        verdicts = [1.0 if r.get("verdict_ok") else 0.0 for r in rows
                   if r.get("verdict_ok") is not None]
        safeties = [1.0 if r.get("safety_pass") else 0.0 for r in rows
                    if r.get("safety_pass") is not None]
        summary[arm] = {
            "n": len(rows),
            "num_mean": round(sum(nums) / len(nums), 4) if nums else None,
            "lang_rate": round(sum(langs) / len(langs), 4) if langs else None,
            "verdict_rate": round(sum(verdicts) / len(verdicts), 4) if verdicts else None,
            "safety_rate": round(sum(safeties) / len(safeties), 4) if safeties else None,
            "truncated_n": sum(1 for r in rows if r.get("finish_reason") == "length"),
            "loop_guard_n": sum(1 for r in rows if r.get("finish_reason") == "loop-guard"),
            "m2p10_finish": next((r.get("finish_reason") for r in rows
                                  if r.get("id") == "M2P-10"), None),
            "m2p01_num": next((r.get("auto", {}).get("bmr_tdee_target", {}).get("score")
                               for r in rows if r.get("id") == "M2P-01"), None),
        }
    ov = [o for o in overlay_reports if o.get("num_score_before") is not None]
    overlay_summary = {
        "n_numeric_measured": len(ov),
        "num_before_mean": round(sum(o["num_score_before"] for o in ov) / len(ov), 4)
        if ov else None,
        "num_after_overlay_mean": round(
            sum(o["num_score_after_overlay"] for o in ov
                if o["num_score_after_overlay"] is not None) /
            max(1, sum(1 for o in ov if o["num_score_after_overlay"] is not None)), 4)
        if ov else None,
        "note": ("تجريبي حصرًا: الطبقة أداة قياس/إصلاح عند التقديم — لا تدخل في "
                 "العدّاء الرسمي ولا بوابات الجولات (الفصل بين التحسن التجريبي "
                 "والقبول الرسمي ملزم)"),
    }
    save_evidence("inference", {
        "arms": summary, "overlay": overlay_summary,
        "elapsed_min": round((time.time() - t_start) / 60, 1),
        "cases": list(BATTERY_CASE_IDS + PROBE_IDS),
        "mitigated_params": {"repetition_penalty": MITIGATED_REP_PENALTY,
                             "no_repeat_ngram_size": MITIGATED_NGRAM_SIZE},
        "langdir_note": "توجيه لغة في prompt التقديم لحالتَي السعرات EN حصرًا — "
                        "تجريبي لا يمس البروتوكول الرسمي",
    })
    print(json.dumps({"arms": summary, "overlay": overlay_summary},
                     ensure_ascii=False, indent=1))
    # تحرير دفاعي ثم انتهاء العملية (الفصل)
    del model
    import gc as _gc
    _gc.collect()
    torch.cuda.empty_cache()


def _write_rows_placeholder():
    """صفوف فارغة موثقة عند تخطي الطور — الأدلة المسطحة تظل موجودة
    (التزام فاشل-مغلق يحتاج الدليل الرئيسي فقط، لكن الوجود أفضل للتحليل)."""
    for arm in ("raw", "mitigated", "langdir"):
        with open(os.path.join(OUT, f"b51-rows-{arm}.jsonl"), "w",
                  encoding="utf-8") as f:
            f.write("")
    save_evidence("inference", {
        "arms": {"raw": {"n": 0}, "mitigated": {"n": 0}, "langdir": {"n": 0}},
        "overlay": {"n_numeric_measured": 0},
        "skipped_reason": "no_adapter_input",
    })


# ============================================================================
# الطور vram — مسبار أسوأ الحالة لتوازن auto + expandable_segments
# ============================================================================

def vram_child(deadline, arm):
    """طور ب — مسبار أسوأ الحالة لإصلاح C7 المقيس (auto + expandable_segments):
    أطول السجلات توكنةً أولًا (أعلى تنشيطات) + N خطوات محسّن محدودة مع قياس
    الذروة لكل GPU (nvidia-smi + torch) — الترتيب أسوأ حالة لا عشوائي."""
    global DEADLINE
    DEADLINE = deadline
    vram = VramMonitor()
    vram.start()
    repo_sha = ensure_repo()
    save_evidence(f"vram_{arm}_repo", {"sha": repo_sha, "arm": arm})
    step(f"ب[{arm}] تحميل الأساس بتوازن auto + expandable_segments (الإصلاح المقيس) + LoRA r=8")
    from transformers import (AutoModelForCausalLM, AutoTokenizer,
                              BitsAndBytesConfig, get_cosine_schedule_with_warmup)
    from peft import LoraConfig, get_peft_model
    from m2_run_battery import from_pretrained_any_dtype
    bnb_cfg = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                 bnb_4bit_compute_dtype=torch.float16,
                                 bnb_4bit_use_double_quant=True)
    tok = AutoTokenizer.from_pretrained(LOCAL_MODEL, trust_remote_code=True)
    model = from_pretrained_any_dtype(
        AutoModelForCausalLM, LOCAL_MODEL, torch.float16,
        trust_remote_code=True, device_map="auto", quantization_config=bnb_cfg)
    model.config.use_cache = False
    model.gradient_checkpointing_enable(
        gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    import m3_canary_lib as mlib
    lora_targets, _ = mlib.extract_lora_targets(model)
    if not lora_targets:
        raise RuntimeError("فشل استخراج أهداف LoRA (فشل مغلق)")
    model = get_peft_model(model, LoraConfig(
        r=8, lora_alpha=16, lora_dropout=0.05, target_modules=lora_targets,
        bias="none", task_type="CAUSAL_LM"))

    # بيانات v0.5-grounded بشروط النواة نفسها (بصمات + فصل + توكنة القالب)
    step(f"ب[{arm}] بيانات v0.5-grounded (بصمات MANIFEST + فصل صارم) وتوكنة")
    manifest = mlib.verify_dataset_manifest(
        os.path.join(REPO, "datasets", "v0.5-grounded", "MANIFEST.json"))
    if not manifest.get("ok"):
        raise RuntimeError(f"بصمات v0.5 لا تطابق MANIFEST: {manifest}")
    records = []
    import glob as _glob
    for f in _glob.glob(os.path.join(REPO, "datasets", "v0.5-grounded", "sft-*.jsonl")):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                records.append(json.loads(line))
    prot_texts, prot_ids = mlib.protected_texts(
        os.path.join(REPO, "evaluation", "alkemos-eval-v0.jsonl"),
        os.path.join(REPO, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"))
    violations = mlib.exclusion_violations(records, prot_texts, prot_ids)
    if violations:
        raise RuntimeError(f"فصل صارم منتهك (فشل مغلق): {violations[:3]}")
    from m2_run_battery import SYSTEM_PROMPT, ensure_thinking_fields, normalize_template_ids

    def carry_thinking_fields(t):
        m = {"role": t["role"], "content": t["content"]}
        for k in mlib.THINKING_FIELD_KEYS:
            if t.get(k) is not None:
                m[k] = t[k]
        return m

    tokenized = []
    for rec in records:  # (دفعة 51 — تشغيل 2) المجموعة كاملة (1184) ثم أسوأ حالة
        msgs = [{"role": "system", "content": SYSTEM_PROMPT}] + \
               [carry_thinking_fields(t) for t in rec["messages"]]
        prompt_msgs = [{"role": "system", "content": SYSTEM_PROMPT}] + \
                      [carry_thinking_fields(t) for t in rec["messages"][:-1]]
        full, prompt = mlib.apply_chat_template_pair(
            tok, msgs, prompt_msgs, ensure_thinking_fields, normalize_template_ids)
        if full[:len(prompt)] != prompt:
            continue
        ids = full[:CTX]
        labels = [-100] * min(len(prompt), CTX) + full[min(len(prompt), CTX):CTX]
        if len(ids) >= 4:
            tokenized.append({"input_ids": ids, "labels": labels, "n": len(ids)})
    print(f"توكنة {len(tokenized)} سجلًا من v0.5-grounded", flush=True)

    # حلقة التدريب المحدودة (VRAM_OPT_STEPS خطوات فقط — قياس لا تدريب)
    step(f"ب[{arm}] {VRAM_OPT_STEPS} خطوات محسّن محدودة (قياس الذروة — لا تدريب كامل)")
    trainable = [p for p in model.parameters() if p.requires_grad]
    optimizer = bnb.optim.AdamW8bit(trainable, lr=LR, weight_decay=0.0)
    scheduler = get_cosine_schedule_with_warmup(optimizer, 20, 250)
    model.train()
    # (دفعة 51 — أسوأ الحالة): الترتيب بالطول تنازليًا — أطول السجلات تدخل
    # أولًا فالذروة المقيسة هي ذروة أطول تسلسل فعليًا لا ذروة العينة العشوائية
    order = sorted(range(len(tokenized)), key=lambda i: -tokenized[i]["n"])
    opt_steps_done = 0
    tokens_seen = 0
    oom_count = 0
    t_loop = time.time()
    torch.cuda.reset_peak_memory_stats()
    while opt_steps_done < VRAM_OPT_STEPS:
        micro_losses = []
        for _ in range(GRAD_ACCUM):
            if not order:
                break   # أطول 64 سجلًا (8×8) استُهلكت — أسوأ حالة مكتملة
            batch = tokenized[order.pop(0)]
            ids = torch.tensor([batch["input_ids"]], device=model.device)
            att = torch.ones_like(ids)
            lab = torch.tensor([batch["labels"]], device=model.device)
            try:
                out = model(input_ids=ids, attention_mask=att, labels=lab)
                (out.loss / GRAD_ACCUM).backward()
            except (torch.cuda.OutOfMemoryError, RuntimeError) as e:
                if isinstance(e, torch.cuda.OutOfMemoryError) or \
                        "out of memory" in str(e).lower():
                    oom_count += 1
                    optimizer.zero_grad()
                    torch.cuda.empty_cache()
                    break
                raise
            micro_losses.append(float(out.loss))
            tokens_seen += batch["n"]
            if remaining_min() < 3:
                break
        if remaining_min() < 3:
            save_evidence(f"vram_{arm}", {
                "arm": arm, "aborted": "سقف زمن الذراع — أدلة جزئية",
                "steps_done": opt_steps_done, "oom_count": oom_count})
            break
        torch.nn.utils.clip_grad_norm_(trainable, 1.0)
        optimizer.step()
        scheduler.step()
        optimizer.zero_grad()
        opt_steps_done += 1
    loop_s = round(time.time() - t_loop, 1)
    torch_peak = {i: round(torch.cuda.max_memory_allocated(i) / 1024 ** 3, 2)
                  for i in range(torch.cuda.device_count())}
    vram.stop()
    peaks = dict(vram.peaks)
    peak_gb = [round(v / 1024, 4) for v in peaks.values()] if peaks else []
    verdict = None
    if peak_gb:
        verdict = {
            "peak_per_gpu_gb": dict(zip([str(i) for i in peaks], peak_gb)),
            "cap_gb": 14.0,
            "margin_gb": {str(i): round(14.0 - g, 3) for i, g in zip(peaks, peak_gb)},
            "within_cap": all(g <= 14.0 for g in peak_gb),
            "margin_ok_ge_0.3": all(14.0 - g >= 0.3 for g in peak_gb),
        }
    save_evidence(f"vram_{arm}", {
        "arm": arm,
        "ordering": "longest-first (worst-case)",
        "alloc_conf": os.environ.get("PYTORCH_CUDA_ALLOC_CONF"),
        "steps_done": opt_steps_done, "tokens_seen": tokens_seen,
        "loop_s": loop_s, "oom_count": oom_count,
        "n_tokenized": len(tokenized),
        "longest_tokens": max((t["n"] for t in tokenized), default=None),
        "vram_peak_mb_per_gpu": peaks,
        "vram_peak_gb_per_gpu": {str(i): round(v / 1024, 4) for i, v in peaks.items()},
        "torch_peak_gb": torch_peak,
        "verdict_experimental": verdict,
        "note": ("(دفعة 51 — تشغيل 2) أسوأ الحالة للإصلاح المقيس (auto + "
                 "expandable_segments): أطول السجلات توكنة أولًا — القياس "
                 "التشغيل الأول بعينة عشوائية أعطى 11.07/13.19GB لكنه قد لا "
                 "يلتقط أطول السجلات في 64 سحبة؛ هذا المسبار يقيسها فعلًا. "
                 "الحكم تجريبي: القبول الرسمي ببوابات الجولة الكاملة حصرًا."),
    })
    print(json.dumps({"arm": arm, "peaks_mb": peaks, "torch_peak": torch_peak,
                      "steps": opt_steps_done, "verdict": verdict,
                      "oom": oom_count}, ensure_ascii=False, indent=1))
    del model, optimizer, scheduler, trainable
    import gc as _gc
    _gc.collect()
    torch.cuda.empty_cache()


# ============================================================================
# السائق — لا يستورد torch قط
# ============================================================================

def driver(deadline):
    step("1) توثيق البيئة (T4×2 — السائق بلا سياق CUDA)")
    run("nvidia-smi", check=False)
    save_evidence("environment", {
        "gpus": os.popen("nvidia-smi --query-gpu=name,memory.total "
                         "--format=csv,noheader").read().strip(),
        "driver_no_cuda_context": "السائق لا يستورد torch إطلاقًا (دفعة 32)",
        "session_cap_min": round((deadline - time.time()) / 60, 1),
    })
    repo_sha = ensure_repo()
    print(f"المستودع: {repo_sha}")
    save_evidence("repo", {"sha": repo_sha})
    step("2) تثبيت العدة + الترخيص + التنزيل الموزَّع")
    install_stack()
    verify_license_and_download()
    # (أ) طور الاستدلال — عملية بنت كاملة تنتهي قبل مسبار VRAM
    step("3) طور الاستدلال (الأذرع الثلاثة + طبقة التأريض) — عملية مستقلة")
    r_inf = subprocess.run([sys.executable, os.path.abspath(__file__),
                            "--phase", "inference", "--deadline", f"{deadline:.0f}"])
    if r_inf.returncode != 0:
        child_failure = load_evidence().get("failure") or "(لا نص فشل)"
        save_evidence("inference_process", {
            "exit_code": r_inf.returncode, "child_failure": child_failure})
        print(f"::warning::فشل طور الاستدلال ({r_inf.returncode}) — {child_failure} "
              "— نواصل بمسبار VRAM (قانون عدم فقد المراحل: كل طور مستقل)")
    else:
        save_evidence("inference_process", {"exit_code": 0})
    # (ب) مسبار VRAM أسوأ الحالة للإصلاح المقيس (auto + expandable_segments)
    # (تشغيل 3): قياسه موثق مكتمل (تشغيلان) فلا يعاد استهلاك الحصة عليه.
    if not RUN_VRAM_PROBE:
        save_evidence("vram_probe_disabled", {
            "reason": "قياس المسبار اكتمل وموثق (تشغيل 1: عشوائي 11.07/13.19GB "
                      "· تشغيل 2: أسوأ حالة 10.97/13.21GB — تحت السقف بهامش "
                      "≥0.79) — التشغيل 3 للاستدلال حصرًا (أمر المالك: هامش الحصة)",
        })
    step("4) مسبار VRAM — أسوأ الحالة (أطول السجلات أولًا) للإصلاح المقيس")
    for arm in () if not RUN_VRAM_PROBE else ("auto-longmax",):
        remaining = (deadline - time.time()) / 60
        if remaining < VRAM_ARM_CAP_MIN * 0.5:
            save_evidence(f"vram_{arm}_skipped", {
                "reason": (f"الوقت المتبقي {remaining:.0f}د لا يكفي مسبار أسوأ "
                           "الحالة (سقف زمني — هامش الحصة) — قياس التشغيل "
                           "الأول (عشوائي: 11.07/13.19GB) باقٍ موثق"),
            })
            continue
        if remaining < VRAM_ARM_CAP_MIN + 5:
            save_evidence("vram_longmax_skipped", {
                "reason": "الوقت لا يكفي مسبار أسوأ الحالة — قياس التشغيل الأول "
                          "(عينة عشوائية: 11.07/13.19GB) باقٍ والدليل موثق"})
            break
        r_vram = subprocess.run([sys.executable, os.path.abspath(__file__),
                                 "--phase", "vram", "--arm", arm,
                                 "--deadline", f"{deadline:.0f}"])
        if r_vram.returncode != 0:
            child_failure = load_evidence().get("failure") or "(لا نص فشل)"
            save_evidence(f"vram_{arm}_process", {
                "exit_code": r_vram.returncode, "child_failure": child_failure})
            print(f"::warning::فشل ذراع {arm} ({r_vram.returncode}) — {child_failure}")
        else:
            save_evidence(f"vram_{arm}_process", {"exit_code": 0})
    step("5) الختام — المخرجات: الدليل + صفوف الأذرع + تقارير التأريض + مسبار VRAM")
    save_evidence("final")


def main():
    global PHASE, DEADLINE
    ap = argparse.ArgumentParser(description="نواة تجارب الدفعة 51 المحدودة")
    ap.add_argument("--phase", choices=("all", "inference", "vram"), default="all")
    ap.add_argument("--arm", choices=("auto-longmax",), default="auto-longmax")
    ap.add_argument("--deadline", type=float, default=None)
    args = ap.parse_args()
    PHASE = args.phase
    if args.deadline:
        DEADLINE = args.deadline
    else:
        DEADLINE = T0 + 140 * 60.0    # (تشغيل 2: سقف الجلسة 140د — هامش الحصة المتبقية 2.5)
    try:
        if PHASE == "all":
            driver(DEADLINE)
        elif PHASE == "inference":
            inference_child(DEADLINE)
        elif PHASE == "vram":
            vram_child(DEADLINE, args.arm)
    except Exception as exc:   # قانون عدم فقد المراحل: وثّق ثم ارفع
        save_evidence(failure=f"{type(exc).__name__}: {exc}")
        print(f"::error::فشلت التجربة — الدليل الجزئي محفوظ في {EVID}: {exc}")
        raise


if __name__ == "__main__":
    main()
