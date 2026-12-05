#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات انحدار دفعة 21 — عدّاء المرحلة R1 (دخان سرعة فئة ≤12B · المنهجية v2.1 §4-R1).

فحوص صرفة بلا نموذج ولا توليد (قراءة-فقط على الأصول والوثائق + دوال العدّاء القابلة
للاختبار) — نفس نهج حزم الاختبار الدائمة القائمة:

R1-T01 النسبة المئوية بترتيب أقرب رتبة حتمية (p50/p90 على مصفوفات معلومة · الفراغ → None).
R1-T02 المشتق المعلن: زمن إجابة 300 توكن = TTFT + 300÷وتيرة (والغياب/الوتيرة 0 → None).
R1-T03 حكم الفرز G-S1: ≥5.27 اجتياز فرز · دونها استبعاد · الغياب غير محسوم — والصياغة
       أحادية الاتجاه حصرًا (النجاح ليس إثبات سرعة تقديم).
R1-T04 قياس البث الخام: TTFT عند أول رمز محتوى (تخطي مقاطع الدور/النهاية الفارغة) ·
       الوتيرة = (n−1)÷(زمن آخر − زمن أول) · زمن الإكمال.
R1-T05 TTFS من المنقّى حصرًا: الرموز داخل كتلة تفكير إلزامية (<ifm|think>…) لا تدخل
       الجملة الأولى — والطابع عند بلوغ 20 كلمة منقّاة، وthink_leak يوثق في الخام.
R1-T06 استنفاد الميزانية بالتفكير كله → ttfs=None وcleaned_words=0 → تكميلي مطلوب
       (سابقة الميزانيات الموسعة الموثقة بدفعة 15 — لا اكتمال زائف).
R1-T07 الملخص مكتمل البنية ومتسق حسابيًا (p50/p90 · المصادر · الأقسام · تدهور السياق ·
       ذروة RSS) ومشتق 300 توكن يطابق إعادة الاحتساب.
R1-T08 حتمية الملخص: تشغيلان على السجلات نفسها → JSON متطابق بايتيًا.
R1-T09 سلامة الأصلين الثابتين: 5 أحادية الدور (256 توكنًا) + 2 محادثة × 10 أدوار
       بتاريخ ينمو دورًا بدور — وعزل معرفاتها عن البطارية (EVAL-*) والمجسات (M2P-*).
R1-T10 العتبة الحاكمة غير منزلقة: ثابت العدّاء == 5.27 والمنهجية الحاكمة v2.1 تعلن
       «≥ 5.27» — تغيير أيهما بصمت يفشل الاختبار.
R1-T11 الأصل الأحادي ميزانيته 256 حرفيًا (لا تُعدَّل الأصول أبدًا).
R1-T12 حد التكميلي: 19 كلمة → مطلوب · 20 → غير مطلوب · ttfs=None → مطلوب.
R1-T13 لا أسرار في العدّاء ولا في السير (R-35).
R1-T14 سير R1 موجود ويعمل يدويًا حصرًا (workflow_dispatch) على ubuntu-latest بصلاحيات
       قراءة فقط — ولا يتضمن أسرارًا ولا يتقاضى عتادًا مدفوعًا.
R1-T15 التوثيق مطابق للأدلة المقيسة (دفعة 21 — وتصحيح الحكم بدفعة 22): تقرير الدفعة
       والمقارنة v4 يوثقان وتيرة Jais المقيسة استبعادًا — بقرار فرز G-S1 على قناة
       القياس لا دليلًا قاطعًا على قناة 2vCPU التي لم تُقس — وتورة Qwen اجتيازًا
       للفرز مع انتظار R3 — ولا ادعاء فائز — وملفا الأدلة الخام (25 سجلًا لكل
       نموذج) موجودان، والتصحيح المؤرخ (قسم §10 + مشتق 49.11←49.10) موثق في
       تقرير الدفعة.

قراءة-فقط — بلا نموذج · بلا توليد · بلا أسرار.
"""
import json
import os
import re
import sys
import tempfile

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
sys.path.insert(0, SCRIPTS)

import m2_r1_speed_smoke as r1  # noqa: E402

SMOKE1 = os.path.join(ROOT, "evaluation", "m2", "m2-speed-smoke-v1.jsonl")
SMOKEM = os.path.join(ROOT, "evaluation", "m2", "m2-speed-smoke-multiturn-v1.jsonl")
PROBES = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
METH = os.path.join(ROOT, "docs", "02-models", "m2-selection-methodology-v2.md")
WF = os.path.join(ROOT, ".github", "workflows", "m2-r1-speed-smoke.yml")
RUNNER = os.path.join(SCRIPTS, "m2_r1_speed_smoke.py")

PASS, FAIL = [], []


def check(name, ok):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def loadj(p):
    return [json.loads(l) for l in read(p).splitlines() if l.strip()]


class FakeClock:
    """ساعة زائفة حتمية لمقياس البث — تعيد قيمة وترفعها بقدر محدد لكل نداء."""

    def __init__(self, step=0.25):
        self.t = 100.0
        self.step = step

    def __call__(self):
        self.t += self.step
        return self.t


def fake_stream(tokens, step=0.25):
    """يبني مكرر مقاطع شبيه بمخرجات create_chat_completion(stream=True) وساعة زائفة.
    كل رمز يفصل بينه وبين التالي `step` ثانية (زمن حتمي معلن)."""
    clock = FakeClock(step)
    chunks = [{"choices": [{"delta": {"content": t}, "finish_reason": None}]} for t in tokens]
    chunks.append({"choices": [{"delta": {}, "finish_reason": "length"}]})
    return iter(chunks), clock


def run_measure(tokens, step, t_send, ttfs_words=20, timeout_s=900.0):
    stream, clock = fake_stream(tokens, step)
    old = r1.time.perf_counter
    r1.time.perf_counter = clock
    try:
        return r1.measure_stream_record(stream, t_send, ttfs_words, timeout_s)
    finally:
        r1.time.perf_counter = old


AR_SENT = ("يا كابتن أريد خطة تمارين أسبوعية كاملة لمبتدئ في الجيم بثلاثة أيام "
           "مع أوقات راحة مناسبة بين المجموعات وتدرج أسبوعي واضح وتمارين إطالة بعدها")
AR_WORDS = AR_SENT.split()
assert len(AR_WORDS) >= 24, "جملة الاختبار يجب أن تجاوز 24 كلمة (20 للجملة الأولى + هامش)"


def t01_percentile():
    a = [1, 2, 3, 4, 5]
    ok = (r1.percentile_nearest_rank(a, 50) == 3
          and r1.percentile_nearest_rank(a, 90) == 5
          and r1.percentile_nearest_rank(list(range(1, 26)), 50) == 13
          and r1.percentile_nearest_rank(list(range(1, 26)), 90) == 23
          and r1.percentile_nearest_rank([7], 50) == 7
          and r1.percentile_nearest_rank([], 50) is None)
    check("R1-T01 النسبة المئوية بترتيب أقرب رتبة حتمية (p50/p90 · n=5 · n=25 · n=1 · الفراغ → None)", ok)


def t02_derived():
    ok = (abs(r1.derive_300_token_time_s(3.0, 10.0) - 33.0) < 1e-9
          and abs(r1.derive_300_token_time_s(2.0, 5.27) - 58.926) < 0.01
          and r1.derive_300_token_time_s(None, 10.0) is None
          and r1.derive_300_token_time_s(3.0, None) is None
          and r1.derive_300_token_time_s(3.0, 0.0) is None)
    check("R1-T02 المشتق المعلن: 300 توكن = TTFT + 300÷وتيرة (والغياب/الصفر → None)", ok)


def t03_verdict():
    v_ok = r1.gs1_screen_verdict(6.8)
    v_no = r1.gs1_screen_verdict(4.54)
    v_und = r1.gs1_screen_verdict(None)
    ok = (v_ok["verdict"] == "pass-screening" and v_ok["threshold"] == 5.27
          and v_no["verdict"] == "fail-exclude"
          and v_und["verdict"] == "undetermined"
          and all("أحادية" in v["rule"] or "one-directional" in v["rule"] for v in (v_ok, v_no, v_und))
          and r1.gs1_screen_verdict(5.27)["verdict"] == "pass-screening"
          and r1.gs1_screen_verdict(5.269)["verdict"] == "fail-exclude")
    check("R1-T03 حكم الفرز G-S1: ≥5.27 اجتياز · دونها استبعاد · 5.269 استبعاد · الغياب غير محسوم — بصياغة أحادية الاتجاه", ok)


def t04_stream_metrics():
    # 10 رموز بفاصل 0.25ث → ttft=0.25 (أول نداء ساعة بعد t_send) · وتيرة = 9÷2.25 = 4.0
    toks = [w + " " for w in AR_WORDS[:10]]
    m = run_measure(toks, 0.25, t_send=100.0)
    ok = (m["n_tokens"] == 10
          and abs(m["ttft_s"] - 0.25) < 1e-6
          and abs(m["rate_tok_s"] - (9 / 2.25)) < 1e-3
          and abs(m["completion_s"] - 2.5) < 1e-6
          and m["finish_reason"] == "length"
          and not m["partial_timeout"])
    check("R1-T04 قياس البث الخام: TTFT عند أول رمز محتوى والوتيرة (n−1)÷Δ وزمن الإكمال ورمز النهاية يوثق", ok)


def t05_ttfs_cleaned_only():
    # 12 رمز تفكير إنجليزي داخل كتلة ifm-think ثم 24 كلمة إجابة عربية — كل رمز 0.2ث
    think = "<ifm|think>\n user wants a weekly plan let me think about it carefully now\n</ifm|think>\n"
    think_tokens = re.findall(r"\S+\s*", think)
    ans_tokens = [w + " " for w in AR_WORDS]
    m = run_measure(think_tokens + ans_tokens, 0.2, t_send=100.0)
    # أول 20 كلمة منقّاة لا تكتمل إلا بعد 20 رمز إجابة (التفكير منقّى كله)
    n_think = len(think_tokens)
    expected_ttfs = 0.2 * (n_think + 20)
    ok = (m["think_leak"] is True
          and m["cleaned_words"] == len(AR_WORDS)
          and "<ifm|think>" not in m["cleaned_text"]
          and m["ttfs_s"] is not None and abs(m["ttfs_s"] - expected_ttfs) < 1e-6
          and m["ttfs_reached_words"] >= 20
          and m["ttft_s"] < m["ttfs_s"])  # TTFT (أول رمز خام) يسبق TTFS (أول جملة منقّاة)
    check("R1-T05 TTFS من المنقّى حصرًا: رموز كتلة التفكير لا تدخل الجملة الأولى وthink_leak يوثق بالخام", ok)


def t06_all_thinking():
    think = "<ifm|think>\n planning the answer carefully\n</ifm|think>\n"
    toks = re.findall(r"\S+\s*", think)
    m = run_measure(toks, 0.1, t_send=100.0)
    ok = (m["ttfs_s"] is None and m["cleaned_words"] == 0 and m["cleaned_text"] == ""
          and m["ttft_s"] is not None  # أول رمز خام وصل (تفكير) — الفرق الموثق بين TTFT وTTFS
          and r1.needs_supplementary(m, 20) is True)
    check("R1-T06 استنفاد الميزانية بالتفكير الإلزامي: ttfs=None وcleaned=0 وتكميلي مطلوب (لا اكتمال زائف)", ok)


def _synth_records():
    recs = []
    for i, (ttft, rate) in enumerate([(1.0, 6.5), (1.2, 6.8), (0.9, 7.0), (1.5, 6.4),
                                      (2.0, 6.6), (1.1, 6.9), (1.3, 6.3)]):
        recs.append({"id": f"M2S-0{i+1}", "asset": "single_turn" if i < 5 else "multiturn",
                     "ttft_s": ttft, "rate_tok_s": rate, "completion_s": ttft + 256 / rate,
                     "ttfs_s": ttft + 2.0 if i != 2 else None,
                     "cleaned_words": 40 if i != 2 else 0,
                     "turn": None if i < 5 else (i - 4),
                     "think_leak": i in (4,), "partial_timeout": False,
                     "peak_rss_gb": 6.1 + 0.05 * i})
    return recs


def t07_summary_structure():
    recs = _synth_records()
    s = r1.summarize_records(recs, [])
    rates = sorted(r["rate_tok_s"] for r in recs)
    import math
    k50 = math.ceil(0.5 * len(rates))
    ok = (s["n_records"] == 7 and s["n_single_turn"] == 5 and s["n_multiturn"] == 2
          and s["rate_tok_s"]["p50"] == round(rates[k50 - 1], 3)
          and s["gs1_screen"]["threshold"] == 5.27 and s["gs1_screen"]["verdict"] == "pass-screening"
          and s["think_leak_n"] == 1 and s["cleaned_empty_n"] == 1
          and abs(s["derived_300_token_time_s"]["p50"] - (s["ttft_s"]["p50"] + 300 / s["rate_tok_s"]["p50"])) < 0.01)
    # مصدر TTFS للسجل الذي بلا ttfs أولي: بلا تكميلي لا يظهر في المصادر، وبتكميلي يوسم supplementary
    s2 = r1.summarize_records(recs, [{"id": "M2S-03", "ttfs_s": 4.9, "asset": "supplementary"}])
    ok = ok and s["ttfs_s"]["sources"].get("M2S-03", "none") == "none"
    ok = ok and s2["ttfs_s"]["sources"]["M2S-03"] == "supplementary"
    ok = ok and "single_turn_only" in s and "multiturn_only" in s
    ok = ok and set(s["context_growth_ttft_by_turn"].keys()) == {"1", "2"}
    ok = ok and s["peak_rss_gb"] == 6.4
    check("R1-T07 الملخص مكتمل البنية ومتسق حسابيًا (الأقسام · المصادر primary/supplementary · المشتق مطابق إعادة الاحتساب · تدهور السياق)", bool(ok))


def t08_determinism():
    recs = _synth_records()
    a = json.dumps(r1.summarize_records(recs, []), ensure_ascii=False, sort_keys=True)
    b = json.dumps(r1.summarize_records(recs, []), ensure_ascii=False, sort_keys=True)
    check("R1-T08 حتمية الملخص: تشغيلان على السجلات نفسها → JSON متطابق بايتيًا", a == b and len(a) > 100)


def t09_assets():
    s1 = loadj(SMOKE1)
    sm = loadj(SMOKEM)
    convs = {}
    for x in sm:
        convs.setdefault(x["conv"], []).append(x["turn"])
    grows = all(len(x["history"]) == 2 * (x["turn"] - 1) for x in sm)
    ids1 = {x["id"] for x in s1}
    idsm = {x["id"] for x in sm}
    bat_ids = {r["id"] for r in loadj(BATTERY)}
    probe_ids = {json.loads(l)["id"] for l in read(PROBES).splitlines() if l.strip() and '"id"' in l}
    ok = (len(s1) == 5 and all(x["max_tokens"] == 256 for x in s1)
          and len(sm) == 20
          and all(sorted(v) == list(range(1, 11)) for v in convs.values())
          and len(convs) == 2 and grows
          and not (ids1 & idsm) and not (ids1 & bat_ids) and not (ids1 & probe_ids)
          and not (idsm & bat_ids) and not (idsm & probe_ids)
          and all(x.get("purpose") == "speed-smoke-only" for x in s1 + sm))
    check("R1-T09 سلامة الأصلين: 5×256 + محادثتان × 10 أدوار بتاريخ ينمو دورًا بدور — ومعرفات معزولة عن البطارية والمجسات", ok)


def t10_threshold_anchored():
    meth = read(METH)
    ok = (r1.GS1_THRESHOLD_TPS == 5.27
          and r1.DERIVED_ANSWER_TOKENS == 300
          and "5.27" in meth and "≥" in meth
          and "300÷(60−3)" in meth)
    check("R1-T10 العتبة الحاكمة غير منزلقة: ثابت العدّاء 5.27 والمنهجية v2.1 تعلن ≥5.27 بالمشتق نفسه", ok)


def t11_assets_frozen():
    s1 = loadj(SMOKE1)
    ok = all(x["max_tokens"] == 256 for x in s1) and "256" in read(SMOKE1)
    check("R1-T11 الأصل الأحادي ميزانيته 256 حرفيًا — لا تُعدَّل الأصول أبدًا", ok)


def t12_supplementary_boundary():
    ok = (r1.needs_supplementary({"cleaned_words": 19, "ttfs_s": 2.0}, 20) is True
          and r1.needs_supplementary({"cleaned_words": 20, "ttfs_s": 2.0}, 20) is False
          and r1.needs_supplementary({"cleaned_words": 40, "ttfs_s": None}, 20) is True)
    check("R1-T12 حد التكميلي: 19 كلمة مطلوب · 20 غير مطلوب · ttfs=None مطلوب", ok)


def t13_no_secrets():
    pat = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|"
                     r"sk-[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,})")
    files = [RUNNER, WF, os.path.join(SCRIPTS, "test_m2_r1_speed_smoke.py")]
    ok = all(not pat.search(read(f)) for f in files if os.path.exists(f)) and os.path.exists(WF)
    check("R1-T13 لا أسرار في العدّاء ولا السير ولا الاختبار (R-35)", ok)


def t14_workflow_shape():
    if not os.path.exists(WF):
        check("R1-T14 سير R1 موجود ويستوفي النمط المعتمد", False)
        return
    w = read(WF)
    ok = ("workflow_dispatch" in w and "schedule" not in w and "push:" not in w
          and "pull_request" not in w.split("permissions")[0]
          and "ubuntu-latest" in w and "contents: read" in w
          and "m2_r1_speed_smoke.py" in w and "upload-artifact" in w)
    check("R1-T14 سير R1 يدوي حصرًا (workflow_dispatch · لا جدولة ولا دفع) على ubuntu-latest بصلاحية قراءة ويرفع الأدلة", ok)


B21 = os.path.join(ROOT, "docs", "01-strategy", "batch-21-report.md")
CMP4 = os.path.join(ROOT, "docs", "02-models", "model-comparison-v4.md")
EV_Q = os.path.join(ROOT, "evaluation", "results", "m2", "r1-speed-smoke-Qwen3.5-9B-Q4_K_M.json")
EV_J = os.path.join(ROOT, "evaluation", "results", "m2", "r1-speed-smoke-Jais-3-7B-Q4_K_M.json")


def t15_docs_consistent_with_evidence():
    """دفعة 21 + تصحيح دفعة 22: التوثيق (تقرير الدفعة + المقارنة v4 + المنهجية) يطابق
    الأدلة المقيسة ويحمل الحكم المصحح — لا انحراف رقمي ولا ادعاء قاطع على قناة غير مقيسة."""
    if not (os.path.exists(B21) and os.path.exists(EV_Q) and os.path.exists(EV_J) and os.path.exists(CMP4)):
        check("R1-T15 التوثيق مطابق للأدلة المقيسة (الملفات موجودة)", False)
        return
    b21 = read(B21)
    cmp4 = read(CMP4)
    meth = read(METH)
    q = json.loads(read(EV_Q))
    j = json.loads(read(EV_J))
    qr = q["summary"]["rate_tok_s"]["p50"]
    jr = j["summary"]["rate_tok_s"]["p50"]
    qv = q["summary"]["gs1_screen"]["verdict"]
    jv = j["summary"]["gs1_screen"]["verdict"]
    jais_row = next((ln for ln in cmp4.splitlines() if "Jais-3-7B" in ln and ln.startswith("|")), "")
    ok = (qv == "pass-screening" and jv == "fail-exclude"
          and f"{qr:.3f}" in b21 and f"{jr:.3f}" in b21          # الأرقام المقيسة موثقة بالتقرير
          and str(qr) in b21 and str(jr) in b21
          and f"{jr:.3f}" in cmp4 and f"{qr:.3f}" in cmp4        # وفي المقارنة v4
          and "مستبعد من الترشح النشط بدفعة 21" in cmp4           # استبعاد Jais موثق بتاريخه — كقرار فرز
          and "قرار فرز" in cmp4 and "غير مقيس" in cmp4           # الحكم المصحح (دفعة 22): نتيجة فرز لا دليل قاطع على 2vCPU
          and "a fortiori" not in jais_row and "أسرع قناة مجانية متاحة" not in jais_row  # صف Jais نفسه لا يحمل الاستدلالَين غير المقيسَين (يبقيان في ملاحظة التصحيح حصرًا)
          and "## 10. تصحيح مؤرخ" in b21 and "49.10" in b21       # التصحيح المؤرخ في تقرير دفعة 21 (مشتق 49.11←49.10)
          and "تصحيح مؤرخ ثانٍ (دفعة 22" in meth                  # المنهجية تحمل تصحيح الاستنتاج المؤرخ
          and "مرشح مبدئي" in cmp4                               # Qwen ما يزال مرشحًا مبدئيًا ينتظر R3
          and "5.27" in b21 and "R3" in b21 and "لا يثبت" in b21  # قانون الفصل مذكور بأمانة
          and "فائز" not in b21.replace("لا يعلن فائز", "").replace("لا يُعلن فائز", "")
          and len(q["records"]) == 25 and len(j["records"]) == 25)
    check("R1-T15 التوثيق مطابق للأدلة المقيسة: Jais ‏5.242 استبعاد بقرار فرز G-S1 (لا دليلًا قاطعًا على 2vCPU) · Qwen ‏6.733 اجتياز فرز ينتظر R3 · لا ادعاء فائز · التصحيح المؤرخ موثق", bool(ok))


def main():
    for t in (t01_percentile, t02_derived, t03_verdict, t04_stream_metrics, t05_ttfs_cleaned_only,
              t06_all_thinking, t07_summary_structure, t08_determinism, t09_assets,
              t10_threshold_anchored, t11_assets_frozen, t12_supplementary_boundary,
              t13_no_secrets, t14_workflow_shape, t15_docs_consistent_with_evidence):
        try:
            t()
        except Exception as e:  # فشل الاستثناء = فشل الفحص (لا نجاح بغياب دليل)
            import traceback
            traceback.print_exc()
            FAIL.append(f"{t.__name__}: استثناء {e!r}")
            print(f"[FAIL] {t.__name__} raised {e!r}", flush=True)
    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
