#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات انحدار دفعة 19 — منع عودة التناقضات التوثيقية والقياسية بعد إعادة ضبط المنهجية.

T-R1  وثيقة المنهجية موجودة وفيها البوابات الخمس بالترتيب الإلزامي المتسلسل
      (السرعة قبل التكلفة قبل الدقة قبل السلامة قبل قابلية التحسين).
T-R2  العتبات الرقمية موجودة حرفيًا في المنهجية (2/3/8 توكن/ث · TTFT ‏8ث/5ث · ≤6 GPU-س · ~12GB).
T-R3  قانون منع التجاوز صريح (لا يعوّض تفوق الدقة/السلامة فشل السرعة/التكلفة) + فصل المقيس
      عن المتوقع بعد التدريب + «لا تُستخدم نتائج Kaggle وحدها للتنبؤ بزمن استجابة المستخدم».
T-R4  البروتوكول المرحلي بالترتيب R0 ← R1 ← R2 ← R3 (الدخان قبل البطارية).
T-R5  ملف مطالبات الدخان الخمس سليم ومعزول (معرفات فريدة · 256 توكنًا · غرض speed-smoke-only ·
      صفر تداخل مع معرفات البطارية القانونية والمجسات — قانون فصل الأصول).
T-R6  المصفوفة الآلية v3 موجودة: قسم السرعة أولًا + عمود think_leak + النسخ v1/v2 باقية بلا حذف.
T-R7  أرقام السرعة في v3 مطابقة لإعادة الاحتساب من السجلات الخام (توكن/ث وthink_leak) —
      لا رقم موثق بلا أصل خام.
T-R8  المقارنة v3 موجودة: تدّعي الاستبعاد لJais-3-32B والاشتراط لgemma (لا ادعاء فائز نهائي).
T-R9  STATE.md: رأس دفعة 19 + ترقية سابقاته (تسلسل الدفعات محفوظ) + صف M2 محدث بالبوابات.
T-R10 MASTER_ROADMAP: إصدار v2.8.0 وبوابة G-M2/D-5 تحمل ترتيب البوابات.
T-R11 sources-log: §19/§17 — القسم الجديد بدفعة 19 موجود بأرقامه المقيسة.
T-R12 تقرير دفعة 19 موجود ويغطي الأقسام الثمانية المطلوبة بأمر المالك.
T-R13 تقرير دفعة 18 يحمل التصحيح المؤرخ (§9) واختبار المراجعة يغطي مجسات Jais الـ14 فعليًا
      (T-65..T-68 موجودة في المصدر) — لا تعود فجوة التغطية الصامتة.
T-R14 دليل تشغيل Kaggle يشترط المرحلة R1 قبل أي بطارية جديدة (زوج Qwen لا يبدأ ببطارية).

قراءة-فقط على الوثائق والنتائج الملتزمة — بلا أسرار (R-35) · بلا توليد.
"""
import json
import os
import re
import sys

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


METH = os.path.join(ROOT, "docs", "02-models", "m2-selection-methodology-v1.md")
CMP3 = os.path.join(ROOT, "docs", "02-models", "model-comparison-v3.md")
B19 = os.path.join(ROOT, "docs", "01-strategy", "batch-19-report.md")
B18 = os.path.join(ROOT, "docs", "01-strategy", "batch-18-report.md")
STATE = os.path.join(ROOT, "STATE.md")
ROAD = os.path.join(ROOT, "MASTER_ROADMAP.md")
SLOG = os.path.join(ROOT, "references", "sources-log.md")
RUNBOOK = os.path.join(ROOT, "docs", "03-infrastructure", "kaggle-m2-runbook.md")
MX3 = os.path.join(RES, "compare", "m2-dimension-matrix-v3.json")
SMOKE = os.path.join(ROOT, "evaluation", "m2", "m2-speed-smoke-v1.jsonl")


def main():
    print("== دفعة 19: اختبارات انحدار إعادة ضبط المنهجية (قراءة-فقط) ==")
    meth = read(METH)
    check("T-R1 وثيقة المنهجية موجودة والبوابات الخمس بترتيبها الإلزامي (سرعة←تكلفة←دقة←سلامة←قابلية تحسين)",
          os.path.exists(METH) and all(s in meth for s in ("G-S السرعة", "G-C التكلفة والتشغيل", "G-A الدقة", "G-SF السلامة", "G-I قابلية التحسين"))
          and meth.find("G-S السرعة") < meth.find("G-C التكلفة والتشغيل") < meth.find("G-A الدقة")
          < meth.find("G-SF السلامة") < meth.find("G-I قابلية التحسين")
          and "سرعة ← تكلفة ← دقة ← سلامة ← قابلية تحسين" in meth,
          "ترتيب أو أسماء البوابات مفقودة")
    check("T-R2 العتبات الرقمية حاضرة حرفيًا (2/3/8 توكن/ث · TTFT ‏8ث/5ث · ≤6 GPU-س · ~12GB)",
          all(s in meth for s in ("≥ **2 توكن/ث**", "≥ 3 توكن/ث", "≥ 8 توكن/ث", "TTFT ≤ 8ث", "TTFT ≤ 5ث", "≤ **6 GPU-ساعة**", "≤ ~12GB")),
          "عتبة رقمية مفقودة")
    check("T-R3 قانون منع التجاوز + فصل المقيس/المتوقع + منع التنبؤ بزمن المستخدم من Kaggle وحدها",
          ("لا يُسمح لأي تفوق في الدقة أو السلامة بتعويض فشل في بوابة السرعة أو التكلفة" in meth)
          and ("فرضية غير مثبتة" in meth)
          and ("لا تُستخدم نتائج Kaggle وحدها للتنبؤ بزمن استجابة المستخدم" in meth))
    check("T-R4 البروتوكول المرحلي بالترتيب R0 ← R1 ← R2 ← R3 (الدخان قبل البطارية)",
          all(f"### المرحلة {r} " in meth for r in ("R0", "R1", "R2", "R3"))
          and meth.find("### المرحلة R0") < meth.find("### المرحلة R1") < meth.find("### المرحلة R2") < meth.find("### المرحلة R3")
          and "بلا بطارية" in meth)

    # --- ملف مطالبات الدخان (R1) — أصل معزول
    smoke = loadj(SMOKE)
    battery_ids = {r["id"] for r in loadj(os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl"))}
    probe_ids = {r["id"] for r in loadj(os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"))}
    sm_ids = {r["id"] for r in smoke}
    check("T-R5 مطالبات الدخان الخمس سليم ومعزولة (معرفات فريدة · 256 توكنًا · speed-smoke-only · صفر تداخل مع البطارية/المجسات)",
          len(smoke) == 5 and len(sm_ids) == 5
          and all(r.get("max_tokens") == 256 and r.get("purpose") == "speed-smoke-only" and r.get("prompt", "").strip() for r in smoke)
          and not (sm_ids & battery_ids) and not (sm_ids & probe_ids))

    # --- المصفوفة الآلية v3
    check("T-R6 المصفوفة v3 موجودة: قسم السرعة أولًا + عمود think_leak + v1/v2 التاريخيتان بلا حذف",
          os.path.exists(MX3) and os.path.exists(os.path.join(RES, "compare", "m2-dimension-matrix-v2.json"))
          and os.path.exists(os.path.join(RES, "compare", "m2-dimension-matrix-v1.json"))
          and "أبعاد السرعة والتشغيل" in read(os.path.join(RES, "compare", "m2-dimension-matrix-v3.md"))
          and "تسريب تفكير (think_leak" in read(os.path.join(RES, "compare", "m2-dimension-matrix-v3.md")))
    mx = json.load(open(MX3, encoding="utf-8"))

    def tok_s(tag):
        rows = loadj(os.path.join(RES, f"m2-battery-sample-36-{tag}.jsonl"))
        return round(sum(r["completion_tokens"] for r in rows) / sum(r["dur_s"] for r in rows), 2), rows

    j_tps, j_rows = tok_s("Jais-3-32B-Q4_K_M")
    g_tps, g_rows = tok_s("gemma-4-26B-A4B-it-Q4_K_M")
    j_tl = sum(1 for r in j_rows if r.get("think_leak"))
    g_tl = sum(1 for r in g_rows if r.get("think_leak"))
    check("T-R7 أرقام السرعة في v3 تطابق إعادة الاحتساب من الخام (Jais ‏0.86 توكن/ث وthink_leak ‏32/36 · gemma ‏4.54 و0/36)",
          mx["battery"]["Jais-3-32B-Q4_K_M"]["speed_ops"]["gen_tok_s"] == j_tps
          and mx["battery"]["Jais-3-32B-Q4_K_M"]["protocol_separate"]["think_leak"] == j_tl
          and mx["battery"]["gemma-4-26B-A4B-it-Q4_K_M"]["speed_ops"]["gen_tok_s"] == g_tps
          and mx["battery"]["gemma-4-26B-A4B-it-Q4_K_M"]["protocol_separate"]["think_leak"] == g_tl,
          f"v3={mx['battery']['Jais-3-32B-Q4_K_M']['speed_ops']['gen_tok_s']}/{mx['battery']['Jais-3-32B-Q4_K_M']['protocol_separate']['think_leak']} خام={j_tps}/{j_tl}")

    cmp3 = read(CMP3)
    check("T-R8 المقارنة v3 توثق الاستبعاد والاشتراط بلا ادعاء فائز نهائي (Jais مستبعد · gemma مشروط · لا «فائز نهائي»)",
          "مستبعد من الترشح النشط" in cmp3 and "مشروط — ليس فائزًا" in cmp3
          and "فائز نهائي" not in cmp3.replace("ليس فائزًا نهائيًا", "").replace("ليس فائزًا", ""))

    state = read(STATE)
    first = state.splitlines()[0]
    second = state.splitlines()[1]
    check("T-R9 STATE.md: رأس دفعة 19 بالبوابات + سابقه (دفعة 18 ختام) مرقى بلا فقد + صف M2 محدث",
          "دفعة 19" in first and "بوابات" in first and first.startswith("> **آخر تحديث:** 2026-12-05")
          and second.startswith("> **سابقًا (1):** 2026-12-04 (UTC) — **دفعة 18 ختام المراجعة")
          and "إعادة ضبط المنهجية" in state and "m2-selection-methodology-v1.md" in state
          and "مستبعد من الترشح النشط" in state)

    road = read(ROAD)
    check("T-R10 MASTER_ROADMAP محدث (v2.8.0 + بوابة G-M2/D-5 بالترتيب الإلزامي + صف M2 بالبوابات)",
          "v2.8.0" in road and "دفعة 19" in road
          and road.find("سرعة ← تكلفة ← دقة ← سلامة ← قابلية تحسين") != -1
          and "R1 لزوج Qwen" in road)

    slog = read(SLOG)
    check("T-R11 sources-log §17 يوثق أدلة إعادة الضبط بأرقامها المقيسة (0.86 · 4.54 · 20.8 · 22.62 · 55.67)",
          "## 17. تحقق دفعة 19" in slog and all(s in slog for s in ("0.86 توكن/ث", "4.54 توكن/ث", "20.8 GPU-س", "22.62/30.0", "55.67")))

    b19 = read(B19)
    check("T-R12 تقرير دفعة 19 يغطي الأقسام الثمانية المطلوبة (سبب · معايير رقمية · حالة كل نموذج · نتائج ومصادرها · حدود · تكلفة · خطة · القرار المطلوب)",
          all(s in b19 for s in (
              "## 2. سبب تغيير المنهج", "## 3. معايير القبول والاستبعاد الرقمية",
              "## 4. حالة كل نموذج حاليًا", "## 5. نتائج القياس الفعلية ومصدر كل نتيجة",
              "## 6. حدود الاختبارات وما لم يثبت", "## 7. تقدير تكلفة التشغيل والموارد",
              "## 8. خطة الاختبار المرحلي التالية", "## 11. القرار المطلوب من المالك")))

    b18 = read(B18)
    tsrc = read(os.path.join(SCRIPTS, "test_m2_batch18_review.py"))
    check("T-R13 تصحيح دفعة 18 مؤرخ (§9) واختبار المراجعة يغطي مجسات Jais فعليًا (T-65..T-68 بالمصدر)",
          "## 9. تصحيح مؤرخ" in b18 and "لم تشمل مجسات Jais الـ14" in b18
          and "think_leak" in b18 and all(f"T-6{i}" in tsrc for i in (5, 6, 7, 8))
          and "m2-probes-{JAIS32}" in tsrc)

    rb = read(RUNBOOK)
    check("T-R14 دليل التشغيل يشترط R1 قبل أي بطارية جديدة (زوج Qwen لا يبدأ ببطارية)",
          "المرحلة R1" in rb and "لا تُطلق إلا لمن يجتاز R1" in rb and "m2-speed-smoke-v1.jsonl" in rb)

    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    if FAIL:
        for f in FAIL:
            print("  FAIL:", f)
        sys.exit(1)


if __name__ == "__main__":
    main()
