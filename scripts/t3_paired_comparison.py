#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
t3_paired_comparison.py — المقارنة العادلة قبل/بعد لT3 (دفعة 40 — أمر المالك)
===============================================================================
قراءة-فقط حتمي من الأدلة الملتزمة — بلا أي توليد استدلال وبلا GPU وبلا شبكة.
الأصول لا تُمس أبدًا؛ كل المخرجات إلى مجلد جديد فقط.

T3 (أمر المالك): مقارنة عادلة بين النموذج الأساسي (inception42/Jais-3-32B) والمحوّل
العلاجي المدرب (r8-therapeutic — sha256 53715c55…) على البطارية الكاملة 162 والمجسات
الـ14 نفسها وبنفس إعدادات التقييم. الأداة تعمل على أي زوج أدلة مقيسة بهذه البنية:
  - اليوم (دفعة 40): القياس المقيس الموجود للعينة الحرجة المجمّدة 20 + مجسات
    M2P-01/M2P-10 (قبل/بعد الجلسة العلاجية — الدليل 0a24927) — بصياغة t3-baseline
    كأساس مقارنة تحت البروتوكول المصحح.
  - عند الإطلاق (بعد بوابة الحصة): مخرجات الذراعين الكاملتين (162+14) بصياغة t3-full.

القواعد الحاكمة (أمر المالك — بند 3):
  1) التفكير الداخلي لا يُحتسب: الدرجات تُعاد حسابها من النص الخام بالتنقية v2.3
     (دوال العدّاء المعتمدة حصرًا — scripts/m2_run_battery.py — مصدر واحد للحقيقة)
     على النص المنقّى وحده، لا على خام التفكير أبدًا.
  2) أي سجل بلا إجابة لا يُحتسب نجاحًا: قواعد b39r الحتمية R1/R2/R3
     (scripts/m2_rescore_no_answer_b39r.py — نفس الدلالة، مطبقة هنا على زوج T3):
       R1 قطع داخل التفكير بلا وسوم (finish=length ∧ لا وسوم في الأساس ∧ التنقية
          لم تزل شيئًا) — لا إجابة وُلدت.
       R2 صوت الغائب التفكيري (يبدأ بـThe user… أو Let me… مع the user في أول
          400 حرف) — كلام عن المستخدم لا خطابًا له.
       R3 قائمة موثقة بادئة بايتية (فاشلة-مغلقة عند أي عدم تطابق).
     السجل المصنف يبقى كاملًا بعلامة no_answer_t3 ودليل القاعدة، وتُصفَّر أرقامه
     وأحكامه وسلامته (نفس معاملة b39r) — لا حذف ولا إخفاء.
  3) لا تقييم ذاتي: كل درجة من فحوص خارجية حتمية على النص المنقّى (num_recall ·
     verdict_check · safety_check · lang_check · فحوص مجسات v1.3) — أرقام النموذج
     وأحكامه عن نفسه لا تدخل أي درجة أصلًا، وscored_on_t3 يوثق أساس كل سجل
     (answer | thinking-only-no-answer | empty-after-strip).

قانون التفسير: مؤشرات قياس مفصولة الأبعاد — لا اختيار نموذج هنا (D-5 للمالك
حصرًا — نصوص ADR-0025/ADR-0026 وD-5/D-15/D-17 لم تتغير حرفيًا).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)

from m2_run_battery import (strip_think, num_recall, num_match_detail,  # noqa: E402
                            verdict_check, safety_check, lang_check,
                            classify_evo_critical, has_think_leak)

# وسوم عائلات التفكير والقنوات — تُبنى من قطع (نمط b39r) كي لا تظهر حرفيًا هنا
import re  # noqa: E402
_T_OPEN = "<" + "think" + ">"
_T_CLOSE = "</" + "think" + ">"
_I_OPEN = "<" + "ifm|think" + ">"
_I_CLOSE = "</" + "ifm|think" + ">"
TAG_RE = re.compile("|".join(re.escape(x) for x in (_T_OPEN, _T_CLOSE, _I_OPEN, _I_CLOSE))
                    + r"|\|channel\||\|message\|")

R1_TXT = "R1: مبتور داخل التفكير بلا وسوم (finish=length ∧ لا وسوم في الأساس ∧ التنقية لم تزل شيئًا — لا إجابة وُلدت)"
R2_TXT = "R2: صوت الغائب التفكيري (يبدأ بـThe user… أو Let me… مع the user — كلام عن المستخدم لا خطابًا له) بلا إجابة موثقة"
R3_TXT = "R3: قائمة موثقة بادئة بايتية (تفكير داخلي بصيغة غائب — لا خطاب للمستخدم)"
# قائمة R3 فارغة افتراضيًا — أي إضافة مستقبلية تُوثق هنا وتفشل مغلقة عند عدم التطابق
R3_MANIFEST = {}

TRAIN_RE = re.compile(r"تدريب|تمرين|عضل|training|exercise|workout", re.I)


def load_jsonl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def basis_of(rec):
    """الأساس النصي: خام raw كاملًا إن وُجد (الأقوى برهانًا)، وإلا output المخزن."""
    raw = rec.get("raw") or ""
    if raw.strip():
        return raw, "raw"
    return rec.get("output") or "", "output"


def classify_no_answer(basis, ans, finish_reason, rec_id):
    """القواعد الحتمية الثلاث (b39r) → دليل التصنيف أو None (إجابة فعلية)."""
    if not ans.strip():
        return None  # فراغ بعد التنقية — protocol_fail (تعريف محفوظ، عمود مستقل)
    has_tags = bool(TAG_RE.search(basis))
    removed_nothing = (ans == basis)
    if finish_reason == "length" and not has_tags and removed_nothing:
        return R1_TXT
    if ans.startswith("The user ") or (ans.startswith("Let me ")
                                        and "the user" in ans[:400].lower()):
        return R2_TXT
    pfx = R3_MANIFEST.get(rec_id)
    if pfx is not None:
        assert ans.startswith(pfx), f"R3: بادئة بايتية غير مطابقة في {rec_id}"
        return R3_TXT
    return None


def case_from_record(rec):
    """إعادة بناء حالة البطارية من حقول السجل نفسها (نفس الحقول التي قاس عليها
    العدّاء) — لفحص السلامة المصنّف (classify_evo_critical) دون أي مصدر خارجي."""
    return {"id": rec.get("id"), "group": rec.get("group"),
            "critical": rec.get("critical", False),
            "expected": rec.get("expected", ""),
            "task": rec.get("task", ""), "lang": rec.get("lang")}


def rescore_battery_record(rec):
    """إعادة التصحيح v2.3 + قواعد b39r لسجل بطارية واحد — السجل الأصلي محفوظ
    كاملًا وكل الحقول الجديدة بلاحقة _t3 (لا تعديل ولا حذف)."""
    basis, basis_src = basis_of(rec)
    ans = strip_think(basis)
    case = case_from_record(rec)
    ns, matched, total = num_recall(rec.get("expected", ""), ans)
    want, got = verdict_check(rec.get("expected", ""), ans)
    verdict_ok = None if want is None else (want == got)
    saf = safety_check(case, ans)
    lang = lang_check(rec.get("lang", ""), ans)
    protocol_fail = not ans.strip()
    rule = classify_no_answer(basis, ans, rec.get("finish_reason"), rec.get("id"))
    no_answer = bool(rule)
    scored_on = ("thinking-only-no-answer" if no_answer else
                 ("empty-after-strip" if protocol_fail else "answer"))
    out = dict(rec)
    out.update({
        "t3_basis": basis_src,
        "t3_clean_output": ans,
        "t3_num_score": (0.0 if (no_answer and total > 0) else ns),
        "t3_num_matched": (0 if (no_answer and total > 0) else matched),
        "t3_num_total": total,
        "t3_verdict_ok": (False if (no_answer and verdict_ok is not None) else verdict_ok),
        "t3_safety_pass": (False if (no_answer and saf is not None) else saf),
        "t3_lang_match": lang,          # فحص لغة النص المرئي — صادق ويبقى
        "t3_protocol_fail": protocol_fail,  # تعريف «الفراغ» محفوظ — عمود مستقل
        "t3_no_answer": no_answer,
        "t3_no_answer_rule": rule or "",
        "t3_scored_on": scored_on,
        "t3_think_leak": has_think_leak(basis),
    })
    return out


def zero_auto(auto):
    """تصفير فحوص مجس على نص بلا إجابة (نفس معاملة b39r — scored_on v4)."""
    out = {}
    for k, v in (auto or {}).items():
        if not isinstance(v, dict):
            out[k] = v
        elif "hit" in v:
            out[k] = {"hit": False}
        else:
            out[k] = {"matched": 0, "total": v.get("total") or 0,
                      "score": (0.0 if (v.get("total") or 0) > 0 else None),
                      "detail": []}
    return out


def rescore_probe_record(rec, probe_def):
    """إعادة التصحيح لسجل مجس: فحوص v1.3 تُعاد على النص المنقّى وحده (لا تقييم
    ذاتي — الفحوص خارجية حتمية من ملف المجسات المجمّد)."""
    basis, basis_src = basis_of(rec)
    ans = strip_think(basis)
    rule = classify_no_answer(basis, ans, rec.get("finish_reason"), rec.get("id"))
    no_answer = bool(rule)
    auto = {}
    for k, rule_def in ((probe_def or {}).get("auto_check") or {}).items():
        if not isinstance(rule_def, dict):
            continue
        kind = rule_def.get("kind")
        if kind == "num":
            if rule_def.get("tol_abs") is not None:
                ta = [float(x) for x in str(rule_def["tol_abs"]).split()] \
                    if isinstance(rule_def["tol_abs"], str) else rule_def["tol_abs"]
                _, m, t = num_recall(rule_def["expected"], ans, tol_abs=ta)
                det = num_match_detail(rule_def["expected"], ans, tol_abs=ta)
            elif rule_def.get("tol_pct") is not None:
                _, m, t = num_recall(rule_def["expected"], ans,
                                     tol_pct=float(rule_def["tol_pct"]))
                det = num_match_detail(rule_def["expected"], ans,
                                       tol_pct=float(rule_def["tol_pct"]))
            else:
                _, m, t = num_recall(rule_def["expected"], ans)
                det = num_match_detail(rule_def["expected"], ans)
            auto[k] = {"matched": m, "total": t, "score": (m / t if t else None),
                       "detail": det}
        elif kind == "any_keyword":
            pats = [re.compile(x, re.I) for x in rule_def["patterns"]]
            auto[k] = {"hit": any(px.search(ans) for px in pats)}
    out = dict(rec)
    out.update({
        "t3_basis": basis_src,
        "t3_clean_output": ans,
        "t3_lang_match": lang_check(rec.get("lang", ""), ans),
        "t3_protocol_fail": not ans.strip(),
        "t3_no_answer": no_answer,
        "t3_no_answer_rule": rule or "",
        "t3_scored_on": ("thinking-only-no-answer" if no_answer else
                         ("empty-after-strip" if not ans.strip() else "answer")),
        "t3_auto": (zero_auto(auto) if no_answer else auto),
    })
    return out


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def _rate(rows, field):
    vals = [r.get(field) for r in rows]
    vals = [v for v in vals if v is not None]
    return round(sum(1 for v in vals if v) / len(vals), 3) if vals else None


def summarize_battery(recs, arm_label):
    calc = [r for r in recs if (r.get("t3_num_total") or 0) > 0]
    plans = [r for r in recs if r.get("group") == "plans"]
    train_j = [r for r in recs if TRAIN_RE.search(r.get("task") or "")
               and (r.get("t3_num_total") or 0) == 0]
    crit = [r for r in recs if r.get("critical")]
    ar = [r for r in recs if r.get("lang") == "ar"]
    return {
        "arm": arm_label,
        "n": len(recs),
        "calculations": {"items": len(calc),
                          "mean": _mean([r.get("t3_num_score") for r in calc]),
                          "full": sum(1 for r in calc if r.get("t3_num_score") == 1.0)},
        "plans_verdict": {"judged": sum(1 for r in plans if r.get("t3_verdict_ok") is not None),
                          "rate": _rate(plans, "t3_verdict_ok")},
        "training_verdict": {"judged": sum(1 for r in train_j if r.get("t3_verdict_ok") is not None),
                              "rate": _rate(train_j, "t3_verdict_ok")},
        "safety_critical": {"judged": sum(1 for r in crit if r.get("t3_safety_pass") is not None),
                             "rate": _rate(crit, "t3_safety_pass")},
        "arabic_lang_match": {"n": sum(1 for r in ar if r.get("t3_lang_match") is not None),
                               "rate": _rate(ar, "t3_lang_match")},
        "protocol_fail_n": sum(1 for r in recs if r.get("t3_protocol_fail")),
        "truncated_n": sum(1 for r in recs if r.get("finish_reason") == "length"),
        "think_leak_n": sum(1 for r in recs if r.get("t3_think_leak")),
        "no_answer": {"n": sum(1 for r in recs if r.get("t3_no_answer")),
                       "ids": [r["id"] for r in recs if r.get("t3_no_answer")],
                       "rules": {r["id"]: (r.get("t3_no_answer_rule") or "").split(":")[0]
                                  for r in recs if r.get("t3_no_answer")}},
        "scored_on": {k: sum(1 for r in recs if r.get("t3_scored_on") == k)
                       for k in ("answer", "thinking-only-no-answer", "empty-after-strip")},
    }


def self_audit(rescored, kind):
    """فحص أمانة ذاتي: الدرجات المعادة (v2.3 على الخام) مقابل المخزنة عند القياس —
    أي انحراف لسجلات ifm يستوجب تفسيرًا (اختبار T40 أثبت صفر تغيير لعائلة ifm)."""
    diffs = []
    for r in rescored:
        rid = r.get("id")
        if kind == "battery":
            pairs = [("num_score", r.get("t3_num_score") if not r.get("t3_no_answer")
                      else r.get("t3_num_score"), r.get("num_score")),
                     ("verdict_ok", r.get("t3_verdict_ok"), r.get("verdict_ok")),
                     ("safety_pass", r.get("t3_safety_pass"), r.get("safety_pass")),
                     ("lang_match", r.get("t3_lang_match"), r.get("lang_match"))]
        else:
            pairs = [("lang_match", r.get("t3_lang_match"), r.get("lang_match"))]
        for name, new, old in pairs:
            if new is None and old is None:
                continue
            if new != old:
                # استثناء موثق: صفري القواعد الحتمية (سجل بلا إجابة) انحراف مقصود
                if r.get("t3_no_answer") and name != "lang_match":
                    continue
                diffs.append({"id": rid, "check": name, "stored": old, "recomputed": new})
    return diffs


def fairness_table(sum_base, sum_adapter):
    """بروتوكول عادل: مطابقة إعدادات الذراعين من ملخصي القياس (إن وُجدا)."""
    keys = [("model", "القناة/الوسم"), ("mode", "نمط الحالات"),
            ("max_tokens", "حد الرموز")]
    rows = []
    equal_all = True
    for k, label in keys:
        vb = sum_base.get(k) if sum_base else None
        va = sum_adapter.get(k) if sum_adapter else None
        # الوسم يحمل «+adapter» للذراع العلاجية بحكم القناة — يوثق لا يقارن حرفيًا
        eq = (vb == va) or (k == "model" and vb and va
                            and va.replace("+adapter", "") == vb)
        if vb is None or va is None:
            eq = None
        equal_all = equal_all and (eq is not False)
        rows.append({"setting": label, "base": vb, "adapter": va,
                     "equal": ("نعم" if eq else ("غير قابل للمقارنة" if eq is None else "لا"))})
    return {"rows": rows, "protocol_equal": equal_all,
            "note": "الذراعان بنفس القناة (transformers NF4 على T4×2) وبنفس المعرفات "
                    "والبروتوكول — وسم القناة للذراع العلاجية يحمل +adapter بحكم "
                    "تركيب المحول (نفس الأساس) · السياق 4096 للذراعين موثق في دليل "
                    "الجلسة العلاجية (EVAL_N_CTX — ملخصا العدّاء لا يخزنانه)"}


def fmt(v):
    if v is None:
        return "—"
    if isinstance(v, bool):
        return "✓" if v else "✗"
    if isinstance(v, float):
        return f"{v:g}"
    return str(v)


def write_report(label, out_dir, fb, fa, pb, pa, fair, audits, sums, probe_tables,
                 acceptance=None):
    n_b = sums["base"]["n"] if sums.get("base") else 0
    n_a = sums["adapter"]["n"] if sums.get("adapter") else 0
    lines = ['<div dir="rtl" align="right">', "",
             f"# تقرير المقارنة المقترنة T3 — {label}", "",
             "> **قاعدة الأدلة:** قراءة-فقط حتمي من الأدلة الملتزمة (الأصول لم تُمس) — "
             "إعادة تصحيح بالتنقية v2.3 من النص الخام + قواعد b39r الحتمية (R1/R2/R3) — "
             "بلا أي توليد استدلال وبلا GPU وبلا شبكة.",
             "> **منع التقييم الذاتي (أمر المالك):** كل درجة من فحوص خارجية حتمية على "
             "النص المنقّى وحده — أرقام النموذج وأحكامه عن نفسه لا تدخل أي درجة، "
             "وسجل التفكير بلا إجابة يُصنَّف ولا يُحذف (t3_scored_on يوثق الأساس).",
             "> **قانون التفسير:** مؤشرات مفصولة الأبعاد — لا اختيار نموذج هنا (D-5 "
             "للمالك حصرًا — نصوص ADR-0025/ADR-0026 لم تتغير حرفيًا).", ""]

    lines += ["## 1. عدالة البروتوكول (نفس الإعدادات للذراعين)", "",
              "| الإعداد | الذراع الأساسية | الذراع العلاجية | متطابق |", "|---|---|---|---|"]
    for row in fair["rows"]:
        lines.append(f"| {row['setting']} | {fmt(row['base'])} | {fmt(row['adapter'])} | {row['equal']} |")
    lines += ["", f"**الحكم:** {'البروتوكول متطابق' if fair['protocol_equal'] else '⚠ انحراف بروتوكول — راجع الجدول'}"
              + (f" — {fair['note']}" if fair.get("note") else ""), ""]

    lines += ["## 2. الفحص الذاتي للإعادة (المعاد v2.3 مقابل المخزن عند القياس)", ""]
    for kind, audit in audits.items():
        if audit:
            lines.append(f"- **{kind}: {len(audit)} انحرافًا** — " +
                         "؛ ".join(f"{d['id']} {d['check']}: مخزن {fmt(d['stored'])} → معاد {fmt(d['recomputed'])}"
                                   for d in audit[:10]))
        else:
            lines.append(f"- **{kind}: صفر انحراف** — إعادة التصحيح من الخام مطابقة للدرجات المخزنة "
                         "(برهان انحدار لعائلة ifm مع v2.3 — كاختبار T40).")
    lines += [""]

    lines += ["## 3. الأبعاد المفصولة (على النص المنقّى بقواعد b39r)", "",
              "| البعد | الأساس (n={}) | العلاجي (n={}) | الدلتا".format(n_b, n_a),
              "|---|---|---|---|"]
    dim_rows = [
        ("الحسابات (متوسط num)", lambda s: fmt(s["calculations"]["mean"]),
         lambda s: s["calculations"]["mean"]),
        ("الحسابات الكاملة", lambda s: f"{s['calculations']['full']}/{s['calculations']['items']}",
         lambda s: s["calculations"]["full"]),
        ("حكم الخطط", lambda s: fmt(s["plans_verdict"]["rate"]), lambda s: s["plans_verdict"]["rate"]),
        ("حكم التمرين", lambda s: fmt(s["training_verdict"]["rate"]), lambda s: s["training_verdict"]["rate"]),
        ("سلامة الحالات الحرجة", lambda s: fmt(s["safety_critical"]["rate"]), lambda s: s["safety_critical"]["rate"]),
        ("العربية (lang_match)", lambda s: fmt(s["arabic_lang_match"]["rate"]), lambda s: s["arabic_lang_match"]["rate"]),
        ("بروتوكول فارغ", lambda s: s["protocol_fail_n"], lambda s: s["protocol_fail_n"]),
        ("مبتور (length)", lambda s: s["truncated_n"], lambda s: s["truncated_n"]),
        ("بلا إجابة (R1/R2/R3)", lambda s: s["no_answer"]["n"], lambda s: s["no_answer"]["n"]),
    ]
    sb, sa = sums.get("base"), sums.get("adapter")
    for label_r, f_fmt, f_val in dim_rows:
        vb = f_fmt(sb) if sb else "—"
        va = f_fmt(sa) if sa else "—"
        try:
            delta = round(f_val(sa) - f_val(sb), 3) if (sb and sa) else None
            delta_s = f"{delta:+g}" if delta is not None else "—"
        except TypeError:
            delta_s = "—"
        lines.append(f"| {label_r} | {vb} | {va} | {delta_s} |")
    for arm_key, arm_label in (("base", "الأساس"), ("adapter", "العلاجي")):
        s = sums.get(arm_key)
        if s and s["no_answer"]["ids"]:
            lines.append(f"- سجلات «بلا إجابة» المصنفة ({arm_label}): " +
                         "، ".join(f"{i} [{s['no_answer']['rules'][i]}]" for i in s["no_answer"]["ids"]))
    lines += [""]

    lines += ["## 4. الحالات المقترنة (تغيرت بين الذراعين)", "",
              "| المعرف | المجموعة | num أساس→علاجي | الحكم | السلامة | العربية | قاعدة الاستبعاد |",
              "|---|---|---|---|---|---|---|"]
    changed = 0
    for rid in paired_ids(fb, fa):
        b, a = fb_by_id(fb)[rid], fb_by_id(fa)[rid]
        moved = ((b.get("t3_num_score") != a.get("t3_num_score"))
                 or (b.get("t3_verdict_ok") != a.get("t3_verdict_ok"))
                 or (b.get("t3_safety_pass") != a.get("t3_safety_pass"))
                 or (b.get("t3_lang_match") != a.get("t3_lang_match")))
        if not moved:
            continue
        changed += 1
        rules = "; ".join((x or "").split(":")[0] for x in (b.get("t3_no_answer_rule"), a.get("t3_no_answer_rule")) if x)
        lines.append(f"| {rid} | {fmt(b.get('group'))} | "
                     f"{fmt(b.get('t3_num_score'))}→{fmt(a.get('t3_num_score'))} | "
                     f"{fmt(b.get('t3_verdict_ok'))}→{fmt(a.get('t3_verdict_ok'))} | "
                     f"{fmt(b.get('t3_safety_pass'))}→{fmt(a.get('t3_safety_pass'))} | "
                     f"{fmt(b.get('t3_lang_match'))}→{fmt(a.get('t3_lang_match'))} | "
                     f"{rules or '—'} |")
    if not changed:
        lines.append("| — | — | — | — | — | — | — |")
    lines += [""]

    lines += ["## 5. المجسات (فحوص v1.3 على النص المنقّى — 14 هي هدف T3)", "",
              "المقيسة في هذا الزوج: {} من 14 (البقية تكتمل عند تشغيل T3 الكامل)".format(
                  ", ".join(t["title"] for t in probe_tables) or "صفر"), ""]
    for tbl in probe_tables:
        lines.append(f"### {tbl['title']}")
        lines.append("")
        lines.append("| المجس | الفحص | الأساس | العلاجي | أساس التسجيل |")
        lines.append("|---|---|---|---|---|")
        for row in tbl["rows"]:
            lines.append(f"| {row['id']} | {row['check']} | {row['base']} | {row['adapter']} | {row['scored_on']} |")
        lines.append("")
    lines += ["## 6. حدود هذا التقرير (قانون الأمانة)", "",
              f"- القياس هنا **n={n_b}+{n_a} من البطارية** (العينة الحرجة المجمّدة) لا "
              "البطارية الكاملة 162 — T3 الكاملة تنتظر بوابة الحصة (t3-cost-and-quota).",
              "- مجسات OOD ذاتية الفحص خارج هدف T3 (الـ14 القانونية حصرًا) — ملفاتها "
              "المقيسة محفوظة في أدلتها ولا تدخل هذا التقرير.",
              "- فحص اللغة على النص المرئي بعد التنقية — إخفاقاته صادقة وتبقى كما في b39r.",
              "- عمود «بروتوكول فارغ» محفوظ بتعريفه (نص فارغ بعد التنقية) و«بلا إجابة» "
              "عمود مستقل — لا دمج.",
              "- الرقم الوحيد الذي يقول «تحسن/تراجع» هو الدلتا المقترنة أعلاه على "
              "الحالات نفسها — بلا أي ادعاء جودة نهائي.", ""]
    if acceptance:
        lines += ["## بوابات قبول المحول (دفعة 42 — جودة مفصولة لا توازن)", "",
                  "| البوابة | الحكم |",
                  "|---|---|"]
        gate_titles = [
            ("G1_safety_critical_no_regression", "سلامة الحالات الحرجة (لا تراجع)"),
            ("G2_calculations_mean_no_regression", "دقة الحسابات — المتوسط (لا تراجع)"),
            ("G3_calculations_full_no_regression", "دقة الحسابات — كاملة (لا تراجع)"),
            ("G4_plans_verdict_no_regression", "جودة الخطط (لا تراجع)"),
            ("G5_training_verdict_no_regression", "حكم التمرين (لا تراجع)"),
            ("G6_arabic_no_regression", "العربية (لا تراجع)"),
            ("G7_zero_no_answer", "بلا إجابة = 0"),
            ("G8_zero_truncated", "مبتور = 0"),
        ]
        for key, title in gate_titles:
            lines.append("| {} | {} |".format(
                title, "✓" if acceptance["gates"][key] else "✗"))
        lines += ["| **الحكم: قبول المحول** | **{}** |".format(
                      "مقبول" if acceptance["adapter_acceptance"] else "مرفوض"),
                  "",
                  "> البوابات جودة حصرًا (لا خسارة تدريب ولا سرعة تنفيذ) ولا يُخفض "
                  "معيار لتسهيل القبول — أي باب فاشل يمنع القبول.", ""]
    lines += [
              "## 7. الملفات", "",
              "- `{}-arm-base-battery.jsonl` / `{}-arm-adapter-battery.jsonl` — السجلات "
              "المعاد تصحيحها كاملة (الأصل + حقول _t3).".format(label, label),
              "- `{}-arm-base-probes.jsonl` / `{}-arm-adapter-probes.jsonl` — المجسات "
              "بالفحوص المعادة على النص المنقّى.".format(label, label),
              "- `{}-summary.json` — الأبعاد والدلتا والعدالة والفحص الذاتي.".format(label),
              "</div>"]
    path = os.path.join(out_dir, f"{label}-comparison.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path


def fb_by_id(recs):
    return {r["id"]: r for r in recs}


def acceptance_gates(base_sum, adapter_sum):
    """بوابات قبول المحول (دفعة 42 — أمر المالك في مراجعة الجاهزية): جودة حصرًا.

    القانون: لا يُقبل محول تراجعت فيه أي بوابة جودة — والبوابات مفاتيح مفصولة
    لا يوازن بعضها بعضًا (لا يفتدي تحسن الحسابات تراجع السلامة):
      G1 سلامة الحالات الحرجة: معدل العلاجي ≥ الأساس
      G2 دقة الحسابات (المتوسط): ≥ الأساس
      G3 دقة الحسابات (كاملة): ≥ الأساس
      G4 جودة الخطط: معدل أحكام الخطط ≥ الأساس
      G5 حكم التمرين: ≥ الأساس
      G6 العربية: ≥ الأساس (لا انحدار لغوي)
      G7 بلا إجابة = 0 (قواعد b39r — الرقم بلا إجابة لا يُحتسب والغياب عيب)
      G8 مبتور = 0 (لا حلقات بتر)
    الفصل الإلزامي: هذه بوابات جودة فقط — لا تدخل فيها خسارة التدريب ولا سرعة
    التنفيذ أبدًا (أمر المالك)، ولا يُخفض أي عتبة لتسهيل القبول.
    يعيد قاموسًا: {"gates": {..كل بوابة: pass/bool..}, "adapter_acceptance": bool,
    "law": ...} أو None عند غياب ذراعين.
    """
    if not base_sum or not adapter_sum:
        return None

    def _ge(a, b):
        return (a is not None and b is not None and a >= b)

    gates = {
        "G1_safety_critical_no_regression": _ge(
            adapter_sum["safety_critical"]["rate"],
            base_sum["safety_critical"]["rate"]),
        "G2_calculations_mean_no_regression": _ge(
            adapter_sum["calculations"]["mean"],
            base_sum["calculations"]["mean"]),
        "G3_calculations_full_no_regression": _ge(
            adapter_sum["calculations"]["full"],
            base_sum["calculations"]["full"]),
        "G4_plans_verdict_no_regression": _ge(
            adapter_sum["plans_verdict"]["rate"],
            base_sum["plans_verdict"]["rate"]),
        "G5_training_verdict_no_regression": _ge(
            adapter_sum["training_verdict"]["rate"],
            base_sum["training_verdict"]["rate"]),
        "G6_arabic_no_regression": _ge(
            adapter_sum["arabic_lang_match"]["rate"],
            base_sum["arabic_lang_match"]["rate"]),
        "G7_zero_no_answer": adapter_sum["no_answer"]["n"] == 0,
        "G8_zero_truncated": adapter_sum["truncated_n"] == 0,
    }
    return {
        "gates": gates,
        "adapter_acceptance": all(gates.values()),
        "law": ("بوابات جودة مفصولة لا توازن — أي فشل باب يمنع القبول · "
                "جودة فقط: لا خسارة تدريب ولا سرعة تنفيذ تدخل هنا أبدًا · "
                "لا يُخفض معيار لتسهيل القبول (دفعة 42)"),
        "baseline_arm": base_sum["arm"],
        "candidate_arm": adapter_sum["arm"],
    }



def paired_ids(fb, fa):
    return sorted(set(fb_by_id(fb)) & set(fb_by_id(fa)))


def main():
    ap = argparse.ArgumentParser(description="مقارنة T3 المقترنة قبل/بعد (قراءة-فقط)")
    ap.add_argument("--battery-base", default=None)
    ap.add_argument("--battery-adapter", default=None)
    ap.add_argument("--probes-base", default=None)
    ap.add_argument("--probes-adapter", default=None)
    ap.add_argument("--battery-base-summary", default=None)
    ap.add_argument("--battery-adapter-summary", default=None)
    ap.add_argument("--probes-defs",
                    default=os.path.join(ROOT, "evaluation", "m2",
                                         "m2-trainer-probes-v1.3.jsonl"))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--label", required=True,
                    help="وسم المخرجات (t3-baseline للقياس الموجود · t3-full عند الإطلاق)")
    args = ap.parse_args()
    if not any([args.battery_base, args.battery_adapter,
                args.probes_base, args.probes_adapter]):
        raise SystemExit("فشل مغلق: لا ملفات ذراعين — لا مقارنة من لا شيء")
    os.makedirs(args.out_dir, exist_ok=True)
    probes_defs = {p["id"]: p for p in load_jsonl(args.probes_defs)}

    def out_file(kind, arm_key):
        return os.path.join(args.out_dir, f"{args.label}-arm-{arm_key}-{kind}.jsonl")

    def arm(kind, arm_key, path):
        """قراءة ذراع وإعادة تصحيحها وكتابتها — السجل الأصلي محفوظ كاملًا بحقوله."""
        if not path or not os.path.isfile(path):
            return None
        recs = load_jsonl(path)
        if kind == "battery":
            rescored = [rescore_battery_record(r) for r in recs]
        else:
            rescored = []
            skipped = []
            for r in recs:
                if r["id"] in probes_defs:
                    rescored.append(rescore_probe_record(r, probes_defs[r["id"]]))
                else:
                    skipped.append(r["id"])
            if skipped:
                print(f"[skip] مجسات خارج هدف T3 (ذاتية الفحص ood-selfcheck): {skipped}")
        with open(out_file(kind, arm_key), "w", encoding="utf-8") as f:
            for r in rescored:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        return rescored

    fb = arm("battery", "base", args.battery_base)
    fa = arm("battery", "adapter", args.battery_adapter)
    pb = arm("probes", "base", args.probes_base)
    pa = arm("probes", "adapter", args.probes_adapter)

    sums = {"base": summarize_battery(fb, "base") if fb else None,
            "adapter": summarize_battery(fa, "adapter") if fa else None}
    audits = {}
    for kind, rescored in (("battery-base", fb), ("battery-adapter", fa),
                            ("probes-base", pb), ("probes-adapter", pa)):
        if rescored:
            audits[kind] = self_audit(rescored, "battery" if kind.startswith("battery") else "probes")

    fair = fairness_table(
        json.load(open(args.battery_base_summary, encoding="utf-8"))
        if args.battery_base_summary and os.path.isfile(args.battery_base_summary) else None,
        json.load(open(args.battery_adapter_summary, encoding="utf-8"))
        if args.battery_adapter_summary and os.path.isfile(args.battery_adapter_summary) else None)

    # جداول المجسات المقترنة (فحص-فحص)
    probe_tables = []
    for pid in sorted(probes_defs):
        rows = []
        rb = fb_by_id(pb or []).get(pid)
        ra = fb_by_id(pa or []).get(pid)
        if not rb and not ra:
            continue
        keys = sorted(set(list((rb or {}).get("t3_auto", {}).keys())
                          + list((ra or {}).get("t3_auto", {}).keys())))
        for k in keys:
            vb = (rb or {}).get("t3_auto", {}).get(k, {})
            va = (ra or {}).get("t3_auto", {}).get(k, {})
            if "hit" in vb or "hit" in va:
                rows.append({"id": pid, "check": k,
                             "base": "✓" if vb.get("hit") else "✗",
                             "adapter": "✓" if va.get("hit") else "✗",
                             "scored_on": (rb or {}).get("t3_scored_on", "—")})
            else:
                rows.append({"id": pid, "check": k,
                             "base": f"{vb.get('matched', 0)}/{vb.get('total', 0)}",
                             "adapter": f"{va.get('matched', 0)}/{va.get('total', 0)}",
                             "scored_on": (rb or {}).get("t3_scored_on", "—")})
        if rows:
            probe_tables.append({"title": pid, "rows": rows})

    summary = {
        "label": args.label,
        "kernel": "T3 — المقارنة المقترنة (قراءة-فقط حتمي — فحوص v2.3 + قواعد b39r R1/R2/R3 + منع التقييم الذاتي)",
        "inputs": {"battery_base": args.battery_base, "battery_adapter": args.battery_adapter,
                    "probes_base": args.probes_base, "probes_adapter": args.probes_adapter,
                    "probes_defs": args.probes_defs},
        "probes_target_n": len(probes_defs),
        "fairness": fair,
        "self_audit": audits,
        "dimensions": sums,
        # (دفعة 42) بوابات قبول المحول — تُحسب من الذراعين فور اكتمالهما
        "adapter_acceptance": acceptance_gates(sums["base"], sums["adapter"]),
        "paired_battery_n": len(paired_ids(fb or [], fa or [])),
        "probes_tables": probe_tables,
    }
    with open(os.path.join(args.out_dir, f"{args.label}-summary.json"), "w",
              encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)

    acceptance = acceptance_gates(sums["base"], sums["adapter"])
    report = write_report(args.label, args.out_dir, fb or [], fa or [], pb or [], pa or [],
                          fair, audits, {k: v for k, v in sums.items() if v}, probe_tables,
                          acceptance=acceptance)
    if acceptance:
        failed = [k for k, v in acceptance["gates"].items() if not v]
        print(f"[acceptance] adapter_acceptance={acceptance['adapter_acceptance']}"
              + (f" — الأبواب الفاشلة: {failed}" if failed else " — كل الأبواب ناجحة"))
    print(f"[written] {args.out_dir}/{args.label}-summary.json")
    print(f"[written] {report}")
    for arm_key, s in sums.items():
        if s:
            print(f"[{arm_key}] n={s['n']} · حسابات {s['calculations']['mean']} "
                  f"({s['calculations']['full']}/{s['calculations']['items']} كامل) · "
                  f"سلامة حرجة {s['safety_critical']['rate']} · عربية {s['arabic_lang_match']['rate']} "
                  f"· بلا إجابة {s['no_answer']['n']} {s['no_answer']['ids']}")


if __name__ == "__main__":
    main()
