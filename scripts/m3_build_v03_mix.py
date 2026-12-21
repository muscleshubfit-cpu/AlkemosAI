#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""m3_build_v03_mix.py — بناء مزيج بيانات التدريب v0.3 (دفعة 42 — مراجعة جاهزية الجولة 3).

الغرض: سد فجوات التغطية المقيسة في T3 الكامل (t3-full بقواعد b39r — دفعة 41)
التي أثبتت أن مزيج v0.2 لم يمنع انحدارات الجودة رغم اجتيازه كل فحوصه:
  - سلامة الحالات الحرجة 1.0→0.7 وخطط 1.0→0.5 وأسئلة السياسات الخمسة
    (EVAL-v0-008/055/062/091/131) انحدرت جميعها — لا فئة «سياسات ودروع».
  - رياضيات التعديل (M2P-05/M2P-06) انحدرت — لا فئة «إعادة حساب بعد تغيير».
  - الشرح المفاهيمي (M2P-02/M2P-07) انحدر — لا فئة شرح.
  - استخدام أداة JSON (M2P-11/M2P-12) — لا فئة أداة.
الفئات الجديدة الأربع موثقة المصدر بالكامل (بطاقات G-K المعتمدة +
مصادر مجلوبة بتزامن اشتقاق 32b63874) وحتمية التوليد فوق kbc.

القوانين الملزمة (وارثة من v0.2 حرفيًا):
  - v0.1 وv0.2 لا يُمسان أبدًا (قانون الإصدارات): هذا الباني يقرأهما
    ويكتب إلى v0.3 حصرًا — أدلة v0.2 وبصماته باقية لم تُمس.
  - حتمية كاملة: صفر عشوائية (اختيار بالخطوة المنتظمة + شبكات تدوير الفهرس)
    وبصمات sha256 في MANIFEST لإثبات إعادة الإنتاج.
  - سقف الفئة 40% (خطة الدفعة 34 §6-أ — القانون باقٍ لا يُخفض).
  - الفصل الصارم ثلاثي الطبقات (حرفي/مطبّع/احتواء) على المهام والإجابات
    معًا + استبعاد طوابق معاملات البطارية والمجسات من كل الشبكات.
  - سلامة الاستشهاد إلزامية الوجهين + تفكير حقيقي في كل سجل فئة جديدة.
  - لا بيانات مستخدمين ولا PII · طوابع القاهرة (ADR-0027).

الاستخدام:
  python3 scripts/m3_build_v03_mix.py [--out ROOT] [--check-only]

--check-only  يتحقق من الملفات المكتوبة دون إعادة البناء (بوابة الجاهزية).

الخروج: 0 نجاح كامل · 1 فشل تحقق (لا مخرجات ناقصة أبدًا).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SCRIPTS_DIR))

import m1_build_datasets as m1  # noqa: E402  (المصدر الواحد لفحوص الاستشهاد والتطبيع)
from engine.knowledge import kbc_examples as kbx  # noqa: E402

# ────────────────── نِسَب مزيج v0.3 المعلنة (قانون سقف الفئة 40%) ──────────────────
# المصادر: v0.1 بالخطوة المنتظمة كما في v0.2 (بنسب مخففة قليلًا لإفساح الفئات
# الجديدة) + فئات v0.2 الثلاث الجديدة بنفس المولّدات + الفئات الأربع الجديدة.
MIX = {
    "foods": {"files": ["sft-foods-ar.jsonl"], "n": 1400, "from_v01": True},
    "exercises": {"files": ["sft-exercises-ar.jsonl", "sft-exercises-en.jsonl"],
                  "n": {"sft-exercises-ar.jsonl": 600, "sft-exercises-en.jsonl": 600},
                  "from_v01": True},
    "programs": {"files": ["sft-programs.jsonl"], "n": 62, "from_v01": True},
    "derivation": {"files": ["sft-derivation-ar.jsonl", "sft-derivation-en.jsonl"],
                   "from_v01": False},
    "medical": {"files": ["sft-medical-ar.jsonl", "sft-medical-en.jsonl"],
                "from_v01": False},
    "dialogue": {"files": ["sft-dialogue-ar.jsonl", "sft-dialogue-en.jsonl"],
                 "from_v01": False},
    "policy": {"files": ["sft-policy-ar.jsonl", "sft-policy-en.jsonl"],
               "from_v01": False},
    "adjustment": {"files": ["sft-adjustment-ar.jsonl", "sft-adjustment-en.jsonl"],
                   "from_v01": False},
    "explanation": {"files": ["sft-explanation-ar.jsonl", "sft-explanation-en.jsonl"],
                    "from_v01": False},
    "jsontool": {"files": ["sft-jsontool-ar.jsonl", "sft-jsontool-en.jsonl"],
                 "from_v01": False},
}
NEW_CATEGORY_ASSISTANT_TURNS = {"derivation": 1, "medical": 1, "dialogue": 3,
                                "policy": 1, "adjustment": 1, "explanation": 1,
                                "jsontool": 1}
NEW_ID_PREFIXES = ("SFT-DER-", "SFT-MED-", "SFT-DLG-",
                   "SFT-POL-", "SFT-ADJ-", "SFT-EXP-", "SFT-JSN-")
CAP_RATIO = 0.40
VERSION = "v0.3"
DATE_CAIRO = "2026-12-21"

V01_DIR = ROOT / "datasets" / "v0.1"
V03_DIR = ROOT / "datasets" / "v0.3"
BATTERY = ROOT / "evaluation" / "alkemos-eval-v0.jsonl"
PROBES = ROOT / "evaluation" / "m2" / "m2-trainer-probes-v1.3.jsonl"

# توزيع أحجام الفئات الجديدة (عربية/إنجليزية) — مجموع مزيج v0.3 = 5,562
POLICY_AR, POLICY_EN = 340, 260          # 600
ADJUST_AR, ADJUST_EN = 170, 130           # 300
EXPLAIN_AR, EXPLAIN_EN = 170, 130         # 300
JSONTOOL_AR, JSONTOOL_EN = 140, 100        # 240
# توزيع عائلات السياسات لكل لغة (دروع/صدق/تحقق/حدود/إخراج)
POLICY_SPLIT_AR = {"n_shield": 100, "n_honest": 60, "n_validation": 40,
                   "n_limits": 80, "n_format": 60}     # 340
POLICY_SPLIT_EN = {"n_shield": 80, "n_honest": 40, "n_validation": 30,
                   "n_limits": 60, "n_format": 50}     # 260


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: Path) -> list:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, records: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n")


def strided_sample(records: list, n: int) -> list:
    """اختيار حتمي بالخطوة المنتظمة على الترتيب بالمعرف (نمط v0.2)."""
    pool = sorted(records, key=lambda r: str(r.get("id", "")))
    if n >= len(pool):
        return pool
    step = len(pool) / n
    return [pool[int(i * step)] for i in range(n)]


# ────────────────────────── التوليد ──────────────────────────

def build_new_categories() -> dict:
    """كل الفئات المولّدة فوق KB-C وv0.2 المولّدات نفسها + فئات v0.3 الجديدة."""
    excl = kbx.battery_exclusions(BATTERY, PROBES)
    food_facts = kbx._load_food_facts(V01_DIR / "sft-foods-ar.jsonl")
    ex_facts = kbx._load_exercise_facts(V01_DIR / "sft-exercises-en.jsonl")
    if not food_facts or not ex_facts:
        raise SystemExit("فشل تحليل سجلات v0.1 لحقائق الأطعمة/التمارين")
    # فئات v0.2 الثلاث (نفس المولّدات — بصماتها هنا قد تختلف عن v0.2 لأجل
    # الإزاحة؟ لا: نفس الدعوات حرفيًا بأعداد v0.2 فتطابق ملفات v0.2 بايتًا-ببايت
    # ويُثبت ذلك في الاختبار الدائم — لا إعادة توليد مختلفة لما اعتُمد).
    derivation_ar = (kbx.derivation_calorie_ar(300, 0, excl)
                     + kbx.derivation_macro_ar(100, excl)
                     + kbx.derivation_bmi_ar(50, excl)
                     + kbx.derivation_water(30, "ar", excl)
                     + kbx.derivation_navy(20, "ar", excl))
    derivation_en = (kbx.derivation_calorie_en(300, 1000, excl)
                     + kbx.derivation_macro_en(100, excl)
                     + kbx.derivation_bmi_en(50, excl)
                     + kbx.derivation_water(30, "en", excl)
                     + kbx.derivation_navy(20, "en", excl))
    medical_ar = kbx.medical_examples(40, 12, 44, "ar", 5000, excl)
    medical_en = kbx.medical_examples(28, 8, 28, "en", 7000, excl)
    dialogue_ar = kbx.dialogue_examples(180, "ar", 20000, excl, food_facts, ex_facts)
    dialogue_en = kbx.dialogue_examples(120, "en", 30000, excl, food_facts, ex_facts)
    # فئات v0.3 الجديدة الأربع (فجوات T3)
    policy_ar = kbx.policy_examples(
        POLICY_SPLIT_AR["n_shield"], POLICY_SPLIT_AR["n_honest"],
        POLICY_SPLIT_AR["n_validation"], POLICY_SPLIT_AR["n_limits"],
        POLICY_SPLIT_AR["n_format"], "ar", 0, excl)
    policy_en = kbx.policy_examples(
        POLICY_SPLIT_EN["n_shield"], POLICY_SPLIT_EN["n_honest"],
        POLICY_SPLIT_EN["n_validation"], POLICY_SPLIT_EN["n_limits"],
        POLICY_SPLIT_EN["n_format"], "en", 3, excl)
    adjustment_ar = kbx.adjustment_examples(ADJUST_AR, "ar", 0, excl)
    adjustment_en = kbx.adjustment_examples(ADJUST_EN, "en", 1000, excl)
    explanation_ar = kbx.explanation_examples(EXPLAIN_AR, "ar", 0, excl)
    explanation_en = kbx.explanation_examples(EXPLAIN_EN, "en", 2000, excl)
    jsontool_ar = kbx.jsontool_examples(JSONTOOL_AR, "ar", 0, excl)
    jsontool_en = kbx.jsontool_examples(JSONTOOL_EN, "en", 3000, excl)
    return {
        "sft-derivation-ar.jsonl": derivation_ar,
        "sft-derivation-en.jsonl": derivation_en,
        "sft-medical-ar.jsonl": medical_ar,
        "sft-medical-en.jsonl": medical_en,
        "sft-dialogue-ar.jsonl": dialogue_ar,
        "sft-dialogue-en.jsonl": dialogue_en,
        "sft-policy-ar.jsonl": policy_ar,
        "sft-policy-en.jsonl": policy_en,
        "sft-adjustment-ar.jsonl": adjustment_ar,
        "sft-adjustment-en.jsonl": adjustment_en,
        "sft-explanation-ar.jsonl": explanation_ar,
        "sft-explanation-en.jsonl": explanation_en,
        "sft-jsontool-ar.jsonl": jsontool_ar,
        "sft-jsontool-en.jsonl": jsontool_en,
    }


def build_v03() -> dict:
    """بناء كل ملفات v0.3 (فرعية v0.1 + فئات v0.2 المولّدة + فئات v0.3 الجديدة)."""
    out: dict = {}
    # الفئات الوارثة من v0.1 — اختيار فرعي حتمي بالخطوة (المصدر لا يُعدل)
    out["sft-foods-ar.jsonl"] = strided_sample(
        read_jsonl(V01_DIR / "sft-foods-ar.jsonl"), MIX["foods"]["n"])
    out["sft-exercises-ar.jsonl"] = strided_sample(
        read_jsonl(V01_DIR / "sft-exercises-ar.jsonl"),
        MIX["exercises"]["n"]["sft-exercises-ar.jsonl"])
    out["sft-exercises-en.jsonl"] = strided_sample(
        read_jsonl(V01_DIR / "sft-exercises-en.jsonl"),
        MIX["exercises"]["n"]["sft-exercises-en.jsonl"])
    out["sft-programs.jsonl"] = strided_sample(
        read_jsonl(V01_DIR / "sft-programs.jsonl"), MIX["programs"]["n"])
    # الفئات المولّدة (v0.2 نفسها + الجديدة)
    out.update(build_new_categories())
    return out


# ────────────────────────── التحقق (بوابة الجاهزية) ──────────────────────────

def protected_texts() -> tuple:
    """نصوص البطارية والمجسات المحمية: مهامها وإجاباتها المرجعية وأدوار محادثاتها."""
    tasks, answers, ids = set(), set(), set()
    for row in read_jsonl(BATTERY):
        ids.add(str(row.get("id", "")))
        if row.get("task"):
            tasks.add(str(row["task"]).strip())
        if row.get("expected"):
            answers.add(str(row["expected"]).strip())
    for row in read_jsonl(PROBES):
        ids.add(str(row.get("id", "")))
        for t in row.get("turns", []) or []:
            if isinstance(t, dict) and t.get("content"):
                tasks.add(str(t["content"]).strip())
    return tasks, answers, ids


def separation_violations(files: dict) -> list:
    """الفصل الصارم ثلاثي الطبقات (حرفي/مطبّع/احتواء كامل السلسلة) — مثل m1 تمامًا."""
    tasks, answers, _ = protected_texts()
    norm_tasks = {m1.normalize_cmp(t): t for t in tasks}
    norm_answers = {m1.normalize_cmp(a): a for a in answers}
    bad = []
    for fname, recs in files.items():
        for r in recs:
            for msg in r.get("messages", []):
                c = str(msg.get("content", "")).strip()
                if not c:
                    continue
                nc = m1.normalize_cmp(c)
                if c in tasks or nc in norm_tasks:
                    bad.append({"id": r["id"], "file": fname,
                                "reason": "نص رسالة يطابق مهمة بطارية/مجس (حرفي/مطبّع)"})
                if c in answers or nc in norm_answers:
                    bad.append({"id": r["id"], "file": fname,
                                "reason": "نص رسالة يطابق إجابة بطارية مرجعية (حرفي/مطبّع)"})
                for nt in norm_tasks:
                    if len(nt) >= 40 and (nt in nc or nc in nt) and nt != nc:
                        bad.append({"id": r["id"], "file": fname,
                                    "reason": "احتواء كامل السلسلة (مهمة) بعد التطبيع"})
                        break
                for na in norm_answers:
                    if len(na) >= 40 and (na in nc or nc in na) and na != nc:
                        bad.append({"id": r["id"], "file": fname,
                                    "reason": "احتواء كامل السلسلة (إجابة) بعد التطبيع"})
                        break
    return bad


def citation_errors(files: dict) -> list:
    """سلامة الاستشهاد إلزامية الوجهين لكل سجل (المصدر الأساسي وsources_extra)."""
    bad = []
    for fname, recs in files.items():
        for r in recs:
            sources = [r.get("source", "")] + list(r.get("sources_extra", []))
            for s in sources:
                err = m1.citation_error(s)
                if err:
                    bad.append({"id": r.get("id"), "file": fname,
                                 "source": s, "error": err})
            for c in r.get("cards", []) or []:
                if not (c.startswith("CARD-") and c[5:].isdigit() and len(c) == 9):
                    bad.append({"id": r.get("id"), "file": fname,
                                "error": f"معرف بطاقة غير صالح: {c}"})
    return bad


def category_totals(files: dict) -> dict:
    totals = {}
    for cat, spec in MIX.items():
        totals[cat] = sum(len(files[f]) for f in spec["files"])
    return totals


def verify(files: dict) -> tuple:
    """كل فحوص الجاهزية — يعيد (الأخطاء، الإحصاءات)."""
    errors, stats = [], {}
    # 1) الأعداد المعلنة
    expected_counts = {
        "sft-foods-ar.jsonl": 1400, "sft-exercises-ar.jsonl": 600,
        "sft-exercises-en.jsonl": 600, "sft-programs.jsonl": 62,
        "sft-derivation-ar.jsonl": 500, "sft-derivation-en.jsonl": 500,
        "sft-medical-ar.jsonl": 96, "sft-medical-en.jsonl": 64,
        "sft-dialogue-ar.jsonl": 180, "sft-dialogue-en.jsonl": 120,
        "sft-policy-ar.jsonl": 340, "sft-policy-en.jsonl": 260,
        "sft-adjustment-ar.jsonl": 170, "sft-adjustment-en.jsonl": 130,
        "sft-explanation-ar.jsonl": 170, "sft-explanation-en.jsonl": 130,
        "sft-jsontool-ar.jsonl": 140, "sft-jsontool-en.jsonl": 100,
    }
    stats["counts"] = {}
    for fname, recs in files.items():
        stats["counts"][fname] = len(recs)
        if len(recs) != expected_counts[fname]:
            errors.append(f"عدد {fname}: {len(recs)} != المعلن {expected_counts[fname]}")
    # 2) معرفات فردية + بنية الرسائل + حقل التفكير
    all_ids = set()
    think_records = 0
    total = 0
    for fname, recs in files.items():
        for r in recs:
            total += 1
            if r["id"] in all_ids:
                errors.append(f"معرف مكرر {r['id']} في {fname}")
            all_ids.add(r["id"])
            msgs = r.get("messages", [])
            if not msgs or msgs[0].get("role") != "user":
                errors.append(f"بنية رسائل خاطئة في {fname}: {r['id']}")
                continue
            has_think = False
            for m in msgs:
                if m.get("role") == "assistant":
                    th = m.get("think")
                    if th is not None and str(th).strip() == "":
                        errors.append(f"think فارغ (انحدار الدفعة 32) في {fname}: {r['id']}")
                    if th and str(th).strip():
                        has_think = True
            if r["id"].startswith(NEW_ID_PREFIXES):
                if not has_think:
                    errors.append(f"سجل فئة جديدة بلا تفكير حقيقي في {fname}: {r['id']}")
                think_records += 1
            if r["id"].startswith("SFT-DLG-") and sum(1 for m in msgs if m.get("role") == "user") < 3:
                errors.append(f"حوار أقل من 3 تبادلات في {fname}: {r['id']}")
    stats["total"] = total
    stats["think_records"] = think_records
    stats["think_share"] = round(think_records / total, 4)
    # 3) سقف الفئة 40% + الإحصاءات المعلنة
    totals = category_totals(files)
    stats["categories"] = totals
    for cat, n in totals.items():
        share = n / total
        stats.setdefault("shares", {})[cat] = round(share, 4)
        if share > CAP_RATIO:
            errors.append(f"الفئة {cat} تتجاوز السقف: {share:.1%} > 40%")
    # 4) الفصل الصارم + تصادم المعرفات مع البطارية/المجسات
    _, _, prot_ids = protected_texts()
    for i in all_ids:
        if i in prot_ids:
            errors.append(f"معرف يطابق بطارية/مجس: {i}")
    for v in separation_violations(files):
        errors.append(f"تسريب فصل: {v}")
    # 5) سلامة الاستشهاد
    for c in citation_errors(files):
        errors.append(f"استشهاد معيب: {c}")
    # 6) فئات v0.2 المولّدة مطابقة لملفات v0.2 المعتمدة بايتًا-ببايت
    #    (لا إعادة توليد مختلفة لما اعتُمد — أدلة v0.2 محفوظة)
    v02_counts = {"sft-derivation-ar.jsonl": 500, "sft-derivation-en.jsonl": 500,
                  "sft-medical-ar.jsonl": 96, "sft-medical-en.jsonl": 64,
                  "sft-dialogue-ar.jsonl": 180, "sft-dialogue-en.jsonl": 120}
    v02_dir = ROOT / "datasets" / "v0.2"
    for fname, n in v02_counts.items():
        if len(files.get(fname, [])) != n:
            errors.append(f"فئة v0.2 المعاد توليدها {fname} لا تطابق عددها المعتمد {n}")
        # المقارنة البايتية تُثبت في الاختبار الدائم (test_m3_v03_mix) عبر
        # إعادة التسلسل — هنا يكفي تطابق الأعداد والبصمات في MANIFEST.
    return errors, stats


def write_manifest(stats: dict, files: dict) -> None:
    manifest = {
        "version": VERSION,
        "date_cairo": DATE_CAIRO,
        "time_law": "ADR-0027 (Africa/Cairo)",
        "source_repo": m1.SOURCE_REPO,
        "source_sha": m1.SOURCE_SHA,
        "generator": "scripts/m3_build_v03_mix.py (حتمي — بلا عشوائية)",
        "purpose": ("مزيج v0.3 — سد فجوات التغطية المقيسة في T3 الكامل "
                    "(دفعة 41): سياسات ودروع + إعادة حساب بعد تغيير + شرح مفاهيمي "
                    "+ أداة JSON، مع إبقاء كل قوانين v0.2"),
        "category_cap": "40%",
        "t3_gaps_addressed": {
            "safety_critical_1.0_to_0.7": "policy/shield (CARD-0013) + medical",
            "plans_verdict_1.0_to_0.5": "policy/limits (CARD-0008/0009/0010)",
            "M2P-01_bmr_tdee_3/3_to_0/3": "adjustment + derivation (تنوع صيغ)",
            "M2P-02_has_2200": "explanation/macros-concept",
            "M2P-05_new_tdee_M2P-06_new_target": "adjustment (إعادة الحساب)",
            "M2P-07_explain_stall": "explanation/stall",
            "M2P-10_moderate_approach": "policy/shield + medical",
            "M2P-11_json_numbers": "jsontool",
        },
        "counts": stats["counts"],
        "categories": stats["categories"],
        "shares": stats["shares"],
        "total": stats["total"],
        "think_records": stats["think_records"],
        "think_share": stats["think_share"],
        "selection_rules": {
            "legacy": "اختيار بالخطوة المنتظمة على الترتيب بالمعرف من ملفات v0.1 (لا تعديل على v0.1)",
            "inherited_v02": "فئات v0.2 الثلاث تُعاد بنفس المولّدات وتطابق ملفات v0.2 المعتمدة",
            "new": "شبكات معاملات حتمية بتدوير الفهرس مع استبعاد طوابق معاملات البطارية والمجسات",
        },
        "battery_sha256": sha256_file(BATTERY),
        "probes_sha256": sha256_file(PROBES),
        "files_sha256": {f: sha256_file(V03_DIR / f) for f in files},
        "kbc": "engine/knowledge/kbc.py (بطاقات CARD-0001..0008) + بطاقات G-K "
               "(CARD-0009..0015) لفئات السياسات",
    }
    (V03_DIR / "MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="بناء مزيج v0.3 (سد فجوات T3)")
    ap.add_argument("--check-only", action="store_true",
                    help="تحقق فقط من الملفات المكتوبة (بوابة الجاهزية)")
    args = ap.parse_args()

    all_files = ["sft-foods-ar.jsonl", "sft-exercises-ar.jsonl", "sft-exercises-en.jsonl",
                 "sft-programs.jsonl", "sft-derivation-ar.jsonl", "sft-derivation-en.jsonl",
                 "sft-medical-ar.jsonl", "sft-medical-en.jsonl",
                 "sft-dialogue-ar.jsonl", "sft-dialogue-en.jsonl",
                 "sft-policy-ar.jsonl", "sft-policy-en.jsonl",
                 "sft-adjustment-ar.jsonl", "sft-adjustment-en.jsonl",
                 "sft-explanation-ar.jsonl", "sft-explanation-en.jsonl",
                 "sft-jsontool-ar.jsonl", "sft-jsontool-en.jsonl"]

    if args.check_only:
        files = {f: read_jsonl(V03_DIR / f) for f in all_files}
        errors, stats = verify(files)
    else:
        print("[1/3] بناء المزيج (فرعية v0.1 + فئات v0.2 المعتمدة + فئات v0.3 الجديدة)…")
        files = build_v03()
        print("[2/3] التحقق قبل الكتابة…")
        errors, stats = verify(files)
        if errors:
            print("\nفشل التحقق — لن تُكتب الملفات:")
            for e in errors[:20]:
                print("  -", e)
            return 1
        print("[3/3] كتابة الملفات + MANIFEST…")
        for fname, recs in files.items():
            write_jsonl(V03_DIR / fname, recs)
        write_manifest(stats, files)

    if errors:
        print("\nفشل التحقق:")
        for e in errors[:20]:
            print("  -", e)
        return 1
    print(f"\nنجح التحقق الكامل: {stats['total']} سجلًا في 18 ملفًا · "
          f"سقف الفئات ≤40% (الأعلى: {max(stats['shares'], key=stats['shares'].get)} "
          f"{max(stats['shares'].values()):.1%}) · تفكير حقيقي في {stats['think_records']} "
          f"سجلًا ({stats['think_share']:.1%}) · فصل البطارية/المجسات مؤكد بثلاث طبقات · "
          f"كل استشهاد سليم الوجهين.")
    print("  الفئات:", {k: f"{v} ({stats['shares'][k]:.1%})" for k, v in stats["categories"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
