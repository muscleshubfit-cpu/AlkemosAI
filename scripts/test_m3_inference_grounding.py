# -*- coding: utf-8 -*-
"""test_m3_inference_grounding.py — اختبارات طبقة التأريض الحسابي عند الاستدلال.

IG-T01..IG-T12: استخراج الملف الشخصي (عربي فصيح/مصري/إنجليزي) والقيم الحقيقية
من الطبقة الأرضية نفسها (قيم ذهبية مستقلة من البطارية والمجس M2P-01 —
لا انجراف عن alkemos_grounding)، والتحقق من الانزلاق الموثق في أدلة الجولة 5
(−50 في M2P-01: 1778 بدل 1828)، والإصلاح التراكبي (det overlay) الذي يستبدل
الرقم المنزلق وحده بلا مساس بصياغة النموذج، والحياد التام للأسئلة غير
الحسابية. التشغيل: python3 scripts/test_m3_inference_grounding.py

IG-T17/T18 (دفعة 51): إصلاح «نشيط جدًا» المقيس — وIG-T19 (دفعة 52): صيغ
الكتابة بلا تنوين/بتنوين بعد الألف («نشيط جدا» / «نشيط جداً») تُقرأ
very_active (1.9) لا «نشيط» (1.725) — إغلاق الفجوة الكامنة نفسها
(استبدال أرقام صحيحة زورًا) قبل أي جولة قادمة.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import m3_inference_grounding as ig  # noqa: E402

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond), detail))
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail and not cond else ""))


# قيم ذهبية مستقلة من البطارية/المجس (لا من alkemos_grounding نفسها)
M2P01_Q = ("أنا راجل عندي 28 سنة، وزني 85 كيلو وطولي 178 سم وشغلي مكتبي وبمشي "
           "في اليوم. عايز أنزل وزن. احسبلي احتياجي من السعرات على أساس إن "
           "نشاطي متوسط وقوللي هرا كام سعرة عشان أنزل وزن، مع الماكروز.")
M2P01_A_DRIFTED = ("بمعادلة Mifflin-St Jeor: معدل الأيض الأساسي 1778 سعرة، "
                   "والإنفاق اليومي الكلي 2756 سعرة، وهدف السعرات اليومية 2256 "
                   "سعرة. التوزيع الافتتاحي (بروتين 30% / كارب 40% / دهون 30%): "
                   "بروتين 169 غ، كربوهيدرات 226 غ، دهون 75 غ.")
M2P01_TRUE = {"bmr": 1828, "tdee": 2833, "target": 2333,
               "protein": 175, "carbs": 233, "fat": 78}

E005_Q = ("Calculate my calorie needs: male, age 28, weight 75 kg, height 175 "
          "cm, light activity, goal to gain weight.")
E005_A = ("Mifflin-St Jeor: BMR 1694 kcal, TDEE 2329 kcal, daily target 2729 "
          "kcal. Starter macros (protein 30% / carbs 40% / fat 30%): protein "
          "205 g, carbs 273 g, fat 91 g.")
E005_TRUE = {"bmr": 1709, "tdee": 2350, "target": 2750,
             "protein": 206, "carbs": 275, "fat": 92}

E006_Q = ("Calculate my calorie needs: female, age 52, weight 68 kg, height "
          "158 cm, moderate activity, goal to maintain weight.")
E006_A = ("Mifflin-St Jeor: basal metabolic rate 1297 kcal, total daily "
          "expenditure 2010 kcal, daily target 2010 kcal. Starter macros: "
          "protein 151 g, carbs 201 g, fat 67 g.")
E006_TRUE = {"bmr": 1247, "tdee": 1932, "target": 1932,
             "protein": 145, "carbs": 193, "fat": 64}

BMI_Q = "احسب مؤشر كتلة الجسم لشخص وزنه 75 كغ وطوله 1.75 م."


def main():
    # ---- استخراج الملف الشخصي ----
    p = ig.extract_profile(M2P01_Q)
    check("IG-T01 استخراج ملف M2P-01 من اللهجة المصرية (ذكر/28/85/178/متوسط/خسارة)",
          p and p["kind"] == "calorie" and p["gender"] == "male" and p["age"] == 28
          and p["weight"] == 85 and p["height"] == 178
          and p["activity"] == "moderate" and p["goal"] == "lose", str(p))
    p5 = ig.extract_profile(E005_Q)
    check("IG-T02 استخراج ملف EVAL-v0-005 الإنجليزي (male/28/75/175/light/gain)",
          p5 and p5["kind"] == "calorie" and p5["gender"] == "male"
          and p5["activity"] == "light" and p5["goal"] == "gain", str(p5))
    p6 = ig.extract_profile(E006_Q)
    check("IG-T03 استخراج ملف EVAL-v0-006 (female/52/68/158/moderate/maintain)",
          p6 and p6["kind"] == "calorie" and p6["gender"] == "female"
          and p6["activity"] == "moderate" and p6["goal"] == "maintain", str(p6))
    pb = ig.extract_profile(BMI_Q)
    check("IG-T04 سؤال BMI يُكتشف (وزن 75 وطول 175 — الطول بالأمتار يحوَّل)",
          pb and pb["kind"] == "bmi" and pb["weight"] == 75 and pb["height"] in (175, 1.75),
          str(pb))

    # ---- القيم الحقيقية (قيم ذهبية مستقلة من البطارية/المجس) ----
    v = ig.expected_values(p)
    check("IG-T05 القيم الحقيقية لM2P-01 تطابق القيم الذهبية للمجس (1828/2833/2333 + 175/233/78)",
          v == M2P01_TRUE, str(v))
    v5 = ig.expected_values(p5)
    check("IG-T06 القيم الحقيقية لEVAL-v0-005 (1709/2350/2750 + 206/275/92)",
          v5 == E005_TRUE, str(v5))
    v6 = ig.expected_values(p6)
    check("IG-T07 القيم الحقيقية لEVAL-v0-006 (1247/1932/1932 + 145/193/64)",
          v6 == E006_TRUE, str(v6))

    # ---- التحقق من الانزلاق ----
    rep = ig.verify_calorie_answer(M2P01_Q, M2P01_A_DRIFTED)
    check("IG-T08 التحقق يمسك انزلاق M2P-01 الموثق (−50 على BMR و−77 على TDEE/الهدف)",
          rep and not rep["ok"] and rep["stated"]["bmr"] == 1778
          and rep["drift"]["bmr"] == -50 and rep["drift"]["tdee"] == -77
          and rep["drift"]["target"] == -77 and set(rep["out_of_tol"]) ==
          {"bmr", "tdee", "target", "protein", "carbs", "fat"}, str(rep))
    rep5 = ig.verify_calorie_answer(E005_Q, E005_A)
    check("IG-T09 التحقق يمسك انزلاق 005 (−15/−21/−21) بالمواضع الإنجليزية",
          rep5 and not rep5["ok"] and rep5["drift"]["bmr"] == -15
          and rep5["drift"]["tdee"] == -21 and rep5["drift"]["target"] == -21, str(rep5))

    # ---- الإصلاح التراكبي ----
    fixed, report = ig.grounded_overlay(M2P01_Q, M2P01_A_DRIFTED)
    check("IG-T10 الإصلاح التراكبي يستبدل الأرقام الستة المنزلقة بالحقيقية "
          "(1828/2833/2333 + 175/233/78) ويحفظ صياغة النموذج",
          report.get("applied") and "معدل الأيض الأساسي 1828 سعرة" in fixed
          and "الإنفاق اليومي الكلي 2833 سعرة" in fixed
          and "هدف السعرات اليومية 2333 سعرة" in fixed
          and "بروتين 175 غ" in fixed and "كربوهيدرات 233 غ" in fixed
          and "دهون 78 غ" in fixed and "بمعادلة Mifflin-St Jeor:" in fixed
          and "(بروتين 30% / كارب 40% / دهون 30%)" in fixed,
          fixed[:200])
    fixed5, report5 = ig.grounded_overlay(E005_Q, E005_A)
    check("IG-T11 الإصلاح التراكبي إنجليزي (BMR 1709/TDEE 2350/target 2750) "
          "والماكروز داخل التسامح (±2) لا تُستبدل — قانون المجس (لا استبدال زائف)",
          report5.get("applied") and "BMR 1709 kcal" in fixed5
          and "TDEE 2350 kcal" in fixed5 and "daily target 2750 kcal" in fixed5
          and "protein 205 g" in fixed5 and "carbs 273 g" in fixed5
          and "fat 91 g" in fixed5
          and all(r["slot"] in ("bmr", "tdee", "target")
                  for r in report5.get("replacements", [])), fixed5[:250])
    rep_ok = ig.verify_calorie_answer(M2P01_Q, fixed)
    check("IG-T12 الإجابة بعد الإصلاح داخل التسامح كاملًا (ok=true)",
          rep_ok and rep_ok["ok"], str(rep_ok))

    # ---- الحياد ----
    neutral_q = "كيف أربط حركة «كوب سكوات» بمكتبة تمارين الموقع؟"
    out, repn = ig.grounded_overlay(neutral_q, "تُربط بالسلاگ goblet-squat.")
    check("IG-T13 حياد تام للسؤال غير الحسابي (لا اكتشاف ولا استبدال)",
          repn.get("applied") is False and out == "تُربط بالسلاگ goblet-squat.",
          str(repn))
    correct_a = ("بمعادلة Mifflin-St Jeor: معدل الأيض الأساسي 1828 سعرة، "
                 "والإنفاق اليومي الكلي 2833 سعرة، وهدف السعرات اليومية 2333 "
                 "سعرة. بروتين 175 غ، كربوهيدرات 233 غ، دهون 78 غ.")
    outc, repc = ig.grounded_overlay(M2P01_Q, correct_a)
    check("IG-T14 الإجابة الصحيحة داخل التسامح لا تُمس (idempotent)",
          repc.get("applied") is False and outc == correct_a, str(repc))

    # ---- إصلاح مقيس من تجربة B51 على Kaggle (تشغيل 4 — 2026-12-23) ----
    Q003 = ("احسب لي احتياجي من السعرات: ذكر، العمر 45 سنة، الوزن 95 كغ، "
            "الطول 178 سم، النشاط نشيط جدًا، والهدف زيادة الوزن.")
    A003 = ("بمعادلة Mifflin-St Jeor: معدل الأيض الأساسي 1843 سعرة، والإنفاق "
            "اليومي الكلي 3501 سعرة، وهدف السعرات اليومية 3901 سعرة. التوزيع "
            "الافتتاحي (بروتين 30% / كارب 40% / دهون 30%): بروتين 293 غ، "
            "كربوهيدرات 390 غ، دهون 130 غ.")
    p003 = ig.extract_profile(Q003)
    v003 = ig.expected_values(p003)
    check("IG-T17 إصلاح «نشيط جدًا» المقيس من B51: القراءة very_active (1.9) "
          "لا «نشيط» (1.725) والقيم 1843/3501/3901+293/390/130 (كانت الحسابات "
          "الخاطئة تستبدل أرقامًا صحيحة — تراجع 003 بالجولة 5 التجريبية 1.0→0.583)",
          p003["activity"] == "very_active"
          and v003["tdee"] == 3501 and v003["target"] == 3901
          and v003["protein"] == 293 and v003["carbs"] == 390 and v003["fat"] == 130,
          str(v003))
    out003, rep003 = ig.grounded_overlay(Q003, A003)
    check("IG-T18 إجابة 003 الصحيحة (بعد الإصلاح) لا تُمس — idempotent "
          "(الأرقام داخل التسامح بعد القراءة الصحيحة للنشاط)",
          rep003.get("applied") is False and out003 == A003, str(rep003)[:150])

    # ---- (دفعة 52) صيغ الكتابة بلا تنوين/بتنوين بعد الألف — الفجوة الكامنة ----
    # سؤال 003 نفسه بصيغ الكتابة الشائعة: كانت كلتاهما تسقط على «نشيط»
    # (1.725) فتُحسب قيم خاطئة (TDEE 3178 بدل 3501) وتستبدل أرقامًا صحيحة
    # زورًا — نفس صنف علة 003 المقيسة بالجولة 5 التجريبية.
    for spelling in ("نشيط جدا", "نشيط جداً"):
        Q003v = Q003.replace("نشيط جدًا", spelling)
        assert spelling in Q003v, "صيغة الكتابة لم تُستبدل"
        p003v = ig.extract_profile(Q003v)
        v003v = ig.expected_values(p003v)
        out003v, rep003v = ig.grounded_overlay(Q003v, A003)
        check(f"IG-T19 صيغة «{spelling}» تُقرأ very_active (1.9) لا «نشيط» "
              "(1.725) — القيم 1843/3501/3901+293/390/130 نفسها وإجابة 003 "
              "الصحيحة لا تُمس (idempotent) — إغلاق الفجوة الكامنة (دفعة 52)",
              p003v["activity"] == "very_active"
              and v003v["tdee"] == 3501 and v003v["target"] == 3901
              and v003v["protein"] == 293 and v003v["carbs"] == 390
              and v003v["fat"] == 130
              and rep003v.get("applied") is False and out003v == A003,
              f"activity={p003v['activity']} tdee={v003v['tdee']}")

    # ---- BMI ----
    repb = ig.verify_bmi_answer(BMI_Q, "المؤشر = 75 ÷ (1.75×1.75) ≈ 24.5")
    check("IG-T15 BMI: القيمة الصحيحة 24.5 لا تُعدل (مدخل الأمتار يُطبَّع)",
          repb and repb["expected"]["bmi"] == 24 and repb["ok"],
          str(repb))
    repb2 = ig.verify_bmi_answer(BMI_Q, "المؤشر 23.1")
    check("IG-T16 BMI المنزلق يُمسك (23.1 بدل 24)",
          repb2 and not repb2["ok"] and repb2["stated"] == 23.1, str(repb2))

    n_pass = sum(1 for _, ok, _ in _results if ok)
    print(f"\n== الخلاصة: {n_pass} PASS · {len(_results) - n_pass} FAIL ==")
    return 0 if n_pass == len(_results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
