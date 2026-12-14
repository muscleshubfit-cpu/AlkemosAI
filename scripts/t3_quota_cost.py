#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
t3_quota_cost.py — نموذج تكلفة T3 وبوابة الحصة (دفعة 40 — أمر المالك: ابدأ المرحلة T3)
=================================================================================
قراءة-فقط حتمي — بلا شبكة وبلا GPU وبلا أي توليد استدلال. كل ثابت في هذا الملف
موسوم بمصدره المقيس الملزم (الأدلة الملتزمة في المستودع حصرًا):

T3 (تعريفه بأمر المالك من تقرير الدفعة 38 §8-بند 1): التقييم الكامل قبل/بعد تدريب
Jais-3-32B — مقارنة عادلة بين النموذج الأساسي والمحوّل العلاجي على البطارية
الكاملة 162 والمجسات الـ14 نفسها وبنفس إعدادات التقييم.

قاعدة الحصة الحاكمة (أمر المالك — دفعة 41، النافذ على نص دفعة 40):
  «اقرأ حصة Kaggle الفعلية لحظة الإطلاق، ولا تشترط توفر رصيد يكفي تقييم T3 كاملًا.
  أطلق التقييم الفعلي فورًا بالقدر الذي تسمح به الحصة، ونفّذ وحدات العمل الممكنة
  بدل ترك الرصيد دون استخدام. اتبع ترتيب الذراعين في خطة T3 (الأساسية أولًا) ثم
  استفد من المتبقي للذراع العلاجية متى سمحت الحصة. لا تبدأ تشغيلًا إذا كانت
  الحصة لا تكفي وحدة عمل مفيدة وآمنة. راقب الاستهلاك وتوقف بأمان قبل تجاوز
  الحصة. لا تدّعِ اكتمال التقييم أو المقارنة قبل اكتمال جميع الحالات والذراعين»

حكم هذا النموذج من آخر إيصال مقيس ملزم (4.04 GPU-س متبقية): كلا الذراعين فوق
الحد الأدنى لوحدة العمل المفيدة فتُستغل الحصة المتاحة بمدفوعين (base بميزانية
متحفظة تبقي للذراع العلاجية حصة اكتمالها إن أمكن، ثم adapter بالمتبقي)،
والدفع الفعلي يقرأ الحصة الحية داخل المنسّق (t3_full_eval_push_run.py) فاشلًا
مغلقًا قبل أي دفع — هذا الملف مصدر الحقيقة الحتمي للعتبات والميزانيات، ولا
تغيير في أي تقدير تكلفة مقيس (البند الرقمي لأمر المراجعة: لا تغيّر التقديرات
بلا دليل).

المخرجات: evaluation/results/m3/t3/t3-cost-and-quota.json (+ طباعة الملخص).
حتمي: تشغيلان متطابقان بايتًا-ببايت (لا طابع زمني في المخرجات).
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT_DIR = os.path.join(ROOT, "evaluation", "results", "m3", "t3")

# ------------------------- إيصالات الحصة المقيسة (الأدلة الملتزمة) -------------------------
# أحدث إيصال حصة GPU في المستودع: evaluation/results/m2/kaggle-run-evidence-qwen3.8-27b-r13.json
# (جمع 2026-12-13T17:42:00Z — بعد اكتمال كل أعمال GPU للدفعة 38: الجلسة العلاجية + بطاريتَي Qwen):
#   quota_after.gpu = {"used_hrs": 25.96, "total_hrs": 30.0, refresh 2026-12-19 00:00:00}
# ولا استهلاك GPU بعده (الدفعة 39 وb39r قراءة-فقط حصرًا بتوثيقها الملزم).
QUOTA_LATEST_RECEIPT = {
    "source": "evaluation/results/m2/kaggle-run-evidence-qwen3.8-27b-r13.json",
    "utc": "2026-12-13T17:42:00Z",
    "used_hrs": 25.96,
    "total_hrs": 30.0,
    "refresh": "2026-12-19 00:00:00",
}
# إيصال سابق للسياق (جمع نواة الجلسة العلاجية): m3/kaggle-run-evidence-train-v1.json @ 2026-12-13T00:37:38Z
QUOTA_PRIOR_RECEIPT = {
    "source": "evaluation/results/m3/kaggle-run-evidence-train-v1.json",
    "utc": "2026-12-13T00:37:38Z",
    "used_hrs": 9.47,
}

# ------------------------- الوتائر المقيسة (الأدلة الملتزمة) -------------------------
# الذراع الأساسية (قناة transformers NF4 على T4×2 — قياس القبلي للجلسة العلاجية):
#   evaluation/results/m3/before/m2-battery-cases-20-before-base-v3.jsonl
#   20 حالة · mean 234s/حالة (median 205s · median 966 توكنًا) · المجموع 78.0د
BASE_ARM = {
    "evidence": "evaluation/results/m3/before/m2-battery-cases-20-before-base-v3.jsonl",
    "n_measured": 20, "mean_s_per_case": 234.0, "median_s_per_case": 205.0,
}
# الذراع العلاجية (نفس القناة + المحول r8): بعد الجلسة العلاجية:
#   evaluation/results/m3/after/m2-battery-cases-20-after-therapeutic-v1.jsonl
#   20 حالة · mean 19s/حالة (median 22s · median 71 توكنًا — التفكير انضغط بعد العلاجية)
ADAPTER_ARM = {
    "evidence": "evaluation/results/m3/after/m2-battery-cases-20-after-therapeutic-v1.jsonl",
    "n_measured": 20, "mean_s_per_case": 19.5, "median_s_per_case": 22.0,
}
# مجسات الذراعين (القياسات نفسها — M2P-01/M2P-10 + OOD×2):
#   قبل: mean 166s (n=4) — المجلد M2P-01/M2P-10 في ملف القبلي القديم mean 297s (n=2)
#   بعد: mean 18s (n=4)
PROBES_BASE_MEAN_S = 300.0     # تحفظي: أعلى من المقياسين (297s لكل من M2P-01/M2P-10 قبليًا)
PROBES_ADAPTER_MEAN_S = 60.0   # تحفظي ×3 فوق المقيس (18-19s) — المجسات العلاجية أسرع بمرتبة
# تنزيل الأساس 69.6GB @59.2MB/s (دليل الجلسة العلاجية stages.download) ≈ 20د + تحميل NF4
# (283.9س قبل / 267.2س بعد — ملخصا القياسين) ≈ 8-9د + توكنة البدء:
DOWNLOAD_AND_LOAD_H = 0.55
# حد جلسة Kaggle الواحدة 12س (مقيس: نواة Qwen بلغته عند 32/36 — الدفعة 38 §5) — بطارية
# الذراع الأساسية الكاملة (10.5س) + مجساتها (1.2س) + التنزيل لا تكاد تتسع في جلسة
# واحدة فالتصميم: استئناف عبر الجلسات بالبذر من المستودع (النمط المُثبت نفسه).
SESSION_LIMIT_H = 12.0

N_BATTERY = 162
N_PROBES = 14

# ------------------------- سياسة استغلال الحصة (دفعة 41 — أمر المالك) -------------------------
# الدافع: رصيد أسبوعي ينتهي بالتجديد (2026-12-19) ولا يُرحّل — تركه بلا استخدام
# = إهدار الحصة المجانية، وتشغيل بلا سقف = تجاوزها. الحل البنيوي: بوابة وحدة
# العمل المفيدة + ميزانية تشغيل تُحقن في النواة فتتوقف بلطف قبل الحافة.
RESERVE_HRS = 0.25       # هامش أمان صريح قبل حافة الحصة (لا تُقارب الحافة)
SESSION_CAP_H = 11.5     # حد جلسة Kaggle 12س − هامش 0.5س — سقف أية ميزانية
MIN_CASES_USEFUL = 5      # وحدة العمل المفيدة الدنيا: ≥5 حالات جديدة تُبنك للأبد بالاستئناف
KERNEL_TAIL_H = 0.25     # ذيل الأرشفة/الدليل داخل النواة (يتوقف التوليد قبله دائمًا)

# عامل أمان التخطيط: وتيرة الذراع الأساسية مقيسة على العينة الحرجة 20 فقط — البطارية
# الكاملة 162 تشمل مهامًا أطول (ai-job حسابية 82) فالنطاق التحفظي يضاعف الوتيرة.
SAFETY_PESSIMISTIC = 2.0


def _hours(cases, s_per_case):
    return round(cases * s_per_case / 3600.0, 2)


def arm_estimate(mean_s, probes_mean_s, label, evidence):
    battery_h = _hours(N_BATTERY, mean_s)
    probes_h = _hours(N_PROBES, probes_mean_s)
    total = round(battery_h + probes_h + DOWNLOAD_AND_LOAD_H, 2)
    pessimistic = round(_hours(N_BATTERY, mean_s * SAFETY_PESSIMISTIC)
                        + _hours(N_PROBES, probes_mean_s * SAFETY_PESSIMISTIC)
                        + DOWNLOAD_AND_LOAD_H + SESSION_LIMIT_H * 0.15, 2)  # + هامش جدولة/ذيل جلسة
    return {
        "label": label, "pace_evidence": evidence,
        "battery_h": battery_h, "probes_h": probes_h,
        "download_and_load_h": DOWNLOAD_AND_LOAD_H,
        "estimated_h": total, "pessimistic_h": pessimistic,
        # عتبة إرسال كاملة الذراع (تاريخية — توثق تكلفة الذراع كاملة؛ لم تعد شرط
        # بدء منذ دفعة 41: البوابة تعمل بعتبة «وحدة العمل المفيدة» أدناه).
        "min_quota_hrs_for_dispatch": 14.0 if label == "base" else 5.0,
        # (دفعة 41) الحد الأدنى لبدء مفيد/آمن لهذه الذراع — من الوتيرة المقيسة حصرًا.
        "useful_work_unit_min_hrs": min_useful_hrs(label),
    }


def min_useful_hrs(arm):
    """الحد الأدنى لوحدة عمل مفيدة وآمنة (دفعة 41 — أمر المالك: «لا تبدأ تشغيلًا
    إذا كانت الحصة لا تكفي وحدة عمل مفيدة وآمنة»): تنزيل/تحميل المقيس + ≥5 حالات
    بالوتيرة التحفظية (×2 — نفس عامل النموذج) + ذيل النواة — حتمي من المقيس."""
    pace = BASE_ARM["mean_s_per_case"] if arm == "base" else ADAPTER_ARM["mean_s_per_case"]
    return round(DOWNLOAD_AND_LOAD_H
                 + MIN_CASES_USEFUL * pace * SAFETY_PESSIMISTIC / 3600.0
                 + KERNEL_TAIL_H, 2)


def plan_run(remaining_hrs, arm, min_useful_override=None, model=None):
    """خطة تشغيل حتمية من الحصة الحية المتبقية (دفعة 41 — قلب بوابة الحصة المصححة).

    القواعد (كلها من الثوابت المقيسة حصرًا):
      - غياب إيصال الحصة = منع (فشل مغلق — لا دفع بلا دليل حي).
      - المحجوز (reserved) يُحسب ضمن المستهلك — المتبقي الفعلي هو ما فوق الحافة.
      - منع إذا كان المتاح دون الحد الأدنى لوحدة عمل مفيدة (min_useful_hrs) —
        لا يبدأ تشغيل لا ينجز شيئًا دائمًا ويحرق التنزيل فقط.
      - ميزانية التشغيل = min(المتبقي − هامش الأمان، سقف الجلسة) — ولا تتجاوز
        المتبقي أبدًا (التوقف الآمن قبل الحافة مسؤولية النواة بالذيل المحفوظ).
      - ذراع base: إن أمكن اكتمال الذراع العلاجية بعد الأساسية (المتبقي−هامش −
        كلفة العلاجية الكاملة ≥ الحد الأدنى للأساسية) تُحجز كلفة العلاجية من
        ميزانية الأساسية (ترتيب خطة T3: الأساسية أولًا والمتبقي للعلاجية).
      - ذراع adapter: ميزانتها كل المتاح (الأساسية أخذت فرصتها بالدفع الأول).
    حتمية قابلة للاختبار — لا طوابع ولا عشوائية."""
    model = model or compute()
    full_est = model["arm_base" if arm == "base" else "arm_adapter"]["estimated_h"]
    adapter_full_est = model["arm_adapter"]["estimated_h"]
    min_useful = (round(float(min_useful_override), 2)
                  if min_useful_override else min_useful_hrs(arm))
    plan = {
        "arm": arm,
        "policy": "دفعة 41 — استغلال الحصة المتاحة بلا شرط اكتمال T3 كاملًا: وحدة "
                  "عمل مفيدة وآمنة أولًا · الأساسية أولًا ثم المتبقي للعلاجية · "
                  "استئناف بلا إعادة الحالات المكتملة · لا اكتمال قبل الذراعين",
        "full_arm_estimated_h": full_est,
        "min_useful_hrs": min_useful,
        "blocked": True,
        "block_reason": None,
        "remaining_hrs": None,
        "budget_hrs": None,
        "adapter_reserve_hrs": 0.0,
        "can_full_arm_now": False,
    }
    if remaining_hrs is None:
        plan["block_reason"] = "no-live-receipt"
        return plan
    remaining = round(float(remaining_hrs), 2)
    plan["remaining_hrs"] = remaining
    if remaining <= 0:
        plan["block_reason"] = "no-quota-remaining"
        return plan
    usable = round(remaining - RESERVE_HRS, 2)
    if usable < min_useful:
        plan["block_reason"] = "below-useful-work-unit"
        return plan
    adapter_reserve = 0.0
    if arm == "base":
        # ترتيب خطة T3: احجز للذراع العلاجية اكتمالها إن أمكن بعد الأساسية
        if round(usable - adapter_full_est, 2) >= min_useful:
            adapter_reserve = adapter_full_est
    budget = round(min(max(usable - adapter_reserve, min_useful), SESSION_CAP_H), 2)
    plan.update({
        "blocked": False,
        "budget_hrs": budget,
        "adapter_reserve_hrs": round(adapter_reserve, 2),
        "can_full_arm_now": bool(remaining >= full_est),
    })
    return plan


def window_fit(arm, budget_hrs, probes_s=None):
    """(دفعة 41 — استكمال) اتساق نافذة التوليد مقابل حاجة الذراع الكاملة — حتمي.

    حل التعارض الحسابي الموثق (مراجعة برمجية فعلية بأمر المالك): نص تقرير الدفعة
    41 §2 كتب نافذة التوليد «1.90 − 0.55 − 0.25 = 1.11س» والصحيح **1.10س** —
    نافذة التوليد = الميزانية − التنزيل/التحميل المقيس − ذيل الأرشفة/الدليل
    (كلها داخل الميزانية). حاجة الذراع الكاملة بالتحفظ (بطارية بوتيرتها المقيسة
    + مجسات تحفظية) = 1.11 > 1.10 — أي عند أسوأ الحدود قد يتوقف آخر مجس عند
    سقف الميزانية بأمان (partial_for_budget قابل للاستئناف) — **لا تجاوز لحافة
    الحصة أبدًا**؛ وبالوتيرة المقيسة للمجسات تتسع الذراع بسهولة.

    probes_s: وتيرة مجس اختيارية للفحص (الافتراضي الثابت التحفظي للذراع)."""
    pace = BASE_ARM["mean_s_per_case"] if arm == "base" else ADAPTER_ARM["mean_s_per_case"]
    probes = probes_s if probes_s is not None else (
        PROBES_BASE_MEAN_S if arm == "base" else PROBES_ADAPTER_MEAN_S)
    budget = round(float(budget_hrs), 2)
    window = round(budget - DOWNLOAD_AND_LOAD_H - KERNEL_TAIL_H, 2)
    need = round(_hours(N_BATTERY, pace) + _hours(N_PROBES, probes), 2)
    return {
        "arm": arm,
        "budget_hrs": budget,
        "window_gen_h": window,
        "need_gen_h": need,
        "full_arm_fits": bool(need <= window),
        "full_arm_with_tail_h": round(need + KERNEL_TAIL_H, 2),
        "full_arm_total_h": round(need + KERNEL_TAIL_H + DOWNLOAD_AND_LOAD_H, 2),
        "note": "النافذة = الميزانية − التنزيل/التحميل − الذيل (كلها مقيسة/موثقة) · "
                "الحاجة = بطارية بوتيرتها المقيسة + مجسات بثابتها التحفظي · "
                "عدم التسع عند أسوأ الحدود = توقف ميزانية آمن قابل للاستئناف لا تجاوز",
    }


def compute():
    remaining = round(QUOTA_LATEST_RECEIPT["total_hrs"] - QUOTA_LATEST_RECEIPT["used_hrs"], 2)
    arm_base = arm_estimate(BASE_ARM["mean_s_per_case"], PROBES_BASE_MEAN_S,
                            "base", BASE_ARM["evidence"])
    arm_adapter = arm_estimate(ADAPTER_ARM["mean_s_per_case"], PROBES_ADAPTER_MEAN_S,
                               "adapter", ADAPTER_ARM["evidence"])
    t3_total = {
        "realistic_h": round(arm_base["estimated_h"] + arm_adapter["estimated_h"], 2),
        "pessimistic_h": round(arm_base["pessimistic_h"] + arm_adapter["pessimistic_h"], 2),
    }
    plan_base = plan_run(remaining, "base",
                         model={"arm_base": arm_base, "arm_adapter": arm_adapter,
                                "t3_total": t3_total})
    plan_adapter = plan_run(remaining, "adapter",
                            model={"arm_base": arm_base, "arm_adapter": arm_adapter,
                                   "t3_total": t3_total})
    suffices = remaining >= max(arm_base["min_quota_hrs_for_dispatch"],
                                arm_adapter["min_quota_hrs_for_dispatch"])
    # حكم دفعة 41: الحصة المتاحة تُستغل — لا يُشترط رصيد يكفي T3 كاملًا؛
    # يُمنع التشغيل فقط دون وحدة العمل المفيدة الآمنة (المدفوعان أدناه من الإيصال
    # المقيس؛ والقراءة الحية داخل المنسّق هي الحاكمة لحظة كل دفع).
    verdict = {
        "remaining_hrs": remaining,
        "t3_required_min_hrs": t3_total["realistic_h"],
        "arm_a_alone_exceeds_remaining": remaining < arm_base["estimated_h"],
        "cheapest_arm_alone_exceeds_remaining": remaining < arm_adapter["estimated_h"],
        "suffices_for_full_measurement": suffices,
        "plan_from_latest_receipt": {"base": plan_base, "adapter": plan_adapter},
        "decision": ("execute-partial-exploiting-available-quota"
                     if (not plan_base["blocked"] or not plan_adapter["blocked"])
                     else "blocked-below-useful-work-unit"),
        "rule": "أمر المالك (دفعة 41 — النافذ على نص دفعة 40): لا يُشترط رصيد يكفي "
                "T3 كاملًا — تُقرأ الحصة الحية قبل كل تشغيل، ويُستغل المتاح بوحدات "
                "عمل مفيدة وآمنة (الأساسية أولًا ثم المتبقي للعلاجية)، مع توقف آمن "
                "قبل تجاوز الحصة واستئناف بلا إعادة الحالات المكتملة، ولا اكتمال "
                "للتقييم أو المقارنة قبل اكتمال الذراعين كاملة (162+14 لكل ذراع).",
        "refresh": QUOTA_LATEST_RECEIPT["refresh"],
        "live_gate": "scripts/kaggle/t3_full_eval_push_run.py يقيس الحصة الحية "
                     "(kaggle quota_view) قبل أي دفع ويبني خطة التشغيل من هذه "
                     "الدوال نفسها (min_useful_hrs/plan_run) فاشلًا مغلقًا: النقص "
                     "دون وحدة العمل المفيدة = إيصال مكتوب وخروج 3 بلا دفع، والسماح "
                     "= حقن ميزانية التشغيل في النواة (GPU_BUDGET_H) فتتوقف بلطف "
                     "قبل الحافة — لا اعتماد على هذا الملف الثابت لحظة الإطلاق.",
    }
    return {
        "kernel": "T3 — التقييم الكامل قبل/بعد تدريب Jais-3-32B (دفعة 40 — أمر المالك)",
        "protocol": "بطارية 162 كاملة + مجسات المدرب v1.3 الـ14 · قناة transformers NF4 على "
                   "Kaggle T4×2 (نفس قناة قياس الجلسة العلاجية قبل/بعد) · جشع temperature=0 · "
                   "بطارية 2048 / مجسات 2560 · سياق 4096 · SYSTEM_PROMPT الموحد من العدّاء v2.3",
        "quota_latest_receipt": QUOTA_LATEST_RECEIPT,
        "quota_prior_receipt_context": QUOTA_PRIOR_RECEIPT,
        "measured_paces": {"base_arm": BASE_ARM, "adapter_arm": ADAPTER_ARM,
                            "probes_base_conservative_s": PROBES_BASE_MEAN_S,
                            "probes_adapter_conservative_s": PROBES_ADAPTER_MEAN_S},
        "session_limit_h": SESSION_LIMIT_H,
        "quota_policy_batch41": {
            "reserve_hrs": RESERVE_HRS,
            "session_cap_h": SESSION_CAP_H,
            "min_cases_useful": MIN_CASES_USEFUL,
            "kernel_tail_h": KERNEL_TAIL_H,
            "safety_pessimistic": SAFETY_PESSIMISTIC,
        },
        "arm_base": arm_base,
        "arm_adapter": arm_adapter,
        "t3_total": t3_total,
        "verdict": verdict,
        "constraints": "مجاني حصرًا · صفر مدفوعات · لا تدريب جديد · لا تغيير للأساس ولا "
                       "لنصوص ADR-0025/0026 ولا D-5/D-15/D-17 · لا بيانات عملاء · "
                       "أرقام التفكير وأي سجل بلا إجابة لا تُحتسب نجاحًا (قواعد b39r R1/R2/R3 "
                       "في scripts/t3_paired_comparison.py)",
    }


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    model = compute()
    out = os.path.join(OUT_DIR, "t3-cost-and-quota.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(model, f, ensure_ascii=False, indent=1)
    v = model["verdict"]
    pb, pa = v["plan_from_latest_receipt"]["base"], v["plan_from_latest_receipt"]["adapter"]
    print(f"[T3 cost] الذراع الأساسية: {model['arm_base']['estimated_h']} GPU-س "
          f"(تحفظي {model['arm_base']['pessimistic_h']}) · وحدة العمل المفيدة ≥ "
          f"{model['arm_base']['useful_work_unit_min_hrs']}")
    print(f"[T3 cost] الذراع العلاجية: {model['arm_adapter']['estimated_h']} GPU-س "
          f"(تحفظي {model['arm_adapter']['pessimistic_h']}) · وحدة العمل المفيدة ≥ "
          f"{model['arm_adapter']['useful_work_unit_min_hrs']}")
    print(f"[T3 cost] T3 كاملًا: {model['t3_total']['realistic_h']}–{model['t3_total']['pessimistic_h']} GPU-س")
    print(f"[T3 quota] آخر إيصال مقيس ({QUOTA_LATEST_RECEIPT['utc']}): "
          f"{QUOTA_LATEST_RECEIPT['used_hrs']}/{QUOTA_LATEST_RECEIPT['total_hrs']} مستخدمة "
          f"→ المتبقي {v['remaining_hrs']} GPU-س · التجديد {v['refresh']}")
    print(f"[T3 plan] base: {'مسموح — ميزانية ' + str(pb['budget_hrs']) + ' GPU-س (حجز علاجي ' + str(pb['adapter_reserve_hrs']) + ')'
                          if not pb['blocked'] else 'ممنوع — ' + str(pb['block_reason'])}")
    print(f"[T3 plan] adapter: {'مسموح — ميزانية ' + str(pa['budget_hrs']) + ' GPU-س'
                             if not pa['blocked'] else 'ممنوع — ' + str(pa['block_reason'])}")
    print(f"[T3 verdict] {v['decision']} — الحصة {'تكفي' if v['suffices_for_full_measurement'] else 'لا تكفي'} "
          f"القياس كاملًا ({'نفّذ كاملًا' if v['suffices_for_full_measurement'] else 'تُستغل بوحدات عمل مفيدة — تشغيل جزئي مسموح بأمر دفعة 41'})")
    print(f"[written] {out}")


if __name__ == "__main__":
    main()
