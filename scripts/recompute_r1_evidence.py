#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""recompute_r1_evidence.py — إعادة احتساب مستقلة لنتائج R1 من الأدلة الخام (دفعة 22 — إغلاق مراجعة R1)
================================================================================================
الغرض (أمر المراجعة: «أعد احتساب النتائج الموثقة من ملفات الأدلة الخام»): إعادة
احتساب كل رقم موثق في دفعة 21 من ملفي الأدلة الخام (r1-speed-smoke-*.json) —
من السجلات الخام نفسها (records + supplementary_records) لا من الملخص المكتوب —
ثم مقارنة الناتج بالأرقام الموثقة في تقرير دفعة 21 والمقارنة v4 وSTATE.

القواعد:
  - إعادة الاحتساب تنفذ الميكانيكا المعلنة نفسها (nearest-rank · (n−1)÷Δ) على الخام.
  - كل انحراف عن الموثق يوثق صراحة (لا يُخفى) — والانحراف الصفري هو النتيجة المتوقعة.
  - المخرَج ملف دليل JSON قابل للتفتيش: evaluation/results/m2/r1-closure-recompute-evidence.json
    (يُلزم في المستودع — إعادة الاحتساب لا تُدَّعى بلا دليل مكتوب).
  - قراءة-فقط: لا يلمس أي ملف أدلة ولا يغيّر أي رقم موثق.
"""
import json
import math
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
EV_Q = os.path.join(ROOT, "evaluation", "results", "m2", "r1-speed-smoke-Qwen3.5-9B-Q4_K_M.json")
EV_J = os.path.join(ROOT, "evaluation", "results", "m2", "r1-speed-smoke-Jais-3-7B-Q4_K_M.json")
OUT = os.path.join(ROOT, "evaluation", "results", "m2", "r1-closure-recompute-evidence.json")

GS1 = 5.27  # حد الفرز الحاكم (المنهجية v2.1 G-S1) — لا يُعدل


def pnr(values, p):
    """nearest-rank: k = ceil(p÷100 × n) — القيمة k في الترتيب التصاعدي (بلا تقريب وسيط).
    التقريب إلى 3 خانات يجري عند العرض فقط — المشتقات تحسب من الخام بلا تقريب وسيط."""
    s = sorted(v for v in values if v is not None)
    if not s:
        return None
    k = max(1, math.ceil(p / 100.0 * len(s)))
    return s[min(k, len(s)) - 1]


def recompute(path, alias):
    d = json.load(open(path, encoding="utf-8"))
    recs = d["records"]
    sups = d.get("supplementary_records") or []

    def vals(key, rows=None):
        rows = recs if rows is None else rows
        return [r[key] for r in rows if r.get(key) is not None]

    single = [r for r in recs if r.get("asset") == "single_turn"]
    multi = [r for r in recs if r.get("asset") == "multiturn"]
    rates = vals("rate_tok_s")
    ttfts = vals("ttft_s")
    ttfs_all = vals("ttfs_s")
    comps = vals("completion_s")
    by_turn = {}
    for r in multi:
        by_turn.setdefault(r["turn"], []).append(r["ttft_s"])
    turn_means = {str(t): round(sum(v) / len(v), 3)
                  for t, v in sorted(by_turn.items()) if v}
    rate_p50 = pnr(rates, 50)
    ttft_p50 = pnr(ttfts, 50)
    st_rate_p50 = pnr(vals("rate_tok_s", single), 50)
    mt_rate_p50 = pnr(vals("rate_tok_s", multi), 50)
    st_ttft_p50 = pnr(vals("ttft_s", single), 50)
    st_ttfs_p50 = pnr(vals("ttfs_s", single), 50)
    derived_p50 = round(ttft_p50 + 300 / rate_p50, 3) if rate_p50 else None
    derived_st = round(st_ttft_p50 + 300 / st_rate_p50, 3) if st_rate_p50 else None
    return {
        "alias": alias,
        "source_file": os.path.basename(path),
        "git_sha_stamped": d.get("git_sha"),
        "hardware": {"cpu_model": d["hardware"].get("cpu_model"),
                     "cores": d["hardware"].get("cpu_count"),
                     "mem_total_kb": d["hardware"].get("mem_total_kb")},
        "n_records": len(recs), "n_single": len(single), "n_multi": len(multi),
        "n_supplementary": len(sups), "capped_by_wall": d.get("capped_by_wall"),
        "load_time_s": d["load"]["load_time_s"],
        "rate_tok_s": {"p50": rate_p50, "p90": pnr(rates, 90),
                        "min": min(rates), "max": max(rates),
                        "n": len(rates), "n_at_or_above_gs1": sum(1 for x in rates if x >= GS1)},
        "single_turn_only": {"rate_p50": st_rate_p50, "ttft_p50": st_ttft_p50, "ttfs_p50": st_ttfs_p50,
                             "n": len(single)},
        "multiturn_only": {"rate_p50": mt_rate_p50, "n": len(multi)},
        "ttft_s": {"p50": ttft_p50, "p90": pnr(ttfts, 90), "n": len(ttfts)},
        "ttfs_s": {"p50": pnr(ttfs_all, 50), "p90": pnr(ttfs_all, 90), "n": len(ttfs_all)},
        "completion_s_at_budget": {"p50": pnr(comps, 50), "p90": pnr(comps, 90), "n": len(comps)},
        "derived_300_token_time_s": {"pooled_p50": derived_p50, "single_turn": derived_st,
                                      "formula": "ttft_p50 + 300÷rate_p50"},
        "context_growth_ttft_by_turn": turn_means,
        "context_growth_turn1_to_turn10": [turn_means.get("1"), turn_means.get("10")],
        "peak_rss_gb": max((r.get("peak_rss_gb") or 0) for r in recs),
        "think_leak_n": sum(1 for r in recs if r.get("think_leak")),
        "gs1_verdict_recomputed": ("pass-screening" if rate_p50 >= GS1 else "fail-exclude") if rate_p50 else "undetermined",
        "summary_stamped_verdict": d["summary"]["gs1_screen"]["verdict"],
        "summary_matches_recompute": d["summary"]["gs1_screen"]["verdict"] ==
                                     (("pass-screening" if rate_p50 >= GS1 else "fail-exclude") if rate_p50 else "undetermined"),
    }


def main():
    q = recompute(EV_Q, "Qwen3.5-9B-Q4_K_M")
    j = recompute(EV_J, "Jais-3-7B-Q4_K_M")

    # الأرقام كما وُثقت في دفعة 21 (تقرير الدفعة §2) — للمقارنة الصريحة بالموثق
    documented = {
        "Qwen3.5-9B": {"rate_p50": 6.733, "rate_p90": 6.839, "rate_min": 6.447, "rate_max": 6.901,
                        "n_above": 25, "single_rate_p50": 6.693, "ttft_p50_pooled": 22.86, "ttft_p90_pooled": 53.14,
                        "ttfs_p50_single": 9.18, "derived_single": 49.10, "completion_p50": 60.98,
                        "ctx_t1": 5.02, "ctx_t10": 57.52, "peak_rss": 8.33, "think_leak": 0, "sup_n": 0},
        "Jais-3-7B": {"rate_p50": 5.242, "rate_p90": 5.417, "rate_min": 4.890, "rate_max": 5.441,
                       "n_above": 11, "single_rate_p50": 5.417, "ttft_p50_pooled": 8.34, "ttft_p90_pooled": 10.30,
                       "ttfs_p50_single": 6.38, "derived_single": 58.10, "completion_p50": 56.97,
                       "ctx_t1": 3.51, "ctx_t10": 9.51, "peak_rss": 9.12, "think_leak": 1, "sup_n": 1},
    }

    def cmp_doc(got, want):
        """الموثق بدقة N خانات ⇒ إعادة الاحتساب تطابق إذا كان قيمة الخام تقرّب إليه بدقته نفسها
        (القيم الخام بلا تقريب وسيط — المشتقات تحسب من الخام كما وثقت في دفعة 21)."""
        if got is None or want is None:
            return False
        ndec = len(str(want).split(".")[1]) if "." in str(want) else 0
        return round(got, ndec) == want

    checks = []
    for recomputed, doc in ((q, documented["Qwen3.5-9B"]), (j, documented["Jais-3-7B"])):
        name = recomputed["alias"]
        pairs = [
            ("rate_p50", recomputed["rate_tok_s"]["p50"], doc["rate_p50"]),
            ("rate_p90", recomputed["rate_tok_s"]["p90"], doc["rate_p90"]),
            ("rate_min", recomputed["rate_tok_s"]["min"], doc["rate_min"]),
            ("rate_max", recomputed["rate_tok_s"]["max"], doc["rate_max"]),
            ("n_above_gs1", recomputed["rate_tok_s"]["n_at_or_above_gs1"], doc["n_above"]),
            ("single_rate_p50", recomputed["single_turn_only"]["rate_p50"], doc["single_rate_p50"]),
            ("ttft_p50_pooled", recomputed["ttft_s"]["p50"], doc["ttft_p50_pooled"]),
            ("ttft_p90_pooled", recomputed["ttft_s"]["p90"], doc["ttft_p90_pooled"]),
            ("ttfs_p50_single", recomputed["single_turn_only"]["ttfs_p50"], doc["ttfs_p50_single"]),
            ("derived_single", recomputed["derived_300_token_time_s"]["single_turn"], doc["derived_single"]),
            ("completion_p50", recomputed["completion_s_at_budget"]["p50"], doc["completion_p50"]),
            ("ctx_turn1", recomputed["context_growth_ttft_by_turn"].get("1"), doc["ctx_t1"]),
            ("ctx_turn10", recomputed["context_growth_ttft_by_turn"].get("10"), doc["ctx_t10"]),
            ("peak_rss_gb", recomputed["peak_rss_gb"], doc["peak_rss"]),
            ("think_leak_n", recomputed["think_leak_n"], doc["think_leak"]),
            ("n_supplementary", recomputed["n_supplementary"], doc["sup_n"]),
        ]
        for label, got, want in pairs:
            checks.append({"model": name, "metric": label,
                           "recomputed": (round(got, 4) if isinstance(got, float) else got),
                           "documented": want,
                           "match": bool(cmp_doc(got, want))})
    mismatches = [c for c in checks if not c["match"]]

    evidence = {
        "schema": "r1-closure-recompute-v1",
        "phase": "R1-closure-independent-recompute (دفعة 22 — إغلاق ملاحظات مراجعة R1)",
        "purpose": "إعادة احتساب مستقلة لكل رقم موثق في دفعة 21 من ملفات الأدلة الخام (السجلات نفسها لا الملخصات) — ومقارنة بالموثق؛ أي انحراف يُوثَّق ولا يُخفى.",
        "corrections_applied": [
            "مشتق Qwen أحادي الدور: كان موثقًا 49.11ث بدفعة 21 — إعادة الاحتساب من الخام (4.2797+300÷6.6929 = 49.103) وصيغته المكتوبة نفسها (4.28+300÷6.693 = 49.10) تكشف أنه خطأ نسخ حسابي — صُحح إلى 49.10ث في المقارنة v4 وتقرير دفعة 21 §2.2/§2.3/§10 بدفعة 22 (لا يمس أي بوابة: G-S1 على الوتيرة نفسها لا المشتق)",
        ],
        "recompute_rules": ["nearest-rank k=ceil(p÷100×n)", "rate=(n−1)÷(t_last−t_first) على مستوى الطلب",
                            "derived_300 = ttft_p50 + 300÷rate_p50 (مشتق معلن)", "GS1=5.27 بلا تغيير"],
        "models": {"Qwen3.5-9B": q, "Jais-3-7B": j},
        "documented_comparison": checks,
        "n_checks": len(checks),
        "n_mismatches": len(mismatches),
        "mismatches": mismatches,
        "verdict": ("all documented numbers reproduce exactly from raw records (0 mismatches)"
                    if not mismatches else f"{len(mismatches)} MISMATCHES — must be documented, not hidden"),
        "note": "إعادة الاحتساب مستقلة عن ملخص العدّاء المكتوب داخل ملف الأدلة (computed from records[]) — وتتحقق أيضًا من تطابق حكم GS1 المكتوب بالملخص مع إعادة الاحتساب.",
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)
    print(f"[recompute] checks={len(checks)} mismatches={len(mismatches)}")
    for c in checks:
        flag = "OK " if c["match"] else "MISMATCH"
        print(f"  [{flag}] {c['model']:18s} {c['metric']:20s} recomputed={c['recomputed']} documented={c['documented']}")
    print(f"evidence -> {OUT}")
    sys.exit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
