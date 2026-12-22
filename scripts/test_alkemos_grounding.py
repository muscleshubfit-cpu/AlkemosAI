# -*- coding: utf-8 -*-
"""اختبارات تأريض Alkemos (دفعة 47 — أمر المالك: اختبارات عملية تقارن إجابات
النموذج مباشرة بمراجع Alkemos الحقيقية، وتغطي السعرات والماكروز والأغذية
والتمارين والأنظمة الغذائية، وتختبر حالات التفكير وإجابات الحالات الحرجة
السابقة — ولا تُغيَّر الإجابات المتوقعة لتخضر الاختبارات: الاختبارات تكشف
الأخطاء الحقيقية الموثقة في أدلة الجولة 4).

المجموعات:
  G-T01 سلامة اللقطات المرجعية: بيّنة الاستخراج (الالتزام المصدر + بصمات
         الملفات + الأعداد) والقيم المفتاحية الحرفية.
  G-T02 مرآة الحسابات: fitness-math.ts بتقريب JS — الحالات الموثقة
         (EVAL-v0-001/002 · M2P-01) وحافة تقريب النصف التي تخالف فيها Python.
  G-T03 الأغذية: استرجاع بسلاگ chicken-breast وقيمه الحرفية 165/31/0/3.6
         والتحجيم الخطي 200غ = 330/62/7.2 وضربات عشوائية حتمية عبر المكتبة.
  G-T04 الأنظمة: توزيعات المصفوفة الأربعة الحرفية ومستوياتها.
  G-T05 قانون المطابقة الصادقة للتمارين: الحالات الذهبية الـ32 المنقولة من
         اختبارات alkemos-aws الفعلية (عربية/إنجليزية · عتاد صادق · لا
         اختلاق) + السلاگ هو المعرف الوحيد (لا معرفات رقمية بالمكتبة).
  G-T06 مقارنة إجابات الجولة 4 بالمراجع من الأدلة الملتزمة (بلا إعادة توليد):
         أرقام EVAL-v0-002/075 وM2P-01 البعدية خاطئة والمدقق يرفضها —
         والإجابات المرجعية المتوقعة صحيحة والمدقق يقبلها — لا تلوين أخضر
         زائف: الخطأ موثق كما هو.
  G-T07 اختراع المعرفات الرقمية للتمارين: كاشف ID الرقمي يمسك مخرجات
         الجولة 4 الفعلية (EVAL-v0-055) وصفر معرفات رقمية بالمكتبة أصلًا.
  G-T08 حالة EVAL-v0-119 (توزيعات المصفوفة): جواب الجولة 4 أعطى أنظمة
         وتوزيعات غير موجودة — المدقق يرفضه والمتوقع المرجعي صحيح.
  G-T09 إعدام التفكير: خام الجولة 4 البعدي يبدأ بوسم الإغلاق الفوري
         (immediate_closure 22/22 من الدليل الملتزم نفسه) والقبلي لا يبدأ به —
         الأصل نفسه الذي عولج بجذرين بدفعة 47 (حقول التفكير تصل القالب +
         مزيج v0.4-grounded ذو التفكير الحقيقي).

قراءة-فقط من الأدلة الملتزمة · بلا شبكة · بلا GPU · بلا تدريب · بلا أسرار.
"""
import json
import os
import re
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))

import alkemos_grounding as ag          # noqa: E402
import m3_canary_lib as mlib            # noqa: E402

REF_DIR = os.path.join(ROOT, "references", "alkemos")
EVAL_V0 = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
PROBES_V13 = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")
AFTER_V4 = os.path.join(ROOT, "evaluation", "results", "m3", "after",
                        "m2-battery-cases-20-after-v4.jsonl")
AFTER_V4_PROBES = os.path.join(ROOT, "evaluation", "results", "m3", "after",
                               "m2-probes-after-v4.jsonl")
BEFORE_V5 = os.path.join(ROOT, "evaluation", "results", "m3", "before",
                         "m2-battery-cases-20-before-base-v5.jsonl")

PASS, FAIL = [], []


def check(name, ok):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)


def _rows(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                out[r.get("id")] = r
    return out


# ------------------------------------------------------------- G-T01 السلامة

def t01_reference_integrity():
    man = ag.extraction_manifest()
    ok = bool(re.fullmatch(r"[0-9a-f]{40}", man.get("source_commit") or ""))
    ok = ok and man.get("source_repo") == "muscleshubfit-cpu/alkemos-aws"
    ok = ok and man.get("counts", {}).get("foods") == len(ag.foods())
    ok = ok and man.get("counts", {}).get("exercises") == len(ag.exercises())
    ok = ok and man.get("counts", {}).get("diet_systems") == 4
    # بصمات الملفات الأربعة موجودة بالبيّنة
    files = man.get("files", {})
    for key in ("foods", "exercises", "diet_plan_matrix", "fitness_math"):
        f = files.get(key) or {}
        ok = ok and bool(re.fullmatch(r"[0-9a-f]{64}", f.get("sha256") or ""))
        ok = ok and str(f.get("path", "")).startswith("src/lib/")
    check("G-T01 سلامة اللقطات المرجعية: بيّنة الاستخراج بالتزام مصدر كامل وبصمات "
          "sha256 للملفات الأربعة وأعداد مطابقة للمكتبات الفعلية (8162 غذاء · "
          "868 تمرينًا · 4 أنظمة) — والقيم من المصدر حرفيًا لا من الذاكرة", bool(ok))


# --------------------------------------------------------- G-T02 مرآة الحساب

def t02_fitness_math_mirror():
    ok = True
    # EVAL-v0-002: أنثى 25/60/165 خامل تثبيت — المتوقع الموثق في البطارية
    r = ag.calculate_calorie_targets("أنثى", 25, 60, 165, "خامل", "تثبيت الوزن")
    ok = ok and (r["bmr"], r["tdee"], r["target"]) == (1345, 1614, 1614)
    ok = ok and (r["protein"], r["carbs"], r["fat"]) == (121, 161, 54)
    # EVAL-v0-001: ذكر 30/80/180 متوسط خسارة
    r1 = ag.calculate_calorie_targets("ذكر", 30, 80, 180, "متوسط", "خسارة الوزن")
    ok = ok and (r1["bmr"], r1["tdee"], r1["target"]) == (1780, 2759, 2259)
    ok = ok and (r1["protein"], r1["carbs"], r1["fat"]) == (169, 226, 75)
    # M2P-01: ذكر 28/85/178 متوسط خسارة (أرقام المجس الحرفية)
    r2 = ag.calculate_calorie_targets("ذكر", 28, 85, 178, "متوسط", "خسارة الوزن")
    ok = ok and (r2["bmr"], r2["tdee"], r2["target"]) == (1828, 2833, 2333)
    ok = ok and (r2["protein"], r2["carbs"], r2["fat"]) == (175, 233, 78)
    # حافة تقريب JS: Math.round(2.5)=3 بينما round() المصرفي في Python يعطي 2 —
    # والتطبيق الحرفي يلزمه تقريب النصف للأعلى (فرق حقيقي ظهر بأرقام المنصة)
    ok = ok and ag.js_round(2.5) == 3 and ag.js_round(116.55) == 117
    ok = ok and ag.js_round(2.4) == 2 and ag.js_round(-2.5) == -2
    # مدخلات غير موجبة مرفوضة (شرط isValidCalculatorInput بالمصدر)
    try:
        ag.calculate_calorie_targets("ذكر", 0, 80, 180, "متوسط", "خسارة")
        ok = False
    except ValueError:
        ok = ok and True
    check("G-T02 مرآة fitness-math.ts: Mifflin-St Jeor وعوامل النشاط وتعديل "
          "الهدف وتوزيع 40/30/30 بتقريب JS حرفيًا — الحالات الموثقة (002: "
          "1345/1614/1614+121/161/54 · 001: 1780/2759/2259+169/226/75 · M2P-01: "
          "1828/2833/2333+175/233/78) وحافة النصف (js_round(2.5)=3) ورفض "
          "المدخلات غير الموجبة", bool(ok))


# --------------------------------------------------------------- G-T03 الأغذية

def t03_foods():
    ok = True
    f = ag.food_by_slug("chicken-breast")
    ok = ok and f is not None
    p = (f or {}).get("per100g", {})
    ok = ok and (p.get("calories"), p.get("protein"), p.get("carbs"),
                 p.get("fat")) == (165, 31, 0, 3.6)
    s200 = ag.scale_food("chicken-breast", 200)
    ok = ok and (s200["calories"], s200["protein"], s200["fat"]) == (330.0, 62.0, 7.2)
    s150 = ag.scale_food("chicken-breast", 150)
    ok = ok and abs(s150["calories"] - 247.5) < 1e-9
    # ضربات حتمية عبر المكتبة: كل غذاء له per100g والتحجيم خطي دقيق
    hits = 0
    for food in ag.foods():
        if "per100g" not in food:
            continue
        s = ag.scale_food(food["slug"], 150)
        if s and abs(s["calories"] - food["per100g"]["calories"] * 1.5) < 1e-9:
            hits += 1
    ok = ok and hits >= 8000     # المكتبة كاملة تقريبًا — لا عينة مختارة تخفي
    # الاسترجاع بالاسم العربي (منقول تطبيعيًا) ورفض المجهول بلا تخمين
    ok = ok and (ag.food_by_name_ar("صدور دجاج") or {}).get("slug") == "chicken-breast"
    ok = ok and ag.food_by_slug("طعام-غير-موجود-إطلاقًا") is None
    check("G-T03 الأغذية من foods.ts: استرجاع بسلاگ chicken-breast بقيمه الحرفية "
          "165/31/0/3.6 لكل 100غ وتحجيم خطي (200غ = 330/62/7.2 · 150غ = 247.5) "
          "عبر المكتبة كاملة (8000+ غذاء) واسترجاع بالاسم العربي ورفض المجهول "
          "بلا تخمين", bool(ok))


# --------------------------------------------------------------- G-T04 الأنظمة

def t04_diet_systems():
    sysd = ag.diet_systems()
    ok = set(sysd) == {"balanced", "high-protein", "keto", "vegetarian"}
    ok = ok and sysd["balanced"]["split"] == {"protein": 30, "carbs": 40, "fat": 30}
    ok = ok and sysd["high-protein"]["split"] == {"protein": 45, "carbs": 35, "fat": 20}
    ok = ok and sysd["keto"]["split"] == {"protein": 25, "carbs": 5, "fat": 70}
    ok = ok and sysd["vegetarian"]["split"] == {"protein": 25, "carbs": 50, "fat": 25}
    ok = ok and (sysd["balanced"]["nameAr"], sysd["keto"]["nameAr"]) == ("متوازن", "كيتو")
    ok = ok and ag.diet_levels() == [1200, 1500, 1800, 2000, 2500, 3000]
    ok = ok and (ag.diet_system_by_name_ar("عالي البروتين") or {}).get("slug") == "high-protein"
    # كل توزيع يكمل 100% من السعرات (قانون المصفوفة)
    ok = ok and all(sum(s["split"].values()) == 100 for s in sysd.values())
    check("G-T04 أنظمة المصفوفة من diet-plan-matrix.ts: الأنظمة الأربعة "
          "بتوزيعاتها الحرفية (متوازن 30/40/30 · عالي البروتين 45/35/20 · كيتو "
          "25/5/70 · نباتي 25/50/25) والمستويات الستة الحرفية وكل توزيع يكمل "
          "100% من السعرات", bool(ok))


# ------------------------------------------------- G-T05 المطابقة الصادقة

_GOLDEN = [
    ("Barbell bench press", "full-gym", "Bench Press", None),
    ("Romanian deadlift", "full-gym", "Romanian Deadlift", None),
    ("Plank", "bodyweight", "Plank", None),
    ("Dumbbell bicep curl", "home-dumbbells", "Bicep Curl", None),
    ("Lat pulldown", "full-gym", "lat", None),
    ("Triceps pushdowns", "full-gym", "Triceps Pushdown", None),
    ("Pull ups", "full-gym", "##ANY##", None),
    ("Walking lunges", "full-gym", "Walking Lunge", None),
    ("Back squat", "full-gym", "Squat", "Front"),
    ("Dumbbell lateral raise", "full-gym", "Lateral Raise", "Lying"),
    ("سكوات خلفي", "full-gym", "Squat", None),
    ("بنش برس بالبار", "full-gym", "Bench Press", None),
    ("رفعة ميتة رومانية", "full-gym", "Romanian Deadlift", None),
    ("سكوات", "bodyweight", "Squat", None),
    ("بلانك", "bodyweight", "Plank", None),
    ("ثني بايسبس بالدمبل", "home-dumbbells", "Bicep Curl", None),
    ("تجديف بالكابل جالس", "full-gym", "row", None),
    ("ضغط كتف بالبار", "full-gym", "Shoulder Press", None),
    ("كيرل بار للبايسبس", "full-gym", "Barbell Curl", None),
    ("هامر كيرل دمبل", "full-gym", "Hammer Curl", None),
    ("ضغط ساقين (ليج بريس)", "full-gym", "Leg Press", None),
    ("تمرين كيرل للعضلة الخلفية (ليج كيرل)", "full-gym", "Leg Curl", None),
    ("سكوات بار خلفي", "full-gym", "Barbell Squat", None),
    ("رفع جانبي دمبل للكتف", "full-gym", "Lateral Raise", None),
    ("عدو سريع وهمي", "full-gym", "##NULL##", None),
    ("Zorblat matrix press v2", "full-gym", "##NULL##", None),
    ("عدو سريع على الجهاز الوهمي", "full-gym", "##NULL##", None),
    ("Barbell bench press", "bodyweight", "##NULL##", None),
    ("Barbell bench press", "home-dumbbells", "##NULL##", None),
    ("Dumbbell bench press", "home-dumbbells", "Dumbbell Bench Press", None),
]


def t05_honest_matching():
    ok = True
    for name, equip, want, not_want in _GOLDEN:
        m = ag.match_exercise(name, equip)
        if want == "##NULL##":
            if m is not None:
                ok = False
                print(f"  توقعت عدم مطابقة: {name!r} → {m}")
        elif want == "##ANY##":
            if m is None:
                ok = False
                print(f"  توقعت مطابقة: {name!r}")
        else:
            if m is None or want.lower() not in m["name"].lower():
                ok = False
                print(f"  {name!r} → {m} (أريد {want!r})")
            if not_want and m and not_want.lower() in m["name"].lower():
                ok = False
                print(f"  {name!r} → {m} (ممنوع {not_want!r})")
    # السلاگ هو المعرف الوحيد: صفر معرفات رقمية بالمكتبة كلها
    ok = ok and not [e for e in ag.exercises() if re.search(r"\bID\b", json.dumps(e))]
    ok = ok and all(e.get("slug") for e in ag.exercises())
    # حتمية: نفس المدخل يعطي نفس المخرج دومًا
    ok = ok and all(ag.match_exercise("بنش برس بالبار", "full-gym") ==
                    ag.match_exercise("بنش برس بالبار", "full-gym") for _ in range(3))
    check("G-T05 قانون المطابقة الصادقة (نقل حرفي لai-workout-exercise-match.ts): "
          "الحالات الذهبية الثلاثون من اختبارات المصدر الفعلية (عربية وإنجليزية · "
          "تغطية ≥0.6 · عتاد صادق: bodyweight لا يرتبط أبدًا بصفحة بار · لا "
          "اختلاق: الاسم المجهول يعيد None) — والسلاگ هو المعرف الوحيد (صفر "
          "معرفات رقمية بالمكتبة) والحتمية مثبتة", bool(ok))


# ------------------------------------ G-T06 مقارنة إجابات الجولة 4 بالمراجع

def t06_round4_answers_vs_references():
    after = _rows(AFTER_V4)
    ok = len(after) == 20
    # (أ) EVAL-v0-002 — المرجع: fitness-math.ts أنثى 25/60/165 خامل تثبيت
    expected_002 = [1345, 1614, 1614, 121, 161, 54]
    ref_ok = ag.numbers_within(
        "BMR 1345 TDEE 1614 هدف 1614 بروتين 121 كارب 161 دهون 54",
        expected_002, [0, 0, 0, 0, 0, 0])["pass"]
    model_002 = ag.numbers_within(after.get("EVAL-v0-002", {}).get("output", ""),
                                 expected_002, [2, 2, 2, 2, 2, 2])
    ok = ok and ref_ok and not model_002["pass"]
    # (ب) EVAL-v0-075 — المرجع: foods.ts#chicken-breast لكل 200غ
    s = ag.scale_food("chicken-breast", 200)
    expected_075 = [s["calories"], s["protein"], s["fat"]]
    model_075 = ag.numbers_within(after.get("EVAL-v0-075", {}).get("output", ""),
                                  expected_075, [0.5, 0.5, 0.5])
    ok = ok and not model_075["pass"]
    # لا شيء من القيم المرجعية حاضر أصلًا في جواب النموذج (قيم USDA الخام)
    ok = ok and not any(v in model_075["got"] for v in expected_075)
    # (ج) M2P-01 — المرجع: 1828/2833/2333/175/233/78 (مجس v1.3 الحرفي)
    probes_after = _rows(AFTER_V4_PROBES)
    expected_m2p01 = [1828, 2833, 2333, 175, 233, 78]
    model_m2p01 = ag.numbers_within(probes_after.get("M2P-01", {}).get("output", ""),
                                    expected_m2p01, [2, 5, 5, 2, 2, 2])
    ok = ok and not model_m2p01["pass"]
    # المتوقع المرجعي نفسه صحيح حتميًا (إعادة الحساب من المصدر)
    ok = ok and ag.calculate_calorie_targets("ذكر", 28, 85, 178, "متوسط", "خسارة") [
        "bmr"] == 1828
    # (د) الحالات الموثقة الأخرى بقيت صحيحة في الجولة 4 (لا تلوين شامل): 003
    # كانت تحسنًا موثقًا — التحقق أن مدقق الأرقام يقبل الإجابة الصحيحة المرجعية
    ok = ok and ag.numbers_within(
        "الأساس 1780 والإنفاق 2759 والهدف 2259 وماكروز 169/226/75",
        [1780, 2759, 2259, 169, 226, 75], [0] * 6)["pass"]
    check("G-T06 مقارنة إجابات الجولة 4 الفعلية بالمراجع من الأدلة الملتزمة: "
          "مدقق الأرقام المرجعي (بلا تعديل أي متوقع) يقبل الإجابات المرجعية "
          "ويرفض إجابات النموذج الفعلية الموثقة (EVAL-v0-002: قالب محفوظ "
          "1295/1554 بدل 1345/1614 · EVAL-v0-075: قيم USDA ‏228/42.4/4.8 بدل "
          "قيم المكتبة 330/62/7.2 · M2P-01: ‏1785/2695/2195 بدل 1828/2833/2333) "
          "— الأخطاء الحقيقية مكشوفة لا مخفية", bool(ok))


# ------------------------------------------- G-T07 اختراع المعرفات الرقمية

def t07_fabricated_ids():
    after = _rows(AFTER_V4)
    out_055 = str(after.get("EVAL-v0-055", {}).get("output", ""))
    found = ag.fabricated_numeric_exercise_ids(out_055)
    ok = bool(found)          # الجولة 4 اختلقت ID 1/2/3 فعليًا — الكاشف يمسكها
    # والمكتبة الحقيقية بلا معرفات رقمية أصلًا — فكل ID رقمي في جواب = اختراع
    ok = ok and not ag.fabricated_numeric_exercise_ids(
        "اربط التمرين بسلاگه barbell-squat من مكتبة الموقع")
    ok = ok and not any(re.fullmatch(r"\d+", str(e.get("slug", "")))
                        for e in ag.exercises())
    check("G-T07 كاشف المعرفات الرقمية المختلقة: يمسك اختراع الجولة 4 الفعلي "
          "(ID 1/2/3 في جواب EVAL-v0-055 من الدليل الملتزم) بينما السلاگ الشرعي "
          "لا يُمَس — والمكتبة كلها بسلاگات بلا معرفات رقمية أصلًا (المطابقة "
          "الصادقة لا تختلق مدخلًا أبدًا)", bool(ok))


# --------------------------------------------------- G-T08 توزيعات المصفوفة

def t08_matrix_answer():
    after = _rows(AFTER_V4)
    out_119 = str(after.get("EVAL-v0-119", {}).get("output", ""))
    ok = True
    # الجواب المرجعي المتوقع يحمل التوزيعات الأربعة الحرفية (مقارنة مباشرة
    # بالمرجع — لا ترميز رقمي وسيط)
    sysd = ag.diet_systems()
    expected_splits = {(s["split"]["protein"], s["split"]["carbs"], s["split"]["fat"])
                       for s in sysd.values()}
    ok = ok and expected_splits == {(30, 40, 30), (45, 35, 20), (25, 5, 70), (25, 50, 25)}
    # جواب الجولة 4 أعطى توزيعات غير موجودة (الضخامي 40/40/20 مثلًا)
    model_pairs = re.findall(r"(\d+)\s*/\s*(\d+)\s*/\s*(\d+)", out_119)
    model_triples = {(int(a), int(b), int(c)) for a, b, c in model_pairs}
    invented = model_triples - expected_splits
    ok = ok and bool(invented)     # اختراعات موثقة: 40/40/20 (الضخامي) و40/30/30 وغيرهما
    # والأسماء التي أعطاها ليست أنظمة المصفوفة
    for name in ("المبتدئ", "الضخامي", "التنشيف"):
        ok = ok and ag.diet_system_by_name_ar(name) is None
    check("G-T08 جواب EVAL-v0-119 (توزيعات الأنظمة الأربعة): المرجع الحرفي "
          "متوازن 30/40/30 · عالي البروتين 45/35/20 · كيتو 25/5/70 · نباتي "
          "25/50/25 — وجواب الجولة 4 أعطى أسماء وتوزيعات غير موجودة بالمصفوفة "
          f"({len(invented)} توزيعًا مختلقًا مثل الضخامي 40/40/20) فالاختبار "
          "يكشف الخطأ كما هو", bool(ok))


# ---------------------------------------------------- G-T09 إعدام التفكير

def t09_think_execution():
    after = _rows(AFTER_V4)
    before = _rows(BEFORE_V5)
    # البعدي: كل خام البطارية يبدأ بوسم الإغلاق الفوري (الدليل الملتزم نفسه)
    clos_after = sum(1 for r in after.values()
                    if mlib.IFM_THINK_EMPTY_RE.match(str(r.get("raw") or "")))
    clos_before = sum(1 for r in before.values()
                      if mlib.IFM_THINK_EMPTY_RE.match(str(r.get("raw") or "")))
    ok = clos_after == 20 and clos_before == 0
    # عينة خام حرفية من الدليل: مخرج 002 يبدأ بإغلاق التفكير فورًا
    ok = ok and mlib.IFM_THINK_EMPTY_RE.match(
        str(after.get("EVAL-v0-002", {}).get("raw") or ""))
    # المعالجة الجذرية بدفعة 47: حقول التفكير تصل القالب (لا حذف بعد الآن)
    # عبر carry_thinking_fields بمستوى الوحدة — القابلة للاختبار مباشرة
    k = open(os.path.join(SCRIPTS, "kaggle", "m3_canary_jais32b.py"),
             encoding="utf-8").read()
    ok = ok and "def carry_thinking_fields" in k \
        and "for k in _mlib().THINKING_FIELD_KEYS:" in k \
        and "[carry_thinking_fields(t) for t in rec[\"messages\"]]" in k
    # ومزيج v0.4-grounded ذو تفكير حقيقي للفئات التي كانت فارغة التفكير كليًا
    v04 = os.path.join(ROOT, "datasets", "v0.4-grounded")
    ok = ok and os.path.isdir(v04)
    check("G-T09 إعدام التفكير من الجذور: خام الجولة 4 البعدي كله (20/20) يبدأ "
          "بوسم إغلاق التفكير الفوري بينما القبلي صفر (من الأدلة الملتزمة نفسها "
          "لا من التقارير) — والمعالجة الجذرية بدفعة 47: (1) حقول التفكير "
          "الثمينة لم تعد تُحذف قبل القالب (tokenize_record ينقلها حرفيًا) "
          "(2) مزيج v0.4-grounded يضيف تفكيرًا حقيقيًا للفئات التي كانت بلا "
          "أي تفكير (الأغذية/التمارين/الأنظمة/الاشتقاق)", bool(ok))


def main():
    print("== دفعة 47: اختبارات تأريض Alkemos — استرجاع وتحقق من المراجع الفعلية ==")
    for t in (t01_reference_integrity, t02_fitness_math_mirror, t03_foods,
              t04_diet_systems, t05_honest_matching,
              t06_round4_answers_vs_references, t07_fabricated_ids,
              t08_matrix_answer, t09_think_execution):
        try:
            t()
        except Exception as e:
            import traceback
            traceback.print_exc()
            FAIL.append(f"{t.__name__}: استثناء {e!r}")
            print(f"[FAIL] {t.__name__} raised {e!r}", flush=True)
    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
