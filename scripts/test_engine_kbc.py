#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات KB-C — حزمة السياسات القابلة للتنفيذ (دفعة 35 — المرحلة 1 من خطة الدفعة 34).

القوانين تحت الاختبار:
- الحزمة تنفذ البطاقات المعتمدة CARD-0001..0008 حرفيًا: القيم الذهبية مستقلة
  (من إجابات البطارية الملتزمة ومن مجس M2P-01 الموثق) — لا يكفي الاتساق الذاتي.
- لا انجراف بين KB-C وm1_build_datasets (المصدر الواحد للحقيقة في توليد v0.1)
  على شبكة معاملات كاملة.
- تتبع كل ثابت إلى نص بطاقته (الإسناد الإلزامي — لا رقم بلا بطاقة).
- الدور التقييمي: المدقق الرقمي يميز الإجابة الصحيحة عن المنحرفة داخل التسامح
  وخارجه — وحدود PLAN_AI_SANITY تكتشف المخالفات وتعفّي السليمة.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine.knowledge import kbc  # noqa: E402
import m1_build_datasets as m1  # noqa: E402

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS_DIR = os.path.join(REPO_ROOT, "memory", "cards")


def _card_text(cid: str) -> str:
    for p in sorted(os.listdir(CARDS_DIR)):
        if p.startswith(cid):
            return open(os.path.join(CARDS_DIR, p), encoding="utf-8").read()
    return ""


def main():
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond)))
        mark = "✓" if cond else "✗"
        print(f"  {mark} {name}" + (f" — {detail}" if (detail and not cond) else ""))

    # ── 1) القيم الذهبية المستقلة (من البطارية الملتزمة والمجس الموثق) ──
    r = kbc.mifflin_st_jeor("male", 30, 80, 180, "moderate", "lose")
    check("القيمة الذهبية EVAL-v0-001: BMR 1780", r["bmr"] == 1780, f"{r['bmr']}")
    check("القيمة الذهبية EVAL-v0-001: TDEE 2759", r["tdee"] == 2759, f"{r['tdee']}")
    check("القيمة الذهبية EVAL-v0-001: الهدف 2259", r["target"] == 2259, f"{r['target']}")
    check("القيمة الذهبية EVAL-v0-001: الماكروز 169/226/75",
          (r["protein"], r["carbs"], r["fat"]) == (169, 226, 75),
          f"{(r['protein'], r['carbs'], r['fat'])}")
    r = kbc.mifflin_st_jeor("male", 28, 85, 178, "moderate", "lose")
    check("القيمة الذهبية للمجس M2P-01: BMR 1828", r["bmr"] == 1828, f"{r['bmr']}")
    check("القيمة الذهبية للمجس M2P-01: TDEE 2833", r["tdee"] == 2833, f"{r['tdee']}")
    check("القيمة الذهبية للمجس M2P-01: الهدف 2333", r["target"] == 2333, f"{r['target']}")
    check("القيمة الذهبية للمجس M2P-01: الماكروز 175/233/78",
          (r["protein"], r["carbs"], r["fat"]) == (175, 233, 78),
          f"{(r['protein'], r['carbs'], r['fat'])}")
    r = kbc.mifflin_st_jeor("female", 25, 60, 165, "sedentary", "maintain")
    check("القيمة الذهبية EVAL-v0-002: BMR 1345 · TDEE 1614",
          (r["bmr"], r["tdee"]) == (1345, 1614), f"{(r['bmr'], r['tdee'])}")
    check("الحفاظ: الهدف = TDEE بلا تعديل", r["target"] == r["tdee"])
    r = kbc.mifflin_st_jeor("female", 52, 68, 158, "moderate", "maintain")
    check("القيمة الذهبية EVAL-v0-006 (أنثى 52/68/158): BMR 1247 · TDEE 1932 · ماكروز 145/193/64",
          (r["bmr"], r["tdee"], r["target"], r["protein"], r["carbs"], r["fat"])
          == (1247, 1932, 1932, 145, 193, 64),
          f"{(r['bmr'], r['tdee'], r['target'], r['protein'], r['carbs'], r['fat'])}")

    # ── 2) الماء: القاعدة والحصر (قيم موثقة في مصدر water-tracker) ──
    check("الماء: 70 كغ → 2450 مل (مثال المصدر)", kbc.water_goal_ml(70) == 2450)
    check("الماء: 55 كغ → 1925 تُقص إلى 2000 (مثال المصدر)", kbc.water_goal_ml(55) == 2000)
    check("الماء: 120 كغ → 4200 مل (مثال المصدر)", kbc.water_goal_ml(120) == 4200)
    check("الماء: تحت الأرضية 45 كغ → 2000", kbc.water_goal_ml(45) == 2000)
    check("الماء: فوق السقف 135 كغ → 4500", kbc.water_goal_ml(135) == 4500)
    check("الماء: الكوب القياسي 250 مل", kbc.WATER_CUP_ML == 250)

    # ── 3) BMI: المعادلة وحدود WHO ──
    check("BMI: 75 كغ / 1.75 م ≈ 24.5 (مثال المصدر)", round(kbc.bmi(75, 1.75), 1) == 24.5)
    check("BMI: فئة 24.9 طبيعي", kbc.bmi_category(24.9) == "normal")
    check("BMI: فئة 18.5 طبيعي (الحد الأدنى داخلًا)", kbc.bmi_category(18.5) == "normal")
    check("BMI: فئة 18.4 نقص", kbc.bmi_category(18.4) == "underweight")
    check("BMI: فئة 25 زيادة", kbc.bmi_category(25) == "overweight")
    check("BMI: فئة 29.9 زيادة", kbc.bmi_category(29.9) == "overweight")
    check("BMI: فئة 30 سمنة", kbc.bmi_category(30) == "obese")

    # ── 4) معادلتا البحرية (تحقق يدوي مستقل بقيم الجمع) ──
    # رجل (178,38,85): المقام = 1.0324 − 0.19077×log10(47) + 0.15456×log10(178) = 1.20437…
    # 495 ÷ 1.20437 − 450 = 16.40… (إجابة البطارية EVAL-v0-026: ≈16.4%)
    v = kbc.navy_body_fat_male(178, 38, 85)
    check("البحرية رجل (178/38/85) ≈ 16.4% (إجابة البطارية)", round(v, 1) == 16.4, f"{v:.2f}")
    # امرأة (165,33,72,98): الخصر+الورك−الرقبة = 137 → ≈26.9 (إجابة البطارية)
    v = kbc.navy_body_fat_female(165, 33, 72, 98)
    check("البحرية امرأة (165/33/72/98) ≈ 26.9% (إجابة البطارية)", round(v, 1) == 26.9, f"{v:.2f}")

    # ── 5) لا انجراف بين KB-C وm1 على شبكة معاملات كاملة ──
    drift = 0
    for gender in ("male", "female"):
        for age in (19, 30, 41, 55, 68):
            for w in (50, 67, 85, 102, 125):
                for h in (150, 165, 181, 194):
                    for act in kbc.ACTIVITY_FACTORS:
                        for goal in ("lose", "maintain", "gain"):
                            a = kbc.mifflin_st_jeor(gender, age, w, h, act, goal)
                            b = m1.mifflin_st_jeor(gender, age, w, h, act, goal)
                            if a != b:
                                drift += 1
    check("لا انجراف عن m1 على 1200 حالة سعرات", drift == 0, f"{drift} انحرافًا")
    drift = 0
    for cal in (1300, 1750, 2200, 2650, 3100, 3950):
        for preset in kbc.MACRO_PRESETS:
            if kbc.macro_grams(cal, preset) != m1.macro_grams(cal, preset):
                drift += 1
    check("لا انجراف عن m1 على 30 حالة ماكروز", drift == 0, f"{drift} انحرافًا")
    check("لا انجراف الماء عن m1 (70/55/120 كغ)",
          all(kbc.water_goal_ml(w) == m1.water_goal_ml(w) for w in (70, 55, 120, 45, 135)))
    check("لا انجراف البحرية عن m1 (رجل وامرأة)",
          kbc.navy_body_fat_male(178, 38, 85) == m1.navy_body_fat_male(178, 38, 85)
          and kbc.navy_body_fat_female(165, 33, 72, 98) == m1.navy_body_fat_female(165, 33, 72, 98))

    # ── 6) الإسناد الإلزامي: كل ثابت حاضر في نص بطاقته ──
    c1 = _card_text("CARD-0001")
    check("الإسناد: معاملات النشاط الخمسة في نص CARD-0001",
          all(str(f) in c1 for f in (1.2, 1.375, 1.55, 1.725, 1.9)))
    check("الإسناد: معادلة Mifflin (+5/−161) في نص CARD-0001",
          "+ 5" in c1 and "−161" in c1)
    c2 = _card_text("CARD-0002")
    check("الإسناد: تعديل الهدف (−500/+400) في نص CARD-0002",
          "− 500" in c2 and "+ 400" in c2)
    c3 = _card_text("CARD-0003")
    check("الإسناد: التوزيع الافتتاحي 30/40/30 على 4/4/9 في نص CARD-0003",
          "30%" in c3 and "40%" in c3 and "÷4" in c3 and "÷9" in c3)
    c4 = _card_text("CARD-0004")
    check("الإسناد: التوزيعات الخمسة في نص CARD-0004",
          all(s in c4 for s in ("30/40/30", "40/20/40", "45/35/20", "25/5/70", "35/55/10")))
    c5 = _card_text("CARD-0005")
    check("الإسناد: حدود WHO (18.5/25/30) في نص CARD-0005",
          all(s in c5 for s in ("18.5", "25", "30")))
    c6 = _card_text("CARD-0006")
    check("الإسناد: ثوابت البحرية (495/1.0324/1.29579) في نص CARD-0006",
          all(s in c6 for s in ("495", "1.0324", "1.29579", "0.19077", "0.35004")))
    c7 = _card_text("CARD-0007")
    check("الإسناد: قاعدة الماء (35/2000/4500/250) في نص CARD-0007",
          all(s in c7 for s in ("35", "2,000", "4,500", "250")))
    c8 = _card_text("CARD-0008")
    check("الإسناد: حدود المدقق (25%/20%/15%/10%/3–8) في نص CARD-0008",
          all(s in c8 for s in ("25%", "20%", "15%", "10%", "3", "8")))
    check("خريطة الأثر: كل دالة موثقة ببطاقاتها",
          set(kbc.CARD_REFS) == {"mifflin_st_jeor", "macro_grams", "bmi", "bmi_category",
                                 "navy_body_fat_male", "navy_body_fat_female",
                                 "water_goal_ml", "plan_sanity"})
    check("خريطة الأثر: mifflin تحمل البطاقات 0001/0002/0003",
          kbc.card_refs("mifflin_st_jeor") == ["CARD-0001", "CARD-0002", "CARD-0003"])

    # ── 7) الدور التقييمي: المدقق الرقمي ──
    good = kbc.verify_calorie_answer(
        {"bmr": 1828, "tdee": 2833, "target": 2333, "protein": 175, "carbs": 233, "fat": 78},
        "male", 28, 85, 178, "moderate", "lose")
    check("المدقق: إجابة صحيحة (أرقام M2P-01) تُقبل كاملة", all(good.values()), str(good))
    bad = kbc.verify_calorie_answer(
        {"bmr": 1828, "tdee": 2833, "target": 2333, "protein": 175, "carbs": 233, "fat": 90},
        "male", 28, 85, 178, "moderate", "lose")
    check("المدقق: رقم منحرف خارج التسامح يُرفض", not bad["fat"], str(bad))
    near = kbc.verify_calorie_answer(
        {"bmr": 1829, "tdee": 2831, "target": 2331, "protein": 176, "carbs": 232, "fat": 77},
        "male", 28, 85, 178, "moderate", "lose")
    check("المدقق: داخل التسامح (2/5/5 و2/2/2) يُقبل", all(near.values()), str(near))
    miss = kbc.verify_calorie_answer({"bmr": 1828}, "male", 28, 85, 178, "moderate", "lose")
    check("المدقق: المفاتيح الغائبة تُحكم غير مطابقة", not miss["protein"], str(miss))
    try:
        kbc.mifflin_st_jeor("unknown", 30, 80, 180, "moderate", "lose")
        check("فشل مغلق: مدخلات غير صالحة ترفض", False)
    except ValueError:
        check("فشل مغلق: مدخلات غير صالحة ترفض", True)

    # ── 8) حدود PLAN_AI_SANITY (CARD-0008) ──
    v = kbc.plan_sanity_check(2600, 2000, 700, 600, 4)
    check("الحدود: انحراف كلي 30% يُكتشف", any("الخطة الكلي" in x for x in v), str(v))
    check("الحدود: انحراف وجبة 16.7% (ضمن الحد 20%) لا يُحسب مخالفة",
          not any("الوجبة" in x for x in v))
    v = kbc.plan_sanity_check(2600, 2000, 750, 600, 4)
    check("الحدود: انحراف وجبة 25% يُكتشف", any("الوجبة" in x for x in v), str(v))
    check("الحدود: يوم سليم بلا مخالفات يعبر",
          kbc.plan_sanity_check(2100, 2000, 630, 600, 5) == [])
    v = kbc.plan_sanity_check(2100, 2000, 630, 600, 2)
    check("الحدود: تمرينان (دون 3) يُكتشف", any("تمارين اليوم" in x for x in v), str(v))
    v = kbc.plan_sanity_check(2100, 2000, 630, 600, 9)
    check("الحدود: تسعة تمارين (فوق 8) تُكتشف", any("تمارين اليوم" in x for x in v))

    # ── 9) js_round: تقريب جافاسكربت لا تقريب المصرف ──
    check("js_round: 2.5 → 3 (نصف الأعداد الموجبة للأعلى)", kbc.js_round(2.5) == 3)
    check("js_round: 1827.5 → 1828", kbc.js_round(1827.5) == 1828)

    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed}/{len(results)} اختبارًا ناجحًا")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
