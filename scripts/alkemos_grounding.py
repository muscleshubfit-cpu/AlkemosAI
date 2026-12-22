# -*- coding: utf-8 -*-
"""طبقة تأريض Alkemos (دفعة 47 — أمر المالك: الأولوية التأريض بمراجع Alkemos
الحقيقية، وبيانات التدريب ليست مرجعًا للحقيقة أبدًا).

آلية عملية للاسترجاع والتحقق من مراجع الموقع الفعلية عند الإجابة بدل الاعتماد
على الحفظ داخل الأوزان فقط — كل الأرقام والمعرفات من اللقطات المرجعية
المستخرجة حرفيًا من مستودع alkemos-aws:

  - الحسابات: calculate_calorie_targets — مرآة حرفية لsrc/lib/fitness-math.ts
    (Mifflin-St Jeor + عوامل النشاط + تعديل الهدف + توزيع 40/30/30 بتقريب
    JS Math.round — تقريب النصف للأعلى لا تقريب المصرفي Python).
  - الأغذية: food_by_slug / food_by_name_ar / scale_food — قيم لقطة foods.ts
    الحرفية (مثل chicken-breast ‏165/31/0/3.6 لكل 100غ).
  - التمارين: match_exercise — نقل حرفي لقانون المطابقة الصادقة من
    src/lib/ai-workout-exercise-match.ts (تغطية ≥0.6 برمزين متطابقين على
    الأقل أو إصابة رمز واحد مضبوطة · السلاگ هو المعرف الوحيد · لا معرفات
    رقمية في المكتبة أصلًا · لا اختلاق مدخل أبدًا).
  - الأنظمة: diet_systems — توزيعات المصفوفة الأربعة الحرفية من
    src/lib/diet-plan-matrix.ts.

صرفة تمامًا (بلا اعتماديات خارج المكتبة القياسية) لتُشغَّل محليًا وفي
الاختبارات الدائمة وفي أي طبقة توليد/تحقق لاحقة (RAG أو غيره) بلا GPU.
"""
import json
import math
import os
import re
import unicodedata

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF_DIR = os.path.join(_REPO_ROOT, "references", "alkemos")

_FOODS_CACHE = None
_EXERCISES_CACHE = None
_MATRIX_CACHE = None
_FMATH_CACHE = None
_LIB_CACHE = None


# --------------------------------------------------------------- تحميل اللقطات

def _load(name):
    with open(os.path.join(REF_DIR, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def foods():
    global _FOODS_CACHE
    if _FOODS_CACHE is None:
        _FOODS_CACHE = _load("foods")["foods"]
    return _FOODS_CACHE


def exercises():
    global _EXERCISES_CACHE
    if _EXERCISES_CACHE is None:
        _EXERCISES_CACHE = _load("exercises")["exercises"]
    return _EXERCISES_CACHE


def matrix():
    global _MATRIX_CACHE
    if _MATRIX_CACHE is None:
        _MATRIX_CACHE = _load("diet-plan-matrix")
    return _MATRIX_CACHE


def fmath():
    global _FMATH_CACHE
    if _FMATH_CACHE is None:
        _FMATH_CACHE = _load("fitness-math")
    return _FMATH_CACHE


def extraction_manifest():
    return _load("EXTRACTION")


# ------------------------------------------------------------- تقريب JS حرفي

def js_round(x):
    """Math.round بلغة JS: floor(x + 0.5) فيجمع الأنصاف نحو +∞ (تقريب المصرفي
    في Python يخالفها عند .5 — فرق حقيقي ظهر في أرقام الجولة 3/4)."""
    return int(math.floor(x + 0.5))


# ------------------------------------------- حسابات fitness-math.ts بالمرآة

_GENDER = {"male", "ذكر"}
_ACTIVITY_AR = {"خامل": "sedentary", "خفيف": "light", "متوسط": "moderate",
                "نشيط": "active", "عالي": "very_active", "very_active": "very_active"}
_GOAL_AR = {"خسارة": "lose", "خسارة الوزن": "lose", "تثبيت": "maintain",
            "تثبيت الوزن": "maintain", "زيادة": "gain", "زيادة الوزن": "gain"}


def _norm_activity(a):
    a = str(a or "").strip().lower()
    if a in ("sedentary", "light", "moderate", "active", "very_active", "very active"):
        return a.replace(" ", "_")
    if a in _ACTIVITY_AR:
        return _ACTIVITY_AR[a]
    return None


def _norm_goal(g):
    g = str(g or "").strip().lower()
    if g in ("lose", "maintain", "gain"):
        return g
    if g in _GOAL_AR:
        return _GOAL_AR[g]
    return None


def _norm_gender(g):
    g = str(g or "").strip().lower()
    if g in ("male", "ذكر", "رجل", "رجل ", "m"):
        return "male"
    if g in ("female", "أنثى", "انثى", "مرأة", "f"):
        return "female"
    return None


def calculate_calorie_targets(gender, age, weight_kg, height_cm, activity, goal):
    """مرآة حرفية لcalculateCalorieTargets في src/lib/fitness-math.ts:

    BMR = Mifflin-St Jeor (ذكر +5 / أنثى −161) ثم TDEE = round(BMR × العامل)
    ثم الهدف (خسارة −500 / زيادة +400 / تثبيت كما هو) ثم الماكروز
    بروتين 30% / كارب 40% / دهون 30% من الهدف بتقريب JS — كل ثابت من اللقطة
    المرجعية المستخرجة من المصدر لا من الذاكرة."""
    fm = fmath()
    g = _norm_gender(gender)
    a = _norm_activity(activity)
    gl = _norm_goal(goal)
    if not g or a is None or gl is None:
        raise ValueError(f"مدخلات غير صالحة: gender={gender!r} activity={activity!r} goal={goal!r}")
    age, w, h = float(age), float(weight_kg), float(height_cm)
    if not (age > 0 and w > 0 and h > 0):
        raise ValueError("المدخلات غير موجبة (شرط isValidCalculatorInput)")
    male_off = fm["bmr_equation"]["male_offset"]
    female_off = fm["bmr_equation"]["female_offset"]
    bmr_raw = 10 * w + 6.25 * h - 5 * age + (male_off if g == "male" else -female_off)
    tdee = js_round(bmr_raw * fm["activity_factors"][a])
    target = tdee
    if gl == "lose":
        target = js_round(tdee - fm["goal_adjustment"]["lose"])
    elif gl == "gain":
        target = js_round(tdee + fm["goal_adjustment"]["gain"])
    ms = fm["macro_split"]
    protein = js_round((target * ms["protein"]["frac"]) / ms["protein"]["kcal_per_g"])
    carbs = js_round((target * ms["carbs"]["frac"]) / ms["carbs"]["kcal_per_g"])
    fat = js_round((target * ms["fat"]["frac"]) / ms["fat"]["kcal_per_g"])
    return {"bmr": js_round(bmr_raw), "tdee": tdee, "target": target,
            "protein": protein, "carbs": carbs, "fat": fat,
            "gender": g, "activity": a, "goal": gl}


# ------------------------------------------------------------------- الأغذية

def food_by_slug(slug):
    """استرجاع غذاء بسلاگه من اللقطة الحرفية (المعرف الوحيد المعتمد)."""
    for f in foods():
        if f.get("slug") == slug:
            return f
    return None


def _norm_ar(s):
    s = unicodedata.normalize("NFKC", str(s))
    s = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", s)
    s = re.sub(r"[أإآ]", "ا", s)
    s = s.replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"\s+", " ", s).strip()


def food_by_name_ar(name_ar):
    """استرجاع غذاء باسمه العربي (منقول تطبيعيًا) — None عند الغياب (لا تخمين)."""
    want = _norm_ar(name_ar)
    for f in foods():
        if _norm_ar(f.get("nameAr", "")) == want:
            return f
    return None


def scale_food(slug, grams):
    """قيم الغذاء لوزن مطلوب بالغرام — ضرب خطي بقيم كل 100غ الحرفية."""
    f = food_by_slug(slug)
    if f is None or "per100g" not in f:
        return None
    k = float(grams) / 100.0
    return {k2: v * k for k2, v in f["per100g"].items()}


# ------------------------------------- قانون المطابقة الصادقة (نقل حرفي)

_STOPWORDS = {
    "with", "a", "an", "the", "of", "off", "on", "to", "and", "or", "for",
    "using", "against", "from", "in", "into", "while", "at", "by", "is", "are",
}

_AR_DIACRITICS = re.compile(r"[\u064B-\u065F\u0670]")
_AR_TATWEEL = re.compile(r"\u0640")


def _is_arabic_token(t):
    return bool(re.search(r"[\u0600-\u06FF]", t))


def _normalize_ar_token(t):
    return (_AR_DIACRITICS.sub("", t)
            .replace("ـ", "")
            .replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
            .replace("ى", "ي").replace("ة", "ه"))


def _strip_ar_prefixes(t):
    for p in ("بال", "وال", "لل", "ال"):
        if t.startswith(p) and len(t) - len(p) >= 3:
            return t[len(p):]
    return t


def _tokenize(s):
    s = str(s).lower()
    s = re.sub(r"[^a-z0-9\u0600-\u06FF]+", " ", s)
    return [t for t in s.split() if t and t not in _STOPWORDS]


def _token_variants(t):
    v = {t}
    if len(t) > 2 and t.endswith("s"):
        v.add(t[:-1])
    if len(t) > 3 and t.endswith("es"):
        v.add(t[:-2])
    return v


def _tokens_match(a, b):
    if a == b:
        return True
    va, vb = _token_variants(a), _token_variants(b)
    for x in va:
        if x in vb:
            return True
    for x in va:
        for y in vb:
            if len(x) >= 5 and len(y) >= 5 and (x.startswith(y) or y.startswith(x)):
                return True
    return False


_AR_TOKEN_LEXICON = {
    "سكوات": ["squat"], "سكواتس": ["squat"], "القرفصاء": ["squat"], "قرفصاء": ["squat"],
    "بلغاري": ["bulgarian"], "كوب": ["goblet"], "جوبلت": ["goblet"],
    "ميتة": ["deadlift"], "ديدليفت": ["deadlift"], "ديدلفت": ["deadlift"],
    "رفعة": ["raise", "deadlift"], "رفعه": ["raise", "deadlift"],
    "روماني": ["romanian"], "الصباح": ["morning"],
    "بنش": ["bench"], "برس": ["press"], "الضغط": ["press"], "ضغط": ["press"],
    "كتف": ["shoulder", "overhead"], "اكتاف": ["shoulder"], "عسكري": ["military"],
    "مائل": ["incline"], "منحدر": ["decline"], "سفلي": ["decline"],
    "مسطح": ["flat"], "مستوي": ["flat"],
    "بار": ["barbell"], "دمبل": ["dumbbell"], "دمبلز": ["dumbbell"],
    "كابل": ["cable"], "بولي": ["pulley", "cable"],
    "ماكينة": ["machine"], "جهاز": ["machine"],
    "مطاط": ["band"], "كيتل": ["kettlebell"], "كيتلبل": ["kettlebell"],
    "سميث": ["smith"],
    "تجديف": ["row"], "سحب": ["pull"],
    "امامي": ["front"], "امام": ["front"],
    "خلفي": ["rear"], "عكسي": ["reverse"], "معاكس": ["reverse"],
    "لات": ["lat"],
    "عقلة": ["pull", "up"], "عقلات": ["pull", "up"],
    "دفع": ["push", "dip"], "متوازي": ["dip", "parallel"],
    "وجه": ["face"],
    "ثني": ["curl"], "بسط": ["extension"], "تمديد": ["extension"],
    "كيرل": ["curl"], "هامر": ["hammer"], "بريس": ["press"], "ليج": ["leg"],
    "رفع": ["raise"],
    "ترايسبس": ["triceps"], "بايسبس": ["biceps"],
    "مطرقة": ["hammer"], "فرنسية": ["french"], "فرنسي": ["french"],
    "رسغ": ["wrist"],
    "رفرفة": ["raise"], "تفتيح": ["raise", "lateral"],
    "جانبي": ["lateral", "side"],
    "رجل": ["leg"], "رجلين": ["leg"], "ارجل": ["leg"], "اقدام": ["leg"],
    "سمانة": ["calf"], "بطة": ["calf"],
    "مشي": ["walking"],
    "اندفاع": ["lunge"], "طعن": ["lunge"], "خطوة": ["lunge", "step"], "خطوات": ["lunge", "step"],
    "بلانك": ["plank"], "لوح": ["plank"],
    "كرانش": ["crunch"],
    "جلوس": ["sit", "up", "seated"], "جالس": ["seated"], "قائم": ["standing"], "وقوف": ["standing"],
    "بطن": ["ab"], "كور": ["core"],
    "جسر": ["bridge"],
    "ورك": ["hip"], "هيب": ["hip"], "ثيرست": ["thrust"],
    "قبضة": ["grip"], "ضيقة": ["close"], "واسعة": ["wide"],
    "قفز": ["jump"], "نط": ["jump"],
    "حبل": ["rope"],
    "شراغ": ["shrug"], "شراغز": ["shrug"],
}

_LEXICON = {_strip_ar_prefixes(_normalize_ar_token(k)): v
            for k, v in _AR_TOKEN_LEXICON.items()}

_SYNONYM_PHRASES = [
    (re.compile(r"\bback\s+squat\b", re.I), "barbell squat"),
    (re.compile(r"سكوات (?:بار )?خلفي"), "سكوات بالبار"),
]

_EQUIP_COMPAT = {
    "bodyweight": {"bodyweight", "none"},
    "home-dumbbells": {"dumbbell", "bodyweight", "none"},
    "full-gym": None,
}

_EXPLICIT_EQUIPMENT = [
    ({"barbell", "بار"}, "barbell"),
    ({"dumbbell", "دمبل", "دمبلز"}, "dumbbell"),
    ({"cable", "كابل", "بولي"}, "cable"),
    ({"machine", "ماكينة", "جهاز"}, "machine"),
    ({"kettlebell", "كيتل", "كيتلبل"}, "kettlebell"),
    ({"band", "مطاط"}, "band"),
]

_EQUIPMENT_WORDS = {
    "barbell", "dumbbell", "bodyweight", "cable", "machine", "kettlebell",
    "band", "bands", "smith", "leverage",
}

_MUSCLE_WORDS = {
    "biceps", "triceps", "chest", "back", "shoulder", "shoulders", "abs",
    "core", "leg", "legs", "calf", "calves", "quad", "quads", "hamstring",
    "hamstrings", "glute", "glutes", "ab", "forearm", "forearms",
}

_COVERAGE_MIN = 0.6
_EXTRA_SUFFIX_PENALTY = 0.5
_EXTRA_PREFIX_PENALTY = 4.0


def _apply_synonym_phrases(name):
    out = str(name)
    for rx, rep in _SYNONYM_PHRASES:
        out = rx.sub(rep, out)
    return out


def _expand_token(t):
    if not _is_arabic_token(t):
        return [t]
    norm = _strip_ar_prefixes(_normalize_ar_token(t))
    if norm in _LEXICON:
        return list(_LEXICON[norm])
    if norm.endswith("ه") and norm[:-1] in _LEXICON:
        return list(_LEXICON[norm[:-1]])
    return []


def _lib():
    """فهرس المكتبة (يُبنى مرة): سلاگ · الاسم الإنجليزي المعروض · الفئة ·
    العتاد · الرموز — من اللقطة الحرفية لexercises.ts."""
    global _LIB_CACHE
    if _LIB_CACHE is None:
        _LIB_CACHE = [{
            "slug": e["slug"], "name": e.get("nameEn", ""),
            "category": e.get("category", ""), "equipment": e.get("equipment", ""),
            "tokens": _tokenize(e.get("nameEn", "")),
        } for e in exercises()]
    return _LIB_CACHE


def match_exercise(name, equipment="full-gym"):
    """نقل حرفي لmatchWorkoutExercise: مطابقة صادقة على أدلة الرموز فقط —
    تغطية ≥ 0.6 برمزين متطابقين على الأقل أو إصابة رمز واحد مضبوطة في مدخل
    قصير · غير المطابق يعيد None (لا اختلاق مدخل مكتبة أبدًا) · حتمية
    الترتيب: التغطية ثم عقوبات الزوائد ثم أقل رموزًا ثم ترتيب المصفوفة."""
    input_tokens = _tokenize(_apply_synonym_phrases(name))
    if not input_tokens:
        return None
    expanded = [_expand_token(t) for t in input_tokens]
    pinned = None
    for rule_tokens, equip in _EXPLICIT_EQUIPMENT:
        if any(a in rule_tokens for alts in expanded for a in alts):
            pinned = equip
            break
    compat = _EQUIP_COMPAT.get(equipment)
    best = None
    semantic_mask = []
    for i, alts in enumerate(expanded):
        if not alts and _is_arabic_token(input_tokens[i]):
            semantic_mask.append(False)
        else:
            semantic_mask.append(any(a not in _EQUIPMENT_WORDS for a in alts))
    semantic_weight = 0.0
    for i, alts in enumerate(expanded):
        if semantic_mask[i]:
            semantic_weight += 0.5 if any(a in _MUSCLE_WORDS for a in alts) else 1.0
    if semantic_weight == 0:
        return None
    for entry in _lib():
        if compat is not None and entry["equipment"] not in compat:
            continue
        if pinned is not None and entry["equipment"] != pinned:
            continue
        matched_weight = 0.0
        for i, alts in enumerate(expanded):
            if not semantic_mask[i]:
                continue
            hit = any(_tokens_match(a, lt) for a in alts for lt in entry["tokens"])
            if hit:
                matched_weight += 0.5 if any(a in _MUSCLE_WORDS for a in alts) else 1.0
        coverage = matched_weight / semantic_weight
        if coverage < _COVERAGE_MIN:
            continue
        if matched_weight < 1 and not (
                semantic_weight <= 1 and matched_weight == semantic_weight
                and len(entry["tokens"]) <= 2):
            continue
        matched_idx = [any(_tokens_match(a, lt) for alts in expanded for a in alts)
                       for lt in entry["tokens"]]
        try:
            last_matched = len(matched_idx) - 1 - matched_idx[::-1].index(True)
        except ValueError:
            last_matched = -1
        extra_penalty = 0.0
        for idx, hit in enumerate(matched_idx):
            if hit:
                continue
            is_equip = entry["tokens"][idx] in _EQUIPMENT_WORDS
            is_prefix = idx < last_matched
            extra_penalty += (_EXTRA_SUFFIX_PENALTY if (is_equip or not is_prefix)
                             else _EXTRA_PREFIX_PENALTY)
        score = coverage * 10 - extra_penalty - len(entry["tokens"]) * 0.01
        if best is None or score > best["score"]:
            best = {"entry": entry, "score": score}
    if best is None:
        return None
    return {"slug": best["entry"]["slug"], "name": best["entry"]["name"],
            "category": best["entry"]["category"],
            "equipment": best["entry"]["equipment"]}


def exercise_slug_exists(slug):
    return any(e["slug"] == slug for e in exercises())


# ------------------------------------------------------------------ الأنظمة

def diet_systems():
    """الأنظمة الأربعة بتوزيعاتها الحرفية (بروتين/كارب/دهون)."""
    return {s["slug"]: {"nameAr": s.get("nameAr"), "nameEn": s.get("nameEn"),
                        "split": s["split"]} for s in matrix()["systems"]}


def diet_system_by_name_ar(name_ar):
    want = _norm_ar(name_ar)
    for s in matrix()["systems"]:
        if want in (_norm_ar(s.get("nameAr", "")), _norm_ar(s.get("nameArDef", ""))):
            return s
    return None


def diet_levels():
    return list(matrix()["diet_levels"])


# ------------------------------------------------- التحقق من أجوبة النموذج

_NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")


def extract_numbers(text):
    """كل الأرقام العشرية (مع فاصلة عربية/غربية) من نص — بلا تفسير."""
    t = str(text or "").replace("،", ",").replace("٫", ".")
    return [float(x) for x in _NUM_RE.findall(t)]


def numbers_within(text, expected, tol):
    """تطابق: هل تحتوي الأرقام المستخرجة كل قيمة متوقعة مرة واحدة على الأقل
    ضمن التسامح؟ التسامح عددي مفرد أو قائمة بقيمة لكل متوقع (بنمط tol_abs
    في المجسات: «2 5 5») — الترتيب لا يُشترط لكن الغياب فشل."""
    got = extract_numbers(text)
    if not isinstance(tol, (list, tuple)):
        tol = [tol] * len(expected)
    unused = list(got)
    misses = []
    for e, t in zip(expected, tol):
        e = float(e)
        tol_e = float(t)
        hit = next((g for g in unused if abs(g - e) <= tol_e), None)
        if hit is None:
            misses.append(e)
        else:
            unused.remove(hit)
    return {"pass": not misses, "got": got, "missing": misses}


def fabricated_numeric_exercise_ids(text):
    """اكتشاف المعرفات الرقمية المختلقة للتمارين (مثل «Bench Press (ID 1)») —
    مكتبة الموقع معرَّفة بالسلاگ حصرًا ولا تحتوي معرفات رقمية أصلًا، فأي
    «ID رقمي» في جواب تمرين اختراع يخالف قانون المطابقة الصادقة."""
    return re.findall(r"(?:ID|id|Id)\s*[:#=]?\s*(\d+)", str(text or ""))
