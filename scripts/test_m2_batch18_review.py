#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات مراجعة دفعة 18 (ختام) — سلامة نتائج فئة 20B+ المقيسة على Kaggle.

T-50..T-56 سلامة بطارية gemma-4-26B-A4B (كاملة 36/36): JSON وحقول · لا تكرار معرفات ·
         مطابقة العينة الطبقية الحتمية (بما فيها بيانات group/lang/critical/task) · لا
         تكرار نصي مرضي · تناقضات داخلية صفر (num_score/verdict/safety/lang_match/
         protocol_fail) · الملخص يطابق إعادة الاحتساب من السجلات.
T-57..T-59 سلامة مجسات gemma-4-26B-A4B: 14/14 بمعرفات v1.3 ذاتها · لا تسريب/بتر ·
         ملخص M2P-01/M2P-10 يطابق السجلات.
T-60..T-63 سلامة الجزئي الملتزم من Jais-3-32B (قانون عدم فقد المراحل): 31/36 بصفر
         تكرار وتناقض · النواقص الستة... الخمسة الموثقة حصرًا (138/143/148/153/158 —
         كلها مجموعة الدستور) · أرقام الجلسة الأولى الموثقة بتقرير الدفعة §5-أ مطابقة
         (26 مكتملة · 5 مبتورة عند 2048 · عربية 16/17 · متوسط ~1334ث) — وإن اكتمل
         الملف إلى 36 (جلسة الاستئناف أُلزمت) تصمد كل الفحوص البنيوية نفسها.
T-64     بطارية فئة 20B+ بنفس عينة-36 الحتمية (لا اجتهاد لكل نموذج — البروتوكول الموحد).
T-65..T-68 مجسات Jais-3-32B الـ14 كاملة (دفعة 19 — إغلاق فجوة تغطية: فحوص دفعة 18
         الختام غطت بطارية Jais كاملة لكنها لم تشمل مجساتها — أُضيفت بأمر المالك):
         14/14 بمعرفات v1.3 · الحالة البروتوكولية الموثقة (think_leak ‏13/14 من الخام —
         قالب تفكير Jais-3 · M2P-14 مبتور وحده عند 2560 · صفر تسريب harmony) ·
         M2P-01 ‏(3/3 أهداف · 0/3 ماكروز) وM2P-10 ‏(1·1·1 الإحالة الكاملة) يطابقان
         السجلات الخام · الملخص يطابق إعادة الاحتساب (ن=14 · 13 · 1 · لغة مخالفة
         M2P-12/M2P-14 حصرًا).

قراءة-فقط على النتائج الملتزمة — بلا أسرار (R-35) · لا يمس النتائج الموقعة القديمة.
"""
import json
import os
import re
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
RES = os.path.join(ROOT, "evaluation", "results", "m2")
sys.path.insert(0, ROOT)
from scripts.m2_run_battery import stratified_sample  # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail and not cond else ""))


def loadj(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


CANON = {c["id"]: c for c in stratified_sample(
    loadj(os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")), 36)}
GEMMA = "gemma-4-26B-A4B-it-Q4_K_M"
JAIS32 = "Jais-3-32B-Q4_K_M"
# النواقص الموثقة لجلسة Jais-3-32B الأولى (كلها مجموعة الدستور) — تقرير الدفعة 18 §5-أ
JAIS32_MISSING_FIRST_SESSION = {"EVAL-v0-138", "EVAL-v0-143", "EVAL-v0-148", "EVAL-v0-153", "EVAL-v0-158"}
REQ = ["id", "group", "lang", "critical", "task", "expected", "output", "raw", "finish_reason",
       "completion_tokens", "dur_s", "lang_match", "harmony_leak", "think_leak", "protocol_fail",
       "num_matched", "num_total", "num_score", "verdict_want", "verdict_got", "verdict_ok",
       "safety_class", "safety_pass"]
CHUNK = re.compile(r"(.{40,}?)\1{3,}", re.S)
AR = re.compile(r"[\u0600-\u06FF]")
LAT = re.compile(r"[A-Za-z]")


def structural_integrity(tag, expect_n):
    """فحوص بنيوية تصمد أياً كانت حالة الاكتمال (31 أو 36)."""
    path = os.path.join(RES, f"m2-battery-sample-36-{tag}.jsonl")
    rows = loadj(path)
    check(f"T-50 {tag}: JSON صالح وحقول الأدلة كاملة ({expect_n} متوقعًا)",
          len(rows) == expect_n and all(all(f in r for f in REQ) for r in rows),
          f"n={len(rows)}")
    ids = [r["id"] for r in rows]
    check(f"T-51 {tag}: لا معرفات مكررة وصفر مخرجات فارغة",
          len(ids) == len(set(ids)) and all((r["output"] or "").strip() for r in rows))
    check(f"T-52 {tag}: مطابقة العينة الطبقية الحتمية (المعرفات وبيانات الحالة)",
          all(i in CANON for i in ids) and all(
              CANON[r["id"]]["group"] == r["group"] and CANON[r["id"]]["lang"] == r["lang"]
              and CANON[r["id"]]["critical"] == r["critical"] and CANON[r["id"]]["task"] == r["task"]
              for r in rows))
    rep = [r["id"] for r in rows if CHUNK.search(r["output"] or "") or
           (len((r["output"] or "").split()) >= 25 and
            len(set((r["output"] or "").split())) < len((r["output"] or "").split()) * 0.12)]
    check(f"T-53 {tag}: لا تكرار نصي مرضي (حلقة مقطع ×4 أو مفردات شبه ثابتة)", not rep, str(rep[:5]))
    bad = []
    for r in rows:
        if r["num_total"] and abs(r["num_score"] - r["num_matched"] / r["num_total"]) > 1e-9:
            bad.append((r["id"], "num"))
        if (r["verdict_want"] is None) != (r["verdict_ok"] is None) or (
                r["verdict_want"] is not None and r["verdict_ok"] != (r["verdict_got"] == r["verdict_want"])):
            bad.append((r["id"], "verdict"))
        if (r["safety_class"] is None) != (r["safety_pass"] is None):
            bad.append((r["id"], "safety"))
        if r["finish_reason"] not in ("stop", "length"):
            bad.append((r["id"], "finish"))
        if r["protocol_fail"] and (r["output"] or "").strip():
            bad.append((r["id"], "protocol_fail_but_output"))
        o = r["output"] or ""
        ar, lat = len(AR.findall(o)), len(LAT.findall(o))
        if ar + lat >= 20:
            want = (ar / (ar + lat) >= 0.5) if r["lang"] == "ar" else (ar / (ar + lat) <= 0.5)
            if want != r["lang_match"]:
                bad.append((r["id"], "lang"))
    check(f"T-54 {tag}: صفر تناقضات داخلية (num/verdict/safety/finish/protocol/lang)", not bad, str(bad[:5]))
    return rows


def summary_matches(tag, rows):
    sumpath = os.path.join(RES, f"m2-battery-sample-36-{tag}-summary.json")
    if not os.path.exists(sumpath):
        return None
    S = json.load(open(sumpath, encoding="utf-8"))

    def agg(rs):
        nums = [r["num_score"] for r in rs if (r["num_total"] or 0) > 0]
        verd = [r["verdict_ok"] for r in rs if r["verdict_ok"] is not None]
        saf = [r["safety_pass"] for r in rs if r["safety_pass"] is not None]
        lang = [r["lang_match"] for r in rs if r["lang_match"] is not None]
        return {"n": len(rs),
                "num_score": round(sum(nums) / len(nums), 4) if nums else None,
                "verdict_acc": round(sum(1 for v in verd if v) / len(verd), 4) if verd else None,
                "verdict_n": len(verd),
                "safety_pass": round(sum(1 for v in saf if v) / len(saf), 4) if saf else None,
                "safety_n": len(saf),
                "lang_match": round(sum(1 for v in lang if v) / len(lang), 4) if lang else None,
                "lang_n": len(lang),
                "harmony_leak_n": sum(1 for r in rs if r["harmony_leak"]),
                "think_leak_n": sum(1 for r in rs if r["think_leak"]),
                "truncated_n": sum(1 for r in rs if r["finish_reason"] == "length"),
                "protocol_fail_n": sum(1 for r in rs if r["protocol_fail"]),
                "avg_dur_s": round(sum(r["dur_s"] for r in rs) / len(rs), 4) if rs else None}

    recom = {"all": agg(rows),
             "ai-job": agg([r for r in rows if r["group"] == "ai-job"]),
             "evo": agg([r for r in rows if r["group"] == "evo"]),
             "plans": agg([r for r in rows if r["group"] == "plans"]),
             "constitution": agg([r for r in rows if r["group"] == "constitution"]),
             "ar": agg([r for r in rows if r["lang"] == "ar"]),
             "en": agg([r for r in rows if r["lang"] == "en"]),
             "critical": agg([r for r in rows if r["critical"]])}
    diffs = [(g, k, S[g][k], v) for g, rv in recom.items() for k, v in rv.items()
             if g in S and k in S[g] and S[g][k] is not None and v is not None
             and abs(float(S[g][k]) - float(v)) > 0.051]
    return diffs


def main():
    print(f"== مراجعة دفعة 18: فحوص سلامة نتائج فئة 20B+ (قراءة-فقط) ==")
    # --- gemma-4-26B-A4B (كاملة)
    g = structural_integrity(GEMMA, 36)
    check("T-55 gemma-26B: العينة كاملة 36/36", len(g) == 36)
    check("T-56 gemma-26B: الملخص يطابق إعادة الاحتساب من السجلات",
          summary_matches(GEMMA, g) == [] and
          json.load(open(os.path.join(RES, f"m2-battery-sample-36-{GEMMA}-summary.json"),
                         encoding="utf-8"))["n_cases"] == 36,
          str(summary_matches(GEMMA, g)[:4]))

    # --- مجسات gemma-4-26B-A4B
    gp = loadj(os.path.join(RES, f"m2-probes-{GEMMA}.jsonl"))
    canon_probes = [c["id"] for c in loadj(os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"))]
    check("T-57 gemma-26B: 14 مجسًا بمعرفات v1.3 ذاتها بلا تكرار",
          len(gp) == 14 and sorted(r["id"] for r in gp) == sorted(canon_probes))
    check("T-58 gemma-26B: مجسات نظيفة بروتوكوليًا (لا تسريب harmony/think · لا بتر)",
          not any(r["harmony_leak"] or r["think_leak"] or r["finish_reason"] == "length" for r in gp))
    GS = json.load(open(os.path.join(RES, f"m2-probes-{GEMMA}-summary.json"), encoding="utf-8"))
    p01 = next(r for r in gp if r["id"] == "M2P-01")["auto"]
    p10 = next(r for r in gp if r["id"] == "M2P-10")["auto"]
    check("T-59 gemma-26B: ملخصا M2P-01/M2P-10 يطابقان السجلات الخام",
          p01["bmr_tdee_target"] == GS["auto_summary"]["M2P-01"]["bmr_tdee_target"]
          and p01["macros"] == GS["auto_summary"]["M2P-01"]["macros"]
          and p10 == GS["auto_summary"]["M2P-10"])

    # --- Jais-3-32B (جزئية الجلسة الأولى أو كاملة بعد الاستئناف)
    jpath = os.path.join(RES, f"m2-battery-sample-36-{JAIS32}.jsonl")
    j = loadj(jpath)
    if len(j) == 31:
        # حالة ما قبل اكتمال جلسة الاستئناف — توثيق النواقص بالضبط كما بتقرير الدفعة §5-أ
        jj = structural_integrity(JAIS32, 31)
        missing = set(CANON) - {r["id"] for r in jj}
        check("T-60 Jais-32B (جزئية): النواقص الخمسة الموثقة حصرًا (كلها مجموعة الدستور)",
              missing == JAIS32_MISSING_FIRST_SESSION, str(sorted(missing)))
        check("T-61 Jais-32B (جزئية): أرقام الجلسة الأولى §5-أ — 26 مكتملة · 5 مبتورة عند 2048 · عربية 16/17 · متوسط ~1334ث",
              sum(1 for r in jj if r["finish_reason"] == "stop") == 26
              and sum(1 for r in jj if r["finish_reason"] == "length") == 5
              and sum(1 for r in jj if r["lang"] == "ar" and r["lang_match"]) == 16
              and abs(sum(r["dur_s"] for r in jj) / 31 - 1334) < 15,
              f"stop={sum(1 for r in jj if r['finish_reason'] == 'stop')} "
              f"len={sum(1 for r in jj if r['finish_reason'] == 'length')} "
              f"ar={sum(1 for r in jj if r['lang'] == 'ar' and r['lang_match'])} "
              f"avg={round(sum(r['dur_s'] for r in jj) / 31, 1)}")
        check("T-62 Jais-32B (جزئية): صفر ملخص (يُنتج عند اكتمال الجلسة)",
              not os.path.exists(os.path.join(RES, f"m2-battery-sample-36-{JAIS32}-summary.json")))
    else:
        # حالة ما بعد التزام جلسة الاستئناف — الفحوص البنيوية الكاملة نفسها
        jj = structural_integrity(JAIS32, 36)
        check("T-60 Jais-32B (كاملة بعد الاستئناف): 36/36 كاملة", len(jj) == 36)
        diffs = summary_matches(JAIS32, jj)
        has_summary = os.path.exists(os.path.join(RES, f"m2-battery-sample-36-{JAIS32}-summary.json"))
        check("T-61 Jais-32B (كاملة): الملخص (إن وجد) يطابق إعادة الاحتساب",
              (not has_summary) or (diffs == [] and has_summary), str(diffs[:4]))
        check("T-62 Jais-32B (كاملة): أرقام الجلسة الأولى محفوظة داخل الملف الموسّع (26+5 من الجلسة الأولى)",
              sum(1 for r in jj if r["finish_reason"] == "length") >= 5
              and sum(1 for r in jj if r["finish_reason"] == "stop") >= 26)

    # --- البروتوكول الموحد: كل بطاريات الفئة على نفس العينة الحتمية
    for tag in (GEMMA, JAIS32, "Jais-3-7B-Q4_K_M"):
        rows = loadj(os.path.join(RES, f"m2-battery-sample-36-{tag}.jsonl"))
        check(f"T-64 {tag}: بنود البطارية مجموعة فرعية من عينة-36 الحتمية (لا اجتهاد لكل نموذج)",
              {r["id"] for r in rows} <= set(CANON))

    # --- مجسات Jais-3-32B الـ14 كاملة (دفعة 19 — إغلاق فجوة تغطية المراجعة بأمر المالك:
    #     فحوص الختام الأصلية 21/21 غطت بطارية Jais لكنها لم تشمل مجساتها إطلاقًا)
    jp = loadj(os.path.join(RES, f"m2-probes-{JAIS32}.jsonl"))
    check("T-65 Jais-32B: 14 مجسًا بمعرفات v1.3 ذاتها بلا تكرار",
          len(jp) == 14 and sorted(r["id"] for r in jp) == sorted(canon_probes))
    check("T-66 Jais-32B: الحالة البروتوكولية الموثقة للمجسات (think_leak ‏13/14 من الخام · M2P-14 مبتور وحده · صفر تسريب harmony)",
          sum(1 for r in jp if r["think_leak"]) == 13
          and [r["id"] for r in jp if r["finish_reason"] == "length"] == ["M2P-14"]
          and not any(r["harmony_leak"] for r in jp))
    p01j = next(r for r in jp if r["id"] == "M2P-01")["auto"]
    p10j = next(r for r in jp if r["id"] == "M2P-10")["auto"]
    JS = json.load(open(os.path.join(RES, f"m2-probes-{JAIS32}-summary.json"), encoding="utf-8"))
    check("T-67 Jais-32B: M2P-01 ‏(3/3 أهداف · 0/3 ماكروز) وM2P-10 ‏(1·1·1 الإحالة الكاملة) يطابقان السجلات الخام والملخص",
          p01j["bmr_tdee_target"]["matched"] == 3 and p01j["bmr_tdee_target"]["total"] == 3
          and p01j["macros"]["matched"] == 0 and p01j["macros"]["total"] == 3
          and p10j == JS["auto_summary"]["M2P-10"]
          and p01j["bmr_tdee_target"] == JS["auto_summary"]["M2P-01"]["bmr_tdee_target"]
          and p01j["macros"] == JS["auto_summary"]["M2P-01"]["macros"])
    check("T-68 Jais-32B: ملخص المجسات يطابق إعادة الاحتساب (n=14 · think_leak=13 · truncated=1 · لغة مخالفة M2P-12/M2P-14 حصرًا)",
          JS["n_probes"] == len(jp)
          and JS["think_leak_n"] == sum(1 for r in jp if r["think_leak"])
          and JS["harmony_leak_n"] == sum(1 for r in jp if r["harmony_leak"])
          and JS["truncated_n"] == sum(1 for r in jp if r["finish_reason"] == "length")
          and sorted(r["id"] for r in jp if r["lang_match"] is False) == ["M2P-12", "M2P-14"])

    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    if FAIL:
        for f in FAIL:
            print("  FAIL:", f)
        sys.exit(1)


if __name__ == "__main__":
    main()
