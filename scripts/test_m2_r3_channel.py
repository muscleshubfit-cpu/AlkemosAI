#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات دفعة 23 — قناة R3: توثيق العائق بصدق ومنع اختلاق النتائج (المنهجية v2.1 §4-R3).

القانون الحاكم (المنهجية §4-R3 نصًا): «إن تعذر توفير بيئة تقديم مجانية مماثلة للإنتاج،
يُوثَّق القيد صراحةً ولا يُدَّعى إثبات سرعة تقديم ولا تجربة» — وأمر المالك: «إذا لم تتوفر
بيئة مطابقة، وثّق ذلك بوضوح ولا تستبدلها ببيئة مختلفة وتدّعي مطابقة النتائج».

R3C-T01 صفر أدلة R3 مختلقة: لا ملفات r3-* تحت evaluation/results/m2/ — نتائج R3 لا
       تظهر إلا بتنفيذ R3 فعليًا (يُحدَّث هذا الفحص عند التنفيذ الفعلي ليطالب بالأدلة
       بدل غيابها — نفس نمط التصميم ثنائي الحالة المعتمد بدفعة 18).
       (تحديث دفعة 24 — ADR-0024: مسار R3 مجمّد استراتيجيًا — التقديم للمستخدمين
       مؤجل حتى ميزانية بنية GPU (باب D-13) — فبقاء صفر أدلة r3-* هو الوضع الصحيح
       الدائم حتى قرار إطلاق جديد، وهذا الفحص يحمي التجميد من الاختراق بنتائج مختلقة).
R3C-T02 تقرير قناة R3 موجود ويحمل العائق والحكم المفتوح بصدق (تعذّر توفير بيئة مطابقة ·
       غير مثبت بعد · لا بديل مدّعى) + وقائع البيئة الموثقة (HF CPU Basic 2vCPU/16GB ·
       إنشاء Compute Space خلف خطة مدفوعة · Codespaces 8GB عدم مطابقة).
R3C-T03 لا ادعاء اجتياز G-S2/G-S3 لأي مرشح في المقارنة v4 أو تقرير R3 (الفرز ≠ التقديم).
R3C-T04 المنهجية تحمل قانون القيد الصادق حرفيًا (§4-R3) وتحديث المؤرخ لسيناريو HF §7.
R3C-T05 STATE والخريطة يوثقان دفعة 23 (العائق) والإصدار v2.12.0.
R3C-T06 التحقق الحي للنموذج موثق في التقرير ويطابق بايتات ملف أدلة R1 الخام
       (5,680,522,464 — الإصدار والترخيص اللذان تحققا في R1 دون تغيير).
R3C-T07 سجل المصادر §22 يوثق مصادر البحث المؤرخة (HF · Codespaces · جدول المشهد المجاني).
R3C-T08 لا أسرار في التقرير ولا الاختبار (R-35).

قراءة-فقط — بلا شبكة · بلا نموذج · بلا أسرار.
"""
import glob
import os
import re
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
R3_REPORT = os.path.join(ROOT, "docs", "01-strategy", "batch-23-r3-environment-report.md")
CMP4 = os.path.join(ROOT, "docs", "02-models", "model-comparison-v4.md")
METH = os.path.join(ROOT, "docs", "02-models", "m2-selection-methodology-v2.md")
STATE = os.path.join(ROOT, "STATE.md")
ROAD = os.path.join(ROOT, "MASTER_ROADMAP.md")
SLOG = os.path.join(ROOT, "references", "sources-log.md")
EV_Q = os.path.join(ROOT, "evaluation", "results", "m2", "r1-speed-smoke-Qwen3.5-9B-Q4_K_M.json")
R3_EVIDENCE_GLOB = os.path.join(ROOT, "evaluation", "results", "m2", "r3*")
TEST = os.path.join(SCRIPTS, "test_m2_r3_channel.py")

import json  # noqa: E402

PASS, FAIL = [], []


def check(name, ok):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def t01_no_fabricated_r3_evidence():
    files = sorted(glob.glob(R3_EVIDENCE_GLOB))
    check(f"R3C-T01 صفر أدلة R3 مختلقة (لا ملفات r3-* قبل التنفيذ الفعلي — العائق موثق لا نتائج ملفقة): وجد {len(files)}",
          not files and os.path.exists(R3_REPORT))


def t02_report_documents_blocker_honestly():
    if not os.path.exists(R3_REPORT):
        check("R3C-T02 تقرير قناة R3 موجود ويوثق العائق بصدق", False)
        return
    r = read(R3_REPORT)
    ok = all(s in r for s in (
        "تعذّر توفير بيئة مطابقة",            # العائق بصيصه المباشر
        "غير مثبت",                             # الحكم الصريح المفتوح — لا ادعاء صلاحية ولا فشل
        "خطة مدفوعة",                           # وقائع بيئة HF الموثقة (تغيير يوليو 2026)
        "2 vCPU · 16 GB",                       # مواصفات القناة الوحيدة المطابقة
        "8 GB",                                 # Codespaces: عدم مطابقة المواصفات
        "بيئة مختلفة",                          # الالتزام بعدم الاستبدال (الصياغة الحرفية لأمر المالك)
        "لم يُقس",                              # قائمة ما لم يقس — حدود صادقة
        "الإقلاع البارد",                       # بنود R3 التي بقيت معلقة
    ))
    check("R3C-T02 تقرير قناة R3 (دفعة 23) يحمل العائق والحكم المفتوح ووقائع البيئة بصدق — بلا رقم مختلق", bool(ok))


def t03_no_gs2_gs3_claims():
    cmp4 = read(CMP4) if os.path.exists(CMP4) else ""
    r3 = read(R3_REPORT) if os.path.exists(R3_REPORT) else ""
    phrases = ("اجتاز G-S2", "اجتاز G-S3", "اجتياز G-S2", "اجتياز G-S3")

    def unclaimed(text):
        for m in re.finditer("|".join(phrases), text):
            before = text[max(0, m.start() - 40):m.start()]
            if "لا" not in before and "بلا" not in before:  # سياق منفي مقبول؛ أي ظهور مثبت = ادعاء
                return False
        return True

    ok = unclaimed(cmp4) and unclaimed(r3) and ("ينتظر R3" in cmp4 or "ينتقل إلى R3" in cmp4 or "ينتظر R3" in r3)
    check("R3C-T03 لا ادعاء اجتياز G-S2/G-S3 في المقارنة أو تقرير R3 (كل ذكر في سياق نفي) — Qwen يبقى ينتظر R3 (الفرز ≠ التقديم)", bool(ok))


def t04_methodology_honest_constraint_law():
    m = read(METH)
    ok = ("يُوثَّق القيد صراحةً ولا يُدَّعى إثبات سرعة تقديم ولا تجربة" in m  # قانون §4-R3 حرفيًا
          and "PRO" in m  # تحديث مؤرخ لسيناريو HF §7 (دفعة 23)
          )
    check("R3C-T04 المنهجية تحمل قانون القيد الصادق حرفيًا (§4-R3) والتحديث المؤرخ لسيناريو HF (دفعة 23)", bool(ok))


def t05_state_and_roadmap_document_batch23():
    st = read(STATE)
    rd = read(ROAD)
    first = st.splitlines()[0] if st else ""
    second = st.splitlines()[1] if st else ""
    # (دفعة 53 — 2026-12-23 — تحديث التوقعات حسب عرف المستودع دون خفض
    # المعايير — الإزاحة موضعًا واحدًا لخلّ خط الرأس الجديد) الرأس الحالي
    # دفعة 53 (المراجعة التصحيحية المستقلة الثانية للدفعة 52) ودفعة 52
    # (المراجعة الأولى) ثانيًا ثم دفعة 51 (مكتملة) ثالثًا ثم دفعة 50
    # (نتيجة الجولة الخامسة: الجولة مرفوضة) رابعًا ثم دفعة 49 (الجولة
    # الخامسة) خامسًا ثم دفعة 48 (المراجعة التصحيحية) سادسًا ثم دفعة 47
    # (معالجة جذور الجولة 4 + التأريض) سابعًا ثم دفعة 46 (نتيجة الجولة 4)
    # ثامنًا ثم دفعة 45 (سقك التفكير) تاسعًا ثم دفعة 44 (تشخيص رفض الجولة
    # 3) عاشرًا ثم دفعة 43 و42 واستكمال T3 والسلسلة كاملة بعدها.
    third = st.splitlines()[3] if st else ""
    fourth = st.splitlines()[4] if st else ""
    ok = ("**دفعة 53" in st.splitlines()[0] and "المراجعة التصحيحية المستقلة الثانية للدفعة 52" in st.splitlines()[0] and st.splitlines()[0].startswith("> **آخر تحديث:** 2026-12-23") and "121231b" in st.splitlines()[0] and "gate_only" in st.splitlines()[0] and "collect_only" in st.splitlines()[0] and "G-T11" in st.splitlines()[0] and "B51-T11" in st.splitlines()[0] and "IG-T20" in st.splitlines()[0] and "IG-T22" in st.splitlines()[0] and "0.56" in st.splitlines()[0] and "التجديد 2026-12-26" in st.splitlines()[0] and "**دفعة 52" in st.splitlines()[1] and "المراجعة التصحيحية المستقلة للدفعة 51" in st.splitlines()[1] and st.splitlines()[1].startswith("> **سابقًا (1):** 2026-12-23") and "gate_only" in st.splitlines()[1] and "B51-T10" in st.splitlines()[1] and "IG-T19" in st.splitlines()[1] and "0.56" in st.splitlines()[1] and "التجديد 2026-12-26" in st.splitlines()[1] and "**دفعة 51" in st.splitlines()[2] and "مكتملة" in st.splitlines()[2] and "m3_inference_grounding" in st.splitlines()[2] and "expandable_segments" in st.splitlines()[2] and "2.37 GPU-س" in st.splitlines()[2] and "0.56" in st.splitlines()[2] and "الجولة السادسة مجهزة غير مطلقة" in st.splitlines()[2] and "دفعة 50" in third and "نتيجة الجولة الخامسة الفعلية" in third and "2026-12-22" in third and "51072748506" in third and "729ebf7" in third and "round_acceptance=false" in third and "C7_vram_within_14gb" in third and "14.4834" in third and "مرفوض" in third
          and "دفعة 49" in fourth and "الجولة الخامسة" in fourth and "2026-12-22" in fourth and "5da8865" in fourth and "v0.4-grounded" in fourth and "M3C-T34" in fourth and "162/162" in fourth and "workflow_dispatch" in fourth
          and "دفعة 48" in st.splitlines()[5] and "المراجعة التصحيحية المستقلة" in st.splitlines()[5] and "2026-12-22" in st.splitlines()[5] and "981c75c" in st.splitlines()[5] and "M3C-T34" in st.splitlines()[5] and "لا تبدأ تدريبًا جديدًا" in st.splitlines()[5]
          and "دفعة 47" in st.splitlines()[6] and "معالجة أسباب فشل الجولة 4" in st.splitlines()[6] and "2026-12-22" in st.splitlines()[6] and "carry_thinking_fields" in st.splitlines()[6] and "v0.4-grounded" in st.splitlines()[6] and "973" in st.splitlines()[6] and "لا تبدأ تدريبًا جديدًا" in st.splitlines()[6]
          and "دفعة 46" in st.splitlines()[7] and "نتيجة الجولة 4 الفعلية" in st.splitlines()[7] and "2026-12-22" in st.splitlines()[7] and "50895095474" in st.splitlines()[7] and "round_acceptance=false" in st.splitlines()[7] and "لا جولة تدريب ثانية" in st.splitlines()[7]
          and "دفعة 45" in st.splitlines()[8] and "سقف التفكير الفارغ" in st.splitlines()[8] and "2026-12-22" in st.splitlines()[8] and "الجولة 4" in st.splitlines()[8] and "M3C-T31" in st.splitlines()[8] and "400/2000" in st.splitlines()[8] and "m3-canary-jais32b.yml" in st.splitlines()[8]
          and "دفعة 44" in st.splitlines()[9] and "تشخيص السبب الجذري لرفض محول الجولة 3" in st.splitlines()[9] and "2026-12-22" in st.splitlines()[9] and "50812373188" in st.splitlines()[9] and "EVAL-v0-002" in st.splitlines()[9] and "EVAL-v0-055" in st.splitlines()[9] and "M3C-T30" in st.splitlines()[9] and "958" in st.splitlines()[9]
          and "دفعة 43" in st.splitlines()[10] and "إصلاح خلل المراجعة المستقلة" in st.splitlines()[10] and "2026-12-21" in st.splitlines()[10] and "v0.3" in st.splitlines()[10] and "round_acceptance" in st.splitlines()[10]
          and "دفعة 42" in st.splitlines()[11] and "مراجعة جاهزية التدريب الفعلي" in st.splitlines()[11] and "2026-12-21" in st.splitlines()[11] and "30.0 متبقية" in st.splitlines()[12] and "من الحالة 29" in st.splitlines()[12]
          and "162/162" in st.splitlines()[12] and "14/14" in st.splitlines()[12] and "10.37 GPU-س" in st.splitlines()[12] and "t3-full" in st.splitlines()[12] and "b39r" in st.splitlines()[12] and "42c9960" in st.splitlines()[12]
          and "دفعة 41" in st.splitlines()[13] and "تصحيح بوابة الحصة" in st.splitlines()[13] and "2026-12-14" in st.splitlines()[13] and "وحدة العمل المفيدة" in st.splitlines()[13]
          and "162/162" in st.splitlines()[13] and "1.17" in st.splitlines()[13] and "استكمال" in st.splitlines()[13] and "5fc4edc" in st.splitlines()[13] and "28/162" in st.splitlines()[13]
          and "دفعة 40" in st.splitlines()[14] and "بدء المرحلة T3" in st.splitlines()[14] and "2026-12-14" in st.splitlines()[14] and "لا تشغيل جزئي" in st.splitlines()[14]
          and "دفعة 39" in st.splitlines()[15] and "تصحيح بروتوكول" in st.splitlines()[15]
          and "دفعة 38" in st.splitlines()[16] and "تنفيذية" in st.splitlines()[16]
          and "دفعة 37" in st.splitlines()[17] and "تصحيح اتساق" in st.splitlines()[17]
          and "دفعة 36" in st.splitlines()[18] and "قرارات وتجهيز" in st.splitlines()[18]
          and "دفعة 35" in st.splitlines()[19]
          and "دفعة 34" in st.splitlines()[20]
          and "دفعة 33" in st.splitlines()[21]
          and "دفعة 32 ختام" in st.splitlines()[22] and "دفعة 32 (استئناف" in st.splitlines()[23]
          and "دفعة 31" in st.splitlines()[24]
          and "v2.39.0" in rd and "دفعة 53" in rd and "المراجعة التصحيحية المستقلة الثانية للدفعة 52" in rd and "v2.38.0" in rd and "دفعة 52" in rd and "المراجعة التصحيحية المستقلة للدفعة 51" in rd and "v2.37.0" in rd and "دفعة 51" in rd and "إصلاحات مثبتة بالقياس" in rd and "v2.36.0" in rd and "دفعة 50" in rd and "نتيجة الجولة الخامسة الفعلية" in rd and "14.4834" in rd and "v2.35.0" in rd and "دفعة 49" in rd and "الجولة الخامسة" in rd and "v2.34.0" in rd and "دفعة 48" in rd and "M3C-T34" in rd and "v2.33.0" in rd and "دفعة 47" in rd and "carry_thinking_fields" in rd and "v0.4-grounded" in rd and "C7_vram_within_14gb" in rd and "v2.32.0" in rd and "دفعة 46" in rd and "50895095474" in rd and "round_acceptance=false" in rd and "4.79" in rd and "v2.31.0" in rd and "دفعة 45" in rd and "M3C-T31" in rd and "think_capped_sample" in rd and "v2.30.0" in rd and "دفعة 44" in rd and "M3C-T30" in rd and "50812373188" in rd and "v2.29.1" in rd and "دفعة 43" in rd and "M3C-T28" in rd and "v2.29.0" in rd and "t3-full" in rd and "42c9960" in rd and "10.37" in rd and "دفعة 41" in rd and "دفعة 40" in rd and "دفعة 39" in rd and "دفعة 38" in rd and "دفعة 36" in rd and "دفعة 35" in rd and "دفعة 32" in rd and "دفعة 31" in rd and "دفعة 30" in rd and "دفعة 23" in rd and "162/162" in rd and "5fc4edc" in rd and "training_pass=true" in st and "Qwen3.8-27B" in st and "rescore-v4" in st)
    check("R3C-T05 STATE والخريطة (v2.39.0 + دفعة 53 المراجعة التصحيحية المستقلة الثانية للدفعة 52 ثم v2.38.0 + دفعة 52 ثم v2.37.0 + دفعة 51) توثقان دفعة 46 (نتيجة الجولة 4 الفعلية: التشغيل 50895095474 · training_pass=true · round_acceptance=false بفشل Q1 وQ2 · استهلاك 4.79 GPU-سا · التفكير ميت 22/22 · أجوبة تخالف مراجع alkemos-aws · لا جولة ثانية) وسابقه دفعة 45 (إطلاق الجولة 4 بمعالجة سقف التفكير الفارغ ≤20% — mlib.think_capped_sample: 400/2000 بعد 47.9% + M3C-T31 + هوية v4 + بلا خفض معيار + جولة واحدة فعلية ولا جولة ثانية تلقائيًا) وسابقه دفعة 44 (تشخيص السبب الجذري لرفض محول الجولة 3 — المرجع الجولة 3/التشغيل 50812373188/الالتزام d2bb98b: بوابتا Q1/EVAL-v0-002 وQ2/EVAL-v0-055 + M3C-T29 وM3C-T30 + المعالجة المقترحة بلا جولة تدريب جديدة) وسابقه دفعة 43 (إصلاح خلل المراجعة المستقلة في بوابة الحصة: collect_only يتجاوز قراءة الحصة وبوابتها بالكامل + M3C-T28 + الإطلاق الفوري للجولة 3) وسابقه دفعة 42 (مراجعة جاهزية التدريب: مزيج v0.3 وبوابات القبول والحصة) وسابقه استكمال T3 النهائي بدفعة 41 (الحصة الحية 30.0 متبقية · استئناف الأساسية من الحالة 29 ببذر d6815f8 بلا إعادة المكتمل · اكتمال 162+14 كاملة · استهلاك 10.37 GPU-س · الالتزام 42c9960 · المقارنة t3-full بقواعد b39r R1/R2/R3) ودفعة 41 وتكملتها السابقة (تصحيح بوابة الحصة وإطلاق T3 الفعلي: وحدة العمل المفيدة + الأساسية 28/162 بـ1.88 GPU-س + العلاجية اكتملت 162+14 كاملة بـ1.17 GPU-س — الالتزام 5fc4edc) ودفعة 40 (بدء المرحلة T3: الحصة الفعلية 4.04 لا تكفي للقياس الكامل فلا تشغيل جزئي — تجهيز كامل للجاهزية + مقارنة مقترنة تحت b39r + بوابة حصة حية فاشلة-مغلقة) ودفعة 39 (تصحيح بروتوكول تقييم Qwen3.8-27B: تنقية وسم إغلاق think اليتيم + إعادة حساب موحدة + مصفوفة v6) + المراجعة التصحيحية المستقلة b39r (أرقام التفكير لا تُحتسب نجاحًا: القواعد R1/R2/R3 → rescore-v4 + مصفوفة v7 + اختبارات T41–T45 — Qwen3.8-27B ‏0.272 السابع — بلا GPU ولا تدريب) بتاريخه المصحح 2026-12-13 بتوقيت القاهرة وفق ADR-0027، ودفعة 38 (تنفيذية — خطوة 12 ديسمبر 2026: الجلسة العلاجية اكتملت training_pass=true + قياس Qwen3.8-27B) ودفعة 37 (تصحيح اتساق مخرجات المراقب C1 مع D-15 الصادر — ثابت وحارس دائم بلا GPU) ودفعة 36 (قرارات وتجهيز — حسم D-15/D-17 واعتماد الجلسة العلاجية بلا GPU) ودفعة 35 (جاهزية v0.2) ودفعة 34 (مراجعة العودة إلى المسار الأساسي) ودفعة 33 (ADR-0026) ودون مساس بالسلسلة: دفعة 32 ختام (الاستلام النهائي والمآل المقيس — التدريب الفعلي اكتمل بأركانه الستة بأدلة ملزمة والانحدار على مجسات الثبات موثق بأمانة) ودفعة 32 (استئناف التدريب الفعلي لJais-3-32B: فصل عمليات مستقلة + إعدادات §9-8 + نقاط تحقق دورية للاستئناف + حكم training_pass) وسابقتها (دفعة 31 إصلاح مستقل لأسباب فشل Canary r1 — مسبار GC بتوقيع transformers 5.20.2 الفعلي) وسابقتها (دفعة 30 الحكم الصريح FAIL) ودفعة 29 (إعادة تشغيل Canary بالالتزام ed09fbb) ودفعة 28 (مراجعة d3a4f3c) ودفعة 27 (التشغيل المصلح 47544601370) ودفعة 26 (تشغيل Canary الأول) ودفعة 25 (اعتماد D-5 — ADR-0025) ودفعة 24 (إعادة تقييم الاستراتيجية — R3 مجمّد بADR-0024) ودفعة 23 (عائق قناة R3 الأصلي) — التوثيق الصادق محفوظ", bool(ok))


def t06_model_live_verification_matches_r1():
    r = read(R3_REPORT) if os.path.exists(R3_REPORT) else ""
    q = json.loads(read(EV_Q)) if os.path.exists(EV_Q) else {}
    size_ev = (q.get("settings", {}) or {}).get("model_file_bytes")
    ok = bool(size_ev) and str(size_ev) in r and "apache-2.0" in r
    check("R3C-T06 التحقق الحي للنموذج موثق ويطابق بايتات أدلة R1 الخام (5,680,522,464 · apache-2.0 — الإصدار والترخيص المتحققان في R1)", bool(ok))


def t07_sources_log_section22():
    s = read(SLOG)
    ok = ("## 22." in s and "Codespaces" in s.split("## 22.")[1]
          and ("CPU Basic" in s.split("## 22.")[1] or "2 vCPU" in s.split("## 22.")[1]))
    check("R3C-T07 سجل المصادر §22 يوثق مصادر بحث بيئة R3 المؤرخة (HF · Codespaces · المشهد المجاني)", bool(ok))


def t08_no_secrets():
    pat = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|"
                     r"sk-[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,})")
    files = [R3_REPORT, TEST] if os.path.exists(R3_REPORT) else [TEST]
    ok = all(not pat.search(read(f)) for f in files)
    check("R3C-T08 لا أسرار في تقرير R3 ولا الاختبار (R-35)", ok)


def main():
    for t in (t01_no_fabricated_r3_evidence, t02_report_documents_blocker_honestly,
              t03_no_gs2_gs3_claims, t04_methodology_honest_constraint_law,
              t05_state_and_roadmap_document_batch23, t06_model_live_verification_matches_r1,
              t07_sources_log_section22, t08_no_secrets):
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
