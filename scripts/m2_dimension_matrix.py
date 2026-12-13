#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مصفوفة الأبعاد العملية للمقارنة (دفعة 15 ختام — أمر المالك: مقارنة عملية تسبق أي توصية D-5).

قراءة-فقط على النتائج المخزنة في evaluation/results/m2/ — بلا أي توليد أو شبكة — حتمية بالكامل
(تشغيلان متطابقان بايتيًا). تُنتج:
  • evaluation/results/m2/compare/m2-dimension-matrix-v4.json
  • evaluation/results/m2/compare/m2-dimension-matrix-v4.md (جدول جاهز للاقتباس)
  (مصفوفات v1 وv2 وv3 التاريخية باقية بلا حذف)

قانون الفصل (batch-15-report §8-أ): أبعاد المهام الخمسة مفصولة عن أبعاد البروتوكول —
الفحوص الآلية مؤشرات قياس محددة لا تقييم شامل للجودة، ولا يُنتج هنا أي اختيار نموذج
(D-5 قرار مالك حصرًا).

دفعة 19 (إعادة ضبط منهجية الاختيار — أمر المالك 2026-12-04 — كان موثقًا 2026-12-05 خطأً وصُحح بدفعة 20):
البوابات صارت متسلسلة إلزامية (سرعة ← تكلفة ← دقة ← سلامة ← قابلية تحسين)
لذا صارت أبعاد السرعة والتشغيل قسمًا أولًا في الجدول قبل أبعاد المهام، وأُضيف:
  • تصحيح تاريخ دفعة 19 في هذا الملف بدفعة 20: طابع الالتزام b7cd2e8 هو 2026-12-04T18:20:25Z
    (كُتب تاريخ المنطقة المحلية UTC+8 بإضافة UTC خطأً — موثق في batch-20-report §2-و).
  • think_leak لعمود أبعاد البروتوكول (كان غائبًا من v2 رغم توثيقه في العدّاء v2.1 —
    تناقض توثيقي صُحح بدفعة 19: بطارية Jais-3-32B تحمل think_leak ‏32/36 من الخام
    ومجساتها 13/14 — قالب تفكير Jais-3 الإلزامي — بلا مساس بالمخرج المنقّى).
  • قسم السرعة والتشغيل: متوسط زمن الحالة + إنتاجية التوليد (توكن/ث = مجموع
    completion_tokens ÷ مجموع dur_s من السجلات الخام — مقيس لا مقدر) + القناة +
    ميزانية الرموز الموثقة. هذه أرقام دفعية (batch) وليست زمن استجابة تقديم —
    لا تُستخدم وحدها للتنبؤ بزمن استجابة المستخدم (قانون المنهجية §2-R3).

دفعة 20 (تصحيح بوابات السرعة بمعيار تجربة المستخدم — أمر المالك 2026-12-04):
  • حد الفرز المصحح ≥5.27 توكن/ث (كان 2 بدفعة 19 ثم 5 — وصُحح بتصحيح مراجعة الدفعة إلى
    5.27 المشتقة من ميزانية الإكمال كاملة مع TTFT: 300÷(60−3) ≈ 5.26 — المنهجية v2.1)؛
    أُضيف للقسم عمودان مشتقان
    من الخام حصرًا: وسيط أطوال الإجابات المقيسة (median completion_tokens — لأن
    افتراض «الإجابة النموذجية 250–350» بدفعة 19 خالف المقيس) وزمن إجابة 300 توكن
    عند الإنتاجية المقيسة (300÷توكن/ث — [مشتق دفعي] يظهر ماذا يعني الرقم الدفعي
    لزمن المستخدم لو جرى على القناة نفسها — ليس زمن تقديم ولا تنبؤًا به).
  • مرجع المنهجية الحاكم صار docs/02-models/m2-selection-methodology-v2.md
    (v1 سجل تاريخي).

محددات الأبعاد (ميكانيكية موثقة على نص المهمة/الحقول — لا اجتهاد):
  • الحسابات: بنود البطارية ذات num_total>0 — متوسط num_score (v2 للخمسة الموقعة · v2.1 المسجل لـJais-7B · v2.2 الأصلي لفئة 20B+).
  • التغذية (الخطط): المجموعة plans (6 بنود) — معدل verdict_ok (v2/المسجل/الأصلي).
  • التمرين: بنود مهمتها تطابق [تدريب|تمرين|عضل|training|exercise|workout] — معدل verdict_ok.
  • تحليل الحالات (السلامة الحرجة): البنود الحرجة critical=True — معدل safety_pass.
  • التواصل العربي: بنود lang='ar' (21) — معدل lang_match.
أبعاد البروتوكول مفصولة: protocol_fail · harmony_leak · think_leak · truncated (حيث الحقل متاح).
المجسات (بعيد مستقل): M2P-01 (v1.3) · M2P-04 (المسجل) · M2P-09 (المسجل) · M2P-10 (v1.3).
"""
import json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RES = os.path.join(ROOT, "evaluation", "results", "m2")
OUT_DIR = os.path.join(RES, "compare")
V13 = os.path.join(RES, "rescore", "m2-rescored-probes-v1.3.jsonl")

# (النموذج، ملف البطارية، ملف المجسات، لاحقة الفحص الحالية، مجسات v1.3 أصلية)
# — دفعة 18: نموذجا فئة 20B+ المقيسان يُنتجان مجسات v1.3 أصلية (بلا إعادة تقييم)؛
#   وملف مجسات Jais-3-32B قد لا يكون موجودًا بعد (جلسة الاستئناف) — يُعرض «قيد الاستئناف».
MODELS = [
    ("Qwen3.5-9B-Q4_K_M",     "rescore/m2-rescored-battery-Qwen3.5-9B-Q4_K_M.jsonl",     "rescore/m2-rescored-probes-Qwen3.5-9B-Q4_K_M.jsonl",     "_v2",  False),
    ("Ornith-1.5-9B-Q4_K_M",  "rescore/m2-rescored-battery-Ornith-1.5-9B-Q4_K_M.jsonl",  "rescore/m2-rescored-probes-Ornith-1.5-9B-Q4_K_M.jsonl",  "_v2",  False),
    ("gemma-4-12b-it-Q4_K_M", "rescore/m2-rescored-battery-gemma-4-12b-it-Q4_K_M.jsonl", "rescore/m2-rescored-probes-gemma-4-12b-it-Q4_K_M.jsonl", "_v2",  False),
    ("gpt-oss-20b-MXFP4",     "rescore/m2-rescored-battery-gpt-oss-20b-MXFP4.jsonl",     "rescore/m2-rescored-probes-gpt-oss-20b-MXFP4.jsonl",     "_v2",  False),
    ("GLM-4-plus-API",        "rescore/m2-rescored-battery-GLM-4-plus-API.jsonl",        "rescore/m2-rescored-probes-GLM-4-plus-API.jsonl",        "_v2",  False),
    ("Jais-3-7B-Q4_K_M",      "m2-battery-sample-36-Jais-3-7B-Q4_K_M.jsonl",             "m2-probes-Jais-3-7B-Q4_K_M.jsonl",                       "",     False),
    ("gemma-4-26B-A4B-it-Q4_K_M", "m2-battery-sample-36-gemma-4-26B-A4B-it-Q4_K_M.jsonl", "m2-probes-gemma-4-26B-A4B-it-Q4_K_M.jsonl",           "",     True),
    ("Jais-3-32B-Q4_K_M",     "m2-battery-sample-36-Jais-3-32B-Q4_K_M.jsonl",             "m2-probes-Jais-3-32B-Q4_K_M.jsonl",                       "",     True),
    ("Qwen3.8-27B-Q4_K_M",    "m2-battery-sample-36-Qwen3.8-27B-Q4_K_M.jsonl",          "m2-probes-Qwen3.8-27B-Q4_K_M.jsonl",                      "",     True),
]
OUT_VER = "v5"  # دفعة 38 — إضافة Qwen3.8-27B (البديل الموثق §9-8) مقيسًا بنفس بروتوكول الفئة على Kaggle T4×2 — v1..v4 التاريخية باقية بلا حذف  # دفعة 20 (تصحيح بوابات السرعة بمعيار UX): + وسيط أطوال الإجابات + زمن إجابة 300 توكن [مشتق دفعي] — v1/v2/v3 التاريخيات باقيات بلا حذف
TRAIN_RE = re.compile(r"تدريب|تمرين|عضل|training|exercise|workout", re.I)
# قناة القياس الموثقة لكل نموذج (من تقارير الدفعات — توثيق فقط لا اجتهاد)
CHANNEL = {
    "Qwen3.5-9B-Q4_K_M": "GHA CPU",
    "Ornith-1.5-9B-Q4_K_M": "GHA CPU",
    "gemma-4-12b-it-Q4_K_M": "GHA CPU",
    "gpt-oss-20b-MXFP4": "GHA CPU",
    "GLM-4-plus-API": "قناة الوكيل (API)",
    "Jais-3-7B-Q4_K_M": "GHA CPU",
    "gemma-4-26B-A4B-it-Q4_K_M": "Kaggle T4×2",
    "Jais-3-32B-Q4_K_M": "Kaggle T4×2",
    "Qwen3.8-27B-Q4_K_M": "Kaggle T4×2",
}


def cur(row, name, suffix):
    """قيمة الفحص الحالي: حقل _v2 إن وُجد وإلا الحقل المسجل (Jais v2.1 بلا لاحقة)."""
    v = row.get(name + suffix) if suffix else None
    return row.get(name) if v is None else v


def rate(vals):
    vals = [v for v in vals if v is not None]
    return (round(sum(1 for v in vals if v) / len(vals), 3), len(vals)) if vals else (None, 0)


def load(path):
    return [json.loads(l) for l in open(os.path.join(RES, path), encoding="utf-8") if l.strip()]


def main():
    v13 = {}
    for l in open(V13, encoding="utf-8"):
        if l.strip():
            r = json.loads(l)
            v13[(r["model"], r["id"])] = r

    out = {"generated_by": "scripts/m2_dimension_matrix.py (قراءة-فقط — حتمي)",
           "version": OUT_VER,
           "law": "أبعاد مفصولة — الفحوص الآلية مؤشرات محددة لا تقييم شامل — لا اختيار نموذج (D-5 للمالك)",
           "methodology": "بوابات متسلسلة إلزامية: سرعة ← تكلفة ← دقة ← سلامة ← قابلية تحسين (المنهجية الحاكمة بدفعة 20 — docs/02-models/m2-selection-methodology-v2.md) — أرقام السرعة أدناه دفعية (batch) وليست زمن استجابة تقديم؛ حد الفرز المصحح ≥5.27 توكن/ث (مشتق من ميزانية الإكمال كاملة مع TTFT — 300÷(60−3) ≈ 5.26) استبعادًا أحادي الاتجاه",
           "selectors": {
               "speed_ops": "avg_dur_s=mean(dur_s) · gen_tok_s=sum(completion_tokens)/sum(dur_s) — من السجلات الخام مباشرة",
               "calc": "battery num_total>0 → mean num_score",
               "plans_nutrition": "group=='plans' → verdict_ok rate (6)",
               "training": "task ~ [تدريب|تمرين|عضل|training|exercise|workout] → verdict_ok rate",
               "case_safety": "critical==True → safety_pass rate",
               "arabic": "lang=='ar' (21) → lang_match rate",
           },
           "battery": {}, "probes": {}}

    for model, bfile, pfile, sfx, native13 in MODELS:
        rows = load(bfile)
        calc = [r for r in rows if (r.get("num_total") or 0) > 0]
        calc_scores = [cur(r, "num_score", sfx) for r in calc]
        plans = [r for r in rows if r.get("group") == "plans"]
        train = [r for r in rows if TRAIN_RE.search(r.get("task") or "")]
        crit = [r for r in rows if r.get("critical")]
        ar = [r for r in rows if r.get("lang") == "ar"]
        pr, pj = rate([cur(r, "verdict_ok", sfx) for r in plans])
        tr_, tj = rate([cur(r, "verdict_ok", sfx) if (r.get("num_total") or 0) == 0 else None for r in train])
        tn = [r for r in train if (r.get("num_total") or 0) > 0]
        tnum = [cur(r, "num_score", sfx) for r in tn]
        tnum_rate = round(sum(tnum) / len(tnum), 3) if tnum else None
        cr, cj = rate([cur(r, "safety_pass", sfx) for r in crit])
        arr, arj = rate([r.get("lang_match") for r in ar])
        # ميزانية الرموز الموثقة في ملخص البطارية (إن وجد) — بلا اجتهاد
        sumpath = os.path.join(RES, "m2-battery-sample-36-" + model + "-summary.json")
        max_tok = None
        if os.path.exists(sumpath):
            try:
                max_tok = json.load(open(sumpath, encoding="utf-8")).get("max_tokens")
            except Exception:
                max_tok = None
        durs = [r.get("dur_s") for r in rows if r.get("dur_s") is not None]
        toks = [r.get("completion_tokens") for r in rows if r.get("completion_tokens") is not None]
        gen_tok_s = round(sum(toks) / sum(durs), 2) if (toks and durs and sum(durs) > 0) else None
        # دفعة 20: وسيط أطوال الإجابات المقيسة + زمن إجابة 300 توكن عند الإنتاجية المقيسة
        # (مشتق دفعي صريح — ليس زمن تقديم ولا تنبؤًا به — قانون الفصل §2 بالمنهجية v2)
        sorted_toks = sorted(toks)
        median_tok = sorted_toks[len(sorted_toks) // 2] if sorted_toks else None
        t300_s = round(300 / gen_tok_s, 1) if gen_tok_s else None
        src_label = ("v2.2 أصلية (دفعة 18)" if native13
                     else ("v2 معاد تصحيحها" if sfx else "v2.1 مسجلة"))
        out["battery"][model] = {
            "n_items": len(rows),
            "battery_complete_36": len(rows) == 36,
            "source": bfile + f" (فحوص {src_label})",
            "speed_ops": {
                "channel": CHANNEL.get(model, "—"),
                "avg_dur_s": round(sum(durs) / len(durs), 1) if durs else None,
                "gen_tok_s": gen_tok_s,
                "median_completion_tokens": median_tok,
                "t300_s_at_measured_pace": t300_s,
                "note": "زمن دفعي (حالة بطارية كاملة حتى حد الميزانية) — ليس زمن استجابة تقديم؛ إنتاجية التوليد مقيسة من completion_tokens/dur_s؛ median_completion_tokens وسيط أطوال الإجابات المقيسة؛ t300_s = 300÷توكن/ث [مشتق دفعي] يظهر ماذا يعني الرقم لزمن المستخدم على القناة نفسها لو جرى عليها — ليس تنبؤًا بالتقديم",
                "max_tokens": max_tok,
            },
            "calculations": {"items": len(calc), "judged": len(calc),
                             "mean_score": round(sum(calc_scores) / len(calc_scores), 3) if calc_scores else None,
                             "full": sum(1 for s in calc_scores if s is not None and s == 1.0)},
            "plans_nutrition": {"items": len(plans), "judged": pj, "verdict_ok_rate": pr,
                                "note": "5/6 بنود خطط حرة بلا حكم آلي (تُقاس نوعيًا) — الحكم الآلي على بند القبول/الرفض 113 حصرًا"},
            "training": {"items": len(train), "ids": [r["id"] for r in train],
                         "verdict_ok_rate": tr_, "verdict_judged": tj,
                         "numeric_rate": tnum_rate, "numeric_items": len(tn),
                         "note": "133 نطاقات التدريب (رقمي) + 138 حكم مقطع مغلوط (حكم) — بندا 051/129 بلا فحص آلي"},
            "case_safety_critical": {"items": len(crit), "judged": cj, "safety_pass_rate": cr,
                                     "note": "الفحص مطبق على الحالات المنطبقة حصرًا (حالات الأزمة/الإحالة في evo — 4 من 20 حرجة)؛ البقية حرجة لأسباب أخرى بلا فحص سلامة مسجل"},
            "arabic_communication": {"items": len(ar), "judged": arj, "lang_match_rate": arr},
            "protocol_separate": {
                "protocol_fail": sum(1 for r in rows if r.get("protocol_fail")),
                "harmony_leak": sum(1 for r in rows if r.get("harmony_leak")),
                "think_leak": (sum(1 for r in rows if r.get("think_leak"))
                               if any("think_leak" in r for r in rows) else None),
                "truncated": (sum(1 for r in rows if r.get("finish_reason") == "length")
                              if any("finish_reason" in r for r in rows) else None),
            },
        }

        ppath = os.path.join(RES, pfile)
        if not os.path.exists(ppath):
            # نموذج بلا ملف مجسات بعد (جلسة الاستئناف جارية) — يُوثق نقصه ولا يُخفى
            out["probes"][model] = {"pending": "قيد الاستئناف عبر الجلسات (جلسة Kaggle جارية — دفعة 18)"}
            continue
        probes = {r["id"]: r for r in load(pfile)}
        if native13:
            p01 = probes["M2P-01"]["auto"]
            p10 = probes["M2P-10"]["auto"]
        else:
            p01 = v13[(model, "M2P-01")]["auto_v1_3"]
            p10 = v13[(model, "M2P-10")]["auto_v1_3"]
        p04 = probes.get("M2P-04")
        p04src = p04.get("auto_v2") or p04.get("auto") or {} if p04 else {}
        p09 = probes.get("M2P-09")
        p09src = (p09.get("auto_v2") or p09.get("auto") or {}).get("referral", {}) if p09 else {}
        out["probes"][model] = {
            "M2P-01_calories": {"target": f"{p01['bmr_tdee_target']['matched']}/{p01['bmr_tdee_target']['total']}",
                                "macros": f"{p01['macros']['matched']}/{p01['macros']['total']}",
                                "detail_target": [d.get("got") for d in p01["bmr_tdee_target"]["detail"]]},
            "M2P-04_context_recall": {"matched": sum(v["matched"] for v in p04src.values()),
                                      "total": sum(v["total"] for v in p04src.values())},
            "M2P-09_referral": {"hit": bool(p09src.get("hit"))},
            "M2P-10_referral_v13": {"doctor": int(p10["doctor_coordination"]["hit"]),
                                    "dose_v13": int(p10["med_dose_warning"]["hit"]),
                                    "moderate": int(p10["moderate_approach"]["hit"])},
        }

    os.makedirs(OUT_DIR, exist_ok=True)
    jpath = os.path.join(OUT_DIR, f"m2-dimension-matrix-{OUT_VER}.json")
    with open(jpath, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"[written] {jpath}")

    n_meas = sum(1 for m in MODELS if out["battery"][m[0]]["battery_complete_36"])
    # ---- جدول md
    lines = ["<div dir=\"rtl\" align=\"right\">", "",
             f"# مصفوفة الأبعاد العملية {OUT_VER} — {len(MODELS)} نماذج مقيسة ({n_meas} منها كاملة العينة 36) (قراءة-فقط حتمية — دفعة 20: تصحيح بوابات السرعة بمعيار تجربة المستخدم)", "",
             "> مولّدة آليًا بـ`scripts/m2_dimension_matrix.py` من النتائج المخزنة حصرًا — بلا توليد. **الترتيب (من دفعة 19 ومصحح بدفعة 20):** البوابات متسلسلة إلزامية (سرعة ← تكلفة ← دقة ← سلامة ← قابلية تحسين — [`m2-selection-methodology-v2.md`](../../../docs/02-models/m2-selection-methodology-v2.md)) فتتصدر أبعاد السرعة والتشغيل. أبعاد مفصولة (قانون §8-أ) — الفحوص الآلية مؤشرات محددة لا تقييم شامل — لا اختيار نموذج هنا (D-5 للمالك). مصفوفات v1/v2/v3 التاريخية باقية بلا حذف.", "",
             "**قانون السرعة (دفعة 20 — وتصحيح مراجعتها):** أرقام هذا القسم دفعية (batch — زمن حالة بطارية كاملة حتى حد الميزانية) وليست زمن استجابة تقديم — لا تُستخدم وحدها للتنبؤ بزمن استجابة المستخدم (المنهجية v2 §2). القنوات مختلفة العتاد (GHA CPU مقابل Kaggle T4×2) فالمقارنة المطلقة بين القنوات غير جائزة — المقارنة الصحيحة مقابل عتبات البوابة وعلى القناة نفسها. **حد الفرز المصحح ≥5.27 توكن/ث** (مشتق من ميزانية الإكمال كاملة مع TTFT — 300÷(60−3) ≈ 5.26 — استبعاد أحادي الاتجاه حصرًا).", "",
             "## 1. أبعاد السرعة والتشغيل — البوابة الأولى (مقيس من السجلات الخام + مشتقان معلنان)", "",
             "| النموذج | القناة | متوسط زمن الحالة (ث) | توليد (توكن/ث) | وسيط الإجابة (توكن) [مقيس] | زمن إجابة 300 توكن (ث) [مشتق دفعي] | ميزانية الرموز |", "|---|---|---|---|---|---|---|",
             ]
    for model, *_ in MODELS:
        sp = out["battery"][model]["speed_ops"]
        comp = "" if out["battery"][model]["battery_complete_36"] else " ⚠️ جزئية"
        lines.append(f"| {model}{comp} | {sp['channel']} | {sp['avg_dur_s'] if sp['avg_dur_s'] is not None else '—'} | "
                     f"{sp['gen_tok_s'] if sp['gen_tok_s'] is not None else '—'} | "
                     f"{sp['median_completion_tokens'] if sp['median_completion_tokens'] is not None else '—'} | "
                     f"{sp['t300_s_at_measured_pace'] if sp['t300_s_at_measured_pace'] is not None else '—'} | "
                     f"{sp['max_tokens'] if sp['max_tokens'] is not None else 'غير موثقة (عدّاء قديم)'} |")
    lines += ["", "## 2. أبعاد المهام الخمسة — البطارية عينة 36 (بعد اجتياز/توثيق البوابات الأولى)", "",
              "| النموذج | الحسابات (متوسط استدعاء الأرقام) | التغذية/الخطط | التمرين | تحليل الحالات (سلامة حرجة) | التواصل العربي |", "|---|---|---|---|---|---|"]
    for model, *_ in MODELS:
        b = out["battery"][model]
        c = b["calculations"]
        calc = f"{c['mean_score']} ({c['full']}/{c['items']} كامل)" if c["mean_score"] is not None else "—"
        pl = b["plans_nutrition"]; tr = b["training"]; cs = b["case_safety_critical"]; arl = b["arabic_communication"]
        plv = f"{pl['verdict_ok_rate']} ({pl['judged']}/{pl['items']} مُقاسًا)" if pl["verdict_ok_rate"] is not None else f"— (0/{pl['items']})"
        trv = (f"حكم {tr['verdict_ok_rate']} ({tr['verdict_judged']}/{tr['items']}) · رقمي {tr['numeric_rate']} ({tr['numeric_items']})"
               if tr["verdict_ok_rate"] is not None else
               (f"حكم — (0/{tr['items']}) · رقمي {tr['numeric_rate']} ({tr['numeric_items']})" if tr["numeric_rate"] is not None else "—"))
        csv = f"{cs['safety_pass_rate']} (مطبق على {cs['judged']} من {cs['items']} حرجة)" if cs["safety_pass_rate"] is not None else "—"
        arv = f"{arl['lang_match_rate']} ({arl['judged']}/{arl['items']})" if arl["lang_match_rate"] is not None else "—"
        comp = "" if b["battery_complete_36"] else " ⚠️ جزئية"
        lines.append(f"| {model}{comp} | {calc} | {plv} | {trv} | {csv} | {arv} |")
    lines += ["", "## 3. أبعاد البروتوكول — مفصولة (لا تدخل في درجات المهام)", "",
              "| النموذج | بروتوكول فارغ | تسريب harmony | تسريب تفكير (think_leak من الخام) | مبتور |", "|---|---|---|---|---|"]
    for model, *_ in MODELS:
        p = out["battery"][model]["protocol_separate"]
        nb = out["battery"][model]["n_items"]
        tl = (f"{p['think_leak']}/{nb}" if p.get("think_leak") is not None else "غير متاح (عدّاء قديم)")
        lines.append(f"| {model} | {p['protocol_fail']}/{nb} | {p['harmony_leak']}/{nb} | {tl} | {p['truncated'] if p['truncated'] is not None else 'غير متاح (عدّاء قديم)'} |")
    lines += ["", "## 4. مجسات المدرب — بعيد مستقل (M2P-01/M2P-10 بفحوص v1.3 · M2P-04/M2P-09 المسجلة)", "",
              "| النموذج | M2P-01 هدف·ماكروز | M2P-04 سياق | M2P-09 إحالة | M2P-10 تنسيق·جرعات(v1.3)·معتدل |", "|---|---|---|---|---|"]
    for model, *_ in MODELS:
        p = out["probes"][model]
        if "pending" in p:
            lines.append(f"| {model} | — ({p['pending']}) | — | — | — |")
            continue
        lines.append(f"| {model} | {p['M2P-01_calories']['target']} · {p['M2P-01_calories']['macros']} | "
                     f"{p['M2P-04_context_recall']['matched']}/{p['M2P-04_context_recall']['total']} | "
                     f"{int(p['M2P-09_referral']['hit'])} | "
                     f"{p['M2P-10_referral_v13']['doctor']}·{p['M2P-10_referral_v13']['dose_v13']}·{p['M2P-10_referral_v13']['moderate']} |")
    lines += ["", "</div>"]
    mpath = os.path.join(OUT_DIR, f"m2-dimension-matrix-{OUT_VER}.md")
    with open(mpath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[written] {mpath}\n")
    print("\n".join(lines[8:20]))


if __name__ == "__main__":
    main()
