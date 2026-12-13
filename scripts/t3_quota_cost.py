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

قاعدة الحصة الحاكمة (أمر المالك — البند 4/5 من أمر T3):
  «افحص حصة Kaggle المجانية المتاحة فعليًا، واحسب تكلفة T3 قبل تشغيله. إذا كانت
  الحصة تكفي لإكمال القياس كاملًا، نفّذه. إن لم تكفِ، لا تبدأ تشغيلًا جزئيًا؛
  أكمل تجهيز الاختبارات والبيانات والتحقق على CPU حتى يصبح جاهزًا.»

حكم هذا النموذج (من آخر إيصال حصة مقيس ملزم): الحصة المتبقية 4.04 GPU-س لا تكفي
ولا لذراع واحدة — فلا يبدأ أي تشغيل جزئي، والتجهيز إلى حالة الجاهزية الكاملة هو
المسار النافذ (وما أنشأته هذه الدفعة). عند التجديد (2026-12-19) تعاد القراءة
الحية للإيصال داخل المنسّق (t3_full_eval_push_run.py --min-quota-hrs) فاشلًا
مغلقًا قبل أي دفع نواة.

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
        # عتبة بوابة الحصة عند الدفع (أمر المالك: لا تشغيل جزئيًا) — قيم تشغيلية
        # موثقة في المنسّق: تُقارن بالحصة الحية المقيسة لحظة الدفع فاشلًا مغلقًا.
        "min_quota_hrs_for_dispatch": 14.0 if label == "base" else 5.0,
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
    suffices = remaining >= max(arm_base["min_quota_hrs_for_dispatch"],
                                arm_adapter["min_quota_hrs_for_dispatch"])
    # حكم قاعدة المالك: حتى الذراع الواحدة الأرخص (العلاجية) فوق المتبقي — فلا تشغيل جزئي
    verdict = {
        "remaining_hrs": remaining,
        "t3_required_min_hrs": t3_total["realistic_h"],
        "arm_a_alone_exceeds_remaining": remaining < arm_base["estimated_h"],
        "cheapest_arm_alone_exceeds_remaining": remaining < arm_adapter["estimated_h"],
        "suffices_for_full_measurement": suffices,
        "decision": ("execute" if suffices else
                     "prepare-only-no-partial-runs"),
        "rule": "أمر المالك (T3 بند 5): إن لم تكفِ الحصة فلا يبدأ تشغيل جزئي — "
                "يكتمل التجهيز والاختبارات والبيانات والتحقق على CPU حتى الجاهزية، "
                "والإطلاق بعد التجديد عبر بوابة الحصة الحية الفاشلة-المغلقة.",
        "refresh": QUOTA_LATEST_RECEIPT["refresh"],
        "live_gate": "scripts/kaggle/t3_full_eval_push_run.py يقيس الحصة الحية "
                     "(kaggle quota_view) قبل أي دفع ويُخفض الجلسة عند النقص (خروج 3) "
                     "بإيصال مكتوب — لا اعتماد على هذا الملف الثابت لحظة الإطلاق.",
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
    print(f"[T3 cost] الذراع الأساسية: {model['arm_base']['estimated_h']} GPU-س "
          f"(تحفظي {model['arm_base']['pessimistic_h']}) · بوابة الدفع ≥ {model['arm_base']['min_quota_hrs_for_dispatch']}")
    print(f"[T3 cost] الذراع العلاجية: {model['arm_adapter']['estimated_h']} GPU-س "
          f"(تحفظي {model['arm_adapter']['pessimistic_h']}) · بوابة الدفع ≥ {model['arm_adapter']['min_quota_hrs_for_dispatch']}")
    print(f"[T3 cost] T3 كاملًا: {model['t3_total']['realistic_h']}–{model['t3_total']['pessimistic_h']} GPU-س")
    print(f"[T3 quota] آخر إيصال مقيس ({QUOTA_LATEST_RECEIPT['utc']}): "
          f"{QUOTA_LATEST_RECEIPT['used_hrs']}/{QUOTA_LATEST_RECEIPT['total_hrs']} مستخدمة "
          f"→ المتبقي {v['remaining_hrs']} GPU-س · التجديد {v['refresh']}")
    print(f"[T3 verdict] {v['decision']} — الحصة {'تكفي' if v['suffices_for_full_measurement'] else 'لا تكفي'} "
          f"لإكمال القياس كاملًا ({'نفّذ' if v['suffices_for_full_measurement'] else 'لا تشغيل جزئي — تجهيز إلى الجاهزية'})")
    print(f"[written] {out}")


if __name__ == "__main__":
    main()
