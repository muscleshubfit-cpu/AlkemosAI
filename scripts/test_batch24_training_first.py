#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات دفعة 24 — إعادة تقييم استراتيجية اختيار النموذج: التدريب أولًا والتشغيل مؤجل (ADR-0024).

القانون الحاكم (أمر المالك — القرار الاستراتيجي الملزم 2026-12-05): اختيار نموذج قوي
قابل للتدريب والتخصيص والتطوير بموارد مجانية بالكامل الآن — لا استبعاد لبطء CPU —
التقديم للمستخدمين مؤجل حتى ميزانية بنية GPU (باب D-13) — لا تدفّق مالي إطلاقًا.

B24-T01 التقرير الشامل موجود في مجلد جديد داخل docs/ ويغطي الأقسام الثمانية المطلوبة
        بأمر المالك (المراجعة · المقارنة · التراخيص · الموارد المجانية وحدودها ·
        خطة التدريب المرحلية · النموذج المختار + البديل · الأدلة والمصادر · الخطوة التالية).
B24-T02 التوصية = أساس واحد + بديل واحد موثقان (Jais-3-32B + Qwen3.8-27B) مع التزامن
        المقيس المبرر (M2P-01 ‏3/3 + M2P-10 ‏1·1·1) — ولا توصية بنموذج صغير لسهولة CPU.
B24-T03 سجل التحقق الحي موجود وناجح كاملًا (تراخيص/أحجام/فروع) بتاريخ 2026-12-05
        ومولده بأداة معلنة (scripts/verify_batch24_evidence.py).
B24-T04 ADR-0024 موجود ومفهرس في DECISIONS + المنهجية v3 حاكمة بالبوابات الخمس الجديدة
        (ترخيص ← قابلية تدريب مجاني ← جودة مقيسة ← عربية ← تطوير) وv1/v2 باقيان بلا حذف.
B24-T05 لا تدريب مختلق: صفر ملفات أدلة canary-* أو training-* قبل التنفيذ الفعلي —
        والتقرير يوسم قابلية التدريب [مشتق/موثق] مشروطة بـCanary (لا ادعاء إثبات).
B24-T06 تجميد مسار السرعة موثق بلا حذف أدلة: مصفوفة v4 + أدلة R1 الخمسة + تقارير
        الدفعات كلها باقية — ولا أدلة دخان سرعة جديدة بعد دفعة 21 (لا r1-speed-smoke-*
        لغير النموذجين الموثقين).
B24-T07 تمييز مستويات التدريب موثق في التقرير (تدريب من الصفر / Full FT / LoRA / QLoRA)
        + نص قانون «رفع الأوزان إلى HF ليس تدريبًا».
B24-T08 STATE/ROADMAP/DECISIONS/PLAN محدثة (دفعة 24 · v2.13.0 · ADR-0024 مفهرس
        + تحديث D-5) — وسجل المصادر §23 موجود.
B24-T09 لا أسرار في كل ملفات الدفعة (R-35).
B24-T10 لا ادعاء اجتياز بوابات التقديم المؤجلة (G-S2/G-S3) في وثائق الدفعة.

قراءة-فقط — بلا شبكة · بلا نموذج · بلا تدريب · بلا أسرار.
"""
import glob
import json
import os
import re
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
DIR = os.path.join(ROOT, "docs", "11-training-first-reselection")
REPORT = os.path.join(DIR, "reselection-report-v1.md")
README = os.path.join(DIR, "README.md")
EVID = os.path.join(DIR, "verification-evidence-2026-12-05.json")
ADR = os.path.join(ROOT, "decisions", "ADR", "ADR-0024-training-first-base-model-strategy.md")
METH3 = os.path.join(ROOT, "docs", "02-models", "m2-selection-methodology-v3.md")
METH2 = os.path.join(ROOT, "docs", "02-models", "m2-selection-methodology-v2.md")
CMP4 = os.path.join(ROOT, "docs", "02-models", "model-comparison-v4.md")
DEC = os.path.join(ROOT, "DECISIONS.md")
STATE = os.path.join(ROOT, "STATE.md")
ROAD = os.path.join(ROOT, "MASTER_ROADMAP.md")
PLAN = os.path.join(ROOT, "PLAN.md")
SLOG = os.path.join(ROOT, "references", "sources-log.md")
RES = os.path.join(ROOT, "evaluation", "results", "m2")

PASS, FAIL = [], []


def check(name, ok):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def t01_report_covers_required_sections():
    if not os.path.exists(REPORT):
        check("B24-T01 التقرير الشامل موجود في مجلد docs/ جديد ويغطي الأقسام الثمانية المطلوبة", False)
        return
    r = read(REPORT)
    ok = all(s in r for s in (
        "## 1. القرار الاستراتيجي وما يغيّره",            # قرار + ضوابط
        "## 2. نتائج مراجعة النماذج السابقة",               # مراجعة النتائج السابقة
        "## 3. المقارنة تحت البوابات الجديدة",              # مقارنة المرشحين
        "## 4. التراخيص وشروط الاستخدام",                   # التراخيص وشروطها
        "## 5. الموارد المجانية المتاحة وحدودها",           # الموارد المجانية وحدودها
        "## 6. خطة التدريب والتطوير المرحلية",              # خطة التدريب المرحلية
        "## 7. التوصية النهائية",                           # النموذج المختار + البديل
        "## 8. الأدلة والمصادر والاختبارات الفعلية",         # الأدلة والمصادر
        "## 9. الخطوة التنفيذية التالية",                    # الخطوة التالية (Canary)
        "بطارية عينة-36 + 14 مجسًا",                        # مراجعة الاختبارات السابقة بلا تكرار
        "مصفوفة الأبعاد الآلية v4",                          # ربط الأدلة القائمة
    )) and os.path.exists(README)
    check("B24-T01 التقرير الشامل موجود في مجلد جديد (docs/11-training-first-reselection) + فهرس README + الأقسام الثمانية المطلوبة كاملة (المراجعة · المقارنة · التراخيص · الموارد · الخطة · التوصية · الأدلة · الخطوة التالية)", bool(ok))


def t02_recommendation_one_base_one_backup():
    r = read(REPORT) if os.path.exists(REPORT) else ""
    ok = ("الأساس الموصى به: **Jais-3-32B**" in r
          and "البديل الاحتياطي: **Qwen3.8-27B**" in r
          and "M2P-01" in r and "1·1·1" in r and "3/3" in r
          and "لا يُرشح غير مقيس" in r
          and "مرفوض بأمر المالك وبالأدلة" in r)
    check("B24-T02 التوصية = أساس واحد (Jais-3-32B) + بديل واحد (Qwen3.8-27B) بمبررات مقيسة (M2P-01 ‏3/3 · M2P-10 ‏1·1·1) — والصغار مستبعدون بأمر المالك وبالأدلة لا بالراحة", bool(ok))


def t03_live_evidence_log():
    if not os.path.exists(EVID):
        check("B24-T03 سجل التحقق الحي موجود وناجح كاملًا (تراخيص/أحجام/فروع — 2026-12-05)", False)
        return
    d = json.loads(read(EVID))
    lic_ok = d.get("summary", {}).get("all_candidate_licenses_verified_live") is True
    size_ok = d.get("summary", {}).get("all_gguf_sizes_match_and_publicly_downloadable") is True
    branches = d.get("jais_3_32b_official_checkpoints", {}).get("training_checkpoints_present") is True
    dated = d.get("checked_at_utc", "").startswith("2026-12-05")
    tool = os.path.exists(os.path.join(SCRIPTS, "verify_batch24_evidence.py"))
    check("B24-T03 سجل التحقق الحي ملتزم وناجح كاملًا (تراخيص كل المرشحين + أحجام GGUF العلنية + فروع نقاط تحقق الناشر) بتاريخ 2026-12-05 ومولّده أداة معلنة",
          bool(lic_ok and size_ok and branches and dated and tool))


def t04_adr_and_methodology_v3():
    ok = os.path.exists(ADR) and os.path.exists(METH3) and os.path.exists(METH2)
    if ok:
        a = read(ADR)
        m3 = read(METH3)
        dec = read(DEC)
        ok = ("التدريب أولًا" in a and "يُجمَّد" in a
              and "G-L الترخيص" in m3 and "G-T قابلية التدريب المجاني" in m3
              and "G-A الجودة المقيسة" in m3 and "بوابات مرحلة الإطلاق المؤجلة" in m3
              and m3.find("G-L الترخيص") < m3.find("G-T قابلية التدريب المجاني") < m3.find("G-A الجودة المقيسة")
              and "ADR-0024" in dec)
    check("B24-T04 ADR-0024 موجود ومفهرس في DECISIONS + المنهجية v3 حاكمة بالترتيب الجديد (ترخيص ← قابلية تدريب مجاني ← جودة مقيسة ← عربية ← تطوير) وv2 محفوظة سجلًا تاريخيًا", bool(ok))


def t05_no_fabricated_training_evidence():
    canary = sorted(glob.glob(os.path.join(RES, "**", "canary*"), recursive=True)
                    + glob.glob(os.path.join(RES, "**", "*training*"), recursive=True))
    r = read(REPORT) if os.path.exists(REPORT) else ""
    conditional = ("يثبتها حصريًا «تجربة استطاعة» (Canary)" in r or "الإثبات النهائي Canary" in r or "بشرط Canary" in r)
    honest = "لم تُنفذ أي تجربة تدريب في هذه الدفعة" in r
    check("B24-T05 لا تدريب مختلق: صفر ملفات أدلة canary/training قبل التنفيذ الفعلي + التقرير يوسم قابلية التدريب [مشتق/موثق] مشروطة بCanary ويعلن أن لا تجربة تدريب نُفذت في الدفعة", not canary and conditional and honest)


def t06_freeze_without_deletion():
    keep = [os.path.join(RES, "compare", f"m2-dimension-matrix-v{n}.json") for n in (1, 2, 3, 4)]
    keep += [os.path.join(RES, "r1-speed-smoke-Qwen3.5-9B-Q4_K_M.json"),
             os.path.join(RES, "r1-speed-smoke-Jais-3-7B-Q4_K_M.json"),
             os.path.join(RES, "kaggle-run-evidence-jais-3-32b-r8.json")]
    missing = [p for p in keep if not os.path.exists(p)]
    r1_files = sorted(glob.glob(os.path.join(RES, "r1-speed-smoke-*")))
    only_two = len(r1_files) == 2
    r = read(REPORT) if os.path.exists(REPORT) else ""
    freeze_doc = "مجمّدة إجرائيًا" in r and "محفوظة نافذة مرجعًا" in r
    check("B24-T06 تجميد مسار السرعة موثق بلا حذف أدلة (مصفوفات v1–v4 + أدلة R1 الخمسة + أدلة الجلسات باقية) ولا أدلة دخان سرعة جديدة بعد دفعة 21", not missing and only_two and freeze_doc)


def t07_training_levels_distinction():
    r = read(REPORT) if os.path.exists(REPORT) else ""
    ok = all(s in r for s in (
        "تدريب من الصفر (Pretraining)",
        "Fine-tuning كامل المعاملات (Full FT)",
        "LoRA (bf16)",
        "QLoRA (4-bit NF4)",
        "رفع الأوزان إلى Hugging Face ليس تدريبًا",
    ))
    check("B24-T07 تمييز مستويات التدريم موثق (من الصفر / Full FT / LoRA / QLoRA) + نص قانون «رفع الأوزان إلى HF ليس تدريبًا»", bool(ok))


def t08_governance_updated():
    st = read(STATE) if os.path.exists(STATE) else ""
    rd = read(ROAD) if os.path.exists(ROAD) else ""
    pl = read(PLAN) if os.path.exists(PLAN) else ""
    sl = read(SLOG) if os.path.exists(SLOG) else ""
    first = st.splitlines()[0] if st else ""
    second = st.splitlines()[1] if st else ""
    # (دفعة 53 — 2026-12-23 — تحديث التوقعات حسب عرف المستودع دون
    # تخفيض المعايير — الإزاحة موضعًا واحدًا) الرأس الحالي دفعة 53 (المراجعة
    # التصحيحية المستقلة الثانية للدفعة 52) ودفعة 52 (المراجعة الأولى)
    # ثانيًا ثم 51 (مكتملة) ثالثًا ثم 50 (نتيجة الجولة الخامسة: الجولة
    # مرفوضة) رابعًا ثم 49 (تفعيل v0.4-grounded وإطلاق السير) خامسًا ثم
    # 48 (المراجعة التصحيحية) سادسًا ثم 47 (معالجة جذور الجولة 4) سابعًا
    # ثم 46 (نتيجة الجولة 4) ثامنًا ثم 45 (سقك التفكير) تاسعًا ثم 44
    # (تشخيص الجولة 3) عاشرًا ثم 43 و42 واستكمال T3 والسلسلة بعدها.
    ok = ("**دفعة 53" in first and first.startswith("> **آخر تحديث:** 2026-12-23") and "المراجعة التصحيحية المستقلة الثانية للدفعة 52" in first and "121231b" in first and "gate_only" in first and "collect_only" in first and "G-T11" in first and "B51-T11" in first and "IG-T20" in first and "IG-T22" in first and "0.56" in first and "صفر استهلاك حصة" in first and "2026-12-26" in first and "الجولة السادسة مجهزة غير مطلقة" in first and "لا تدريب" in first
          and "**دفعة 52" in second and "المراجعة التصحيحية المستقلة للدفعة 51" in second and second.startswith("> **سابقًا (1):** 2026-12-23") and "58d1997" in second and "gate_only" in second and "B51-T10" in second and "IG-T19" in second and "T-R9: 13/14" in second and "R3C-T05: 7/8" in second and "0.8452" in second and "0.56" in second and "صفر استهلاك حصة" in second and "الجولة السادسة جاهزة بعد تجديد الحصة" in second
          and "دفعة 51 مكتملة" in st.splitlines()[2] and st.splitlines()[2].startswith("> **سابقًا (1):** 2026-12-23") and "m3_inference_grounding" in st.splitlines()[2] and "1184" in st.splitlines()[2] and "expandable_segments" in st.splitlines()[2] and "13.21" in st.splitlines()[2] and "2.37 GPU-س" in st.splitlines()[2] and "29.44" in st.splitlines()[2] and "0.56" in st.splitlines()[2] and "الجولة السادسة مجهزة غير مطلقة" in st.splitlines()[2] and "2d97c62" in st.splitlines()[2] and "729ebf7" in st.splitlines()[2] and "مزيج v0.5-grounded" in st.splitlines()[2]
          and "دفعة 50" in st.splitlines()[3] and "نتيجة الجولة الخامسة الفعلية" in st.splitlines()[3] and st.splitlines()[3].startswith("> **سابقًا (1):** 2026-12-22") and "51072748506" in st.splitlines()[3] and "729ebf7" in st.splitlines()[3] and "round_acceptance=false" in st.splitlines()[3] and "14.4834" in st.splitlines()[3] and "0.5667" in st.splitlines()[3] and "27.07" in st.splitlines()[3]
          and "دفعة 49" in st.splitlines()[4] and "الجولة الخامسة" in st.splitlines()[4] and st.splitlines()[4].startswith("> **سابقًا (1):** 2026-12-22") and "5da8865" in st.splitlines()[4] and "v0.4-grounded" in st.splitlines()[4] and "M3C-T34" in st.splitlines()[4] and "162/162" in st.splitlines()[4] and "adapter-r8-v5" in st.splitlines()[4] and "workflow_dispatch" in st.splitlines()[4] and "دفعة 48" in st.splitlines()[5] and "المراجعة التصحيحية المستقلة" in st.splitlines()[5] and st.splitlines()[5].startswith("> **سابقًا (1):** 2026-12-22") and "981c75c" in st.splitlines()[5] and "protected_texts" in st.splitlines()[5] and "M3C-T34" in st.splitlines()[5] and "لا تدريب جديد" in st.splitlines()[5] and "لا تبدأ تدريبًا جديدًا" in st.splitlines()[5]
          and "دفعة 47" in st.splitlines()[6] and "معالجة أسباب فشل الجولة 4" in st.splitlines()[6] and st.splitlines()[6].startswith("> **سابقًا (1):** 2026-12-22") and "carry_thinking_fields" in st.splitlines()[6] and "C7_vram_within_14gb" in st.splitlines()[6] and "v0.4-grounded" in st.splitlines()[6] and "973" in st.splitlines()[6] and "alkemos-aws" in st.splitlines()[6] and "100% من عينة الجولة 4" in st.splitlines()[6] and "لا تبدأ تدريبًا جديدًا" in st.splitlines()[6]
          and "دفعة 46" in st.splitlines()[7] and "نتيجة الجولة 4 الفعلية" in st.splitlines()[7] and st.splitlines()[7].startswith("> **سابقًا (1):** 2026-12-22") and "50895095474" in st.splitlines()[7] and "training_pass=true" in st.splitlines()[7] and "round_acceptance=false" in st.splitlines()[7] and "4.79" in st.splitlines()[7] and "20.0/30" in st.splitlines()[7] and "22/22" in st.splitlines()[7] and "لا جولة تدريب ثانية" in st.splitlines()[7]
          and "دفعة 45" in st.splitlines()[8] and "سقف التفكير الفارغ" in st.splitlines()[8] and st.splitlines()[8].startswith("> **سابقًا (1):** 2026-12-22") and "الجولة 4" in st.splitlines()[8] and "M3C-T31" in st.splitlines()[8] and "400/2000" in st.splitlines()[8] and "47.9%" in st.splitlines()[8] and "Jais-3-32B" in st.splitlines()[8] and "m3-canary-jais32b.yml" in st.splitlines()[8]
          and "دفعة 44" in st.splitlines()[9] and "تشخيص السبب الجذري لرفض محول الجولة 3" in st.splitlines()[9] and "50812373188" in st.splitlines()[9] and "EVAL-v0-002" in st.splitlines()[9] and "EVAL-v0-055" in st.splitlines()[9] and "M3C-T30" in st.splitlines()[9] and "958" in st.splitlines()[9] and "1290" in st.splitlines()[9]
          and "دفعة 43" in st.splitlines()[10] and "إصلاح خلل المراجعة المستقلة" in st.splitlines()[10] and "collect_only" in st.splitlines()[10] and "M3C-T28" in st.splitlines()[10] and "8.75" in st.splitlines()[10] and "28/28" in st.splitlines()[10]
          and "دفعة 42" in st.splitlines()[11] and "مراجعة جاهزية التدريب الفعلي" in st.splitlines()[11] and "v0.3" in st.splitlines()[11] and "5,562" in st.splitlines()[11] and "round_acceptance" in st.splitlines()[11] and "adapter_acceptance" in st.splitlines()[11]
          and "دفعة 41" in st.splitlines()[12] and "الاستكمال النهائي لT3" in st.splitlines()[12] and "30.0 متبقية" in st.splitlines()[12] and "من الحالة 29" in st.splitlines()[12]
          and "162/162" in st.splitlines()[12] and "14/14" in st.splitlines()[12] and "10.37 GPU-س" in st.splitlines()[12] and "42c9960" in st.splitlines()[12] and "t3-full" in st.splitlines()[12] and "b39r" in st.splitlines()[12] and "19.63" in st.splitlines()[12]
          and "دفعة 41" in st.splitlines()[13] and "تصحيح بوابة الحصة" in st.splitlines()[13] and st.splitlines()[13].startswith("> **سابقًا (1):** 2026-12-14") and "وحدة العمل المفيدة" in st.splitlines()[13] and "28/162" in st.splitlines()[13]
          and "استكمال" in st.splitlines()[13] and "162/162" in st.splitlines()[13] and "1.17" in st.splitlines()[13] and "29.02" in st.splitlines()[13] and "window_fit" in st.splitlines()[13] and "T3C-T20" in st.splitlines()[13]
          and "دفعة 40" in st.splitlines()[14] and "بدء المرحلة T3" in st.splitlines()[14] and st.splitlines()[14].startswith("> **سابقًا (1):** 2026-12-14") and "لا تشغيل جزئي" in st.splitlines()[14]
          and "دفعة 39" in st.splitlines()[15] and "تصحيح بروتوكول" in st.splitlines()[15] and st.splitlines()[15].startswith("> **سابقًا (1):** 2026-12-13")
          and "دفعة 38" in st.splitlines()[16] and "تنفيذية" in st.splitlines()[16]
          and "دفعة 37" in st.splitlines()[17] and "تصحيح اتساق" in st.splitlines()[17] and st.splitlines()[17].startswith("> **سابقًا (1):** 2026-12-08")
          and "دفعة 36" in st.splitlines()[18] and "قرارات وتجهيز" in st.splitlines()[18] and st.splitlines()[18].startswith("> **سابقًا (1):** 2026-12-07")
          and "دفعة 35" in st.splitlines()[19] and st.splitlines()[19].startswith("> **سابقًا (1):** 2026-12-07")
          and "الدفعة 34" in st.splitlines()[20] and "دفعة 33" in st.splitlines()[21] and "دفعة 32 ختام" in st.splitlines()[22] and "دفعة 32 (استئناف" in st.splitlines()[23]
          and "v2.39.0" in rd and "دفعة 53" in rd and "المراجعة التصحيحية المستقلة الثانية للدفعة 52" in rd and "v2.38.0" in rd and "دفعة 52" in rd and "المراجعة التصحيحية المستقلة للدفعة 51" in rd and "B51-T10" in rd and "IG-T19" in rd and "v2.37.0" in rd and "دفعة 51" in rd and "إصلاحات مثبتة بالقياس" in rd and "v2.36.0" in rd and "دفعة 50" in rd and "نتيجة الجولة الخامسة الفعلية" in rd and "14.4834" in rd and "51072748506" in rd and "v2.35.0" in rd and "دفعة 49" in rd and "الجولة الخامسة" in rd and "adapter-r8-v5" in rd and "v2.34.0" in rd and "دفعة 48" in rd and "M3C-T34" in rd and "v2.33.0" in rd and "دفعة 47" in rd and "carry_thinking_fields" in rd and "v0.4-grounded" in rd and "C7_vram_within_14gb" in rd and "v2.32.0" in rd and "دفعة 46" in rd and "50895095474" in rd and "round_acceptance=false" in rd and "4.79" in rd and "v2.31.0" in rd and "دفعة 45" in rd and "M3C-T31" in rd and "v2.30.0" in rd and "دفعة 44" in rd and "v0.3" in rd and "دفعة 41" in rd and "b39r" in rd and "دفعة 40" in rd and "دفعة 39" in rd and "دفعة 38" in rd and "دفعة 36" in rd and "دفعة 35" in rd and "دفعة 32" in rd and "دفعة 31" in rd and "دفعة 30" in rd and "دفعة 29" in rd and "162/162" in rd and "42c9960" in rd and "t3-full" in rd and "10.37" in rd
          and "ADR-0024" in dec_read() and "ADR-0025" in dec_read()
          and "D-15" in dec_read() and "D-17" in dec_read()
          and "docs/11-training-first-reselection/reselection-report-v1.md" in pl
          and "## 23. تحقق دفعة 24" in sl and "## 24. تحقق دفعة 25" in sl
          and "## 25. تحقق دفعة 26" in sl and "## 26. تحقق دفعة 27" in sl
          and "## 27. تحقق دفعة 28" in sl and "## 28. تحقق دفعة 29" in sl
          and "## 29. تحقق دفعة 30" in sl and "## 30. تحقق دفعة 31" in sl
          and "## 31. تحقق دفعة 32" in sl and "## 32. تحقق دفعة 38" in sl and "## 33. تحقق دفعة 39" in sl
          and "## 34. تحقق المراجعة التصحيحية المستقلة لدفعة 39" in sl and "rescore-v4" in sl and "0.272" in sl
          and "## 35. تحقق دفعة 40" in sl and "t3-cost-and-quota" in sl and "لا تشغيل جزئي" in sl
          and "## 36. تحقق دفعة 41" in sl and "t3-progress" in sl and "وحدة العمل المفيدة" in sl and "1.88" in sl
          and "## 37. تحقق استكمال دفعة 41" in sl and "5fc4edc" in sl and "T3C-T20" in sl and "1.17" in sl and "29.02" in sl
          and "## 38. تحقق الاستكمال النهائي لدفعة 41" in sl and "t3-full" in sl and "42c9960" in sl and "10.37" in sl and "b39r" in sl and "d6815f8" in sl
          and "## 39. تحقق دفعة 42" in sl and "v0.3" in sl and "round_acceptance" in sl and "adapter_acceptance" in sl and "8.75" in sl and "11/11" in sl and "T26/T27" in sl and "T3C-T21" in sl
          and "## 40. تحقق دفعة 43" in sl and "M3C-T28" in sl and "collect_only" in sl and "28/28" in sl
          and "## 41. تحقق دفعة 44" in sl and "EVAL-v0-002" in sl and "EVAL-v0-055" in sl and "M3C-T30" in sl and "M3C-T29" in sl and "958" in sl and "1290" in sl and "17467659702" in sl
          and "## 42. تحقق دفعة 45" in sl and "think_capped_sample" in sl and "400/2000" in sl and "M3C-T31" in sl and "adapter-r8-v4" in sl and "m3-canary-jais32b.yml" in sl and "بلا خفض معيار" in sl
          and "## 43. تحقق دفعة 46" in sl and "50895095474" in sl and "round_acceptance=false" in sl and "4.79" in sl and "22/22" in sl and "immediate_closure" in sl and "17500357013" in sl and "99be7c5" in sl and "لا جولة تدريب ثانية" in sl
          and "## 44. تحقق دفعة 47" in sl and "alkemos-aws" in sl and "carry_thinking_fields" in sl and "C7_vram_within_14gb" in sl and "v0.4-grounded" in sl and "973" in sl and "M3C-T32" in sl and "M3C-T33" in sl and "لا تدريب جديد" in sl
          and "## 45. تحقق دفعة 48" in sl and "المراجعة التصحيحية المستقلة" in sl and "981c75c" in sl and "M3C-T34" in sl and "protected_texts" in sl and "لا تدريب جديد" in sl
          and "## 46. تحقق دفعة 49" in sl and "الجولة الخامسة" in sl and "5da8865" in sl and "v0.4-grounded" in sl and "162/162" in sl and "adapter-r8-v5" in sl and "workflow_dispatch" in sl
          and "## 48. تحقق دفعة 51" in sl and "معالجة جذور فشل الجولة 5" in sl and "## 47. تحقق دفعة 50" in sl and "51072748506" in sl and "729ebf7" in sl and "14.4834" in sl and "round_acceptance=false" in sl and "0/20" in sl and "0.4212→0.5667" in sl and "27.07" in sl
          and "## 49. تحقق دفعة 52" in sl and "المراجعة التصحيحية المستقلة للدفعة 51" in sl and "B51-T10" in sl and "IG-T19" in sl
          and "## 50. تحقق دفعة 53" in sl and "المراجعة التصحيحية المستقلة الثانية للدفعة 52" in sl and "G-T11" in sl and "IG-T20" in sl and "IG-T22" in sl)
    check("B24-T08 الحوكمة محدثة: STATE (الأس دفعة 51 مكتملة — علاج الجذور وإصلاحات مقيسة وتجارب B51 · سابقًا 50 — تشخيص السبب الجذري لرفض محول الجولة 3 2026-12-22: بوابتا Q1/EVAL-v0-002 وQ2/EVAL-v0-055 للجولة 3 (التشغيل 50812373188) + M3C-T29 وM3C-T30 + المعالجة المقترحة للمالك بلا جولة تدريب جديدة، وسابقه دفعة 43 إصلاح خلل المراجعة المستقلة: collect_only يتجاوز قراءة الحصة + M3C-T28 + الإطلاق الفوري للجولة 3، وسابقه دفعة 42 مراجعة جاهزية التدريب: مزيج v0.3 + بوابات القبول والحصة + هوية الجولة v3، وسابقه استكمال T3 النهائي — الحصة الحية 30.0 متبقية · الأساسية اكتملت 162+14 من الحالة 29 ببذر d6815f8 · استهلاك 10.37 GPU-س · الالتزام 42c9960 · المقارنة t3-full بقواعد b39r + سابقًا دفعة 41 وتكملتها (28/162 بـ1.88 + العلاجية 162+14 بـ1.17 — الالتزام 5fc4edc) + دفعة 40 بدء T3 (لا تشغيل جزئي وتجهيز كامل) + دفعة 39 تصحيح بروتوكول + دفعة 38 تنفيذية + دفعة 37 تصحيح اتساق + دفعة 36 قرارات وتجهيز + دفعة 35 جاهزية v0.2 + دفعة 34 + دفعة 33 + دفعة 32 ختام + السلسلة محفوظة) + ROADMAP ‏(v2.30.0 بتشخيص الجولة 3 وسابقه v2.29.1 بإصلاح خلل المراجعة المستقلة وسابقه v2.29.0) + DECISIONS (ADR-0024 + ADR-0025 مفهرسان + D-15/D-17 صادرا الدفعة 36) + PLAN (مسار م محدث) + sources-log §23 حتى §41 (باب 41: تشخيص السبب الجذري لبوابتي Q1/Q2 + M3C-T29/M3C-T30 + بلا جولة تدريب جديدة)", bool(ok))


def dec_read():
    return read(DEC) if os.path.exists(DEC) else ""


def t09_no_secrets():
    pat = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|"
                     r"sk-[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,})")
    files = [REPORT, README, EVID, ADR, METH3] + sorted(glob.glob(os.path.join(DIR, "*")))
    files = [f for f in files if os.path.isfile(f) and f.endswith((".md", ".json"))]
    files.append(os.path.abspath(__file__))
    ok = all(not pat.search(read(f)) for f in set(files) if os.path.exists(f))
    check("B24-T09 لا أسرار في وثائق الدفعة ولا الاختبار (R-35)", ok)


def t10_no_serving_gate_claims():
    docs = []
    for p in (REPORT, METH3, ADR):
        if os.path.exists(p):
            docs.append(read(p))
    text = "\n".join(docs)
    phrases = ("اجتاز G-S2", "اجتاز G-S3", "اجتياز G-S2", "اجتياز G-S3")
    ok = True
    for m in re.finditer("|".join(phrases), text):
        before = text[max(0, m.start() - 60):m.start()]
        if "لا" not in before and "بلا" not in before and "مؤجل" not in before:
            ok = False
    deferred = "بوابات مرحلة الإطلاق" in text and "مؤجل" in text
    check("B24-T10 لا ادعاء اجتياز بوابات التقديم المؤجلة (G-S2/G-S3) في وثائق الدفعة — التقديم مؤجل بنيويًا حتى ميزانية GPU (D-13)", ok and deferred)


def main():
    print("== دفعة 24: اختبارات إعادة تقييم استراتيجية اختيار النموذج — التدريب أولًا (قراءة-فقط) ==")
    for t in (t01_report_covers_required_sections, t02_recommendation_one_base_one_backup,
              t03_live_evidence_log, t04_adr_and_methodology_v3, t05_no_fabricated_training_evidence,
              t06_freeze_without_deletion, t07_training_levels_distinction,
              t08_governance_updated, t09_no_secrets, t10_no_serving_gate_claims):
        try:
            t()
        except Exception as e:  # فشل الاستثناء = فشل الفحص
            import traceback
            traceback.print_exc()
            FAIL.append(f"{t.__name__}: استثناء {e!r}")
            print(f"[FAIL] {t.__name__} raised {e!r}", flush=True)
    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
