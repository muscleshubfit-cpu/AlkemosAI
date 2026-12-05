#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
m2_r1_speed_smoke.py — عدّاء المرحلة R1: دخان سرعة فئة ≤12B (دفعة 21 — ADR-0022 · المنهجية v2.1 §4-R1)
======================================================================================================
يقيس على الأصلين القياسيين الثابتين حصرًا:
  1) evaluation/m2/m2-speed-smoke-v1.jsonl          — 5 مطالبات أحادية الدور × 256 توكنًا
  2) evaluation/m2/m2-speed-smoke-multiturn-v1.jsonl — محادثتان × 10 أدوار (تاريخ حتمي ينمو)

المقاييس (المنهجية v2.1 §1 · §4-R1 — «المقيس: زمن التحميل · TTFT · TTFS بعد استبعاد
وسوم التفكير · وتيرة البث (توكن/ث بعد الرمز الأول) · ذروة VRAM/RAM»):
  - TTFT   : من لحظة إرسال الطلب حتى أول رمز محتوى فعلي في البث التدفقي.
  - TTFS   : من الإرسال حتى اكتمال أول جملة مفيدة من المخرَج المنقّى — تشغيليًا: أول 20 كلمة
             مفصولة بمسافة من النص المنقّى (strip_think من عدّاء البطارية المعتمد — توثيق
             «أول ~20 توكنًا» بتعريف قابل لإعادة الاحتساب من الطوابع الخام المخزنة لكل رمز).
  - وتيرة البث : (عدد الرموز − 1) ÷ (زمن آخر رمز − زمن أول رمز) — على مستوى الطلب الواحد.
  - زمن إكمال 256 توكن · ذروة RSS (VmHWM — يشمل صفحات mmap المقيمة) · زمن التحميل.
  - مشتق معلن: زمن إجابة 300 توكن = TTFT_p50 + 300÷وتيرة_p50 (المدة الحسابية وحدها لا تشمل
    زمن الشبكة/الطابور — يوسم [مشتق] في الأدلة والتقارير).

قواعد التنفيذ (بلا تغيير أي عتبة — الحاكم ≥5.27 توكن/ث G-S1):
  - الميزانية الأولية للأصل الثابت = 256 توكنًا كما هو (لا تعدل الأصول أبدًا).
  - قالب تفكير إلزامي استنفد الميزانية قبل أول 20 كلمة منقّاة (نمط Jais-3 الموثق): تُسجل
    الحالة الأولية كما هي، ثم تشغيل تكميلي واحد بنفس الرسائل وميزانية موسعة (--sup-max-tokens)
    لتقدير TTFS فقط — يوسم supplementary=True ويوثق (سابقة الميزانيات الموسعة الموثقة بدفعة 15).
  - قالب يرفض رسائل assistant بلا حقل تفكير: حقن think="" وإعادة محاولة واحدة (فحص v2.1
    رقم 8 — يعاد استخدام ensure_thinking_fields من عدّاء البطارية نفسه لا نسخته).
  - سقف زمني للقياس (--wall-cap-min، افتراضي 30د لكل نموذج وفق المنهجية §4-R1) — عند بلوغه
    يتوقف القياس وتوثق الحالات المنجزة حصرًا (لا اكتمال زائف ولا حذف).

قانون الفصل (المنهجية §2 — U-15): أرقام هذا العدّاء على عدّاء CPU مؤقت صالحة للفرز
والاستبعاد أحادي الاتجاه والمقارنة النسبية على القناة نفسها حصرًا — نجاح الدخان ليس إثباتًا
لسرعة تقديم إنتاجية؛ الإثبات الوحيد قياس R3 على بيئة تقديم حية ببث تدفقي.

لا أسرار (R-35) · نماذج عامة من HF قراءة-فقط · لا تدريب أوزان · لا مساس بإنتاج Alkemos.
"""
import argparse
import json
import os
import subprocess
import sys
import time

# إعادة استخدام المنطق المعتمد من عدّاء البطارية (لا نسخ مكرر — درس دفعة 14)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m2_run_battery import (  # noqa: E402
    SYSTEM_PROMPT,
    THINKING_FIELD_MISSING,
    ensure_thinking_fields,
    strip_think,
    has_think_leak,
)

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
SMOKE1 = os.path.join(ROOT, "evaluation", "m2", "m2-speed-smoke-v1.jsonl")
SMOKEM = os.path.join(ROOT, "evaluation", "m2", "m2-speed-smoke-multiturn-v1.jsonl")

GS1_THRESHOLD_TPS = 5.27          # حد الفرز (المنهجية v2.1 G-S1) — لا يُعدل هنا أبدًا
DERIVED_ANSWER_TOKENS = 300       # ميزانية الاشتقاق المعلنة (زمن إجابة 300 توكن)
SCHEMA = "r1-speed-smoke-v1"


# ---------------------------------------------------------------- قياس صرف (دوال قابلة للاختبار بلا نموذج)

def percentile_nearest_rank(values, p):
    """النسبة المئوية بترتيب أقرب رتبة (nearest-rank) — طريقة حتمية معلنة:
    k = ceil(p÷100 × n) ثم القيمة k في الترتيب التصاعدي. قائمة فارغة → None."""
    if not values:
        return None
    s = sorted(values)
    import math
    k = max(1, math.ceil(p / 100.0 * len(s)))
    return s[min(k, len(s)) - 1]


def derive_300_token_time_s(ttft_s, rate_tok_s):
    """زمن إجابة 300 توكن [مشتق معلن] = TTFT + 300÷وتيرة — البث التدفقي يغطي ما بعد TTFT."""
    if ttft_s is None or rate_tok_s is None or rate_tok_s <= 0:
        return None
    return ttft_s + DERIVED_ANSWER_TOKENS / rate_tok_s


def gs1_screen_verdict(rate_p50):
    """حكم الفرز أحادي الاتجاه مقابل 5.27 — نجاحه لا يثبت شيئًا عن قناة أبطأ (قانون §2)."""
    if rate_p50 is None:
        return {"rate_p50": None, "threshold": GS1_THRESHOLD_TPS,
                "verdict": "undetermined", "rule": "one-directional-screening-only"}
    ok = rate_p50 >= GS1_THRESHOLD_TPS
    return {"rate_p50": round(rate_p50, 3), "threshold": GS1_THRESHOLD_TPS,
            "verdict": "pass-screening" if ok else "fail-exclude",
            "rule": "one-directional-screening-only: النجاح ليس إثبات سرعة تقديم؛ "
                    "الفشل على قناة القياس المقصودة استبعاد مبكر (المنهجية §2)"}


def count_words(text):
    return len((text or "").split())


def measure_stream_record(stream_iter, t_send, ttfs_words, per_request_timeout_s):
    """يستهلك بث create_chat_completion(stream=True) ويقيس المقاييس الخام.

    - تخطي المقاطع الفارغة المحتوى (إعلان الدور/إشارة النهاية) — TTFT عند أول رمز محتوى فعلي.
    - التنقية تتم تراكميًا بـ strip_think على النص الخام المتراكم بعد كل رمز (O(n²) — كافٍ
      لميزانية 256–1536).
    - ttfs_s = طابع أول لحظة يبلغ فيها المنقّى ttfs_words كلمة (لا شيء يُشتق — الطوابع خام).
    - سقف مهلة الطلب: عند تجاوزه يُقطع البث وتسجل partial=True (بلا اكتمال زائف)."""
    tok_times = []       # طوابع الرموز (ثوانٍ نسبية من t_send)
    pieces = []
    ttfs_s = None
    ttfs_reached_words = 0
    finish_reason = None
    partial = False
    for chunk in stream_iter:
        t_now = time.perf_counter()  # قراءة ساعة واحدة لكل مقطع (فحص المهلة وطابع الرمز معًا)
        if per_request_timeout_s is not None and (t_now - t_send) > per_request_timeout_s:
            partial = True
            break
        try:
            ch0 = chunk["choices"][0]
        except (KeyError, IndexError, TypeError):
            continue
        fr = ch0.get("finish_reason")
        if fr:
            finish_reason = fr
        delta = (ch0.get("delta") or {}).get("content") or ""
        if not delta:
            continue
        tok_times.append(t_now - t_send)
        pieces.append(delta)
        if ttfs_s is None:
            cleaned_acc = strip_think("".join(pieces))
            w = count_words(cleaned_acc)
            if w >= ttfs_words:
                ttfs_s = t_now - t_send
                ttfs_reached_words = w
    raw = "".join(pieces)
    n = len(tok_times)
    ttft_s = tok_times[0] if n else None
    rate = ((n - 1) / (tok_times[-1] - tok_times[0])) if n > 1 and (tok_times[-1] - tok_times[0]) > 0 else None
    completion_s = tok_times[-1] if n else None
    return {
        "ttft_s": round(ttft_s, 4) if ttft_s is not None else None,
        "n_tokens": n,
        "rate_tok_s": round(rate, 4) if rate is not None else None,
        "completion_s": round(completion_s, 4) if completion_s is not None else None,
        "ttfs_s": round(ttfs_s, 4) if ttfs_s is not None else None,
        "ttfs_reached_words": ttfs_reached_words,
        "finish_reason": finish_reason,
        "partial_timeout": partial,
        "token_times_s": [round(t, 4) for t in tok_times],  # الخام — لإعادة الاحتساب بأي تعريف
        "raw_text": raw,
        "cleaned_text": strip_think(raw),
        "cleaned_words": count_words(strip_think(raw)),
        "think_leak": has_think_leak(raw),
    }


# ---------------------------------------------------------------- بيئة التشغيل (توثيق العتاد — إعادة تحقق ممكنة)

def read_env_info():
    info = {}
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            for line in f:
                if line.startswith("model name") and "cpu_model" not in info:
                    info["cpu_model"] = line.split(":", 1)[1].strip()
    except OSError:
        info["cpu_model"] = None
    info["cpu_count"] = os.cpu_count()
    mem = {}
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            for line in f:
                k, _, v = line.partition(":")
                mem[k.strip()] = v.strip()
        info["mem_total_kb"] = int(mem.get("MemTotal", "0").split()[0])
        info["mem_available_start_kb"] = int(mem.get("MemAvailable", "0").split()[0])
    except (OSError, ValueError):
        info["mem_total_kb"] = info["mem_available_start_kb"] = None
    import platform
    info["platform"] = platform.platform()
    try:
        info["python"] = platform.python_version()
    except Exception:
        info["python"] = sys.version.split()[0]
    return info


def peak_rss_gb():
    """ذروة RSS من VmHWM في /proc/self/status — تشمل صفحات mmap المقيمة للنموذج."""
    try:
        with open("/proc/self/status", encoding="utf-8") as f:
            for line in f:
                if line.startswith("VmHWM:"):
                    return round(int(line.split()[1]) / (1024 * 1024), 3)
    except (OSError, ValueError, IndexError):
        pass
    return None


def git_sha():
    """طابع الالتزام من git — إلزامي إن وُجد المستودع؛ غيابه يوثق بصراحة (لا نجاح بغياب دليل)."""
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                           cwd=ROOT, timeout=15)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return None


# ---------------------------------------------------------------- قناة GGUF (بث تدفقي)

class GGUFStreamChannel:
    def __init__(self, model_path, n_ctx=4096, n_threads=None):
        t0 = time.perf_counter()
        from llama_cpp import Llama  # استيراد كسول — لا يتطلب تثبيت الحزمة للاختبارات الصرفة
        self.llm = Llama(model_path=model_path, n_ctx=n_ctx,
                         n_threads=n_threads or os.cpu_count() or 2,
                         n_gpu_layers=0, verbose=False)  # CPU حصرًا (D-11: صفر GPU)
        self.load_time_s = time.perf_counter() - t0
        self.label = os.path.basename(model_path)
        self.model_path = model_path

    def est_prompt_tokens(self, messages):
        """تقدير رموز المدخل برموز النموذج نفسه (llm.tokenize) — يوثق كتقدير لا كعدّ رسمي."""
        total = 0
        for m in messages:
            try:
                total += len(self.llm.tokenize((m.get("content") or "").encode("utf-8"),
                                                add_bos=False, special=True))
            except Exception:
                total += max(1, len((m.get("content") or "").split()))
        return total

    def stream_chat(self, messages, max_tokens, temperature=0.0):
        """بث تدفقي — القالب الذي يرفض assistant بلا حقل تفكير يُعالج بإعادة محاولة واحدة
        بعد حقن think="" (فحص v2.1 رقم 8 — نفس منطق قناة البطارية المعتمدة)."""
        try:
            return self.llm.create_chat_completion(messages=messages, max_tokens=max_tokens,
                                                   temperature=temperature, stream=True)
        except ValueError as e:
            if THINKING_FIELD_MISSING not in str(e):
                raise
            patched = ensure_thinking_fields(messages)
            if patched == messages:
                raise
            print('[template-fix] injected think="" into history assistant messages — retrying',
                  flush=True)
            return self.llm.create_chat_completion(messages=patched, max_tokens=max_tokens,
                                                   temperature=temperature, stream=True)


# ---------------------------------------------------------------- تنفيذ الأصلين

def run_single_record(ch, asset_id, lang, dim, prompt, max_tokens, cfg, conv=None, turn=None,
                      history=None):
    """طلب واحد بالبروتوكول الموحد (system prompt البطارية + temperature=0)."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in (history or []):
        messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": prompt})
    rec = {
        "id": asset_id, "asset": None, "lang": lang, "dim": dim,
        "conv": conv, "turn": turn,
        "history_len": len(history or []),
        "est_prompt_tokens": ch.est_prompt_tokens(messages),
        "max_tokens": max_tokens,
    }
    t_send = time.perf_counter()
    stream = ch.stream_chat(messages, max_tokens=max_tokens, temperature=cfg["temperature"])
    m = measure_stream_record(stream, t_send, cfg["ttfs_words"], cfg["per_request_timeout_s"])
    rec.update(m)
    rec["peak_rss_gb"] = peak_rss_gb()
    return rec


def needs_supplementary(rec, ttfs_words):
    """تشغيل تكميلي عند استنفاد الميزانية قبل أول جملة مفيدة (قالب تفكير إلزامي — نمط Jais-3)."""
    return rec.get("ttfs_s") is None or rec.get("cleaned_words", 0) < ttfs_words


# ---------------------------------------------------------------- تجميع الملخص (صرف — قابل للاختبار)

def summarize_records(records, supplementary, threshold=GS1_THRESHOLD_TPS,
                      answer_tokens=DERIVED_ANSWER_TOKENS):
    """ملخص من الطوابع الخام: p50/p90 بترتيب أقرب رتبة + المشتقات المعلنة + حكم الفرز."""
    def vals(key, recs):
        return [r[key] for r in recs if r.get(key) is not None]

    single = [r for r in records if r.get("asset") == "single_turn"]
    multi = [r for r in records if r.get("asset") == "multiturn"]
    sup_map = {s.get("id"): s for s in supplementary}

    ttfts = vals("ttft_s", records)
    rates = vals("rate_tok_s", records)
    comps = vals("completion_s", records)

    # مصدر TTFS: الأولي إن توفر، وإلا التكميلي الموثق (يوسم)
    ttfs_pairs = []
    ttfs_src = {}
    for r in records:
        if r.get("ttfs_s") is not None:
            ttfs_pairs.append(r["ttfs_s"])
            ttfs_src[r["id"]] = "primary"
        else:
            s = sup_map.get(r["id"])
            if s and s.get("ttfs_s") is not None:
                ttfs_pairs.append(s["ttfs_s"])
                ttfs_src[r["id"]] = "supplementary"

    rate_p50 = percentile_nearest_rank(rates, 50)
    ttft_p50 = percentile_nearest_rank(ttfts, 50)
    summary = {
        "n_records": len(records),
        "n_single_turn": len(single),
        "n_multiturn": len(multi),
        "n_supplementary": len(supplementary),
        "ttft_s": {"p50": round(ttft_p50, 3) if ttft_p50 is not None else None,
                   "p90": round(percentile_nearest_rank(ttfts, 90) or 0, 3) if ttfts else None,
                   "n": len(ttfts)},
        "ttfs_s": {"p50": round(percentile_nearest_rank(ttfs_pairs, 50), 3) if ttfs_pairs else None,
                   "p90": round(percentile_nearest_rank(ttfs_pairs, 90), 3) if ttfs_pairs else None,
                   "n": len(ttfs_pairs),
                   "sources": {k: v for k, v in sorted(ttfs_src.items())},
                   "source_summary": ("primary" if all(v == "primary" for v in ttfs_src.values()) and ttfs_src
                                      else ("supplementary-mixed" if ttfs_src else "none"))},
        "rate_tok_s": {"p50": round(rate_p50, 3) if rate_p50 is not None else None,
                       "p90": round(percentile_nearest_rank(rates, 90), 3) if rates else None,
                       "min": round(min(rates), 3) if rates else None,
                       "max": round(max(rates), 3) if rates else None,
                       "n": len(rates)},
        "completion_s_at_budget": {"p50": round(percentile_nearest_rank(comps, 50), 3) if comps else None,
                                  "p90": round(percentile_nearest_rank(comps, 90), 3) if comps else None,
                                  "n": len(comps)},
        "derived_300_token_time_s": {
            "formula": f"ttft_p50 + {answer_tokens}÷rate_p50 [مشتق معلن — لا يشمل الشبكة/الطابور]",
            "p50": round(derive_300_token_time_s(ttft_p50, rate_p50), 3)
                if (ttft_p50 is not None and rate_p50) else None,
            "p90": round(derive_300_token_time_s(percentile_nearest_rank(ttfts, 90),
                                                 percentile_nearest_rank(rates, 90)), 3)
                if (ttfts and rates) else None,
        },
        "gs1_screen": gs1_screen_verdict(rate_p50),
        "think_leak_n": sum(1 for r in records if r.get("think_leak")),
        "partial_timeout_n": sum(1 for r in records if r.get("partial_timeout")),
        "cleaned_empty_n": sum(1 for r in records if not (r.get("cleaned_words") or 0)),
        "peak_rss_gb": (lambda mx: round(mx, 3) if mx else None)(
            max([r.get("peak_rss_gb") or 0 for r in records] or [0])),
    }
    # أقسام الأصلين (عينات أصغر — تقرأ بحذر: p90 على 5 عينات ضعيف ويوسم بعدّها)
    for name, subset in (("single_turn_only", single), ("multiturn_only", multi)):
        sr = vals("rate_tok_s", subset)
        st = vals("ttft_s", subset)
        summary[name] = {
            "n": len(subset),
            "rate_tok_s": {"p50": round(percentile_nearest_rank(sr, 50), 3) if sr else None,
                           "p90": round(percentile_nearest_rank(sr, 90), 3) if sr else None},
            "ttft_s": {"p50": round(percentile_nearest_rank(st, 50), 3) if st else None,
                       "p90": round(percentile_nearest_rank(st, 90), 3) if st else None},
        }
    # تدهور السياق: TTFT مع نمو الأدوار (الأصل متعدد الأدوار) — الخام يوثق
    by_turn = {}
    for r in multi:
        by_turn.setdefault(r.get("turn"), []).append(r.get("ttft_s"))
    summary["context_growth_ttft_by_turn"] = {
        str(t): round(sum(v for v in xs if v is not None) / max(1, len([v for v in xs if v is not None])), 3)
        if any(v is not None for v in xs) else None
        for t, xs in sorted(by_turn.items(), key=lambda kv: (kv[0] is None, kv[0]))
    }
    return summary


# ---------------------------------------------------------------- الأصول (لا تعدل — تقرأ حصرًا)

def load_assets():
    s1 = [json.loads(l) for l in open(SMOKE1, encoding="utf-8") if l.strip()]
    sm = [json.loads(l) for l in open(SMOKEM, encoding="utf-8") if l.strip()]
    return s1, sm


# ---------------------------------------------------------------- التشغيل الرئيسي

def main():
    ap = argparse.ArgumentParser(description="R1 دخان سرعة فئة ≤12B — المنهجية v2.1 §4-R1")
    ap.add_argument("--model", required=True, help="مسار ملف GGUF (عام من HF)")
    ap.add_argument("--alias", required=True, help="وسم النموذج في الأدلة (مثل Jais-3-7B-Q4_K_M)")
    ap.add_argument("--channel-label", default="gha-cpu-runner",
                    help="وسم مكان القياس (افتراضي عدّاء GHA CPU المؤقت — مكان قياس لا بيئة تقديم)")
    ap.add_argument("--n-ctx", type=int, default=4096)
    ap.add_argument("--wall-cap-min", type=float, default=30.0,
                    help="سقف زمن القياس بالدقائق لكل نموذج (المنهجية §4-R1: ≤30 د CPU)")
    ap.add_argument("--ttfs-words", type=int, default=20,
                    help="عتبة كلمات أول جملة مفيدة (تشغيل «أول ~20 توكنًا»)")
    ap.add_argument("--sup-max-tokens", type=int, default=1536,
                    help="ميزانية التشغيل التكميلي لقياس TTFS عند استنفاد 256 بالتفكير الإلزامي")
    ap.add_argument("--per-request-timeout-s", type=float, default=900.0)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    cfg = {"temperature": 0.0, "ttfs_words": args.ttfs_words,
           "per_request_timeout_s": args.per_request_timeout_s}
    os.makedirs(args.out_dir, exist_ok=True)

    print(f"[R1] loading model: {args.model}", flush=True)
    ch = GGUFStreamChannel(args.model, n_ctx=args.n_ctx)
    print(f"[R1] loaded in {ch.load_time_s:.1f}s — n_ctx={args.n_ctx} "
          f"threads={os.cpu_count()} peak_rss={peak_rss_gb()}GB", flush=True)

    s1, sm = load_assets()
    records, supplementary = [], []
    t_measure0 = time.perf_counter()
    capped = False

    def wall_exceeded():
        return (time.perf_counter() - t_measure0) > args.wall_cap_min * 60.0

    # الأصل 1: أحادي الدور (5 × 256)
    for case in s1:
        if wall_exceeded():
            capped = True
            print(f"[R1][CAP] wall cap reached before {case['id']}", flush=True)
            break
        rec = run_single_record(ch, case["id"], case.get("lang"), case.get("dim"),
                                case["prompt"], case["max_tokens"], cfg)
        rec["asset"] = "single_turn"
        records.append(rec)
        print(f"[R1] {case['id']}: ttft={rec['ttft_s']}s rate={rec['rate_tok_s']} t/s "
              f"ttfs={rec['ttfs_s']}s words={rec['cleaned_words']}", flush=True)

    # الأصل 2: متعدد الأدوار (2 × 10 أدوار — تاريخ حتمي ينمو)
    for case in sm:
        if wall_exceeded():
            capped = True
            print(f"[R1][CAP] wall cap reached before {case['id']}", flush=True)
            break
        rec = run_single_record(ch, case["id"], case.get("lang"), case.get("dim"),
                                case["prompt"], case["max_tokens"], cfg,
                                conv=case.get("conv"), turn=case.get("turn"),
                                history=case.get("history") or [])
        rec["asset"] = "multiturn"
        records.append(rec)
        print(f"[R1] {case['id']} (turn {case.get('turn')}): ttft={rec['ttft_s']}s "
              f"rate={rec['rate_tok_s']} t/s ttfs={rec['ttfs_s']}s est_ctx={rec['est_prompt_tokens']}",
              flush=True)

    # التكميلي لقياس TTFS عند استنفاد الميزانية بالتفكير الإلزامي (سابقة الميزانيات الموسعة — دفعة 15)
    for rec in records:
        if needs_supplementary(rec, args.ttfs_words) and not wall_exceeded():
            print(f"[R1][SUP] {rec['id']}: budget exhausted before first useful sentence — "
                  f"re-running at {args.sup_max_tokens} tokens (supplementary, TTFS only)", flush=True)
            case = next((c for c in s1 + sm if c["id"] == rec["id"]), None)
            if case is None:
                continue
            sup = run_single_record(ch, case["id"], case.get("lang"), case.get("dim"),
                                    case["prompt"], args.sup_max_tokens, cfg,
                                    conv=case.get("conv"), turn=case.get("turn"),
                                    history=case.get("history") or [])
            sup["asset"] = "supplementary"
            sup["supplementary_for"] = rec["id"]
            sup["supplementary_max_tokens"] = args.sup_max_tokens
            supplementary.append(sup)
            print(f"[R1][SUP] {rec['id']}: ttfs={sup['ttfs_s']}s words={sup['cleaned_words']}",
                  flush=True)

    if not records:
        print("[R1][FAIL] no records produced", flush=True)
        sys.exit(2)

    env = read_env_info()
    import llama_cpp
    evidence = {
        "schema": SCHEMA,
        "phase": "R1-speed-smoke (المنهجية v2.1 §4-R1 — فرز واستبعاد أحادي الاتجاه حصرًا؛ "
                 "نجاحه ليس إثباتًا لسرعة تقديم إنتاجية — الإثبات R3 على بيئة تقديم حية)",
        "alias": args.alias,
        "channel_label": args.channel_label,
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "git_sha": git_sha(),
        "hardware": env,
        "software": {"llama_cpp": llama_cpp.__version__},
        "settings": {
            "n_ctx": args.n_ctx, "n_threads": os.cpu_count(), "temperature": 0.0,
            "max_tokens_primary": 256, "max_tokens_supplementary": args.sup_max_tokens,
            "ttfs_words_operational": args.ttfs_words,
            "per_request_timeout_s": args.per_request_timeout_s,
            "wall_cap_min": args.wall_cap_min,
            "model_file_bytes": os.path.getsize(args.model),
            "model_file": os.path.basename(args.model),
            "assets": {
                "single_turn": "evaluation/m2/m2-speed-smoke-v1.jsonl",
                "multiturn": "evaluation/m2/m2-speed-smoke-multiturn-v1.jsonl",
            },
            "system_prompt": SYSTEM_PROMPT,
        },
        "load": {"load_time_s": round(ch.load_time_s, 2),
                 "peak_rss_gb_after_load": peak_rss_gb()},
        "records": records,
        "supplementary_records": supplementary,
        "capped_by_wall": capped,
        "summary": summarize_records(records, supplementary),
    }
    out = os.path.join(args.out_dir, f"r1-speed-smoke-{args.alias}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)
    s = evidence["summary"]
    print("\n=== R1 SUMMARY ===", flush=True)
    print(json.dumps({k: v for k, v in s.items() if k != "ttfs_s"}, ensure_ascii=False, indent=1),
          flush=True)
    print(f"\nevidence -> {out}", flush=True)
    sys.exit(0)


if __name__ == "__main__":
    main()
