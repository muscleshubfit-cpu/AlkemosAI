#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# m2_kaggle_battery.py — دفتر قياس M2 على Kaggle GPU (فئة 20B+) — دفعة 14
# (دفعة 18 — مواءمة البروتوكول الموحد الموثق + إعادة تحقق التراخيص الحي
#  + عدم فقد النتائج عند فشل أي مرحلة — بلا أسرار كما هي القاعدة)
# =============================================================================
# الغرض: قياس مرشحي الفئة 20B+ على بطارية AlkemosAI (عينة 36 أو الكاملة 162)
# عبر llama-cpp-python بتمرير GPU (T4×2) — دون أي أسرار (R-35):
# المستودع عام يُستنسخ بلا توكن، والنماذج عامة من HF بلا توكن.
#
# التشغيل (Kaggle → New Notebook → File → Import Script، أو لصق هذا الملف):
#   1) فعّل GPU T4×2 (Settings → Accelerator) والإنترنت (Settings → Internet ON)
#   2) عدّل MODEL_KEY في قسم الإعدادات أدناه (أو أضف نموذجًا بروابط مقيسة)
#   3) Run All — النتائج تُحفظ في /kaggle/working/m2-results/ + ملف مضغوط
#
# بعد الجلسة: نزّل الملف المضغوط وألحق ملفاته بمجلد evaluation/results/m2/
# في المستودع (بنفس تسمية سير GHA) — انظر docs/03-infrastructure/kaggle-m2-runbook.md
#
# البروتوكول الموحد للفئة 20B+ (موثق — model-comparison-v1.md §4 · دفعة 15 ختام):
#   - الترتيب الأولوي: Jais-3-32B ← gemma-4-26B-A4B ← Qwen3.6-35B-A3B ← Qwen3.8-27B
#   - عينة 36 أولًا (لا 162 الكاملة قبل اكتمال العينات ومراجعتها)
#   - فحوص v2.2 + مجسات v1.3 (سارية في العدّاء على main — تُقرأ من المستنسخ)
#   - ميزانية الرموز ≥2048 للنماذج ذات التفكير الإلزامي (درس Jais-7B: 18/36 بترًا
#     عند 1024) — تُطبق موحدة على الفئة (بلا اجتهاد لكل نموذج) وتوثق في الملخص
#   - n_ctx=4096
#   - إعادة تحقق حية للترخيص/الحجم من HF قبل التنزيل (ADR-0022/ADR-0011 —
#     لا روابط غير مقيسة: أي انحراف يوقف الدفتر فشلًا مغلقًا لا صمتًا)
#   - عدم فقد النتائج عند فشل أي مرحلة: أرشفة فورية بعد البطارية (قبل المجسات)،
#     وإعادة أرشفة بعد المجسات (نجحت أم أخفقت) قبل أي رفع للاستثناء
#
# القواعد النافذة: D-11 (مجاني حصرًا · لا تدريب أوزان · لا التزام مالي) ·
# R-41 (جدولة موسمية: تقييم M2 أولًا) · البطارية القانونية قراءة-فقط.
# =============================================================================

# ----------------------------- الإعدادات (عدّل هنا) --------------------------
MODEL_KEY = "jais-3-32b"   # الأولوية 1 من الترتيب الموثق (انظر PRIORITY أدناه)
FULL_162 = False                 # False = عينة 36 · True = البطارية الكاملة 162
RESUME = True                    # استئناف تشغيل سابق إن وُجد ملف نتائج (R-41: انقطاع الجلسات)
REPO_SHA = ""                    # "" = main الحي · أو ثبّت SHA لغرض إعادة الإنتاج
N_CTX = 4096
BATTERY_MAX_TOKENS = 2048        # بروتوكول الفئة الموحد: ≥2048 (تفكير إلزامي — درس Jais-7B)
PROBES_MAX_TOKENS = 2560         # المجسات برأس نفسه أعلى (+25% كنمط الدفعات السابقة)
LICENSE_ALLOWED = ("apache-2.0", "mit")  # ADR-0011/ADR-0022 — Apache-2.0/MIT حصرًا

# ترتيب القياس الموثق (model-comparison-v1.md §4 — دفعة 15 ختام): لا يُخالف
PRIORITY = ["jais-3-32b", "gemma-4-26b-a4b", "qwen3.6-35b-a3b", "qwen3.8-27b"]

# مرشحو الفئة 20B+ — روابط مقيسة حية من HF API بتاريخ 2026-11-23 (ترخيص + حجم بايت):
# (المصدر الموثق: references/sources-log.md §11 — أي تغيير وسم/حجم يُعاد قياسه وتوثيقه)
MODELS = {
    "qwen3.6-35b-a3b": {
        "alias": "Qwen3.6-35B-A3B-Q4_K_M",
        "url": "https://huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF/resolve/main/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf",
        "size_bytes": 22134528992, "license": "apache-2.0", "params": "35.95B (MoE A3B)",
    },
    "qwen3.8-27b": {
        "alias": "Qwen3.8-27B-Q4_K_M",
        "url": "https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/resolve/main/Qwen3.8-27B-UD-Q4_K_M.gguf",
        "size_bytes": 16564259744, "license": "apache-2.0", "params": "27.78B",
    },
    "gemma-4-26b-a4b": {
        "alias": "gemma-4-26B-A4B-it-Q4_K_M",
        "url": "https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF/resolve/main/gemma-4-26B-A4B-it-UD-Q4_K_M.gguf",
        "size_bytes": 16947541728, "license": "apache-2.0", "params": "26B (A4B)",
    },
    "jais-3-32b": {
        "alias": "Jais-3-32B-Q4_K_M",
        "url": "https://huggingface.co/IFM/Jais-3-32B-GGUF/resolve/main/Jais-3-32B-Q4_K_M.gguf",
        "size_bytes": 21075786688, "license": "apache-2.0", "params": "34.78B",
    },
    # (اختياري — نموذج مساعد صغير لاختبار فرضية D-5 الثنائية)
    "jais-3-7b": {
        "alias": "Jais-3-7B-Q4_K_M",
        "url": "https://huggingface.co/IFM/Jais-3-7B-GGUF/resolve/main/Jais-3-7B-Q4_K_M.gguf",
        "size_bytes": 5592226016, "license": "apache-2.0", "params": "9.0B",
    },
}
# -----------------------------------------------------------------------------

import glob
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

T0 = time.time()
PROBES_ERROR = None  # إن أخفقت المجسات يوثق هنا ثم يرفع الاستثناء بعد الأرشفة (لا فقد ولا إخفاء)


def run(cmd, cwd=None, check=True, shell=False):
    print(f"\n$ {cmd if isinstance(cmd, str) else ' '.join(cmd)}", flush=True)
    r = subprocess.run(cmd, cwd=cwd, check=False, shell=shell)
    if check and r.returncode != 0:
        raise RuntimeError(f"فشل الأمر (رمز {r.returncode}): {cmd}")
    return r


def step(msg):
    print(f"\n{'=' * 70}\n== {msg}\n{'=' * 70}", flush=True)


# 1) توثيق البيئة (دراسة الموارد §5: قياس nvidia-smi أول الجلسة وتوثيقه)
step("1) توثيق GPU والبيئة (P100 مفردة لا تتسع لفئة 35B — يفضل T4×2)")
run("nvidia-smi", check=False)
run("nvcc --version || true", check=False, shell=True)

# 2) استنساخ المستودع (عام — بلا توكن — R-35)
step("2) استنساخ مستودع AlkemosAI (عام، بلا أسرار)")
REPO = "/tmp/AlkemosAI"
if os.path.exists(REPO):
    shutil.rmtree(REPO)
run(["git", "clone", "--depth", "1", "https://github.com/muscleshubfit-cpu/AlkemosAI.git", REPO])
if REPO_SHA:
    run(["git", "fetch", "--depth", "1", "origin", REPO_SHA], cwd=REPO)
    run(["git", "checkout", REPO_SHA], cwd=REPO)
print(open(os.path.join(REPO, "STATE.md"), encoding="utf-8").readline())

# 3) تثبيت llama-cpp-python بتمرير CUDA (عجلة مبنية مسبقًا أولًا ثم بناء من المصدر)
step("3) تثبيت llama-cpp-python (CUDA)")
try:
    import llama_cpp  # noqa: F401
    print("llama-cpp-python موجود مسبقًا")
except ImportError:
    installed = False
    for idx in ("cu124", "cu121"):
        r = run([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir",
                 "--extra-index-url", f"https://abetlen.github.io/llama-cpp-python/whl/{idx}",
                 "llama-cpp-python"], check=False)
        if r.returncode == 0:
            try:
                import llama_cpp  # noqa: F401
                print(f"ثُبت من العجلة المبنية مسبقًا ({idx})")
                installed = True
                break
            except Exception:
                continue
    if not installed:
        print("البناء من المصدر بتمرير CUDA (10–25 دقيقة)...")
        env = dict(os.environ, CMAKE_ARGS="-DGGML_CUDA=on", FORCE_CMAKE="1")
        r = subprocess.run([sys.executable, "-m", "pip", "install", "--no-cache-dir",
                            "--force-reinstall", "llama-cpp-python", "--no-binary", ":all:"],
                           env=env)
        if r.returncode != 0:
            raise RuntimeError("فشل تثبيت llama-cpp-python — راجع دليل التشغيل §استكشاف الأخطاء")
    import llama_cpp  # noqa: F401
print("llama-cpp-python جاهز")

# 4) إعادة تحقق حية للمرشح (ADR-0022/ADR-0011) ثم تنزيل GGUF (عام — بلا توكن — استئناف تلقائي)
step("4) إعادة تحقق الترخيص والحجم من HF (قراءة-فقط) ثم تنزيل النموذج")
cfg = MODELS[MODEL_KEY]
license_check = {"model_key": MODEL_KEY, "repo": cfg["url"].split("/resolve/")[0].split("huggingface.co/")[1]}
api_url = "https://huggingface.co/api/models/" + license_check["repo"]
license_ok = False
for attempt in range(1, 6):  # إعادة محاولة عند 429/5xx (حد المعدل عابر — لا يوقف بلا دليل)
    try:
        req = urllib.request.Request(api_url, method="GET")
        req.add_header("User-Agent", "AlkemosAI-M2-battery")
        with urllib.request.urlopen(req, timeout=60) as resp:
            meta_api = json.loads(resp.read().decode())
        tags = [t[len("license:"):] for t in meta_api.get("tags", []) if t.startswith("license:")]
        license_check["license_tags"] = tags
        license_check["ok"] = any(t.lower() in LICENSE_ALLOWED for t in tags)
        license_check["gated"] = bool(meta_api.get("gated", False))
        license_check["attempts"] = attempt
        license_ok = license_check["ok"]
        break
    except urllib.error.HTTPError as e:
        license_check["error"] = f"HTTP {e.code} (محاولة {attempt})"
        if e.code in (429, 500, 502, 503) and attempt < 5:
            time.sleep(15 * attempt)
            continue
        break
    except Exception as e:  # فشل مغلق: تعذر التحقق = لا قياس بلا دليل ترخيص حي
        license_check["error"] = f"{type(e).__name__}: {e} (محاولة {attempt})"
        time.sleep(15)
if not license_ok:
    print(json.dumps(license_check, ensure_ascii=False))
    raise RuntimeError(f"فشل التحقق من ترخيص {license_check['repo']} — "
                       f"المسموح {LICENSE_ALLOWED} حصرًا (ADR-0011/ADR-0022 — لا قياس بلا تحقق حي)")
print("الترخيص متحقق حيًا:", json.dumps(license_check, ensure_ascii=False))

gguf = f"/tmp/models/{cfg['alias']}.gguf"
os.makedirs("/tmp/models", exist_ok=True)
for attempt in range(4):
    run(["curl", "-sL", "--retry", "4", "--retry-delay", "5", "-C", "-", "-o", gguf, cfg["url"]], check=False)
    got = os.path.getsize(gguf) if os.path.exists(gguf) else 0
    if got >= cfg["size_bytes"] * 0.995:
        break
    print(f"تنزيل ناقص ({got/1e9:.2f}GB من {cfg['size_bytes']/1e9:.2f}GB) — إعادة المحاولة {attempt+1}/4")
else:
    raise RuntimeError(f"تعذر استكمال تنزيل {cfg['alias']} — أعد التشغيل (الاستئناف مدعوم بـ -C -)")
print(f"{cfg['alias']}: {os.path.getsize(gguf)/1e9:.2f}GB · ترخيص {cfg['license']} · {cfg['params']}")

# 5) تشغيل البطارية (عينة 36 أو 162) — فحوص v2.2 (العدّاء على main) تعمل تلقائيًا
step(f"5) تشغيل البطارية ({'162 كاملة' if FULL_162 else 'عينة 36'}) بميزانية {BATTERY_MAX_TOKENS} رمزًا")
OUT = "/kaggle/working/m2-results"
os.makedirs(OUT, exist_ok=True)

# استئناف عبر الجلسات (دفعة 18 — تتمة): نموذج كثيف بالبروتوكول الموحد ≥2048
# يتجاوز حد جلسة Kaggle الواحدة (12 ساعة — مقيسًا: 31/36 حالة في جلسة Jais-3-32B
# الأولى)، والحل المجاني بلا خفض جودة: بذر النتائج الجزئية الملتزمة في المستودع
# إلى مجلد الإخراج ليكمل العدّاء بـ--resume من حيث توقفت الجلسة السابقة.
if RESUME:
    mode = "full-162" if FULL_162 else "sample-36"
    prior_battery = os.path.join(REPO, "evaluation", "results", "m2", f"m2-battery-{mode}-{cfg['alias']}.jsonl")
    prior_probes = os.path.join(REPO, "evaluation", "results", "m2", f"m2-probes-{cfg['alias']}.jsonl")
    for prior, outname in ((prior_battery, f"m2-battery-{mode}-{cfg['alias']}.jsonl"),
                           (prior_probes, f"m2-probes-{cfg['alias']}.jsonl")):
        dst = os.path.join(OUT, outname)
        if os.path.exists(prior) and not os.path.exists(dst):
            n = sum(1 for l in open(prior, encoding="utf-8") if l.strip())
            shutil.copy(prior, dst)
            print(f"[resume-across-sessions] بُذرت نتائج جزئية ملتزمة من المستودع: {outname} ({n} سجلًا) — يُستكمل منها")

common = ["--channel", "gguf", "--model", gguf, "--out-dir", OUT,
          "--tag", cfg["alias"], "--n-gpu-layers", "99", "--n-ctx", str(N_CTX)]
battery_cmd = [sys.executable, "scripts/m2_run_battery.py"] + common + \
    ["--max-tokens", str(BATTERY_MAX_TOKENS)] + \
    (["--full"] if FULL_162 else ["--sample-n", "36"]) + (["--resume"] if RESUME else [])
run(battery_cmd, cwd=REPO)


def archive(meta_partial):
    """أرشفة فورية للنتائج المنجزة حتى اللحظة (قانون عدم فقد المراحل — دفعة 15/18)."""
    try:
        with open(os.path.join(OUT, "kaggle-session-meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta_partial, f, ensure_ascii=False, indent=1)
    except Exception as e:  # لا يوقف الأرشفة أبدًا
        print(f"تحذير: تعذر تحديث session-meta ({e})")
    shutil.make_archive(f"/kaggle/working/m2-results-{cfg['alias']}", "zip", OUT)
    print(f"أرشيف محدث: /kaggle/working/m2-results-{cfg['alias']}.zip")


# أرشفة فورية بعد نجاح البطارية — قبل المجسات إطلاقًا (قانون عدم فقد المراحل)
archive({
    "model_key": MODEL_KEY, "alias": cfg["alias"], "url": cfg["url"],
    "size_bytes": cfg["size_bytes"], "license": cfg["license"],
    "full_162": FULL_162, "n_ctx": N_CTX, "repo_sha": REPO_SHA or "main@HEAD",
    "battery_max_tokens": BATTERY_MAX_TOKENS, "probes_max_tokens": PROBES_MAX_TOKENS,
    "runner_checks": "v2.2 (دفعة 15 تتمة — تنقية ifm-think + قالب Jais + حقول أدلة + تسامح رقمي مضبوط)",
    "probes": "v1.3 (دفعة 15 ختام — تحذير جرعات مركّب)",
    "priority_order": PRIORITY, "license_check": license_check,
    "stage": "battery-complete", "probes_error": None,
    "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "elapsed_min": round((time.time() - T0) / 60, 1),
})

# 6) مجسات المدرب v1.3 — بميزانية موسعة واستئناف (فشلها يوثق ويؤرشف ثم يرفع — لا فقد ولا إخفاء)
step(f"6) مجسات المدرب v1.3 بميزانية {PROBES_MAX_TOKENS} رمزًا")
probes_cmd = [sys.executable, "scripts/m2_run_battery.py"] + common + \
    ["--probes", "--max-tokens", str(PROBES_MAX_TOKENS)] + (["--resume"] if RESUME else [])
try:
    run(probes_cmd, cwd=REPO)
except Exception as e:
    PROBES_ERROR = f"{type(e).__name__}: {e}"
    print(f"فشلت المجسات — تُؤرشف النتائج المنجزة (البطارية + المجسات الجزئية) قبل رفع الاستثناء")

# 7) الأرشفة الختامية (نجحت المجسات أم أخفقت) ثم الرفع إن كان ثمة فشل (لا إخفاق مخفي)
step("7) الأرشفة الختامية وتوثيق الجلسة")
meta = {
    "model_key": MODEL_KEY, "alias": cfg["alias"], "url": cfg["url"],
    "size_bytes": cfg["size_bytes"], "license": cfg["license"],
    "full_162": FULL_162, "n_ctx": N_CTX, "repo_sha": REPO_SHA or "main@HEAD",
    "battery_max_tokens": BATTERY_MAX_TOKENS, "probes_max_tokens": PROBES_MAX_TOKENS,
    "runner_checks": "v2.2 (دفعة 15 تتمة — تنقية ifm-think + قالب Jais + حقول أدلة + تسامح رقمي مضبوط)",
    "probes": "v1.3 (دفعة 15 ختام — تحذير جرعات مركّب)",
    "priority_order": PRIORITY, "license_check": license_check,
    "stage": "complete" if PROBES_ERROR is None else "probes-failed",
    "probes_error": PROBES_ERROR,
    "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "elapsed_min": round((time.time() - T0) / 60, 1),
}
archive(meta)

print("\n" + "=" * 70)
print(f"تم في {meta['elapsed_min']} دقيقة — الملفات:")
for p in sorted(glob.glob(os.path.join(OUT, "*"))):
    print("  -", os.path.basename(p))
print(f"\nالمضغوط: /kaggle/working/m2-results-{cfg['alias']}.zip")
print("الخطوة التالية: ألحق الملفات بـ evaluation/results/m2/ في المستودع (دليل التشغيل §6).")

if PROBES_ERROR is not None:
    raise RuntimeError(f"فشل مرحلة المجسات بعد الأرشفة — {PROBES_ERROR} "
                       "(نتائج البطارية والمجسات الجزئية مؤرشفة — لا فقد)")
