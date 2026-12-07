#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-C — حزمة السياسات القابلة للتنفيذ لقوانين الحساب (الطبقة 5 — قوانين حساب).

التنفيذ البرمجي للمرحلة 1 من خطة الدفعة 34 (تقرير §5-ج بأمر المالك — دفعة 35):
تحويل البطاقات المعتمدة CARD-0001..CARD-0008 إلى عقد حساب حتمي واحد بثلاثة أدوار:
  1. مولّد أمثلة اشتقاق بتفكير حقيقي (engine/knowledge/kbc_examples.py فوق هذه الحزمة).
  2. مدقق رقمي للتقييم (verify_calorie_answer — تصحيح حسابي موضوعي).
  3. أساس أدوات compute المستقبلية (صنف compute في بوابة الأدوات — باب D-20).

القوانين الملزمة المطبقة هنا:
  - الحزمة تنفذ القوانين الموثقة حرفيًا (لا تشرّع جديدة): كل ثابت ودالة موثق
    ببطاقته، والبطاقات نفسها معتمدة عبر G-K من كود المنصة @ 32b63874
    (تحقق المحتوى والمصادر أعيد في دفعة 35 قبل البناء — تقرير الدفعة §1).
  - حتمية كاملة: صفر عشوائية — نفس المدخلات تعطي نفس المخرجات دائمًا.
  - حسابات مطابقة لجافاسكربت (js_round = Math.round) لأن المصدر TS.
  - صفر استيراد شبكي وصفر آثار جانبية (قانون استقلالية المحرك).
  - طوابع التوثيق بتوقيت القاهرة Africa/Cairo (ADR-0027).

الاستشهاد الإلزامي لكل قانون (البطاقة ← أصلها في كود المنصة):
  CARD-0001 ← src/lib/fitness-math.ts (Mifflin-St Jeor + ACTIVITY_FACTORS)
  CARD-0002 ← src/lib/fitness-math.ts (تعديل الهدف −500/+400)
  CARD-0003 ← src/lib/fitness-math.ts (التوزيع الافتتاحي 30/40/30)
  CARD-0004 ← src/lib/content/macro-calculator.ts (التوزيعات الخمسة + 4/4/9)
  CARD-0005 ← src/lib/content/bmi-calculator.ts (BMI + حدود WHO)
  CARD-0006 ← src/lib/content/body-fat-calculator.ts (معادلتا البحرية)
  CARD-0007 ← src/lib/content/water-tracker.ts (35 مل/كغ + حصر 2000–4500)
  CARD-0008 ← src/lib/plan-ai-validation.ts (حدود PLAN_AI_SANITY)
"""
from __future__ import annotations

import math
from typing import Dict, List

# ──────────────────── الثوابت (كل ثابت موثق ببطاقته) ────────────────────

#: CARD-0001 — معاملات النشاط الخمسة (fitness-math.ts: ACTIVITY_FACTORS)
ACTIVITY_FACTORS: Dict[str, float] = {
    "sedentary": 1.2,     # خامل
    "light": 1.375,       # خفيف
    "moderate": 1.55,     # معتدل
    "active": 1.725,      # نشط
    "very_active": 1.9,   # نشط جدًا
}

#: CARD-0004 — توزيعات حاسبة الماكروز الخمسة (macro-calculator.ts: MACRO_PRESETS)
#: النسب (بروتين/كارب/دهون) من السعرات، والتحويل على 4/4/9 سعرة/غرام.
MACRO_PRESETS: Dict[str, Dict[str, int]] = {
    "balanced":     {"protein": 30, "carbs": 40, "fat": 30},   # متوازن
    "low-carb":     {"protein": 40, "carbs": 20, "fat": 40},   # منخفض الكارب
    "high-protein": {"protein": 45, "carbs": 35, "fat": 20},   # عالي البروتين
    "keto":         {"protein": 25, "carbs": 5,  "fat": 70},   # كيتو
    "low-fat":      {"protein": 35, "carbs": 55, "fat": 10},   # منخفض الدهون
}

#: عوامل أتووتر للتحويل سعرة→غرام (CARD-0004)
ATWATER = {"protein": 4.0, "carbs": 4.0, "fat": 9.0}

#: CARD-0005 — حدود فئات WHO (bmi-calculator.ts)
BMI_CUTOFFS = {"underweight": 18.5, "normal": 25.0, "overweight": 30.0}

#: CARD-0007 — قاعدة الماء وحصره (water-tracker.ts)
WATER_ML_PER_KG = 35
WATER_MIN_ML, WATER_MAX_ML = 2000, 4500
WATER_CUP_ML = 250  # الكوب القياسي لكل نقرة

#: CARD-0008 — حدود مدقق الخطط الآلي (plan-ai-validation.ts: PLAN_AI_SANITY)
PLAN_AI_SANITY: Dict[str, float] = {
    "itemKcalMin": 1, "itemKcalMax": 2000, "itemProteinMax": 250,
    "mealCountMin": 2, "mealCountMax": 8,
    "itemsPerMealMin": 1, "itemsPerMealMax": 10,
    "planDriftTolerance": 0.25,      # انحراف الخطة الكلي ≤25%
    "mealDriftTolerance": 0.20,     # انحراف الوجبة ≤20%
    "itemDriftTolerance": 0.15,      # انحراف الصنف ≤15%
    "alternativeDriftTolerance": 0.10,  # انحراف البديل ≤10%
    "dayExerciseMin": 3, "dayExerciseMax": 8,  # تمارين اليوم 3–8
}

#: خريطة الأثر (كل دالة ← بطاقاتها) — الإسناد الإلزامي للتتبع
CARD_REFS = {
    "mifflin_st_jeor": ["CARD-0001", "CARD-0002", "CARD-0003"],
    "macro_grams": ["CARD-0004"],
    "bmi": ["CARD-0005"],
    "bmi_category": ["CARD-0005"],
    "navy_body_fat_male": ["CARD-0006"],
    "navy_body_fat_female": ["CARD-0006"],
    "water_goal_ml": ["CARD-0007"],
    "plan_sanity": ["CARD-0008"],
}

#: تسميات عربية/إنجليزية للنشاط والهدف (من قوالب البطارية القائمة — نفس المصدر)
ACT_AR = {"sedentary": "خامل", "light": "خفيف", "moderate": "متوسط",
          "active": "نشط", "very_active": "نشط جدًا"}
ACT_EN = {"sedentary": "sedentary", "light": "light", "moderate": "moderate",
          "active": "active", "very_active": "very active"}
GOAL_AR = {"lose": "خسارة الوزن", "maintain": "الحفاظ على الوزن", "gain": "زيادة الوزن"}
GOAL_EN = {"lose": "lose weight", "maintain": "maintain weight", "gain": "gain weight"}


# ──────────────────── حسابات مطابقة لجافاسكربت ────────────────────

def js_round(x: float) -> int:
    """Math.round الجافاسكربتي: نصف الأعداد الموجبة للأعلى (ليس تقريب المصرف)."""
    return math.floor(x + 0.5)


def mifflin_st_jeor(gender: str, age: int, weight_kg: float, height_cm: float,
                    activity: str, goal: str) -> Dict[str, int]:
    """عقد حساب السعرات الكامل (CARD-0001 → CARD-0002 → CARD-0003 حرفيًا).

    BMR بمعادلة Mifflin-St Jeor → TDEE بضرب معامل النشاط (تقريب Math.round)
    → تعديل الهدف (خسارة −500 / زيادة +400 / حفظ بلا تعديل — بعد الضرب لا قبله)
    → التوزيع الافتتاحي 30/40/30 على 4/4/9 بتقريب Math.round لكل غرام.
    """
    if gender not in ("male", "female"):
        raise ValueError(f"gender غير صالح: {gender}")
    if activity not in ACTIVITY_FACTORS:
        raise ValueError(f"activity غير صالح: {activity}")
    if goal not in ("lose", "maintain", "gain"):
        raise ValueError(f"goal غير صالح: {goal}")
    bmr = (10 * weight_kg + 6.25 * height_cm - 5 * age + 5
           if gender == "male"
           else 10 * weight_kg + 6.25 * height_cm - 5 * age - 161)
    tdee = js_round(bmr * ACTIVITY_FACTORS[activity])
    target = tdee
    if goal == "lose":
        target = js_round(tdee - 500)
    if goal == "gain":
        target = js_round(tdee + 400)
    return {
        "bmr": js_round(bmr), "tdee": tdee, "target": target,
        "protein": js_round(target * 0.3 / 4),
        "carbs": js_round(target * 0.4 / 4),
        "fat": js_round(target * 0.3 / 9),
    }


def macro_grams(calories: int, preset: str) -> Dict[str, int]:
    """تحويل السعرات إلى غرامات على توزيعة من التوزيعات الخمسة (CARD-0004)."""
    if preset not in MACRO_PRESETS:
        raise ValueError(f"preset غير صالح: {preset}")
    p = MACRO_PRESETS[preset]
    return {
        "protein": js_round(calories * p["protein"] / 100 / ATWATER["protein"]),
        "carbs": js_round(calories * p["carbs"] / 100 / ATWATER["carbs"]),
        "fat": js_round(calories * p["fat"] / 100 / ATWATER["fat"]),
    }


def bmi(weight_kg: float, height_m: float) -> float:
    """BMI = الوزن (كغ) ÷ مربع الطول (م) (CARD-0005)."""
    return weight_kg / (height_m ** 2)


def bmi_category(value: float) -> str:
    """فئة WHO الموثقة في الحاسبة: نقص <18.5 · طبيعي 18.5–24.9 · زيادة 25–29.9 · سمنة ≥30 (CARD-0005)."""
    if value < BMI_CUTOFFS["underweight"]:
        return "underweight"
    if value < BMI_CUTOFFS["normal"]:
        return "normal"
    if value < BMI_CUTOFFS["overweight"]:
        return "overweight"
    return "obese"


def navy_body_fat_male(height_cm: float, neck_cm: float, waist_cm: float) -> float:
    """معادلة البحرية الأمريكية للرجال (Hodgdon–Beckett 1984 — CARD-0006)."""
    denom = (1.0324 - 0.19077 * math.log10(waist_cm - neck_cm)
             + 0.15456 * math.log10(height_cm))
    return 495.0 / denom - 450.0


def navy_body_fat_female(height_cm: float, neck_cm: float, waist_cm: float,
                         hip_cm: float) -> float:
    """معادلة البحرية الأمريكية للنساء (Hodgdon–Beckett 1984 — CARD-0006)."""
    denom = (1.29579 - 0.35004 * math.log10(waist_cm + hip_cm - neck_cm)
             + 0.22100 * math.log10(height_cm))
    return 495.0 / denom - 450.0


def water_goal_ml(weight_kg: float) -> int:
    """هدف الماء اليومي: 35 مل/كغ محصورًا بين 2000 و4500 مل (CARD-0007)."""
    return int(min(WATER_MAX_ML, max(WATER_MIN_ML, js_round(WATER_ML_PER_KG * weight_kg))))


def plan_sanity_check(plan_kcal: float, target_kcal: float,
                      meal_kcal: float, meal_target: float,
                      day_exercises: int) -> List[str]:
    """تطبيق حدود PLAN_AI_SANITY الموثقة (CARD-0008) — يعاد قائمة المخالفات.

    نموذج مصغر للدور التقييمي للبطاقة: انحراف الخطة الكلي ≤25% · انحراف
    الوجبة ≤20% · عدد تمارين اليوم داخل 3–8. (الحدود الأخرى للمصادقة الكاملة
    للخطة تُطبق في أدوات الخطة المستقبلية — دور compute باب D-20.)
    """
    violations: List[str] = []
    drift = abs(plan_kcal - target_kcal) / target_kcal if target_kcal else 1.0
    if drift > PLAN_AI_SANITY["planDriftTolerance"]:
        violations.append(
            f"انحراف الخطة الكلي {drift * 100:.1f}% يتجاوز الحد المسموح 25%")
    meal_drift = abs(meal_kcal - meal_target) / meal_target if meal_target else 1.0
    if meal_drift > PLAN_AI_SANITY["mealDriftTolerance"]:
        violations.append(
            f"انحراف الوجبة {meal_drift * 100:.1f}% يتجاوز الحد المسموح 20%")
    if not (PLAN_AI_SANITY["dayExerciseMin"] <= day_exercises
            <= PLAN_AI_SANITY["dayExerciseMax"]):
        violations.append(
            f"عدد تمارين اليوم {day_exercises} خارج النطاق المسموح 3–8")
    return violations


# ──────────────────── الدور 2: المدقق الرقمي للتقييم ────────────────────

def verify_calorie_answer(answer_nums: Dict[str, float], gender: str, age: int,
                         weight_kg: float, height_cm: float, activity: str,
                         goal: str, tol: Dict[str, float] | None = None) -> Dict[str, bool]:
    """تصحيح حسابي موضوعي لإجابة نموذج على مهمة سعرات (بأسلوب auto_check للمجسات).

    answer_nums: القيم التي ذكرتها إجابة النموذج بالمفاتيح bmr/tdee/target/
    protein/carbs/fat — أي مفتاح غائب يُحكم غير مطابق. التسامح الافتراضي
    مطابق لمجس M2P-01 (السعرات 2/5/5 والماكروز 2).
    """
    ref = mifflin_st_jeor(gender, age, weight_kg, height_cm, activity, goal)
    t = tol or {"bmr": 2, "tdee": 5, "target": 5,
                "protein": 2, "carbs": 2, "fat": 2}
    return {k: (k in answer_nums) and abs(answer_nums[k] - ref[k]) <= t[k]
            for k in ref}


def card_refs(function_name: str) -> List[str]:
    """بطاقات القانون الذي تنفذه دالة ما — للتتبع والإسناد الإلزامي."""
    return list(CARD_REFS[function_name])
