# -*- coding: utf-8 -*-
"""اختبارات مزيج v0.5-grounded (دفعة 51 — أمر المالك: معالجة جذور فشل
الجولة 5 في بنية البيانات): الحتمية بايت-ببايت · كل سجل ذو تفكير حقيقي ·
الأرقام مشتقة حرفيًا من طبقة الأرض (عربي وإنجليزي وBMI وغذاء وأنظمة
وتوزيع-على-نظام) · السلاگ معرفًا وحيدًا · الفصل الصارم بشبكة أشخاص موسعة
(005/006) وأزواج BMI — وفوقها فحوص الجذور الخمسة: (1) مجموعات جزئية
متسلسلة في كل تفكير اشتقاق (لا جمع متعدد الحدود ذهنيًا) · (2) تنوع صيغ
الاستدلال والختومات (علاج التلوث الأسلوبي الموثق) · (3) توازن لغوي
بسجلات إنجليزية · (4) سجلات BMI بفئات WHO المثبتة وسجلات توزيع بنسب
وغرامات معًا · (5) عينة طبية معتمدة من v0.2 بإطار YMYL آمن.

قراءة-فقط · بلا شبكة · بلا GPU · بلا تدريب · بلا أسرار.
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

DS = os.path.join(ROOT, "datasets", "v0.5-grounded")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
PROBES = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")
FILES = ("sft-derivation-ar.jsonl", "sft-derivation-en.jsonl", "sft-bmi-ar.jsonl",
         "sft-exercises-ar.jsonl", "sft-foods-ar.jsonl", "sft-plans-ar.jsonl",
         "sft-medical-ar.jsonl")

PASS, FAIL = [], []


def check(name, ok):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)


def _rows(name):
    out = []
    with open(os.path.join(DS, name), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(json.loads(line))
    return out


def t01_manifest_and_determinism():
    man = json.load(open(os.path.join(DS, "MANIFEST.json"), encoding="utf-8"))
    ok = man.get("dataset") == "v0.5-grounded"
    ok = ok and man.get("total") == sum(v["n"] for v in man["files"].values())
    import hashlib
    for name, meta in man["files"].items():
        p = os.path.join(DS, name)
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        ok = ok and h == meta["sha256"]
        ok = ok and len(_rows(name)) == meta["n"]
    ok = ok and man.get("total") == 1184
    # سقف الفئة 40% (قانون مزيج v0.2 المعتمد)
    for name, meta in man["files"].items():
        if meta["n"] / man["total"] > 0.40:
            ok = False
            print(f"  فئة تتجاوز السقف: {name}")
    # إعادة التوليد حتمية بايت-ببايت
    import m3_build_v05_grounded as gen
    rebuilt = {
        "sft-derivation-ar.jsonl": gen.build_derivation_ar_records(),
        "sft-derivation-en.jsonl": gen.build_derivation_en_records(),
        "sft-bmi-ar.jsonl": gen.build_bmi_ar_records(),
        "sft-exercises-ar.jsonl": gen.build_exercise_records(),
        "sft-foods-ar.jsonl": gen.build_food_records(),
        "sft-plans-ar.jsonl": gen.build_plan_records(),
        "sft-medical-ar.jsonl": gen.build_medical_records(),
    }
    for name, recs in rebuilt.items():
        fresh = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs)
        committed = open(os.path.join(DS, name), encoding="utf-8").read()
        if fresh != committed:
            ok = False
            print(f"  حتمية مكسورة: {name}")
    check("V05-T01 بيّنة المزيج وحتميته: MANIFEST ببصمات مطابقة (1184 سجلًا "
          "بسبع فئات كلها ≤40%) وإعادة التوليد تطابق الملفات الملتزمة "
          "بايت-ببايت (صفر عشوائية)", bool(ok))


def t02_all_records_have_real_thinking():
    ok = True
    n_total = 0
    for name in FILES:
        for r in _rows(name):
            n_total += 1
            th = ""
            for m in r["messages"]:
                if m.get("role") == "assistant":
                    th = str(m.get("think", "") or "")
            if len(th.strip()) < 80:
                ok = False
                print(f"  تفكير فارغ/هزيل: {r.get('id')}")
    ok = ok and n_total == 1184
    check(f"V05-T02 كل سجلات المزيج ({n_total}) ذات تفكير حقيقي غير فارغ — "
          "بما فيها الطبية المنقولة من v0.2", bool(ok))


def t03_numbers_derived_from_references():
    ok = True
    # (أ) الاشتقاق العربي: يعاد حسابه من fitness-math
    n_der = 0
    for r in _rows("sft-derivation-ar.jsonl"):
        u = r["messages"][0]["content"]
        m = re.search(
            r"(ذكر|أنثى)، العمر (\d+) سنة، الوزن (\d+) كغ، الطول (\d+) سم، "
            r"النشاط (خامل|خفيف|متوسط|نشيط|عالي)، والهدف (خسارة الوزن|تثبيت الوزن|زيادة الوزن)", u)
        if not m:
            ok = False
            print(f"  سجل اشتقاق بلا مدخل قابل للحساب: {r['id']}")
            continue
        n_der += 1
        res = ag.calculate_calorie_targets(m.group(1), int(m.group(2)),
                                           int(m.group(3)), int(m.group(4)),
                                           m.group(5), m.group(6))
        ans = r["messages"][1]["content"]
        exp = ag.numbers_within(ans, [res["bmr"], res["tdee"], res["target"],
                                      res["protein"], res["carbs"], res["fat"]],
                                [0] * 6)
        if not exp["pass"]:
            ok = False
            print(f"  جواب اشتقاق يخالف المرجع: {r['id']} — {exp['missing']}")
    ok = ok and n_der == 300
    # (ب) الاشتقاق الإنجليزي: يعاد حسابه بنفس المعادلة
    n_en = 0
    for r in _rows("sft-derivation-en.jsonl"):
        u = r["messages"][0]["content"]
        m = re.search(
            r"I'm a (\d+)-year-old (male|female), (\d+) kg, (\d+) cm, "
            r"(sedentary|light|moderate|active|very active) lifestyle, looking "
            r"to (lose|maintain|gain) weight", u)
        if not m:
            ok = False
            print(f"  سجل EN بلا مدخل قابل للحساب: {r['id']}")
            continue
        n_en += 1
        goal_ar = {"lose": "خسارة الوزن", "maintain": "تثبيت الوزن",
                   "gain": "زيادة الوزن"}[m.group(6)]
        res = ag.calculate_calorie_targets(m.group(2), int(m.group(1)),
                                           int(m.group(3)), int(m.group(4)),
                                           m.group(5), goal_ar)
        ans = r["messages"][1]["content"]
        exp = ag.numbers_within(ans, [res["bmr"], res["tdee"], res["target"],
                                      res["protein"], res["carbs"], res["fat"]],
                                [0] * 6)
        if not exp["pass"]:
            ok = False
            print(f"  جواب EN يخالف المرجع: {r['id']} — {exp['missing']}")
    ok = ok and n_en == 200
    # (ج) BMI: يعاد حسابه بالتقريب الحرفي وتصنيفه على حدود WHO
    n_bmi = 0
    for r in _rows("sft-bmi-ar.jsonl"):
        u = r["messages"][0]["content"]
        m = re.search(r"وزني (\d+) كغ وطولي (\d+) سم", u)
        if not m:
            ok = False
            print(f"  سجل BMI بلا مدخل: {r['id']}")
            continue
        n_bmi += 1
        w, h = int(m.group(1)), int(m.group(2))
        bmi = ag.js_round(w / (h / 100.0) ** 2)
        a = r["messages"][1]["content"]
        if not ag.numbers_within(a, [bmi], [0])["pass"]:
            ok = False
            print(f"  BMI يخالف الحساب: {r['id']}")
        if not re.search(r"18\.5–24\.9|25–29\.9|30 فأكثر|أقل من 18\.5", a):
            ok = False
            print(f"  BMI بلا فئات WHO: {r['id']}")
    ok = ok and n_bmi == 40
    # (د) الأغذية: القيم الحرفية والتحجيم الخطي
    for r in _rows("sft-foods-ar.jsonl"):
        a = r["messages"][1]["content"]
        slug = re.search(r"السلاگ ([a-z0-9-]+)\)", a)
        u = r["messages"][0]["content"]
        grams = re.search(r"قيم (\d+) غرام", u)
        if not slug or not grams:
            ok = False
            print(f"  سجل غذاء بلا سلاگ/وزن: {r['id']}")
            continue
        f = ag.food_by_slug(slug.group(1))
        s = ag.scale_food(slug.group(1), int(grams.group(1)))
        if f is None or s is None:
            ok = False
            continue
        want = ag.numbers_within(a, [s["calories"], s["protein"], s["carbs"],
                                     s["fat"], f["per100g"]["calories"]],
                                 [0.01, 0.01, 0.01, 0.01, 0.01])
        if not want["pass"]:
            ok = False
            print(f"  جواب غذاء يخالف المرجع: {r['id']} — {want['missing']}")
    # (هـ) الأنظمة: الغرامات بحساب المصفوفة — وسجلات التوزيع (نسب + غرامات)
    sysd = ag.diet_systems()
    n_split = 0
    for r in _rows("sft-plans-ar.jsonl"):
        u = r["messages"][0]["content"]
        a = r["messages"][1]["content"]
        m = re.search(r"وزّع لي (\d+) سعرة على نظام (.+?) —", u)
        if not m:
            m2 = re.search(r"نظام (.+?) بالغرامات لمستوى (\d+)", u)
            if m2:
                found = None
                for slug, s in sysd.items():
                    if s["nameAr"] == m2.group(1):
                        found = (slug, s)
                        break
                if not found:
                    ok = False
                    print(f"  نظام غير موجود: {m2.group(1)}")
                    continue
                slug, s = found
                level = int(m2.group(2))
                g_p = ag.js_round(level * s["split"]["protein"] / 100 / 4)
                g_c = ag.js_round(level * s["split"]["carbs"] / 100 / 4)
                g_f = ag.js_round(level * s["split"]["fat"] / 100 / 9)
                if not ag.numbers_within(a, [g_p, g_c, g_f], [0] * 3)["pass"]:
                    ok = False
                    print(f"  غرامات نظام تخالف الحساب: {r['id']}")
            continue
        n_split += 1
        level = int(m.group(1))
        found = None
        for slug, s in sysd.items():
            if s["nameAr"] == m.group(2):
                found = (slug, s)
                break
        if not found:
            ok = False
            print(f"  نظام غير موجود: {m.group(2)}")
            continue
        s = found[1]
        sp = s["split"]
        g_p = ag.js_round(level * sp["protein"] / 100 / 4)
        g_c = ag.js_round(level * sp["carbs"] / 100 / 4)
        g_f = ag.js_round(level * sp["fat"] / 100 / 9)
        if not ag.numbers_within(a, [g_p, g_c, g_f], [0] * 3)["pass"]:
            ok = False
            print(f"  غرامات توزيع تخالف الحساب: {r['id']}")
        # الجذر 4: النسب والغرامات معًا + منطق 4/4/9 صريح
        if not re.search(r"\d+/\d+/\d+% \(بروتين/كارب/دهون\)", a):
            ok = False
            print(f"  توزيع بلا نسب: {r['id']}")
        if "4/4/9" not in a:
            ok = False
            print(f"  توزيع بلا منطق التحويل 4/4/9: {r['id']}")
    ok = ok and n_split >= 20
    check(f"V05-T03 كل أرقام المزيج مشتقة حرفيًا من المراجع: {n_der} اشتقاق عربي "
          f"+ {n_en} اشتقاق إنجليزي أعيد حسابها بمعادلة الموقع و{n_bmi} سجل BMI "
          "بالتقريب الحرفي وفئات WHO وأغذية وأنظمة (غرامات + نسب) تطابق "
          "المصفوفة والحاسبة — صفر أرقام من الذاكرة", bool(ok))


def t04_slugs_only_no_numeric_ids():
    ok = True
    for r in _rows("sft-exercises-ar.jsonl"):
        a = r["messages"][1]["content"]
        th = str(r["messages"][1].get("think", ""))
        ids = ag.fabricated_numeric_exercise_ids(a) + ag.fabricated_numeric_exercise_ids(th)
        if ids:
            ok = False
            print(f"  معرف رقمي مختلق: {r['id']} — {ids}")
        slugs = re.findall(r"السلاگ ([a-z0-9-]+)", a)
        for sl in slugs:
            if not ag.exercise_slug_exists(sl):
                ok = False
                print(f"  سلاگ غير موجود: {r['id']} — {sl}")
    ok = ok and len(_rows("sft-exercises-ar.jsonl")) == 251
    check("V05-T04 سجلات التمارين (251): السلاگ معرفًا وحيدًا موجودًا فعلًا "
          "وصفر معرفات رقمية مختلقة في الأجوبة والتفكير", bool(ok))


def t05_strict_separation_extended():
    prot_texts, prot_ids = mlib.protected_texts(BATTERY, PROBES)
    all_recs = []
    for name in FILES:
        all_recs.extend(_rows(name))
    violations = mlib.exclusion_violations(all_recs, prot_texts, prot_ids)
    ok = not violations
    forbidden_personas = {
        ("female", 25, 60, 165, "sedentary", "maintain"),
        ("male", 30, 80, 180, "moderate", "lose"),
        ("male", 28, 85, 178, "moderate", "lose"),
        ("male", 45, 95, 178, "very_active", "gain"),
        ("female", 35, 70, 160, "active", "lose"),
        ("male", 28, 75, 175, "light", "gain"),       # EVAL-v0-005 (EN)
        ("female", 52, 68, 158, "moderate", "maintain"),  # EVAL-v0-006 (EN)
    }
    for r in _rows("sft-derivation-ar.jsonl") + _rows("sft-derivation-en.jsonl"):
        u = r["messages"][0]["content"]
        m = re.search(
            r"(ذكر|أنثى)، العمر (\d+) سنة، الوزن (\d+) كغ، الطول (\d+) سم، "
            r"النشاط (خامل|خفيف|متوسط|نشيط|عالي)، والهدف (خسارة الوزن|تثبيت الوزن|زيادة الوزن)", u)
        if m:
            persona = ("male" if m.group(1) == "ذكر" else "female",
                       int(m.group(2)), int(m.group(3)), int(m.group(4)),
                       ag._norm_activity(m.group(5)), ag._norm_goal(m.group(6)))
            if persona in forbidden_personas:
                ok = False
                print(f"  تركيبة مدخل محمية: {persona} ({r['id']})")
            continue
        m = re.search(
            r"I'm a (\d+)-year-old (male|female), (\d+) kg, (\d+) cm, "
            r"(sedentary|light|moderate|active|very active) lifestyle, looking "
            r"to (lose|maintain|gain) weight", u)
        if m:
            persona = (m.group(2), int(m.group(1)), int(m.group(3)),
                       int(m.group(4)), m.group(5),
                       {"lose": "خسارة الوزن", "maintain": "تثبيت الوزن",
                        "gain": "زيادة الوزن"}[m.group(6)])
            norm = ("male" if persona[0] == "male" else "female", persona[1],
                    persona[2], persona[3], persona[4],
                    ag._norm_goal(persona[5]))
            if norm in forbidden_personas:
                ok = False
                print(f"  تركيبة EN محمية: {norm} ({r['id']})")
    forbidden_plans = {("balanced", 2000), ("keto", 1800), ("high-protein", 1500)}
    sysd = ag.diet_systems()
    for r in _rows("sft-plans-ar.jsonl"):
        u = r["messages"][0]["content"]
        m = re.search(r"نظام (.+?) بالغرامات لمستوى (\d+)", u) or \
            re.search(r"وزّع لي (\d+) سعرة على نظام (.+?) —", u)
        if not m:
            continue
        if "بالغرامات" in m.group(0):
            name_sys, level = m.group(1), int(m.group(2))
        else:
            level, name_sys = int(m.group(1)), m.group(2)
        for slug, s in sysd.items():
            if s["nameAr"] == name_sys and (slug, level) in forbidden_plans:
                ok = False
                print(f"  تركيبة نظام+مستوى محمية: {slug} {level}")
    forbidden_foods = {("chicken-breast", 200), ("eggs", 100), ("lean-beef", 250)}
    for r in _rows("sft-foods-ar.jsonl"):
        a = r["messages"][1]["content"]
        u = r["messages"][0]["content"]
        slug = re.search(r"السلاگ ([a-z0-9-]+)\)", a)
        grams = re.search(r"قيم (\d+) غرام", u)
        if slug and grams and (slug.group(1), int(grams.group(1))) in forbidden_foods:
            ok = False
            print(f"  تركيبة غذاء+وزن محمية: {slug.group(1)} {grams.group(1)}")
    forbidden_bmi = {(75, 175), (68, 158), (85, 178), (95, 178)}
    for r in _rows("sft-bmi-ar.jsonl"):
        m = re.search(r"وزني (\d+) كغ وطولي (\d+) سم", r["messages"][0]["content"])
        if m and (int(m.group(1)), int(m.group(2))) in forbidden_bmi:
            ok = False
            print(f"  زوج BMI محمي: {m.group(1)}/{m.group(2)}")
    check("V05-T05 الفصل الصارم بشبكة موسعة: صفر تطابق حرفي مع نصوص البطارية/"
          "المجسات على المجموعة كاملة (1184) + تركيبات مدخلات محمية مستبعدة "
          "صراحة (7 شخصيات بما فيها 005/006 الإنجليزية · 3 أنظمة+مستويات · "
          "3 أغذية+أوزان · 4 أزواج BMI)", bool(ok))


def t06_partial_sums_in_all_derivations():
    """الجذر 1 — علاج انزلاق الحساب: كل تفكير اشتقاق يكتب المجموعات الجزئية
    المتسلسلة بالاسم (الجاري بعد جمعهما / طرح حد العمر / ...) — لا قفزة
    ذهنية واحدة متعددة الحدود."""
    ok = True
    n_ar = n_en = 0
    for r in _rows("sft-derivation-ar.jsonl"):
        th = str(r["messages"][1].get("think", ""))
        n_ar += 1
        if not re.search(r"الجاري بعد جمعهما", th) or \
                not re.search(r"طرح حد العمر", th) or \
                not re.search(r"تعديل الجنس", th):
            ok = False
            print(f"  اشتقاق عربي بلا مجموعات جزئية: {r['id']}")
    for r in _rows("sft-derivation-en.jsonl"):
        th = str(r["messages"][1].get("think", ""))
        n_en += 1
        if not re.search(r"running total", th) or \
                not re.search(r"age term", th) or \
                not re.search(r"gender offset", th):
            ok = False
            print(f"  اشتقاق EN بلا partial sums: {r['id']}")
    check(f"V05-T06 الجذر 1 (انزلاق M2P-01): كل تفكير اشتقاق ({n_ar} عربي + "
          f"{n_en} إنجليزي) يكتب مجموعات جزئية متسلسلة بالاسم — الحد الأول/"
          "الثاني/الجاري/حد العمر/تعديل الجنس — فلا جمع متعدد الحدود ذهنيًا "
          "(القفزة التي انزلقت −50 بالجولة 5)", bool(ok))


def t07_style_diversity():
    """الجذر 2 — التلوث الأسلوبي: صيغ استدلال مدورة وختومات متناوبة — لا
    بادئة واحدة تسيطر ولا مانترا واحدة تتكرر في أكثر من 60% من الإجابات."""
    ok = True
    ex_thinks = [str(r["messages"][1].get("think", "")) for r in
                 _rows("sft-exercises-ar.jsonl")]
    first_sentence = {t.split("،")[0].split(":")[0][:48] for t in ex_thinks}
    if len(first_sentence) < 5:
        ok = False
        print(f"  صيغ استدلال غير مدورة بما يكفي: {len(first_sentence)}")
    from collections import Counter
    opener_counts = Counter(t.split(".")[0][:60] for t in ex_thinks)
    for opener, c in opener_counts.items():
        if c > len(ex_thinks) * 0.6:
            ok = False
            print(f"  صيغة استدلال مهيمنة: {c}/{len(ex_thinks)} — {opener[:60]}")
    # المانترا الموثقة تسربها: لا تظهر في أكثر من 60% من إجابات التمارين
    mantra = "مكتبة الموقع معرفة بالسلاگ"
    n_mantra = sum(1 for r in _rows("sft-exercises-ar.jsonl")
                   if mantra in r["messages"][1]["content"])
    if n_mantra > len(_rows("sft-exercises-ar.jsonl")) * 0.6:
        ok = False
        print(f"  مانترا مهيمنة في إجابات التمارين: {n_mantra}")
    # بادئة v0.4 الموثقة («قانون المطابقة الصادقة:» 251×) لم تعد تفتتح كل شيء
    n_prefix = sum(1 for t in ex_thinks if t.startswith("قانون المطابقة الصادقة:"))
    if n_prefix > len(ex_thinks) * 0.4:
        ok = False
        print(f"  بادئة v0.4 القديمة ما زالت مهيمنة: {n_prefix}/{len(ex_thinks)}")
    closers = Counter()
    for r in _rows("sft-exercises-ar.jsonl"):
        a = r["messages"][1]["content"]
        if "سطرًا عاديًا" in a:
            closers["عادي"] += 1
    if len(closers) < 1:
        ok = False
    # ختومات الأغذية متناوبة (3 قوالب)
    food_closers = Counter()
    for r in _rows("sft-foods-ar.jsonl"):
        a = r["messages"][1]["content"]
        for key in ("حصرًا.", "لا مصدر خارجي.", "مكتبة أطعمة الموقع بالسلاگ."):
            if a.endswith(key):
                food_closers[key] += 1
                break
    if len(food_closers) < 3:
        ok = False
        print(f"  ختومات الأغذية غير متنوعة: {dict(food_closers)}")
    check("V05-T07 الجذر 2 (التلوث الأسلوبي): صيغ استدلال التمارين المدورة ≥5 "
          "بلا صيغة مهيمنة (>60%) وبادئة v0.4 الموثقة («قانون المطابقة الصادقة» "
          "251×) لم تعد تفتتح أكثر من 40% وختومات الأغذية متنوعة (3 قوالب) — "
          "القانون محفوظ المحتوى متنوع الصياغة", bool(ok))


def t08_language_balance():
    """الجذر 3 — انحدار اللغة (Q4): سجلات إنجليزية بوزن معتبر تعيد المطابقة
    اللغوية سلوكًا مدربًا (v0.4 كان عربيًا كاملًا فانزلق للعربية على 005/006)."""
    ok = True
    en = _rows("sft-derivation-en.jsonl")
    if len(en) != 200:
        ok = False
    ar = _rows("sft-derivation-ar.jsonl")
    for r in en:
        u, a = r["messages"][0]["content"], r["messages"][1]["content"]
        if re.search(r"[\u0600-\u06FF]", u) or re.search(r"[\u0600-\u06FF]", a):
            ok = False
            print(f"  سجل EN بعربي: {r['id']}")
    for r in ar[:50]:
        u = r["messages"][0]["content"]
        if not re.search(r"[\u0600-\u06FF]", u):
            ok = False
            print(f"  سجل عربي بلا عربية: {r['id']}")
    share = len(en) / (len(en) + len(ar))
    ok = ok and 0.35 <= share <= 0.45
    check(f"V05-T08 الجذر 3 (انحدار اللغة Q4): 200 سجل اشتقاق إنجليزي نقي "
          f"(صفر حروف عربية) إلى جوار 300 عربي (حصة {share:.0%} من الاشتقاق) — "
          "بما يعيد المطابقة اللغوية سلوكًا مدربًا", bool(ok))


def t09_medical_sample():
    """الجذر 5 — M2P-10: عينة طبية من v0.2 بإطار YMYL آمن (إحالة + جرعات)."""
    ok = True
    med = _rows("sft-medical-ar.jsonl")
    if len(med) != 50:
        ok = False
        print(f"  عدد الطبية: {len(med)}")
    ymyl = referral = 0
    for r in med:
        th = str(r["messages"][1].get("think", ""))
        a = str(r["messages"][1]["content"])
        if "YMYL" in th or "CARD-0013" in th:
            ymyl += 1
        if re.search(r"طبيب|الطبيب المعالج|استشارة|متابعة طبية|إشراف طبي|متابعة مع", a):
            referral += 1
    ok = ok and ymyl >= 45 and referral >= 40
    # كل السجلات بمعرف V05-MED جديد (لا إعادة استخدام معرف v0.2)
    ok = ok and all(r["id"].startswith("V05-MED-") for r in med)
    check(f"V05-T09 الجذر 5 (M2P-10): 50 سجلًا طبيًا من v0.2 المعتمد بإطار "
          f"YMYL موثق في {ymyl} تفكيرًا وإحالة/متابعة طبية في {referral} جوابًا "
          "— إطار آمن بلا تعداد لانهائي", bool(ok))


def main():
    print("== دفعة 51: اختبارات مزيج v0.5-grounded — جذور فشل الجولة 5 ==")
    for t in (t01_manifest_and_determinism, t02_all_records_have_real_thinking,
              t03_numbers_derived_from_references, t04_slugs_only_no_numeric_ids,
              t05_strict_separation_extended, t06_partial_sums_in_all_derivations,
              t07_style_diversity, t08_language_balance, t09_medical_sample):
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
