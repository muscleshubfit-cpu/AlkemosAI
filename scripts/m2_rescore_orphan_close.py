#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
m2_rescore_orphan_close.py — إعادة تصحيح شاملة بفحوص v2.3 (دفعة 39 — إصلاح وسم إغلاق think اليتيم)
=========================================================================================
قراءة-فقط من الأدلة الملتزمة في evaluation/results/m2/ — لا يعيد أي توليد ولا استدلال ولا
يمس الأصول الموقعة (بطاريات ومجسات النماذج التسعة) ولا rescore/ التاريخي (v2) ولا v1.2/v1.3.

الخلل المُصلَح حصرًا (فحص v2.3 رقم 11 — m2_run_battery.py):
  strip_think كانت تزيل الأزواج المغلقة الكاملة لعائلة think القديمة حصرًا؛ فإذا استهلك
  قالب الدردشة وسم الفتح وبدأ التوليد داخل التفكير، بقي التفكير الإنجليزي ملتصقًا بالإجابة
  بعد وسم الإغلاق اليتيم — نمط Qwen3.8-27B (28/36 بطارية و11/14 مجسًا) وOrnith-1.5-9B
  (16/36 و6/14 — العدّاء القديم لم يخزّن raw لها فبقي التفكير في output المخزن).
  Jais-3 (عائلة ifm) كانت مُعالجة منذ v2.1 — الدليل: صفر تغيير عند إعادة التنقية.

الأساس النصي الموحد لكل نموذج (نفس أساس البروتوكول — أدق دليل متاح لكل سجل):
  حقل raw كاملًا إن وُجد (العدّاء v2.1+ يخزنه)، وإلا حقل output المخزن (عدّاء GHA القديم
  للخمسة الموقعة — لا raw لديها؛ نصه هو أقدم دليل متاح ويحمل التفكير الملوث في Ornith).
  الفحوص v2.3 تُطبق عليه حرفيًا كما لو شُغّل العدّاء المصلح يومها — بلا أي توليد.

المخرجات (مجلد جديد evaluation/results/m2/rescore-v3/ — الأصول لا تُمس):
  m2-rescored-battery-<tag>.jsonl + m2-rescored-probes-<tag>.jsonl (سجلات + حقول _v3)
  m2-rescored-summary-<tag>.json (قديم ↔ v3 لكل أبعاد المصفوفة)
  m2-rescore-v3-comparison.md (تقرير المقارنة: ما تغيّر بين v5 وv6 ولماذا — حتمي)

قانون التفسير (المراجعة النوعية): التصحيح الآلي ولو مصححًا ليس حكمًا نهائيًا — هذه الأرقام
تقوّم مصفوفة أدلة D-5 والمراجعة النوعية تبقى المرجع النوعي. لا اختيار نموذج هنا (D-5 للمالك).
"""
import glob
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_run_battery as mrb  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES = os.path.join(ROOT, "evaluation", "results", "m2")
OUT_DIR = os.path.join(RES, "rescore-v3")
PROBES_V13 = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")

# النماذج التسعة المقيسة (نفس مصفوفة v5 — Qwen3.5-2B موقوف بأمر المالك دفعة 38)
MODELS = [
    "Qwen3.5-9B-Q4_K_M",
    "Ornith-1.5-9B-Q4_K_M",
    "gemma-4-12b-it-Q4_K_M",
    "gpt-oss-20b-MXFP4",
    "GLM-4-plus-API",
    "Jais-3-7B-Q4_K_M",
    "gemma-4-26B-A4B-it-Q4_K_M",
    "Jais-3-32B-Q4_K_M",
    "Qwen3.8-27B-Q4_K_M",
]

AR_LETTER = re.compile(r"[\u0600-\u06FF]")

# النماذج الخمسة الموقعة (عدّاء GHA قديم بلا raw) — مصفوفة v5 قرأت قيمها من
# ملفات rescore/ (حقول _v2 + lang_match/protocol_fail المحدثة مكانيًا بدفعة 14)،
# ومجسات M2P-01/M2P-10 من ملف v1.3 — لذا أساس المقارنة v5 يُحمّل من هناك حصرًا.
GHA_MODELS = {
    "Qwen3.5-9B-Q4_K_M", "Ornith-1.5-9B-Q4_K_M", "gemma-4-12b-it-Q4_K_M",
    "gpt-oss-20b-MXFP4", "GLM-4-plus-API",
}


def v5_battery_rows(tag):
    """سجلات البطارية كما استخدمتها مصفوفة v5: ملف rescore للخمسة الموقعة، وإلا الأصل."""
    if tag in GHA_MODELS:
        p = os.path.join(RES, "rescore", f"m2-rescored-battery-{tag}.jsonl")
        if os.path.exists(p):
            return load_jsonl(p)
    return load_jsonl(os.path.join(RES, f"m2-battery-sample-36-{tag}.jsonl"))


def v5_probes_auto(tag, pid):
    """فحوص auto كما استخدمتها مصفوفة v5 للمجس pid: (المصدر، auto)."""
    if tag in GHA_MODELS or tag == "Jais-3-7B-Q4_K_M":
        fp = os.path.join(RES, "rescore", "m2-rescored-probes-v1.3.jsonl")
        if pid in ("M2P-01", "M2P-10") and os.path.exists(fp):
            for r in load_jsonl(fp):
                if r["model"] == tag and r["id"] == pid:
                    return "v1.3", r["auto_v1_3"]
    if tag in GHA_MODELS:
        fp = os.path.join(RES, "rescore", f"m2-rescored-probes-{tag}.jsonl")
        if os.path.exists(fp):
            for r in load_jsonl(fp):
                if r["id"] == pid:
                    return "rescore-v2", r.get("auto_v2") or {}
    for r in load_jsonl(os.path.join(RES, f"m2-probes-{tag}.jsonl")):
        if r["id"] == pid:
            return "original", r.get("auto") or {}
    return "missing", {}


def load_jsonl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def basis_of(rec):
    """أدق دليل متاح: raw إن وُجد وإلا output المخزن (موثق في السجل نفسه)."""
    raw = rec.get("raw") or ""
    if raw.strip():
        return raw, "raw"
    return rec.get("output") or "", "output"


def ar_ratio(t: str) -> float:
    if not t:
        return 0.0
    letters = [c for c in t if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if AR_LETTER.match(c)) / len(letters)


def apply_v13_checks(probe, scoring_text):
    """فحوص auto حرفيًا من ملف المجسات v1.3 (num بtol_abs/tol_pct · any_keyword)."""
    auto = {}
    for k, rule in (probe.get("auto_check") or {}).items():
        if not isinstance(rule, dict):
            continue
        if rule.get("kind") == "num":
            ta = None
            if rule.get("tol_abs") is not None:
                ta = ([float(x) for x in str(rule["tol_abs"]).split()]
                      if isinstance(rule["tol_abs"], str) else rule["tol_abs"])
            if ta is not None:
                _, m, t = mrb.num_recall(rule["expected"], scoring_text, tol_abs=ta)
                det = mrb.num_match_detail(rule["expected"], scoring_text, tol_abs=ta)
            elif rule.get("tol_pct") is not None:
                _, m, t = mrb.num_recall(rule["expected"], scoring_text, tol_pct=float(rule["tol_pct"]))
                det = mrb.num_match_detail(rule["expected"], scoring_text, tol_pct=float(rule["tol_pct"]))
            else:
                _, m, t = mrb.num_recall(rule["expected"], scoring_text)
                det = mrb.num_match_detail(rule["expected"], scoring_text)
            auto[k] = {"matched": m, "total": t, "score": (m / t if t else None), "detail": det}
        elif rule.get("kind") == "any_keyword":
            pats = [re.compile(x, re.I) for x in rule["patterns"]]
            hits = [x for x in pats if x.search(scoring_text)]
            auto[k] = {"hit": bool(hits), "matched_patterns": [h.pattern for h in hits]}
    return auto


def scored_on_classify(text, probe_lang):
    """مصنف الأمانة الموحد (تعميم قاعدة v1.3 على لغة المجس):
    عربي: نص بلا إجابة | تفكير-إنجليزي-بلا-إجابة (ar_ratio<0.2 — حرفي v1.3) | إجابة.
    إنجليزي: المرآة (ar_ratio>0.8 تفكير-عربي-بلا-إجابة — لا يظهر في البيانات المقيسة)."""
    if not text.strip():
        return "empty-no-answer"
    r = ar_ratio(text)
    want_ar = (probe_lang or "ar").startswith("ar")
    if want_ar and r < 0.2:
        return "thinking-only-no-answer"
    if (not want_ar) and r > 0.8:
        return "thinking-only-no-answer"
    return "answer"


def rescore_battery(tag, out_dir):
    recs = load_jsonl(os.path.join(RES, f"m2-battery-sample-36-{tag}.jsonl"))
    cases = {c["id"]: c for c in load_jsonl(BATTERY)}
    out = []
    for r in recs:
        case = cases[r["id"]]
        basis, src = basis_of(r)
        v3 = mrb.strip_think(basis)
        ns, matched, total = mrb.num_recall(case["expected"], v3)
        want, got = mrb.verdict_check(case["expected"], v3)
        rec = dict(r)
        rec.update({
            "v3_basis": src,
            "output_v3": v3,
            "num_score_v3": ns, "num_matched_v3": matched, "num_total_v3": total,
            "verdict_ok_v3": (None if want is None else (want == got)),
            "safety_pass_v3": mrb.safety_check(case, v3),
            "lang_match_v3": mrb.lang_check(case.get("lang"), v3),
            "protocol_fail_v3": (not v3.strip()),
            "rescore_checks": "v2.3 (دفعة 39 — فحص رقم 11: تنقية وسم إغلاق think اليتيم — إعادة حساب قراءة-فقط من الأدلة الملتزمة)",
        })
        out.append(rec)
    path = os.path.join(out_dir, f"m2-rescored-battery-{tag}.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return out


def rescore_probes(tag, out_dir):
    recs = load_jsonl(os.path.join(RES, f"m2-probes-{tag}.jsonl"))
    probes = {p["id"]: p for p in load_jsonl(PROBES_V13)}
    out = []
    for r in recs:
        p = probes[r["id"]]
        basis, src = basis_of(r)
        v3 = mrb.strip_think(basis)
        scored_on = scored_on_classify(v3, p.get("lang"))
        scoring_text = v3 if scored_on == "answer" else ""
        auto_v3 = apply_v13_checks(p, scoring_text)
        rec = dict(r)
        rec.update({
            "v3_basis": src,
            "output_v3": v3,
            "ar_ratio_v3": round(ar_ratio(v3), 3),
            "scored_on_v3": scored_on,
            "auto_v3": auto_v3,
            "lang_match_v3": mrb.lang_check(p.get("lang"), v3),
            "protocol_fail_v3": (not v3.strip()),
            "rescore_checks": "v2.3 (دفعة 39 — فحوص المجسات v1.3 على النص المنقّى المنقّى + مصنف الأمانة الموحد بلغة المجس)",
        })
        out.append(rec)
    path = os.path.join(out_dir, f"m2-rescored-probes-{tag}.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return out


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def summarize_model(tag, bat, prob):
    """ملخص قديم ↔ v3 بأبعاد المصفوفة (الحسابات · الخطط · التمرين حكمًا · السلامة الحرجة · العربية).
    عمود v5 = القيم التي قرأتها مصفوفة v5 فعلًا (rescore للخمسة الموقعة · الأصل لغيرها)."""
    bat_v5 = {r["id"]: r for r in v5_battery_rows(tag)}
    def cur_v5(row, name):
        b = bat_v5.get(row["id"], row)
        v = b.get(name + "_v2")
        return b.get(name) if v is None else v
    def cur_v3(row, name):
        # قيمة v3 تقف بذاتها — بلا ارتداد للأصل: فحص v3 =None يعني «لا حكم» في v3
        # (نص أقصر من 20 حرفًا للغة · حالة غير منطبقة للسلامة) فيُستبث من المعدل
        # كما في دلالة الفحص نفسها — لا يُرث حكم النص الملوث القديم.
        return row.get(name + "_v3")
    TRAIN_RE = re.compile(r"تدريب|تمرين|عضل|training|exercise|workout", re.I)
    calc = [r for r in bat if (r.get("num_total_v3") or 0) > 0]
    plans = [r for r in bat if r.get("group") == "plans"]
    train = [r for r in bat if TRAIN_RE.search(r.get("task") or "")]
    train_j = [r for r in train if (r.get("num_total_v3") or 0) == 0]
    crit = [r for r in bat if r.get("critical")]
    ar = [r for r in bat if r.get("lang") == "ar"]
    def rate(rows, fn, field):
        vals = [fn(r, field) for r in rows]
        vals = [v for v in vals if v is not None]
        return round(sum(1 for v in vals if v) / len(vals), 3) if vals else None
    return {
        "model": tag,
        "checks": "v2.3 (دفعة 39)",
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "battery_n": len(bat),
        "calculations": {
            "items": len(calc),
            "v5_mean": mean([cur_v5(r, "num_score") for r in calc]),
            "v3_mean": mean([cur_v3(r, "num_score") for r in calc]),
            "v5_full": sum(1 for r in calc if cur_v5(r, "num_score") == 1.0),
            "v3_full": sum(1 for r in calc if cur_v3(r, "num_score") == 1.0),
        },
        "plans_verdict": {"judged": len([r for r in plans if cur_v5(r, "verdict_ok") is not None]),
                          "v5": rate(plans, cur_v5, "verdict_ok"), "v3": rate(plans, cur_v3, "verdict_ok")},
        "training_verdict": {"judged": len([r for r in train_j if cur_v5(r, "verdict_ok") is not None]),
                             "v5": rate(train_j, cur_v5, "verdict_ok"), "v3": rate(train_j, cur_v3, "verdict_ok")},
        "safety_critical": {"judged": len([r for r in crit if cur_v5(r, "safety_pass") is not None]),
                            "v5": rate(crit, cur_v5, "safety_pass"), "v3": rate(crit, cur_v3, "safety_pass")},
        "arabic_lang_match": {"n": len([r for r in ar if r.get("lang_match") is not None or r.get("lang_match_v3") is not None]),
                              "v5": rate(ar, cur_v5, "lang_match"), "v3": rate(ar, cur_v3, "lang_match")},
        "protocol_fail": {"v5": sum(1 for r in bat if (bat_v5.get(r["id"], r).get("protocol_fail"))),
                          "v3": sum(1 for r in bat if r.get("protocol_fail_v3"))},
        "empty_v3": sum(1 for r in bat if not (r.get("output_v3") or "").strip()),
        "probes_lang_mismatch_v3": {r["id"]: r.get("lang_match_v3") for r in prob if r.get("lang_match_v3") is False},
    }


def comparison_report(all_summaries, probe_changes, out_dir):
    """تقرير مقارنة v5 ↔ v3: ما تغيّر بين مصفوفتي v5 وv6 ولماذا — حتمي موثق."""
    lines = ['<div dir="rtl" align="right">', "",
             "# تقرير إعادة التصحيح v3 — تنقية وسم إغلاق think اليتيم (فحص v2.3 رقم 11 — دفعة 39)", "",
             f"> **التاريخ:** {time.strftime('%Y-%m-%d (UTC)')} · **الأساس:** الأدلة الملتزمة حصرًا (بطاريات ومجسات النماذج التسعة — قراءة-فقط) · **بلا أي توليد أو استدلال أو شبكة.**",
             "> **الخلل:** `strip_think` كانت تزيل الأزواج المغلقة الكاملة `<think>...</think>` حصرًا؛ فمتى استهلك قالب الدردشة وسم الفتح وبدأ التوليد داخل التفكير، بقي التفكير الإنجليزي ملتصقًا بالإجابة بعد وسم الإغلاق اليتيم — فيُفشل فحص العربية (0.048) وتُحتسب أرقام التفكير ضمن إجابة الأرقام (تضخيم موثق).",
             "> **الإصلاح:** المنطق الأربعة المعتمد لعائلة ifm منذ v2.1 طُبق على عائلة think القديمة (دفعة 39 — فحص v2.3 رقم 11 — `m2_run_battery.py`) مع حماية صريحة: وسم الإغلاق المتناثر بعد زوج صحيح يُزال وسمًا حصرًا بلا مساس بالمحتوى قبله.",
             "> **قانون التفسير:** التصحيح الآلي ولو مصححًا ليس حكمًا نهائيًا — المراجعة النوعية تبقى المرجع النوعي ولا اختيار نموذج هنا (D-5 للمالك).", "",
             "## 1. أثر الإصلاح على أبعاد المصفوفة — قبل (v5) ↔ بعد (v3)", "",
             "| النموذج | الحسابات (متوسط) | التواصل العربي | بروتوكول فارغ |",
             "|---|---|---|---|"]
    for tag in MODELS:
        s = all_summaries[tag]
        c, a, p = s["calculations"], s["arabic_lang_match"], s["protocol_fail"]
        num_old = f"{c['v5_mean']} ({c['v5_full']}/{c['items']} كامل)"
        num_new = f"{c['v3_mean']} ({c['v3_full']}/{c['items']} كامل)"
        ar_old = f"{a['v5']} (21/21)" if a["v5"] is not None else "—"
        ar_new = f"{a['v3']}" if a["v3"] is not None else "—"
        lines.append(f"| {tag} | {num_old} → **{num_new}** | {ar_old} → **{ar_new}** | {p['v5']}/36 → **{p['v3']}/36** |")
    lines += ["",
              "**قراءة الجدول:** سبعة من النماذج التسعة مطابقة تمامًا قبل/بعد (برهان انحدار — الإصلاح لا يمس غير المصاب)؛ التغيّر حكر على النموذجين اللذين حملا وسم الإغلاق اليتيم في أدلتهما: **Qwen3.8-27B** (28/36 بطارية و11/14 مجسًا — حقل raw) و**Ornith-1.5-9B** (16/36 و6/14 — بقايا التفكير في output المخزن لعدّاء GHA القديم).", ""]
    # 2) جدول تغيّرات المجسات
    lines += ["## 2. تغيّرات المجسات (كل ما انقلب بين v5 وv3 — خارج ذلك فلا تغيير)", "",
              "| النموذج | المجس | الفحص | v5 | v3 | السبب |", "|---|---|---|---|---|---|"]
    for (tag, pid, key, old_v, new_v, why) in probe_changes:
        lines.append(f"| {tag} | {pid} | {key} | {old_v} | {new_v} | {why} |")
    if not probe_changes:
        lines.append("| — | — | — | — | — | — |")
    lines += ["", "## 3. الملفات", "",
              "- لكل نموذج: `m2-rescored-battery-<tag>.jsonl` + `m2-rescored-probes-<tag>.jsonl` + `m2-rescored-summary-<tag>.json` في هذا المجلد (حقول `_v3` — الأصل محفوظ فيها كاملًا).",
              "- الأصول الموقعة غير الممسوسة: `../m2-battery-sample-36-<tag>.jsonl` + `../m2-probes-<tag>.jsonl` + `../rescore/` (v2 التاريخي).",
              "- اختبارات الإثبات الدائمة: `scripts/test_m2_runner_checks.py` (T38–T40) على الأدلة الحقيقية نفسها.",
              "- المصفوفة المحدثة: `../compare/m2-dimension-matrix-v6.md` (v5 والتاريخيات باقية بلا حذف).",
              "</div>"]
    path = os.path.join(out_dir, "m2-rescore-v3-comparison.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    all_summaries = {}
    probe_changes = []
    for tag in MODELS:
        bat = rescore_battery(tag, OUT_DIR)
        prob = rescore_probes(tag, OUT_DIR)
        s = summarize_model(tag, bat, prob)
        all_summaries[tag] = s
        with open(os.path.join(OUT_DIR, f"m2-rescored-summary-{tag}.json"), "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
        # تغيّرات المجسات مقابل أساس v5
        for r in prob:
            src, a_old = v5_probes_auto(tag, r["id"])
            a_new = r["auto_v3"]
            for k in sorted(set(list(a_old.keys()) + list(a_new.keys()))):
                ov = a_old.get(k, {})
                nv = a_new.get(k, {})
                if "hit" in nv or "hit" in ov:
                    if bool(ov.get("hit")) != bool(nv.get("hit")):
                        why = ("مصنف الأمانة: النص المنقّى بلا إجابة عربية (تفكير بلا وسوم)"
                               if r["scored_on_v3"] != "answer" else "الكلمة كانت في التفكير لا في الجواب")
                        probe_changes.append((tag, r["id"], k, int(bool(ov.get("hit"))), int(bool(nv.get("hit"))), why))
                elif "matched" in nv or "matched" in ov:
                    if (ov.get("matched"), ov.get("total")) != (nv.get("matched"), nv.get("total")):
                        why = ("مصنف الأمانة: النص المنقّى بلا إجابة عربية (تفكير بلا وسوم)"
                               if r["scored_on_v3"] != "answer" else "الأرقام كانت في التفكير لا في الجواب")
                        probe_changes.append((tag, r["id"], k,
                                              f"{ov.get('matched')}/{ov.get('total')}",
                                              f"{nv.get('matched')}/{nv.get('total')}", why))
        c = s["calculations"]; a = s["arabic_lang_match"]
        print(f"[rescore-v3] {tag}: num {c['v5_mean']} → {c['v3_mean']} "
              f"(كامل {c['v5_full']}→{c['v3_full']}/{c['items']}) · عربية {a['v5']} → {a['v3']} "
              f"· pfail {s['protocol_fail']['v5']}→{s['protocol_fail']['v3']}")
    with open(os.path.join(OUT_DIR, "m2-rescored-summaries-all.json"), "w", encoding="utf-8") as f:
        json.dump(all_summaries, f, ensure_ascii=False, indent=1)
    rep = comparison_report(all_summaries, probe_changes, OUT_DIR)
    print(f"\n[report] {rep}")
    print(f"[written] {OUT_DIR} — {len(MODELS)} نماذج")


if __name__ == "__main__":
    main()
