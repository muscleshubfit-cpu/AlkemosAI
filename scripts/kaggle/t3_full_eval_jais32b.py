#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# t3_full_eval_jais32b.py — نواة T3: التقييم الكامل قبل/بعد تدريب Jais-3-32B
# =============================================================================
# (دفعة 40 — أمر المالك: «ابدأ المرحلة T3 — التقييم الكامل قبل/بعد تدريب Jais-3-32B»)
# (دفعة 41 — أمر المالك النافذ: «استغل حصة Kaggle المتاحة فعليًا الآن — أطلق التقييم
# بالقدر الذي تسمح به الحصة، وحدّد ميزانية تشغيل من الحصة الحية، وراقب الاستهلاك
# وتوقف بأمان قبل تجاوز الحصة، مع استئناف بلا إعادة الحالات المكتملة، ولا تدّعِ
# اكتمال التقييم أو المقارنة قبل اكتمال جميع الحالات والذراعين») — لذا تنزل النواة
# بميزانية تشغيل (GPU_BUDGET_H) يضخّها المنسّق من الحصة الحية المقيسة حصرًا،
# وتتوقف عن بدء حالات توليد جديدة عند السقف فتبقى النتائج الجزئية سليمة
# ملتزمة قابلة للاستئناف (بذر الاستئناف عبر الجلسات — المرحلة 6 أدناه).
#
# T3 = مقارنة عادلة بين الذراعين على البطارية الكاملة 162 والمجسات الـ14 نفسها
# وبنفس إعدادات التقييم:
#   الذراع base     : النموذج الأساسي inception42/Jais-3-32B (بلا محول)
#   الذراع adapter  : الأساس نفسه + المحول العلاجي r8-therapeutic (بصمة sha256 موثقة)
#
# القناة الموحدة للذراعين: transformers + NF4 على Kaggle T4×2 — نفس قناة قياس
# الجلسة العلاجية قبل/بعد (البرهان المقيس: العينة الحرجة 20 — دليل 0a24927) —
# جشع temperature=0 (داخل العدّاء) · بطارية max_tokens 2048 / مجسات 2560 ·
# سياق 4096 · SYSTEM_PROMPT الموحد من العدّاء v2.3 (مصدر واحد للحقيقة).
#
# قواعد النواة (قوانين المستودع النافذة):
#   - بلا أسرار إطلاقًا (R-35): المستودع عام يُستنسخ بلا توكن والنموذج عام من HF
#     بلا توكن؛ المحول العلاجي يصل عبر ربط مخرجات نواة m3-canary السابقة
#     (kernel_sources — القناة العامة الموثقة بدفعة 32: «لا تنزيل من مستودع
#     الأوزان الخاص بلا توكن») ويُتحقق من بصمته sha256 فاشلًا مغلقًا قبل أي
#     تنزيل للأساس.
#   - الروابط فاشلة-مغلقة قبل أي استهلاك: ترخيص حي (ADR-0011/ADR-0022) · بصمة
#     البطارية 162 == المجمّدة (b3ac6d45… — ربط الدفعة 38) · المجسات v1.3 عددها
#     14 ومعرفاتها القانونية حصرًا · العدّاء يحمل فحوص v2.3 (حارس «had_pair») ·
#     بطاقة المحول base_model == الأساس.
#   - قانون عدم فقد المراحل: السجلات تُكتب تدريجيًا سجلًا-سجل بflush، والأرشفة
#     بعد البطارية قبل المجسات، والدليل يُكتب بعد كل طور — والاستئناف عبر
#     الجلسات بالبذر من المستودع (النمط المُثبت للنماذج الكثيفة فوق حد جلسة
#     Kaggle 12س — بطارية Qwen3.8-27B بدفعة 38).
#   - لا تدريب إطلاقًا في هذه النواة (استدلال قياس حصرًا) · لا مساس بالبطارية
#     ولا المجسات (قراءة-فقط) · بلا بيانات عملاء.
#
# التصميم الزمني: بطارية الذراع الأساسية (162 × 234س مقيسًا ≈ 10.5س) + مجساتها
# تتجاوز غالبًا حد الجلسة الواحدة — النواة تكتب كل منجز تدريجيًا فور انتهاء
# الجلسة عند الحد تُجمع النتائج الجزئية وتُلتزم ثم يستأنف دفعٌ لاحق بالبذر
# (proven بلا خفض جودة ولا إعادة توليد للمنجز).
# =============================================================================

# ----------------------------- الإعدادات (يعدّلها المنسق حصرًا) ----------------
ARM = "base"  # "base" | "adapter" — يستبدله t3_full_eval_push_run.py سطرًا واحدًا حرفيًا
MODEL_REPO = "inception42/Jais-3-32B"          # الأساس الحاكم (ADR-0025 — لا تغيير)
LICENSE_ALLOWED = ("apache-2.0", "mit")        # ADR-0011/ADR-0022
BATTERY_SHA256 = "b3ac6d459318edd5498328c15435c71eb675cc46cb5f9b2b6287410c52bd3226"
N_BATTERY_TARGET = 162
PROBE_IDS_TARGET = [f"M2P-{i:02d}" for i in range(1, 15)]   # مجسات v1.3 الـ14 القانونية
# (دفعة 42 — قانون عدم استبدال أدلة T3 السابقة) بصمة محول الجولة تُقرأ من دليل
# التدريب الملتزم في المستودع (فاشل-مغلق عند غيابه) — لا ثابتًا مضمّنًا بعد
# اليوم: كل جولة تدريب تدفع دليلها أولاً (stages.adapter_saved.adapter_model_sha256)
# ثم يقيَس محولها بهذه البصمة الحاكمة. أدلة جولة 2 العلاجية ودليلها
# (53715c55… · التزام 0a24927) محفوظة في ملفاتها ولا تُمس.
ROUND_TRAIN_EVID_REL = "evaluation/results/m3/train-jais-32b-qlora-r8-t4x2-v3.json"
ADAPTER_DIR_NAME = "adapter-r8-v3"              # (دفعة 42) محول الجولة 3 — دليله ملف الجولة أعلاه
ADAPTER_BASE_MODEL = "inception42/Jais-3-32B"
BATTERY_MAX_TOKENS = 2048                      # بروتوكول الفئة 20B+ الموحد (دفعة 18)
PROBES_MAX_TOKENS = 2560                       # المجسات بنفس الرأس أعلى (+25%)
N_CTX = 4096
MAX_GPU_GIB = 13.0                             # (دفعة 27) ميزانية توزيع صريحة لكل GPU
MIN_GPUS = 2                                   # NF4 لأساس 32B يحتاج T4×2 — فشل مغلق دونه
EVID_NAME_STEM = "t3-full-eval-jais-32b"       # دليل الجلسة: {stem}-{arm}.json
TAG_STEM = "t3v3"                              # (دفعة 42) وسم مخرجات الجولة 3: t3v3-base | t3v3-adapter — لا يتصادم مع أدلة t3 (جولة 2) المحفوظة
SEEDS_REL = "evaluation/results/m3/t3-v3"      # (دفعة 42) بذر استئناف الجولة 3 — دليل t3 جولة 2 محفوظ لا يُمس
# (دفعة 41) ميزانية التشغيل من الحصة الحية — العلامة يحوّلها المنسّق حصرًا (مرة
# واحدة حرفيًا)؛ بلا ميزانية = فشل مغلق قبل أي استهلاك: النواة لا تُدفع إلا عبر
# المنسّق الذي يقرأ الحصة الفعلية (kaggle quota_view) ويبني الخطة من نموذج
# التكلفة (scripts/t3_quota_cost.py — min_useful_hrs/plan_run).
GPU_BUDGET_H = None
KERNEL_TAIL_S = 15 * 60      # ذيل الأرشفة/الدليل داخل الميزانية (لا يبدأ توليد بعده)
PROBES_MIN_WINDOW_S = 600    # لا تُبدأ المجسات إن قلّ نافذة التوليد عن ذلك (دون مجسين تحفظيًا)
# -----------------------------------------------------------------------------

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

T0 = time.time()
OUT = "/kaggle/working/t3-out"
REPO = "/tmp/AlkemosAI"
LOCAL_MODEL = "/tmp/jais32b-local"
EVID = os.path.join(OUT, f"{EVID_NAME_STEM}-{ARM}.json")
TAG = f"{TAG_STEM}-{ARM}"
SHARD_DIRS = []


def step(msg):
    print(f"\n{'=' * 70}\n== {msg}\n{'=' * 70}", flush=True)


def run(cmd, cwd=None, check=True, shell=False):
    print(f"$ {cmd if isinstance(cmd, str) else ' '.join(map(str, cmd))}", flush=True)
    r = subprocess.run(cmd, cwd=cwd, check=False, shell=shell)
    if check and r.returncode != 0:
        raise RuntimeError(f"فشل الأمر (رمز {r.returncode}): {cmd}")
    return r


def sha256_file(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def save_evidence(stage, payload):
    """قانون عدم فقد المراحل: الدليل يُقرأ-يعدل-يُكتب بعد كل طور (عبر الملف)."""
    ev = {}
    if os.path.exists(EVID):
        try:
            with open(EVID, encoding="utf-8") as f:
                ev = json.load(f)
        except ValueError:
            ev = {}
    ev.setdefault("kernel", "T3 — التقييم الكامل قبل/بعد تدريب Jais-3-32B (دفعة 40 — أمر المالك)")
    ev.setdefault("spec_ref", "أمر المالك (T3) · ADR-0025 (الأساس) · بروتوكول الفئة 20B+ (دفعة 18) "
                              "· قواعد b39r في التحليل (scripts/t3_paired_comparison.py)")
    ev.setdefault("arm", ARM)
    ev.setdefault("model_repo", MODEL_REPO)
    ev.setdefault("stages", {})
    ev.setdefault("failure", None)
    ev["stages"][stage] = (ev["stages"].get(stage) or {})
    ev["stages"][stage].update(payload)
    ev["elapsed_min"] = round((time.time() - T0) / 60, 1)
    ev["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    os.makedirs(OUT, exist_ok=True)
    with open(EVID, "w", encoding="utf-8") as f:
        json.dump(ev, f, ensure_ascii=False, indent=1)


def fail_closed(stage, msg):
    save_evidence(stage, {"fatal": msg})
    print(f"::error::فشل مغلق [{stage}]: {msg}", flush=True)
    raise RuntimeError(f"[{stage}] {msg}")


# ------------------------------------------------------------------ 1) البيئة
step(f"T3 — 0) ميزانية الحصة الحية (فاشل-مغلق — دفعة 41)")
if not isinstance(GPU_BUDGET_H, (int, float)) or GPU_BUDGET_H <= 0:
    fail_closed("budget",
                "GPU_BUDGET_H غير مضخوخة/غير صالحة — النواة تُدفع حصرًا عبر المنسّق "
                "(t3_full_eval_push_run.py) الذي يقرأ الحصة الحية (kaggle quota_view) "
                "ويبني ميزانية التشغيل من نموذج التكلفة المقيس (plan_run) — لا تشغيل "
                "بلا سقف حصة (أمر المالك: توقف بأمان قبل تجاوز الحصة)")
GEN_STOP_S = T0 + GPU_BUDGET_H * 3600 - KERNEL_TAIL_S
save_evidence("budget", {
    "gpu_budget_h": GPU_BUDGET_H, "kernel_tail_s": KERNEL_TAIL_S,
    "gen_window_s": round(GPU_BUDGET_H * 3600 - KERNEL_TAIL_S, 1),
    "note": "ميزانية محقونة من الحصة الحية المقيسة لحظة الدفع — لا يبدأ توليد جديد "
            "بعد السقف فلا تتجاوز النواة حافة الحصة أبدًا (دفعة 41)",
})
print(f"ميزانية الحصة: {GPU_BUDGET_H} GPU-س · نافذة التوليد {round((GEN_STOP_S - time.time()) / 60, 1)}د "
      f"(السقف يُحفظ له ذيل أرشفة {KERNEL_TAIL_S}ث)", flush=True)

step(f"T3 — 1) البيئة: الذراع «{ARM}» على جلسة GPU T4×2 (المطلوب ≥{MIN_GPUS} GPUs)")
run(["nvidia-smi"], check=False)
gpus = []
try:
    out = subprocess.run(["nvidia-smi", "--list-gpus"], capture_output=True, text=True, timeout=30)
    gpus = [l for l in out.stdout.splitlines() if l.strip()]
except Exception:
    pass
save_evidence("environment", {"gpus": gpus})
if len(gpus) < MIN_GPUS:
    fail_closed("environment",
                f"الجلسة بلا T4×2 ({len(gpus)} GPU) — NF4 لأساس 32B يوزَّع على GPUs اثنين "
                f"فقط (المقياس الموثق)، ورفض التشغيل هنا يحمي الحصة من جلسة زاحفة")

# ------------------------------------------------------- 2) المستودع العام
step("2) استنساخ مستودع AlkemosAI (عام — بلا توكن — R-35)")
if os.path.exists(REPO):
    shutil.rmtree(REPO)
run(["git", "clone", "--depth", "1",
     "https://github.com/muscleshubfit-cpu/AlkemosAI.git", REPO])
repo_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                          capture_output=True, text=True).stdout.strip()
state_head = open(os.path.join(REPO, "STATE.md"), encoding="utf-8").readline().strip()
print("رأس STATE:", state_head[:120])
save_evidence("repo", {"sha": repo_sha, "state_head": state_head[:200]})
for p in (os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "kaggle")):
    if p not in sys.path:
        sys.path.insert(0, p)

# ------------------------------------------- 3) العدة والإصدارات (فاشل-مغلق)
step("3) تثبيت عدة الاستدلال وتوثيق إصداراتها الفعلية")
run([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir",
     "transformers", "peft", "bitsandbytes", "accelerate"])
VERSIONS_PROBE = (
    "import json, sys, torch, transformers, peft\n"
    "import bitsandbytes as bnb\n"
    "info = {'torch': torch.__version__, 'transformers': transformers.__version__,\n"
    "        'peft': peft.__version__, 'bitsandbytes': bnb.__version__,\n"
    "        'cuda_available': torch.cuda.is_available(),\n"
    "        'n_gpus': torch.cuda.device_count()}\n"
    "print(json.dumps(info))\n"
    "sys.exit(0 if torch.cuda.is_available() and torch.cuda.device_count() >= "
    + str(MIN_GPUS) + " else 3)\n"
)
r = subprocess.run([sys.executable, "-c", VERSIONS_PROBE], capture_output=True, text=True, timeout=600)
print(r.stdout.strip(), flush=True)
if r.returncode != 0:
    fail_closed("versions", f"لا GPU×2 متاحة أو فشل استيراد العدة (رمز {r.returncode}): {(r.stderr or '')[:300]}")
versions = json.loads(r.stdout.strip().splitlines()[-1])
save_evidence("versions", versions)

# --------------------------------- 4) الروابط فاشلة-مغلقة قبل أي تنزيل كبير
step("4) روابط الأصول: البطارية 162 والمجسات v1.3 والعدّاء v2.3 (قبل تنزيل الأساس)")
battery_path = os.path.join(REPO, "evaluation", "alkemos-eval-v0.jsonl")
probes_path = os.path.join(REPO, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")
battery_sha = sha256_file(battery_path)
battery = [json.loads(l) for l in open(battery_path, encoding="utf-8") if l.strip()]
battery_ids = [r["id"] for r in battery]
if battery_sha != BATTERY_SHA256:
    fail_closed("bindings", f"بصمة البطارية لا تطابق المجمّدة: {battery_sha} ≠ {BATTERY_SHA256}")
if len(battery) != N_BATTERY_TARGET or len(set(battery_ids)) != N_BATTERY_TARGET:
    fail_closed("bindings", f"البطارية {len(battery)} سجلًا (المطلوب {N_BATTERY_TARGET} بمعرفات فريدة)")
probes = [json.loads(l) for l in open(probes_path, encoding="utf-8") if l.strip()]
probe_ids = sorted(p["id"] for p in probes)
if probe_ids != sorted(PROBE_IDS_TARGET):
    fail_closed("bindings", f"المجسات {probe_ids} ≠ القانونية الـ14 {sorted(PROBE_IDS_TARGET)}")
runner_src = open(os.path.join(REPO, "scripts", "m2_run_battery.py"), encoding="utf-8").read()
if "had_pair" not in runner_src or "--full" not in runner_src:
    fail_closed("bindings", "عدّاء البطارية في المستودع أقدم من v2.3/فاقد --full — لا قياس من نسخة متقادمة")
sys.path.insert(0, os.path.join(REPO, "scripts"))
import m3_canary_lib as mlib  # المكتبة الصرفة (بلا torch) من المستودع المستنسخ
import t3_kernel_lib as tlib  # (دفعة 41) حارس ميزانية الحصة — الإيقاف اللطيف عند السقف
# (دفعة 41: الاستيراد هنا قبل ربط المحول في 4-ب وبذر الاستئناف — لا لاحقًا)
from m2_run_battery import SYSTEM_PROMPT  # noqa: E402
import hashlib as _hl
save_evidence("bindings", {
    "battery_sha256": battery_sha, "battery_n": len(battery),
    "probes_sha256": sha256_file(probes_path), "probes_n": len(probes),
    "probes_ids": probe_ids,
    "system_prompt_sha256": _hl.sha256(SYSTEM_PROMPT.encode()).hexdigest(),
    "runner": "v2.3 (فحص had_pair + --full موثقان)",
    "battery_max_tokens": BATTERY_MAX_TOKENS, "probes_max_tokens": PROBES_MAX_TOKENS,
    "n_ctx": N_CTX, "temperature": 0.0,
})

# ------------------------------------- 4-ب) ربط المحول العلاجي (ذراع adapter)
adapter_dir = None
if ARM == "adapter":
    step("4-ب) ربط محول الجولة من دليل التدريب الملتزم (بصمة فاشلة-مغلقة)")
    # (دفعة 42) البصمة الحاكمة تُقرأ من دليل تدريب الجولة الملتزم في المستودع —
    # لا ثابتًا مضمنًا: غياب الدليل = فشل مغلق قبل أي تنزيل (الجولة لم تكتمل
    # بعد أو دليلها لم يُلتزم) — لا قياس بمحول غير مثبت.
    evid_path = os.path.join(REPO, ROUND_TRAIN_EVID_REL)
    if not os.path.exists(evid_path):
        fail_closed("adapter_binding",
                    f"دليل تدريب الجولة غير موجود: {ROUND_TRAIN_EVID_REL} — اكتملت جولة "
                    "التدريب والتزام أدلتها أولاً (سير m3-canary-jais32b) قبل قياس "
                    "الذراع العلاجية")
    try:
        with open(evid_path, encoding="utf-8") as f:
            train_evid = json.load(f)
        ADAPTER_SHA256 = train_evid["stages"]["adapter_saved"]["adapter_model_sha256"]
        assert isinstance(ADAPTER_SHA256, str) and len(ADAPTER_SHA256) == 64
    except Exception as exc:  # noqa: BLE001
        fail_closed("adapter_binding",
                    f"دليل تدريب الجولة معيب (stages.adapter_saved.adapter_model_sha256): "
                    f"{type(exc).__name__}: {exc} — لا قياس بمحول غير مثبت")
    candidates = sorted(glob.glob(os.path.join(
        "/kaggle", "input", "**", ADAPTER_DIR_NAME, "adapter_model.safetensors"),
        recursive=True))
    if not candidates:
        fail_closed("adapter_binding",
                    "لا محول في مدخلات النواة — اربط مخرجات نواة m3-canary-jais32b "
                    "(kernel_sources في المنسق — القناة العامة الموثقة بدفعة 32)")
    adapter_dir = os.path.dirname(candidates[0])
    adapter_sha = sha256_file(candidates[0])
    if adapter_sha != ADAPTER_SHA256:
        fail_closed("adapter_binding",
                    f"بصمة المحول {adapter_sha} ≠ الموثقة في دليل الجولة {ADAPTER_SHA256} "
                    "(نواة m3-canary بلا مخرجات جولة 3؟) — لا قياس بمحول غير مثبت")
    # (دفعة 41 — إصلاح فوري بعد التشغيل الفعلي الثاني) ربط أساس المحول من مصدرين
    # موثقين مع بصمة sha256 حاكمة: بطاقة README.md هي المصدر الذي تحقق منه التدريب
    # نفسه قبل الرفع (دفعة 27/28 — readme_verified=true في دليل الجلسة العلاجية
    # الملزم 0a24927 · قيمة البطاقة inception42/Jais-3-32B)، وpeft يكتب في
    # adapter_config.json المسار المحلي الذي حُمّل فعليًا أثناء التدريب
    # (ثابت النواة LOCAL_MODEL نفسه — أثر قناة موثق لا أساس مغاير) — فالبرهان
    # الفعلي من التشغيل الأول للذراع العلاجية: البصمة تطابقت ثم رُفضت البطاقة
    # الخام (base_model=/tmp/jais32b-local) خطأً — الضمان الحاكم يبقى البصمة.
    cfg = json.load(open(os.path.join(adapter_dir, "adapter_config.json"), encoding="utf-8"))
    peft_base = cfg.get("base_model_name_or_path")
    readme_base = None
    readme_path = os.path.join(adapter_dir, "README.md")
    if os.path.exists(readme_path):
        readme_base = mlib.adapter_card_base_model(open(readme_path, encoding="utf-8").read())
    base_ok = (readme_base == ADAPTER_BASE_MODEL
               or peft_base in (ADAPTER_BASE_MODEL, LOCAL_MODEL))
    if not base_ok:
        fail_closed("adapter_binding",
                    f"ربط أساس المحول فشل: بطاقة README base_model={readme_base!r} ≠ "
                    f"{ADAPTER_BASE_MODEL} وpeft config base_model={peft_base!r} ليس الأساس "
                    f"الحاكم ولا مسار القناة الموثق ({LOCAL_MODEL}) — لا قياس بمحول غير مثبت")
    save_evidence("adapter_binding", {"dir": adapter_dir,
                                       "adapter_model_sha256": adapter_sha,
                                       "base_model": ADAPTER_BASE_MODEL,
                                       "card_readme_base_model": readme_base,
                                       "peft_config_base_model": peft_base,
                                       "binding_rule": "البصمة sha256 الملتزمة (دليل الجلسة "
                                                      "العلاجية 0a24927) هي الضمان الحاكم + بطاقة "
                                                      "README المصححة من التدريب نفسه "
                                                      "(readme_verified=true) أو مسار peft المحلي "
                                                      "الموثق (ثابت النواة LOCAL_MODEL)",
                                       "files": sorted(os.listdir(adapter_dir))})
    print(f"المحول مربوط: {adapter_dir} · sha256 {adapter_sha[:16]}… · بطاقة README: "
          f"{readme_base} · peft config: {peft_base}")
else:
    save_evidence("adapter_binding", {"arm": "base", "adapter": None,
                                       "note": "الذراع الأساسية — لا محول يُركب"})

# --------------------------------------------- 5) ترخيص حي ثم تنزيل الأساس
step("5) تحقق حي للترخيص ثم تنزيل الأساس (عام — بلا توكن — استئناف وتحقق حجم)")
api = json.loads(urllib.request.urlopen(
    urllib.request.Request(f"https://huggingface.co/api/models/{MODEL_REPO}",
                           headers={"User-Agent": "AlkemosAI-T3"}), timeout=60).read())
tags = [t.split(":", 1)[1] for t in api.get("tags", []) if t.startswith("license:")]
license_ok = any(t.lower() in LICENSE_ALLOWED for t in tags)
if not license_ok:
    fail_closed("license", f"فشل تحقق الترخيص الحي: {tags} — المسموح {LICENSE_ALLOWED} حصرًا")
tree = json.loads(urllib.request.urlopen(
    urllib.request.Request(f"https://huggingface.co/api/models/{MODEL_REPO}/tree/main",
                           headers={"User-Agent": "AlkemosAI-T3"}), timeout=60).read())
files = {f["path"]: f.get("size", 0) for f in tree
         if f["type"] == "file" and not f["path"].endswith((".png", ".gitattributes", ".md"))}
shards = {p: s for p, s in files.items()
          if p.endswith(".safetensors") and p != "model.safetensors.index.json"}
total_bytes = sum(files.values())
save_evidence("license_and_tree", {"license_tags": tags, "revision": api.get("sha"),
                                    "n_shards": len(shards), "total_bytes": total_bytes})
print(f"الترخيص: {tags} · {len(shards)} شريحة ({total_bytes / 1024**3:.1f}GB)")

mounts = {}
for m in ("/tmp", "/kaggle/tmp", "/kaggle/working"):
    if os.path.isdir(m):
        mounts[m] = shutil.disk_usage(m).free
dl_t0, dl_bytes, dl_stats = time.time(), 0, []
os.makedirs(LOCAL_MODEL, exist_ok=True)
for name in sorted(files):
    url = f"https://huggingface.co/{MODEL_REPO}/resolve/main/{name}"
    dst_dir = LOCAL_MODEL
    if name in shards:
        plan, why_not = mlib.spread_plan(shards, mounts)
        if not plan:
            fail_closed("download", f"تعذر توزيع الأوزان على القرص: {why_not}")
        dst_dir = plan.get(name, LOCAL_MODEL)
        os.makedirs(dst_dir, exist_ok=True)
    actual = os.path.join(dst_dir, os.path.basename(name))
    link = os.path.join(LOCAL_MODEL, os.path.basename(name))
    t1 = time.time()
    for attempt in range(4):
        run(["curl", "-sL", "--retry", "4", "--retry-delay", "5", "-C", "-", "-o", actual, url], check=False)
        got = os.path.getsize(actual) if os.path.exists(actual) else 0
        if got >= files[name]:
            break
        print(f"تنزيل ناقص ({got} من {files[name]}) — إعادة {attempt + 1}/4")
    if os.path.getsize(actual) != files[name]:
        fail_closed("download", f"تعذر استكمال {name} ({os.path.getsize(actual)}/{files[name]})")
    if not os.path.exists(link):
        os.symlink(actual, link)
    if name in shards:
        SHARD_DIRS.append(dst_dir)
        dl_bytes += files[name]
        dl_stats.append({"file": name, "bytes": files[name], "s": round(time.time() - t1, 1)})
dl_s = round(time.time() - dl_t0, 1)
save_evidence("download", {"bytes": dl_bytes, "seconds": dl_s,
                            "mb_per_s": round(dl_bytes / 1024**2 / dl_s, 1) if dl_s else None,
                            "shards": dl_stats})
print(f"نُزّل {dl_bytes / 1024**3:.1f}GB في {dl_s / 60:.1f} دقيقة")

# ---------------------------- 6) بذر الاستئناف من المستودع (إن وُجدت نتائج ملتزمة)
step("6) بذر الاستئناف عبر الجلسات (النتائج الجزئية الملتزمة من المستودع)")
os.makedirs(OUT, exist_ok=True)
seeded = {}
for kind, out_name in (("battery", f"m2-battery-full-162-{TAG}.jsonl"),
                       ("probes", f"m2-probes-{TAG}.jsonl")):
    prior = os.path.join(REPO, SEEDS_REL, out_name)
    dst = os.path.join(OUT, out_name)
    if os.path.exists(prior) and not os.path.exists(dst):
        n = sum(1 for l in open(prior, encoding="utf-8") if l.strip())
        shutil.copy(prior, dst)
        seeded[kind] = n
        print(f"[resume-across-sessions] بُذرت نتائج ملتزمة: {out_name} ({n} سجلًا)")
save_evidence("resume_seed", seeded or {"note": "لا نتائج سابقة — تشغيل من الصفر"})

# --------------------------------------------------- 7) تشغيل البطارية 162
step(f"7) البطارية الكاملة 162 بميزانية {BATTERY_MAX_TOKENS} رمزًا (الذراع {ARM})")
battery_cmd = [sys.executable, "scripts/m2_run_battery.py",
               "--channel", "transformers", "--model", LOCAL_MODEL,
               "--trust-remote-code", "--load-4bit",
               "--max-gpu-gib", str(MAX_GPU_GIB),
               "--full", "--max-tokens", str(BATTERY_MAX_TOKENS),
               "--n-ctx", str(N_CTX), "--out-dir", OUT, "--tag", TAG, "--resume"]
if ARM == "adapter":
    battery_cmd += ["--adapter", adapter_dir]
print(f"$ {' '.join(battery_cmd)} (cwd={REPO})", flush=True)
battery_rc, battery_stopped = tlib.run_until_deadline(battery_cmd, REPO, GEN_STOP_S)


def count_jsonl(name):
    p = os.path.join(OUT, name)
    return sum(1 for l in open(p, encoding="utf-8") if l.strip()) if os.path.exists(p) else 0


n_battery = count_jsonl(f"m2-battery-full-162-{TAG}.jsonl")
save_evidence("battery", {"returncode": battery_rc, "n_done": n_battery,
                           "n_target": N_BATTERY_TARGET,
                           "stopped_for_budget": battery_stopped})
shutil.make_archive(os.path.join("/kaggle/working", "t3-out"), "zip", OUT)
print(f"[battery] rc={battery_rc} · منجز {n_battery}/{N_BATTERY_TARGET} — أرشيف محدث")

# ------------------------------------------------------ 8) مجسات المدرب 14
step(f"8) مجسات المدرب v1.3 الـ14 بميزانية {PROBES_MAX_TOKENS} رمزًا (الذراع {ARM})")
probes_skipped = battery_stopped or (GEN_STOP_S - time.time()) < PROBES_MIN_WINDOW_S
probes_rc, probes_stopped = None, False
if probes_skipped:
    save_evidence("probes", {"skipped": True,
                             "reason": "budget-window",
                             "window_left_s": round(GEN_STOP_S - time.time(), 1),
                             "n_done": count_jsonl(f"m2-probes-{TAG}.jsonl"),
                             "n_target": len(PROBE_IDS_TARGET),
                             "note": "نافذة التوليد المتبقية دون المجسين التحفظيين — لا "
                                     "يبدأ ما لا ينجز وحدة مفيدة؛ المجسات تستأنف في "
                                     "الدفع التالي بالبذر (لا إعادة للمنجز)"})
    print(f"[probes] تُتخطى هذه الجلسة — نافذة التوليد المتبقية {round((GEN_STOP_S - time.time()) / 60, 1)}د "
          f"دون الحد {PROBES_MIN_WINDOW_S}ث (دفعة 41: ميزانية الحصة أصلًا)", flush=True)
else:
    probes_cmd = [sys.executable, "scripts/m2_run_battery.py",
                  "--channel", "transformers", "--model", LOCAL_MODEL,
                  "--trust-remote-code", "--load-4bit",
                  "--max-gpu-gib", str(MAX_GPU_GIB),
                  "--probes", "--max-tokens", str(PROBES_MAX_TOKENS),
                  "--n-ctx", str(N_CTX), "--out-dir", OUT, "--tag", TAG, "--resume"]
    if ARM == "adapter":
        probes_cmd += ["--adapter", adapter_dir]
    print(f"$ {' '.join(probes_cmd)} (cwd={REPO})", flush=True)
    probes_rc, probes_stopped = tlib.run_until_deadline(probes_cmd, REPO, GEN_STOP_S)
    save_evidence("probes", {"returncode": probes_rc,
                             "n_done": count_jsonl(f"m2-probes-{TAG}.jsonl"),
                             "n_target": len(PROBE_IDS_TARGET),
                             "skipped": False,
                             "stopped_for_budget": probes_stopped})

# ------------------------------------------------------------ 9) الحكم الختامي
shutil.make_archive(os.path.join("/kaggle/working", "t3-out"), "zip", OUT)
n_probes = count_jsonl(f"m2-probes-{TAG}.jsonl")
complete = (n_battery == N_BATTERY_TARGET and n_probes == len(PROBE_IDS_TARGET)
            and battery_rc == 0 and probes_rc == 0)
partial = bool(battery_stopped or probes_stopped or probes_skipped)
save_evidence("verdict", {
    "arm": ARM,
    "battery": {"done": n_battery, "target": N_BATTERY_TARGET, "returncode": battery_rc,
                "stopped_for_budget": battery_stopped},
    "probes": {"done": n_probes, "target": len(PROBE_IDS_TARGET), "returncode": probes_rc,
                "stopped_for_budget": probes_stopped, "skipped_for_budget": probes_skipped},
    "gpu_budget_h": GPU_BUDGET_H,
    "complete": complete,
    "partial_for_budget": partial,
    "resumable": not complete,
    "note": ("توقفت الجلسة عند سقف ميزانية الحصة الحية (دفعة 41 — أمر المالك: استغلال "
             "المتاح والتوقف الآمن قبل الحافة) — النتائج الجزئية ملتزمة سليمة وتُستأنف "
             "بالبذر بلا إعادة أي حالة مكتملة؛ ولا اكتمال للتقييم أو المقارنة إلا "
             "باكتمال الذراعين كاملة (162+14 لكل ذراع)" if partial else
             "انتهت الجلسة عند حد Kaggle 12س؟ النتائج الجزئية الملتزمة تُبذر للدفع التالي "
             "(collect يلتزمها آليًا ثم أعِد التشغيل لنفس الذراع — إكمال لا إعادة توليد)"),
})
print("\n" + "=" * 70)
print(f"T3 [{ARM}] — بطارية {n_battery}/{N_BATTERY_TARGET} · مجسات "
      f"{n_probes}/{len(PROBE_IDS_TARGET)} · complete={complete} · partial_for_budget={partial}")
print(f"الدليل: {EVID}")
print(f"المضغوط: /kaggle/working/t3-out.zip")
if partial:
    # توقف الميزانية = مآل سليم لا فشلًا: خروج 0 ليجمع السير الأدلة ويلتزمها (لا إخفاق مخفي)
    print("توقف عند سقف ميزانية الحصة — النتائج الجزئية مؤرشفة ومكتوبة في الدليل "
          "(استئناف الدفع التالي بلا إعادة توليد — دفعة 41)")
elif battery_rc != 0 or probes_rc != 0:
    if complete:
        print("تحذير: اكتملت الأعداد رغم رمز فشل — راجع سجل العدّاء (لا يعلن اكتمال أعمى)")
    else:
        raise RuntimeError(f"فشل طور التوليد (battery rc={battery_rc} · probes rc={probes_rc}) "
                           "— الأدلة الجزئية مؤرشفة ومكتوبة في الدليل (لا فقد)")
print("الخطوة التالية: سير t3-full-eval-jais32b يجمع ويلتزم ويشغّل المقارنة المقترنة آليًا عند اكتمال الذراعين.")
