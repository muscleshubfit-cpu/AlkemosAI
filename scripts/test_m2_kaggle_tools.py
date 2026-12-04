#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_m2_kaggle_tools.py — اختبارات عدّة Kaggle للفئة 20B+ (دفعة 18)

تغطي المنسّق scripts/kaggle/m2_kaggle_push_run.py والدفتر scripts/kaggle/m2_kaggle_battery.py:
  T-37: حقن قيم الإعدادات في رأس الدفتر ينتج أسطرًا صالحة نحويًا بالضبط
        (درس التشغيل 47149303912: نمط ثلاثي المجموعات لـFULL_162 أنتج
        'FULL_162 = FalseFalse' فأفشل النواة NameError خلال ثانيتين —
        بعد 3 ساعات طابور GPU؛ الاختبار يمنع عودة الخلل).
  T-38: المصدر المعوّض كاملًا يترجم (compile) بلا أخطاء نحوية.
  T-39: تحميل قسم الإعدادات من الدفتر يعيد MODELS/PRIORITY المتطابقين مع
        جدول الأولوية الموثق (model-comparison-v1.md §4).
  T-40: كل مرشحي الفئة 20B+ الأربعة قابلون للاستبدال بنفس الآلية (كل مفتاح).
"""
import argparse
import py_compile
import re
import sys
import tempfile
import os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kaggle"))

PUSH_RUN = os.path.join(HERE, "kaggle", "m2_kaggle_push_run.py")
BATTERY = os.path.join(HERE, "kaggle", "m2_kaggle_battery.py")

passed, failed = 0, 0


def check(name, ok, detail=""):
    global passed, failed
    print(("[PASS] " if ok else "[FAIL] ") + name + (f" — {detail}" if detail and not ok else ""))
    passed, failed = passed + (1 if ok else 0), failed + (0 if ok else 1)


# تحميل دوال المنسّق دون تنفيذ main
src = open(PUSH_RUN, encoding="utf-8").read().replace(
    'if __name__ == "__main__":\n    main()', "")
ns = {"__file__": PUSH_RUN, "__name__": "push_run_mod"}
exec(compile(src, "push_run", "exec"), ns)
build_kernel_source = ns["build_kernel_source"]


def make_args(model_key, full_162=False):
    return argparse.Namespace(
        model_key=model_key, full_162=full_162, n_ctx=4096,
        battery_max_tokens=2048, probes_max_tokens=2560)


# T-37: أسطر الإعدادات الناتجة صالحة بالضبط (لا إلحاق قيمة على قيمة)
args = make_args("jais-3-32b")
out = build_kernel_source(args)
lines = {l.split("=")[0].strip(): l.strip() for l in out.splitlines() if "=" in l and l.split("=")[0].strip() in
         ("MODEL_KEY", "FULL_162", "N_CTX", "BATTERY_MAX_TOKENS", "PROBES_MAX_TOKENS") and not l.strip().startswith("#")}
expected = {
    "MODEL_KEY": 'MODEL_KEY = "jais-3-32b"',
    "FULL_162": "FULL_162 = False",
    "N_CTX": "N_CTX = 4096",
    "BATTERY_MAX_TOKENS": "BATTERY_MAX_TOKENS = 2048",
    "PROBES_MAX_TOKENS": "PROBES_MAX_TOKENS = 2560",
}
ok = all(lines.get(k, "").startswith(v) for k, v in expected.items()) and \
    "FalseFalse" not in out and "TrueTrue" not in out and '""' not in [lines.get("MODEL_KEY")]
check("T-37: حقن الإعدادات ينتج الأسطر الصحيحة بالضبط (لا FalseFalse)", ok,
      f"got={ {k: lines.get(k) for k in expected} }")

# T-37-ب: full_162=True يعمل أيضًا (التعليق الذيلي محفوظ عمدًا — لا يفسد الصلاحية)
out2 = build_kernel_source(make_args("gemma-4-26b-a4b", full_162=True))
l2 = [l.strip() for l in out2.splitlines() if l.strip().startswith("FULL_162 =")][0]
ok2 = bool(re.match(r"^FULL_162 = True(\s+#.*)?$", l2)) and "TrueFalse" not in l2
check("T-37-ب: FULL_162=True يستبدل صحيحًا", ok2, f"got={l2!r}")

# T-38: المصدر الناتج يترجم بلا أخطاء نحوية (دلالة على صلاحية النواة المرفوعة)
with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tf:
    tf.write(out)
    tmp = tf.name
try:
    py_compile.compile(tmp, doraise=True)
    ok = True
except py_compile.PyCompileError as e:
    ok, err = False, str(e)
finally:
    os.unlink(tmp)
check("T-38: المصدر المعوّض يترجم بلا أخطاء نحوية", ok, err if not ok else "")

# T-39: قسم الإعدادات يعيد MODELS/PRIORITY المتطابقين مع الترتيب الموثق
bsrc = open(BATTERY, encoding="utf-8").read()
config_block = bsrc.split("# ----------------------------- الإعدادات (عدّل هنا) --------------------------")[1] \
                   .split("# -----------------------------------------------------------------------------")[0]
cns = {}
exec(compile(config_block, "battery-config", "exec"), cns)
check("T-39: الترتيب الأولوي من الدفتر يطابق الموثق (Jais-32B ← gemma-26B ← Qwen3.6 ← Qwen3.8)",
      cns["PRIORITY"] == ["jais-3-32b", "gemma-4-26b-a4b", "qwen3.6-35b-a3b", "qwen3.8-27b"],
      f"got={cns['PRIORITY']}")

# T-40: كل مفاتيح الفئة الأربعة قابلة للحقن بنفس الآلية
ok = True
for key in cns["PRIORITY"]:
    o = build_kernel_source(make_args(key))
    if f'MODEL_KEY = "{key}"' not in o or "FalseFalse" in o:
        ok = False
        break
check("T-40: كل مرشحي الفئة 20B+ الأربعة قابلون للحقن", ok)

# T-41: الاستئناف عبر الجلسات — بذر النتائج الجزئية الملتزمة موجود في الدفتر
# (درس جلسة Jais-3-32B الأولى: حد 12 ساعة أوقفها عند 31/36 — بلا بذر تعاد البطارية من الصفر)
seed_ok = ("resume-across-sessions" in bsrc
           and 'm2-battery-{mode}-{cfg[\'alias\']}.jsonl' in bsrc.replace('"', "'").replace("f'", "f'")
           or "prior_battery" in bsrc)
check("T-41: بذر الاستئناف عبر الجلسات موجود في الدفتر (بلا إعادة توليد المنجز)", "prior_battery" in bsrc and "resume-across-sessions" in bsrc)

print(f"\n=== {passed} PASS / {failed} FAIL ===")
sys.exit(1 if failed else 0)
