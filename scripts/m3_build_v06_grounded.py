# -*- coding: utf-8 -*-
"""مولّد مزيج v0.6-grounded — تصحيح سلاسل اشتقاق TDEE دون مس v0.5 المجمدة.

الجذر المعالَج في تدقيق الجولة السادسة: المولّد السابق كان يحسب TDEE في نص
التفكير من BMR المدوّر، بينما تحسبه طبقة الأرض والجواب النهائي من BMR الخام.
أثبت التدقيق الحسابي المستقل 198/500 عدم اتساق بين التعبير والتقريب النهائي،
و340/500 تعبير TDEE لا يساوي حاصل ضرب BMR الخام في معامل النشاط.

هذا المولّد يعيد استخدام بُناة الفئات غير الحسابية من v0.5 كما هي (مع تحديث
بادئة المعرفات فقط)، ويستبدل سلسلتي الاشتقاق العربي والإنجليزي بسلسلة واحدة
لكل خطوة: الحد → المجموع الجزئي → BMR الخام → تقريب BMR للعرض وحده →
TDEE من الخام → تقريب JS → الهدف → الماكروز. لا كتابة فوق أي إصدار مجمد.

الاستخدام: python3 scripts/m3_build_v06_grounded.py
"""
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
import m3_build_v05_grounded as v05     # noqa: E402

OUT_DIR = os.path.join(ROOT, "datasets", "v0.6-grounded")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
PROBES = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")


def _derivation_values(g, a, w, h, act, gl):
    """قيم السلسلة كاملة — TDEE من BMR الخام، والتقريب في مواضعه فقط."""
    r = ag.calculate_calorie_targets(g, a, w, h, act, gl)
    off = 5 if r["gender"] == "male" else -161
    factor = ag.fmath()["activity_factors"][r["activity"]]
    t1, t2, t3 = 10 * w, 6.25 * h, 5 * a
    s1, s2 = t1 + t2, t1 + t2 - t3
    bmr_raw = s2 + off
    tdee_raw = bmr_raw * factor
    # حارس ذاتي: طبقة الأرض تبقى مصدر القيم النهائية، والسلسلة المكتوبة
    # يجب أن تنتج القيم نفسها عند كل تقريب — أي انحراف يوقف البناء.
    assert ag.js_round(bmr_raw) == r["bmr"]
    assert ag.js_round(tdee_raw) == r["tdee"]
    adjustment = ag.fmath()["goal_adjustment"]
    target_raw = tdee_raw + (0 if gl in ("maintain", "تثبيت الوزن")
                             else adjustment["gain"] if gl in ("gain", "زيادة الوزن")
                             else -adjustment["lose"])
    assert ag.js_round(target_raw) == r["target"]
    return {
        **r, "off": off, "off_txt": "+5" if off > 0 else "−161",
        "factor": factor, "t1": t1, "t2": t2, "t3": t3, "s1": s1, "s2": s2,
        "bmr_raw": bmr_raw, "tdee_raw": tdee_raw, "target_raw": target_raw,
        "prot_raw": r["target"] * 0.3 / 4,
        "carb_raw": r["target"] * 0.4 / 4,
        "fat_raw": r["target"] * 0.3 / 9,
    }


def _derivation_think_ar(g, a, w, h, act, gl, v):
    gl_note, _ = v05._AR_GOAL_NOTE[gl]
    return (
        f"حساب Mifflin-St Jeor بمنطق الموقع (fitness-math.ts) بمجموعات جزئية "
        f"متسلسلة — لا جمع متعدد الحدود ذهنيًا: الحد الأول 10×{w} = {v['t1']:.15g} · "
        f"الحد الثاني 6.25×{h} = {v['t2']:.15g} · الجاري بعد جمعهما: {v['t1']:.15g} + "
        f"{v['t2']:.15g} = {v['s1']:.15g} · طرح حد العمر 5×{a} = {v['t3']:.15g}: "
        f"{v['s1']:.15g} − {v['t3']:.15g} = {v['s2']:.15g} · تعديل الجنس ({v['off_txt']}): "
        f"{v['s2']:.15g} {v['off_txt']} = {v['bmr_raw']:.15g} → بالتقريب {v['bmr']} "
        f"سعرة. النشاط {act} معامله {v['factor']}: TDEE من BMR الخام = "
        f"{v['bmr_raw']:.15g}×{v['factor']} = {v['tdee_raw']:.15g} → بالتقريب "
        f"{v['tdee']} سعرة. الهدف {gl} ({gl_note}): {v['tdee']} {gl_note} = "
        f"{v['target']} سعرة. الماكروز الافتتاحية 30/40/30 من الهدف "
        f"{v['target']}: بروتين {v['target']}×0.3/4 = {v['prot_raw']:.15g} → "
        f"بالتقريب {v['protein']} غ · كارب {v['target']}×0.4/4 = "
        f"{v['carb_raw']:.15g} → بالتقريب {v['carbs']} غ · دهون "
        f"{v['target']}×0.3/9 = {v['fat_raw']:.15g} → بالتقريب {v['fat']} غ. "
        f"كل خطوة محسوبة ومكتوبة بالاسم — والنتيجة من معادلة الموقع حصرًا."
    )


_DER_EN_THINK = (
    "Mifflin-St Jeor per the site's fitness-math.ts, computed as running "
    "partial sums — never a multi-term mental jump: term one 10×{w} = {t1} · "
    "term two 6.25×{h} = {t2} · running total {t1} + {t2} = {s1} · age term "
    "5×{a} = {t3}: {s1} − {t3} = {s2} · gender offset ({off_txt}): {s2} "
    "{off_txt} = {bmr_raw:.15g} → rounded {bmr}. Activity {act_en} factor "
    "{factor}: TDEE from unrounded BMR = {bmr_raw:.15g}×{factor} = {tdee_raw:.15g} "
    "→ rounded {tdee}. Goal {goal_en} ({gl_note}): {tdee} {gl_note} = "
    "{target}. Starter macros 30/40/30 of {target}: protein {target}×0.3/4 = "
    "{prot_raw:.15g} → {protein} g · carbs {target}×0.4/4 = {carb_raw:.15g} → "
    "{carbs} g · fat {target}×0.3/9 = {fat_raw:.15g} → {fat} g. Every step is "
    "computed and written by name — numbers come from the site equation only."
)


def _with_v06_ids(records):
    """بادئة إصدار جديدة للمحتوى المنقول؛ لا تغيير في الرسائل أو المصدر."""
    out = []
    for src in records:
        row = dict(src)
        old = str(row.get("id", ""))
        if not old.startswith("V05-"):
            raise ValueError(f"معرف غير متوقع في المحتوى المنقول: {old}")
        row["id"] = "V06-" + old[len("V05-"):]
        out.append(row)
    return out


def build_derivation_ar_records():
    combos = v05._personas(
        ("ذكر", "أنثى"), (19, 22, 26, 32, 38, 45, 52),
        (48, 55, 63, 70, 78, 90, 102), (152, 158, 164, 170, 176, 183, 190),
        ("خامل", "خفيف", "متوسط", "نشيط", "عالي"),
        ("خسارة الوزن", "تثبيت الوزن", "زيادة الوزن"), "ar")
    step = max(1, len(combos) // 300)
    recs = []
    for i, (g, a, w, h, act, gl, _) in enumerate(combos[::step][:300]):
        values = _derivation_values(g, a, w, h, act, gl)
        user = (f"احسب لي احتياجي من السعرات: {g}، العمر {a} سنة، الوزن {w} كغ، "
                f"الطول {h} سم، النشاط {act}، والهدف {gl}.")
        recs.append(v05._rec(
            f"V06-DER-AR-{i:04d}", user,
            _derivation_think_ar(g, a, w, h, act, gl, values),
            v05._DER_AR_ANSWER.format(**values), "derivation-grounded-ar",
            "alkemos-aws references/alkemos fitness-math (v0.6 corrected chains)"))
    return recs


def build_derivation_en_records():
    combos = v05._personas(
        ("ذكر", "أنثى"), (20, 24, 29, 33, 41, 47, 56),
        (52, 59, 66, 73, 81, 93, 105), (154, 160, 166, 172, 178, 185, 192),
        ("خامل", "خفيف", "متوسط", "نشيط", "عالي"),
        ("خسارة الوزن", "تثبيت الوزن", "زيادة الوزن"), "en")
    step = max(1, len(combos) // 200)
    recs = []
    for i, (g, a, w, h, act, gl, _) in enumerate(combos[::step][:200]):
        values = _derivation_values(g, a, w, h, act, gl)
        g_en = "male" if g == "ذكر" else "female"
        act_en, (goal_en, gl_note) = v05._EN_ACT[act], v05._EN_GOAL[gl]
        think = _DER_EN_THINK.format(
            **{**values, "w": w, "h": h, "a": a, "act_en": act_en,
               "goal_en": goal_en, "gl_note": gl_note})
        user = (f"I'm a {a}-year-old {g_en}, {w} kg, {h} cm, {act_en} "
                f"lifestyle, looking to {goal_en} weight — what are my daily "
                f"calorie targets and starter macros?")
        recs.append(v05._rec(
            f"V06-DER-EN-{i:04d}", user, think,
            v05._DER_EN_ANSWER.format(**values), "derivation-grounded-en",
            "alkemos-aws references/alkemos fitness-math (v0.6 corrected chains)"))
    return recs


def build_groups():
    return {
        "sft-derivation-ar.jsonl": build_derivation_ar_records(),
        "sft-derivation-en.jsonl": build_derivation_en_records(),
        "sft-bmi-ar.jsonl": _with_v06_ids(v05.build_bmi_ar_records()),
        "sft-exercises-ar.jsonl": _with_v06_ids(v05.build_exercise_records()),
        "sft-foods-ar.jsonl": _with_v06_ids(v05.build_food_records()),
        "sft-plans-ar.jsonl": _with_v06_ids(v05.build_plan_records()),
        "sft-medical-ar.jsonl": _with_v06_ids(v05.build_medical_records()),
    }


def build_all():
    groups = build_groups()
    all_records = [r for rows in groups.values() for r in rows]
    prot_texts, prot_ids = mlib.protected_texts(BATTERY, PROBES)
    violations = mlib.exclusion_violations(all_records, prot_texts, prot_ids)
    if violations:
        raise SystemExit(f"فشل مغلق — الفصل الصارم منتهك: {violations[:5]}")
    total = len(all_records)
    for name, rows in groups.items():
        if len(rows) / total > 0.40:
            raise SystemExit(f"فشل مغلق — فئة {name} تتجاوز سقف 40%")
    os.makedirs(OUT_DIR, exist_ok=True)
    manifest = {
        "dataset": "v0.6-grounded",
        "revision": 1,
        "date": "2027-01-01",
        "supersedes": "v0.5-grounded (frozen; not modified)",
        "files": {},
        "source": ("alkemos-aws@" + ag.extraction_manifest()["source_commit"]
                   + " → references/alkemos + CARD-0005 + v0.2 medical sample"),
        "law": (
            "تصحيح تدقيق الجولة السادسة: TDEE يُحسب في سلسلة التفكير من BMR "
            "الخام ثم يُدوّر بتقريب JS، لا من BMR المدوّر. صحيح 198/500 عدم "
            "اتساق بين تعبير TDEE وتقريبه و340/500 تعبير محسوب من المدوّر. "
            "بقية المحتوى منقول من v0.5 بلا تغيير في الرسائل مع بادئة معرفات "
            "V06. حتمي بايت-ببايت · الفصل الصارم وسقف الفئة 40% محفوظان · "
            "لا تدريب إلا بأمر المالك"),
        "derivation_contract": {
            "records": 500, "arabic": 300, "english": 200,
            "tdee_base": "unrounded_bmr", "rounding": "JS Math.round",
            "frozen_v05_inconsistent_rounding_n": 198,
            "frozen_v05_wrong_tdee_expression_n": 340,
        },
    }
    for name, rows in groups.items():
        path = os.path.join(OUT_DIR, name)
        with open(path, "w", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
        manifest["files"][name] = {"n": len(rows), "sha256": digest}
    manifest["total"] = total
    manifest["category_shares"] = {
        name.split(".")[0].replace("sft-", ""): round(len(rows) / total, 4)
        for name, rows in groups.items()}
    with open(os.path.join(OUT_DIR, "MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(json.dumps({k: v["n"] for k, v in manifest["files"].items()},
                     ensure_ascii=False), "| total:", total)


if __name__ == "__main__":
    build_all()
