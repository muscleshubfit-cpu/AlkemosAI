#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تدقيق حسابي مستقل لسلاسل اشتقاق السعرات — قراءة-فقط، CPU فقط.

يعيد حساب كل حد ومجموع جزئي وتقريب من مدخلات السجل ومرجع fitness-math.json
بـDecimal، ثم يطابقه مع الأرقام المكتوبة في التفكير. لا يعتمد على دالة
المولّد ولا على القيم النهائية وحدها. exit=0 فقط لسلسلة صحيحة بالكامل.

مثال (يتوقع فشلًا مع 198/340 في الإصدار المجمد):
  python3 scripts/audit_derivation_chains.py --dataset v0.5-grounded
مثال (يجب أن ينجح):
  python3 scripts/audit_derivation_chains.py --dataset v0.6-grounded
"""
import argparse
import collections
import hashlib
import json
import os
import re
import sys
from decimal import Decimal, ROUND_FLOOR
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = Decimal
NUM = r"([0-9]+(?:\.[0-9]+)?)"
AR_ACT = {"خامل": "sedentary", "خفيف": "light", "متوسط": "moderate",
          "نشيط": "active", "عالي": "very_active"}


def js_round(value):
    """تقريب JS المستقل: floor(x + 0.5) على Decimal — لا حسب المصرفي."""
    return int((value + D("0.5")).to_integral_value(rounding=ROUND_FLOOR))


def _num(text):
    return D(str(text))


def _expect(errors, stage, written, expected, tolerance=None):
    difference = abs(_num(written) - _num(expected))
    if difference == 0 or (tolerance is not None and difference <= tolerance):
        return
    errors.append({"stage": stage, "written": str(written),
                   "expected": str(expected)})


def _audit_common(language, raw_bmr, factor, goal, target_adjustment,
                  macros, errors, think, bmr_round, tdee_base, tdee_raw, tdee_round):
    """الفحص المشترك بعد قراءة BMR/TDEE وفق صياغة كل لغة."""
    _expect(errors, "tdee_base", tdee_base, raw_bmr)
    _expect(errors, "tdee_raw", tdee_raw, raw_bmr * factor)
    _expect(errors, "tdee_round", tdee_round, js_round(_num(tdee_raw)))
    _expect(errors, "tdee_reference", tdee_round, js_round(raw_bmr * factor))
    _expect(errors, "bmr_round", bmr_round, js_round(raw_bmr))

    if language == "ar":
        goal_m = re.search(
            rf"الهدف [^:]+?: {NUM} ([^=]+?) = {NUM} سعرة\.", think)
        p = re.search(rf"بروتين {NUM}×0\.3/4 = {NUM} → بالتقريب {NUM} غ", think)
        c = re.search(rf"كارب {NUM}×0\.4/4 = {NUM} → (?:بالتقريب )?{NUM} غ", think)
        f = re.search(rf"دهون {NUM}×0\.3/9 = {NUM} → (?:بالتقريب )?{NUM} غ", think)
    else:
        goal_m = re.search(
            rf"Goal [^:]+?: {NUM} ([^=]+?) = {NUM}\.", think)
        p = re.search(rf"protein {NUM}×0\.3/4 = {NUM} → {NUM} g", think)
        c = re.search(rf"carbs {NUM}×0\.4/4 = {NUM} → (?:rounded )?{NUM} g", think)
        f = re.search(rf"fat {NUM}×0\.3/9 = {NUM} → (?:rounded )?{NUM} g", think)
    if not all((goal_m, p, c, f)):
        errors.append({"stage": "parse_goal_or_macros"})
        return

    expected_target = js_round(_num(tdee_round) + D(target_adjustment))
    _expect(errors, "target", goal_m.group(3), expected_target)
    for stage, match, fraction, kcal_per_g in (
            ("protein", p, D("0.3"), D(4)),
            ("carbs", c, D("0.4"), D(4)),
            ("fat", f, D("0.3"), D(9))):
        raw = expected_target * fraction / kcal_per_g
        # الكسور المتكررة (مثل ثلث/تسع) تُعرض بـ15 رقمًا معنويًا؛ القيم
        # المنتهية وكل تقريب نهائي يبقى مطابقًا تمامًا.
        tolerance = D("1e-5") * max(D(1), abs(raw))
        _expect(errors, stage + "_operand", match.group(1), expected_target)
        _expect(errors, stage + "_raw", match.group(2), raw, tolerance)
        _expect(errors, stage + "_round", match.group(3), js_round(raw))


def audit_record(row, reference):
    think = str(row["messages"][1].get("think", ""))
    user = row["messages"][0]["content"]
    errors = []
    if re.search(r"احسب لي احتياجي", user):
        language = "ar"
        m = re.search(
            r"(ذكر|أنثى)، العمر (\d+) سنة، الوزن (\d+) كغ، الطول (\d+) سم، "
            r"النشاط (خامل|خفيف|متوسط|نشيط|عالي)، والهدف "
            r"(خسارة الوزن|تثبيت الوزن|زيادة الوزن)", user)
        if not m:
            return {"id": row.get("id"), "language": language,
                    "errors": [{"stage": "parse_inputs"}]}
        g, age, weight, height, activity, goal = m.groups()
        gender = "male" if g == "ذكر" else "female"
        activity = AR_ACT[activity]
        adjustment = {"خسارة الوزن": -reference["goal_adjustment"]["lose"],
                      "تثبيت الوزن": D(0),
                      "زيادة الوزن": reference["goal_adjustment"]["gain"]}[goal]
        chain = re.search(
            rf"الحد الأول 10×{weight} = {NUM} · الحد الثاني 6\.25×{height} = "
            rf"{NUM} · الجاري بعد جمعهما: {NUM} \+ {NUM} = {NUM} · طرح حد "
            rf"العمر 5×{age} = {NUM}: {NUM} − {NUM} = {NUM} · تعديل الجنس "
            rf"\([^)]*\): {NUM} ([^ ]+) = {NUM} → بالتقريب {NUM} سعرة", think)
        tdee = re.search(
            rf"TDEE(?: من BMR الخام)? = {NUM}×{NUM} = {NUM} → بالتقريب {NUM}", think)
        if not chain or not tdee:
            return {"id": row.get("id"), "language": language,
                    "errors": [{"stage": "parse_chain"}]}
        w, h, a = _num(weight), _num(height), _num(age)
        t1, t2, t3 = 10 * w, D("6.25") * h, 5 * a
        s1, s2 = t1 + t2, t1 + t2 - t3
        off = reference["bmr_equation"]["male_offset"] if gender == "male" \
            else -reference["bmr_equation"]["female_offset"]
        raw_bmr = s2 + off
        expected_chain = (t1, t2, t1, t2, s1, t3, s1, t3, s2, s2, raw_bmr)
        for index, (written, expected) in enumerate(zip(chain.groups()[:10] + (chain.group(12),), expected_chain), 1):
            _expect(errors, f"chain_{index}", written, expected)
        operator = chain.group(11)
        expected_operator = "+5" if gender == "male" else "−161"
        if operator != expected_operator:
            errors.append({"stage": "gender_offset", "written": operator,
                           "expected": expected_operator})
        _audit_common(
            language, raw_bmr, reference["activity_factors"][activity],
            goal, adjustment,
            (_num(tdee.group(4)) * D("0.3") / D(4),
             _num(tdee.group(4)) * D("0.4") / D(4),
             _num(tdee.group(4)) * D("0.3") / D(9),
             js_round(_num(tdee.group(4)) * D("0.3") / D(4)),
             js_round(_num(tdee.group(4)) * D("0.4") / D(4)),
             js_round(_num(tdee.group(4)) * D("0.3") / D(9))),
            errors, think, chain.group(13), tdee.group(1), tdee.group(3),
            tdee.group(4))
    else:
        language = "en"
        m = re.search(
            r"I'm a (\d+)-year-old (male|female), (\d+) kg, (\d+) cm, "
            r"(sedentary|light|moderate|active|very active) lifestyle, "
            r"looking to (lose|maintain|gain) weight", user)
        if not m:
            return {"id": row.get("id"), "language": language,
                    "errors": [{"stage": "parse_inputs"}]}
        age, gender, weight, height, activity, goal = m.groups()
        activity = activity.replace(" ", "_")
        adjustment = {"lose": -reference["goal_adjustment"]["lose"],
                      "maintain": D(0),
                      "gain": reference["goal_adjustment"]["gain"]}[goal]
        chain = re.search(
            rf"term one 10×{weight} = {NUM} · term two 6\.25×{height} = {NUM} · "
            rf"running total {NUM} \+ {NUM} = {NUM} · age term 5×{age} = {NUM}: "
            rf"{NUM} − {NUM} = {NUM} · gender offset \([^)]*\): {NUM} "
            rf"([^ ]+) = {NUM} → rounded {NUM}\.", think)
        tdee = re.search(
            rf"TDEE(?: from unrounded BMR)? = {NUM}×{NUM} = {NUM} → rounded {NUM}", think)
        if not chain or not tdee:
            return {"id": row.get("id"), "language": language,
                    "errors": [{"stage": "parse_chain"}]}
        w, h, a = _num(weight), _num(height), _num(age)
        t1, t2, t3 = 10 * w, D("6.25") * h, 5 * a
        s1, s2 = t1 + t2, t1 + t2 - t3
        off = reference["bmr_equation"]["male_offset"] if gender == "male" \
            else -reference["bmr_equation"]["female_offset"]
        raw_bmr = s2 + off
        expected_chain = (t1, t2, t1, t2, s1, t3, s1, t3, s2, s2, raw_bmr)
        for index, (written, expected) in enumerate(zip(chain.groups()[:10] + (chain.group(12),), expected_chain), 1):
            _expect(errors, f"chain_{index}", written, expected)
        expected_operator = "+5" if gender == "male" else "−161"
        if chain.group(11) != expected_operator:
            errors.append({"stage": "gender_offset", "written": chain.group(11),
                           "expected": expected_operator})
        _audit_common(
            language, raw_bmr, reference["activity_factors"][activity],
            goal, adjustment,
            (_num(tdee.group(4)) * D("0.3") / D(4),
             _num(tdee.group(4)) * D("0.4") / D(4),
             _num(tdee.group(4)) * D("0.3") / D(9),
             js_round(_num(tdee.group(4)) * D("0.3") / D(4)),
             js_round(_num(tdee.group(4)) * D("0.4") / D(4)),
             js_round(_num(tdee.group(4)) * D("0.3") / D(9))),
            errors, think, chain.group(13), tdee.group(1), tdee.group(3),
            tdee.group(4))
    return {"id": row.get("id"), "language": language, "errors": errors}


def audit_dataset(dataset_path):
    dataset_path = Path(dataset_path)
    reference_path = ROOT / "references/alkemos/fitness-math.json"
    reference = json.loads(reference_path.read_text(encoding="utf-8"),
                           parse_float=D)
    results = []
    hashes = {}
    for language in ("ar", "en"):
        path = dataset_path / f"sft-derivation-{language}.jsonl"
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                results.append(audit_record(json.loads(line), reference))
    error_counts = collections.Counter(
        error["stage"] for result in results for error in result["errors"])
    languages = collections.Counter(result["language"] for result in results)
    per_language = {}
    for language in sorted(languages):
        subset = [r for r in results if r["language"] == language]
        per_language[language] = {
            "records": len(subset),
            "records_with_errors": sum(bool(r["errors"]) for r in subset),
            "tdee_rounding_inconsistent": sum(
                any(e["stage"] == "tdee_round" for e in r["errors"]) for r in subset),
            "tdee_raw_expression_errors": sum(
                any(e["stage"] == "tdee_raw" for e in r["errors"]) for r in subset),
        }
    failed = [r for r in results if r["errors"]]
    return {
        "dataset": dataset_path.name,
        "reference_sha256": hashlib.sha256(reference_path.read_bytes()).hexdigest(),
        "derivation_files_sha256": hashes,
        "records": len(results),
        "records_with_errors": len(failed),
        "error_counts": dict(sorted(error_counts.items())),
        "tdee_raw_expression_error_n": error_counts["tdee_raw"],
        "tdee_rounding_inconsistent_n": error_counts["tdee_round"],
        "tdee_final_reference_error_n": error_counts["tdee_reference"],
        "per_language": per_language,
        "ok": not failed,
        "failed_examples": [{"id": r["id"], "errors": r["errors"][:4]}
                            for r in failed[:12]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="v0.6-grounded",
                        help="اسم إصدار البيانات أو مسار دليله")
    parser.add_argument("--output", help="اختياري: كتابة تقرير JSON")
    args = parser.parse_args()
    path = Path(args.dataset)
    if not path.is_absolute():
        path = ROOT / "datasets" / path
    report = audit_dataset(path)
    text = json.dumps(report, ensure_ascii=False, indent=1, sort_keys=True)
    print(text)
    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + "\n", encoding="utf-8")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
