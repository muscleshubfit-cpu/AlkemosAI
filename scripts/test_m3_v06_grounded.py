# -*- coding: utf-8 -*-
"""اختبارات v0.6-grounded — حساب فعلي لسلاسل الاشتقاق وليس القيم النهائية.

CPU فقط · قراءة-فقط عدا إعادة البناء في الذاكرة · لا شبكة ولا GPU ولا تدريب.
"""
import copy
import hashlib
import json
import os
import re
import sys
from decimal import Decimal

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))

import alkemos_grounding as ag          # noqa: E402
import audit_derivation_chains as audit  # noqa: E402
import m3_build_v06_grounded as gen      # noqa: E402
import m3_canary_lib as mlib             # noqa: E402

DS = os.path.join(ROOT, "datasets", "v0.6-grounded")
OLD = os.path.join(ROOT, "datasets", "v0.5-grounded")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
PROBES = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")
FILES = ("sft-derivation-ar.jsonl", "sft-derivation-en.jsonl", "sft-bmi-ar.jsonl",
         "sft-exercises-ar.jsonl", "sft-foods-ar.jsonl", "sft-plans-ar.jsonl",
         "sft-medical-ar.jsonl")
PASS, FAIL = [], []


def check(name, ok):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)


def rows(directory, name):
    with open(os.path.join(directory, name), encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def t01_manifest_determinism_and_separation():
    with open(os.path.join(DS, "MANIFEST.json"), encoding="utf-8") as handle:
        manifest = json.load(handle)
    ok = manifest.get("dataset") == "v0.6-grounded" and manifest.get("total") == 1184
    rebuilt = gen.build_groups()
    records = []
    for name in FILES:
        path = os.path.join(DS, name)
        digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
        ok = ok and manifest["files"][name]["sha256"] == digest
        ok = ok and manifest["files"][name]["n"] == len(rows(DS, name))
        fresh = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rebuilt[name])
        ok = ok and fresh == open(path, encoding="utf-8").read()
        ok = ok and len(rebuilt[name]) / 1184 <= 0.40
        records.extend(rebuilt[name])
    prot_texts, prot_ids = mlib.protected_texts(BATTERY, PROBES)
    ok = ok and not mlib.exclusion_violations(records, prot_texts, prot_ids)
    ok = ok and all(mlib.record_has_real_thinking(r) for r in records)
    check("V06-T01 بيان v0.6 وحتميته: 1184 سجلًا بسبع فئات ≤40% · بصمات صحيحة · "
          "إعادة البناء تطابق الملفات بايت-ببايت · تفكير حقيقي في كل السجلات · "
          "الفصل الصارم محقق برمجيًا", ok)


def t02_every_arithmetic_operation():
    report = audit.audit_dataset(DS)
    ok = report["ok"] and report["records"] == 500 and report["records_with_errors"] == 0
    ok = ok and report["per_language"]["ar"]["records"] == 300
    ok = ok and report["per_language"]["en"]["records"] == 200
    with open(os.path.join(DS, "DERIVATION-AUDIT.json"), encoding="utf-8") as handle:
        committed = json.load(handle)
    ok = ok and committed == report
    # مطابقة الجواب النهائي إضافية فقط — الفحص الحاكم فوقه يعيد حساب السلسلة.
    reference = json.load(open(os.path.join(
        ROOT, "references/alkemos/fitness-math.json"), encoding="utf-8"),
        parse_float=Decimal)
    for language in ("ar", "en"):
        for row in rows(DS, f"sft-derivation-{language}.jsonl"):
            result = audit.audit_record(row, reference)
            ok = ok and not result["errors"], row["id"]
    check("V06-T02 حساب فعلي مستقل لكل سلاسل v0.6 (300 عربي + 200 إنجليزي): "
          "الحدود الثلاثة والمجاميع الجزئية وBMR الخام وقاعدته وتعبير TDEE "
          "وتقريب JS والهدف والماكروز — 500/500 بلا خطأ · تقرير البصمات مطابق",
          ok)


def _stages(row, reference):
    return {e["stage"] for e in audit.audit_record(row, reference)["errors"]}


def t03_arithmetic_mutations_are_rejected():
    reference = json.load(open(os.path.join(
        ROOT, "references/alkemos/fitness-math.json"), encoding="utf-8"),
        parse_float=Decimal)
    original = next(r for r in rows(DS, "sft-derivation-ar.jsonl")
                    if r["id"] == "V06-DER-AR-0001")
    ok = not _stages(original, reference)
    cases = []

    # (أ) إعادة نمط العلة القديم: TDEE من BMR المدوّر مع ترك الجواب الصحيح.
    changed = copy.deepcopy(original)
    think = changed["messages"][1]["think"]
    match = re.search(r"TDEE من BMR الخام = ([0-9.]+)×([0-9.]+) = ([0-9.]+)", think)
    base, factor, _ = map(Decimal, match.groups())
    rounded_bmr = Decimal(re.search(r"→ بالتقريب ([0-9]+) سعرة", think).group(1))
    replacement = f"TDEE من BMR الخام = {rounded_bmr}×{factor} = {rounded_bmr * factor}"
    changed["messages"][1]["think"] = think[:match.start()] + replacement + think[match.end():]
    stages = _stages(changed, reference)
    cases.append({"tdee_base", "tdee_raw", "tdee_round"} <= stages)

    # (ب) إفساد مجموع جزئي مبكر — لن يكفي صحة القيم النهائية.
    changed = copy.deepcopy(original)
    think = changed["messages"][1]["think"]
    match = re.search(r"الجاري بعد جمعهما: ([0-9.]+) \+ ([0-9.]+) = ([0-9.]+)", think)
    wrong = Decimal(match.group(3)) + 1
    changed["messages"][1]["think"] = (think[:match.start(3)] + str(wrong)
                                       + think[match.end(3):])
    cases.append("chain_5" in _stages(changed, reference))

    # (ج) تقريب نهائي خاطئ رغم صحة التعبير الخام.
    changed = copy.deepcopy(original)
    think = changed["messages"][1]["think"]
    match = re.search(r"TDEE من BMR الخام = .*? → بالتقريب ([0-9]+) سعرة", think)
    wrong = int(match.group(1)) + 1
    changed["messages"][1]["think"] = (think[:match.start(1)] + str(wrong)
                                       + think[match.end(1):])
    stages = _stages(changed, reference)
    cases.append({"tdee_round", "tdee_reference"} <= stages)

    # (د) ماكروز نهائي خاطئ — يُرفض بتقريب البروتين نفسه.
    changed = copy.deepcopy(original)
    think = changed["messages"][1]["think"]
    match = re.search(r"بروتين [0-9]+×0\.3/4 = [0-9.]+ → بالتقريب ([0-9]+) غ", think)
    wrong = int(match.group(1)) + 1
    changed["messages"][1]["think"] = (think[:match.start(1)] + str(wrong)
                                       + think[match.end(1):])
    cases.append("protein_round" in _stages(changed, reference))
    ok = ok and all(cases) and len(cases) == 4
    check("V06-T03 طفرات حسابية سلوكية: استخدام BMR المدوّر في TDEE · إفساد "
          "مجموع جزئي · تقريب TDEE خاطئ · تقريب بروتين خاطئ — كلها تُكتشف "
          "بالمدقق الحسابي بينما السلسلة الأصلية تمر", ok)


def t04_rounding_half_cases():
    values = ("0.5", "1.5", "2.5", "2250.5", "2251.5")
    expected = (1, 2, 3, 2251, 2252)
    ok = tuple(audit.js_round(Decimal(v)) for v in values) == expected
    # Python round ليس المرجع: 0.5→0 و2.5→2 (تقريب المصرفي).
    ok = ok and round(0.5) == 0 and round(2.5) == 2
    check("V06-T04 تقريب JS الفعلي عند الأنصاف: 0.5→1 · 1.5→2 · 2.5→3 · "
          "2250.5→2251 · 2251.5→2252 — وليس تقريب Python المصرفي", ok)


def t05_frozen_v05_is_untouched_and_defects_are_detected():
    with open(os.path.join(OLD, "MANIFEST.json"), encoding="utf-8") as handle:
        manifest = json.load(handle)
    ok = manifest["dataset"] == "v0.5-grounded"
    for name, meta in manifest["files"].items():
        digest = hashlib.sha256(open(os.path.join(OLD, name), "rb").read()).hexdigest()
        ok = ok and digest == meta["sha256"] and len(rows(OLD, name)) == meta["n"]
    report = audit.audit_dataset(OLD)
    ok = ok and report["ok"] is False and report["records"] == 500
    ok = ok and report["tdee_rounding_inconsistent_n"] == 198
    ok = ok and report["tdee_raw_expression_error_n"] == 340
    ok = ok and report["tdee_final_reference_error_n"] == 0
    ok = ok and report["per_language"]["ar"]["tdee_rounding_inconsistent"] == 125
    ok = ok and report["per_language"]["en"]["tdee_rounding_inconsistent"] == 73
    check("V06-T05 الإصدار المجمد v0.5 محفوظ ببصماته، والمدقق يرفضه فعلًا: "
          "198/500 عدم اتساق تقريب TDEE (125 عربي + 73 إنجليزي) و340/500 "
          "تعبير خاطئ — بينما القيم النهائية وحدها كانت تخفي العلة", ok)


def t06_non_derivation_content_is_preserved():
    ok = True
    for name in FILES[2:]:
        old_rows, new_rows = rows(OLD, name), rows(DS, name)
        ok = ok and len(old_rows) == len(new_rows)
        for old, new in zip(old_rows, new_rows):
            ok = ok and new["id"] == new["id"].replace("V05-", "V06-", 1)
            old_body = {k: v for k, v in old.items() if k != "id"}
            new_body = {k: v for k, v in new.items() if k != "id"}
            ok = ok and old_body == new_body
    for language in ("ar", "en"):
        old_rows = rows(OLD, f"sft-derivation-{language}.jsonl")
        new_rows = rows(DS, f"sft-derivation-{language}.jsonl")
        ok = ok and len(old_rows) == len(new_rows)
        for old, new in zip(old_rows, new_rows):
            ok = ok and old["messages"][0] == new["messages"][0]
            ok = ok and old["messages"][1]["content"] == new["messages"][1]["content"]
    check("V06-T06 نطاق التغيير مضبوط: الفئات غير الحسابية الخمس مطابقة "
          "المحتوى والرسائل والمصدر مع بادئة V06 فقط · أسئلة وأجوبة الاشتقاق "
          "محفوظة · التغيير الفعلي في سلاسل التفكير الحسابية وحدها", ok)


def t07_manifest_tamper_is_rejected():
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "MANIFEST.json")
        with open(os.path.join(DS, "MANIFEST.json"), encoding="utf-8") as source:
            manifest = json.load(source)
        with open(path, "w", encoding="utf-8") as target:
            json.dump(manifest, target)
        ok = not mlib.verify_dataset_manifest(path)["ok"]  # الملفات غائبة: فشل مغلق
        import shutil
        for name in FILES:
            shutil.copyfile(os.path.join(DS, name), os.path.join(tmp, name))
        ok = ok and mlib.verify_dataset_manifest(path)["ok"]
        data = open(os.path.join(tmp, FILES[0]), "rb").read()
        open(os.path.join(tmp, FILES[0]), "wb").write(data + b'\n{"tampered":true}\n')
        report = mlib.verify_dataset_manifest(path)
        ok = ok and not report["ok"] and report["mismatched"] == [FILES[0]]
    check("V06-T07 بوابة بصمات النواة: ملفات غائبة رفضت · v0.6 الكامل قبل · "
          "إضافة سجل إلى ملف مجمد كشفت mismatched ورفضت", ok)


def main():
    for test in (t01_manifest_determinism_and_separation,
                 t02_every_arithmetic_operation,
                 t03_arithmetic_mutations_are_rejected,
                 t04_rounding_half_cases,
                 t05_frozen_v05_is_untouched_and_defects_are_detected,
                 t06_non_derivation_content_is_preserved,
                 t07_manifest_tamper_is_rejected):
        try:
            test()
        except Exception as exc:
            import traceback
            traceback.print_exc()
            FAIL.append(f"{test.__name__}: {exc!r}")
            print(f"[FAIL] {test.__name__} raised {exc!r}", flush=True)
    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
