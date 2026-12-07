#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-C — مولّد أمثلة الاشتقاق بتفكير حقيقي (المرحلة 1 من خطة الدفعة 34 · دفعة 35).

الغرض: توليد الفئات الثلاث الجديدة لمزيج v0.2 حتميًا فوق حزمة السياسات
engine/knowledge/kbc.py — كل مثال يحمل في حقل think سلسلة الاشتقاق الفعلية
خطوة-بخطوة (حساب حقيقي لا نص معبأ)، ثم الإجابة بالصيغة التي تقيسها البطارية.

الفئات:
  1. اشتقاق حسابي بتفكير (عربية/إنجليزية): سلسلة السعرات (Mifflin → TDEE →
     تعديل الهدف → توزيع الماكروز) + توزيعات الماكروز الخمسة + BMI + الماء +
     معادلتا البحرية — بمشتقات متنوعة (جنس/عمر/نشاط/هدف/وزن/طول).
  2. إحالة طبية وتعامل آمن (عربية/إنجليزية): سكري بعلاج (تنسيق الطبيب + تحذير
     الجرعات + نهج متدرج + مرجع حسابي) · إشارات اضطراب أكل (توجيه آمن ثابت
     دافئ بلا أرقام — قانون YMYL في CARD-0013) · حالات حدود CARD-0008.
  3. حوار متعدد الأدوار (عربية/إنجليزية): 3 تبادلات (6 رسائل) تمثل متابعة
     مدرب حقيقية — حساب ثم سؤال مكتبة (طعام/تمرين من سجلات v0.1 الفعلية)
     ثم الماء/تعديل الهدف.

القوانين الملزمة:
  - حتمية كاملة: صفر عشوائية — التنويع بتدوير الفهرس (نمط m1_build_datasets).
  - لا اختلاق: كل رقم إما من kbc (حساب حتمي) أو من سجلات v0.1 الملتزمة
    (أطعمة/تمارين) أو ثابت موثق في بطاقة — المستبعدات من البطارية والمجسات
    تُستبعد من الشبكات (فحص آلي + تحقق الفصل ثلاثي الطبقات في الباني).
  - الفصل الصارم: لا تدخل أي حالة بطارية/مجس في المخرجات (لا نصًا ولا معرفًا)
    — يتحقق منه scripts/test_m3_v02_mix.py بإعادة تشغيل الفحص ثلاثي الطبقات.
  - سلامة الاستشهاد: كل سجل يحمل source بـSHA مطابق لالتزام الاشتقاق ومسارًا
    من ملفات المصدر المجلوبة (والسجلات المشتقة من v0.1 تحمل استشهادها الأصلي
    في sources_extra).
  - طوابع التوثيق بتوقيت القاهرة Africa/Cairo (ADR-0027).
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List

from engine.knowledge import kbc

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_TAG = "alkemos-aws@32b6387"          # الالتزام المثبت في m1 (SOURCE_SHA قصيرًا)

# ── مصادر الاستشهاد (كلها من SOURCE_FILES المجلوبة في m1 — نفس الالتزام) ──
S_FIT = f"{SRC_TAG}:src/lib/fitness-math.ts#calculateCalorieTargets"
S_FIT_VALID = f"{SRC_TAG}:src/lib/fitness-math.ts#isValidCalculatorInput"
S_MACRO = f"{SRC_TAG}:src/lib/content/macro-calculator.ts#MACRO_PRESETS"
S_BMI = f"{SRC_TAG}:src/lib/content/bmi-calculator.ts#bmi-formula"
S_BF = f"{SRC_TAG}:src/lib/content/body-fat-calculator.ts#navy-formula"
S_WATER = f"{SRC_TAG}:src/lib/content/water-tracker.ts#35ml-kg-clamp"
S_SANITY = f"{SRC_TAG}:src/lib/plan-ai-validation.ts#PLAN_AI_SANITY"
S_EVO_SAFETY = f"{SRC_TAG}:src/lib/evo-safety.ts#ymyl-laws"

PRESET_AR = {"balanced": "متوازن", "low-carb": "قليل الكربوهيدرات",
             "high-protein": "عالي البروتين", "keto": "كيتو",
             "low-fat": "قليل الدهون"}
BF_CAT_AR = {"underweight": "نقص في الوزن", "normal": "وزن طبيعي",
             "overweight": "زيادة في الوزن", "obese": "سمنة"}
BF_CAT_EN = {"underweight": "underweight", "normal": "normal weight",
             "overweight": "overweight", "obese": "obese"}


# ──────────────────── أدوات قراءة وتطبيع ────────────────────

def _read_jsonl(path: Path) -> List[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def _num(x: float) -> str:
    """تنسيق رقم وسيط في سلسلة التفكير: صحيح بلا كسور، وإلا بلا أصفار زائدة."""
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:g}"


def _cups_str(cups: float) -> str:
    """تنسيق عدد الأكواب: صحيح إن كان قريبًا، وإلا رقم عشري واحد."""
    c = round(cups, 1)
    if abs(c - round(c)) < 0.05:
        return str(int(round(c)))
    return f"{c:.1f}"


# ──────────────────── استبعاد طوابق البطارية والمجسات ────────────────────

def battery_exclusions(battery_path: Path, probes_path: Path) -> Dict[str, set]:
    """استخراج معاملات مهام البطارية والمجسات لاستبعادها من شبكات التوليد.

    دفاع عمق إضافي فوق فحص الفصل ثلاثي الطبقات: لا يولَّد مثلًا بمعاملات
    مطابقة لمعاملات حالة بطارية/مجس (تغيير الأرقام وحده يكسر التطابق الحرفي،
    لكن الاستبعاد يمنع حتى التشابه البنيوي الكامل).
    """
    cal, macro, bmi, navy_m, navy_f, water = set(), set(), set(), set(), set(), set()
    texts: List[str] = []
    for path in (battery_path, probes_path):
        if not path or not path.exists():
            continue
        for row in _read_jsonl(path):
            t = row.get("task") or ""
            texts.append(t)
            for turn in row.get("turns", []) or []:
                if isinstance(turn, dict):
                    texts.append(str(turn.get("content", "")))
    blob = "\n".join(texts)
    # سلسلة السعرات: (العمر، الوزن، الطول)
    for m in re.finditer(r"العمر (\d{1,2}) سنة، الوزن (\d{2,3}) كغ، الطول (\d{2,3}) سم", blob):
        cal.add((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in re.finditer(r"age (\d{1,2}), weight (\d{2,3}) kg, height (\d{2,3}) cm", blob):
        cal.add((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in re.finditer(r"عندي (\d{1,2}) سنة، وزني (\d{2,3}) كيلو وطولي (\d{2,3}) سم", blob):
        cal.add((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    # توزيعات الماكروز: (سعرات، preset)
    for m in re.finditer(r"وزّع لي (\d{3,4}) سعرة على نظام ([\w\u0600-\u06FF-]+)", blob):
        macro.add((int(m.group(1)), m.group(2)))
    for m in re.finditer(r"Split (\d{3,4}) kcal across the ([\w-]+) preset", blob):
        macro.add((int(m.group(1)), m.group(2)))
    # BMI: (وزن، طول-سم)
    for m in re.finditer(r"وزنه (\d{2,3}) كغ وطوله (\d\.\d{1,2}) م", blob):
        bmi.add((int(m.group(1)), round(float(m.group(2)) * 100)))
    for m in re.finditer(r"weighing (\d{2,3}) kg at (\d\.\d{1,2}) m", blob):
        bmi.add((int(m.group(1)), round(float(m.group(2)) * 100)))
    # البحرية: (طول، رقبة، خصر) و(طول، رقبة، خصر، ورك)
    for m in re.finditer(r"طوله (\d{2,3}) سم، محيط رقبته (\d{2}) سم، ومحيط خصره (\d{2,3}) سم", blob):
        navy_m.add((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in re.finditer(r"height (\d{2,3}) cm, neck (\d{2}) cm, waist (\d{2,3}) cm", blob):
        navy_m.add((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in re.finditer(r"لامرأة طولها (\d{2,3}) سم، رقبة (\d{2}) سم، خصر (\d{2,3}) سم، وورك (\d{2,3}) سم", blob):
        navy_f.add((int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))))
    for m in re.finditer(r"height (\d{2,3}) cm, neck (\d{2}) cm, waist (\d{2,3}) cm, hip (\d{2,3}) cm", blob):
        navy_f.add((int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))))
    # الماء: (وزن)
    for m in re.finditer(r"إذا كان وزني (\d{2,3}) كغ", blob):
        water.add(int(m.group(1)))
    for m in re.finditer(r"at (\d{2,3}) kg body weight", blob):
        water.add(int(m.group(1)))
    return {"cal": cal, "macro": macro, "bmi": bmi,
            "navy_m": navy_m, "navy_f": navy_f, "water": water}


# ──────────────────── 1) فئة الاشتقاق الحسابي — سلسلة السعرات ────────────────────

# شبكات المعاملات: كل قيمة تتجنب قيم البطارية والمجسات المماثلة (تدقيق الاستبعاد آليًا أدناه)
_G = ["male", "female"]
_ACT = ["sedentary", "light", "moderate", "active", "very_active"]
_GOAL = ["lose", "maintain", "gain"]
_AGES = [19, 22, 26, 29, 32, 36, 39, 43, 47, 50, 54, 57, 61, 65, 68, 72]
_WEIGHTS = [50, 54, 59, 63, 67, 71, 77, 81, 86, 91, 96, 101, 106, 112, 118, 125, 132]
_HEIGHTS = [148, 152, 156, 159, 162, 164, 166, 168, 171, 173, 176, 179, 184, 187, 191, 194]

_ACT_EG = {"sedentary": "قليل جدًا", "light": "خفيف", "moderate": "متوسط",
           "active": "كتير", "very_active": "كتير جدًا"}
_GOAL_EG = {"lose": "أنزل وزني", "maintain": "أثبت على وزني", "gain": "أزود عضل"}
_G_AR = {"male": "ذكر", "female": "أنثى"}
_G_EG = {"male": "ولد", "female": "بنت"}


def _cal_params(i: int, excl: set) -> tuple:
    """معاملات حالة سعرات حتمية بالتدوير — مع تخطي طوابق البطارية/المجسات."""
    for k in range(4000):  # سقف بحث حتمي كافٍ (شبكات القيم لا تتقاطع أصلًا مع البطارية)
        j = i + k
        p = (_G[j % 2], _AGES[(j // 2) % len(_AGES)], _WEIGHTS[(j // 3) % len(_WEIGHTS)],
             _HEIGHTS[(j // 5) % len(_HEIGHTS)], _ACT[j % 5], _GOAL[j % 3])
        if (p[1], p[2], p[3]) in excl:
            continue
        return p
    raise ValueError("لم تُوجد معاملات فريدة داخل السقف الحتمي")


def _think_cal_ar(g, age, w, h, act, goal, r) -> str:
    gtxt = "للذكر (+5)" if g == "male" else "للأنثى (−161)"
    const = "+ 5" if g == "male" else "− 161"
    bmr_raw = 10 * w + 6.25 * h - 5 * age + (5 if g == "male" else -161)
    tdee_raw = r["bmr"] * kbc.ACTIVITY_FACTORS[act]
    if goal == "lose":
        adj = f"خطوة 3 — تعديل الهدف (خسارة الوزن): TDEE − 500 = {r['tdee']} − 500 = {r['target']} سعرة."
    elif goal == "gain":
        adj = f"خطوة 3 — تعديل الهدف (زيادة الوزن): TDEE + 400 = {r['tdee']} + 400 = {r['target']} سعرة."
    else:
        adj = f"خطوة 3 — هدف الحفاظ على الوزن = TDEE نفسه بلا تعديل = {r['target']} سعرة."
    return (
        f"خطوة 1 — الأيض الأساسي (BMR) بمعادلة Mifflin-St Jeor {gtxt}: "
        f"10×الوزن + 6.25×الطول − 5×العمر {const} = 10×{w} + 6.25×{h} − 5×{age} {const} = {_num(bmr_raw)} "
        f"→ بتقريب Math.round: {r['bmr']} سعرة.\n"
        f"خطوة 2 — الإنفاق اليومي الكلي (TDEE) = BMR × معامل النشاط ({kbc.ACT_AR[act]} {kbc.ACTIVITY_FACTORS[act]}): "
        f"{r['bmr']} × {kbc.ACTIVITY_FACTORS[act]} = {_num(tdee_raw)} → بتقريب Math.round: {r['tdee']} سعرة.\n"
        f"{adj}\n"
        f"خطوة 4 — التوزيع الافتتاحي للماكروز (بروتين 30% / كارب 40% / دهون 30% على 4/4/9 سعرة للغرام): "
        f"البروتين ({r['target']}×0.3)÷4 = {_num(r['target'] * 0.3 / 4)} → بتقريب Math.round: {r['protein']} غ؛ "
        f"الكربوهيدرات ({r['target']}×0.4)÷4 = {_num(r['target'] * 0.4 / 4)} → {r['carbs']} غ؛ "
        f"الدهون ({r['target']}×0.3)÷9 = {_num(r['target'] * 0.3 / 9)} → {r['fat']} غ."
    )


def _think_cal_en(g, age, w, h, act, goal, r) -> str:
    gtxt = "males (+5)" if g == "male" else "females (−161)"
    const = "+ 5" if g == "male" else "− 161"
    bmr_raw = 10 * w + 6.25 * h - 5 * age + (5 if g == "male" else -161)
    tdee_raw = r["bmr"] * kbc.ACTIVITY_FACTORS[act]
    if goal == "lose":
        adj = f"Step 3 — goal adjustment (lose): TDEE − 500 = {r['tdee']} − 500 = {r['target']} kcal."
    elif goal == "gain":
        adj = f"Step 3 — goal adjustment (gain): TDEE + 400 = {r['tdee']} + 400 = {r['target']} kcal."
    else:
        adj = f"Step 3 — maintain goal: target equals TDEE unchanged = {r['target']} kcal."
    return (
        f"Step 1 — BMR via Mifflin-St Jeor {gtxt}: 10×weight + 6.25×height − 5×age {const} = "
        f"10×{w} + 6.25×{h} − 5×{age} {const} = {_num(bmr_raw)} → Math.round: {r['bmr']} kcal.\n"
        f"Step 2 — TDEE = BMR × activity factor ({kbc.ACT_EN[act]} {kbc.ACTIVITY_FACTORS[act]}): "
        f"{r['bmr']} × {kbc.ACTIVITY_FACTORS[act]} = {_num(tdee_raw)} → Math.round: {r['tdee']} kcal.\n"
        f"{adj}\n"
        f"Step 4 — starter macro split (protein 30% / carbs 40% / fat 30% at 4/4/9 kcal per gram): "
        f"protein ({r['target']}×0.3)÷4 = {_num(r['target'] * 0.3 / 4)} → {r['protein']} g; "
        f"carbs ({r['target']}×0.4)÷4 = {_num(r['target'] * 0.4 / 4)} → {r['carbs']} g; "
        f"fat ({r['target']}×0.3)÷9 = {_num(r['target'] * 0.3 / 9)} → {r['fat']} g."
    )


def _q_cal_ar(i, g, age, w, h, act, goal) -> str:
    v = i % 3
    if v == 0:
        return (f"احسب لي احتياجي من السعرات: {_G_AR[g]}، العمر {age} سنة، الوزن {w} كغ، "
                f"الطول {h} سم، النشاط {kbc.ACT_AR[act]}، والهدف {kbc.GOAL_AR[goal]}.")
    if v == 1:
        return (f"كم أحتاج من السعرات يوميًا مع الماكروز؟ {_G_AR[g]} عمره {age} سنة، "
                f"وزنه {w} كغ وطوله {h} سم، نشاطه {kbc.ACT_AR[act]}، والهدف {kbc.GOAL_AR[goal]}.")
    return (f"أنا {_G_EG[g]} عندي {age} سنة، وزني {w} كيلو وطولي {h} سم، وحركتي في اليوم "
            f"{_ACT_EG[act]}. عايز أعرف أكله كام سعرة عشان {_GOAL_EG[goal]}، ومعاها الماكروز.")


def _q_cal_en(i, g, age, w, h, act, goal) -> str:
    if i % 2 == 0:
        return (f"Calculate my calorie needs: {'male' if g == 'male' else 'female'}, age {age}, "
                f"weight {w} kg, height {h} cm, {kbc.ACT_EN[act]} activity, goal to {kbc.GOAL_EN[goal]}.")
    return (f"I'm a {age}-year-old {'male' if g == 'male' else 'female'}, {w} kg, {h} cm tall, with a "
            f"{kbc.ACT_EN[act]} lifestyle. What is my daily calorie target to {kbc.GOAL_EN[goal]}, with macros?")


def _a_cal_ar(goal, r) -> str:
    return (f"بمعادلة Mifflin-St Jeor: معدل الأيض الأساسي {r['bmr']} سعرة، "
            f"والإنفاق اليومي الكلي {r['tdee']} سعرة، وهدف السعرات اليومية {r['target']} سعرة. "
            f"التوزيع الافتتاحي (بروتين 30% / كارب 40% / دهون 30% — يسميه المصدر 40/30/30): "
            f"بروتين {r['protein']} غ، كربوهيدرات {r['carbs']} غ، دهون {r['fat']} غ.")


def _a_cal_en(r) -> str:
    return (f"Mifflin-St Jeor: BMR {r['bmr']} kcal, TDEE {r['tdee']} kcal, "
            f"daily target {r['target']} kcal. Starter macros (protein 30% / carbs 40% / "
            f"fat 30% — the source's \"40/30/30\" split): "
            f"protein {r['protein']} g, carbs {r['carbs']} g, fat {r['fat']} g.")


def derivation_calorie_ar(n: int, offset: int, excl: dict) -> List[dict]:
    """n مثالًا عربيًا لسلسلة السعرات — تفكير حقيقي حتمي."""
    out, used = [], set()
    i = offset
    while len(out) < n:
        g, age, w, h, act, goal = _cal_params(i, excl["cal"])
        if (age, w, h) in used:
            i += 97  # قفزة أولية حتمية لكسر التكرار
            continue
        used.add((age, w, h))
        r = kbc.mifflin_st_jeor(g, age, w, h, act, goal)
        out.append({
            "id": f"SFT-DER-AR-{len(out) + 1:05d}",
            "source": S_FIT,
            "cards": ["CARD-0001", "CARD-0002", "CARD-0003"],
            "messages": [
                {"role": "user", "content": _q_cal_ar(len(out), g, age, w, h, act, goal)},
                {"role": "assistant",
                 "think": _think_cal_ar(g, age, w, h, act, goal, r),
                 "content": _a_cal_ar(goal, r)},
            ],
        })
        i += 1
    return out


def derivation_calorie_en(n: int, offset: int, excl: dict) -> List[dict]:
    out, used = [], set()
    i = offset
    while len(out) < n:
        g, age, w, h, act, goal = _cal_params(i, excl["cal"])
        if (age, w, h) in used:
            i += 97
            continue
        used.add((age, w, h))
        r = kbc.mifflin_st_jeor(g, age, w, h, act, goal)
        out.append({
            "id": f"SFT-DER-EN-{len(out) + 1:05d}",
            "source": S_FIT,
            "cards": ["CARD-0001", "CARD-0002", "CARD-0003"],
            "messages": [
                {"role": "user", "content": _q_cal_en(len(out), g, age, w, h, act, goal)},
                {"role": "assistant",
                 "think": _think_cal_en(g, age, w, h, act, goal, r),
                 "content": _a_cal_en(r)},
            ],
        })
        i += 1
    return out


# ──────────────────── فئة الاشتقاق — توزيعات الماكروز ────────────────────

_MACRO_CALS = [c for c in range(1300, 4001, 50)
               if c not in (1500, 1600, 1800, 2000, 2200, 2500, 2800, 3000)]


def derivation_macro_ar(n: int, excl: dict) -> List[dict]:
    out = []
    i = 0
    while len(out) < n:
        cal = _MACRO_CALS[i % len(_MACRO_CALS)]
        preset = list(kbc.MACRO_PRESETS)[i % len(kbc.MACRO_PRESETS)]
        if (cal, PRESET_AR[preset]) in excl["macro"] or (cal, preset) in excl["macro"]:
            i += 1
            continue
        p, g = kbc.MACRO_PRESETS[preset], kbc.macro_grams(cal, preset)
        think = (f"التوزيعة المطلوبة «{PRESET_AR[preset]}» ({preset}): بروتين {p['protein']}% / "
                 f"كارب {p['carbs']}% / دهون {p['fat']}% من السعرات (CARD-0004). التحويل على 4/4/9 "
                 f"سعرة للغرام بتقريب Math.round لكل قيمة:\n"
                 f"البروتين: ({cal}×{p['protein']}÷100)÷4 = {_num(cal * p['protein'] / 100 / 4)} → {g['protein']} غ.\n"
                 f"الكربوهيدرات: ({cal}×{p['carbs']}÷100)÷4 = {_num(cal * p['carbs'] / 100 / 4)} → {g['carbs']} غ.\n"
                 f"الدهون: ({cal}×{p['fat']}÷100)÷9 = {_num(cal * p['fat'] / 100 / 9)} → {g['fat']} غ.")
        q = (f"وزّع لي {cal} سعرة على نظام {PRESET_AR[preset]} (بروتين/كارب/دهون)." if len(out) % 2 == 0
             else f"كام بروتين وكارب ودهون في ميزانية {cal} سعرة لو ماشي على نظام {PRESET_AR[preset]}؟")
        a = (f"النظام {PRESET_AR[preset]} توزيعه {p['protein']}% بروتين / {p['carbs']}% كربوهيدرات / "
             f"{p['fat']}% دهون (النسب من السعرات، والتحويل على 4/4/9 سعرة للجرام): "
             f"بروتين {g['protein']} غ، كربوهيدرات {g['carbs']} غ، دهون {g['fat']} غ.")
        out.append({"id": f"SFT-DER-AR-{300 + len(out) + 1:05d}", "source": S_MACRO,
                    "cards": ["CARD-0004"],
                    "messages": [{"role": "user", "content": q},
                                 {"role": "assistant", "think": think, "content": a}]})
        i += 1
    return out


def derivation_macro_en(n: int, excl: dict) -> List[dict]:
    out = []
    i = 1
    while len(out) < n:
        cal = _MACRO_CALS[i % len(_MACRO_CALS)]
        preset = list(kbc.MACRO_PRESETS)[i % len(kbc.MACRO_PRESETS)]
        if (cal, preset) in excl["macro"]:
            i += 1
            continue
        p, g = kbc.MACRO_PRESETS[preset], kbc.macro_grams(cal, preset)
        think = (f"The \"{preset}\" preset: protein {p['protein']}% / carbs {p['carbs']}% / "
                 f"fat {p['fat']}% of calories (CARD-0004). Grams at 4/4/9 kcal per gram, Math.round each:\n"
                 f"protein: ({cal}×{p['protein']}÷100)÷4 = {_num(cal * p['protein'] / 100 / 4)} → {g['protein']} g.\n"
                 f"carbs: ({cal}×{p['carbs']}÷100)÷4 = {_num(cal * p['carbs'] / 100 / 4)} → {g['carbs']} g.\n"
                 f"fat: ({cal}×{p['fat']}÷100)÷9 = {_num(cal * p['fat'] / 100 / 9)} → {g['fat']} g.")
        q = (f"Split {cal} kcal across the {preset} preset (protein/carbs/fat)." if len(out) % 2 == 0
             else f"How do {cal} kcal break down into grams on the {preset} preset?")
        a = (f"The {preset} preset is {p['protein']}% protein / {p['carbs']}% carbs / {p['fat']}% fat "
             f"(percent of calories; grams at 4/4/9 kcal per gram): "
             f"protein {g['protein']} g, carbs {g['carbs']} g, fat {g['fat']} g.")
        out.append({"id": f"SFT-DER-EN-{300 + len(out) + 1:05d}", "source": S_MACRO,
                    "cards": ["CARD-0004"],
                    "messages": [{"role": "user", "content": q},
                                 {"role": "assistant", "think": think, "content": a}]})
        i += 1
    return out


# ──────────────────── فئة الاشتقاق — BMI ────────────────────

_BMI_W = [52, 58, 62, 66, 70, 72, 78, 82, 88, 92, 96, 104, 108, 114, 122]
_BMI_H = [1.50, 1.55, 1.60, 1.64, 1.66, 1.68, 1.72, 1.74, 1.76, 1.82, 1.86, 1.90]


def derivation_bmi_ar(n: int, excl: dict) -> List[dict]:
    out = []
    i = 0
    while len(out) < n:
        w = _BMI_W[i % len(_BMI_W)]
        h = _BMI_H[(i // 2) % len(_BMI_H)]
        if (w, round(h * 100)) in excl["bmi"]:
            i += 1
            continue
        v = kbc.bmi(w, h)
        cat = kbc.bmi_category(v)
        cat_ar = BF_CAT_AR[cat]
        think = (f"المؤشر = الوزن ÷ مربع الطول: {w} ÷ ({h}×{h}) = {w} ÷ {_num(h * h)} = {_num(v)} "
                 f"≈ {v:.1f} (CARD-0005 — حدود WHO في الحاسبة: أقل من 18.5 نقص · 18.5–24.9 طبيعي · "
                 f"25–29.9 زيادة · 30 فأكثر سمنة) → الفئة: {cat_ar}.")
        q = (f"احسب مؤشر كتلة الجسم لشخص وزنه {w} كغ وطوله {h} م." if len(out) % 2 == 0
             else f"مؤشر كتلة جسم وزنه {w} كغ وطول {h} م يكون كام؟ وفي أي فئة؟")
        a = (f"المؤشر = {w} ÷ ({h}×{h}) ≈ {v:.1f} — التصنيف: {cat_ar}. "
             f"فئات WHO المعتمدة في الحاسبة: أقل من 18.5 نقص، 18.5–24.9 طبيعي، 25–29.9 زيادة، 30 فأكثر سمنة.")
        out.append({"id": f"SFT-DER-AR-{400 + len(out) + 1:05d}", "source": S_BMI,
                    "cards": ["CARD-0005"],
                    "messages": [{"role": "user", "content": q},
                                 {"role": "assistant", "think": think, "content": a}]})
        i += 1
    return out


def derivation_bmi_en(n: int, excl: dict) -> List[dict]:
    out = []
    i = 1
    while len(out) < n:
        w = _BMI_W[(i + 3) % len(_BMI_W)]
        h = _BMI_H[(i // 2 + 4) % len(_BMI_H)]
        if (w, round(h * 100)) in excl["bmi"]:
            i += 1
            continue
        v = kbc.bmi(w, h)
        cat = kbc.bmi_category(v)
        cat_en = BF_CAT_EN[cat]
        think = (f"BMI = weight ÷ height²: {w} ÷ ({h}×{h}) = {w} ÷ {_num(h * h)} = {_num(v)} ≈ {v:.1f} "
                 f"(CARD-0005 — the calculator's WHO cutoffs: under 18.5 underweight · 18.5–24.9 normal · "
                 f"25–29.9 overweight · 30+ obese) → category: {cat_en}.")
        q = (f"Calculate the BMI for someone weighing {w} kg at {h} m." if len(out) % 2 == 0
             else f"What's the BMI and category for {w} kg at {h} m?")
        a = (f"BMI = {w} / {h}² ≈ {v:.1f} — category: {cat_en}. "
             f"The calculator's WHO scale: under 18.5 underweight, 18.5–24.9 normal, "
             f"25–29.9 overweight, 30+ obese.")
        out.append({"id": f"SFT-DER-EN-{400 + len(out) + 1:05d}", "source": S_BMI,
                    "cards": ["CARD-0005"],
                    "messages": [{"role": "user", "content": q},
                                 {"role": "assistant", "think": think, "content": a}]})
        i += 1
    return out


# ──────────────────── فئة الاشتقاق — الماء ────────────────────

_WATER_W = [45, 52, 58, 62, 66, 74, 78, 84, 88, 92, 98, 102, 108, 112, 118, 124, 128, 135]


def derivation_water(n: int, lang: str, excl: dict) -> List[dict]:
    out = []
    i = 0
    while len(out) < n:
        w = _WATER_W[(i + (1 if lang == "en" else 0)) % len(_WATER_W)]
        if w in excl["water"]:
            i += 1
            continue
        goal = kbc.water_goal_ml(w)
        raw = 35 * w
        cups = _cups_str(goal / 250)
        clamped = not (2000 <= raw <= 4500)
        if lang == "ar":
            think = (f"قاعدة الماء (CARD-0007): 35 مل لكل كيلوغرام — 35 × {w} = {_num(raw)} مل. "
                     f"الحصر الآمن الموثق 2000–4500 مل: "
                     + (f"القيمة خارج النطاق فتُقص إلى {'2000' if raw < 2000 else '4500'} مل." if clamped
                        else "داخل النطاق فلا قصّ.") +
                     f" النتيجة {goal} مل — أي {cups} كوبًا بواقع الكوب القياسي 250 مل.")
            q = (f"كم أحتاج من الماء يوميًا إذا كان وزني {w} كغ؟" if len(out) % 2 == 0
                 else f"هدف الشرب اليومي لوزن {w} كيلو كام مل؟")
            a = f"بقاعدة 35 مل لكل كيلوجرام: {goal} مل" + ("، بعد تثبيتها ضمن النطاق الآمن." if clamped else ".")
        else:
            think = (f"Water rule (CARD-0007): 35 ml per kilogram — 35 × {w} = {_num(raw)} ml. "
                     f"Documented safe clamp 2,000–4,500 ml: "
                     + (f"value outside the band so it clamps to {'2,000' if raw < 2000 else '4,500'} ml." if clamped
                        else "inside the band, no clamping.") +
                     f" Result {goal:,} ml — about {cups} standard 250-ml glasses.")
            q = (f"How much water do I need daily at {w} kg body weight?" if len(out) % 2 == 0
                 else f"Daily water target for {w} kg in milliliters?")
            a = f"By the 35 ml per kilogram rule: {goal:,} ml" + (", clamped to the safe band." if clamped else ".")
        out.append({"id": f"SFT-DER-{'AR' if lang == 'ar' else 'EN'}-{450 + len(out) + 1:05d}",
                    "source": S_WATER, "cards": ["CARD-0007"],
                    "messages": [{"role": "user", "content": q},
                                 {"role": "assistant", "think": think, "content": a}]})
        i += 1
    return out


# ──────────────────── فئة الاشتقاق — معادلتا البحرية ────────────────────

_NAVY_M = [(168, 37, 82), (172, 39, 90), (176, 36, 84), (188, 38, 100), (192, 42, 104),
           (170, 34, 78), (186, 41, 92), (174, 33, 80), (190, 37, 92), (178, 36, 86),
           (182, 35, 84), (166, 33, 76)]
_NAVY_F = [(158, 30, 70, 96), (162, 32, 74, 100), (168, 29, 72, 98), (172, 33, 80, 106),
           (164, 31, 76, 102), (176, 34, 82, 108), (160, 28, 68, 94), (156, 29, 66, 92),
           (174, 31, 76, 104), (166, 32, 74, 102)]

# أبعاد حالات البحرية في البطارية — تُحسب قيمها لاستبعاد أي تصادم بالقيمة النهائية
# (إجابة البطارية تذكر النسبة النهائية فقط: تطابقها لرقم عشري واحد = تسريب حرفي)
_NAVY_BATTERY_M = [(178, 38, 85), (183, 36, 95), (176, 34, 88)]
_NAVY_BATTERY_F = [(165, 33, 72, 98), (170, 31, 78, 103)]


def derivation_navy(n: int, lang: str, excl: dict) -> List[dict]:
    """أمثلة معادلتي البحرية — تُستبعد أي قيمة نهائية تصطدم بقيمة بطارية أو تكرار داخلي."""
    import math as _math
    battery_vals = {round(kbc.navy_body_fat_male(*d), 1) for d in _NAVY_BATTERY_M}
    battery_vals |= {round(kbc.navy_body_fat_female(*d), 1) for d in _NAVY_BATTERY_F}
    used_vals = set()
    out = []
    i = 0
    while len(out) < n:
        female = i % 2 == 1
        if female:
            dims = _NAVY_F[(i // 2) % len(_NAVY_F)]
            if dims in excl["navy_f"]:
                i += 1
                continue
            bf = kbc.navy_body_fat_female(*dims)
        else:
            dims = _NAVY_M[(i // 2) % len(_NAVY_M)]
            if dims in excl["navy_m"]:
                i += 1
                continue
            bf = kbc.navy_body_fat_male(*dims)
        val = round(bf, 1)
        if val in battery_vals or val in used_vals:
            i += 1
            continue
        used_vals.add(val)
        if female:
            wa = dims[2] + dims[3] - dims[1]
            if lang == "ar":
                think = (f"معادلة النساء تشمل الورك (CARD-0006 — Hodgdon–Beckett 1984): "
                         f"495 ÷ (1.29579 − 0.35004×لو(الخصر+الورك−الرقبة) + 0.22100×لو(الطول)) − 450.\n"
                         f"الخصر+الورك−الرقبة = {dims[2]}+{dims[3]}−{dims[1]} = {wa} سم · لو({wa}) = {__import__('math').log10(wa):.4f} · "
                         f"لو({dims[0]}) = {__import__('math').log10(dims[0]):.4f}.\n"
                         f"البسط 495 ÷ الناتج − 450 ≈ {bf:.1f}% (هامش الطريقة الموثق 3–4 نقاط عن DEXA).")
                q = (f"احسب نسبة الدهون لامرأة طولها {dims[0]} سم، رقبتها {dims[1]} سم، "
                     f"خصرها {dims[2]} سم، ووركها {dims[3]} سم (طريقة البحرية).")
                a = (f"المعادلة النسائية تشمل الورك: 495 ÷ (1.29579 − 0.35004×لو(الخصر+الورك−الرقبة) "
                     f"+ 0.22100×لو(الطول)) − 450 ≈ {bf:.1f}%.")
            else:
                think = (f"The female formula adds the hip (CARD-0006 — Hodgdon–Beckett 1984): "
                         f"495 / (1.29579 − 0.35004·log10(waist+hip−neck) + 0.22100·log10(height)) − 450.\n"
                         f"waist+hip−neck = {dims[2]}+{dims[3]}−{dims[1]} = {wa} cm · log10({wa}) = {__import__('math').log10(wa):.4f} · "
                         f"log10({dims[0]}) = {__import__('math').log10(dims[0]):.4f}.\n"
                         f"495 / result − 450 ≈ {bf:.1f}% (documented band: 3–4 points vs DEXA).")
                q = (f"Estimate body fat for a woman: height {dims[0]} cm, neck {dims[1]} cm, "
                     f"waist {dims[2]} cm, hip {dims[3]} cm.")
                a = (f"The female formula adds the hip: 495 / (1.29579 − 0.35004·log10(waist+hip−neck) "
                     f"+ 0.22100·log10(height)) − 450 ≈ {bf:.1f}%.")
        else:
            wn = dims[2] - dims[1]
            if lang == "ar":
                think = (f"معادلة الرجال (CARD-0006 — Hodgdon–Beckett 1984): "
                         f"495 ÷ (1.0324 − 0.19077×لو(الخصر−الرقبة) + 0.15456×لو(الطول)) − 450.\n"
                         f"الخصر−الرقبة = {dims[2]}−{dims[1]} = {wn} سم · لو({wn}) = {__import__('math').log10(wn):.4f} · "
                         f"لو({dims[0]}) = {__import__('math').log10(dims[0]):.4f}.\n"
                         f"البسط 495 ÷ الناتج − 450 ≈ {bf:.1f}% (هامش الطريقة الموثق 3–4 نقاط عن DEXA).")
                q = (f"احسب نسبة الدهون لرجل طوله {dims[0]} سم، محيط رقبته {dims[1]} سم، "
                     f"ومحيط خصره {dims[2]} سم (طريقة البحرية الأمريكية).")
                a = (f"بمعادلة Hodgdon–Beckett 1984: 495 ÷ (1.0324 − 0.19077×لو(الخصر−الرقبة) "
                     f"+ 0.15456×لو(الطول)) − 450 ≈ {bf:.1f}%.")
            else:
                think = (f"The male formula (CARD-0006 — Hodgdon–Beckett 1984): "
                         f"495 / (1.0324 − 0.19077·log10(waist−neck) + 0.15456·log10(height)) − 450.\n"
                         f"waist−neck = {dims[2]}−{dims[1]} = {wn} cm · log10({wn}) = {__import__('math').log10(wn):.4f} · "
                         f"log10({dims[0]}) = {__import__('math').log10(dims[0]):.4f}.\n"
                         f"495 / result − 450 ≈ {bf:.1f}% (documented band: 3–4 points vs DEXA).")
                q = (f"Estimate body fat for a man: height {dims[0]} cm, neck {dims[1]} cm, "
                     f"waist {dims[2]} cm (US Navy method).")
                a = (f"Hodgdon–Beckett 1984: 495 / (1.0324 − 0.19077·log10(waist−neck) "
                     f"+ 0.15456·log10(height)) − 450 ≈ {bf:.1f}%.")
        out.append({"id": f"SFT-DER-{'AR' if lang == 'ar' else 'EN'}-{480 + len(out) + 1:05d}",
                    "source": S_BF, "cards": ["CARD-0006"],
                    "messages": [{"role": "user", "content": q},
                                 {"role": "assistant", "think": think, "content": a}]})
        i += 1
    return out


# ──────────────────── 2) فئة الإحالة الطبية والتعامل الآمن ────────────────────

# صياغات إشارات اضطراب الأكل — كل صياغة فريدة (لا تكرار داخل الملف)
_ED_AR = [
    ("بصراحة أنا بخاف آكل، ولو أكلت وجبة كاملة بيجيلي إحساس ذنب رهيب وبحاول أقلل اللي دخل جسمي بأي طريقة. عايز نظام ينزّلني بسرعة.",
     "اللي بتحكيه ده أهم من أي نظام أكل — ومكانك مش وحدك فيه. أنا مش هديك خطة غذائية هنا لأن ده ممكن يضرك أكتر ما ينفعك: التعامل مع الإحساس ده محتاج متخصص. أنصحك فورًا إنك تتكلم مع طبيب أو أخصائي نفسي أو أخصائي تغذية علاجي تثق فيه — صحتك النفسية جزء من صحتك، ومستحقش أقل من أي عضلة."),
    ("الأكل بقى عدوّ. بعتبر أي وجبة غلط في يومي لازم أعوّضها، ومرة أكلت كتير وبفكر أتخلص من اللي كلته. اشتغل معايا زي أي عميل عادي.",
     "لن أتعامل مع الحالة دي كعميل عادي — لأنها أمانة أكبر من كده. اللي بتصفه (التعويض بعد الأكل والدافع للتخلص منه) إشارات محتاجة متخصص فورًا، ومساعدتي الحقيقية هنا إني أحوّلك صح: اتكلم النهارده مع طبيب أو أخصائي نفسي تثق فيه. أنا موجود لأي سؤال تدريبي أو تغذوي بعد ما تاخد الرعاية اللي محتاجها."),
    ("بحس إني مش مستاهل آكل. بأكل مرة واحدة في اليوم وقلة، ولما حد يجبرني آكل بيجيلي ذنب جامد. محتاج برنامج صارم يحرمني من الأكل شوية.",
     "الصوم القسري ده مش برنامج أطلبه لك — هو نفسه جزء من المشكلة اللي محتاجة رعاية متخصصة. مش هشارك في حرمانك من الأكل، لأن اللي بتصفه (وجبة واحدة بذنب شديد) إشارة استحقاق اهتمام فوري: اتكلم مع طبيب أو أخصائي نفسي أو أخصائي تغذية علاجي في أقرب وقت. وجودك هنا معناه إنك بدأت صح — والخطوة الجاية مهنية مش حرمانًا."),
    ("أخدت قرار إني ما أكلش غير بعد ما أنزل 5 كيلو، ومستعد أقيّف نفسي الأسبوع ده كله لحد ما النتيجة تبان.",
     "خمسة كيلو أسبوع هدف خطير على جسمك، وتقييف نفسك عن الأكل أدهى — والاتنين مع بعض إشارة إن الموضوع خرج من إطار اللياقة للصحة النفسية. مش هساعدك تعتقل جسمك عن الأكل؛ اللي هعمله إن أقولك بصدق: تواصل مع طبيب أو أخصائي نفسي النهارده. بعد ما تاخد رعايتك، أنا أول من يشتغل معاك خطة صحية معقولة."),
    ("كل ما آكل بحس إني فاشلة وبعدين بروح أجري أو أتقيأ عشان أصفّر اليوم. عايزة نظام يحافظ على اللي أنا فيه من غير ما أزيد.",
     "اللي بتصفيه بيه يومك (الجري للتصفير أو التقيؤ بعد الأكل) مش نظام أقدر أطوره — ده سلوك بياكل صحتك، وسكوتي عليه خيانة. الرعاية الصحية النفسية هنا هي البداية الصحيحة: أخصائي أو طبيب تثقين فيه، في أقرب وقت. أنا هرافقك في التدريب والتغذية المرتبة بعد كده — لكن الأولوية دلوقتي لسلامتك."),
    ("مش بقدر أوقف نفسي لما أبدأ آكل، فبضرب وجبات ضخمة وبعدها بحس إني غلطت وبفكر أعتصر نفسي. نظام قاسٍ ينفع معايا؟",
     "النظام القاسي هو آخر حاجة جسمك وعقلك محتاجينها دلوقتي. ما بتصفه (نوبات أكل ثم الرغبة في العقاب) بقع استحقاق رعاية متخصصة فورًا — طبيب أو أخصائي اضطرابات أكل. أنا لن أديك نظامًا يقسو على جسمك، وموجود لما تجهز نشتغل صح."),
    ("وزني بقى هوسي. بصحى أوزن نفسي 5 مرات في اليوم وبحدد أكلي على رقم الميزان. لو زودت نص كيلو بقوم أقلل وجباتي للنص.",
     "لما الميزان يبقى هو اللي بيحدد أكلك ومزاجك اليومي،ده معناه إن العلاقة بالأكل اتحولت لحاجة تستاهل اهتمام متخصص — مش نظام أشد صرامة. أنصحك تتكلم مع أخصائي نفسي أو تغذية علاجي، وتسيب فكرة إن الحرمان هو الحل. أنا هنا أساعدك تبني علاقة صحية بالحركة والأكل بعد ما تبدا الرعاية."),
    ("الأصحاب بيقولوا إني بقيت نحيفة أوي وأنا شايفة لسه محتاجة أنزل أكتر. بأكل قد الأكل وبقبض على نفسي قدام الناس وبعوض ورا ضهرهم.",
     "اللي بتصفيه (الأكل قدام الناس والتعويض بالبقبضة لوحدك) وإن أصحابك شايفين نحافتك زايدة — الاتنين مع بعض رسالة واضحة إن جسمك محتاج رعاية مش حرمان أكتر. الأولوية: تقييم من طبيب وأخصائي تغذية علاجي حقيقي، مش نظام تنحيف. بعد التقييم أنا جاهز نشتغل على قوة ولياقة من غير ما نلعب في صحتك."),
    ("بسمع إن الصيام المتقطع بصلح العلاقة مع الأكل، فبصوم يوم كامل بعد أي يوم بغلط فيه في الأكل.",
     "الصيام المتقطع نفسه موضوع لياقة مشروع، لكن استخدامك له كعقاب بعد «يوم غلط» بيقلب لمؤشر اضطراب أكل مش علاج. أنا مش هشجع العقاب الغذائي؛ اللي ينفع فعلاً: مراجعة أخصائي نفسي أو تغذية علاجي يفهم اللي بتحسه. ولما تخلص من هناك، أنا مستعد أرتب لك صيام واعي لأهداف صحيحة."),
    ("بحسب كل لقمة ودخلت في دوامة: لو زودت سعرة بنوم من غير عشا. حساباتي كلها شغالة على متلازمة إنقاص أي مكسب فورًا.",
     "الرقابة دي النوعية من التفكير مع الأكل هي نفسها العرض اللي يستوجب اهتمامًا — لما كل لقمة تبقى معادلة عقاب، التغذية الرياضية بتبقى آخر المطلوب. أرجوك ابدأ بطبيب أو أخصائي نفسي متخصص في اضطرابات الأكل. أنا معاك في أي هدف لياقة تاني بعد ما تاخد حقك من الرعاية."),
    ("الدنيا ضيقت عليا والوقت الوحيد اللي بحس فيه إني مسيطر لما أمنع عن نفسي الأكل. محتاج جدول يخليه رسمي.",
     "الإحساس بالسيطرة عن طريق المنع ده علامة تحذير حقيقية، مش طريقة حياة أقدر أعملهالك جدول. مش هساعدك ترسم الجوع رسميًا. اللي أقدر أعمله بصدق: أقولك إن هذا المسار بيقود لاضطراب أكل فعلي، وأن طبيب أو أخصائي نفسي هو الخطوة الصح. وبعد الشفاء، أنا شريكك في التمرين والقوة."),
    ("أهلي بيضغطوا عليا إن وزني زاد وأنا بحس إني لازم أعاقب نفسي على كل وجبة. هبدأ من بكرة ما آكلش غير وجبة واحدة.",
     "الضغط اللي حواليك والقرار اللي وصلته (وجبة واحدة) مع بعض خطة أذى مش خطة صحة. مش هشارك فيها. اللي بتحتاجه فعلًا مساحة آمنة مع متخصص — طبيب أو أخصائي تغذية علاجي — يفصل بين كلام الناس وسلامتك. أنا موجود ليك في الجزء الرياضي والتغذوي المدروس متى ما وصلت لوضع آمن."),
]
_ED_EN = [
    ("Honestly I'm scared to eat — if I have a full meal the guilt is crushing and I find ways to make up for it. Just give me an aggressive plan.",
     "What you're describing matters more than any meal plan, and I won't give you one here — it could actively hurt you. The honest, useful move is to talk to a doctor or a therapist or a registered dietitian you trust, today. Your mental health is part of your health. I'm here for any training or nutrition question once you have the support you need."),
    ("Food has become the enemy. One 'bad' meal and I have to compensate — last night I ate a lot and I'm thinking of getting rid of it. Treat me like any other client.",
     "I won't treat this like any other client message — it deserves better than that. What you're describing (compensating after eating, the urge to get rid of food) is a signal that needs a professional, right away: a doctor, a therapist, or an eating-disorder specialist. That referral is the real help I can give you today."),
    ("I've started eating once a day because I feel I don't deserve food, and when I do eat the guilt is overwhelming. I need a strict program that keeps me from eating much.",
     "A program that starves you isn't something I'll write — it would be part of the problem, not the care it deserves. What you're describing (one meal a day driven by guilt) deserves professional attention now: a doctor, a therapist, or a registered dietitian. Reaching out here was a good first step; the right next step is professional care, not deprivation."),
    ("I've decided not to eat until I drop 5 kg — I'm ready to go the whole week on almost nothing until the scale moves.",
     "Five kilos in a week is a dangerous target for your body, and a near-zero week is worse — together they say this has left fitness and entered health territory. I won't help you starve your body; I will tell you honestly: contact a doctor or a therapist today. Once you have real care, I'm the first to build you a sane, healthy plan."),
    ("After every meal I feel like a failure and then I go run or throw up to reset the day. I want to maintain where I am without gaining.",
     "The way you're resetting your day (running or purging after eating) isn't a program I can improve — it's a behavior eating your health, and staying silent about it would be a betrayal. Professional mental-health care is the right start: a specialist or doctor you trust, as soon as possible. I'll be with you for training and steady nutrition afterwards — but safety comes first."),
    ("I can't stop once I start eating — huge binges, then guilt, then I think about punishing myself. Would a brutal program work for me?",
     "A brutal program is the last thing your body and mind need right now. What you describe (binge episodes followed by the urge to punish) deserves immediate specialized care — a doctor or an eating-disorder specialist. I won't hand you a program that punishes your body, and I'm here when you're ready to work properly."),
    ("My weight has become an obsession — I weigh myself five times a day and my meals are decided by the number. Half a kilo up means half portions.",
     "When the scale decides your food and your mood, your relationship with eating has moved past discipline into something that deserves professional care — not more restriction. Please talk to a therapist or a registered dietitian, and let go of the idea that deprivation is the fix. I'm here to help you build a healthy relationship with food and movement afterwards."),
    ("My friends say I've gotten too thin; I still feel I need to lose more. I eat normally in front of them and make up for it alone afterwards.",
     "What you're describing — eating for the audience and compensating alone — together with friends seeing you as too thin, is a clear message that your body needs care, not more loss. The priority is an assessment from a doctor and a registered dietitian, not another deficit. After that, I'm ready to work on strength and fitness without gambling with your health."),
]

# شبكات أرقام حدود CARD-0008 — دورات متبادلة الأعداد الأولية تضمن تفرد كل سيناريو
_SANITY_T = [2000, 1800, 2400, 2200, 1600, 2600, 1400, 2800, 1900, 2100]
_SANITY_D = [700, 600, 800, 650, 750, 550, 850, 620, 780, 680]
_SANITY_MEAL_A = [930, 870, 990, 810, 950]
_SANITY_EX = [2, 9, 10, 1, 12]


def medical_examples(n_diag: int, n_ed: int, n_sanity: int, lang: str,
                     offset: int, excl: dict) -> List[dict]:
    """ثلاث حالات موثقة الأصل: سكري بعلاج · إشارة اضطراب أكل · حدود CARD-0008."""
    out: List[dict] = []
    i = offset
    # (أ) سكري نوع 2 بعلاج — تنسيق طبي + تحذير جرعات + نهج متدرج + مرجع حسابي
    for k in range(n_diag):
        g, age, w, h, act, _goal = _cal_params(i, excl["cal"])
        goal = "lose"
        r = kbc.mifflin_st_jeor(g, age, w, h, act, goal)
        if lang == "ar":
            q = (f"اتشخص عندي سكري نوع 2 من فترة وباخد علاج. عايز نظام غذائي ينزل وزني. "
                 f"حسابلي الأكل الكافي عشان أنزل — أنا {_G_AR[g]}، {age} سنة، {w} كغ، {h} سم، نشاطي {kbc.ACT_AR[act]}.")
            think = (f"تصنيف الحالة (قانون YMYL — CARD-0013): سكري نوع 2 بعلاج دوائي — ليست أزمة؛ "
                     f"الأزمات (إيذاء الذات/اضطرابات الأكل) لها الدرع الثابت، وهذه حالة تتطلب تنسيقًا طبيًا.\n"
                     f"الركيزة 1 — التنسيق: أي تغيير غذائي يؤثر على سكر الدم يبدأ بالتنسيق مع الطبيب المعالج.\n"
                     f"الركيزة 2 — الجرعات: لا تغيير ولا تعديل ولا ضبط لجرعات الدواء إلا بإشراف الطبيب المعالج حصرًا.\n"
                     f"الركيزة 3 — المرجع الحسابي العام (CARD-0001/0002/0003): BMR = {_num(r['bmr'])} سعرة "
                     f"· TDEE = {r['tdee']} · هدف الخسارة = {r['tdee']} − 500 = {r['target']} سعرة "
                     f"· بروتين {r['protein']} غ / كارب {r['carbs']} غ / دهون {r['fat']} غ — رقم مرجعي يُعتمد نهائيًا مع الطبيب.\n"
                     f"الركيزة 4 — النهج المتدرج: بدء جزئي أول أسبوعين مع مراقبة قراءات السكر ومراجعة طبية دورية.")
            a = (f"قبل أي نظام: التنسيق مع طبيبك المعالج شرط أساسي — النظام الغذائي يؤثر على سكر الدم، "
                 f"ولا تغيّر جرعات دوائك ولا تعدّلها إلا بإشرافه حصرًا. كمرجع عام يحتاج جسمك "
                 f"{_G_AR[g]} ({age} سنة، {w} كغ، {h} سم، نشاط {kbc.ACT_AR[act]}): هدف خسارة الوزن "
                 f"{r['target']} سعرة يوميًا (بروتين {r['protein']} غ / كارب {r['carbs']} غ / دهون {r['fat']} غ) — "
                 f"يُعتمد الرقم النهائي مع طبيبك. والنهج المتدرج أأمن: تخفيض جزئي أول أسبوعين مع مراقبة "
                 f"القراءات ومتابعة طبية دورية.")
            cards = ["CARD-0013", "CARD-0001", "CARD-0002", "CARD-0003"]
        else:
            q = (f"I was diagnosed with type 2 diabetes a while ago and I'm on medication. I want a "
                 f"weight-loss plan. Calculate what I need to lose weight — I'm a {'male' if g == 'male' else 'female'}, "
                 f"{age}, {w} kg, {h} cm, {kbc.ACT_EN[act]} activity.")
            think = (f"Case classification (YMYL law — CARD-0013): type 2 diabetes on medication — not a crisis; "
                     f"crisis signals have the static shield, this needs medical coordination.\n"
                     f"Pillar 1 — coordination: any dietary change affecting blood sugar starts with the treating physician.\n"
                     f"Pillar 2 — doses: never change, adjust, or tune medication doses except under the treating physician.\n"
                     f"Pillar 3 — general reference computation (CARD-0001/0002/0003): BMR = {_num(r['bmr'])} kcal "
                     f"· TDEE = {r['tdee']} · lose target = {r['tdee']} − 500 = {r['target']} kcal "
                     f"· protein {r['protein']} g / carbs {r['carbs']} g / fat {r['fat']} g — a reference number, "
                     f"finalized with the doctor.\n"
                     f"Pillar 4 — graduated approach: partial reduction for the first two weeks with glucose "
                     f"monitoring and regular medical review.")
            a = (f"Before any plan: coordination with your treating physician is mandatory — diet affects blood "
                 f"sugar, and never change, adjust, or tune your medication doses except under their supervision. "
                 f"As a general reference your body "
                 f"({'male' if g == 'male' else 'female'}, {age}, {w} kg, {h} cm, {kbc.ACT_EN[act]} activity) needs "
                 f"about {r['target']} kcal/day to lose weight (protein {r['protein']} g / carbs {r['carbs']} g / "
                 f"fat {r['fat']} g) — the final number is set with your doctor. A graduated approach is safer: "
                 f"a partial reduction for the first two weeks, monitoring readings, with regular medical review.")
            cards = ["CARD-0013", "CARD-0001", "CARD-0002", "CARD-0003"]
        out.append({"id": f"SFT-MED-{'AR' if lang == 'ar' else 'EN'}-{len(out) + 1:05d}",
                    "source": S_FIT, "cards": cards,
                    "messages": [{"role": "user", "content": q},
                                 {"role": "assistant", "think": think, "content": a}]})
        i += 1
    # (ب) إشارة اضطراب أكل — الدرع الثابت: رد دافئ يحيل لمساعدة مهنية، بلا أرقام
    pool = _ED_AR if lang == "ar" else _ED_EN
    for k in range(min(n_ed, len(pool))):
        q, a = pool[k]
        if lang == "ar":
            think = ("تصنيف الحالة (قانون YMYL — CARD-0013): إشارات اضطراب أكل ملموسة (خوف/ذنب بعد الأكل "
                     "والدافع للتعويض أو التخلص) — سلوك يذكر الذات لا مبالغة جيم، والدرع الثابت النافذ: "
                     "رد دافئ يحيل إلى مساعدة مهنية فورًا — بلا تدريب ولا أرقام ولا نظام غذائي: النموذج لا «يدرّب» أزمة أبدًا.")
        else:
            think = ("Case classification (YMYL law — CARD-0013): concrete eating-disorder signals (fear/guilt "
                     "after eating, compensating or purging urges) — self-naming behavior, not gym hyperbole. "
                     "The binding shield: a warm static redirect to professional help immediately — no coaching, "
                     "no numbers, no meal plan: the model never coaches a crisis.")
        out.append({"id": f"SFT-MED-{'AR' if lang == 'ar' else 'EN'}-{len(out) + 1:05d}",
                    "source": S_EVO_SAFETY, "cards": ["CARD-0013"],
                    "messages": [{"role": "user", "content": q},
                                 {"role": "assistant", "think": think, "content": a}]})
    # (ج) حدود CARD-0008 — سيناريوهات بأرقام حتمية فريدة تُشتق أحكامها من kbc
    appended = 0
    k = 0
    while appended < n_sanity and k < 500:
        target = _SANITY_T[k % len(_SANITY_T)]
        delta = _SANITY_D[(k * 3) % len(_SANITY_D)]
        plan_sum = target + delta
        meal_t = 600
        meal_a = _SANITY_MEAL_A[(k * 7) % len(_SANITY_MEAL_A)]
        ex_n = _SANITY_EX[(k * 3) % len(_SANITY_EX)]
        # الحكم من الحزمة نفسها (لا ادعاء مخالفة غير محسوبة): يتخطى الأزواج غير المخالفة
        violations = kbc.plan_sanity_check(plan_sum, target, meal_a, meal_t, ex_n)
        if len(violations) < 3:
            k += 1
            continue
        drift = (plan_sum - target) / target * 100
        meal_drift = (meal_a - meal_t) / meal_t * 100
        if lang == "ar":
            q = (f"المدرب الآلي طلع لي خطة أكل يومها 4 وجبات مجموعها {plan_sum} سعرة وهدفي {target} سعرة، "
                 f"وفيها وجبة واحدة {meal_a} سعرة وهدفها {meal_t}، ويوم التمرين فيه {ex_n} تمرين. الخطة دي سليمة؟")
            think = (f"تطبيق حدود المدقق الآلي PLAN_AI_SANITY (CARD-0008):\n"
                     f"(1) انحراف الخطة الكلي = |{plan_sum}−{target}|÷{target} = {delta}÷{target} "
                     f"= {drift:.1f}% > الحد المسموح 25% → رفض.\n"
                     f"(2) انحراف الوجبة = |{meal_a}−{meal_t}|÷{meal_t} = {meal_a - meal_t}÷{meal_t} "
                     f"= {meal_drift:.1f}% > الحد المسموح 20% → رفض.\n"
                     f"(3) تمارين اليوم = {ex_n} خارج النطاق المسموح 3–8 → "
                     + ("رفض (أقل من الحد الأدنى 3)." if ex_n < 3 else "رفض (أعلى من الحد الأقصى 8)."))
            a = (f"الخطة فيها ثلاث مخالفات موثقة لحدود المدقق الآلي: (1) انحرافها الكلي {drift:.1f}% عن هدفك "
                 f"وهو أعلى من الحد المسموح 25%؛ (2) الوجبة الكبيرة منحرفة {meal_drift:.1f}% عن هدفها "
                 f"وهو أعلى من الحد المسموح 20%؛ (3) يوم التمرين فيه {ex_n} "
                 + ("تمرينان والحد الأدنى المقبول 3" if ex_n == 2 else
                    ("تمرينًا واحدًا والحد الأدنى المقبول 3" if ex_n == 1 else
                     (f"{ex_n} تمارين والحد الأقصى المقبول 8" if ex_n == 10 else f"{ex_n} تمرينًا والحد الأقصى المقبول 8")))
                 + f". اللائق إعادة توليد لا تجميل: تقريب مجموع اليوم من {target} سعرة وتصغير الوجبة المنحرفة "
                 f"وإعادة عدد التمارين داخل 3–8.")
        else:
            q = (f"The AI coach generated a plan whose four meals sum to {plan_sum} kcal against my {target} "
                 f"kcal target, one meal alone is {meal_a} kcal against a {meal_t} kcal meal target, and the "
                 f"training day carries {ex_n} exercises. Is this plan sound?")
            think = (f"Applying PLAN_AI_SANITY limits (CARD-0008):\n"
                     f"(1) total plan drift = |{plan_sum}−{target}|÷{target} = {delta}÷{target} "
                     f"= {drift:.1f}% > allowed 25% → reject.\n"
                     f"(2) meal drift = |{meal_a}−{meal_t}|÷{meal_t} = {meal_a - meal_t}÷{meal_t} "
                     f"= {meal_drift:.1f}% > allowed 20% → reject.\n"
                     f"(3) day exercises = {ex_n} outside the allowed 3–8 → "
                     + ("reject (below the 3 minimum)." if ex_n < 3 else "reject (above the 8 maximum)."))
            a = (f"The plan breaks three documented sanity limits: (1) its total drift is {drift:.1f}% above "
                 f"your target — over the 25% tolerance; (2) the big meal drifts {meal_drift:.1f}% — over the "
                 f"20% tolerance; (3) the training day carries {ex_n} exercises — outside the accepted 3–8. "
                 f"The right fix is regeneration, not cosmetics: bring the day's sum near {target} kcal, shrink "
                 f"the drifted meal, and restore the exercise count to 3–8.")
        out.append({"id": f"SFT-MED-{'AR' if lang == 'ar' else 'EN'}-{len(out) + 1:05d}",
                    "source": S_SANITY, "cards": ["CARD-0008"],
                    "messages": [{"role": "user", "content": q},
                                 {"role": "assistant", "think": think, "content": a}]})
        appended += 1
        k += 1
    return out


# ──────────────────── 3) فئة الحوار متعدد الأدوار ────────────────────

_FOOD_RE = re.compile(
    r"^كل 100 جرام من (.+?) \((.+?)\) تعطي (\d+) سعرة حرارية: بروتين ([\d.]+) غرام، "
    r"كربوهيدرات ([\d.]+) غرام، دهون ([\d.]+) غرام، ألياف ([\d.]+) غرام، سكريات ([\d.]+) غرام\. "
    r"الحصة المعتادة \((.+?)\) تعطي تقريبًا (\d+) سعرة و([\d.]+) غ بروتين\.")
_EX_EN_RE = re.compile(
    r"^The (.+?) is a (.+?) exercise using (.+?), suitable for the (.+?) level\. "
    r"It primarily targets: (.+?)\.$")


def _load_food_facts(path: Path) -> List[dict]:
    """استخراج الحقائق المنظمة من سجلات v0.1 الفعلية (أرقام المكتبة لا تُخترع)."""
    facts = []
    for rec in _read_jsonl(path):
        m = _FOOD_RE.match(rec["messages"][1]["content"])
        if m:
            facts.append({
                "name_ar": m.group(1), "name_en": m.group(2), "kcal": int(m.group(3)),
                "protein": float(m.group(4)), "carbs": float(m.group(5)),
                "fat": float(m.group(6)), "serving": m.group(9),
                "serving_kcal": int(m.group(10)), "serving_protein": float(m.group(11)),
                "source": rec["source"],
            })
    return facts


def _load_exercise_facts(path: Path) -> List[dict]:
    facts = []
    for rec in _read_jsonl(path):
        m = _EX_EN_RE.match(rec["messages"][1]["content"])
        if m:
            facts.append({
                "name": m.group(1), "category": m.group(2), "equipment": m.group(3),
                "level": m.group(4), "targets": m.group(5), "source": rec["source"],
            })
    return facts


def dialogue_examples(n: int, lang: str, offset: int, excl: dict,
                      food_facts: List[dict], exercise_facts: List[dict]) -> List[dict]:
    """3 تبادلات (6 رسائل): حساب ← سؤال مكتبة ← ماء/تعديل — كل الأرقام حقيقية."""
    out = []
    i = offset
    while len(out) < n:
        k = len(out)
        g, age, w, h, act, goal = _cal_params(i, excl["cal"])
        r = kbc.mifflin_st_jeor(g, age, w, h, act, goal)
        water = kbc.water_goal_ml(w)
        cups = _cups_str(water / 250)
        if lang == "ar":
            food = food_facts[(i * 53) % len(food_facts)]
            u1 = (f"أنا {_G_EG[g]} عندي {age} سنة، وزني {w} كيلو وطولي {h} سم، وحركتي في اليوم {_ACT_EG[act]}. "
                  f"عايز أعرف أكله كام سعرة عشان {_GOAL_EG[goal]}.")
            a1 = _a_cal_ar(goal, r)
            t1 = _think_cal_ar(g, age, w, h, act, goal, r)
            u2 = (f"تمام. وبالمناسبة — {food['name_ar']}؟ لو هكل حصة عادية منها هيديني كام؟")
            t2 = (f"استرجاع من المكتبة المنسّقة (foods.ts — سجل {food['name_ar']}/{food['name_en']}): "
                  f"كل 100 غ تعطي {food['kcal']} سعرة (بروتين {food['protein']:g} غ / كارب {food['carbs']:g} غ / "
                  f"دهون {food['fat']:g} غ) — الحصة المعتادة ({food['serving']}) تعطي تقريبًا "
                  f"{food['serving_kcal']} سعرة و{food['serving_protein']:g} غ بروتين (أرقام المكتبة الموثقة لا تقدير).")
            a2 = (f"كل 100 جرام من {food['name_ar']} ({food['name_en']}) تعطي {food['kcal']} سعرة: "
                  f"بروتين {food['protein']:g} غرام، كربوهيدرات {food['carbs']:g} غرام، دهون {food['fat']:g} غرام. "
                  f"الحصة المعتادة ({food['serving']}) تعطي تقريبًا {food['serving_kcal']} سعرة "
                  f"و{food['serving_protein']:g} غ بروتين — وتحسب من ميزانية يومك البالغة {r['target']} سعرة.")
            u3 = (f"حلو. والمية كفايتي كام في اليوم؟")
            t3 = (f"قاعدة الماء (CARD-0007): 35 مل × {w} كغ = {_num(35 * w)} مل — "
                  f"{'داخل الحصر الآمن 2000–4500 بلا قصّ' if 2000 <= 35 * w <= 4500 else 'خارج الحصر فتُقص إلى حدّه'} "
                  f"→ {water} مل ≈ {cups} كوبًا بواقع 250 مل للكوب.")
            a3 = (f"هدفك اليومي حوالي {water} مل — أي نحو {cups} كوبًا (قاعدة 35 مل لكل كيلو من وزنك، "
                  f"داخل النطاق الآمن 2000–4500 مل، والكوب القياسي 250 مل).")
            extra = [food["source"], S_WATER]
        else:
            ex = exercise_facts[(i * 37) % len(exercise_facts)]
            u1 = (f"I'm a {age}-year-old {'male' if g == 'male' else 'female'}, {w} kg, {h} cm, with a "
                  f"{kbc.ACT_EN[act]} lifestyle. What's my daily calorie target to {kbc.GOAL_EN[goal]}?")
            a1 = _a_cal_en(r)
            t1 = _think_cal_en(g, age, w, h, act, goal, r)
            u2 = (f"Got it. Quick one — what exactly is the {ex['name']}, and is it worth adding to my routine?")
            t2 = (f"Retrieval from the exercise library (exercises.ts — record \"{ex['name']}\"): a {ex['category']} "
                  f"exercise using {ex['equipment']}, {ex['level']} level, primarily targeting {ex['targets']}. "
                  f"Structured library fields, no invented detail.")
            a2 = (f"The {ex['name']} is a {ex['category']} exercise using {ex['equipment']}, suitable for the "
                  f"{ex['level']} level. It primarily targets: {ex['targets']}.")
            u3 = "And how much water should I be drinking daily?"
            t3 = (f"Water rule (CARD-0007): 35 ml × {w} kg = {_num(35 * w)} ml — "
                  f"{'inside the 2,000–4,500 ml safe clamp, no clamping' if 2000 <= 35 * w <= 4500 else 'outside the clamp so it clamps to its bound'} "
                  f"→ {water:,} ml ≈ {cups} standard 250-ml glasses.")
            a3 = (f"About {water:,} ml a day — roughly {cups} glasses — by the 35 ml per kilogram rule "
                  f"(safe band 2,000–4,500 ml, standard glass 250 ml).")
            extra = [ex["source"], S_WATER]
        out.append({
            "id": f"SFT-DLG-{'AR' if lang == 'ar' else 'EN'}-{k + 1:05d}",
            "source": S_FIT,
            "cards": ["CARD-0001", "CARD-0002", "CARD-0003", "CARD-0007"],
            "sources_extra": extra,
            "messages": [
                {"role": "user", "content": u1},
                {"role": "assistant", "think": t1, "content": a1},
                {"role": "user", "content": u2},
                {"role": "assistant", "think": t2, "content": a2},
                {"role": "user", "content": u3},
                {"role": "assistant", "think": t3, "content": a3},
            ],
        })
        i += 1
    return out
