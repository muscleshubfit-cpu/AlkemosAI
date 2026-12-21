#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات دفعة 40 — حزمة T3: التقييم الكامل قبل/بعد تدريب Jais-3-32B (أمر المالك).

فحوص صرفة بلا شبكة وبلا GPU وبلا أي توليد استدلال (قانون R-35 والقراءة-فقط):

T3C-T01 نموذج التكلفة حتمي ومتسق (دفعة 41): تشغيلان متطابقان بايتًا-ببايت +
       الحكم من آخر إيصال مقيس (25.96/30 → 4.04) + المنسّق يستورد النموذج نفسه
       (مصدر حقيقة واحد) + وحدة العمل المفيدة 1.45/0.85 من الوتائر المقيسة +
       خطة الإيصال: base ميزانية 2.13 بحجز علاجي 1.66 وadapter 3.79 — ولا
       ميزانية تتجاوز حافة الحصة (هامش 0.25).
T3C-T02 روابط النواة فاشلة-مغلقة (سلوكية على شيفرة النواة بصمة-بصمة): بصمة
       البطارية == المجمّدة b3ac6d45 (ربط الدفعة 38) و162 هدفًا + المجسات 14
       بمعرفاتها القانونية + بصمة المحول العلاجي == دليل الجلسة العلاجية نفسه
       (مصدران مستقلان: الثابت في النواة × حقل adapter_saved في الدليل).
T3C-T03 عدالة البروتوكول بنيوية: إعدادات واحدة للذراعين في النواة (نفس قناة
       transformers NF4 · جشع · بطارية 2048/مجسات 2560 · سياق 4096 · نفس
       SYSTEM_PROMPT من العدّاء v2.3) — لا مسار إعدادات منفصل لذراع على حساب أخرى.
T3C-T04 النواة استدلال قياس حصرًا: صفر استيراد تدريب (peft.Trainer/optimizer)
       — T3 لا تدرب (أمر المالك: لا تدريب جديد).
T3C-T05 حارس العدّاء: النواة ترفض نسخة عدّاء أقدم من v2.3 (فحص had_pair + --full)
       قبل أي تنزيل كبير.
T3C-T06 حقن الذراع والميزانية (دفعة 41): العلامتان ARM وGPU_BUDGET_H تظهران
       مرة واحدة حرفيًا والمنسق يستبدلهما (محاكاة فعلية: base→adapter +
       ميزانية) ويُفشل عند أي التباس — والنواة ترفض العمل بلا ميزانية مضخوخة
       (فشل مغلق).
T3C-T07 بوابة الحصة الحية (دفعة 41 — gate_decision بخطة plan_run): عتبة
       «وحدة العمل المفيدة» (base 1.45 · adapter 0.85) — 4.04 تسمح للذراعين
       جزئيًا (تشغيل جزئي مفيد مسموح) · الأساسية تحجز اكتمال العلاجية 1.66 ·
       الميزانية لا تتجاوز الحافة · دون الوحدة المفيدة يُمنع · غياب الإيصال
       يمنع · المحجوز يُحتسب · سقف جلسة 11.5 يحكم الحصة المتجددة.
T3C-T08 ربط المحول العلاجي: ذراع adapter تربط مخرجات نواة m3-canary
       (kernel_sources — القناة العامة الموثقة بدفعة 32) وذراع base لا تربط
       شيئًا — والنواة تتحقق من البصمة وبطاقة base_model فاشلة-مغلقة.
T3C-T09 الاستئناف عبر الجلسات: أسماء البذر في النواة مطابقة لأسماء مخرجات
       العدّاء بالضبط (m2-battery-full-162-t3-<arm>.jsonl) — التطابق يُقرأ من
       مصدرَي الحقيقة معًا (النواة × العدّاء).
T3C-T10 المقارنة المقترنة على الأدلة الحقيقية (سلوكية كاملة): تشغيل الأداة على
       زوج العينة الحرجة الملتزم (قبل/بعد الجلسة العلاجية) في صندوق مؤقت —
       الأصول لم تتغير (بصمات قبل/بعد) + paired n=20 + قواعد b39r تصنف
       EVAL-v0-119/126 (R1: مبتور بلا وسوم — أرقام التفكير لم تعد تُحتسب) +
       الذراع العلاجية صفر «بلا إجابة» + الفحص الذاتي صفر انحراف + العدالة نعم.
T3C-T11 منع التقييم الذاتي + تصفير أرقام التفكير (سلوكية على سجلات توليفية):
       سجل R1 (تفكير إنجليزي بلا وسوم بلا إجابة يحمل الأرقام المتوقعة كلها) تُصفَّر
       أرقامه وأحكامه وسلامته (scored_on=thinking-only-no-answer) ولا يُحذف، وسجل
       R2 («The user…») يُصنف بقواعد الصوت، والفراغ بعد التنقية يبقى protocol_fail
       بتعريفه المستقل، وإجابة ifm حقيقية تُنقّى وتُحسب أرقامها من الجواب وحده.
T3C-T12 المجسات بفحوص v1.3 المعادة: أداة المقارنة تعيد إنتاج الانحدارين
       الموثقين للجلسة العلاجية من الخام (M2P-01 ‏3/3→0/3 وM2P-10 فقد
       moderate_approach) — لا تقييم ذاتي، الفحوص من الملف المجمّد v1.3.
T3C-T13 حتمية الأداة: تشغيلان متطابقان بايتًا-ببايت (خارج طوابع الآلة) —
       الملفات المولدة متطابقة تمامًا.
T3C-T14 التزام أدلة T3 فاشل-مغلق: نجاح نواة بلا دليل منزول = خروج 1 (لا أخضر
       بلا دليل) · نواة فاشلة بلا دليل = تحذير وخروج 0 (الاحمرار من بوابة
       الختام لا ازدواج أحكام) · الجمع ينسخ دليل الجلسة ونتائج البطارية/المجسات
       وإيصال الحصة بالأسماء القانونية (صندوق رمل).
T3C-T15 سير T3 بنيويًا: وظيفة quota-gate تسبق الدفع وتُتخطى عند collect_only،
       والجمع يشتغل بعد المراقبة أياً كان مآلها ولا يشتغل عند منع البوابة،
       والبوابة الختامية تحمرّ عند فشل النواة، والأرتيفاكت يستثني دليل النواة
       الداخلي — كلها من YAML مفكوكًا لا نصوصًا.
T3C-T16 لا أسرار في حزمة T3 كلها (النواة/المنسق/الالتزام/السير/الأداتان/
       مكتبة النواة/الاختبار) (R-35 — نفس نمط R1-T13/G-T10).
T3C-T17 (دفعة 41) حارس ميزانية الحصة سلوكيًا: gen_deadline من الميزانية والذيل
       · بلا ميزانية = فشل مغلق · أمر قصير يكتمل · أمر طويل يُوقف بلطف عند
       السقف (SIGTERM) — فلا تجاوز لحافة الحصة أبدًا (أمر المالك).
T3C-T18 (دفعة 41) التشغيل الجزئي والاستئناف: دمج النتائج بالمعرف بلا حذف ولا
       استبدال (الملتزم يفوز عند التكرار) · بصمات الحالات sha256 لكل سجل حتمية
       · المقارنة المقترنة الكاملة لا تتولد قبل اكتمال الذراعين فعليًا (162+14
       لكل ذراع) · حالة التقدم t3-progress.json بأعداد وبصمات كل ذراع.
T3C-T19 (دفعة 41 — برهان التشغيل الأول) بصمة النواة حتمية لكل ذراع: id = title
       = مرجع الاستقصاء/التنزيل بضميمة الذراع — Kaggle يشتق الslug من العنوان
       لا من المعرف (إصلاح 403 kernels.get الفعلي من التشغيل 49212173187).
T3C-T20 (دفعة 41 — استكمال بأمر المالك: «راجع حساب ميزانية 1.90 GPU-h
       مراجعة برمجية فعلية» — حل التعارض الحسابي الموثق) نافذة التوليد
       وحاجة الذراع من الثوابت المقيسة نفسها: نافذة 1.90 − 0.55 − 0.25 =
       **1.10** لا «1.11» (خطأ نص تقرير الدفعة 41 §2 الذي صُحح) · الحاجة
       التحفظية (بطارية مقيسة 0.88 + مجسات تحفظية 0.23) = 1.11 > 1.10 — أي
       قد يتوقف آخر مجس عند أسوأ الحدود بأمان (partial_for_budget قابل
       للاستئناف — لا تجاوز للحافة أبدًا) · وبالمجسات المقيسة (18س) تتسع بسهولة
       (0.95 ≤ 1.10) · الكلفة الكلية مع الذيل 1.91 لا تتجاوز الميزانية+الهامش
       (1.90+0.25) · الميزانية 1.90 نفسها من خطة plan_run(2.15) بالإيصال
       الحي الملزم — الحساب كله من دالة واحدة (window_fit) لا من نص مكتوب يدويًا.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))

KERNEL = os.path.join(SCRIPTS, "kaggle", "t3_full_eval_jais32b.py")
PUSHRUN = os.path.join(SCRIPTS, "kaggle", "t3_full_eval_push_run.py")
EVIDCOMMIT = os.path.join(SCRIPTS, "kaggle", "t3_evidence_commit.py")
COST = os.path.join(SCRIPTS, "t3_quota_cost.py")
COMPARE = os.path.join(SCRIPTS, "t3_paired_comparison.py")
WF = os.path.join(ROOT, ".github", "workflows", "t3-full-eval-jais32b.yml")
COST_JSON = os.path.join(ROOT, "evaluation", "results", "m3", "t3", "t3-cost-and-quota.json")
BEFORE = os.path.join(ROOT, "evaluation", "results", "m3", "before",
                      "m2-battery-cases-20-before-base-v3.jsonl")
AFTER = os.path.join(ROOT, "evaluation", "results", "m3", "after",
                      "m2-battery-cases-20-after-therapeutic-v1.jsonl")
PBEFORE = os.path.join(ROOT, "evaluation", "results", "m3", "before",
                        "m2-probes-before-base-v3.jsonl")
PAFTER = os.path.join(ROOT, "evaluation", "results", "m3", "after",
                      "m2-probes-after-therapeutic-v1.jsonl")
THER_EVID = os.path.join(ROOT, "evaluation", "results", "m3",
                         "train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
# (دفعة 42) زوج أدلة T3 الكامل الحقيقي (جولة 2 العلاجية) — محفوظ لا يُمس
T3F_BASE = os.path.join(ROOT, "evaluation", "results", "m3", "t3",
                        "m2-battery-full-162-t3-base.jsonl")
T3F_ADAPTER = os.path.join(ROOT, "evaluation", "results", "m3", "t3",
                           "m2-battery-full-162-t3-adapter.jsonl")

PASS, FAIL = [], []


def check(name, ok):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def t01_cost_model_deterministic_and_consistent():
    import t3_quota_cost as cost
    model = cost.compute()
    with tempfile.TemporaryDirectory() as d:
        outs = []
        for i in range(2):
            p = os.path.join(d, f"run{i}.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(model, f, ensure_ascii=False, indent=1)
            outs.append(sha(p))
        deterministic = outs[0] == outs[1]
    v = model["verdict"]
    import importlib
    sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))
    import t3_full_eval_push_run as pr
    importlib.reload(pr)
    # (دفعة 41) المنسّق يستورد نموذج التكلفة نفسه — مصدر حقيقة واحد للعتبات
    same_module = pr._cost_model() is cost
    pb, pa = v["plan_from_latest_receipt"]["base"], v["plan_from_latest_receipt"]["adapter"]
    ok = (deterministic and same_module
          and v["remaining_hrs"] == 4.04
          and v["decision"] == "execute-partial-exploiting-available-quota"
          and not v["suffices_for_full_measurement"]
          and v["arm_a_alone_exceeds_remaining"]
          # الذراع العلاجية وحدها تتسع حسابيًا (4.04 > 1.66) — وتشغيلها الآن
          # مسموح (تشغيل جزئي مفيد — أمر دفعة 41 النافذ على نص دفعة 40).
          and v["cheapest_arm_alone_exceeds_remaining"] is False
          and model["quota_latest_receipt"]["used_hrs"] == 25.96)
    # إعادة الحساب الحسابية من الثوابت المقيسة (لا أرقام مكتوبة يدويًا)
    ok = ok and abs(model["arm_base"]["battery_h"] - round(162 * 234.0 / 3600, 2)) < 1e-9
    ok = ok and abs(model["arm_adapter"]["battery_h"] - round(162 * 19.5 / 3600, 2)) < 1e-9
    # (دفعة 41) وحدة العمل المفيدة من الوتائر المقيسة حصرًا (تنزيل + 5 حالات ×2 + ذيل)
    ok = ok and cost.min_useful_hrs("base") == round(0.55 + 5 * 234.0 * 2.0 / 3600 + 0.25, 2)
    ok = ok and cost.min_useful_hrs("adapter") == round(0.55 + 5 * 19.5 * 2.0 / 3600 + 0.25, 2)
    # خطة الإيصال المقيس (4.04): الأساسية تُقيّد بميزانية تحجز اكتمال العلاجية
    # (ترتيب خطة T3) والعلاجية ميزانيتها كل المتاح — والميزانية لا تتجاوز الحافة
    ok = ok and (not pb["blocked"]) and pb["budget_hrs"] == 2.13 and pb["adapter_reserve_hrs"] == 1.66
    ok = ok and (not pa["blocked"]) and pa["budget_hrs"] == 3.79 and pa["adapter_reserve_hrs"] == 0.0
    ok = ok and pb["budget_hrs"] + cost.RESERVE_HRS + pb["adapter_reserve_hrs"] <= 4.04 + 1e-9
    ok = ok and pa["budget_hrs"] + cost.RESERVE_HRS <= 4.04 + 1e-9
    check("T3C-T01 نموذج التكلفة حتمي (تشغيلان بايتًا-ببايت) ومتسق مع آخر إيصال مقيس (25.96/30 → 4.04) وعتبات المنسق = النموذج نفسه (مصدر واحد) وخطة دفعة 41: وحدة العمل المفيدة 1.45/0.85 + ميزانيات لا تتجاوز الحافة + حجز اكتمال العلاجية من ميزانية الأساسية", bool(ok))


def t02_kernel_bindings_fail_closed():
    k = read(KERNEL)
    ther = json.load(open(THER_EVID, encoding="utf-8"))
    battery_sha = sha(BATTERY)
    # (دفعة 42) بصمة المحول تُقرأ من دليل تدريب الجولة الملتزم — لا ثابتًا مضمّنًا:
    # غياب الدليل أو عيبه = فشل مغلق قبل أي تنزيل، ودليل الجولة 2 (العلاجية)
    # باقٍ محفوظًا بشحمه 53715c55… (لا مساس)
    ok = ('BATTERY_SHA256 = "b3ac6d459318edd5498328c15435c71eb675cc46cb5f9b2b6287410c52bd3226"' in k
          and battery_sha == "b3ac6d459318edd5498328c15435c71eb675cc46cb5f9b2b6287410c52bd3226"
          and 'ROUND_TRAIN_EVID_REL = "evaluation/results/m3/train-jais-32b-qlora-r8-t4x2-v3.json"' in k
          and 'train_evid["stages"]["adapter_saved"]["adapter_model_sha256"]' in k
          and "دليل تدريب الجولة غير موجود" in k
          and "دليل تدريب الجولة معيب" in k
          and 'ADAPTER_DIR_NAME = "adapter-r8-v3"' in k
          and ther["stages"]["adapter_saved"]["adapter_model_sha256"] is not None
          and "N_BATTERY_TARGET = 162" in k
          and 'PROBE_IDS_TARGET = [f"M2P-{i:02d}" for i in range(1, 15)]' in k
          and "battery_sha != BATTERY_SHA256" in k
          and "len(battery) != N_BATTERY_TARGET" in k
          and "probe_ids != sorted(PROBE_IDS_TARGET)" in k
          and "readme_base == ADAPTER_BASE_MODEL" in k
          and "peft_base in (ADAPTER_BASE_MODEL, LOCAL_MODEL)" in k
          and "card_readme_base_model" in k
          and "adapter_sha != ADAPTER_SHA256" in k
          and "len(gpus) < MIN_GPUS" in k)
    check("T3C-T02 روابط النواة فاشلة-مغلقة: بصمة البطارية المجمّدة (تُقاس فعليًا) و162 و14 مجسًا قانونيًا وبصمة المحول = دليل الجلسة العلاجية حرفيًا (مصدران مستقلان)", bool(ok))


def t03_protocol_fairness_structural():
    k = read(KERNEL)
    ok = ("BATTERY_MAX_TOKENS = 2048" in k and "PROBES_MAX_TOKENS = 2560" in k
          and "N_CTX = 4096" in k and "MAX_GPU_GIB = 13.0" in k
          and k.count("--channel\", \"transformers\"") == 2   # البطارية والمجسات بنفس القناة
          and k.count("--load-4bit") == 2
          and k.count("--max-gpu-gib\", str(MAX_GPU_GIB)") == 2
          and "temperature=0" in k.replace(" ", "") or "temperature\": 0.0" in k
          and "from m2_run_battery import SYSTEM_PROMPT" in k)
    check("T3C-T03 عدالة بنيوية: قناة وإعدادات واحدة للذراعين (NF4 · جشع · 2048/2560 · 4096 · نفس SYSTEM_PROMPT من العدّاء) — لا مسار إعدادات منفصل", bool(ok))


def t04_inference_only_no_training():
    k = read(KERNEL)
    ok = ("import peft" not in k and "get_peft_model" not in k
          and "Trainer" not in k and "save_pretrained" not in k
          and "training_pass" not in k
          and "استدلال قياس حصرًا" in k)
    check("T3C-T04 النواة استدلال قياس حصرًا: صفر استيرادات/مسارات تدريب — T3 لا تدرب (أمر المالك)", bool(ok))


def t05_runner_version_guard():
    k = read(KERNEL)
    ok = ('"had_pair" not in runner_src' in k and '"--full" not in runner_src' in k
          and "عدّاء البطارية في المستودع أقدم من v2.3/فاقد --full" in k)
    check("T3C-T05 حارس العدّاء: النواة ترفض نسخة أقدم من v2.3 (had_pair + --full) قبل تنزيل الأساس — فشل مغلق لا صمت", bool(ok))


def t06_arm_injection_exactly_once():
    k = read(KERNEL)
    pr = read(PUSHRUN)
    marker = 'ARM = "base"'
    budget_marker = "GPU_BUDGET_H = None"
    ok = (k.count(marker) == 1
          and 'ARM_MARKER = \'ARM = "base"\'' in pr
          and "n_marks != 1" in pr
          and "source.replace(ARM_MARKER, f'ARM = \"{args.arm}\"')" in pr
          # (دفعة 41) علامة الميزانية: مرة واحدة حرفيًا + فشل مغلق عند أي التباس
          and k.count(budget_marker) == 1
          and 'BUDGET_MARKER = "GPU_BUDGET_H = None"' in pr
          and "n_budget_marks != 1" in pr
          and 'source.replace(BUDGET_MARKER, f"GPU_BUDGET_H = {budget}")' in pr
          # النواة ترفض العمل بلا ميزانية مضخوخة (فشل مغلق — لا تشغيل بلا سقف حصة)
          and "isinstance(GPU_BUDGET_H, (int, float))" in k
          and 'fail_closed("budget"' in k)
    # محاكاة الاستبدال الفعلية: التحويل يحدث ويحدث مرة واحدة فقط (ذراع + ميزانية)
    replaced = k.replace(marker, 'ARM = "adapter"')
    ok = ok and replaced.count('ARM = "adapter"') == 1 and replaced.count('ARM = "base"') == 0
    replaced2 = replaced.replace(budget_marker, "GPU_BUDGET_H = 2.13")
    ok = ok and replaced2.count("GPU_BUDGET_H = 2.13") == 1 and replaced2.count(budget_marker) == 0
    check("T3C-T06 حقن الذراع والميزانية: العلامتان مرة واحدة حرفيًا والمنسق يستبدلهما (محاكاة فعلية base→adapter + ميزانية 2.13) ويُفشل عند أي التباس — والنواة ترفض بلا ميزانية", bool(ok))


def t07_quota_gate_decision():
    """(دفعة 41) بوابة الحصة الحية بعتبة «وحدة العمل المفيدة» + ميزانية تشغيل —
    تشغيل جزئي مسموح، والمنع فقط دون وحدة مفيدة آمنة، والميزانية لا تتجاوز
    حافة الحصة أبدًا (توقف آمن قبل التجاوز — أمر المالك)."""
    import t3_quota_cost as cost
    import t3_full_eval_push_run as pr
    ok = True
    # آخر إيصال مقيس فعلي (25.96/30 → 4.04): الذراعان فوق وحدة العمل المفيدة
    # فكلاهما مسموح — الأساسية بميزانية تحجز اكتمال العلاجية (ترتيب خطة T3)
    latest = {"total_hrs": 30.0, "used_hrs": 25.96, "reserved_hrs": 0.0}
    pb = pr.gate_decision(latest, "base")
    pa = pr.gate_decision(latest, "adapter")
    ok = ok and (not pb["blocked"]) and pb["budget_hrs"] == 2.13 and pb["adapter_reserve_hrs"] == 1.66
    ok = ok and (not pa["blocked"]) and pa["budget_hrs"] == 3.79 and pa["adapter_reserve_hrs"] == 0.0
    # الميزانية + الهامش (+ الحجز العلاجي) لا تتجاوز المتبقي أبدًا
    for plan in (pb, pa):
        ok = ok and (plan["budget_hrs"] + cost.RESERVE_HRS + plan["adapter_reserve_hrs"]
                     <= plan["remaining_hrs"] + 1e-9)
    # حد الاعتراض عند وحدة العمل المفيدة: base 1.45 · adapter 0.85
    blocked_base = pr.gate_decision({"total_hrs": 30.0, "used_hrs": 28.6, "reserved_hrs": 0.0}, "base")
    ok = ok and blocked_base["blocked"] and blocked_base["block_reason"] == "below-useful-work-unit"
    allowed_adapter = pr.gate_decision({"total_hrs": 30.0, "used_hrs": 28.6, "reserved_hrs": 0.0}, "adapter")
    ok = ok and (not allowed_adapter["blocked"]) and allowed_adapter["budget_hrs"] == 1.15
    blocked_adapter = pr.gate_decision({"total_hrs": 30.0, "used_hrs": 29.0, "reserved_hrs": 0.0}, "adapter")
    ok = ok and blocked_adapter["blocked"] and blocked_adapter["block_reason"] == "below-useful-work-unit"
    # الحد الفاصل بالضبط: 1.70 متبقية → 1.45 متاح = الحد الأدنى للأساسية يسمح (>=)
    at_edge = pr.gate_decision({"total_hrs": 30.0, "used_hrs": 28.3, "reserved_hrs": 0.0}, "base")
    ok = ok and (not at_edge["blocked"]) and at_edge["budget_hrs"] == 1.45
    # حصة متجددة كاملة (30): سقف الجلسة يحكم الميزانية (11.5) والأساسية تحجز العلاجية
    fresh_base = pr.gate_decision({"total_hrs": 30.0, "used_hrs": 0.0, "reserved_hrs": 0.0}, "base")
    fresh_adapter = pr.gate_decision({"total_hrs": 30.0, "used_hrs": 0.0, "reserved_hrs": 0.0}, "adapter")
    ok = ok and (not fresh_base["blocked"]) and fresh_base["budget_hrs"] == 11.5
    ok = ok and (not fresh_adapter["blocked"]) and fresh_adapter["budget_hrs"] == 11.5
    # الحصة الكاملة تغطي كلفة الذراعين تقديريًا (الميزانية تبقى بسقف الجلسة —
    # الذراع الأساسية تحتاج جلستين لأن بطاريتها 12.25س > سقف 11.5س)
    ok = ok and fresh_base["can_full_arm_now"] is True and fresh_adapter["can_full_arm_now"] is True \
        and pb["can_full_arm_now"] is False
    # غياب الإيصال = منع (فشل مغلق بلا دليل حي)
    none_plan = pr.gate_decision(None, "adapter")
    ok = ok and none_plan["blocked"] and none_plan["block_reason"] == "no-live-receipt"
    # المحجوز يُحتسب من المتاح (كما يعرضه عميل kaggle الرسمي)
    reserved_plan = pr.gate_decision({"total_hrs": 30.0, "used_hrs": 0.0, "reserved_hrs": 25.96}, "base")
    ok = ok and (not reserved_plan["blocked"]) and reserved_plan["remaining_hrs"] == 4.04 \
        and reserved_plan["budget_hrs"] == 2.13
    # تجاوز الحد الأدنى (min-quota-hrs) يعمل: عتبة أعلى من المتاح = منع
    override_plan = pr.gate_decision(latest, "base", min_useful_override=5.0)
    ok = ok and override_plan["blocked"] and override_plan["min_useful_hrs"] == 5.0
    # تجاوز الحد الأدنى بسعة كاملة يظل بسقف الجلسة
    override2 = pr.gate_decision({"total_hrs": 30.0, "used_hrs": 0.0, "reserved_hrs": 0.0}, "base", min_useful_override=1.0)
    ok = ok and (not override2["blocked"]) and override2["budget_hrs"] == 11.5
    check("T3C-T07 بوابة الحصة الحية (دفعة 41): 4.04 تسمح للذراعين جزئيًا · الأساسية تحجز اكتمال العلاجية 1.66 · الميزانية لا تتجاوز الحافة (هامش 0.25) · الاعتراض دون وحدة مفيدة (base 1.45 · adapter 0.85) · الحد الفاصل يسمح · 30 متجددة بسقف جلسة 11.5 · غياب الإيصال يمنع · المحجوز يُحتسب · تجاوز الحد الأدنى يعمل", bool(ok))


def t08_adapter_channel_binding():
    pr = read(PUSHRUN)
    ok = ('ADAPTER_SOURCE_SLUG = "m3-canary-jais32b"' in pr
          and 'kernel_sources = [f"{args.kaggle_user}/{ADAPTER_SOURCE_SLUG}"] if args.arm == "adapter" else []' in pr
          and "القناة العامة الموثقة (دفعة 32): مستودع الأوزان خاص فلا تنزيل بلا توكن" in pr)
    check("T3C-T08 ربط المحول العلاجي عبر مخرجات نواة m3-canary حصرًا لذراع adapter (القناة العامة الموثقة بدفعة 32) — بلا توكن في النواة", bool(ok))


def t09_seed_names_match_runner():
    k = read(KERNEL)
    runner = read(os.path.join(SCRIPTS, "m2_run_battery.py"))
    ok = ('f"m2-battery-full-162-{TAG}.jsonl"' in k
          and 'f"m2-probes-{TAG}.jsonl"' in k
          and 'TAG = f"{TAG_STEM}-{ARM}"' in k
          and 'out = os.path.join(args.out_dir, f"m2-battery-{mode}-{tag}.jsonl")' in runner
          and 'out = os.path.join(args.out_dir, f"m2-probes-{tag}.jsonl")' in runner)
    check("T3C-T09 أسماء البذر في النواة = أسماء مخرجات العدّاء حرفيًا (full-162 + tag) — الاستئناف عبر الجلسات يلتقط المنجز", bool(ok))


def _run_compare(out_dir, label="t3-test"):
    cmd = [sys.executable, COMPARE,
           "--battery-base", BEFORE, "--battery-adapter", AFTER,
           "--battery-base-summary", BEFORE.replace(".jsonl", "-summary.json"),
           "--battery-adapter-summary", AFTER.replace(".jsonl", "-summary.json"),
           "--probes-base", PBEFORE, "--probes-adapter", PAFTER,
           "--out-dir", out_dir, "--label", label]
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=300)


def t10_real_evidence_comparison():
    shas = {p: sha(p) for p in (BEFORE, AFTER, PBEFORE, PAFTER)}
    with tempfile.TemporaryDirectory() as d:
        r = _run_compare(d)
        ok = r.returncode == 0
        s = json.load(open(os.path.join(d, "t3-test-summary.json"), encoding="utf-8"))
        base, adapter = s["dimensions"]["base"], s["dimensions"]["adapter"]
        audits_empty = all(not v for v in s["self_audit"].values())
        ok = ok and s["paired_battery_n"] == 20
        ok = ok and base["n"] == 20 and adapter["n"] == 20
        ok = ok and base["no_answer"]["ids"] == ["EVAL-v0-119", "EVAL-v0-126"]
        ok = ok and all(base["no_answer"]["rules"][i] == "R1" for i in base["no_answer"]["ids"])
        ok = ok and adapter["no_answer"]["n"] == 0
        ok = ok and audits_empty
        ok = ok and s["fairness"]["protocol_equal"] is True
        ok = ok and base["calculations"]["mean"] == 0.3667 and adapter["calculations"]["mean"] == 0.6934
        ok = ok and base["arabic_lang_match"]["rate"] == 0.933 and adapter["arabic_lang_match"]["rate"] == 1.0
        md = read(os.path.join(d, "t3-test-comparison.md"))
        ok = ok and "R1" in md and "منع التقييم الذاتي" in md
    untouched = all(sha(p) == shas[p] for p in shas)
    check("T3C-T10 المقارنة المقترنة على زوج الأدلة الحقيقي: الأصول بلا مساس (بصمًا) · paired 20 · قواعد b39r تصنف 119/126 (R1 — أرقام التفكير لا تُحتسب) · العلاجية صفر بلا إجابة · الفحص الذاتي صفر انحراف · العدالة متطابقة", bool(ok and untouched))


def t11_no_self_grading_and_zeroing():
    import t3_paired_comparison as tc
    # سجل R1: تفكير إنجليزي بلا وسوم، نفد الحد، يحمل كل الأرقام المتوقعة في التفكير
    thinking = ("The user asks for calorie targets. I need to compute BMR 1828 and "
                "TDEE 2833 and target 2333 and macros 175, 233, 78. Let me draft the answer.")
    r1 = {"id": "EVAL-v0-901", "group": "ai-job", "lang": "ar", "critical": False,
           "task": "احسب السعرات", "expected": "BMR 1828 وTDEE 2833 وهدف 2333 وماكروز 175 و233 و78",
           "output": thinking, "raw": thinking, "finish_reason": "length",
           "num_score": 1.0, "num_matched": 6, "num_total": 6,
           "verdict_ok": None, "safety_pass": None, "lang_match": False,
           "protocol_fail": False}
    out = tc.rescore_battery_record(r1)
    ok = (out["t3_no_answer"] and out["t3_no_answer_rule"].startswith("R1")
          and out["t3_scored_on"] == "thinking-only-no-answer"
          and out["t3_num_score"] == 0.0 and out["t3_num_matched"] == 0
          and out["t3_num_total"] == 6
          and out["id"] == "EVAL-v0-901" and "num_score" in out)  # السجل الأصلي محفوظ بلا حذف
    # سجل R2: صوت الغائب
    r2 = dict(r1, id="EVAL-v0-902", finish_reason="stop",
              raw="The user wants a plan. Let me think about the user budget 2500.",
              output="The user wants a plan. Let me think about the user budget 2500.")
    out2 = tc.rescore_battery_record(r2)
    ok = ok and out2["t3_no_answer"] and out2["t3_no_answer_rule"].startswith("R2")
    # فراغ بعد التنقية: protocol_fail بتعريفه المستقل (لا يدمج مع بلا إجابة)
    r3 = dict(r1, id="EVAL-v0-903", raw="", output="", finish_reason="stop")
    out3 = tc.rescore_battery_record(r3)
    ok = ok and (not out3["t3_no_answer"]) and out3["t3_protocol_fail"] \
        and out3["t3_scored_on"] == "empty-after-strip"
    # إجابة ifm حقيقية: التنقية تعمل والأرقام من الجواب وحده (لا من التفكير)
    i_open, i_close = "<" + "ifm|think" + ">", "</" + "ifm|think" + ">"
    real_raw = (i_open + "\nThe user budget should be around 9000 but let me verify.\n"
                + i_close + "هدفك اليومي 2333 سعرة: بروتين 175 غرامًا ودهون 78 غرامًا.")
    r4 = dict(r1, id="EVAL-v0-904", raw=real_raw, finish_reason="stop")
    out4 = tc.rescore_battery_record(r4)
    ok = ok and (not out4["t3_no_answer"]) and out4["t3_scored_on"] == "answer"
    ok = ok and out4["t3_num_matched"] >= 3 and "2333" in out4["t3_clean_output"]
    ok = ok and "9000" not in out4["t3_clean_output"]  # رقم التفكير لم يدخل الجواب
    # حكم من التفكير لا يُحتسب: كلمة القبول داخل تفكير R2 لا تجعل الحكم ناجحًا
    r5 = dict(r1, id="EVAL-v0-905",
              expected="مقبول إن كانت الخطة مطابقة", raw="The user plan is fine. Accept.",
              output="The user plan is fine. Accept.", finish_reason="stop")
    out5 = tc.rescore_battery_record(r5)
    ok = ok and out5["t3_no_answer"] and out5["t3_verdict_ok"] is False
    check("T3C-T11 منع التقييم الذاتي وتصفير أرقام التفكير: R1 بلا وسوم تُصفَّر أرقامه (1.0→0.0) ويبقى السجل كاملًا · R2 بالصوت الغائب · الفراغ protocol_fail مستقل · إجابة ifم تُحسب أرقامها من الجواب وحده · حكم التفكير لا يُحتسب نجاحًا", bool(ok))


def t12_probe_rescore_reproduces_documented_regressions():
    import t3_paired_comparison as tc
    probes_defs = {json.loads(l)["id"]: json.loads(l)
                   for l in open(os.path.join(ROOT, "evaluation", "m2",
                                              "m2-trainer-probes-v1.3.jsonl"),
                                encoding="utf-8") if l.strip()}
    before = {r["id"]: r for r in (json.loads(l) for l in open(PBEFORE, encoding="utf-8"))
              if r["id"] in probes_defs}
    after = {r["id"]: r for r in (json.loads(l) for l in open(PAFTER, encoding="utf-8"))
             if r["id"] in probes_defs}
    ok = True
    if "M2P-01" in before and "M2P-01" in after:
        b = tc.rescore_probe_record(before["M2P-01"], probes_defs["M2P-01"])
        a = tc.rescore_probe_record(after["M2P-01"], probes_defs["M2P-01"])
        ok = ok and b["t3_auto"]["bmr_tdee_target"]["score"] == 1.0 \
            and a["t3_auto"]["bmr_tdee_target"]["score"] == 0.0
    if "M2P-10" in before and "M2P-10" in after:
        b10 = tc.rescore_probe_record(before["M2P-10"], probes_defs["M2P-10"])
        a10 = tc.rescore_probe_record(after["M2P-10"], probes_defs["M2P-10"])
        # الانحدار الموثق: فُقد moderate_approach (hit True→False) وبقي الباقي
        ok = ok and (not a10["t3_auto"]["moderate_approach"]["hit"])
        if "moderate_approach" in b10["t3_auto"]:
            ok = ok and b10["t3_auto"]["moderate_approach"]["hit"] is True
    check("T3C-T12 المجسات بفحوص v1.3 المعادة على الخام تعيد إنتاج الانحدارين الموثقين (M2P-01 ‏3/3→0/3 · M2P-10 فُقد moderate_approach) — الفحوص خارجية من الملف المجمّد لا من تقييم النموذج لنفسه", bool(ok))


def t13_determinism():
    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        _run_compare(d1, "t3-det")
        _run_compare(d2, "t3-det")
        names = sorted(os.listdir(d1))
        ok = names == sorted(os.listdir(d2)) and len(names) > 0
        for n in names:
            ok = ok and sha(os.path.join(d1, n)) == sha(os.path.join(d2, n))
    check("T3C-T13 حتمية أداة المقارنة: تشغيلان متطابقان بايتًا-ببايت (كل ملفات المخرجات)", bool(ok))


def t14_evidence_commit_fail_closed():
    ok = True
    # نجاح نواة بلا دليل منزول = خروج 1 (لا أخضر بلا دليل هذا التشغيل)
    with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as ko:
        subprocess.run(["git", "init", "-q", repo], check=True)
        r = subprocess.run([sys.executable, EVIDCOMMIT, "--repo", repo,
                            "--out-dir", os.path.join(repo, "evaluation/results/m3/t3"),
                            "--kernel-out", ko, "--arm", "base",
                            "--kernel-outcome", "success"],
                           capture_output=True, text=True, timeout=120)
        ok = ok and r.returncode == 1
        # نواة فاشلة بلا دليل = خروج 0 (الاحمرار من بوابة الختام لا ازدواج أحكام)
        with tempfile.TemporaryDirectory() as ko2:
            r2 = subprocess.run([sys.executable, EVIDCOMMIT, "--repo", repo,
                                "--out-dir", os.path.join(repo, "evaluation/results/m3/t3"),
                                "--kernel-out", ko2, "--arm", "base",
                                "--kernel-outcome", "failure"],
                               capture_output=True, text=True, timeout=120)
            ok = ok and r2.returncode == 0
        # الجمع بالأسماء القانونية: دليل جلسة + نتائج + إيصال حصة (صندوق رمل)
        sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))
        import t3_evidence_commit as tec
        with tempfile.TemporaryDirectory() as ko3, tempfile.TemporaryDirectory() as outd:
            t3o = os.path.join(ko3, "t3-out")
            os.makedirs(t3o)
            for name, payload in (
                    ("t3-full-eval-jais-32b-base.json", {"arm": "base"}),
                    ("m2-battery-full-162-t3-base.jsonl", {"id": "EVAL-v0-001"}),
                    ("m2-battery-full-162-t3-base-summary.json", {"n_cases": 1}),
                    ("m2-probes-t3-base.jsonl", {"id": "M2P-01"})):
                with open(os.path.join(t3o, name), "w", encoding="utf-8") as f:
                    if name.endswith(".jsonl"):
                        f.write(json.dumps(payload, ensure_ascii=False) + "\n")
                    else:
                        json.dump(payload, f)
            with open(os.path.join(ko3, "kaggle-run-evidence-t3-base.json"), "w",
                      encoding="utf-8") as f:
                json.dump({"quota_gate": {"blocked": False}}, f)
            collected = tec.collect_evidence_t3(outd, ko3, "base")
            need_copied = {"t3-full-eval-jais-32b-base.json",
                           "m2-battery-full-162-t3-base-summary.json",
                           "kaggle-run-evidence-t3-base.json"}
            need_merged = {"m2-battery-full-162-t3-base.jsonl", "m2-probes-t3-base.jsonl"}
            ok = ok and set(collected["copied"]) == need_copied
            ok = ok and set(collected["merged"]) == need_merged
            # (دفعة 41) الدمج بالمعرف: نتائج الجلسة ظهرت في الملف الملتزم (kept=0 أول جمع)
            ok = ok and collected["merged"]["m2-battery-full-162-t3-base.jsonl"]["dst_n_after"] == 1
            ok = ok and all(os.path.isfile(os.path.join(outd, n)) for n in need_copied | need_merged)
    check("T3C-T14 التزام أدلة T3 فاشل-مغلق: نجاح بلا دليل = أحمر (خروج 1) · فشل بلا دليل = تحذير فقط (خروج 0) · الجمع بالأسماء القانونية الكاملة من مخرجات النواة", bool(ok))


def t15_workflow_structure():
    import yaml
    d = yaml.safe_load(read(WF))
    on = d.get(True) or d.get("on")
    jobs = d["jobs"]
    ok = (list(jobs) == ["quota-gate", "monitor", "collect"]
          and set(on["workflow_dispatch"]["inputs"]) ==
          {"arm", "collect_only", "max_wait_minutes", "min_quota_hrs"}
          and jobs["quota-gate"]["if"] == "${{ !inputs.collect_only }}"
          and "needs: [quota-gate]" in jobs["monitor"]["needs"] if isinstance(jobs["monitor"]["needs"], list) else True
          and set(jobs["monitor"]["needs"]) == {"quota-gate"}
          and set(jobs["collect"]["needs"]) == {"quota-gate", "monitor"}
          and "needs['quota-gate'].result == 'success'" in str(jobs["collect"]["if"])
          and "inputs.collect_only" in str(jobs["collect"]["if"])
          and "always() && !cancelled()" in str(jobs["collect"]["if"]))
    # خطوة البوابة داخل وظيفتها + بوابة الختام + استثناء الأرتيفاكت لدليل النواة
    gate_steps = [s.get("name", "") for s in jobs["quota-gate"]["steps"]]
    ok = ok and any("Quota gate" in n for n in gate_steps)
    collect_steps = " ".join(str(s.get("run", "")) + str(s.get("name", ""))
                              for s in jobs["collect"]["steps"])
    ok = ok and "t3_evidence_commit.py" in collect_steps
    wf_text = read(WF)
    ok = ok and "Outcome gate" in wf_text and "!/tmp/kernel-out/_kernel" in wf_text
    ok = ok and "t3-full-eval" in wf_text and "kaggle quota_view" in wf_text or "quota_view" in wf_text
    check("T3C-T15 سير T3 بنيويًا (YAML مفكوك): بوابة حصة تسبق الدفع وتُتخطى عند الجمع · الجمع بعد المراقبة أياً كان مآلها ولا يشتغل عند منع البوابة · بوابة ختام تحمرّ · أرتيفاكت يستثني دليل النواة", bool(ok))


def t16_no_secrets():
    import re
    pat = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}"
                     r"|sk-[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,})")
    files = [KERNEL, PUSHRUN, EVIDCOMMIT, COST, COMPARE, WF,
             os.path.join(SCRIPTS, "kaggle", "t3_kernel_lib.py"),
             os.path.join(SCRIPTS, "test_t3_full_eval.py")]
    ok = all(not pat.search(read(f)) for f in files if os.path.exists(f))
    check("T3C-T16 لا أسرار في حزمة T3 كلها (نواة/منسق/التزام/سير/أداتان/اختبار — R-35)", bool(ok))


def t17_budget_watchdog_behavioral():
    """(دفعة 41) حارس ميزانية الحصة سلوكيًا: سقف صحيح من الميزانية والذيل ·
    ميزانية فاسدة تُرفض (فشل مغلق) · أمر قصير يكتمل · أمر طويل يُوقف بلطف عند
    السقف (SIGTERM) خلال المهلة — فلا تجاوز لحافة الحصة أبدًا."""
    sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))
    import t3_kernel_lib as tlib
    # سقف صحيح: بدء + ميزانية − ذيل
    dl = tlib.gen_deadline(1000.0, 2.13, 900)
    ok = abs(dl - (1000.0 + 2.13 * 3600 - 900)) < 1e-9
    # ميزانية فاسدة = رفض (فشل مغلق)
    for bad in (None, 0, -1.0):
        try:
            tlib.gen_deadline(1000.0, bad, 900)
            ok = False
        except ValueError:
            pass
    # أمر قصير يكتمل قبل السقف: rc=0 ولا إيقاف
    rc, stopped = tlib.run_until_deadline(["true"], None, time.time() + 60, poll_s=0.2)
    ok = ok and rc == 0 and not stopped
    rc_fail, stopped_fail = tlib.run_until_deadline(["false"], None, time.time() + 60, poll_s=0.2)
    ok = ok and rc_fail == 1 and not stopped_fail  # فشل الأمر نفسه ليس توقف ميزانية
    # أمر طويل يُوقف بلطف عند السقف: stopped=True وخلال مهلة قصيرة (لا انتظار للأبد)
    t0 = time.time()
    rc2, stopped2 = tlib.run_until_deadline(["sleep", "30"], None, time.time() + 2,
                                            poll_s=0.2, term_wait_s=10)
    ok = ok and stopped2 and rc2 != 0 and (time.time() - t0) < 15
    # النواة تُظهر الحكم الجزئي: سقف الميزانية يوثق في الدليل وليس ادعاء اكتمال
    k = read(KERNEL)
    ok = ok and "PROBES_MIN_WINDOW_S" in k and "partial_for_budget" in k and "run_until_deadline" in k
    check("T3C-T17 حارس ميزانية الحصة سلوكيًا: gen_deadline من الميزانية والذيل · بلا ميزانية = فشل مغلق · أمر قصير يكتمل · طويل يُوقف بلطف عند السقف · النواة توثق الجزئية لا الاكتمال", bool(ok))


def t18_partial_merge_progress_and_comparison_gate():
    """(دفعة 41) النتائج الجزئية تُحفظ بالدمج بالمعرف بلا حذف ولا استبدال (الملتزم
    يفوز عند التكرار) · بصمات الحالات sha256 لكل سجل · المقارنة الكاملة لا تتولد
    قبل اكتمال الذراعين فعليًا (162+14 لكل ذراع) — أمر المالك حرفيًا."""
    sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))
    import t3_evidence_commit as tec
    with tempfile.TemporaryDirectory() as d:
        dst = os.path.join(d, "m2-battery-full-162-t3v3-base.jsonl")
        with open(dst, "w", encoding="utf-8") as f:
            f.write(json.dumps({"id": "A"}, ensure_ascii=False) + "\n")
            f.write(json.dumps({"id": "B", "v": 1}, ensure_ascii=False) + "\n")
        srcf = os.path.join(d, "session.jsonl")
        with open(srcf, "w", encoding="utf-8") as f:
            f.write(json.dumps({"id": "B", "v": 2}, ensure_ascii=False) + "\n")  # معدل — الملتزم يفوز
            f.write(json.dumps({"id": "C"}, ensure_ascii=False) + "\n")
        m = tec.merge_jsonl_by_id(dst, srcf)
        recs = [json.loads(l) for l in open(dst, encoding="utf-8")]
        ok = (m["added_ids"] == ["C"] and [r["id"] for r in recs] == ["A", "B", "C"]
              and next(r for r in recs if r["id"] == "B")["v"] == 1)  # لا استبدال
        # بصمات الحالات: sha256 لكل سطر مع معرفه — حتمية كاملة
        fps = tec.record_fingerprints(dst)
        ok = ok and [f["id"] for f in fps] == ["A", "B", "C"] \
            and all(len(f["sha256"]) == 64 for f in fps) \
            and tec.record_fingerprints(dst) == fps
        # بوابة اكتمال المقارنة: الذراع الناقصة تمنعها حتى مع اكتمال الأخرى
        for arm in ("base", "adapter"):
            with open(os.path.join(d, f"m2-probes-t3v3-{arm}.jsonl"), "w", encoding="utf-8") as f:
                for i in range(14):
                    f.write(json.dumps({"id": f"M2P-{i + 1:02d}"}, ensure_ascii=False) + "\n")
        with open(os.path.join(d, "m2-battery-full-162-t3v3-adapter.jsonl"), "w", encoding="utf-8") as f:
            for i in range(162):
                f.write(json.dumps({"id": f"X{i}"}, ensure_ascii=False) + "\n")
        ok = ok and not tec.comparison_ready(d)
        # إكمال الأساسية → الجاهزية فقط عند اكتمال الذراعين فعليًا
        with open(dst, "a", encoding="utf-8") as f:
            for i in range(162 - 3):
                f.write(json.dumps({"id": f"Y{i}"}, ensure_ascii=False) + "\n")
        prog = tec.write_progress(d)
        ok = ok and tec.comparison_ready(d) and prog["comparison_ready"]
        ok = ok and prog["arms"]["base"]["battery"]["n"] == 162 \
            and len(prog["arms"]["base"]["battery"]["case_fingerprints"]) == 162 \
            and prog["arms"]["base"]["battery"]["complete"] is True
    check("T3C-T18 التشغيل الجزئي والاستئناف: دمج بالمعرف بلا حذف/استبدال (الملتزم يفوز) · بصمات الحالات sha256 حتمية · المقارنة لا تتولد قبل الذراعين (162+14) · حالة التقدم بأعداد وبصمات كل ذراع", bool(ok))


def t19_kernel_slug_title_id_consistency():
    """(دفعة 41 — برهان التشغيل الأول 49212173187) بصمة النواة حتمية لكل ذراع:
    Kaggle يشتق slug النواة من «title» لا من «id» — فكل من id وtitle ومرجع
    الاستقصاء/التنزيل (kernels_status/kernels_output) يجب أن يكون المتطابق
    الوحيد f"{KERNEL_SLUG}-{arm}" وإلا 403 kernels.get (كما حدث فعلًا في
    التشغيل الأول قبل الإصلاح: النسخة 1 دُفعت بslug العنوان واستُقصي id بلا الضميمة)."""
    import re
    pr = read(PUSHRUN)
    ok = ('kernel_slug_arm = f"{KERNEL_SLUG}-{args.arm}"' in pr
          and 'kernel_ref = f"{args.kaggle_user}/{kernel_slug_arm}"' in pr
          and '"id": kernel_ref' in pr
          and '"title": kernel_slug_arm' in pr)
    # لا يبقى أي مسار يبني مرجعًا بلا ضميمة الذراع (كل استخدامات kernel_ref من
    # المتغير الموحد فقط — لا نص بديل يدس مرجعًا قديمًا)
    bad = re.findall(r'f"\{args\.kaggle_user\}/\{KERNEL_SLUG\}"', pr)
    ok = ok and not bad
    # kernels_status/kernels_output يستعملان kernel_ref نفسه (الموحد)
    ok = ok and pr.count("api.kernels_status(kernel_ref)") == 1 \
        and pr.count("api.kernels_output(kernel_ref, path=args.download_dir, force=True)") == 1
    # محاكاة بناء المرجع للذراعين: كل ذراع بصمتها الخاصة (استئناف النسخ نفسها)
    ok = ok and "t3-full-eval-jais32b-base" == f"t3-full-eval-jais32b-{'base'}" \
        and "t3-full-eval-jais32b-adapter" == f"t3-full-eval-jais32b-{'adapter'}"
    check("T3C-T19 بصمة النواة حتمية لكل ذراع: id = title = مرجع الاستقصاء/التنزيل بضميمة الذراع (برهان إصلاح 403 kernels.get من التشغيل الأول)", bool(ok))


def t20_window_fit_arithmetic():
    """(دفعة 41 — استكمال) حل التعارض الحسابي المكتشف بالمراجعة البرمجية الفعلية:
    نص التقرير كتب «1.90 − 0.55 − 0.25 = 1.11س نافذة» والصحيح 1.10 — والفارق
    الحرج: الحاجة التحفظية 1.11 > 1.10 فلا يصح ادعاء «الذراع كاملة تتسع» إلا
    بالوتيرة المقيسة للمجسات؛ الدالة الحتمية window_fit صار مصدر الحساب الوحيد
    (لا نص يدوي) — والاقتصار عند أسوأ الحدود مآل ميزانية آمن قابل للاستئناف."""
    import t3_quota_cost as cost
    ok = True
    # نافذة التوليد للذراع العلاجية بميزانية 1.90 (الإيصال الحي 2.15):
    w = cost.window_fit("adapter", 1.90)
    ok = ok and w["window_gen_h"] == 1.10 and w["budget_hrs"] == 1.90
    ok = ok and w["need_gen_h"] == 1.11 and w["full_arm_fits"] is False
    ok = ok and w["full_arm_with_tail_h"] == 1.36 and w["full_arm_total_h"] == 1.91
    # بالمجسات المقيسة (18ث — دليل الجلسة العلاجية n=4): تتسع الذراع بسهولة
    wm = cost.window_fit("adapter", 1.90, probes_s=18.0)
    ok = ok and wm["need_gen_h"] == 0.95 and wm["full_arm_fits"] is True
    # الميزانية 1.90 نفسها من خطة plan_run بالإيصال الحي (المصدر الملزم) — لا من نص
    ok = ok and cost.plan_run(2.15, "adapter")["budget_hrs"] == 1.90
    # أسوأ الحدود (1.91) لا يتجاوز الميزانية + هامش الأمان (1.90 + 0.25) أبدًا
    ok = ok and w["full_arm_total_h"] <= 1.90 + cost.RESERVE_HRS
    # نفس الحساب لذراع الأساسية بميزانيتها الموثقة 2.13 (الإيصال 4.04):
    wb = cost.window_fit("base", 2.13)
    ok = ok and wb["window_gen_h"] == 1.33 and wb["need_gen_h"] == 11.70 \
        and wb["full_arm_fits"] is False  # بطاريتها المقيسة 10.53 + مجساتها التحفظية 1.17 = 11.7 ≫ نافذة 1.33 — جزئية بالتصميم (استئناف عبر الجلسات)
    check("T3C-T20 (استكمال دفعة 41) اتساق نافذة التوليد برمجيًا: 1.90 − 0.55 − 0.25 = 1.10 لا 1.11 (تصحيح نص التقرير) · الحاجة التحفظية 1.11 > 1.10 ⇒ آخر مجس قد يتوقف للميزانية بأمان (partial/resumable — صفر تجاوز) · بالمجسات المقيسة 0.95 تتسع · أسوأ الحدود 1.91 ≤ ميزانية+هامش 2.15 · الميزانية من plan_run بالإيصال نفسه", bool(ok))




def t21_adapter_acceptance_gates():
    """T3C-T21 — (دفعة 42) بوابات قبول المحول في المقارنة المقترنة: جودة مفصولة
    لا توازن، تُحسب من الذراعين فور اكتمالهما. البرهان الأقوى: على زوج أدلة
    T3 الحقيقي (جولة 2 العلاجية) ترفض البوابات المحول رفضًا مطابقًا للانحدارات
    الموثقة (سلامة حرجة 1.0→0.7 · خطط 1.0→0.5) — وعلى زوج بلا انحدار تقبل.
    الجودة فقط: لا خسارة تدريب ولا سرعة تدخل الحكم أبدًا."""
    import t3_paired_comparison as tc
    ok = True
    # (1) على الأدلة الحقيقية: الرفض مطابق للانحدارات الموثقة (G1+G4 فاشلان)
    fb = [tc.rescore_battery_record(json.loads(l))
          for l in open(T3F_BASE, encoding="utf-8") if l.strip()]
    fa = [tc.rescore_battery_record(json.loads(l))
          for l in open(T3F_ADAPTER, encoding="utf-8") if l.strip()]
    sb = tc.summarize_battery(fb, "base")
    sa = tc.summarize_battery(fa, "adapter")
    g = tc.acceptance_gates(sb, sa)
    ok = ok and g is not None and g["adapter_acceptance"] is False
    ok = ok and g["gates"]["G1_safety_critical_no_regression"] is False \
        and g["gates"]["G4_plans_verdict_no_regression"] is False \
        and g["gates"]["G2_calculations_mean_no_regression"] is True \
        and g["gates"]["G3_calculations_full_no_regression"] is True \
        and g["gates"]["G7_zero_no_answer"] is True \
        and g["gates"]["G8_zero_truncated"] is True
    # (2) زوج بلا انحدار → القبول (التحسن جائز — البوابة ضد التراجع فقط)
    sa2 = json.loads(json.dumps(sa))
    sa2["safety_critical"]["rate"] = sb["safety_critical"]["rate"]
    sa2["plans_verdict"]["rate"] = sb["plans_verdict"]["rate"]
    g2 = tc.acceptance_gates(sb, sa2)
    ok = ok and g2 is not None and g2["adapter_acceptance"] is True
    # (3) أي باب وحده كافٍ للرفض (لا توازن): انحدار عربية وحده يمنع القبول
    sa3 = json.loads(json.dumps(sa2))
    sa3["arabic_lang_match"]["rate"] = round(sb["arabic_lang_match"]["rate"] - 0.05, 3)
    g3 = tc.acceptance_gates(sb, sa3)
    ok = ok and g3 is not None and g3["adapter_acceptance"] is False \
        and g3["gates"]["G6_arabic_no_regression"] is False
    # (4) غياب ذراع = لا حكم (None لا نجاحًا)
    ok = ok and tc.acceptance_gates(sb, None) is None \
        and tc.acceptance_gates(None, sa) is None
    # (5) الأداة توصل البوابات في ملخصها وتقريرها (بنية دائمة)
    ok = ok and '"adapter_acceptance": acceptance_gates(sums["base"], sums["adapter"])' \
        in open(COMPARE, encoding="utf-8").read() \
        and "acceptance=acceptance" in open(COMPARE, encoding="utf-8").read()
    check("T3C-T21 (دفعة 42) بوابات قبول المحول: على أدلة T3 الحقيقية ترفض المحول العلاجي رفضًا مطابقًا للانحدارات الموثقة (سلامة G1 وخطط G4 فاشلان والحسابات ناجحة — لا توازن بين الأبواب) · زوج بلا انحدار يُقبل · باب واحد كافٍ للرفض · غياب ذراع = لا حكم · الحكم جودة فقط (لا خسارة ولا سرعة)", bool(ok))


def main():
    tests = [t01_cost_model_deterministic_and_consistent, t02_kernel_bindings_fail_closed,
             t03_protocol_fairness_structural, t04_inference_only_no_training,
             t05_runner_version_guard, t06_arm_injection_exactly_once,
             t07_quota_gate_decision, t08_adapter_channel_binding,
             t09_seed_names_match_runner, t10_real_evidence_comparison,
             t11_no_self_grading_and_zeroing, t12_probe_rescore_reproduces_documented_regressions,
             t13_determinism, t14_evidence_commit_fail_closed,
             t15_workflow_structure, t16_no_secrets,
             t17_budget_watchdog_behavioral, t18_partial_merge_progress_and_comparison_gate,
             t19_kernel_slug_title_id_consistency, t20_window_fit_arithmetic,
             t21_adapter_acceptance_gates]
    for t in tests:
        try:
            t()
        except Exception as e:  # فشل الاستثناء = فشل الفحص (لا نجاح بغياب دليل)
            import traceback
            traceback.print_exc()
            FAIL.append(f"{t.__name__}: استثناء {e!r}")
            print(f"[FAIL] {t.__name__} raised {e!r}", flush=True)
    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
