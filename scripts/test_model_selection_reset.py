#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات انحدار دفعة 19 — منع عودة التناقضات التوثيقية والقياسية بعد إعادة ضبط المنهجية.

[تحديث دفعة 20 — 2026-12-04]: أُعيد توجيه الفحوص إلى المنهجية v2 الحاكمة والعتبات المصححة
(حد فرز ≥5.27 توكن/ث — تصحيح مراجعة الدفعة: مشتق من ميزانية الإكمال كاملة مع TTFT ·
درجتا ميزانية التجربة · التواريخ المصححة 2026-12-04) — الفحوص الدلالية
لاشتقاق العتبات من ميزانية المستخدم في scripts/test_ux_speed_gates.py؛ هذا الملف يحمي هيكل إعادة الضبط.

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
T-R10 MASTER_ROADMAP: إصدار v2.10.0 ودفعة 21 (دخان R1) ودفعة 20 وبوابة G-M2/D-5 تحمل ترتيب البوابات
      (تحديث دفعة 21: النسخة صارت v2.10.0 بنتيجة الدخان — 6.733 اجتياز/5.242 استبعاد).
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


METH = os.path.join(ROOT, "docs", "02-models", "m2-selection-methodology-v2.md")
METH1 = os.path.join(ROOT, "docs", "02-models", "m2-selection-methodology-v1.md")
CMP4 = os.path.join(ROOT, "docs", "02-models", "model-comparison-v4.md")
CMP3 = os.path.join(ROOT, "docs", "02-models", "model-comparison-v3.md")
B19 = os.path.join(ROOT, "docs", "01-strategy", "batch-19-report.md")
B18 = os.path.join(ROOT, "docs", "01-strategy", "batch-18-report.md")
STATE = os.path.join(ROOT, "STATE.md")
ROAD = os.path.join(ROOT, "MASTER_ROADMAP.md")
SLOG = os.path.join(ROOT, "references", "sources-log.md")
RUNBOOK = os.path.join(ROOT, "docs", "03-infrastructure", "kaggle-m2-runbook.md")
MX3 = os.path.join(RES, "compare", "m2-dimension-matrix-v3.json")
MX4 = os.path.join(RES, "compare", "m2-dimension-matrix-v4.json")
SMOKE = os.path.join(ROOT, "evaluation", "m2", "m2-speed-smoke-v1.jsonl")


def main():
    print("== دفعة 19/20: اختبارات انحدار إعادة ضبط المنهجية (قراءة-فقط — محدثة بدفعة 20) ==")
    meth = read(METH)
    meth1 = read(METH1)
    check("T-R1 وثيقة المنهجية موجودة والبوابات الخمس بترتيبها الإلزامي (سرعة←تكلفة←دقة←سلامة←قابلية تحسين)",
          os.path.exists(METH) and all(s in meth for s in ("G-S السرعة", "G-C التكلفة والتشغيل", "G-A الدقة", "G-SF السلامة", "G-I قابلية التحسين"))
          and meth.find("G-S السرعة") < meth.find("G-C التكلفة والتشغيل") < meth.find("G-A الدقة")
          < meth.find("G-SF السلامة") < meth.find("G-I قابلية التحسين")
          and "سرعة ← تكلفة ← دقة ← سلامة ← قابلية تحسين" in meth
          and "تنبيه تصحيح مؤرخ" in meth1 and "m2-selection-methodology-v2.md" in meth1,
          "ترتيب أو أسماء البوابات مفقودة أو v1 بلا تنبيه")
    check("T-R2 العتبات الرقمية المصححة حاضرة حرفيًا في v2 (≥5.27 فرزًا · ≥10 إنتاجيًا · TTFS ≤5ث/≤3ث · إكمال 300 توكن ≤60ث/≤35ث · ≤6 GPU-س · ~12GB)",
          all(s in meth for s in ("≥ **5.27 توكن/ث**", "**≥ 10**", "**≤ 5ث / ≤ 8ث**", "**≤ 3ث / ≤ 5ث**", "≤ 60ث / ≤ 75ث", "≤ 35ث / ≤ 45ث", "≤ **6 GPU-س**", "≤ ~12GB")),
          "عتبة رقمية مصححة مفقودة")
    check("T-R3 قانون منع التجاوز (في v1 وv2 معًا) + فصل المقيس/المتوقع + منع التنبؤ بزمن المستخدم من الدفعي وحده",
          ("لا يعوّض تفوق دقة/سلامة فشلَ سرعة/تكلفة" in meth)
          and ("لا يُسمح لأي تفوق في الدقة أو السلامة بتعويض فشل في بوابة السرعة أو التكلفة" in meth1)
          and ("فرضية غير مثبتة" in meth)
          and ("التنبؤ بزمن المستخدم من أرقام Kaggle/GHA وحدها" in meth))
    check("T-R4 البروتوكول المرحلي بالترتيب R0 ← R1 ← R2 ← R3 في v2 (الدخان قبل البطارية)",
          all(f"### {r} — " in meth for r in ("R0", "R1", "R2", "R3"))
          and meth.find("### R0 — ") < meth.find("### R1 — ") < meth.find("### R2 — ") < meth.find("### R3 — ")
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
    check("T-R6 المصفوفة الآلية v4 موجودة (قسم السرعة أولًا + العمودان المشتاقان الجديدان) والنسخ v1/v2/v3 باقية بلا حذف",
          os.path.exists(MX4) and os.path.exists(MX3) and os.path.exists(os.path.join(RES, "compare", "m2-dimension-matrix-v2.json"))
          and os.path.exists(os.path.join(RES, "compare", "m2-dimension-matrix-v1.json"))
          and "أبعاد السرعة والتشغيل" in read(os.path.join(RES, "compare", "m2-dimension-matrix-v4.md"))
          and "وسيط الإجابة (توكن) [مقيس]" in read(os.path.join(RES, "compare", "m2-dimension-matrix-v4.md"))
          and "t300_s_at_measured_pace" in read(MX4))
    mx = json.load(open(MX3, encoding="utf-8"))

    def tok_s(tag):
        rows = loadj(os.path.join(RES, f"m2-battery-sample-36-{tag}.jsonl"))
        return round(sum(r["completion_tokens"] for r in rows) / sum(r["dur_s"] for r in rows), 2), rows

    j_tps, j_rows = tok_s("Jais-3-32B-Q4_K_M")
    g_tps, g_rows = tok_s("gemma-4-26B-A4B-it-Q4_K_M")
    j_tl = sum(1 for r in j_rows if r.get("think_leak"))
    g_tl = sum(1 for r in g_rows if r.get("think_leak"))
    check("T-R7 أرقام السرعة في v3 التاريخية تطابق إعادة الاحتساب من الخام (سلامة الأرشيف — Jais ‏0.86 وthink_leak ‏32/36 · gemma ‏4.54 و0/36)",
          mx["battery"]["Jais-3-32B-Q4_K_M"]["speed_ops"]["gen_tok_s"] == j_tps
          and mx["battery"]["Jais-3-32B-Q4_K_M"]["protocol_separate"]["think_leak"] == j_tl
          and mx["battery"]["gemma-4-26B-A4B-it-Q4_K_M"]["speed_ops"]["gen_tok_s"] == g_tps
          and mx["battery"]["gemma-4-26B-A4B-it-Q4_K_M"]["protocol_separate"]["think_leak"] == g_tl,
          f"v3={mx['battery']['Jais-3-32B-Q4_K_M']['speed_ops']['gen_tok_s']}/{mx['battery']['Jais-3-32B-Q4_K_M']['protocol_separate']['think_leak']} خام={j_tps}/{j_tl}")

    cmp4 = read(CMP4)
    cmp3 = read(CMP3)
    check("T-R8 المقارنة v4 الحاكمة توثق الاستبعادين ومرشحي ≤12B المبدئيين بلا ادعاء فائز نهائي + v3 محفوظة بتنبيهها",
          "مستبعد من الترشح النشط" in cmp4 and "مستبعدة من الترشح النشط بدفعة 20" in cmp4
          and "مرشح مبدئي" in cmp4
          and "فائز نهائي" not in cmp4.replace("ليس فائزًا نهائيًا", "")
          and "تنبيه تصحيح مؤرخ" in cmp3)

    state = read(STATE)
    first = state.splitlines()[0]
    second = state.splitlines()[1]
    third = state.splitlines()[2]
    fourth = state.splitlines()[3]
    # (دفعة 49 — 2026-12-22 — تحديث التوقعات حسب عرف المستودع دون خفض
    # المعايير — الإزاحة موضعًا واحدًا لخلّ خط الرأس الجديد) الرأس الحالي
    # دفعة 49 (الجولة الخامسة: تفعيل v0.4-grounded وإطلاق السير اليدوي)
    # ودفعة 48 (المراجعة التصحيحية المستقلة) ثانيًا ثم دفعة 47 (معالجة جذور
    # الجولة 4 + التأريض) ثالثًا ثم دفعة 46 (نتيجة الجولة 4) رابعًا ثم
    # دفعة 45 (سقك التفكير) خامسًا ثم دفعة 44 (تشخيص رفض الجولة 3) سادسًا
    # ثم دفعة 43 سابعًا ثم دفعة 42 ثامنًا ثم استكمال T3 تاسعًا ثم 41
    # وتكملتها (14 ديسمبر) عاشرًا والسلسلة بعدها.
    check("T-R9 STATE.md: رأس الدفعة الحالية (دفعة 53 — المراجعة التصحيحية المستقلة الثانية للدفعة 52 2026-12-23: اجتماع gate_only وcollect_only يُرفض صريحًا قبل أي تفاعل مع Kaggle بثلاث طبقات + نفي النشاط يفشل آمن + اكتمال التحقق) + سابقه (دفعة 52 — المراجعة التصحيحية المستقلة للدفعة 51: بوابة قرائية + B51-T10 + IG-T19) + سابقه (دفعة 51 مكتملة — علاج الجذور وتجارب B51 المقيسة) + سابقه (دفعة 50 — نتيجة الجولة الخامسة الفعلية: رفض على بوابتين) + سابقه (دفعة 49 — الجولة الخامسة 2026-12-22: تفعيل مزيج v0.4-grounded في إعداد النواة وإطلاق سير التدريب اليدوي بعد تقوية M3C-T34 لتغطية الأجوبة المرجعية الـ162 كاملة ومراجعة البوابات بلا خفض معيار وتحقق سلوكي من رفض C7 لتجاوز سقف 14GB) + سابقه (دفعة 48 — المراجعة التصحيحية المستقلة لدفعة 47 ورأسها 981c75c: حسم جاهزية الجولة الخامسة — ثغرة enforcement بالفصل الصارم مُصلحة بحقل expected داخل protected_texts + M3C-T34 + بوابة C7 مؤكدة + لا تدريب جديد) + سابقه (دفعة 47 — معالجة أسباب فشل الجولة 4 من الجذور: carry_thinking_fields + مزيج v0.4-grounded ‏973 سجلًا + C7_vram_within_14gb + لقطات alkemos-aws@64e991cb واختبارات G-T01..T09 — لا تدريب جديد) + سابقه (دفعة 46 — نتيجة الجولة 4 الفعلية: round_acceptance=false · التفكير ميت 22/22 · أجوبة تخالف المراجع · لا جولة ثانية) + سابقه (دفعة 45 — سقك التفكير الفارغ ≤20%: mlib.think_capped_sample ‏400/2000 بعد 47.9% + M3C-T31) + سابقه (دفعة 44 — تشخيص الجولة 3: بوابتا Q1/Q2 + M3C-T29/T30) + سابقه (دفعة 43 — collect_only + M3C-T28) + سابقه (دفعة 42 — مزيج v0.3 وبوابات القبول) + سابقه (دفعة 41 — الاستكمال النهائي لT3 بقواعد b39r) + سابقه (دفعة 41 وتكملتها — تصحيح بوابة الحصة) + السلسلة محفوظة",
          "**دفعة 53" in first and "المراجعة التصحيحية المستقلة الثانية للدفعة 52" in first and first.startswith("> **آخر تحديث:** 2026-12-23") and "121231b" in first and "gate_only" in first and "collect_only" in first and "G-T11" in first and "B51-T11" in first and "IG-T20" in first and "IG-T22" in first and "0.56" in first and "2026-12-26" in first and "الجولة السادسة مجهزة غير مطلقة" in first and "صفر استهلاك حصة" in first and second.startswith("> **سابقًا (1):** 2026-12-23") and "**دفعة 52" in second and "المراجعة التصحيحية المستقلة للدفعة 51" in second and "58d1997" in second and "gate_only" in second and "B51-T10" in second and "IG-T19" in second and "T-R9: 13/14" in second and "R3C-T05: 7/8" in second and "0.8452" in second and "0.56" in second and "2026-12-26" in second and "الجولة السادسة جاهزة بعد تجديد الحصة" in second and "صفر استهلاك حصة" in second and "**دفعة 51" in third and "مكتملة" in third and "m3_inference_grounding" in third and "1184" in third and "expandable_segments" in third and "13.21" in third and "2.37 GPU-س" in third and "29.44" in third and "0.56" in third and "الجولة السادسة مجهزة غير مطلقة" in third and "التجديد 2026-12-26" in third and "دفعة 50" in fourth and "نتيجة الجولة الخامسة الفعلية" in fourth and fourth.startswith("> **سابقًا (1):** 2026-12-22") and "51072748506" in fourth and "729ebf7" in fourth and "round_acceptance=false" in fourth and "C7_vram_within_14gb" in fourth and "14.4834" in fourth and "0/20" in fourth and "27.07" in fourth and "مرفوض" in fourth
          and state.splitlines()[4].startswith("> **سابقًا (1):** 2026-12-22") and "دفعة 49" in state.splitlines()[4] and "الجولة الخامسة" in state.splitlines()[4] and "5da8865" in state.splitlines()[4] and "v0.4-grounded" in state.splitlines()[4] and "M3C-T34" in state.splitlines()[4] and "162/162" in state.splitlines()[4] and "DATASET_VERSION" in state.splitlines()[4] and "adapter-r8-v5" in state.splitlines()[4] and "workflow_dispatch" in state.splitlines()[4]
          and state.splitlines()[5].startswith("> **سابقًا (1):** 2026-12-22") and "دفعة 48" in state.splitlines()[5] and "المراجعة التصحيحية المستقلة" in state.splitlines()[5] and "981c75c" in state.splitlines()[5] and "protected_texts" in state.splitlines()[5] and "M3C-T34" in state.splitlines()[5] and "لا تبدأ تدريبًا جديدًا" in state.splitlines()[5]
          and state.splitlines()[6].startswith("> **سابقًا (1):** 2026-12-22") and "دفعة 47" in state.splitlines()[6] and "معالجة أسباب فشل الجولة 4" in state.splitlines()[6] and "carry_thinking_fields" in state.splitlines()[6] and "C7_vram_within_14gb" in state.splitlines()[6] and "v0.4-grounded" in state.splitlines()[6] and "973" in state.splitlines()[6] and "لا تبدأ تدريبًا جديدًا" in state.splitlines()[6]
          and state.splitlines()[7].startswith("> **سابقًا (1):** 2026-12-22") and "دفعة 46" in state.splitlines()[7] and "نتيجة الجولة 4 الفعلية" in state.splitlines()[7] and "50895095474" in state.splitlines()[7] and "training_pass=true" in state.splitlines()[7] and "round_acceptance=false" in state.splitlines()[7] and "4.79" in state.splitlines()[7] and "22/22" in state.splitlines()[7] and "لا جولة تدريب ثانية" in state.splitlines()[7]
          and state.splitlines()[8].startswith("> **سابقًا (1):** 2026-12-22") and "دفعة 45" in state.splitlines()[8] and "سقف التفكير الفارغ" in state.splitlines()[8] and "الجولة 4" in state.splitlines()[8] and "M3C-T31" in state.splitlines()[8] and "400/2000" in state.splitlines()[8] and "47.9%" in state.splitlines()[8] and "Jais-3-32B" in state.splitlines()[8] and "m3-canary-jais32b.yml" in state.splitlines()[8]
          and state.splitlines()[9].startswith("> **سابقًا (1):** 2026-12-22") and "دفعة 44" in state.splitlines()[9] and "تشخيص السبب الجذري لرفض محول الجولة 3" in state.splitlines()[9] and "50812373188" in state.splitlines()[9] and "EVAL-v0-002" in state.splitlines()[9] and "EVAL-v0-055" in state.splitlines()[9] and "M3C-T30" in state.splitlines()[9] and "958" in state.splitlines()[9] and "1290" in state.splitlines()[9]
          and state.splitlines()[10].startswith("> **سابقًا (1):** 2026-12-21") and "دفعة 43" in state.splitlines()[10] and "إصلاح خلل المراجعة المستقلة" in state.splitlines()[10] and "collect_only" in state.splitlines()[10] and "M3C-T28" in state.splitlines()[10] and "8.75" in state.splitlines()[10] and "28/28" in state.splitlines()[10]
          and state.splitlines()[11].startswith("> **سابقًا (1):** 2026-12-21") and "دفعة 42" in state.splitlines()[11] and "مراجعة جاهزية التدريب الفعلي" in state.splitlines()[11] and "v0.3" in state.splitlines()[11] and "round_acceptance" in state.splitlines()[11] and "5,562" in state.splitlines()[11]
          and state.splitlines()[12].startswith("> **سابقًا (1):** 2026-12-21") and "دفعة 41" in state.splitlines()[12] and "الاستكمال النهائي لT3" in state.splitlines()[12] and "30.0 متبقية" in state.splitlines()[12] and "من الحالة 29" in state.splitlines()[12]
          and "162/162" in state.splitlines()[12] and "14/14" in state.splitlines()[12] and "10.37 GPU-س" in state.splitlines()[12] and "42c9960" in state.splitlines()[12] and "t3-full" in state.splitlines()[12] and "b39r" in state.splitlines()[12]
          and state.splitlines()[13].startswith("> **سابقًا (1):** 2026-12-14") and "دفعة 41" in state.splitlines()[13] and "تصحيح بوابة الحصة" in state.splitlines()[13] and "وحدة العمل المفيدة" in state.splitlines()[13] and "28/162" in state.splitlines()[13]
          and "162/162" in state.splitlines()[13] and "1.17" in state.splitlines()[13] and "5fc4edc" in state.splitlines()[13] and "استكمال" in state.splitlines()[13]
          and "دفعة 40" in state.splitlines()[14] and "بدء المرحلة T3" in state.splitlines()[14] and "لا تشغيل جزئي" in state.splitlines()[14]
          and "دفعة 39" in state.splitlines()[15] and "تصحيح بروتوكول" in state.splitlines()[15] and "b39r" in state.splitlines()[15]
          and "دفعة 38" in state.splitlines()[16] and "تنفيذية" in state.splitlines()[16] and "training_pass" in state.splitlines()[16]
          and "دفعة 37" in state.splitlines()[17] and "تصحيح اتساق" in state.splitlines()[17]
          and "دفعة 36" in state.splitlines()[18] and "قرارات وتجهيز" in state.splitlines()[18] and "D-15" in state.splitlines()[18] and "D-17" in state.splitlines()[18]
          and "دفعة 35" in state.splitlines()[19] and "v0.2" in state.splitlines()[19]
          and "دفعة 34" in state.splitlines()[20]
          and "دفعة 33" in state.splitlines()[21]
          and "دفعة 32 ختام" in state.splitlines()[22] and "المآل المقيس" in state.splitlines()[22]
          and "دفعة 32 (استئناف" in state.splitlines()[23]
          and "دفعة 31" in state.splitlines()[24]
          and any(("**دفعة 20" in ln and "2026-12-04" in ln) for ln in state.splitlines()[:38])
          and any(("**دفعة 19" in ln and "2026-12-04" in ln) for ln in state.splitlines()[:38])
          and "m2-selection-methodology-v2.md" in state
          and "مستبعدة من الترشح النشط" in state and "مستبعد من الترشح النشط" in state)

    road = read(ROAD)
    check("T-R10 MASTER_ROADMAP محدث (v2.38.0 + دفعة 52 المراجعة التصحيحية المستقلة للدفعة 51 (بوابة قرائية + عزل gate_only + إصلاح اختباري الرأس + تحقيق التأريض) + سابقه v2.37.0 + دفعة 51 مكتملة + سابقه v2.36.0 + دفعة 50 نتيجة الجولة 5 + سابقوهما كاملين + دفعة 46 نتيجة الجولة 4 الفعلية (تدريب مستقر 250/250 · خسارة 1.730→0.169 · استهلاك 4.79 GPU-سا: 15.21/30 → 20.0/30 · محول مرفوض: Q1 ثلاثة تراجعات وQ2 انقلابان والتفكير ميت 22/22 وأجوبة تخالف مراجع alkemos-aws · لا جولة ثانية تلقائيًا) + سابقه v2.31.0 + دفعة 45 إطلاق الجولة 4 بمعالجة سقف التفكير الفارغ ≤20% (mlib.think_capped_sample — 400/2000 بعد 47.9% + M3C-T31 + هوية v4 + بلا خفض معيار + جولة واحدة فعلية ولا جولة ثانية تلقائيًا) + سابقه v2.30.0 + دفعة 44 تشخيص السبب الجذري لرفض محول الجولة 3 (بوابتا Q1/Q2 + M3C-T29/M3C-T30 + بلا جولة تدريب جديدة) + سابقه v2.29.1 + دفعة 43 إصلاح خلل المراجعة المستقلة في بوابة الحصة (collect_only يتجاوز القراءة والبوابة بالكامل + M3C-T28) + سابقه v2.29.0 + دفعة 42 مراجعة الجاهزية + استكمال T3 النهائي بدفعة 41 (الذراعان 162+14 كاملتان والمقارنة t3-full بقواعد b39r — استهلاك 10.37 GPU-س — الالتزام 42c9960) + دفعة 40 (بدء T3 — لا تشغيل جزئي وتجهيز للجاهزية) + دفعة 39 (تصحيح بروتوكول تقييم Qwen3.8-27B: تنقية وسم إغلاق think اليتيم + إعادة حساب موحدة + مصفوفة v6) + المراجعة التصحيحية المستقلة b39r (أرقام التفكير لا تُحتسب نجاحًا — rescore-v4 + مصفوفة v7 + T41–T45 — Qwen3.8-27B ‏0.272 السابع — تصويب التاريخ 2026-12-13 قاهرة) + دفعة 38 (خطوة 12 ديسمبر: الجلسة العلاجية اكتملت training_pass=true + قياس Qwen3.8-27B + إيقاف اختبارات Qwen الصغيرة) + دفعة 36 حسم القرارات وتجهيز الجلسة العلاجية (D-15 وD-17 صادرا + النواة مجهزة 25/25 + الفحوص المتقادرة أصلحت) + دفعة 35 بيانات التدريب v0.2 جاهزة (KB-C + مزيج متوازن + عينة حرجة مجمّدة + KB-A) + دفعة 34 مراجعة العودة إلى المسار الأساسي + دفعة 32 استئناف التدريب الفعلي (إعدادات §9-8 + فصل عمليات مستقلة + استخراج أهداف LoRA + نقاط تحقق دورية + حكم training_pass) + دفعة 31 إصلاح مستقل لأسباب فشل Canary r1 (مسبار GC بتوقيع 5.20.2 + سير أدلة فاشل-مغلق + ذاكرة الأب قابلة للاختبار) + دفعة 30 مآل إعادة التشغيل الواحدة والحكم الصريح FAIL + دفعة 29 إعادة تشغيل Canary بالالتزام ed09fbb وإصلاح جراحي + دفعة 28 مراجعة d3a4f3c وإصلاح Gradient Checkpointing المغلق + دفعة 27 التشغيل المصلح 47544601370 بفشله الموثق وعلله الثلاث وإصلاحها + دفعة 26 تشغيل Canary الأول وإصلاحه + دفعة 25 اعتماد D-5 وعدة Canary + دفعة 24 إعادة تقييم الاستراتيجية + دفعة 23 قناة R3 + دفعة 22 إغلاق مراجعة R1 + دفعة 21 دخان R1 + دفعة 20 + بوابة G-M2/D-5 بالترتيب الإلزامي + صف M2 بالبوابات المصححة)",
          "v2.38.0" in road and "دفعة 52" in road and "المراجعة التصحيحية المستقلة للدفعة 51" in road and "B51-T10" in road and "IG-T19" in road and "v2.37.0" in road and "دفعة 51" in road and "إصلاحات مثبتة بالقياس" in road and "v2.36.0" in road and "دفعة 50" in road and "نتيجة الجولة الخامسة الفعلية" in road and "14.4834" in road and "51072748506" in road and "v2.35.0" in road and "دفعة 49" in road and "الجولة الخامسة" in road and "adapter-r8-v5" in road and "v2.34.0" in road and "دفعة 48" in road and "المراجعة التصحيحية المستقلة" in road and "M3C-T34" in road and "v2.33.0" in road and "دفعة 47" in road and "carry_thinking_fields" in road and "v0.4-grounded" in road and "C7_vram_within_14gb" in road and "لا تدريب جديد" in road and "v2.32.0" in road and "دفعة 46" in road and "50895095474" in road and "round_acceptance=false" in road and "4.79" in road and "لا جولة تدريب ثانية تلقائيًا" in road and "v2.31.0" in road and "دفعة 45" in road and "M3C-T31" in road and "think_capped_sample" in road and "400/2000" in road and "لا جولة ثانية تلقائيًا" in road and "v2.30.0" in road and "دفعة 44" in road and "M3C-T30" in road and "50812373188" in road and "v2.29.1" in road and "دفعة 43" in road and "M3C-T28" in road and "collect_only" in road and "v2.29.0" in road and "دفعة 42" in road and "v0.3" in road and "استكمال النهائي" in road and "t3-full" in road and "42c9960" in road and "10.37" in road and "دفعة 41" in road and "دفعة 40" in road and "b39r" in road and "دفعة 39" in road and "دفعة 38" in road and "دفعة 36" in road and "دفعة 35" in road and "دفعة 34" in road and "دفعة 32" in road and "دفعة 31" in road and "دفعة 30" in road and "دفعة 29" in road and "دفعة 28" in road and "دفعة 27" in road and "دفعة 26" in road and "دفعة 25" in road and "دفعة 24" in road and "دفعة 23" in road and "دفعة 22" in road and "دفعة 21" in road and "دفعة 20" in road and "دفعة 19" in road
          and "162/162" in road and "5fc4edc" in road
          and road.find("سرعة ← تكلفة ← دقة ← سلامة ← قابلية تحسين") != -1
          and "m2-selection-methodology-v2.md" in road)

    slog = read(SLOG)
    check("T-R11 sources-log §17 (دفعة 19 بتاريخه المصحح) و§18 (دفعة 20) يوثقان الأدلة بأرقامها (0.86 · 4.54 · 20.8 · 55.67 · ≥5.27 · 517)",
          "## 17. تحقق دفعة 19" in slog and "## 18. تحقق دفعة 20" in slog
          and all(s in slog for s in ("0.86 توكن/ث", "4.54", "20.8 GPU-س", "55.67", "≥5.27 توكن/ث", "517"))
          and "صُحح التاريخ بدفعة 20" in slog)

    b19 = read(B19)
    check("T-R12 تقرير دفعة 19 يغطي الأقسام الثمانية المطلوبة + تصحيحه المؤرخ لاحقًا بدفعة 20 (التاريخ والبوابات)",
          all(s in b19 for s in (
              "## 2. سبب تغيير المنهج", "## 3. معايير القبول والاستبعاد الرقمية",
              "## 4. حالة كل نموذج حاليًا", "## 5. نتائج القياس الفعلية ومصدر كل نتيجة",
              "## 6. حدود الاختبارات وما لم يثبت", "## 7. تقدير تكلفة التشغيل والموارد",
              "## 8. خطة الاختبار المرحلي التالية", "## 11. القرار المطلوب من المالك"))
          and "تصحيح مؤرخ لاحق (دفعة 20" in b19 and "2026-12-04 (UTC" in b19)

    b18 = read(B18)
    tsrc = read(os.path.join(SCRIPTS, "test_m2_batch18_review.py"))
    check("T-R13 تصحيح دفعة 18 مؤرخ (§9) واختبار المراجعة يغطي مجسات Jais فعليًا (T-65..T-68 بالمصدر)",
          "## 9. تصحيح مؤرخ" in b18 and "لم تشمل مجسات Jais الـ14" in b18
          and "think_leak" in b18 and all(f"T-6{i}" in tsrc for i in (5, 6, 7, 8))
          and "m2-probes-{JAIS32}" in tsrc)

    rb = read(RUNBOOK)
    check("T-R14 دليل التشغيل يشترط R1 قبل أي بطارية جديدة وبحد الفرز المصحح ≥5.27 توكن/ث وملف الأدوار المتعددة",
          "المرحلة R1" in rb and "لا تُطلق إلا لمن يجتاز R1" in rb and "m2-speed-smoke-v1.jsonl" in rb
          and "m2-speed-smoke-multiturn-v1.jsonl" in rb and "≥5.27 توكن/ث" in rb)

    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    if FAIL:
        for f in FAIL:
            print("  FAIL:", f)
        sys.exit(1)


if __name__ == "__main__":
    main()
