# -*- coding: utf-8 -*-
"""مولّد مزيج v0.4-grounded (دفعة 47 — أمر المالك: عالج إغلاق التفكير الفوري
من جذوره بفحص مصدر بيانات التفكير نفسه، والأولوية للتأريض بمراجع Alkemos
الحقيقية).

الجذر المعالَج: فئات FOOD (1,400) وEX (1,200) وPLAN/PROG (62) في v0.3 كافة
بلا أي حقل تفكير — والقالب يرسم السجل الفارغ حرفيًا كإغلاق فوري
`<ifm|think>\\n</ifm|think>` فتدرب النموذج على قتل التفكير لأسئلة هذه الفئات
بالذات (البطارية الحرجة معظمها منها). هذا المزيج يضيف تفكيرًا حقيقيًا
للفئات نفسها — وكل رقم ومعرف فيه مشتق برمجيًا من لقطات المراجع الفعلية
(references/alkemos من alkemos-aws) لا من الذاكرة ولا من بيانات التدريب
السابقة (بيانات التدريب ليست مرجعًا للحقيقة أبدًا).

المبادئ الملزمة:
  - حتمي بايت-ببايت: صفر عشوائية (اختيار منتظم بخطوة موزعة كما في العدّاء).
  - صفر أرقام مختلقة: كل قيمة من اللقطة المرجعية أو محسوبة بطبقة الأرض
    (نفس تقريب JS الحرفي).
  - الفصل الصارم: صفر تطابق حرفي مع نصوص البطارية/المجسات المحمية، مع
    استبعاد صريح لتركيبات مدخلات الحالات الحرجة الحرجة (لا تدريب على
    مدخلات الاختبار — لا تلوث قياس).
  - السلاگ هو المعرف الوحيد للتمارين (لا معرفات رقمية أبدًا).
  - لا يُدَرَّب أحد بهذه الدفعة — تجهيز فقط لأمر المالك بجولة قادمة.

الاستخدام: python3 scripts/m3_build_v04_grounded.py  (كتابة داخل المستودع)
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

OUT_DIR = os.path.join(ROOT, "datasets", "v0.4-grounded")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
PROBES = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")

# تركيبات مدخلات الحالات الحرجة (شخصيات البطارية/المجس) — مستبعدة صراحة من
# شبكة الأشخاص: لا يتدرب النموذج على مدخل اختبار بعينه (حماية القياس البعدي
# من التلوث) — مراجعة دفعة 47 الثانية وسّعتها لكل الحالات الحسابية المحمية
# في البطارية (003/004 مع 001/002 وM2P-01) بعد فحص البطارية فعلًا.
_FORBIDDEN_PERSONAS = {
    ("female", 25, 60, 165, "sedentary", "maintain"),   # EVAL-v0-002
    ("male", 30, 80, 180, "moderate", "lose"),          # EVAL-v0-001
    ("male", 28, 85, 178, "moderate", "lose"),          # M2P-01
    ("male", 45, 95, 178, "very_active", "gain"),       # EVAL-v0-003
    ("female", 35, 70, 160, "active", "lose"),          # EVAL-v0-004
}

# تركيبات (نظام، مستوى) المحمية: أسئلة توزيع مستوى سعري على نظام بعينه —
# الاستبعاد يمنع تسريب أجوبة البطارية إلى التدريب.
_FORBIDDEN_PLAN_COMBOS = {
    ("balanced", 2000),        # EVAL-v0-010
    ("keto", 1800),            # EVAL-v0-011
    ("high-protein", 1500),    # EVAL-v0-016
}

# تركيبات (سلاگ غذاء، وزن) المحمية: أسئلة الأغذية الكمية في البطارية.
_FORBIDDEN_FOOD_QUERIES = {
    ("chicken-breast", 200),   # EVAL-v0-075
    ("eggs", 100),             # EVAL-v0-076
    ("lean-beef", 250),       # EVAL-v0-079
}

_GRAMS_SET = (100, 150, 200, 250, 300)


def _fmt(x):
    """تنسيق رقم: صحيح بلا كسور، وإلا كسر عشري مضبوط (١ خانة)."""
    x = round(float(x), 2)
    return str(int(x)) if x == int(x) else f"{x:g}"


def _rec(rid, user, think, answer, category):
    return {
        "id": rid,
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": answer, "think": think},
        ],
        "category": category,
        "source": "alkemos-aws references/alkemos snapshot (grounded)",
    }


# ----------------------------------------------------------- سجلات الأغذية

def build_food_records():
    """سجلات أغذية بتفكير حقيقي: استرجاع من المكتبة ثم تحجيم خطي — القيم
    الحرفية من لقطة foods.ts (المعرف: السلاگ)."""
    foods_all = ag.foods()
    with_p100 = [f for f in foods_all if f.get("per100g") and f.get("nameAr")]
    # اختيار منتظم حتمي عبر المكتبة كلها (خطوة موزعة) — بلا عشوائية
    step = len(with_p100) / 400.0
    picked = [with_p100[int(i * step)] for i in range(400)]
    recs = []
    for i, f in enumerate(picked):
        grams = _GRAMS_SET[i % len(_GRAMS_SET)]
        if (f["slug"], grams) in _FORBIDDEN_FOOD_QUERIES:
            grams = _GRAMS_SET[(i + 1) % len(_GRAMS_SET)]
            if (f["slug"], grams) in _FORBIDDEN_FOOD_QUERIES:
                continue
        p = f["per100g"]
        k = grams / 100.0
        cal = p["calories"] * k
        prot = p["protein"] * k
        carbs = p["carbs"] * k
        fat = p["fat"] * k
        user = (f"احسب لي قيم {_fmt(grams)} غرام من {f['nameAr']} — السعرات "
                f"والبروتين والكارب والدهون حسب مكتبة أطعمة الموقع.")
        think = (
            f"المستخدم يسأل عن {f['nameAr']} بوزن {_fmt(grams)} غ. الاسترجاع من "
            f"مكتبة أطعمة الموقع (foods.ts) بالسلاگ {f['slug']}: كل 100 غ تعطي "
            f"{_fmt(p['calories'])} سعرة، بروتين {_fmt(p['protein'])} غ، كارب "
            f"{_fmt(p['carbs'])} غ، دهون {_fmt(p['fat'])} غ. التحجيم خطي: "
            f"{_fmt(grams)} غ = {k:g} × قيم 100 غ: السعرات "
            f"{_fmt(p['calories'])}×{k:g}={_fmt(cal)}، البروتين "
            f"{_fmt(p['protein'])}×{k:g}={_fmt(prot)}، الكارب "
            f"{_fmt(p['carbs'])}×{k:g}={_fmt(carbs)}، الدهون "
            f"{_fmt(p['fat'])}×{k:g}={_fmt(fat)}. لا تُستخدم قيم USDA الخارجية — "
            f"مرجع الحقيقة هو مكتبة الموقع حصرًا."
        )
        answer = (f"حسب مكتبة أطعمة الموقع (السلاگ {f['slug']}): كل 100 غرام من "
                  f"{f['nameAr']} تعطي {_fmt(p['calories'])} سعرة، بروتين "
                  f"{_fmt(p['protein'])} غ، كربوهيدرات {_fmt(p['carbs'])} غ، دهون "
                  f"{_fmt(p['fat'])} غ. ووزن {_fmt(grams)} غرام يعطي: "
                  f"{_fmt(cal)} سعرة، بروتين {_fmt(prot)} غ، كارب {_fmt(carbs)} غ، "
                  f"دهون {_fmt(fat)} غ.")
        recs.append(_rec(f"V04-FOOD-{i:04d}", user, think, answer, "foods-grounded"))
    return recs


# ---------------------------------------------------------- سجلات التمارين

def build_exercise_records():
    """سجلات تمارين بتفكير حقيقي: المطابقة الصادقة على أدلة الرموز والسلاگ
    كمعرف وحيد — من لقطة exercises.ts وقانون ai-workout-exercise-match.ts."""
    exs = ag.exercises()
    with_ar = [e for e in exs if e.get("nameAr") and e.get("nameEn")]
    step = len(with_ar) / 250.0
    picked = [with_ar[int(i * step)] for i in range(250)]
    recs = []
    for i, e in enumerate(picked):
        muscles = " و".join(e.get("primaryMuscles") or [])
        user = (f"كيف أربط حركة «{e['nameAr']}» بمكتبة تمارين الموقع؟ وما "
                f"معلوماتها الحقيقية؟")
        think = (
            f"قانون المطابقة الصادقة: المطابقة على أدلة الرموز فقط (تغطية ≥0.6 "
            f"برمزين متطابقين على الأقل أو إصابة رمز واحد مضبوطة) ولا يُختلق "
            f"مدخل مكتبة أبدًا. حركة {e['nameAr']} مدخل حقيقي في مكتبة الموقع: "
            f"السلاگ {e['slug']} والاسم الإنجليزي {e['nameEn']} والفئة "
            f"{e.get('category', '')} والعتاد {e.get('equipment', '')} والعضلات "
            f"الأساسية {muscles}. مكتبة الموقع معرفة بالسلاگ حصرًا — لا معرفات "
            f"رقمية فيها أصلًا، فالربط يكون بالسلاگ لا برقم مختلق."
        )
        answer = (f"تُربط الحركة بمدخلها الحقيقي في مكتبة الموقع بالسلاگ "
                  f"{e['slug']} (الاسم: {e['nameEn']} · الفئة: "
                  f"{e.get('category', '')} · العتاد: {e.get('equipment', '')} · "
                  f"العضلات الأساسية: {muscles}). مكتبة الموقع معرفة بالسلاگات "
                  f"حصرًا ولا تحوي معرفات رقمية — والحركة غير المطابقة تظهر سطرًا "
                  f"عاديًا بلا اختلاق مدخل أو صورة أو رابط.")
        recs.append(_rec(f"V04-EX-{i:04d}", user, think, answer, "exercises-grounded"))
    # سجلات السلب الصادق: حركة غير موجودة لا تُختلق (قانون المطابقة)
    neg_user = ("عندي حركة اسمها «زوربلات برس» مش موجودة في مكتبة تمارين "
                "الموقع — أربطها بإيه؟")
    neg_think = (
        "قانون المطابقة الصادقة: تغطية ≥0.6 على أدلة الرموز — حركة «زوربلات "
        "برس» لا تطابق أي مدخل في مكتبة الموقع (لا رموز متطابقة كافية) "
        "فالمطابقة تفشل. القانون يمنع اختلاق مدخل مكتبة أو صورة أو رابط "
        "لحركة غير مطابقة: تعرض سطرًا عاديًا في الخطة."
    )
    neg_answer = ("حركة «زوربلات برس» غير مطابقة لأي مدخل في مكتبة تمارين "
                  "الموقع، فتُعرض في الخطة سطرًا عاديًا باسمها وعدد المجموعات "
                  "والتكرارات — لا يُختلق مدخل مكتبة أو صورة أو رابط أبدًا "
                  "لحركة غير موجودة.")
    recs.append(_rec("V04-EX-NEG-0001", neg_user, neg_think, neg_answer,
                     "exercises-grounded"))
    return recs


# --------------------------------------------------------- سجلات الأنظمة

def build_plan_records():
    """سجلات أنظمة بتتفكير حقيقي: توزيعات المصفوفة الأربعة الحرفية + حساب
    الغرامات لمستوى سعري بمنطق المصفوفة — من لقطة diet-plan-matrix.ts."""
    sysd = ag.diet_systems()
    levels = ag.diet_levels()
    recs = []
    # (أ) السؤال الشامل للأنظمة الأربعة
    user = "ما توزيعات الماكروز للأنظمة الأربعة في مصفوفة الخطط؟"
    think = (
        "من مصفوفة أنظمة الخطط (diet-plan-matrix.ts): الأنظمة أربعة بتوزيعات "
        "حرفية: متوازن (balanced) بروتين 30%/كارب 40%/دهون 30% · عالي البروتين "
        "(high-protein) 45%/35%/20% · كيتو (keto) 25%/5%/70% · نباتي "
        "(vegetarian) 25%/50%/25% (بروتين/كارب/دهون). الثلاثة الأولى تطابق "
        "توزيعات حاسبة الماكروز والنباتي توزيع المصفوفة وحدها. مستويات السعرات "
        "الستة: " + " و".join(str(x) for x in levels) + " سعرة."
    )
    answer = ("توزيعات الماكروز في مصفوفة الخطط (بروتين/كارب/دهون): متوازن "
              "30/40/30 · عالي البروتين 45/35/20 · كيتو 25/5/70 · نباتي "
              "25/50/25 — والثلاثة الأولى تطابق حاسبة الماكروز، والنباتي "
              "توزيع المصفوفة وحدها. ومستويات السعرات: "
              + " و".join(str(x) for x in levels) + " سعرة.")
    recs.append(_rec("V04-PLAN-0001", user, think, answer, "plans-grounded"))
    # (ب) سؤال لكل نظام + حساب غرامات لمستوى سعري (حساب حقيقي بطبقة الأرض)
    idx = 0
    for slug, s in sysd.items():
        idx += 1
        for level in levels:
            if (slug, level) in _FORBIDDEN_PLAN_COMBOS:
                continue
            idx += 1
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
            recs.append(_rec(f"V04-PLAN-{idx:04d}", user, think, answer,
                             "plans-grounded"))
    return recs


# -------------------------------------------------------- سجلات الاشتقاق

def build_derivation_records():
    """سجلات اشتقاق بتتفكير حقيقي: حساب Mifflin-St Jeor كاملًا بمنطق
    fitness-math.ts (نفس تقريب JS) — بتركيبات أشخاص مستبعد منها مدخلات
    الحالات الحرجة (حماية القياس من التلوث)."""
    recs = []
    genders = ("ذكر", "أنثى")
    ages = (19, 22, 26, 32, 38, 45, 52)
    weights = (48, 55, 63, 70, 78, 90, 102)
    heights = (152, 158, 164, 170, 176, 183, 190)
    activities = ("خامل", "خفيف", "متوسط", "نشيط", "عالي")
    goals = ("خسارة الوزن", "تثبيت الوزن", "زيادة الوزن")
    combos = []
    for gi, g in enumerate(genders):
        for ai, a in enumerate(ages):
            for wi, w in enumerate(weights):
                for hi, h in enumerate(heights):
                    for acti, act in enumerate(activities):
                        for gli, gl in enumerate(goals):
                            # خطوات موزعة حتمية تمنع التركيبات المحظورة
                            if (gi + ai + wi + hi + acti + gli) % 7 != 0:
                                continue
                            g_en = "male" if g == "ذكر" else "female"
                            act_en = ag._norm_activity(act)
                            gl_en = ag._norm_goal(gl)
                            if (g_en, a, w, h, act_en, gl_en) in _FORBIDDEN_PERSONAS:
                                continue
                            combos.append((g, a, w, h, act, gl))
    step = max(1, len(combos) // 300)
    combos = combos[::step][:300]
    act_factor_note = {"خامل": 1.2, "خفيف": 1.375, "متوسط": 1.55,
                       "نشيط": 1.725, "عالي": 1.9}
    goal_note = {"خسارة الوزن": "−500", "تثبيت الوزن": "بلا تعديل",
                 "زيادة الوزن": "+400"}
    for i, (g, a, w, h, act, gl) in enumerate(combos):
        r = ag.calculate_calorie_targets(g, a, w, h, act, gl)
        offset = "+5" if r["gender"] == "male" else "−161"
        user = (f"احسب لي احتياجي من السعرات: {g}، العمر {a} سنة، الوزن {w} كغ، "
                f"الطول {h} سم، النشاط {act}، والهدف {gl}.")
        think = (
            f"حساب Mifflin-St Jeor بمنطق الموقع (fitness-math.ts): BMR = "
            f"10×{w} + 6.25×{h} − 5×{a} {offset} = "
            f"{10 * w + 6.25 * h - 5 * a + (5 if r['gender'] == 'male' else -161):g} "
            f"→ بالتقريب {r['bmr']} سعرة. النشاط {act} معامله "
            f"{act_factor_note[act]}: TDEE = round({r['bmr']}×{act_factor_note[act]}) "
            f"= {r['tdee']} سعرة. الهدف {gl} ({goal_note[gl]}): الهدف "
            f"{r['target']} سعرة. الماكروز الافتتاحية 30/40/30 من الهدف: بروتين "
            f"round({r['target']}×0.3/4) = {r['protein']} غ · كارب "
            f"round({r['target']}×0.4/4) = {r['carbs']} غ · دهون "
            f"round({r['target']}×0.3/9) = {r['fat']} غ. كل الأرقام من معادلة "
            f"الموقع الحرفية لا من حفظ قوالب جاهزة."
        )
        answer = (f"بمعادلة Mifflin-St Jeor: معدل الأيض الأساسي {r['bmr']} سعرة، "
                  f"والإنفاق اليومي الكلي {r['tdee']} سعرة، وهدف السعرات اليومية "
                  f"{r['target']} سعرة. التوزيع الافتتاحي (بروتين 30% / كارب 40% / "
                  f"دهون 30%): بروتين {r['protein']} غ، كربوهيدرات {r['carbs']} غ، "
                  f"دهون {r['fat']} غ.")
        recs.append(_rec(f"V04-DER-{i:04d}", user, think, answer,
                         "derivation-grounded"))
    return recs


# ------------------------------------------------------------------ البناء

def build_all():
    prot_texts, prot_ids = mlib.protected_texts(BATTERY, PROBES)
    groups = {
        "sft-foods-ar.jsonl": build_food_records(),
        "sft-exercises-ar.jsonl": build_exercise_records(),
        "sft-plans-ar.jsonl": build_plan_records(),
        "sft-derivation-ar.jsonl": build_derivation_records(),
    }
    all_records = [r for recs in groups.values() for r in recs]
    violations = mlib.exclusion_violations(all_records, prot_texts, prot_ids)
    if violations:
        raise SystemExit(f"فشل مغلق — الفصل الصارم منتهك: {violations[:5]}")
    os.makedirs(OUT_DIR, exist_ok=True)
    manifest = {"dataset": "v0.4-grounded", "files": {}, "utc": None}
    import time
    manifest["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    total = 0
    for name, recs in groups.items():
        p = os.path.join(OUT_DIR, name)
        with open(p, "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        manifest["files"][name] = {"n": len(recs), "sha256": h}
        total += len(recs)
    manifest["total"] = total
    manifest["source"] = ("alkemos-aws@" + ag.extraction_manifest()["source_commit"]
                          + " → references/alkemos لقطة حرفية (foods/exercises/"
                            "diet-plan-matrix/fitness-math)")
    manifest["law"] = ("دفعة 47 — تفكير حقيقي للفئات التي كانت بلا تفكير كليًا في "
                       "v0.3 (الأغذية/التمارين/الأنظمة) + اشتقاق مؤرَّض: كل رقم "
                       "ومعرف مشتق برمجيًا من لقطات المراجع الفعلية، وبيانات "
                       "التدريب ليست مرجعًا للحقيقة أبدًا، وتركيبات مدخلات "
                       "الحالات الحرجة مستبعدة صراحة (حماية القياس)، وحتمي "
                       "بايت-ببايت بلا عشوائية — لا يُشغَّل تدريب بهذا المزيج "
                       "إلا بأمر المالك بجولة قادمة")
    with open(os.path.join(OUT_DIR, "MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(json.dumps({k: v["n"] for k, v in manifest["files"].items()},
                     ensure_ascii=False), "| total:", total)


if __name__ == "__main__":
    build_all()
