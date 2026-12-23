#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات انحدار دفعة 20 — بوابات السرعة بمعيار تجربة المستخدم (منع اعتماد عتبات تخالف ميزانية التجربة).

U-1  المنهجية الحاكمة v2 موجودة وفيها الدرجتان (حد أدنى مقبول / هدف إنتاجي) وتعريفات
     مقاييس المستخدم السبعة (TTFT · TTFS أول جملة مفيدة · زمن الإكمال · تدهور السياق ·
     الاستقرار · الإقلاع البارد · وتيرة البث).
U-2  **اشتقاق الحد الأدنى (يعيد اشتقاق المعادلة كاملة):** زمن الإجابة = TTFT + 300÷وتيرة
     ≤ ميزانية الإكمال — فيُشتق الحد من الزمن المتبقي بعد أقصى TTFT مسموح
     (p50: 300÷(60−3) ≈ 5.26 · p90: ‏300÷(75−6) ≈ 4.35) ويُرفض أي حد معلن يخترق
     الميزانية في أي نسبة مئوية (العتبة القديمة 5 كانت تخترق: 3+300÷5=63ث > 60ث).
U-3  **اشتقاق الهدف الإنتاجي (المعادلة نفسها):** p50: ‏300÷(35−1.5) ≈ 8.96 · p90: ‏300÷(45−3)
     ≈ 7.14 — وتيرة 10 المجازة تحقق المعادلة (1.5+30=31.5 ≤ 35 · 3+30=33 ≤ 45).
U-4  الدرجتان مرتبتان قطعيًا: الإنتاجي أصرم من المقبول في كل مقياس (TTFT · TTFS ·
     الوتيرة · الإكمال · السياق · نسبة الفشل).
U-5  TTFS (لا TTFT) مقياس الاستجابة الأول: معرف من المخرَج المنقّى + إلزام استبعاد
     وسوم التفكير قبل العرض + TTFS ≥ TTFT داخل كل درجة.
U-6  قانون فصل الدفعي عن التقديم: حد الفرز شرط لزمي للاستبعاد أحادي الاتجاه حصرًا
     (لا يصلح إثبات قبول) + يُمنع اشتقاق زمن تقديم من أرقام البطاريات + لا اجتياز
     G-S2/G-S3 إلا بقياس R3 حي.
U-7  اتساق البوابات: G-C2 تشترط ≥5.27 توكن/ث على قناة التقديم — مطابقة لحد الفرز
     (لا تناقض داخلي بين بوابتين).
U-8  المقارنة v4 تعكس الحالات المصححة: gemma-4-26B مستبعدة (4.54 < 5.27) · Jais-3-32B
     مستبعد · gemma-4-12b دون الحد · Qwen3.5-9B وJais-3-7B مرشحان مبدئيان · لا ادعاء فائز.
U-9  أصول القياس معزولة: الدخان الأحادي (5) + متعدد الأدوار (2 محادثة × 10 أدوار
     بتاريخ ينمو دورًا بدور) — أغراض speed-smoke-only حصرًا وصفر تداخل معرفات مع
     البطارية والمجسات وبعضهما.
U-10 بروتوكول R3 كامل المتطلبات: نسب مئوية p50/p90 · 20 طلبًا متتاليًا · أطوال
     128/256/512 · سياق 0/5/10 أدوار · الإقلاع البارد · القيد الصادق (لا ادعاء سرعة
     تقديم بلا بيئة قياس).
U-11 اتساق التواريخ بقراءة git **إلزامية**: طابعا الالتزامين b7cd2e8 و73e8d38
     يُقرآن من git مباشرة ويطابقان الطابعين الموثقين حرفيًا (2026-12-04T18:20:25Z
     و2026-12-04T19:29:35Z) — فشل git أو غياب الالتزام أو تاريخ فارغ أو غير قابل
     للتحليل أو اختلافه عن الموثق = **فشل الاختبار** (لا قيمة افتراضية ولا نجاح
     بغياب الدليل) + اختبارات سلبية ن-1..ن-5 تثبت كل مسار فشل (إصلاح مستقل
     بأمر المالك: كان الفراغ يُعامل نجاحًا).
U-12 المصفوفة الآلية v4: العمودان الجديدان (وسيط الإجابة [مقيس] + زمن 300 توكن
     [مشتق دفعي]) وقيمهما مطابقة لإعادة الاحتساب من الخام + v1/v2/v3 محفوظة.
U-13 ميزانية طول الإجابة موثقة (حواري ≤200–300 · خطط ≤400) مع الإفصاح عن الإسهاب
     المقيس (وسيط gemma-4-26B ‏517 · Jais-3-32B ‏964) — لا افتراض بلا أصل خام.
U-14 تقرير دفعة 20 موجود ويغطي: المشكلات المكتشفة · الأدلة · التعديلات · الاختبارات ·
     ما بقي غير مثبت · القرار المطلوب من المالك + تصحيحه المؤرخ §7.
U-15 تمييز R1/R3: الدخان R1 على عدّاء CPU مؤقت (GHA) للفرز والاستبعاد أحادي
     الاتجاه حصرًا — ونجاحه هناك ليس إثباتًا لسرعة تقديم إنتاجية؛ R3 على بيئة
     تقديم حية ببث تدفقي هو الإثبات الوحيد لزمن استجابة المستخدم.

قراءة-فقط على الوثائق والنتائج الملتزمة — بلا أسرار (R-35) · بلا توليد.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
RES = os.path.join(ROOT, "evaluation", "results", "m2")

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail and not cond else ""))


def read(path):
    return open(path, encoding="utf-8").read()


def loadj(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


# ---- أدوات U-11: قراءة طوابع الالتزامات من git إلزاميًا (غياب الدليل فشل لا نجاح) ----
GIT_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")
# الطابعان الموثقان في تقرير دفعة 20 (§2 جدول الأدلة لb7cd2e8 · §7-د ل73e8d38)
# وفي رأس تقرير دفعة 19 — التزام الالتزام بهما يُفحص لا يُفترض:
DOC_DATE_B19 = "2026-12-04T18:20:25Z"   # طابع b7cd2e8 (دفعة 19)
DOC_DATE_B20 = "2026-12-04T19:29:35Z"   # طابع 73e8d38 (دفعة 20)


def _parse_iso(ts):
    """تحليل ISO-8601 صارم (يقبل Z والإزاحة الرقمية) — يرفع ValueError عند التالف."""
    return datetime.fromisoformat(ts[:-1] + "+00:00" if ts.endswith("Z") else ts)


def git_commit_date(repo, rev, run=subprocess.run):
    """قراءة تاريخ التزام (%cI) إلزامية: فشل git (خطأ/استثناء/مهلة) أو غياب الالتزام
    أو خرج فارغ أو تاريخ غير قابل للتحليل — كلها تعيد (None, السبب). لا قيمة افتراضية أبدًا."""
    try:
        proc = run(["git", "show", "-s", "--format=%cI", rev], cwd=repo,
                   capture_output=True, text=True, timeout=15)
    except Exception as exc:
        return None, f"git غير قابل للتشغيل ({type(exc).__name__}: {exc})"
    if proc.returncode != 0:
        return None, f"git فشل (exit={proc.returncode}): {proc.stderr.strip()[:100]}"
    out = proc.stdout.strip()
    if not out:
        return None, "أعاد git تاريخًا فارغًا"
    if not GIT_DATE_RE.match(out):
        return None, f"تاريخ غير قابل للتحليل: {out!r}"
    try:
        _parse_iso(out)
    except ValueError:
        return None, f"تاريخ غير قابل للتحليل: {out!r}"
    return out, ""


def date_verdict(date_str, err, documented):
    """حكم U-11: غياب الدليل ⇒ فشل — لا نجاح عند الفراغ (إصلاح الخلل المؤكد).
    المطابقة على اللحظة الزمنية نفسها (Z ≡ +00:00) مع الطابع الموثق."""
    if date_str is None:
        return False, f"لا دليل git: {err or 'غير معروف'}"
    try:
        if _parse_iso(date_str) != _parse_iso(documented):
            return False, f"طابع git {date_str} لا يطابق الموثق {documented}"
    except ValueError:
        return False, f"طابع git غير قابل للتحليل: {date_str!r}"
    return True, ""


class _FakeProc:
    """نتيجة git مزيّفة للاختبارات السلبية حصرًا (اختبار المنطق — ليست دليلًا نهائيًا)."""

    def __init__(self, rc=0, out=""):
        self.returncode, self.stdout, self.stderr = rc, out, ""


def negative_u11():
    """اختبارات U-11 السلبية: تثبت أن كل مسار غياب دليل يُفشل التحقق —
    محاكاة إخفاقات git لاختبار منطق التحقق حصرًا؛ الدليل النهائي هو تشغيل
    فحص U-11 نفسه على المستودع الفعلي أعلاه (لا بيانات مصطنعة)."""
    # ن-1: تعذر قراءة git (مسار ليس مستودعًا)
    d, e = git_commit_date(os.path.join(SCRIPTS, "..", "لا-مستودع-وهمي"), "b7cd2e8")
    ok1, _ = date_verdict(d, e, DOC_DATE_B19)
    check("U-11-ن1 (سلبي) تعذر قراءة git (ليس مستودعًا) يُفشل التحقق — لا يُعامل الفراغ نجاحًا", ok1 is False)
    # ن-2: غياب الالتزام (sha-40 غير موجود في المستودع الفعلي)
    d2, e2 = git_commit_date(ROOT, "0123456789abcdef0123456789abcdef01234567")
    ok2, _ = date_verdict(d2, e2, DOC_DATE_B19)
    check("U-11-ن2 (سلبي) غياب الالتزام (مرجع git غير موجود) يُفشل التحقق", ok2 is False)
    # ن-3: git أعاد تاريخًا فارغًا رغم exit=0 (محاكاة)
    d3, e3 = git_commit_date(ROOT, "b7cd2e8", run=lambda *a, **k: _FakeProc(0, ""))
    ok3, _ = date_verdict(d3, e3, DOC_DATE_B19)
    check("U-11-ن3 (سلبي) إرجاع git تاريخًا فارغًا يُفشل التحقق", ok3 is False)
    # ن-4: خرج غير قابل للتحليل (محاكاة)
    d4, e4 = git_commit_date(ROOT, "b7cd2e8", run=lambda *a, **k: _FakeProc(0, "تاريخ غير معروف"))
    ok4, _ = date_verdict(d4, e4, DOC_DATE_B19)
    check("U-11-ن4 (سلبي) تاريخ غير قابل للتحليل يُفشل التحقق", ok4 is False)
    # ن-5: اختلاف التاريخ عن الموثق (يوم لاحق — محاكاة)
    d5, e5 = git_commit_date(ROOT, "b7cd2e8", run=lambda *a, **k: _FakeProc(0, "2026-12-05T18:20:25Z"))
    ok5, _ = date_verdict(d5, e5, DOC_DATE_B19)
    check("U-11-ن5 (سلبي) طابع git مختلف عن الموثق (2026-12-05 بدل 2026-12-04) يُفشل التحقق", ok5 is False)


METH2 = os.path.join(ROOT, "docs", "02-models", "m2-selection-methodology-v2.md")
METH1 = os.path.join(ROOT, "docs", "02-models", "m2-selection-methodology-v1.md")
CMP4 = os.path.join(ROOT, "docs", "02-models", "model-comparison-v4.md")
B19 = os.path.join(ROOT, "docs", "01-strategy", "batch-19-report.md")
B20 = os.path.join(ROOT, "docs", "01-strategy", "batch-20-report.md")
STATE = os.path.join(ROOT, "STATE.md")
ROAD = os.path.join(ROOT, "MASTER_ROADMAP.md")
SMOKE1 = os.path.join(ROOT, "evaluation", "m2", "m2-speed-smoke-v1.jsonl")
SMOKEM = os.path.join(ROOT, "evaluation", "m2", "m2-speed-smoke-multiturn-v1.jsonl")
MX4 = os.path.join(RES, "compare", "m2-dimension-matrix-v4.json")
MX4MD = os.path.join(RES, "compare", "m2-dimension-matrix-v4.md")


def main():
    print("== دفعة 20: اختبارات انحدار بوابات السرعة بمعيار تجربة المستخدم (قراءة-فقط) ==")
    meth = read(METH2)

    # ---- U-1
    check("U-1 المنهجية v2 موجودة بدرجتيها ومقاييس المستخدم السبعة معرفة",
          os.path.exists(METH2)
          and "الحد الأدنى المقبول" in meth and "الهدف الإنتاجي" in meth
          and all(t in meth for t in ("**TTFT** (زمن أول رمز)", "**TTFS** (زمن أول جملة مفيدة)",
                                      "زمن إكمال الإجابة", "تدهور السياق", "الاستقرار", "الإقلاع البارد", "وتيرة البث")),
          "درجة أو مقياس مفقود")

    # ---- U-2/U-3: derivation consistency (the core anti-lax-threshold checks)
    m_floor = re.search(r"≥ \*\*(\d+(?:\.\d+)?) توكن/ث\*\* أحادية التدفق", meth)
    m_pace = re.search(r"\| وتيرة البث \(توكن/ث\) \| \*\*≥ (\d+(?:\.\d+)?)\*\* \| \*\*≥ (\d+(?:\.\d+)?)\*\* \|", meth)
    m_comp = re.search(r"زمن إكمال إجابة 300 توكن \(p50 / p90\) \| ≤ (\d+(?:\.\d+)?)ث / ≤ (\d+(?:\.\d+)?)ث \| ≤ (\d+(?:\.\d+)?)ث / ≤ (\d+(?:\.\d+)?)ث \|", meth)
    m_ttft_row = re.search(r"\| TTFT \(p50 / p90\) \| ≤ (\d+(?:\.\d+)?)ث / ≤ (\d+(?:\.\d+)?)ث \| ≤ (\d+(?:\.\d+)?)ث / ≤ (\d+(?:\.\d+)?)ث \|", meth)
    assert m_floor and m_pace and m_comp and m_ttft_row, "نمط جدول الميزانية تغير في المنهجية v2 — حدّث الاختبار"
    floor = float(m_floor.group(1))
    pace_min, pace_prod = float(m_pace.group(1)), float(m_pace.group(2))
    comp_min_p50, comp_min_p90 = float(m_comp.group(1)), float(m_comp.group(2))
    comp_prod_p50, comp_prod_p90 = float(m_comp.group(3)), float(m_comp.group(4))
    ttft_min_p50, ttft_min_p90 = float(m_ttft_row.group(1)), float(m_ttft_row.group(2))
    ttft_prod_p50, ttft_prod_p90 = float(m_ttft_row.group(3)), float(m_ttft_row.group(4))
    EPS = 1e-9

    def budget_ok(pace, ttft_max, comp_budget):
        """المعادلة الكاملة: زمن الإجابة = TTFT + 300÷وتيرة ≤ الميزانية،
        وما يعادلها: وتيرة ≥ 300÷(الميزانية − أقصى TTFT)."""
        lhs = ttft_max + 300.0 / pace
        req = 300.0 / (comp_budget - ttft_max)
        return lhs <= comp_budget + EPS and pace >= req - EPS, lhs, req

    # ---- U-2: الحد الأدنى المقبول — إعادة اشتقاق المعادلة في p50 وp90 معًا
    ok50, lhs50, req50 = budget_ok(pace_min, ttft_min_p50, comp_min_p50)
    ok90, lhs90, req90 = budget_ok(pace_min, ttft_min_p90, comp_min_p90)
    floor_ok50, floor_lhs50, _ = budget_ok(floor, ttft_min_p50, comp_min_p50)
    check("U-2 اشتقاق الحد الأدنى سليم: زمن الإجابة = TTFT + 300÷وتيرة ≤ الميزانية في p50 وp90 (يُشتق الحد من الزمن المتبقي بعد أقصى TTFT — 300÷(60−3)≈5.26 لا 300÷60) وحد الفرز ≥ وتيرة الدرجة ويحقق المعادلة كذلك",
          ok50 and ok90 and floor >= pace_min - EPS and floor_ok50,
          f"p50: {ttft_min_p50}+300÷{pace_min}={lhs50:.2f}ث > ميزانية {comp_min_p50}ث أو دون المشتق {req50:.2f} · p90: {lhs90:.2f}ث/{comp_min_p90}ث · حد الفرز={floor}")

    # ---- U-3: الهدف الإنتاجي — المعادلة نفسها
    okp50, lhsp50, reqp50 = budget_ok(pace_prod, ttft_prod_p50, comp_prod_p50)
    okp90, lhsp90, reqp90 = budget_ok(pace_prod, ttft_prod_p90, comp_prod_p90)
    check("U-3 اشتقاق الهدف الإنتاجي سليم: وتيرة الإنتاجي تحقق المعادلة كاملة في p50 (300÷(35−1.5)≈8.96) وp90 (300÷(45−3)≈7.14) — أي وتيرة دون المشتق تُرفض",
          okp50 and okp90,
          f"p50: {ttft_prod_p50}+300÷{pace_prod}={lhsp50:.2f}ث > {comp_prod_p50}ث أو دون المشتق {reqp50:.2f} · p90: {lhsp90:.2f}ث/{comp_prod_p90}ث")

    # ---- U-4: tiers strictly ordered (production stricter on every metric)
    m_ttft = re.search(r"\| TTFT \(p50 / p90\) \| ≤ (\d+(?:\.\d+)?)ث / ≤ (\d+(?:\.\d+)?)ث \| ≤ (\d+(?:\.\d+)?)ث / ≤ (\d+(?:\.\d+)?)ث \|", meth)
    m_ttfs = re.search(r"\| \*\*TTFS — أول جملة مفيدة\*\* \(p50 / p90\) \| \*\*≤ (\d+(?:\.\d+)?)ث / ≤ (\d+(?:\.\d+)?)ث\*\* \| \*\*≤ (\d+(?:\.\d+)?)ث / ≤ (\d+(?:\.\d+)?)ث\*\* \|", meth)
    m_ctx = re.search(r"\| تدهور السياق: TTFS عند 10 أدوار \| ≤ (\d+(?:\.\d+)?)ث \| ≤ (\d+(?:\.\d+)?)ث \|", meth)
    m_stab = re.search(r"\| الاستقرار \(20 طلبًا\) \| فشل ≤(\d+)% · p90 داخل الميزانية \| فشل ≤(\d+)% · p90 داخل الميزانية \|", meth)
    assert m_ttft and m_ttfs and m_ctx and m_stab, "نمط جدول الدرجات تغير — حدّث الاختبار"
    ordered = (float(m_ttft.group(3)) < float(m_ttft.group(1)) and float(m_ttft.group(4)) < float(m_ttft.group(2))
               and float(m_ttfs.group(3)) < float(m_ttfs.group(1)) and float(m_ttfs.group(4)) < float(m_ttfs.group(2))
               and pace_prod > pace_min
               and comp_prod_p50 < comp_min_p50 and comp_prod_p90 < comp_min_p90
               and float(m_ctx.group(2)) < float(m_ctx.group(1))
               and int(m_stab.group(2)) < int(m_stab.group(1)))
    check("U-4 الدرجتان مرتبتان قطعيًا (الإنتاجي أصرم في كل مقياس)", ordered)

    # ---- U-5: TTFS-first + think-strip
    ttfs_ok = (float(m_ttfs.group(1)) >= float(m_ttft.group(1)) and float(m_ttfs.group(2)) >= float(m_ttft.group(2))
               and float(m_ttfs.group(3)) >= float(m_ttft.group(3)) and float(m_ttfs.group(4)) >= float(m_ttft.group(4)))
    check("U-5 TTFS مقياس الاستجابة الأول (من المخرَج المنقّى · استبعاد وسوم التفكير قبل العرض إلزامي · TTFS ≥ TTFT في الدرجتين)",
          ttfs_ok and "المخرَج المنقّى" in meth and "استبعاد وسوم التفكير" in meth and "TTFS لا TTFT هو مقياس الاستجابة الأول" in meth)

    # ---- U-6: batch/serving separation law
    check("U-6 قانون فصل الدفعي عن التقديم (استبعاد أحادي الاتجاه حصرًا · لا اشتقاق زمن تقديم من البطاريات · لا اجتياز إلا بـR3)",
          all(t in meth for t in ("للاستبعاد فقط، لا يصلح إثبات قبول أبدًا", "لا يُشتق منها زمن تقديم بأي معامل تحويل",
                                  "سرعة التقديم لا تُثبت إلا بقياس R3", "لا تُعلن اجتياز G-S2/G-S3 من أرقام دفعية أبدًا")))

    # ---- U-7: G-C2 consistency with the screening floor
    m_gc2 = re.search(r"مع ≥ (\d+(?:\.\d+)?) توكن/ث هناك", meth)
    check("U-7 اتساق البوابات: G-C2 تشترط على قناة التقديم نفس حد الفرز (≥5.27 توكن/ث — لا تناقض)",
          m_gc2 is not None and float(m_gc2.group(1)) == floor,
          f"G-C2={m_gc2.group(1) if m_gc2 else '—'} vs حد الفرز={floor}")

    # ---- U-8: corrected statuses in comparison v4 (with v3 preserved)
    cmp4 = read(CMP4)
    no_winner = "فائز" not in cmp4.replace("ليس فائزًا نهائيًا", "").replace("فائزًا", "")
    check("U-8 المقارنة v4 تعكس الحالات المصححة (gemma-4-26B مستبعدة 4.54 < 5.27 · Jais-3-32B مستبعد · gemma-4-12b دون الحد · مرشحان مبدئيان ≤12B · لا ادعاء فائز)",
          "مستبعدة من الترشح النشط بدفعة 20" in cmp4 and "4.54" in cmp4 and "مستبعد من الترشح النشط" in cmp4
          and "دون حد الفرز" in cmp4 and "مرشح مبدئي" in cmp4 and no_winner
          and os.path.exists(os.path.join(ROOT, "docs", "02-models", "model-comparison-v3.md")))

    # ---- U-9: smoke assets isolated (single-turn + multiturn)
    smoke1 = loadj(SMOKE1)
    smokem = loadj(SMOKEM)
    battery_ids = {r["id"] for r in loadj(os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl"))}
    probe_ids = {r["id"] for r in loadj(os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"))}
    s1_ids = {r["id"] for r in smoke1}
    sm_ids = {r["id"] for r in smokem}
    convs = {}
    turns_ok = True
    for r in smokem:
        convs.setdefault(r["conv"], []).append(r)
        # الدور N يحمل تاريخًا ينمو: عدد أزواج التاريخ = N-1 بالضبط (سقالة حتمية للسياق)
        if len(r.get("history", [])) != 2 * (r["turn"] - 1):
            turns_ok = False
    convs_ok = len(convs) == 2 and all(sorted(c["turn"] for c in rows) == list(range(1, 11)) for rows in convs.values())
    check("U-9 أصول الدخان معزولة: أحادي (5 مطالبات) + متعدد الأدوار (2 محادثة × 10 أدوار بتاريخ ينمو دورًا بدور) — speed-smoke-only حصرًا وصفر تداخل معرفات",
          len(smoke1) == 5 and len(smokem) == 20 and len(sm_ids) == 20
          and all(r.get("purpose") == "speed-smoke-only" and r.get("max_tokens") == 256 for r in smoke1 + smokem)
          and not (sm_ids & battery_ids) and not (sm_ids & probe_ids) and not (sm_ids & s1_ids)
          and convs_ok and turns_ok)

    # ---- U-10: R3 protocol completeness
    check("U-10 بروتوكول R3 كامل المتطلبات (p50/p90 · 20 طلبًا · 128/256/512 · سياق 0/5/10 · الإقلاع البارد · القيد الصادق)",
          all(t in meth for t in ("**p50/p90**", "20 طلبًا متتاليًا", "128/256/512", "0 ثم 5 ثم 10 أدوار", "الإقلاع البارد",
                                  "يُوثَّق القيد صراحةً ولا يُدَّعى إثبات سرعة تقديم")))

    # ---- U-11: اتساق التواريخ — قراءة git إلزامية والمطابقة مع الموثق حرفيًا (إصلاح الخلل المؤكد)
    b19 = read(B19)
    b20 = read(B20) if os.path.exists(B20) else ""
    state = read(STATE)
    road = read(ROAD)
    meth1 = read(METH1)
    commit_date, err19 = git_commit_date(ROOT, "b7cd2e8")
    commit20_date, err20 = git_commit_date(ROOT, "73e8d38")
    ok19, why19 = date_verdict(commit_date, err19, DOC_DATE_B19)
    ok20, why20 = date_verdict(commit20_date, err20, DOC_DATE_B20)
    check("U-11 اتساق التواريخ بقراءة git إلزامية: طابع b7cd2e8 يطابق الموثق 2026-12-04T18:20:25Z وطابع 73e8d38 يطابق الموثق 2026-12-04T19:29:35Z (فشل git أو غياب الالتزام أو تاريخ فارغ/غير قابل للتحليل أو اختلافه = فشل الاختبار — لا قيمة افتراضية ولا نجاح بغياب الدليل) والتاريخ 2026-12-04 (UTC) موثق في تقريري الدفعتين ومنهجية v1 وSTATE والخريطة (لا يعود خطأ UTC+8/UTC — تحديث دفعة 21: رأس STATE الحالي هو دفعة 21 بتاريخه الصحيح وتاريخا الدفعتين 19/20 موثقان في السلسلة والخريطة صارت v2.10.0 — تحديث دفعة 22: رأس STATE الحالي هو دفعة 22 (إغلاق مراجعة R1) بتاريخه الصحيح والخريطة صارت v2.12.0 — تحديث دفعة 23: رأس STATE الحالي هو دفعة 23 (قناة R3 — عائق موثق) والخريطة صارت v2.12.0 — تحديث دفعة 24: رأس STATE الحالي هو دفعة 24 (إعادة تقييم استراتيجية اختيار النموذج — ADR-0024: التدريب أولًا والتشغيل مؤجل) والخريطة صارت v2.13.0 — تحديث دفعة 25: رأس STATE الحالي هو دفعة 25 (اعتماد D-5 — ADR-0025: Jais-3-32B أساسًا) والخريطة صارت v2.14.0 — تحديث دفعة 26: رأس STATE الحالي هو دفعة 26 (تشغيل Canary الأول — فشل موثق وتشخيص وإصلاح علّة قالب التفكير وإعادة التشغيل) والخريطة صارت v2.15.0 — تحديث دفعة 27: رأس STATE الحالي هو دفعة 27 (التشغيل المصلح 47544601370 — فشل موثق بسلسلة علل ثلاث وإصلاحها وإعادة التشغيل) والخريطة صارت v2.16.0 — تحديث دفعة 28: رأس STATE الحالي هو دفعة 28 (مراجعة مستقلة للالتزام d3a4f3c وإصلاح Gradient Checkpointing — من الرصد إلى الإثبات المغلق) والخريطة صارت v2.17.0 — تحديث دفعة 29: رأس STATE الحالي هو دفعة 29 (إعادة تشغيل Canary الفعلية بالالتزام ed09fbb — أول تدريب حقيقي في التشغيل 4 ثم عائق ذاكرة الأب وتظليل torch في التشغيل 5 وإصلاح جراحي) والخريطة صارت v2.18.0 — تحديث دفعة 31: رأس STATE الحالي هو دفعة 31 (إصلاح مستقل لأسباب فشل Canary r1 — مسبار GC بتوقيع 5.20.2 وسير أدلة فاشل-مغلق) والخريطة صارت v2.20.0 — تحديث دفعة 32: رأس STATE الحالي هو دفعة 32 (استئناف التدريب الفعلي — فصل عمليات مستقلة وإعدادات §9-8 ونقاط تحقق دورية) والخريطة صارت v2.21.0 — تحديث دفعة 32 ختام: رأس STATE الحالي هو دفعة 32 ختام (الاستلام النهائي والمآل المقيس) بتاريخه الصحيح 2026-12-07 ودفعة 32 (استئناف) محفوظة سطر «سابقًا (1)» والخريطة v2.21.0 باقية — تحديث دفعة 33: رأس STATE الحالي هو دفعة 33 (توثيقية — ADR-0026 بنك المعرفة) ودفعة 32 ختام محفوظة سابقًا — تحديث دفعة 34: رأس STATE الحالي هو دفعة 34 (مراجعة العودة إلى المسار الأساسي) — تحديث دفعة 35: رأس STATE الحالي هو دفعة 35 (تنفيذ المرحلة الأولى — جاهزية v0.2) والخريطة صارت v2.22.0 — تحديث دفعة 36: رأس STATE الحالي هو دفعة 36 (قرارات وتجهيز — حسم D-15/D-17 واعتماد الجلسة العلاجية وإصلاح الفحوص المتقادرة بلا GPU) ودفعة 35 محفوظة سطر «سابقًا (1)» والخريطة صارت v2.23.0 — تحديث دفعة 37: رأس STATE الحالي هو دفعة 37 (تصحيح اتساق مخرجات المراقب C1 مع D-15 الصادر — ثابت وحارس دائم بلا GPU) ودفعة 36 محفوظة سطر «سابقًا (1)» والخريطة v2.23.0 باقية — تحديث دفعة 38: رأس STATE الحالي هو دفعة 38 (تنفيذية — خطوة 12 ديسمبر 2026: الجلسة العلاجية نفّذت واكتملت training_pass=true + قياس Qwen3.8-27B البديل الموثق §9-8 + إيقاف اختبارات Qwen الصغيرة) ودفعة 37 محفوظة سطر «سابقًا (1)» والخريطة صارت v2.24.0 — تحديث دفعة 39: رأس STATE الحالي هو دفعة 39 (تصحيح بروتوكول تقييم Qwen3.8-27B — إصلاح وسم الإغلاق اليتيم + إعادة حساب موحدة للتسعة + مصفوفة v6) ودفعة 38 محفوظة سطر «سابقًا (1)» والخريطة صارت v2.25.0 — تحديث المراجعة التصحيحية المستقلة b39r: رأس STATE لا يزال دفعة 39 مدمجًا به بند b39r السادس (أرقام التفكير لا تُحتسب نجاحًا — rescore-v4 + مصفوفة v7 + T41–T45 ‏48/48) وتاريخ الدفعة صُوّب إلى 2026-12-13 بتوقيت القاهرة وفق ADR-0027 والخريطة صارت v2.25.1 — تحديث دفعة 40: رأس STATE الحالي هو دفعة 40 (بدء المرحلة T3 — فحص الحصة الفعلي: 4.04 متبقية لا تكفي للقياس الكامل فلا تشغيل جزئي، وتجهيز T3 كامل للجاهزية + مقارنة مقترنة محفوظة تحت قواعد b39r) ودفعة 39 محفوظة سطر «سابقًا (1)» والخريطة صارت v2.26.0 — تحديث دفعة 41: رأس STATE الحالي هو دفعة 41 وتكملتها (تصحيح بوابة الحصة وإطلاق T3 الفعلي بالحصة المتاحة: وحدة العمل المفيدة + الأساسية 28/162 بـ1.88 GPU-س + العلاجية اكتملت 162/162+14 بـ1.17 GPU-س والالتزام 5fc4edc) ودفعة 40 محفوظة سطر «سابقًا (1)» — تحديث استكمال دفعة 41 النهائي (2026-12-21): رأس STATE الحالي هو استكمال T3 النهائي (الحصة الحية 30.0 متبقية · استئناف الأساسية من الحالة 29 ببذر d6815f8 · اكتمال 162/162+14/14 · استهلاك 10.37 GPU-س · الالتزام 42c9960 · المقارنة t3-full بقواعد b39r) ودفعة 41 وتكملتها محفوظة سطر «سابقًا (1)» والخريطة صارت v2.28.0 — تحديث دفعة 42 (2026-12-21): رأس STATE الحالي هو دفعة 42 (مراجعة جاهزية التدريب الفعلي: مزيج v0.3 وبوابات القبول والحصة) واستكمال دفعة 41 محفوظ سطر «سابقًا (1)» والخريطة صارت v2.29.0 — تحديث دفعة 43 (2026-12-21): رأس STATE الحالي هو دفعة 43 (إصلاح خلل المراجعة المستقلة في بوابة الحصة الحية: collect_only يتجاوز قراءة الحصة وبوابتها بالكامل + M3C-T28) ودفعة 42 محفوظة سطر «سابقًا (1)» والخريطة صارت v2.29.1 — تحديث دفعة 44 (2026-12-22): رأس STATE الحالي هو دفعة 44 (تشخيص السبب الجذري لرفض محول الجولة 3 — المرجع الجولة 3/التشغيل 50812373188/الالتزام d2bb98b: بوابتا Q1/EVAL-v0-002 وQ2/EVAL-v0-055 + M3C-T29 وM3C-T30) ودفعة 43 محفوظة سطر «سابقًا (1)» والخريطة صارت v2.30.0 — تحديث دفعة 45 (2026-12-22): رأس STATE الحالي هو دفعة 45 (إطلاق الجولة 4 بمعالجة سقك التفكير الفارغ ≤20% — mlib.think_capped_sample + M3C-T31) ودفعة 44 محفوظة سطر «سابقًا (1)» والخريطة صارت v2.31.0 — تحديث دفعة 46 (2026-12-22): رأس STATE الحالي هو دفعة 46 (نتيجة الجولة 4 الفعلية: تدريب مستقر ومحول مرفوض — round_acceptance=false · التفكير ميت 22/22 · لا جولة ثانية) والخريطة صارت v2.32.0 — تحديث دفعة 47 (2026-12-22): رأس STATE الحالي هو دفعة 47 (معالجة أسباب فشل الجولة 4 من الجذور + التأريض بمراجع Alkemos الفعلية — carry_thinking_fields + C7_vram_within_14gb + مزيج v0.4-grounded 973 سجلًا + اختبارات G-T01..T09 — لا تدريب جديد) والخريطة صارت v2.33.0 — تحديث دفعة 48 (2026-12-22): رأس STATE الحالي هو دفعة 48 (المراجعة التصحيحية المستقلة لدفعة 47 ورأسها 981c75c — ثغرة enforcement بالفصل الصارم مُصلحة بحقل expected داخل protected_texts + الاختبار الدائم M3C-T34 + تصحيح شكلي بالمولّد وMANIFEST + بوابة C7 مؤكدة داخل مسار الاعتماد + لا تدريب جديد: الجولة الخامسة بv0.4-grounded جاهزة بقرار المالك حصرًا) والخريطة صارت v2.34.0) — تحديث دفعة 49 (2026-12-22): رأس STATE الحالي هو دفعة 49 (الجولة الخامسة: تفعيل مزيج v0.4-grounded في إعداد النواة وإطلاق سير التدريب اليدوي بعد تقوية M3C-T34 لتغطية الأجوبة المرجعية الـ162 كاملة ومراجعة البوابات بلا خفض معيار وتحقق سلوكي من رفض C7 لتجاوز سقف VRAM ‏14GB) والخريطة صارت v2.35.0) — تحديث دفعة 50 (2026-12-22): رأس STATE الحالي هو دفعة 50 (نتيجة الجولة الخامسة الفعلية المقيسة: الجولة مرفوضة round_acceptance=false — training_pass=false بعمود C7 بذروة GPU1 ‏14.4834GB > سقف 14.0 وبوابة الجودة فاشلة بأربعة أبواب Q1/Q2/Q4/Q5 — مع إثبات عودة التفكير 20/20→0/20 إغلاقًا فوريًا والتأريض num_score ‏0.4212→0.5667 والحصة 20.0→27.07/30) والخريطة صارت v2.36.0 — تحديث دفعة 51 (2026-12-23): رأس STATE الحالي هو دفعة 51 مكتملة (علاج جذور فشل الجولة 5 وإصلاحات مقيسة + تجارب B51 محدودة · 2.37 GPU-س · المتبقي 0.56 · الجولة السادسة مجهزة غير مطلقة) والخريطة صارت v2.37.0 — تحديث دفعة 52 (2026-12-23): رأس STATE الحالي هو دفعة 52 (المراجعة التصحيحية المستقلة للدفعة 51 — بوابة قرائية لgate_only وإصلاح اختباري الرأس وتحقيق التأريض وإغلاق تنوين جدا — بلا تدريب وبلا استهلاك GPU) ودفعة 51 محفوظة سطر «سابقًا (1)» والخريطة صارت v2.38.0 — تحديث دفعة 53 (2026-12-23): رأس STATE الحالي هو دفعة 53 (المراجعة التصحيحية المستقلة الثانية للدفعة 52 — رفض صريح لاجتماع gate_only وcollect_only قبل أي تفاعل مع Kaggle بثلاث طبقات + نفي النشاط يفشل آمن + اكتمال التحقق) ودفعة 52 محفوظة سطر «سابقًا (1)» والخريطة صارت v2.39.0)",
          ok19 and ok20
          and "> التاريخ: 2026-12-04 (UTC" in b19 and "> التاريخ: 2026-12-05" not in b19
          and "> التاريخ: 2026-12-04 (UTC" in b20
          and DOC_DATE_B19 in b19 and DOC_DATE_B19 in b20 and DOC_DATE_B20 in b20
          and "2026-12-04 UTC" in meth1.split("\n")[4]
          and "**دفعة 53" in state.split("\n")[0] and "المراجعة التصحيحية المستقلة الثانية للدفعة 52" in state.split("\n")[0] and "G-T11" in state.split("\n")[0] and "IG-T20" in state.split("\n")[0] and "0.56" in state.split("\n")[0] and "التجديد 2026-12-26" in state.split("\n")[0] and "**دفعة 52" in state.split("\n")[1] and "المراجعة التصحيحية المستقلة للدفعة 51" in state.split("\n")[1] and "B51-T10" in state.split("\n")[1] and "IG-T19" in state.split("\n")[1] and "0.56" in state.split("\n")[1] and "التجديد 2026-12-26" in state.split("\n")[1] and "**دفعة 51" in state.split("\n")[2] and "مكتملة" in state.split("\n")[2] and "الجولة السادسة مجهزة غير مطلقة" in state.split("\n")[2] and "expandable_segments" in state.split("\n")[2] and "2.37 GPU-س" in state.split("\n")[2] and "**دفعة 50" in state.split("\n")[3] and "نتيجة الجولة الخامسة الفعلية" in state.split("\n")[3] and "round_acceptance=false" in state.split("\n")[3] and "14.4834" in state.split("\n")[3] and "27.07" in state.split("\n")[3] and "**دفعة 49" in state.split("\n")[4] and "الجولة الخامسة" in state.split("\n")[4] and "v0.4-grounded" in state.split("\n")[4] and "162/162" in state.split("\n")[4] and "adapter-r8-v5" in state.split("\n")[4] and "**دفعة 48" in state.split("\n")[5] and "المراجعة التصحيحية المستقلة" in state.split("\n")[5] and "M3C-T34" in state.split("\n")[5] and "لا تدريب جديد" in state.split("\n")[5] and "معالجة أسباب فشل الجولة 4" in state.split("\n")[6] and "carry_thinking_fields" in state.split("\n")[6] and "v0.4-grounded" in state.split("\n")[6] and "نتيجة الجولة 4 الفعلية" in state.split("\n")[7] and "round_acceptance=false" in state.split("\n")[7] and "سقف التفكير الفارغ" in state.split("\n")[8] and "M3C-T31" in state.split("\n")[8] and "تشخيص السبب الجذري لرفض محول الجولة 3" in state.split("\n")[9] and "50812373188" in state.split("\n")[9] and "M3C-T30" in state.split("\n")[9] and "إصلاح خلل المراجعة المستقلة" in state.split("\n")[10] and "مراجعة جاهزية التدريب الفعلي" in state.split("\n")[11] and "الاستكمال النهائي لT3" in state.split("\n")[12] and "تصحيح بوابة الحصة" in state.split("\n")[13] and "بدء المرحلة T3" in state.split("\n")[14] and "دفعة 39" in state.split("\n")[15]
          and any(("**دفعة 19" in ln and "2026-12-04" in ln) for ln in state.split("\n")[:38])
          and "v2.39.0" in road and "دفعة 53" in road and "المراجعة التصحيحية المستقلة الثانية للدفعة 52" in road and "v2.38.0" in road and "دفعة 52" in road and "المراجعة التصحيحية المستقلة للدفعة 51" in road and "v2.37.0" in road and "دفعة 51" in road and "إصلاحات مثبتة بالقياس" in road and "v2.36.0" in road and "دفعة 50" in road and "نتيجة الجولة الخامسة الفعلية" in road and "v2.35.0" in road and "دفعة 49" in road and "الجولة الخامسة" in road and "v2.34.0" in road and "دفعة 48" in road and "M3C-T34" in road and "v2.33.0" in road and "دفعة 47" in road and "carry_thinking_fields" in road and "v2.32.0" in road and "دفعة 46" in road and "50895095474" in road and "round_acceptance=false" in road and "v2.31.0" in road and "دفعة 45" in road and "M3C-T31" in road and "v2.30.0" in road and "v2.29.1" in road and "v2.29.0" in road and "دفعة 44" in road and "دفعة 43" in road and "2026-12-22" in road and "2026-12-04" in road and "2026-12-21" in road and "2026-12-14" in road and "2026-12-13" in road
          and "دفعة 42" in road and "دفعة 41" in road and "دفعة 40" in road and "دفعة 39" in road and "دفعة 38" in road and "دفعة 36" in road and "دفعة 35" in road and "دفعة 32" in road and "دفعة 31" in road and "دفعة 29" in road and "دفعة 28" in road and "دفعة 27" in road and "دفعة 26" in road and "دفعة 25" in road and "دفعة 24" in road and "دفعة 21" in road and "دفعة 19" in road,
          f"b7cd2e8: {why19 or commit_date} · 73e8d38: {why20 or commit20_date}")
    # الاختبارات السلبية (ن-1..ن-5) — تُفشل المجموعة إن سلك أي مسار غياب دليل كنجاح
    negative_u11()

    # ---- U-12: matrix v4 derived columns match raw recomputation
    mx4 = json.load(open(MX4, encoding="utf-8"))
    mx4md = read(MX4MD)
    ok12 = (os.path.exists(MX4) and os.path.exists(os.path.join(RES, "compare", "m2-dimension-matrix-v3.json"))
            and os.path.exists(os.path.join(RES, "compare", "m2-dimension-matrix-v2.json"))
            and os.path.exists(os.path.join(RES, "compare", "m2-dimension-matrix-v1.json"))
            and "وسيط الإجابة (توكن) [مقيس]" in mx4md and "زمن إجابة 300 توكن (ث) [مشتق دفعي]" in mx4md)
    for tag in ("Jais-3-32B-Q4_K_M", "gemma-4-26B-A4B-it-Q4_K_M", "gemma-4-12b-it-Q4_K_M", "Qwen3.5-9B-Q4_K_M"):
        path = os.path.join(RES, f"m2-battery-sample-36-{tag}.jsonl")
        if not os.path.exists(path):
            path = os.path.join(RES, "rescore", f"m2-rescored-battery-{tag}.jsonl")
        rows = loadj(path)
        tps = round(sum(r["completion_tokens"] for r in rows) / sum(r["dur_s"] for r in rows), 2)
        cts = sorted(r["completion_tokens"] for r in rows)
        med = cts[len(cts) // 2]
        t300 = round(300 / tps, 1)
        sp = mx4["battery"][tag]["speed_ops"]
        ok12 = ok12 and sp["gen_tok_s"] == tps and sp["median_completion_tokens"] == med and sp["t300_s_at_measured_pace"] == t300
    check("U-12 المصفوفة v4: العمودان الجديدان موجودان وقيمهما (وسيط الإجابة + زمن 300 توكن) مطابقة لإعادة الاحتساب من الخام · v1/v2/v3 محفوظة", ok12)

    # ---- U-13: answer-length budget + measured verbosity disclosed
    check("U-13 ميزانية طول الإجابة موثقة بأصل مقيس (حواري ≤200–300 · خطط ≤400 · إفصاح الإسهاب: وسيط 517 و964)",
          "≤ 200–300 توكنًا" in meth and "≤ 400" in meth and "517" in meth and "964" in meth)

    # ---- U-14: batch-20 report covers required sections
    check("U-14 تقرير دفعة 20 موجود ويغطي الأقسام المطلوبة (المشكلات · الأدلة · التعديلات · الاختبارات · ما بقي غير مثبت · القرار المطلوب) + تصحيحه المؤرخ §7 (الاشتقاق الحسابي + العتبة المصححة + أدلة الفحوص + تمييز R1/R3)",
          all(t in b20 for t in ("## 1. المشكلات المكتشفة", "## 2. الأدلة", "## 3. التعديلات المنفذة",
                                 "## 4. الاختبارات", "## 5. ما بقي غير مثبت", "## 6. القرار المطلوب من المالك",
                                 "## 7. تصحيح مؤرخ"))
          and "5.27" in b20 and "63ث" in b20)

    # ---- U-15: temporary-runner vs live-serving distinction (R1 smoke ≠ serving proof)
    check("U-15 تمييز R1 عن R3: عدّاء GHA CPU مكان قياس مؤقت لا بيئة تقديم (أرقامه للفرز والاستبعاد أحادي الاتجاه والمقارنة النسبية حصرًا ونجاح الدخان عليه ليس إثباتًا لسرعة تقديم) — وR3 على بيئة تقديم حية هو الإثبات الوحيد",
          all(t in meth for t in ("كمكان قياس مؤقت لا كبيئة تقديم",
                                  "نجاح الدخان عليه ليس إثباتًا لسرعة تقديم إنتاجية",
                                  "التمييز الملزم (تصحيح المراجعة)",
                                  "وهو وحده يثبت زمن استجابة المستخدم"))
          and "اعتبار نجاح أي اختبار على عدّاء CPU مؤقت" in meth)

    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    if FAIL:
        for f in FAIL:
            print("  FAIL:", f)
        sys.exit(1)


if __name__ == "__main__":
    main()
