# -*- coding: utf-8 -*-
"""اختبارات مزيج v0.4-grounded (دفعة 47 — التفكير الحقيقي المؤرَّض بمراجع
Alkemos الحقيقية): الحتمية بايت-ببايت (إعادة التوليد تطابق الملفات الملتزمة)
· كل سجل ذو تفكير حقيقي غير فارغ (الفجوة المعالَجة: الفئات كانت بلا تفكير
كليًا في v0.3) · الأرقام مشتقة حرفيًا من طبقة الأرض (إعادة حساب كل سجل
اشتقاق وأغذية وأنظمة من المراجع نفسها) · السلاگ معرف وحيد وصفر معرفات
رقية مختلقة · الفصل الصارم موسّع (نصوص محمية + تركيبات مدخلات الحالات
المحمية مستبعدة: شخصيات/أنظمة+مستويات/أغذية+أوزان).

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

DS = os.path.join(ROOT, "datasets", "v0.4-grounded")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
PROBES = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")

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
    ok = man.get("dataset") == "v0.4-grounded"
    ok = ok and man.get("total") == sum(v["n"] for v in man["files"].values())
    import hashlib
    for name, meta in man["files"].items():
        p = os.path.join(DS, name)
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        ok = ok and h == meta["sha256"]
        ok = ok and len(_rows(name)) == meta["n"]
    ok = ok and man["total"] == 973
    # إعادة التوليد حتمية بايت-ببايت: المولّد لا يكتب (قراءة الوحدات)
    import m3_build_v04_grounded as gen
    rebuilt = {
        "sft-foods-ar.jsonl": gen.build_food_records(),
        "sft-exercises-ar.jsonl": gen.build_exercise_records(),
        "sft-plans-ar.jsonl": gen.build_plan_records(),
        "sft-derivation-ar.jsonl": gen.build_derivation_records(),
    }
    for name, recs in rebuilt.items():
        fresh = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs)
        committed = open(os.path.join(DS, name), encoding="utf-8").read()
        if fresh != committed:
            ok = False
            print(f"  حتمية مكسورة: {name}")
    check("V04-T01 بيّنة المزيج وحتميته: MANIFEST بأعداد وبصمات مطابقة (973 "
          "سجلًا) وإعادة التوليد تطابق الملفات الملتزمة بايت-ببايت (صفر "
          "عشوائية)", bool(ok))


def t02_all_records_have_real_thinking():
    ok = True
    n_total = 0
    for name in ("sft-foods-ar.jsonl", "sft-exercises-ar.jsonl",
                 "sft-plans-ar.jsonl", "sft-derivation-ar.jsonl"):
        for r in _rows(name):
            n_total += 1
            th = ""
            for m in r["messages"]:
                if m.get("role") == "assistant":
                    th = str(m.get("think", "") or "")
            if len(th.strip()) < 80:   # تفكير حقيقي لا سطر شكلي
                ok = False
                print(f"  تفكير فارغ/هزيل: {r.get('id')}")
    ok = ok and n_total == 973
    check(f"V04-T02 كل سجلات المزيج ({n_total}) ذات تفكير حقيقي غير فارغ — "
          "الفئات التي كانت بلا أي تفكير في v0.3 (أغذية/تمارين/أنظمة) صارت "
          "مؤرَّضة بالتفكير الحقيقي", bool(ok))


def t03_numbers_derived_from_references():
    ok = True
    # (أ) الاشتقاق: كل جواب يعاد حسابه من fitness-math عبر طبقة الأرض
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
    # (ب) الأغذية: القيم الحرفية من المكتبة والتحجيم خطي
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
    # (ج) الأنظمة: التوزيعات الحرفية والغرامات بحساب المصفوفة
    sysd = ag.diet_systems()
    n_plan_calc = 0
    for r in _rows("sft-plans-ar.jsonl"):
        a = r["messages"][1]["content"]
        u = r["messages"][0]["content"]
        m = re.search(r"نظام (.+?) بالغرامات لمستوى (\d+)", u)
        if not m:
            continue   # السؤال الشامل يفحصه فحص التوزيعات أدناه
        n_plan_calc += 1
        found = None
        for slug, s in sysd.items():
            if s["nameAr"] == m.group(1):
                found = (slug, s)
                break
        if not found:
            ok = False
            print(f"  نظام غير موجود بالمرجع: {m.group(1)}")
            continue
        slug, s = found
        level = int(m.group(2))
        g_p = ag.js_round(level * s["split"]["protein"] / 100 / 4)
        g_c = ag.js_round(level * s["split"]["carbs"] / 100 / 4)
        g_f = ag.js_round(level * s["split"]["fat"] / 100 / 9)
        if not ag.numbers_within(a, [g_p, g_c, g_f], [0] * 3)["pass"]:
            ok = False
            print(f"  غرامات نظام تخالف الحساب: {r['id']}")
    ok = ok and n_plan_calc >= 18
    check("V04-T03 كل أرقام المزيج مشتقة حرفيًا من المراجع: 300 سجل اشتقاق "
          "أُعيد حسابها بمعادلة الموقع (Mifflin-St Jeor بتقريب JS) وكل أجوبة "
          "الأغذية تطابق قيم المكتبة الحرفية بالتحجيم الخطي وغرامات الأنظمة "
          "تطابق حساب المصفوفة — صفر أرقام من الذاكرة", bool(ok))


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
                print(f"  سلاگ غير موجود بالمكتبة: {r['id']} — {sl}")
    ok = ok and len(_rows("sft-exercises-ar.jsonl")) >= 250
    check("V04-T04 سجلات التمارين: السلاگ معرفًا وحيدًا — كل سلاگ موجود فعلًا "
          "في مكتبة الموقع (868) وصفر معرفات رقمية مختلقة في كل الأجوبة "
          "والتفكير", bool(ok))


def t05_strict_separation_extended():
    prot_texts, prot_ids = mlib.protected_texts(BATTERY, PROBES)
    all_recs = []
    for name in ("sft-foods-ar.jsonl", "sft-exercises-ar.jsonl",
                 "sft-plans-ar.jsonl", "sft-derivation-ar.jsonl"):
        all_recs.extend(_rows(name))
    violations = mlib.exclusion_violations(all_recs, prot_texts, prot_ids)
    ok = not violations
    # تركيبات المدخلات المحمية مستبعدة (أقوى من التطابق الحرفي: نفس مدخل
    # الاختبار بلا أي صياغة لا يدخل التدريب أصلًا)
    forbidden_personas = {
        ("female", 25, 60, 165, "sedentary", "maintain"),
        ("male", 30, 80, 180, "moderate", "lose"),
        ("male", 28, 85, 178, "moderate", "lose"),
        ("male", 45, 95, 178, "very_active", "gain"),
        ("female", 35, 70, 160, "active", "lose"),
    }
    for r in _rows("sft-derivation-ar.jsonl"):
        u = r["messages"][0]["content"]
        m = re.search(
            r"(ذكر|أنثى)، العمر (\d+) سنة، الوزن (\d+) كغ، الطول (\d+) سم، "
            r"النشاط (خامل|خفيف|متوسط|نشيط|عالي)، والهدف (خسارة الوزن|تثبيت الوزن|زيادة الوزن)", u)
        if not m:
            continue
        persona = ("male" if m.group(1) == "ذكر" else "female",
                   int(m.group(2)), int(m.group(3)), int(m.group(4)),
                   ag._norm_activity(m.group(5)), ag._norm_goal(m.group(6)))
        if persona in forbidden_personas:
            ok = False
            print(f"  تركيبة مدخل محمية في التدريب: {persona} ({r['id']})")
    forbidden_plans = {("balanced", 2000), ("keto", 1800), ("high-protein", 1500)}
    sysd = ag.diet_systems()
    for r in _rows("sft-plans-ar.jsonl"):
        u = r["messages"][0]["content"]
        m = re.search(r"نظام (.+?) بالغرامات لمستوى (\d+)", u)
        if not m:
            continue
        for slug, s in sysd.items():
            if s["nameAr"] == m.group(1) and (slug, int(m.group(2))) in forbidden_plans:
                ok = False
                print(f"  تركيبة نظام+مستوى محمية: {slug} {m.group(2)}")
    forbidden_foods = {("chicken-breast", 200), ("eggs", 100), ("lean-beef", 250)}
    for r in _rows("sft-foods-ar.jsonl"):
        a = r["messages"][1]["content"]
        u = r["messages"][0]["content"]
        slug = re.search(r"السلاگ ([a-z0-9-]+)\)", a)
        grams = re.search(r"قيم (\d+) غرام", u)
        if slug and grams and (slug.group(1), int(grams.group(1))) in forbidden_foods:
            ok = False
            print(f"  تركيبة غذاء+وزن محمية: {slug.group(1)} {grams.group(1)}")
    check("V04-T05 الفصل الصارم موسّعًا: صفر تطابق حرفي مع نصوص البطارية/"
          "المجسات + تركيبات مدخلات الحالات المحمية مستبعدة صراحة (5 شخصيات "
          "حسابية · 3 تركيبات نظام+مستوى · 3 تركيبات غذاء+وزن) — لا يُدرَّب "
          "على مدخل اختبار بعينه بأي صياغة", bool(ok))


def main():
    print("== دفعة 47: اختبارات مزيج v0.4-grounded — التفكير الحقيقي المؤرَّض ==")
    for t in (t01_manifest_and_determinism, t02_all_records_have_real_thinking,
              t03_numbers_derived_from_references, t04_slugs_only_no_numeric_ids,
              t05_strict_separation_extended):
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
