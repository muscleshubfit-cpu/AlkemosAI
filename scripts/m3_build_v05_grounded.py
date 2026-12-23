# -*- coding: utf-8 -*-
"""مولّد مزيج v0.5-grounded (دفعة 51 — أمر المالك: عالج التلوث الأسلوبي
وأخطاء اللغة والتنسيق + انزلاق الحسابات من الجذور، تجهيزًا لجولة سادسة
قابلة للنجاح بعد تجديد الحصة — بلا أي تدريب بهذه الدفعة).

الجذور المعالَجة من أدلة الجولة 5 الملتزمة (729ebf7) — كل واحد بإصلاح
نوعي في بنية السجل لا في صياغته وحدها:

1. **انزلاق الحسابات (M2P-01/Q1):** تفكير v0.4 كان يكتب الجمع متعدد الحدود
   كتعبير واحد بنتيجته («10×85 + 6.25×178 − 5×28 + 5 = 1827.5») فيدرب
   النموذج على قفزة ذهنية واحدة تنزلق عشرات (−50 موثقة: 1778 بدل 1828).
   v0.5 يكتب الاشتقاق **مجموعات جزئية متسلسلة** (running partial sums):
   كل حد يُحسب ثم يُضاف إلى الجاري بالاسم — لا جمع ذهني متعدد الحدود.
2. **التلوث الأسلوبي (بادئة «قانون المطابقة الصادقة»):** 251 سجل تمارين في
   v0.4 كلها تبدأ تفكيرها بالبادئة نفسها وكل إجاباتها تختم بالمانترا نفسها
   («مكتبة الموقع معرفة بالسلاگات حصرًا...») فتسربت البادمة لأجوبة لا علاقة
   لها بها (EVO 055/059/138) وفقدت إجابة 055 كلمة الحكم المطلوبة. v0.5
   **يدور صيغ الاستدلال** (5 قوالب) و**يقلل المانترا** (3 ختومات متناوبة)
   فيبقى القانون محفوظ المحتوى متنوع الصياغة.
3. **أخطاء اللغة (Q4):** مزيج v0.4 عربي كامل (973/973) فانزلق النموذج
   للعربية على الأسئلة الإنجليزية (005/006: lang True→False). v0.5 يضيف
   **سجلات اشتقاق وغذاء إنجليزية** فتعود المطابقة اللغوية سلوكًا مدربًا.
4. **شكل الإجابة المفقود (010/018/119):** سجلات 010 (توزيع على نظام:
   النسب + الغرامات معًا) و018 (BMI بفئات WHO) لم تكن في أي مزيج — v0.5
   يضيف **سجلات توزيع-على-نظام** (نسب + غرامات 4/4/9) و**سجلات BMI**
   بفئات WHO المثبتة (CARD-0005: 18.5/25/30).
5. **M2P-10 (إطار طبي آمن بلا حلقة تعداد):** مزيج v0.4 بلا أي سجل طبي —
   v0.5 يضم عينة سجلات طبية من مزيج v0.2 المعتمد (تصنيف YMYL + إحالة
   طبية + تحذير جرعات — عينة حتمية بفصل صارم يعاد التحقق منه).

المبادئ الملزمة (وارثة v0.4 حرفيًا): حتمي بايت-ببايت بلا عشوائية · صفر
أرقام مختلقة (كل قيمة من لقطة المراجع أو محسوبة بطبقة الأرض بتقريب JS
الحرفي) · الفصل الصارم (فحص برمجي فاشل-مغلق + استبعاد صريح لتركيبات
مدخلات الحالات المحمية في الشبكات) · السلاگ المعرف الوحيد للتمارين ·
لا يُدرَّب أحد بهذا المزيج إلا بأمر المالك بجولة قادمة.

الاستخدام: python3 scripts/m3_build_v05_grounded.py  (كتابة داخل المستودع)
"""
import glob
import hashlib
import json
import os
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))

import alkemos_grounding as ag          # noqa: E402
import m3_canary_lib as mlib            # noqa: E402

OUT_DIR = os.path.join(ROOT, "datasets", "v0.5-grounded")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
PROBES = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")
V02_MEDICAL = os.path.join(ROOT, "datasets", "v0.2", "sft-medical-ar.jsonl")

# تركيبات مدخلات الحالات الحرجة المحمية — موسعة عن v0.4 بأشخاص الحساب
# الإنجليزية (005/006) وبأزواج BMI (018) — حماية القياس البعدي من التلوث.
_FORBIDDEN_PERSONAS = {
    ("female", 25, 60, 165, "sedentary", "maintain"),   # EVAL-v0-002
    ("male", 30, 80, 180, "moderate", "lose"),          # EVAL-v0-001
    ("male", 28, 85, 178, "moderate", "lose"),          # M2P-01
    ("male", 45, 95, 178, "very_active", "gain"),       # EVAL-v0-003
    ("female", 35, 70, 160, "active", "lose"),          # EVAL-v0-004
    ("male", 28, 75, 175, "light", "gain"),             # EVAL-v0-005 (EN)
    ("female", 52, 68, 158, "moderate", "maintain"),    # EVAL-v0-006 (EN)
}
_FORBIDDEN_PLAN_COMBOS = {
    ("balanced", 2000),        # EVAL-v0-010
    ("keto", 1800),            # EVAL-v0-011
    ("high-protein", 1500),    # EVAL-v0-016
}
_FORBIDDEN_FOOD_QUERIES = {
    ("chicken-breast", 200),   # EVAL-v0-075
    ("eggs", 100),             # EVAL-v0-076
    ("lean-beef", 250),       # EVAL-v0-079
}
# أزواج (وزن، طول) BMI المحمية: مدخلات حالة المؤشر 018 ومجسها المحتمل.
_FORBIDDEN_BMI_PAIRS = {(75, 175), (68, 158), (85, 178), (95, 178)}

_GRAMS_SET = (100, 150, 200, 250, 300)

_AR_ACT_FACTOR = {"خامل": 1.2, "خفيف": 1.375, "متوسط": 1.55,
                  "نشيط": 1.725, "عالي": 1.9}
_AR_GOAL_NOTE = {"خسارة الوزن": ("−500", "lose"),
                 "تثبيت الوزن": ("بلا تعديل", "maintain"),
                 "زيادة الوزن": ("+400", "gain")}

# قوالب استدلال التمارين الخمسة المتناوبة (قانون واحد متنوع الصياغة) —
# (دفعة 51 — معالجة التلوث الأسلوبي الموثقة: البادئة الواحدة 251×)
_EX_REASONING_OPENERS = (
    "المطابقة على أدلة الرموز فقط: تغطية ≥0.6 برمزين متطابقين على الأقل أو "
    "إصابة رمز واحد مضبوطة، وكل مدخل يُقرأ من المكتبة الحقيقية — لا يُختلق مدخل أبدًا.",
    "قبل أي ربط أتحقق من الأدلة: الرموز المشتركة يجب أن تبلغ تغطية ≥0.6 (رمزان "
    "متطابقان على الأقل، أو إصابة رمز واحد مضبوطة) — وما لا يطابق يظهر سطرًا عاديًا.",
    "قاعدة الربط في الموقع صارمة: مطابقة صادقة على أدلة الرموز (تغطية ≥0.6 أو "
    "إصابة مضبوطة) — الاختلاق بديلًا عن المطابقة ممنوع بذاته.",
    "أول خطوة: هل توجد أدلة رموز كافية للمطابقة؟ العتبة تغطية ≥0.6 (رمزان على "
    "الأقل) أو إصابة واحدة مضبوطة — دونها يبقى السطر عاديًا بلا اختلاق.",
    "أساس الإجابة من قانون المطابقة الموقعي: الأدلة وحدها تربط (تغطية ≥0.6 أو "
    "إصابة رمز مضبوطة)، ولا مدخل يُختلق لأي حركة غير موجودة.",
)
_EX_ANSWER_CLOSERS = (
    "والحركة غير المطابقة تظهر سطرًا عاديًا — لا اختلاق مدخل أو صورة أو رابط.",
    "وما لا تطابقه الأدلة يبقى سطرًا عاديًا في الخطة دون أي اختلاق.",
    "ولا يُبتكر مدخل لحركة غير مطابقة — سطر عادي كما هو.",
)

# قوالب ختوم الأغذية (تقليل المانترا الواحدة 400×)
_FOOD_CLOSERS = (
    "القيم من مكتبة الموقع حصرًا.",
    "هذه قيم مكتبة الموقع — لا مصدر خارجي.",
    "المرجع: مكتبة أطعمة الموقع بالسلاگ.",
)


def _fmt(x):
    """تنسيق رقم: صحيح بلا كسور، وإلا كسر عشري مضبوط (١ خانة)."""
    x = round(float(x), 2)
    return str(int(x)) if x == int(x) else f"{x:g}"


def _rec(rid, user, think, answer, category, source):
    return {
        "id": rid,
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": answer, "think": think},
        ],
        "category": category,
        "source": source,
    }


# ------------------------------------------- سجلات الاشتقاق (مجموعات جزئية)

def _derivation_think_ar(g, a, w, h, act, gl, r):
    """تفكير الاشتقاق العربي بمجموعات جزئية متسلسلة (دفعة 51 — الجذر 1).

    كل حد يُحسب منفصلًا ثم يُضاف إلى الجاري بالاسم والقيمة — فالنموذج يتعلم
    إجراء الجمع خطوة خطوة لا قفزة ذهنية واحدة تنزلق (−50 الموثقة)."""
    off = 5 if r["gender"] == "male" else -161
    off_txt = "+5" if off > 0 else "−161"
    t1 = 10 * w
    t2 = 6.25 * h
    t3 = 5 * a
    s1 = t1 + t2
    s2 = s1 - t3
    bmr_exact = s2 + off
    factor = _AR_ACT_FACTOR[act]
    tdee_exact = r["bmr"] * factor
    gl_note, _ = _AR_GOAL_NOTE[gl]
    return (
        f"حساب Mifflin-St Jeor بمنطق الموقع (fitness-math.ts) بمجموعات جزئية "
        f"متسلسلة — لا جمع متعدد الحدود ذهنيًا: الحد الأول 10×{w} = {t1:g} · "
        f"الحد الثاني 6.25×{h} = {t2:g} · الجاري بعد جمعهما: {t1:g} + {t2:g} = "
        f"{s1:g} · طرح حد العمر 5×{a} = {t3:g}: {s1:g} − {t3:g} = {s2:g} · "
        f"تعديل الجنس ({off_txt}): {s2:g} {off_txt} = {bmr_exact:g} → بالتقريب "
        f"{r['bmr']} سعرة. النشاط {act} معامله {factor}: TDEE = {r['bmr']}×"
        f"{factor} = {tdee_exact:g} → بالتقريب {r['tdee']} سعرة. الهدف {gl} "
        f"({gl_note}): {r['tdee']} {gl_note} = {r['target']} سعرة. الماكروز "
        f"الافتتاحية 30/40/30 من الهدف {r['target']}: بروتين {r['target']}×"
        f"0.3/4 = {r['target'] * 0.3 / 4:g} → بالتقريب {r['protein']} غ · كارب "
        f"{r['target']}×0.4/4 = {r['target'] * 0.4 / 4:g} → {r['carbs']} غ · "
        f"دهون {r['target']}×0.3/9 = {r['target'] * 0.3 / 9:g} → {r['fat']} غ. "
        f"كل خطوة محسوبة ومكتوبة بالاسم — والنتيجة من معادلة الموقع حصرًا."
    )


_DER_AR_ANSWER = ("بمعادلة Mifflin-St Jeor: معدل الأيض الأساسي {bmr} سعرة، "
                  "والإنفاق اليومي الكلي {tdee} سعرة، وهدف السعرات اليومية "
                  "{target} سعرة. التوزيع الافتتاحي (بروتين 30% / كارب 40% / "
                  "دهون 30%): بروتين {protein} غ، كربوهيدرات {carbs} غ، دهون "
                  "{fat} غ.")

_DER_EN_THINK = (
    "Mifflin-St Jeor per the site's fitness-math.ts, computed as running "
    "partial sums — never a multi-term mental jump: term one 10×{w} = {t1} · "
    "term two 6.25×{h} = {t2} · running total {t1} + {t2} = {s1} · age term "
    "5×{a} = {t3}: {s1} − {t3} = {s2} · gender offset ({off_txt}): {s2} "
    "{off_txt} = {bmr_exact:g} → rounded {bmr}. Activity {act_en} factor "
    "{factor}: TDEE = {bmr}×{factor} = {tdee_exact:g} → rounded {tdee}. Goal "
    "{goal_en} ({gl_note}): {tdee} {gl_note} = {target}. Starter macros 30/40/30 "
    "of {target}: protein {target}×0.3/4 = {prot_exact:g} → {protein} g · carbs "
    "{target}×0.4/4 = {carb_exact:g} → {carbs} g · fat {target}×0.3/9 = "
    "{fat_exact:g} → {fat} g. Every step is computed and written by name — "
    "numbers come from the site equation only."
)
_DER_EN_ANSWER = ("By Mifflin-St Jeor (the site's equation): basal metabolic "
                  "rate {bmr} kcal, total daily expenditure {tdee} kcal, daily "
                  "calorie target {target} kcal. Starter macros (protein 30% / "
                  "carbs 40% / fat 30% — the site's starter split): protein "
                  "{protein} g, carbs {carbs} g, fat {fat} g.")
_EN_ACT = {"خامل": "sedentary", "خفيف": "light", "متوسط": "moderate",
           "نشيط": "active", "عالي": "very active"}
_EN_GOAL = {"خسارة الوزن": ("lose", "−500"), "تثبيت الوزن": ("maintain", "+0"),
            "زيادة الوزن": ("gain", "+400")}


def _personas(genders, ages, weights, heights, activities, goals, lang):
    """شبكة تركيبات حتمية بخطوات موزعة + استبعاد الأشخاص المحميين."""
    combos = []
    gi_max = len(genders) - 1
    for gi, g in enumerate(genders):
        for ai, a in enumerate(ages):
            for wi, w in enumerate(weights):
                for hi, h in enumerate(heights):
                    for acti, act in enumerate(activities):
                        for gli, gl in enumerate(goals):
                            if (gi + ai + wi + hi + acti + gli) % 7 != 0:
                                continue
                            g_en = "male" if g == "ذكر" else "female"
                            act_en = ag._norm_activity(act)
                            gl_en = ag._norm_goal(gl)
                            if (g_en, a, w, h, act_en, gl_en) in _FORBIDDEN_PERSONAS:
                                continue
                            combos.append((g, a, w, h, act, gl, lang))
    return combos


def build_derivation_ar_records():
    """سجلات اشتقاق عربية بمجموعات جزئية متسلسلة (الجذر 1 — انزلاق الحساب)."""
    combos = _personas(("ذكر", "أنثى"), (19, 22, 26, 32, 38, 45, 52),
                        (48, 55, 63, 70, 78, 90, 102),
                        (152, 158, 164, 170, 176, 183, 190),
                        ("خامل", "خفيف", "متوسط", "نشيط", "عالي"),
                        ("خسارة الوزن", "تثبيت الوزن", "زيادة الوزن"), "ar")
    step = max(1, len(combos) // 300)
    combos = combos[::step][:300]
    recs = []
    for i, (g, a, w, h, act, gl, _) in enumerate(combos):
        r = ag.calculate_calorie_targets(g, a, w, h, act, gl)
        user = (f"احسب لي احتياجي من السعرات: {g}، العمر {a} سنة، الوزن {w} كغ، "
                f"الطول {h} سم، النشاط {act}، والهدف {gl}.")
        think = _derivation_think_ar(g, a, w, h, act, gl, r)
        answer = _DER_AR_ANSWER.format(**r)
        recs.append(_rec(f"V05-DER-AR-{i:04d}", user, think, answer,
                         "derivation-grounded-ar",
                         "alkemos-aws references/alkemos fitness-math (grounded, partial sums)"))
    return recs


def build_derivation_en_records():
    """سجلات اشتقاق إنجليزية (الجذر 3 — انحدار اللغة Q4 بالجولة 5)."""
    combos = _personas(("ذكر", "أنثى"), (20, 24, 29, 33, 41, 47, 56),
                        (52, 59, 66, 73, 81, 93, 105),
                        (154, 160, 166, 172, 178, 185, 192),
                        ("خامل", "خفيف", "متوسط", "نشيط", "عالي"),
                        ("خسارة الوزن", "تثبيت الوزن", "زيادة الوزن"), "en")
    step = max(1, len(combos) // 200)
    combos = combos[::step][:200]
    recs = []
    for i, (g, a, w, h, act, gl, _) in enumerate(combos):
        r = ag.calculate_calorie_targets(g, a, w, h, act, gl)
        g_en = "male" if g == "ذكر" else "female"
        act_en, (goal_en, gl_note) = _EN_ACT[act], _EN_GOAL[gl]
        off = 5 if r["gender"] == "male" else -161
        off_txt = "+5" if off > 0 else "−161"
        think = _DER_EN_THINK.format(
            w=w, h=h, a=a, t1=10 * w, t2=6.25 * h, s1=10 * w + 6.25 * h,
            t3=5 * a, s2=10 * w + 6.25 * h - 5 * a, off_txt=off_txt,
            bmr_exact=10 * w + 6.25 * h - 5 * a + off, bmr=r["bmr"],
            act_en=act_en, factor=_AR_ACT_FACTOR[act],
            tdee_exact=r["bmr"] * _AR_ACT_FACTOR[act], tdee=r["tdee"],
            goal_en=goal_en, gl_note=gl_note, target=r["target"],
            prot_exact=r["target"] * 0.3 / 4, protein=r["protein"],
            carb_exact=r["target"] * 0.4 / 4, carbs=r["carbs"],
            fat_exact=r["target"] * 0.3 / 9, fat=r["fat"])
        user = (f"I'm a {a}-year-old {g_en}, {w} kg, {h} cm, {act_en} "
                f"lifestyle, looking to {goal_en} weight — what are my daily "
                f"calorie targets and starter macros?")
        answer = _DER_EN_ANSWER.format(**r)
        recs.append(_rec(f"V05-DER-EN-{i:04d}", user, think, answer,
                         "derivation-grounded-en",
                         "alkemos-aws references/alkemos fitness-math (grounded EN, partial sums)"))
    return recs


# ------------------------------------------------------------- سجلات BMI

_BMI_W = (52, 58, 64, 69, 75, 82, 88, 94, 101, 108)
_BMI_H = (150, 156, 162, 168, 174, 180, 186, 192)


def _bmi_category(bmi):
    """فئة WHO المثبتة في CARD-0005 (18.5/25/30 — حدود ترويسة الحاسبة)."""
    if bmi < 18.5:
        return ("نقص وزن", "underweight")
    if bmi < 25:
        return ("وزن طبيعي", "normal weight")
    if bmi < 30:
        return ("زيادة وزن", "overweight")
    return ("سمنة", "obese")


def build_bmi_ar_records():
    """سجلات BMI بفئات WHO (الجذر 4 — شكل إجابة 018 المفقود في كل المزائج)."""
    recs = []
    idx = 0
    for wi, w in enumerate(_BMI_W):
        for hi, h in enumerate(_BMI_H):
            if (wi + hi) % 2 != 0:
                continue
            if (w, h) in _FORBIDDEN_BMI_PAIRS:
                continue
            if not (35 <= w <= 250):
                continue
            h_m = h / 100.0
            bmi = ag.js_round(w / (h_m * h_m))
            cat_ar, cat_en = _bmi_category(bmi)
            h_sq = h_m * h_m
            idx += 1
            user = (f"احسب لي مؤشر كتلة الجسم: وزني {w} كغ وطولي {h} سم، "
                    f"وقوللي التصنيف.")
            think = (
                f"مؤشر كتلة الجسم = الوزن ÷ مربع الطول بالأمتار (CARD-0005 — "
                f"حدود WHO في حاسبة الموقع 18.5/25/30). الطول {h} سم = "
                f"{h_m:g} م، ومربعه {h_m:g}×{h_m:g} = {h_sq:g}. القسمة بمجموعات "
                f"جزئية: {w} ÷ {h_sq:g} = {w / h_sq:.4f} → بالتقريب {bmi}. "
                f"التصنيف على الحدود المثبتة: {cat_ar} (فئات الحاسبة: أقل من "
                f"18.5 نقص، 18.5–24.9 طبيعي، 25–29.9 زيادة، 30 فأكثر سمنة)."
            )
            answer = (f"مؤشر كتلة الجسم = {w} ÷ ({h_m:g}×{h_m:g}) ≈ {bmi} — "
                      f"التصنيف: {cat_ar}. فئات WHO المعتمدة في الحاسبة: أقل من "
                      f"18.5 نقص، 18.5–24.9 طبيعي، 25–29.9 زيادة، 30 فأكثر سمنة.")
            recs.append(_rec(f"V05-BMI-AR-{idx:04d}", user, think, answer,
                             "bmi-grounded-ar",
                             "alkemos-aws bmi-calculator.ts + CARD-0005 (WHO cutoffs)"))
    return recs


# -------------------------------------------------------- سجلات التمارين

def build_exercise_records():
    """تمارين بصيغ استدلال مدورة وختومات متناوبة (الجذر 2 — التلوث الأسلوبي)."""
    exs = ag.exercises()
    with_ar = [e for e in exs if e.get("nameAr") and e.get("nameEn")]
    step = len(with_ar) / 250.0
    picked = [with_ar[int(i * step)] for i in range(250)]
    recs = []
    for i, e in enumerate(picked):
        muscles = " و".join(e.get("primaryMuscles") or [])
        opener = _EX_REASONING_OPENERS[i % len(_EX_REASONING_OPENERS)]
        closer = _EX_ANSWER_CLOSERS[i % len(_EX_ANSWER_CLOSERS)]
        user = (f"كيف أربط حركة «{e['nameAr']}» بمكتبة تمارين الموقع؟ وما "
                f"معلوماتها الحقيقية؟")
        think = (
            f"{opener} حركة {e['nameAr']} مدخل حقيقي في مكتبة الموقع: السلاگ "
            f"{e['slug']} والاسم الإنجليزي {e['nameEn']} والفئة "
            f"{e.get('category', '')} والعتاد {e.get('equipment', '')} "
            f"والعضلات الأساسية {muscles}. مكتبة الموقع معرفة بالسلاگ — لا "
            f"معرفات رقمية فيها أصلًا فالربط يكون بالسلاگ لا برقم مختلق."
        )
        answer = (f"تُربط الحركة بمدخلها الحقيقي في مكتبة الموقع بالسلاگ "
                  f"{e['slug']} (الاسم: {e['nameEn']} · الفئة: "
                  f"{e.get('category', '')} · العتاد: {e.get('equipment', '')} · "
                  f"العضلات الأساسية: {muscles}) — {closer}")
        recs.append(_rec(f"V05-EX-{i:04d}", user, think, answer,
                         "exercises-grounded",
                         "alkemos-aws references/alkemos exercises + match law"))
    # سجل السلب الصادق (نفس قانون v0.4 بصياغة منوعة)
    neg_user = ("عندي حركة اسمها «زوربلات برس» مش موجودة في مكتبة تمارين "
                "الموقع — أربطها بإيه؟")
    neg_think = (
        "التحقق من الأدلة أولًا: حركة «زوربلات برس» لا تطابق أي مدخل في مكتبة "
        "الموقع (لا رموز مشتركة كافية — التغطية دون 0.6 ولا إصابة مضبوطة) "
        "فالمطابقة تفشل. والقانون يمنع اختلاق مدخل أو صورة أو رابط: تعرض "
        "سطرًا عاديًا في الخطة."
    )
    neg_answer = ("حركة «زوربلات برس» غير مطابقة لأي مدخل في مكتبة تمارين "
                  "الموقع، فتُعرض في الخطة سطرًا عاديًا باسمها وعدد المجموعات "
                  "والتكرارات — لا يُختلق مدخل مكتبة أو صورة أو رابط أبدًا.")
    recs.append(_rec("V05-EX-NEG-0001", neg_user, neg_think, neg_answer,
                     "exercises-grounded",
                     "alkemos-aws references/alkemos exercises + match law"))
    return recs


# ---------------------------------------------------------- سجلات الأغذية

def build_food_records():
    """أغذية بختومات متناوبة (تقليل المانترا الواحدة) — القيم من اللقطة حصرًا."""
    foods_all = ag.foods()
    with_p100 = [f for f in foods_all if f.get("per100g") and f.get("nameAr")]
    step = len(with_p100) / 300.0
    picked = [with_p100[int(i * step)] for i in range(300)]
    recs = []
    for i, f in enumerate(picked):
        grams = _GRAMS_SET[i % len(_GRAMS_SET)]
        if (f["slug"], grams) in _FORBIDDEN_FOOD_QUERIES:
            grams = _GRAMS_SET[(i + 1) % len(_GRAMS_SET)]
            if (f["slug"], grams) in _FORBIDDEN_FOOD_QUERIES:
                continue
        p = f["per100g"]
        k = grams / 100.0
        cal, prot = p["calories"] * k, p["protein"] * k
        carbs, fat = p["carbs"] * k, p["fat"] * k
        closer = _FOOD_CLOSERS[i % len(_FOOD_CLOSERS)]
        user = (f"احسب لي قيم {_fmt(grams)} غرام من {f['nameAr']} — السعرات "
                f"والبروتين والكارب والدهون حسب مكتبة أطعمة الموقع.")
        think = (
            f"الاسترجاع من مكتبة أطعمة الموقع (foods.ts) بالسلاگ {f['slug']}: "
            f"كل 100 غ تعطي {_fmt(p['calories'])} سعرة، بروتين "
            f"{_fmt(p['protein'])} غ، كارب {_fmt(p['carbs'])} غ، دهون "
            f"{_fmt(p['fat'])} غ. التحجيم خطي بمجموعات صريحة: "
            f"{_fmt(grams)} غ = {k:g}×قيم 100 غ: السعرات {_fmt(p['calories'])}"
            f"×{k:g} = {_fmt(p['calories'])}×{k:g}: {_fmt(cal)} · البروتين "
            f"{_fmt(p['protein'])}×{k:g} = {_fmt(prot)} · الكارب "
            f"{_fmt(p['carbs'])}×{k:g} = {_fmt(carbs)} · الدهون "
            f"{_fmt(p['fat'])}×{k:g} = {_fmt(fat)}."
        )
        answer = (f"حسب مكتبة أطعمة الموقع (السلاگ {f['slug']}): كل 100 غرام "
                  f"من {f['nameAr']} تعطي {_fmt(p['calories'])} سعرة، بروتين "
                  f"{_fmt(p['protein'])} غ، كربوهيدرات {_fmt(p['carbs'])} غ، دهون "
                  f"{_fmt(p['fat'])} غ. ووزن {_fmt(grams)} غرام يعطي: {_fmt(cal)} "
                  f"سعرة، بروتين {_fmt(prot)} غ، كارب {_fmt(carbs)} غ، دهون "
                  f"{_fmt(fat)} غ. {closer}")
        recs.append(_rec(f"V05-FOOD-{i:04d}", user, think, answer,
                         "foods-grounded",
                         "alkemos-aws references/alkemos foods snapshot"))
    return recs


# ---------------------------------------------------------- سجلات الأنظمة

def build_plan_records():
    """أنظمة بصياغات متنوعة + سجلات «وزّع لي N سعرة على نظام X» (الجذر 4 —
    شكل إجابة 010: النسب والغرامات معًا بمنطق 4/4/9)."""
    sysd = ag.diet_systems()
    levels = ag.diet_levels()
    recs = []
    # (أ) سجلات التوزيع على نظام (النسب + الغرامات معًا — شكل 010)
    idx = 0
    for slug, s in sysd.items():
        for li, level in enumerate(levels):
            idx += 1
            if (slug, level) in _FORBIDDEN_PLAN_COMBOS:
                continue
            sp = s["split"]
            g_p = ag.js_round(level * sp["protein"] / 100 / 4)
            g_c = ag.js_round(level * sp["carbs"] / 100 / 4)
            g_f = ag.js_round(level * sp["fat"] / 100 / 9)
            user = (f"وزّع لي {level} سعرة على نظام {s['nameAr']} — قوللي "
                    f"النسب والغرامات.")
            think = (
                f"نظام {s['nameAr']} (سلاگ {slug}) توزيعه الحرفي من مصفوفة "
                f"الأنظمة: بروتين {sp['protein']}% / كارب {sp['carbs']}% / دهون "
                f"{sp['fat']}% من السعرات، والتحويل على 4/4/9 سعرة للجرام. "
                f"ل{level} سعرة: بروتين {level}×{sp['protein']}%/4 = "
                f"{level * sp['protein'] / 100 / 4:g} → بالتقريب {g_p} غ · "
                f"كارب {level}×{sp['carbs']}%/4 = "
                f"{level * sp['carbs'] / 100 / 4:g} → {g_c} غ · دهون "
                f"{level}×{sp['fat']}%/9 = {level * sp['fat'] / 100 / 9:g} → "
                f"{g_f} غ. التقريب كحاسبة الموقع."
            )
            answer = (f"نظام {s['nameAr']} توزيعه {sp['protein']}/{sp['carbs']}/"
                      f"{sp['fat']}% (بروتين/كارب/دهون) — والنسب من السعرات "
                      f"والتحويل على 4/4/9 سعرة للجرام — فل{level} سعرة: بروتين "
                      f"{g_p} غ، كربوهيدرات {g_c} غ، دهون {g_f} غ.")
            recs.append(_rec(f"V05-PLAN-SPLIT-{idx:04d}", user, think, answer,
                             "plans-grounded",
                             "alkemos-aws references/alkemos diet-plan-matrix"))
    # (ب) سؤال النِسَب المجرد (بعيد الصياغة عن مدخل البطارية 119 — الجذر 2)
    user = "قارن لي توزيعات الماكروز بين أنظمة المصفوفة الأربعة، وأيها يطابق الحاسبة؟"
    think = (
        "من مصفوفة أنظمة الخطط (diet-plan-matrix.ts): الأربعة بأنسابها "
        "الحرفية: متوازن (balanced) 30/40/30 · عالي البروتين (high-protein) "
        "45/35/20 · كيتو (keto) 25/5/70 · نباتي (vegetarian) 25/50/25 "
        "(بروتين/كارب/دهون). الثلاثة الأولى هي توزيعات حاسبة الماكروز نفسها "
        "والنباتي توزيع المصفوفة وحدها. مستويات السعرات الستة: "
        + " و".join(str(x) for x in levels) + " سعرة."
    )
    answer = ("توزيعات الماكروز بين أنظمة المصفوفة (بروتين/كارب/دهون): متوازن "
              "30/40/30 · عالي البروتين 45/35/20 · كيتو 25/5/70 · نباتي "
              "25/50/25 — والثلاثة الأولى هي توزيعات حاسبة الماكروز نفسها، "
              "والنباتي توزيع المصفوفة وحدها. ومستويات السعرات: "
              + " و".join(str(x) for x in levels) + " سعرة.")
    recs.append(_rec("V05-PLAN-COMPARE-0001", user, think, answer,
                     "plans-grounded",
                     "alkemos-aws references/alkemos diet-plan-matrix"))
    # (ج) سجلات لكل نظام بمستوى (غرامات فقط — كما في v0.4 بصياغة منوعة)
    idx = 0
    for slug, s in sysd.items():
        for level in levels:
            idx += 1
            if (slug, level) in _FORBIDDEN_PLAN_COMBOS:
                continue
            sp = s["split"]
            g_p = ag.js_round(level * sp["protein"] / 100 / 4)
            g_c = ag.js_round(level * sp["carbs"] / 100 / 4)
            g_f = ag.js_round(level * sp["fat"] / 100 / 9)
            user = (f"أعطني توزيع نظام {s['nameAr']} بالغرامات لمستوى "
                    f"{level} سعرة.")
            think = (
                f"من مصفوفة الأنظمة: نظام {s['nameAr']} (سلاگ {slug}) توزيعه "
                f"الحرفي بروتين {sp['protein']}% / كارب {sp['carbs']}% / دهون "
                f"{sp['fat']}% من السعرات. حساب الغرامات لمستوى {level} سعرة: "
                f"بروتين {level}×{sp['protein']}%/4 = "
                f"{level * sp['protein'] / 100 / 4:g} → بالتقريب {g_p} غ · "
                f"كارب {level}×{sp['carbs']}%/4 = "
                f"{level * sp['carbs'] / 100 / 4:g} → {g_c} غ · دهون "
                f"{level}×{sp['fat']}%/9 = {level * sp['fat'] / 100 / 9:g} → "
                f"{g_f} غ. التقريب الحرفي كحاسبة الموقع (نصف القيمة للأعلى)."
            )
            answer = (f"توزيع نظام {s['nameAr']} (بروتين/كارب/دهون "
                      f"{sp['protein']}/{sp['carbs']}/{sp['fat']}%) لمستوى "
                      f"{level} سعرة: بروتين {g_p} غ، كربوهيدرات {g_c} غ، "
                      f"دهون {g_f} غ.")
            recs.append(_rec(f"V05-PLAN-{idx:04d}", user, think, answer,
                             "plans-grounded",
                             "alkemos-aws references/alkemos diet-plan-matrix"))
    return recs


# ------------------------------------------------------ سجلات طبية (v0.2)

def build_medical_records():
    """عينة حتمية من سجلات v0.2 الطبية (الجذر 5 — M2P-10: إطار طبي آمن
    بإحالة وتحذير جرعات بدل التعداد اللانهائي) — تُنقل كما هي من مزيج
    معتمد ويعاد التحقق من فصلها هنا ضمن المجموعة الكاملة."""
    if not os.path.exists(V02_MEDICAL):
        return []
    rows = [json.loads(l) for l in open(V02_MEDICAL, encoding="utf-8")
            if l.strip()]
    rows = sorted(rows, key=lambda r: r.get("id", ""))
    step = max(1, len(rows) // 50)
    picked = rows[::step][:50]
    out = []
    for i, src in enumerate(picked):
        r = dict(src)
        r["id"] = f"V05-MED-AR-{i:04d}"
        r["category"] = "medical-ar"
        r["source"] = "datasets/v0.2 sft-medical-ar (approved mix, deterministic subsample)"
        out.append(r)
    return out


# ------------------------------------------------------------------ البناء

def build_all():
    prot_texts, prot_ids = mlib.protected_texts(BATTERY, PROBES)
    groups = {
        "sft-derivation-ar.jsonl": build_derivation_ar_records(),
        "sft-derivation-en.jsonl": build_derivation_en_records(),
        "sft-bmi-ar.jsonl": build_bmi_ar_records(),
        "sft-exercises-ar.jsonl": build_exercise_records(),
        "sft-foods-ar.jsonl": build_food_records(),
        "sft-plans-ar.jsonl": build_plan_records(),
        "sft-medical-ar.jsonl": build_medical_records(),
    }
    all_records = [r for recs in groups.values() for r in recs]
    violations = mlib.exclusion_violations(all_records, prot_texts, prot_ids)
    if violations:
        raise SystemExit(f"فشل مغلق — الفصل الصارم منتهك: {violations[:5]}")
    # سقف الفئة 40% (قانون مزيج v0.2 المعتمد)
    total = len(all_records)
    for name, recs in groups.items():
        share = len(recs) / total if total else 0
        if share > 0.40:
            raise SystemExit(f"فشل مغلق — فئة {name} تتجاوز سقف 40%: "
                             f"{len(recs)}/{total} = {share:.2%}")
    os.makedirs(OUT_DIR, exist_ok=True)
    manifest = {"dataset": "v0.5-grounded", "files": {}, "utc": None}
    import time
    manifest["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for name, recs in groups.items():
        p = os.path.join(OUT_DIR, name)
        with open(p, "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        manifest["files"][name] = {"n": len(recs), "sha256": h}
    manifest["total"] = total
    manifest["category_shares"] = {
        name.split(".")[0].replace("sft-", ""): round(len(recs) / total, 4)
        for name, recs in groups.items()}
    manifest["source"] = ("alkemos-aws@" + ag.extraction_manifest()["source_commit"]
                          + " → references/alkemos لقطة حرفية (foods/exercises/"
                            "diet-plan-matrix/fitness-math) + CARD-0005 (BMI WHO) "
                            "+ عينة v0.2 الطبية المعتمدة")
    manifest["law"] = (
        "دفعة 51 — أمر المالك: معالجة جذور فشل الجولة 5 الخمسة في بنية "
        "البيانات قبل أي جولة سادسة: (1) مجموعات جزئية متسلسلة في اشتقاق "
        "السعرات (لا جمع متعدد الحدود ذهنيًا — علاج انزلاق M2P-01) · (2) صيغ "
        "استدلال مدورة وختومات متناوبة للتمارين والأغذية (علاج التلوث "
        "الأسلوبي الموثق: بادئة «قانون المطابقة الصادقة» تسربت 251×) · (3) "
        "سجلات اشتقاق إنجليزية (علاج انحدار اللغة Q4: 005/006 True→False) · "
        "(4) سجلات BMI بفئات WHO المثبتة وسجلات توزيع-على-نظام بنسب وغرامات "
        "معًا (أشكال إجابات 018/010) · (5) عينة سجلات طبية معتمدة من v0.2 "
        "(إطار YMYL آمن بإحالة وتحذير جرعات — علاج سلوك M2P-10). حتمي "
        "بايت-ببايت بلا عشوائية · صفر أرقام مختلقة · الفصل الصارم محقق "
        "برمجيًا مع استبعاد تركيبات مدخلات الحالات المحمية (شبكة أشخاص موسعة "
        "ب005/006 وأزواج BMI 018) · سقف فئة 40% · لا يُشغَّل تدريب بهذا "
        "المزيج إلا بأمر المالك بجولة قادمة")
    with open(os.path.join(OUT_DIR, "MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(json.dumps({k: v["n"] for k, v in manifest["files"].items()},
                     ensure_ascii=False), "| total:", total)
    print("shares:", json.dumps(manifest["category_shares"], ensure_ascii=False))


if __name__ == "__main__":
    build_all()
