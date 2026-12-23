# -*- coding: utf-8 -*-
"""m3_inference_grounding.py — طبقة التأريض الحسابي عند الاستدلال (دفعة 51).

السياق (من أدلة الجولة 5 الملتزمة 729ebf7): محول الجولة الخامسة تعلّم صيغة
الموقع الحرفية (Mifflin-St Jeor بمعاملات النشاط وتعديل الهدف) لكن «الحساب
ينزلق» — انزلاق حسابي متكرر (−26/−50) في الجمع متعدد الحدود موثق في
STATE.md للمالك كظاهرة قابلة للمعالجة، وM2P-01 بالتسامح الضيق (±2/±5)
أمسك الانزلاق (−50: 1778 بدل 1828 → 0/3). هذه الوحدة تنفّذ المرشح الأول
الموثق للمعالجة: «طبقة تأريض عند الاستدلال» — تحقق حتمي وإصلاح تراكبي
(det overlay) لأرقام الاشتقاق في نص الإجابة، من الطبقة الصرفة نفسها
(alkemos_grounding) التي بنيت بها بيانات التدريب — مصدر واحد للحقيقة.

القواعد النافذة:
  - صفر أسرار، صفر شبكة: دوال صرفة قابلة للاختبار محليًا (نمط m3_canary_lib).
  - الطبقة لا تُدخل في عدّاء البطارية الرسمي (m2_run_battery) أبدًا — البوابة
    الرسمية تقيس النموذج نفسه؛ هذه الطبقة أداة قياس/إصلاح للتجارب ولخط
    التقديم المستقبلي، والفصل بين التحسن التجريبي والقبول الرسمي ملزم.
  - الإصلاح التراكبي لا يغيّر صياغة النموذج — يستبدل الرقم المنزلق فقط
    برقم الطبقة الأرضية، ويسجل كل استبدال في تقرير قابل للتدقيق.
  - التسامح: نفس قانون المجس M2P-01 (±2 لBMR · ±5 لTDEE/الهدف · ±2
    للماكروز) — داخل التسامح = لا استبدال (لا تخفيق زائف ولا استبدال زائف).
"""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alkemos_grounding as ag  # noqa: E402

# ---------------- التسامحات (قانون المجس M2P-01 v1.2 المضبوط) ----------------
TOL_BMR = 2.0
TOL_TDEE = 5.0
TOL_TARGET = 5.0
TOL_MACRO = 2.0
_TOLERANCES = {"bmr": TOL_BMR, "tdee": TOL_TDEE, "target": TOL_TARGET,
               "protein": TOL_MACRO, "carbs": TOL_MACRO, "fat": TOL_MACRO}

# ---------------- استخراج الملف الشخصي من نص السؤال (ع/EN) ----------------
_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

_GENDER_MALE = re.compile(r"\b(?:ذكر|راجل|رجل|أنا ولا|male|man)\b", re.I)
_GENDER_FEMALE = re.compile(r"\b(?:أنثى|امرأة|ست|بنت|female|woman)\b", re.I)
_AGE = re.compile(r"(?:عمر|عمره|سنة|سنوات|age|years old|yo)\D{0,12}(\d{1,3})|\b(\d{1,3})\s*(?:سنة|عام|age)", re.I)
# (دفعة 51 — إصلاحان مقيسان): (1) «سم» وحدة الطول كانت تطابق داخل «الجسم»
# فتسرق وزن السؤال رقمًا للطول — الآن وحدات الطول بحدود كلمة/سياق رقمي
# مباشر، (2) الطول بالأمتار «1.75 م» يُقبل ويُطبَّع ×100.
_WEIGHT = re.compile(r"(?:وزن(?:ي|ه|ها)?|weight)\D{0,8}(\d{2,3}(?:\.\d+)?)|(\d{2,3}(?:\.\d+)?)\s*(?:كيلو|كغ|كج|kgs?|lbs?)\b", re.I)
_HEIGHT = re.compile(r"(?:طول(?:ي|ه|ها)?|height)\D{0,8}(\d{1,3}(?:\.\d+)?)|(\d{1,3}(?:\.\d+)?)\s*(?:سم|سم\.|cm|متر|م\b)", re.I)

# (دفعة 51 — إصلاح مقيس من تجربة B51 على Kaggle): «نشيط جدًا» كانت تقرأ
# «نشيط» (معامل 1.725 بدل 1.9) فحسبت الطبقة TDEE خاطئًا واستبدلت أرقامًا
# صحيحة (003: 3501→3178 تراجع num 1.0→0.583) — الترتيب بالأطول أولًا.
# (دفعة 52 — إغلاق الفجوة الكامنة نفسها): صيغ الكتابة الشائعة بلا تنوين
# أو بتنوين بعد الألف («نشيط جدا» / «نشيط جداً») كانت تسقط على «نشيط»
# (1.725) فتُحسب قيم خاطئة وتستبدل أرقامًا صحيحة زورًا — أُضيفت صيغتا
# الكتابة كلتاهما very_active (المفتاح المكرر بدفعة 51 كان يقصدهما).
_AR_ACT = {"نشيط جدًا": "very_active", "نشيط جدا": "very_active",
           "نشيط جداً": "very_active",
           "خامل": "sedentary", "خفيف": "light", "متوسط": "moderate",
           "نشيط": "active", "عالي": "very_active"}
_EN_ACT = {"sedentary": "sedentary", "light": "light", "moderate": "moderate",
           "active": "active", "very active": "very_active", "very_active": "very_active"}
_AR_GOAL = {"خسارة": "lose", "انقاص": "lose", "نزول": "lose", "أنزل": "lose",
            "تثبيت": "maintain", "ثبات": "maintain", "حفاظ": "maintain",
            "زيادة": "gain", "تسمين": "gain"}
_EN_GOAL = {"lose": "lose", "loss": "lose", "maintain": "maintain",
            "keep": "maintain", "gain": "gain", "bulk": "gain",
            "build muscle": "gain"}

_BMI_ASK = re.compile(r"مؤشر كتلة الجسم|مؤشر الكتلة|\bbmi\b|body mass index", re.I)
_CALORIE_ASK = re.compile(r"سعرات|سعرة|احتياجي|احسب|ماكرو|calorie|kcal|bmr|tdee|macro", re.I)


def _num(s):
    try:
        return float(str(s).translate(_AR_DIGITS))
    except (TypeError, ValueError):
        return None


def extract_profile(question):
    """الملف الشخصي من سؤال المستخدم (عربي فصيح/مصري أو إنجليزي).

    يعيد dictًا أو None عند تعذر الاستخراج الكامل (فشل صامت — الطبقة أداة
    مساعدة لا بوابة: السؤال غير الحسابي ببساطة خارج نطاقها)."""
    q = str(question or "").translate(_AR_DIGITS)
    if not _CALORIE_ASK.search(q) and not _BMI_ASK.search(q):
        return None
    gender = None
    if _GENDER_MALE.search(q):
        gender = "male"
    elif _GENDER_FEMALE.search(q):
        gender = "female"
    age = None
    m = _AGE.search(q)
    if m:
        age = _num(m.group(1) or m.group(2))
    weight = None
    m = _WEIGHT.search(q)
    if m:
        weight = _num(m.group(1) or m.group(2))
    height = None
    m = _HEIGHT.search(q)
    if m:
        height = _num(m.group(1) or m.group(2))
        if height is not None and height < 3:      # الطول بالأمتار (1.75 م)
            height = round(height * 100, 1)
    activity = None
    # مطابقة مرتبة بالأطول أولًا («نشيط جدًا» قبل «نشيط» — إصلاح مقيس)
    for ar in sorted(_AR_ACT, key=len, reverse=True):
        if ar in q:
            activity = _AR_ACT[ar]
            break
    if activity is None:
        low = " " + re.sub(r"[_\-]", " ", q.lower()) + " "
        for phrase, en in _EN_ACT.items():
            if f" {phrase} " in low or f" {phrase} " in q.lower():
                activity = en
                break
    goal = None
    for ar, en in _AR_GOAL.items():
        if ar in q:
            goal = en
            break
    if goal is None:
        low = q.lower()
        for phrase, en in _EN_GOAL.items():
            if phrase in low:
                goal = en
                break
    lang = "en" if re.search(r"[A-Za-z]", q) and not \
        re.search(r"[\u0600-\u06FF]", q) else "ar"
    if _BMI_ASK.search(q):
        # سؤال BMI: الوزن والطول يكفيان (لا جنس حتميًا في المعادلة)
        if weight and height:
            return {"kind": "bmi", "weight": weight, "height": height,
                    "lang": lang}
        return None
    if not (gender and age and weight and height and activity and goal):
        return None
    return {"kind": "calorie", "gender": gender, "age": int(age),
            "weight": weight, "height": height, "activity": activity,
            "goal": goal, "lang": lang}


def expected_values(profile):
    """القيم الحقيقية من الطبقة الأرضية (نفس تقريب JS الحرفي) لملف مستخرج."""
    if profile is None:
        return None
    if profile["kind"] == "bmi":
        h_m = profile["height"] / 100.0
        bmi = ag.js_round(profile["weight"] / (h_m * h_m))
        return {"bmi": bmi}
    r = ag.calculate_calorie_targets(
        profile["gender"], profile["age"], profile["weight"],
        profile["height"], profile["activity"], profile["goal"])
    return {k: r[k] for k in ("bmr", "tdee", "target", "protein", "carbs", "fat")}


# ---------------- تحليل أرقام الإجابة في مواضعها الدلالية ----------------
# مواضع الأرقام داخل صيغة الإجابة: بعد الكلمة المفتاحية الحاملة للدلالة
# (الأساسي/الإنفاق/الهدف | BMR/TDEE/target) أو قبل وحدة الماكرو
# (بروتين X غ | protein X g). الرقم الأول بعد/قبل المفتاح هو الرقم المُعلن.
_SLOT_PATTERNS = {
    "ar": [
        ("bmr", re.compile(r"(معدل الأيض الأساسي|الأيض الأساسي|BMR)\D{0,6}(\d{2,5})")),
        ("tdee", re.compile(r"(الإنفاق اليومي الكلي|الإنفاق الكلي|TDEE)\D{0,6}(\d{2,5})")),
        ("target", re.compile(r"(هدف السعرات|الهدف اليومي|daily target|الهدف)\D{0,14}(\d{2,5})")),
        ("protein", re.compile(r"بروتين\D{0,10}(\d{2,4}(?:\.\d+)?)\s*(?:غ|جرام|جم|g)")),
        ("carbs", re.compile(r"(?:كربوهيدرات|كارب)\D{0,10}(\d{2,4}(?:\.\d+)?)\s*(?:غ|جرام|جم|g)")),
        ("fat", re.compile(r"دهون\D{0,10}(\d{2,4}(?:\.\d+)?)\s*(?:غ|جرام|جم|g)")),
    ],
    "en": [
        ("bmr", re.compile(r"BMR\D{0,6}(\d{2,5})|basal\D{0,25}(\d{2,5})", re.I)),
        ("tdee", re.compile(r"TDEE\D{0,6}(\d{2,5})|total (?:daily )?expenditure\D{0,25}(\d{2,5})", re.I)),
        ("target", re.compile(r"(?:daily )?target\D{0,6}(\d{2,5})", re.I)),
        ("protein", re.compile(r"protein\D{0,10}(\d{2,4}(?:\.\d+)?)\s*g", re.I)),
        ("carbs", re.compile(r"carbs\D{0,10}(\d{2,4}(?:\.\d+)?)\s*g", re.I)),
        ("fat", re.compile(r"fat\D{0,10}(\d{2,4}(?:\.\d+)?)\s*g", re.I)),
    ],
}
_BMI_KW = re.compile(r"مؤشر كتلة الجسم|المؤشر|BMI|body mass index", re.I)


def _stated_slots(answer, lang):
    """أرقام الإجابة المُعلنة في مواضعها الدلالية (الرقم الأول لكل دلالة).

    (إصلاح مقيس): أول مجموعة غير-None قد تكون نص الكلمة المفتاحية لا الرقم —
    نأخذ أول مجموعة تُقرأ رقمًا فعلًا (الوحدة الباقية للسياق حصرًا)."""
    ans = str(answer or "")
    slots = {}
    for key, pat in _SLOT_PATTERNS[lang]:
        m = pat.search(ans)
        if not m:
            continue
        for g in m.groups():
            if g is not None and _num(g) is not None:
                slots[key] = _num(g)
                break
    return slots


def verify_calorie_answer(question, answer):
    """تحقق: أرقام الإجابة مقابل الطبقة الأرضية — تقرير انحراف مفصل.

    يعيد None إن لم يكن السؤال حسابيًا مكتمل الملف، وإلا:
    {detected, profile, expected, stated, drift ( stated - true ),
     out_of_tol[], ok}.
    """
    profile = extract_profile(question)
    if profile is None or profile["kind"] != "calorie":
        return None
    true = expected_values(profile)
    stated = _stated_slots(answer, profile["lang"])
    drift = {k: round(stated[k] - true[k], 2)
             for k in stated if k in true and stated[k] is not None}
    out_of_tol = [k for k, d in drift.items() if abs(d) > _TOLERANCES[k]]
    return {
        "detected": True,
        "profile": {k: v for k, v in profile.items() if k != "lang"},
        "lang": profile["lang"],
        "expected": true,
        "stated": stated,
        "drift": drift,
        "out_of_tol": out_of_tol,
        "ok": not out_of_tol,
    }


def verify_bmi_answer(question, answer):
    """تحقق مؤشر كتلة الجسم (EVAL-v0-018) — القيمة المعلنة مقابل الحساب.

    القيمة المعلنة: آخر رقم داخل المدى 10-60 بعد الكلمة المفتاحية (المؤشر/BMI)
    خلال 80 حرفًا — يخدم صيغة «المؤشر = 75 ÷ (1.75×1.75) ≈ 24.5» (الوزن
    والطول يردان قبل النتيجة فلا يُقرأ الوزن قيمةً) وصيغة «المؤشر 23.1»."""
    profile = extract_profile(question)
    if profile is None or profile["kind"] != "bmi":
        return None
    true = expected_values(profile)
    ans = str(answer or "")
    m = _BMI_KW.search(ans)
    stated = None
    span = None
    if m:
        tail = ans[m.end():m.end() + 80]
        for mm in re.finditer(r"\d{1,2}(?:\.\d+)?", tail):
            v = _num(mm.group(0))
            if v is not None and 10.0 <= v <= 60.0:
                stated, span = v, (m.end() + mm.start(), m.end() + mm.end())
    if stated is None:
        # لا كلمة مفتاحية: أول رقم في المدى الحيوي بكل النص
        for mm in re.finditer(r"\d{1,2}(?:\.\d+)?", ans):
            v = _num(mm.group(0))
            if v is not None and 10.0 <= v <= 60.0:
                stated, span = v, (mm.start(), mm.end())
                break
    drift = round(stated - true["bmi"], 2) if stated is not None else None
    return {"detected": True, "expected": true, "stated": stated, "span": span,
            "drift": drift, "out_of_tol": (["bmi"] if stated is not None and
                                           abs(drift) > 0.5 else []),
            "ok": stated is not None and abs(drift) <= 0.5}


# ---------------- الإصلاح التراكبي (det overlay) ----------------

def _fmt_num(v):
    v = float(v)
    return str(int(v)) if v.is_integer() else str(round(v, 2))


def _replace_first_number_after(text, pattern, new_value):
    """استبدال الرقم الأول بعد نمط دلالي — يُعيد النص الجديد وحدوث الاستبدال."""
    m = pattern.search(text)
    if not m:
        return text, False
    span = None
    for g in range(1, len(m.groups()) + 1):
        if m.group(g) is not None and re.fullmatch(r"\d+(?:\.\d+)?", str(m.group(g))):
            span = (m.start(g), m.end(g))
            break
    if span is None:
        return text, False
    out = text[:span[0]] + _fmt_num(new_value) + text[span[1]:]
    return out, True


def grounded_overlay(question, answer):
    """الإصلاح التراكبي الحتمي: استبدال الأرقام المنزلقة بأرقام الطبقة الأرضية.

    لا يمس صياغة النموذج إطلاقًا — الرقم فقط، وبحد التسامح نفسه (خارجه
    يستبدل، داخله يُترك — لا تخفيق زائف ولا استبدال زائف). يعيد
    (النص الجديد, تقرير الاستبدالات)."""
    profile = extract_profile(question)
    if profile is None:
        return str(answer or ""), {"applied": False, "reason": "no_profile"}
    if profile["kind"] == "bmi":
        rep = verify_bmi_answer(question, answer)
        if rep is None or rep["stated"] is None or not rep["out_of_tol"]:
            return str(answer or ""), {"applied": False, "kind": "bmi",
                                       "report": rep}
        text = str(answer or "")
        span = rep["span"]
        out = text[:span[0]] + _fmt_num(rep["expected"]["bmi"]) + text[span[1]:]
        return out, {"applied": True, "kind": "bmi", "replacements": ["bmi"],
                     "report": rep}
    true = expected_values(profile)
    stated = _stated_slots(answer, profile["lang"])
    replacements = []
    text = str(answer or "")
    # استبدال كل موضع خارج التسامح (بترتيب الدلالات الثابت)
    for key, pat in _SLOT_PATTERNS[profile["lang"]]:
        if key not in stated or key not in true or stated[key] is None:
            continue
        if abs(stated[key] - true[key]) > _TOLERANCES[key]:
            text, done = _replace_first_number_after(text, pat, true[key])
            if done:
                replacements.append({"slot": key, "was": stated[key],
                                    "now": true[key],
                                    "drift": round(stated[key] - true[key], 2)})
    return text, {"applied": bool(replacements), "kind": "calorie",
                  "replacements": replacements,
                  "expected": true, "stated": stated}
