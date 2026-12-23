#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# m3_canary_jais32b.py — نواة التدريب لJais-3-32B على Kaggle T4×2 — الجلسة العلاجية
# =============================================================================
# (دفعة 36 — أمر المالك: اعتماد الجلسة العلاجية بتصميم §6 من تقرير الدفعة 34
#  كاملًا = حسم قرار المزيج المعلق بعد الانحدار الموثق بالدفعة 32. الجلسة
#  العلاجية: تدريب واحد من **أساس نظيف** (لا استئناف للمحول القديم ckpt-a@505)
#  على مزيج v0.2 المعتمد (سقف فئة 40% + اشتقاق حسابي بتفكير حقيقي + إحالة
#  طبية + حوار متعدد الأدوار) بأفق كوزيني مكتمل داخل الجلسة (250 خطوة = حقبة
#  واحدة من عينة 2000) وLR 1e-4، مع توسيع القياس: العينة الحرجة المجمّدة 20
#  حالة + فحص ذاتي خارج التوزيع + مؤشرات truncated_n وحيوية التفكير + إزالة
#  ازدواج الحكم training_pass/overall_pass. الأساس Jais-3-32B ثابت (ADR-0025)
#  وفلسفة النواة (الأطوار المستقلة · حارس GC · نقاط التحقق) كما بدفعة 32.)
#
# (دفعة 32 — أمر المالك: استئناف التدريب الفعلي لJais-3-32B (inception42/Jais-3-32B
#  — apache-2.0 — ADR-0025: الأساس الوحيد، لا إعادة توجيه ولا إعادة اختيار):
#  QLoRA NF4/FP16 على Kaggle T4×2 بإعدادات §9-8 المخففة r=8 α=16 dropout=0.05
#  وسياق 1024، بفصل حقيقي بين مرحلتي التدريب والتقييم بعمليات مستقلة.)
#
# هيكل الأطوار (دفعة 32 — العلاج المعماري الموثق بدفعة 31 §6 يُنفَّذ هنا):
#   --phase all (السائق، الافتراضي): توثيق البيئة/الترخيص/التنزيل/القياس القبلي
#     ثم إطلاق عمليات بنات مستقلة واحدة تلو الأخرى — **لا يستورد torch إطلاقًا**
#     فلا يملك سياق CUDA ولا يحتجز ذاكرة GPU أبدًا (عائلة accelerate#973/
#     transformers#21094/#31479 التي قتلت القياس البعدي في التشغيل 4757602412).
#   --phase train (ابن التدريب): تحميل الأساس + استخراج أهداف LoRA من تعريف
#     النموذج الفعلي + حلقة تدريب بنقاط تحقق دورية كاملة للاستئناف + حفظ
#     المحول — ثم **تنتهي العملية بالكامل** فتحرَّر كل ذاكرتها بانتهائها
#     (لا الاعتماد على empty_cache وحده — أمر المالك نصًا).
#   --phase resume-verify (ابن إثبات الاستئناف): عملية باردة مستقلة تحمّل نقطة
#     التحقق الأخيرة (أساس + محول + محسّن + مجدول + خطوة) وتنفذ خطوتي محسّن
#     فعليًا وتتحقق من استمرار العداد وحدود الخسائر وتغير الأوزان.
#   --phase eval (جلسة تقييم مستقلة): عند تعذر التقييم داخل جلسة التدريب
#     (أمر المالك: جلسة Kaggle مستقلة بدل تحميل نموذج ثانٍ فوق ذاكرة محتجزة).
#
# القواعد النافذة (لا تنتهك):
#   - ADR-0024/ADR-0025: النموذج محسوم (Jais-3-32B وحيدًا) — البديل Qwen3.8-27B
#     لا يُفعَّل إلا عبر شجرة §9-8 بعد محاولة عملية موثقة بهذا الإعداد.
#   - فصل صارم: بيانات التدريب تستثني كل نصوص/معرفات البطارية والمجسات —
#     تحقق برمجي (m3_canary_lib.exclusion_violations) يفشل مغلقًا.
#   - D-11: مجاني حصرًا — لا أسرار في هذه النواة إطلاقًا (R-35): المستودع
#     يُستنسخ عامًا بلا توكن والنموذج عام من HF بلا توكن والرفع إلى مستودع
#     الأوزان يتم في بيئة السير (لا هنا).
#   - ADR-0013: كل الطوابع UTC.
#   - قانون عدم فقد المراحل: كل دليل جزئي يُكتب فورًا على القرص (كتابة تدريجية
#     بقراءة-تعديل-كتابة تعمل عبر العمليات المختلفة) — الفشل يُوثق ثم يُرفع.
#   - قانون أسماء الأدلة (دفعة 32): أدلة هذه الجولة بأسماء جديدة -v1 لا تلمس
#     أدلة التشغيلات السابقة (train-jais-32b-qlora-r8-t4x2-v1.json) — لا حذف
#     ولا استبدال لأي دليل سابق (أمر المالك).
#
# الإعدادات المعتمدة (§9-8 — الإعادة الواحدة بمحرفات أخف + أمر المالك دفعة 32):
#   NF4 + double-quant · compute FP16 (T4 لا تدعم bf16) · LoRA r=8 α=16
#   dropout=0.05 · سياق 1024 · باتش 1 × تراكم 8 · AdamW8bit lr=2e-4 warmup=20
#   cosine · قص تدرجات 1.0 · Gradient Checkpointing بالتوقيع الموثق ل
#   transformers 5.20.2 (دفعة 31: تفعيل بالوسائط الموثقة ثم حقن المسبار في
#   السمة _gradient_checkpointing_func بعد التفعيل) · أهداف LoRA مستخرجة من
#   تعريف النموذج الفعلي وقت التحميل (mlib.extract_lora_targets — لا أسماء
#   مفترضة: فشل مغلق إن خرج الاستخراج فارغًا) · نقاط تحقق دورية كل 50 خطوة
#   (وبفاصل زمني أدنى 15د) في دليلين متناوبين بمؤشر latest — كل حالة
#   الاستئناف (محول + محسّن + مجدول + خطوة + ترتيب بيانات + RNG) محفوظة.
#   الزمن هو الحاكم لا سقف 500 خطوة ولا سقف Canary القديم (أمر المالك دفعة 32):
#   سقف تدريبي 340د داخل ميزانية جلسة 510د، ونقاط التحقق تتيح الاستكمال في
#   جلسات لاحقة.
#
# التشغيل (منسّق الدفع scripts/kaggle/m3_canary_push_run.py يدفع هذه النواة كما هي
# إلى جلسة Kaggle GPU T4×2 مع الإنترنت مفعّلًا — أو يدويًا: Kaggle → New Notebook
# → File → Import Script → فعّل T4×2 والإنترنت → Run All):
# =============================================================================
# مراجع دفعات الإصلاح المحفوظة في هذا الملف (لا تُنزع — هي عقد مُختبر):
#   دفعة 26: معالجة رفض قالب التفكير بأي صنف استثناء (mlib.apply_chat_template_pair).
#   دفعة 27: استدعاء وضع training قبل الحلقة (تفعيل اختصار التنشيطات) + وضع
#             eval قبل فحص التوليد + بطاقة base_model بمعرف المستودع.
#   دفعة 28: حارس GC المغلق + دليل gc_proof + حماية backward من OOM + تصحيح
#             البطاقة لكلا الشكلين بتحقق مقروء.
#   دفعة 29: استيراد torch.utils.checkpoint على مستوى الوحدة (لا تظليل محلي).
#   دفعة 31: تفعيل GC بالوسائط الموثقة حرفيًا + حقن المسبار في السمة بعد
#             التفعيل (mlib.inject_gc_probe) + تسلسل تحرير الذاكرة الموثق.
# =============================================================================

# ------------- الإعدادات (دفعة 51 — تجهيز الجولة 6: إصلاح C7 + v0.5-grounded) -------------
# (دفعة 51 — أمر المالك): (1) إصلاح C7 المُسبب لرفض الجولة 5 (ذروة GPU1
#  14.4834 > 14.0): expandable_segments قبل استيراد torch + توازن auto
#  (المُقاس فعليًا على Kaggle: 11.07/13.19GB ذروة — الميزانية الصريحة
#  رُفضت بعد القياس لأن تحميلها فشل) — وأسوأ الحالة يقيسه مسبار B51؛
#  (2) مزيج v0.5-grounded (1184 سجلًا: مجموعات جزئية متسلسلة علاج انزلاق
#  M2P-01 · صيغ استدلال مدورة علاج التلوث الأسلوبي · 200 سجل إنجليزي علاج
#  انحدار Q4 · BMI بفئات WHO · توزيع بنسب وغرامات · 50 سجلًا طبيًا لإطار
#  M2P-10) بأسماء أدلة v6 جديدة لا تمس أدلة الجولات السابقة أبدًا —
#  الجولة السادسة لا تُطلق إلا بأمر المالك بعد تجدد الحصة 2026-12-26.
# (دفعة 49 — الجولة 5، محفوظ للسياق): الجولة 5 رُفضت رسميًا على بوابتين
#  (C7 VRAM وأبواب Q1/Q2/Q4/Q5) وأدلتها محفوظة (729ebf7).
# (دفعة 49 — أمر المالك للجولة الخامسة): تفعيل مزيج v0.4-grounded (973 سجلًا
#  كلها بتفكير حقيقي مؤرّض مشتق برمجيًا من لقطات المراجع الفعلية
#  alkemos-aws@64e991cb — دفعة 47) في إعداد الجولة الخامسة بعد التحقق من
#  بصماته وسلامة فصله الصارم عن مجموعات التقييم المحمية (بما فيها الأجوبة
#  المرجعية الـ162 بحقل expected — حماية دفعة 48)، مع تقوية M3C-T34 لتغطية
#  كل الأجوبة الـ162 لا عينة واحدة. أسماء أدلة الجولة 5 الجديدة (v5) لا
#  تمس أدلة الجولات السابقة أبدًا (قانون أسماء الأدلة) ووسوم القياس
#  before-base-v6/after-v5 جديدة كذلك. كل بوابات الجودة باقية بلا خفض أي
#  معيار: الأركان الميكانيكية السبعة (C1-C6 + C7_vram_within_14gb — سقف
#  VRAM 14GB يرفض الجولة فعليًا بخطوة 12) وبوابة الجودة Q1-Q6 وبوابة الحصة
#  الحية 8.75س والأساس النظيف والفصل الصارم — وأي إخفاق حرج يوقف الجولة
#  ويوثق سببه (لا تجاوز بوابة ولا تخفيض معيار ولا مساس ببيانات التقييم).
# (دفعة 45 — أمر المالك للجولة 4، محفوظ للسياق): اعتماد Jais-3-32B وإعدادات التدريب
#  المجربة نفسها كأساس، مع معالجة مشكلة سجلات التفكير الفارغة بأقل تعديل
#  ضروري ومدعوم بالأدلة: الخيار «أ» من معالجة الدفعة 44 المقترحة — سقف حصة
#  السجلات الفارغة التفكير في عينة التدريب ≤ 20% (كانت 47.9% = 958/2000 في
#  الجولة 3 فدُرّب النموذج على إغلاق التفكير فورًا — 20/20 بطارية و4/4 مجسات
#  تبدأ خامها بوسم الإغلاق ووسيط الخام 3398→219 — M3C-T30). التنفيذ عبر
#  mlib.think_capped_sample على المجموعة نفسها بلا أي مساس لبيانات v0.3
#  المجمّدة (بصمات MANIFEST باقية) وبقاء كل بوابة تقييم كما هي بلا خفض أي
#  معيار (Q1-Q6 هي نفسها اختبارات الانحدار الحرجة).
# (دفعة 42 — مراجعة جاهزية التدريب بأمر المالك): مدخلات الجولة الجديدة وحدها
#  تغيرت — (أ) مزيج v0.3 المسدد لفجوات T3 المقيسة (سياسات ودروع + إعادة حساب
#  بعد تغيير + شرح مفاهيمي + أداة JSON — 5,562 سجلًا بسقف فئة 25.2% وفصل صارم
#  وبصمات MANIFEST فاشلة-مغلقة)، و(ب) أسماء أدلة كل جولة جديدة لا تمس
#  أدلة الجولات السابقة أبدًا (قانون أسماء الأدلة — لا حذف ولا استبدال)،
#  و(ج) بوابة قبول جودة الجولة (mlib.quality_acceptance) صارت حاكمة:
#  round_acceptance = training_pass (الأركان الميكانيكية) AND جودة القياس
#  قبل/بعد (صفر تراجع رقمي/حكم/سلامة/لغة + صفر بتر + صفر غياب إجابة) —
#  أي تراجع جودة يرُفض محول الجولة والدليل والمحول محفوظان (لا فقد أدلة).
#  فلسفة النواة (الأطوار المستقلة · حارس GC · نقاط التحقق · الأساس النظيف)
#  والإعدادات المعتمدة §6-ب كما هي بلا مساس، والأساس Jais-3-32B ثابت (ADR-0025).
MODEL_REPO = "inception42/Jais-3-32B"        # الأساس الوحيد (ADR-0025) — apache-2.0
LICENSE_ALLOWED = ("apache-2.0",)             # ADR-0011/ADR-0022 — فشل مغلق قبل أي تنزيل
LORA_R, LORA_ALPHA, LORA_DROPOUT = 8, 16, 0.05   # §9-8 + أمر المالك: r=8 α=16 dropout=0.05
# LORA_TARGET: لا قائمة مفترضة — تُستخرج من تعريف النموذج الفعلي وقت التحميل
# (mlib.extract_lora_targets) — أمر المالك: «استخرج أسماء طبقات LoRA من تعريف
# النموذج الفعلي، وعدم افتراض أسماء غير مثبتة» (فشل مغلق إن خرج فارغًا).
COMPUTE_DTYPE = "float16"                     # T4 لا تدعم bf16 (§1.2 — عتاد حاسم)
DATASET_VERSION = "v0.5-grounded"                # (دفعة 51 — تجهيز الجولة 6 بأمر المالك: علاج جذور فشل الجولة 5 في بنية البيانات) 1184 سجلًا (مجموعات جزئية متسلسلة + صيغ مدورة + 200 سجل إنجليزي + BMI بفئات WHO + توزيع بنسب وغرامات + 50 سجلًا طبيًا) — بصمات MANIFEST (الشكل المتداخل files) فاشلة-مغلقة عبر mlib.verify_dataset_manifest — المزيجان المعتمدان سابقًا v0.4-grounded (الجولة 5) وv0.3 محفوظان لم يُمَسا
N_TRAIN_RECORDS = 2000                        # عينة التدريب (بلا أي معرف بطارية/مجس) — سقف الحجم؛ المزيج v0.5-grounded كله 1184 سجلًا فتُعاد المجموعة كاملة حتميًا (think_capped_sample: n ≥ المجموعة → إعادتها كاملة) وصفر سجلات فارغة التفكير
MAX_EMPTY_THINK_FRAC = 0.2                    # (دفعة 45) سقف حصة السجلات الفارغة التفكير في العينة (كانت 47.9% بالجولة 3 — السبب الجذري الموثق M3C-T30) — تُفرض عبر mlib.think_capped_sample
TARGET_OPT_STEPS = 250                        # (دفعة 36) أفق كوزيني مكتمل داخل الجلسة (كان 3000) — الأفق ثابت 250 خطوة محسّن بمعزل عن حجم المزيج: مع عينة 2000 (الجولات 3/4) يعادل حقبة واحدة (2000÷8=250) ومع مزيج v0.5-grounded كامله (1184 سجلًا بدفعة 51) يعادل ~1.69 حقبة (250×8=2000 زيارة سجل) — خطة §6-ب
THERAPEUTIC_CLEAN_BASE = True                 # أساس نظيف حصرًا — يُرفض أي مصدر استئناف قبل بدء التدريب (لا استئناف لمحول جولة سابقة) — خطة §6-ب
TRAIN_TIME_CAP_MIN = 340                      # سقف زمن تدريبي داخل ميزانية الجلسة
TRAIN_TAIL_RESERVE_MIN = 80                   # احتياطي نهاية الجلسة (استئناف-إثبات + تقييم + ختام)
MIN_OPT_STEPS_FOR_SUCCESS = 100               # أقل عدد خطوات يُقبل لركن «تدريب فعلي»
MICRO_BS, GRAD_ACCUM = 1, 8                   # باتش 1 مع تراكم 8 (فعّال 8)
LR, WARMUP_STEPS = 1e-4, 20                   # LR 1e-4 (فرضية H1 — خطة §6-ب ثابتة في الجولة 3) · cosine · warmup 20
CTX = 1024                                    # §9-8: سياق 1024 (الإعدادات المخففة)
GRAD_CLIP = 1.0
# (دفعة 51 — مراجعة بعد القياس الفعلي بنواة B51 على Kaggle): إصلاح C7
# المُثبت بالقياس هو expandable_segments + توازن auto (بدل ميزانية أوزان
# صريحة): ذراع الميزانية الصريحة {0:10.25, 1:8.75} (=19GiB) فشل تحميله
# أصلًا (bnb: modules dispatched on CPU) لأن المجموع دون احتياج النموذج،
# بينما auto + expandable_segments قاس فعليًا على Kaggle T4×2 ببيانات
# v0.5-grounded (8 خطوات · صفر OOM): ذروة السير 11.07/13.19GB تحت سقف
# 14.0 بهامش 0.81 (الجولة 5 بلا expandable_segments: 11.34/14.48 = رفض)
# — الفجوة 1.29GB هي أثر تجزئة المخصص الكاش التي يقلصها expandable_segments.
# أسوأ الحالة (أطول السجلات) يقيسها مسبار auto-longmax في نواة B51 قبل
# أي جولة سادسة (لا تُقبل الجولة بلا قياس أسوأ الحالة).
# (دفعة 36 — خطة §6-ج-2) حالات القياس قبل/بعد صارت العينة الحرجة المجمّدة 20
# حالة من البطارية — تُحمّل من ملف التجميد وتُربط ببصمة البطارية فاشل-مغلقًا
# (لم تعد قائمة يدوية من حالتين — توسيع القياس البعدي من 4 نقاط إلى 24).
CRITICAL_SAMPLE_REL = "evaluation/critical-sample-v1.json"
EVAL_PROBE_IDS = "M2P-01,M2P-10"              # المجسان الحاسمان في قرار D-5 (ADR-0024)
OOD_PROBE_IDS = "M2-OOD-01,M2-OOD-02"         # (دفعة 36 — خطة §6-ج-3) فحص ذاتي خارج التوزيع — يُقاس قبل/بعد إلى جنب الفحص القائم داخل التوزيع
OOD_PROBES_REL = "evaluation/m2/m2-ood-selfcheck-v1.jsonl"   # أصل مستقل بمعرفات غرضها ood-selfcheck-only (نمط عزل الأصول)
EVAL_MAX_TOKENS = 2048                        # بروتوكول الفئة ≥2048 (موحد)
EVAL_N_CTX = 4096
CKPT_EVERY_STEPS = 50                         # نقطة تحقق دورية كل 50 خطوة محسّن
CKPT_MIN_INTERVAL_MIN = 15                    # وبفاصل زمني أدنى (لا إفراط إدخال/إخراج)
RESUME_VERIFY_STEPS = 2                       # خطوتا محسّن فعليتان في إثبات الاستئناف
TIME_BUDGET_MIN = 510                         # ميزانية الجلسة الكلية (8.5 ساعات)
EVID_NAME = "train-jais-32b-qlora-r8-t4x2-v6.json"     # (دفعة 51) دليل الجولة 6 المجهزة — اسم جديد لا يمس أدلة v1/v2-therapeutic/v3/v4/v5 أبدًا
TRAIN_LOG_NAME = "train-jais-32b-r8-v6-training-log.jsonl"
ADAPTER_DIR_NAME = "adapter-r8-v6"           # (دفعة 51) محول الجولة 6 المجهزة (أدلة الجولات السابقة باقية لم تُمس)
EVAL_TAG_BEFORE = "before-base-v7"            # (دفعة 51) وسم قياس جديد (لا يستبدل ملفات قبلية قديمة — before-base-v6 كانت وسوم الجولة 5)
EVAL_TAG_AFTER = "after-v6"
CKPT_A, CKPT_B = "ckpt-a", "ckpt-b"           # دليلان متناوبان + مؤشر ckpt-latest.json (لا حذف أبدًا)
# -----------------------------------------------------------------------------

import argparse  # noqa: E402
import glob  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402

T0 = time.time()
OUT = "/kaggle/working/canary-out"
EVID = os.path.join(OUT, EVID_NAME)
TRAIN_LOG = os.path.join(OUT, TRAIN_LOG_NAME)
REPO = "/tmp/AlkemosAI"
LOCAL_MODEL = "/tmp/jais32b-local"            # دليل محلي: ملفات صغيرة + روابط رمزية للشرائح
SHARD_DIRS = []                                # مواقع الشرائح الفعلية (تُنظف في الختام)


# ---------------- اختيار الطور (دفعة 32): الفصل الحقيقي بين المراحل -----------
def _phase_from_argv(argv):
    """طور التشغيل من argv قبل أي استيراد ثقيل — السائق (all) لا يستورد torch قط."""
    if "--phase" in argv:
        i = argv.index("--phase")
        if i + 1 < len(argv) and argv[i + 1] in ("all", "train", "resume-verify", "eval"):
            return argv[i + 1]
    return "all"


PHASE = _phase_from_argv(sys.argv[1:])
RESUME_DIR = None
DEADLINE = T0 + TIME_BUDGET_MIN * 60.0

if PHASE != "all":
    # عمليات الابن (train/resume-verify/eval): الاستيرادات الثقيلة هنا على مستوى
    # الوحدة داخل حارس الطور — السائق (all) لا يصل إلى هذا المسار إطلاقًا فلا
    # يملك سيContext CUDA يحتجز الذاكرة (الفصل الحقيقي — دفعة 32).
    # (دفعة 51 — إصلاح C7 رقم 1): شرائح قابلة للتوسيع للمخصص قبل استيراد
    # torch — تقلص تجزئة المخصص الكاش (فجوة السير/torch الموثقة 1.93GB
    # على GPU1 بالجولة 5) — setdefault فقط (لا يطمس اختيار مستخدم صريحًا).
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF",
                           "expandable_segments:True")
    import torch  # noqa: E402
    # (دفعة 29 — إصلاح علّة التشغيل 47582834631: استيراد torch.utils.checkpoint
    # داخل دالة كان يظلل torch نطاقًا محليًا فينفجر torch.float16 بUnboundLocalError
    # قبل أي تحميل — الاستيراد هنا على مستوى الوحدة حيث ينتمي. دفعة 31: يبقى
    # حارس عقد على مستوى الوحدة: هذه هي الدالة التي يبنيها transformers داخليًا
    # partial(checkpoint, **kwargs) في السمة _gradient_checkpointing_func.)
    import torch.utils.checkpoint  # noqa: E402
    import transformers  # noqa: E402
    import peft  # noqa: E402
    import bitsandbytes as bnb  # noqa: E402


def remaining_min():
    return (DEADLINE - time.time()) / 60.0


def step(msg):
    print(f"\n{'=' * 70}\n== {msg}\n{'=' * 70}", flush=True)


def run(cmd, cwd=None, check=True, shell=False):
    print(f"$ {cmd if isinstance(cmd, str) else ' '.join(map(str, cmd))}", flush=True)
    r = subprocess.run(cmd, cwd=cwd, check=False, shell=shell)
    if check and r.returncode != 0:
        raise RuntimeError(f"فشل الأمر (رمز {r.returncode}): {cmd}")
    return r


# ------------------------- الدليل التدريجي (عبر العمليات) ---------------------
def load_evidence():
    """قراءة دليل الجولة من القرص (قراءة-تعديل-كتابة تعمل عبر العمليات المختلفة)."""
    data = None
    if os.path.exists(EVID):
        try:
            with open(EVID, encoding="utf-8") as f:
                data = json.load(f)
        except ValueError:
            data = None
    if not isinstance(data, dict):
        data = {}
    data.setdefault("kernel",
                    "T2 — التدريب الفعلي المُستأنف لJais-3-32B · QLoRA r=8 · سياق 1024 "
                    "على Kaggle T4×2 (دفعة 32 — أمر المالك)")
    data.setdefault("spec_ref",
                    "ADR-0025 (الأساس الوحيد) · أمر المالك (دفعة 32) · §9-8 (r=8 · سياق 1024)")
    data.setdefault("model_repo", MODEL_REPO)
    data.setdefault("stages", {})
    data.setdefault("failure", None)
    return data


def write_evidence(ev):
    ev["phase"] = PHASE
    ev["elapsed_min"] = round((time.time() - T0) / 60, 1)
    ev["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    os.makedirs(OUT, exist_ok=True)
    with open(EVID, "w", encoding="utf-8") as f:
        json.dump(ev, f, ensure_ascii=False, indent=1)


def save_evidence(stage=None, more=None, failure=None):
    """قانون عدم فقد المراحل: كل دليل جزئي يُكتب فورًا (كتابة تدريجية)."""
    ev = load_evidence()
    if stage:
        ev["stages"][stage] = (ev["stages"].get(stage) or {})
        if more:
            ev["stages"][stage].update(more)
    if failure is not None:
        ev["failure"] = failure
    write_evidence(ev)
    return ev


def nvidia_free_gib():
    """الذاكرة الحرة لكل GPU عبر nvidia-smi — لا تنشئ سياق CUDA (آمنة للسائق)."""
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=index,memory.free",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=30)
        free = {}
        for line in out.stdout.strip().splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == 2:
                try:
                    free[int(parts[0])] = round(float(parts[1]) / 1024, 2)
                except ValueError:
                    continue
        return free
    except Exception:
        return {}


class VramMonitor(threading.Thread):
    """ذروة VRAM لكل GPU من nvidia-smi (على مستوى النظام — يشمل العمليات البنات)."""

    def __init__(self, interval=5):
        super().__init__(daemon=True)
        self.interval = interval
        self.peaks = {}
        self._stop = threading.Event()

    def reset(self):
        self.peaks = {}

    def run(self):
        while not self._stop.is_set():
            try:
                out = subprocess.run(
                    ["nvidia-smi", "--query-gpu=index,memory.used",
                     "--format=csv,noheader,nounits"],
                    capture_output=True, text=True, timeout=20)
                for line in out.stdout.strip().splitlines():
                    parts = [p.strip() for p in line.split(",")]
                    if len(parts) == 2 and parts[1].isdigit():
                        i, mb = int(parts[0]), float(parts[1])
                        self.peaks[i] = max(self.peaks.get(i, 0.0), mb)
            except Exception:
                pass
            self._stop.wait(self.interval)

    def stop(self):
        self._stop.set()


vram = VramMonitor()
if PHASE == "all":
    vram.start()


def ensure_repo():
    """استنساخ المستودع العام (بلا توكن — R-35) وإعادة مسارات الاستيراد — مشترك
    بين السائق والأبناء (الابن يُطلق بعد استنساخ السائق فيعيد استعماله)."""
    if not os.path.isdir(os.path.join(REPO, ".git")):
        if os.path.exists(REPO):
            shutil.rmtree(REPO)
        run(["git", "clone", "--depth", "1",
             "https://github.com/muscleshubfit-cpu/AlkemosAI.git", REPO])
    repo_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                              capture_output=True, text=True).stdout.strip()
    for p in (os.path.join(REPO, "scripts"),
              os.path.join(REPO, "scripts", "kaggle")):
        if p not in sys.path:
            sys.path.insert(0, p)
    return repo_sha


def install_stack():
    """تثبيت عدة التدريب (نسخ مثبتة تُوثق) — من السائق قبل إطلاق الأبناء."""
    run([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir",
         "transformers", "peft", "bitsandbytes", "accelerate"])


VERSIONS_PROBE = (
    "import json, sys, torch, transformers, peft\n"
    "import bitsandbytes as bnb\n"
    "info = {'torch': torch.__version__, 'transformers': transformers.__version__,\n"
    "        'peft': peft.__version__, 'bitsandbytes': bnb.__version__,\n"
    "        'cuda_available': torch.cuda.is_available(),\n"
    "        'n_gpus': torch.cuda.device_count()}\n"
    "print(json.dumps(info))\n"
    "sys.exit(0 if torch.cuda.is_available() and torch.cuda.device_count() >= 1 else 3)\n"
)


def record_versions():
    """توثيق إصدارات المكتبات الفعلية عبر عملية قصيرة — السائق لا يستورد torch
    قط (لا سياق CUDA له أبدًا — دفعة 32) والتحقق من توفر GPU فاشل-مغلق."""
    r = subprocess.run([sys.executable, "-c", VERSIONS_PROBE],
                       capture_output=True, text=True, timeout=600)
    print(r.stdout.strip(), flush=True)
    if r.returncode != 0:
        raise RuntimeError(
            f"لا GPU متاحة أو فشل استيراد العدة (رمز {r.returncode}) — "
            "النواة صُممت لجلسة GPU T4×2: " + (r.stderr or "")[:300])
    versions = json.loads(r.stdout.strip().splitlines()[-1])
    save_evidence("versions", versions)
    print(json.dumps(versions, indent=1))
    return versions


# ----------------------- الترخيص والتنزيل (مشترك مع طور eval) ----------------
def verify_license_and_download():
    """تحقق حي من الترخيص (فاشل-مغلق قبل أي تنزيل) + شجرة الملفات + تنزيل موزَّع
    على نقاط التركيب (استئناف -C - وتحقق حجم حرفي لكل شريحة) — كما في دفعات 25+."""
    _mlib()  # المكتبة الصرفة (json/os/re حصرًا — بلا torch) — آمنة هنا وفي السائق
    import urllib.request
    step("تحقق حي للترخيص ثم جلب شجرة الملفات والأحجام (قراءة-فقط)")
    api = json.loads(urllib.request.urlopen(
        urllib.request.Request(f"https://huggingface.co/api/models/{MODEL_REPO}",
                               headers={"User-Agent": "AlkemosAI-canary"}), timeout=60).read())
    tags = [t.split(":", 1)[1] for t in api.get("tags", []) if t.startswith("license:")]
    license_ok = any(t.lower() in LICENSE_ALLOWED for t in tags)
    model_revision = api.get("sha")
    if not license_ok:
        raise RuntimeError(f"فشل تحقق الترخيص الحي: {tags} — المسموح {LICENSE_ALLOWED} حصرًا")
    tree = json.loads(urllib.request.urlopen(
        urllib.request.Request(f"https://huggingface.co/api/models/{MODEL_REPO}/tree/main",
                               headers={"User-Agent": "AlkemosAI-canary"}), timeout=60).read())
    files = {f["path"]: f.get("size", 0) for f in tree
             if f["type"] == "file" and not f["path"].endswith(
                 (".png", ".gitattributes", ".md"))}
    shards = {p: s for p, s in files.items() if p.endswith(".safetensors") and p != "model.safetensors.index.json"}
    small = {p: s for p, s in files.items() if p not in shards}
    total_bytes = sum(files.values())
    print(f"الترخيص: {tags} · revision: {model_revision} · "
          f"{len(shards)} شريحة ({total_bytes / 1024**3:.1f}GB إجمالًا)")
    save_evidence("license_and_tree", {
        "license_tags": tags, "revision": model_revision,
        "n_shards": len(shards), "total_bytes": total_bytes,
        "files": {p: s for p, s in small.items()},
    })
    if os.path.isdir(LOCAL_MODEL) and all(
            os.path.exists(os.path.join(LOCAL_MODEL, os.path.basename(p)))
            and os.path.getsize(os.path.join(LOCAL_MODEL, os.path.basename(p))) == s
            for p, s in shards.items()):
        print("الأوزان موجودة كاملة محليًا (استئناف جلسة) — لا إعادة تنزيل")
        save_evidence("download", {"resumed_existing": True, "bytes": total_bytes})
        return
    mounts = {}
    for m in ("/tmp", "/kaggle/tmp", "/kaggle/working"):
        if os.path.isdir(m):
            mounts[m] = shutil.disk_usage(m).free
    step("تنزيل الأوزان (استئناف -C - وتحقق حجم حرفي لكل شريحة)")
    plan, why_not = mlib.spread_plan(shards, mounts)
    if not plan:
        raise RuntimeError(f"تعذر توزيع الأوزان على القرص: {why_not} — "
                            f"المتاح: { {m: f'{v/1024**3:.1f}GB' for m, v in mounts.items()} }")
    os.makedirs(LOCAL_MODEL, exist_ok=True)
    dl_t0, dl_stats, dl_bytes = time.time(), [], 0
    for name in sorted(files):
        url = f"https://huggingface.co/{MODEL_REPO}/resolve/main/{name}"
        dst_dir = plan.get(name, LOCAL_MODEL) if name in shards else LOCAL_MODEL
        os.makedirs(dst_dir, exist_ok=True)
        actual = os.path.join(dst_dir, os.path.basename(name))
        link = os.path.join(LOCAL_MODEL, os.path.basename(name))
        t1 = time.time()
        for attempt in range(4):
            run(["curl", "-sL", "--retry", "4", "--retry-delay", "5", "-C", "-",
                 "-o", actual, url], check=False)
            got = os.path.getsize(actual) if os.path.exists(actual) else 0
            if got >= files[name]:
                break
            print(f"تنزيل ناقص ({got} من {files[name]}) — إعادة {attempt + 1}/4")
        if os.path.getsize(actual) != files[name]:
            raise RuntimeError(f"تعذر استكمال {name} ({os.path.getsize(actual)}/{files[name]})")
        if not os.path.exists(link):
            os.symlink(actual, link)
        if name in shards:
            SHARD_DIRS.append(dst_dir)
            dl_bytes += files[name]
            dl_stats.append({"file": name, "bytes": files[name], "s": round(time.time() - t1, 1)})
    dl_s = round(time.time() - dl_t0, 1)
    save_evidence("download", {
        "bytes": dl_bytes, "seconds": dl_s,
        "mb_per_s": round(dl_bytes / 1024**2 / dl_s, 1) if dl_s else None,
        "shards": dl_stats, "spread_plan": {k: v for k, v in plan.items()},
    })
    print(f"نُزّل {dl_bytes / 1024**3:.1f}GB في {dl_s / 60:.1f} دقيقة")


def frozen_eval_case_ids():
    """(دفعة 36 — خطة §6-ج-2) معرفات القياس قبل/بعد من العينة الحرجة المجمّدة.

    تُحمّل من ملف التجميع وتُربط ببصمة البطارية فاشل-مغلقًا — أي انحراف بين
    البطارية الفعلية وبصمة التجميد يوقف الجلسة قبل أي GPU (العينة فقدت
    مرساتها). الربط يُوثق في الدليل."""
    _mlib()
    ids, binding = mlib.frozen_critical_ids(
        os.path.join(REPO, CRITICAL_SAMPLE_REL),
        os.path.join(REPO, "evaluation", "alkemos-eval-v0.jsonl"))
    save_evidence("critical_sample_binding", binding)
    print(f"العينة الحرجة المجمّدة: {len(ids)} حالة مربوطة بالبطارية "
          f"(بصمة مطابقة — فشل مغلق عند أي انحراف)")
    return ids


def run_battery_eval(tag, adapter=None, max_gib=None, out_subdir=None):
    """تشغيل عدّاء البطارية كعملية مستقلة (قياس قبلي/بعدي بنفس الفحوص v2.2).

    (دفعة 36 — خطة §6-ج): الحالات = العينة الحرجة المجمّدة (لا قائمة يدوية)،
    والمجسات = المجسان الحاسمان + فحصا OOD عبر ملف مدمج يُكتب في مخرجات
    الجلسة (الأصلان المجمدان لا يُمسان ويوثق الدليل بصمتيهما)."""
    _mlib()
    out_dir = os.path.join(OUT, out_subdir or tag.split("-")[0])
    case_ids = ",".join(frozen_eval_case_ids())
    merged_probes = os.path.join(OUT, "probes-merged-therapeutic.jsonl")
    merge_report = mlib.merge_probes_files(
        os.path.join(REPO, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"),
        os.path.join(REPO, OOD_PROBES_REL), merged_probes)
    save_evidence("probes_merge", merge_report)
    cmd = [sys.executable, "scripts/m2_run_battery.py",
           "--channel", "transformers", "--model", LOCAL_MODEL,
           "--trust-remote-code", "--load-4bit"]
    if adapter:
        cmd += ["--adapter", adapter]
    if max_gib:
        # (دفعة 31 — الميزانية محسوبة من الذاكرة الحرة المقيسة بعد انتهاء عملية
        # التدريب بالكامل: التخطيط مطابق للمتاح فعلًا لا قيمة ثابتة فوق المحتجز)
        cmd += ["--max-gpu-gib", max_gib]
    cmd += ["--case-ids", case_ids, "--probe-ids",
            f"{EVAL_PROBE_IDS},{OOD_PROBE_IDS}",
            "--probes-file", merged_probes,
            "--max-tokens", str(EVAL_MAX_TOKENS), "--n-ctx", str(EVAL_N_CTX),
            "--out-dir", out_dir, "--tag", tag]
    print(f"$ {' '.join(cmd)} (cwd={REPO})", flush=True)
    return subprocess.run(cmd, cwd=REPO), out_dir


# ============================================================================
# أبناء التدريب: الأدوات المشتركة (تعمل داخل عمليات train/resume-verify فقط)
# ============================================================================

def training_settings():
    """بصمة إعدادات التدريب — تُحفظ في نقطة التحقق ويُطابَق عند الاستئناف (فشل مغلق).
    (دفعة 36: dataset ضمن البصمة — لا خلط مزيج بيانات عبر الجلسات أبدًا.)"""
    return {"lora_r": LORA_R, "lora_alpha": LORA_ALPHA, "lora_dropout": LORA_DROPOUT,
            "ctx": CTX, "lr": LR, "warmup": WARMUP_STEPS,
            "grad_accum": GRAD_ACCUM, "micro_bs": MICRO_BS,
            "target_opt_steps": TARGET_OPT_STEPS, "model_repo": MODEL_REPO,
            "n_train_records": N_TRAIN_RECORDS, "dataset": DATASET_VERSION}


def load_model_for_training():
    """تحميل الأساس NF4/FP16 + تفعيل GC بتوقيع 5.20.2 الموثق + حقن المسبار +
    استخراج أهداف LoRA من تعريف النموذج الفعلي + تركيب العدة r=8.

    مشترك بين عملية التدريب وعملية إثبات الاستئناف — مصدر واحد للحقيقة."""
    _mlib()
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from peft import LoraConfig, get_peft_model
    from m2_run_battery import from_pretrained_any_dtype
    bnb_cfg = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                 bnb_4bit_compute_dtype=torch.float16,
                                 bnb_4bit_use_double_quant=True)
    load_t0 = time.time()
    tok = AutoTokenizer.from_pretrained(LOCAL_MODEL, trust_remote_code=True)
    # (دفعة 51 — بعد القياس): auto + expandable_segments هو الإصلاح المُثبت —
    # لا ميزانية صريحة (ذراع الميزانية رفض تحميله: مجموع 19GiB دون احتياج
    # النموذج — القياس: auto+expandable = 11.07/13.19GB ذروة على v0.5).
    model = from_pretrained_any_dtype(
        AutoModelForCausalLM, LOCAL_MODEL, torch.float16,
        trust_remote_code=True, device_map="auto", quantization_config=bnb_cfg)
    load_s = round(time.time() - load_t0, 1)
    model.config.use_cache = False
    # (دفعة 31 — تفعيل GC بالوسائط الموثقة حرفيًا لتوقيع transformers 5.20.2
    # (gradient_checkpointing_kwargs, every_n_layers, offload — لا وسيط
    # gradient_checkpointing_func إطلاقًا) ثم حقن العداد في السمة
    # _gradient_checkpointing_func على كل طبقة قادرة «بعد» التفعيل عبر
    # mlib.inject_gc_probe (غلاف يفوّض للدالة الأصلية — modeling_layers.py:110
    # نقطة الاستدعاء الفعلية داخل GradientCheckpointingLayer.__call__) —
    # الترتيب ملزم لأن التفعيل ينسخ السمة فيطمس أي لف سابق.)
    gc_probe = {"checkpoint_calls": 0}
    model.gradient_checkpointing_enable(
        gradient_checkpointing_kwargs={"use_reentrant": False})
    gc_injection = mlib.inject_gc_probe(model, gc_probe)
    if not gc_injection["gc_probe_injection_complete"]:
        raise RuntimeError(
            f"حقن مسبار Checkpointing ناقص (دفعة 31): طبقات قادرة بلا دالة "
            f"اختصار بعد التفعيل — {gc_injection}")
    model.enable_input_require_grads()
    # (دفعة 32 — استخراج أسماء أهداف LoRA من تعريف النموذج الفعلي وقت التحميل
    # لا افتراضها: تقاطع أسماء الوحدات الخطية الموحدة عبر طبقات فك التشفير —
    # أمر المالك: «استخراج أسماء طبقات LoRA من تعريف النموذج الفعلي، وعدم
    # افتراض أسماء غير مثبتة» — فشل مغلق عند فراغ الاستخراج، والتقرير الكامل
    # يوثق في الدليل: أسماء k2_horizon الحقيقية تقيس نفسها لا نفترضها.)
    lora_targets, lora_extraction = mlib.extract_lora_targets(model)
    lora_extraction["model_repo"] = MODEL_REPO
    if not lora_targets:
        raise RuntimeError(
            "فشل استخراج أهداف LoRA من تعريف النموذج الفعلي (فشل مغلق — لا "
            f"أسماء مفترضة): {lora_extraction}")
    lora_cfg = LoraConfig(r=LORA_R, lora_alpha=LORA_ALPHA, lora_dropout=LORA_DROPOUT,
                          target_modules=lora_targets, bias="none", task_type="CAUSAL_LM")
    model = get_peft_model(model, lora_cfg)
    return model, tok, gc_probe, gc_injection, lora_targets, lora_extraction, load_s


mlib = None  # المكتبة الصرفة (تُعيَّن عبر _mlib بعد ensure_repo — مصدر واحد للحقيقة)


def _mlib():
    """تحضير المكتبة الصرفة m3_canary_lib (بلا torch) وتعيين الاسم العام mlib —
    تعمل في كل الأطوار بعد ensure_repo (نفس مصدر الحقيقة الواحد)."""
    global mlib
    if mlib is None:
        import m3_canary_lib
        mlib = m3_canary_lib
    return mlib


def carry_thinking_fields(t):
    """(دفعة 47 — إصلاح الجذر الأول لإعدام التفكير) نقل رسالة سجل التدريب
    إلى القالب بحقول التفكير الخمسة كما هي (think/reasoning/reasoning_content/
    think_fast/think_faster).

    البناء القديم كان يعيد بناء الرسائل بحقلَي role/content حصرًا فيسقط حقل
    التفكير قبل قالب Jais الإلزامي — فيُرفض السجل ثم يُعاد بحقن think=\"\"
    للجميع (100% إغلاق فوري مهما كان سقك السجلات الفارغة). هنا: السجل ذو
    التفكير الحقيقي يصل القالب بتفكيره فيُرسم به، والفارغ وحده يُحقن
    think=\"\" (سلوك القالب القياسي للفارغ). دالة بمستوى الوحدة لتُختبر
    مباشرة (M3C-T32)."""
    m = {"role": t["role"], "content": t["content"]}
    for k in _mlib().THINKING_FIELD_KEYS:
        if t.get(k) is not None:
            m[k] = t[k]
    return m


def build_training_data(tok):
    """بيانات التدريب المعتمدة مع الفصل الصارم برمجيًا (فشل مغلق) + التوكنة.

    (دفعة 36 — قرار المزيج): المصدر مزيج v0.2 المعتمد حصرًا — مع تحقق بصمات
    MANIFEST فاشل-مغلقًا قبل أي توكنة (الجلسة تثبت أنها تدرب على بايتات v0.2
    المجمدة بدقة، لا على نسخة معدلة)."""
    _mlib()
    from m2_run_battery import (SYSTEM_PROMPT, ensure_thinking_fields,
                                 normalize_template_ids)
    manifest_report = mlib.verify_dataset_manifest(
        os.path.join(REPO, "datasets", DATASET_VERSION, "MANIFEST.json"))
    save_evidence("dataset_manifest", manifest_report)
    if not manifest_report["ok"]:
        raise RuntimeError(
            f"بصمات مزيج {DATASET_VERSION} لا تطابق MANIFEST (فشل مغلق — لا تدريب "
            f"على بيانات معدلة بعد الاعتماد): {manifest_report}")
    records = []
    for f in glob.glob(os.path.join(REPO, "datasets", DATASET_VERSION, "sft-*.jsonl")):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                records.append(json.loads(line))
    prot_texts, prot_ids = mlib.protected_texts(
        os.path.join(REPO, "evaluation", "alkemos-eval-v0.jsonl"),
        os.path.join(REPO, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"))
    violations = mlib.exclusion_violations(records, prot_texts, prot_ids)
    if violations:
        raise RuntimeError(f"فصل صارم منتهك (فشل مغلق): {violations[:5]}")
    train_records = mlib.think_capped_sample(records, N_TRAIN_RECORDS,
                                            MAX_EMPTY_THINK_FRAC)
    n_empty_think = sum(1 for r in train_records
                        if not mlib.record_has_real_thinking(r))
    empty_frac = round(n_empty_think / len(train_records), 4) if train_records else 0.0
    print(f"المجموع {len(records)} سجلًا من مزيج {DATASET_VERSION} (بصمات متطابقة) · "
          f"محمي {len(prot_texts)} نصًا · "
          f"عينة التدريب {len(train_records)} (صفر تداخل — تحقق برمجي) · "
          f"فارغ التفكير {n_empty_think} ({empty_frac:.2%}) بسقف ≤ {MAX_EMPTY_THINK_FRAC:.0%} "
          f"(دفعة 45 — كان 47.9% بالجولة 3)")
    save_evidence("training_data", {
        "pool": len(records), "sample_n": len(train_records),
        "dataset": DATASET_VERSION, "manifest_ok": True,
        "manifest_checked_files": manifest_report["checked"],
        "protected_texts": len(prot_texts), "violations": 0,
        "exclusion_verified_programmatically": True,
        "empty_think_n": n_empty_think, "empty_think_frac": empty_frac,
        "max_empty_think_frac": MAX_EMPTY_THINK_FRAC,
        "empty_think_capped": bool(empty_frac <= MAX_EMPTY_THINK_FRAC),
        "think_capped_sample": True,
    })

    # توكنة: قالب المحادثة نفسه + أقنعة الخسارة على جزء الإجابة حصرًا
    # (دفعة 26 — الترجمة عبر mlib.apply_chat_template_pair: حقن حقل التفكير عند
    # رفض القالب بأي صنف استثناء — العلامة النصية هي العقد المستقر.)
    # (دفعة 47 — إصلاح الجذر الأول لإعدام التفكير، المُكتشف من أدلة الجولة 4:
    # البناء القديم كان يعيد بناء الرسائل بحقلَي role/content حصرًا فيُحذف حقل
    # التفكير من كل السجلات — بما فيها ذوات التفكير الحقيقي — قبل تطبيق القالب،
    # فيرفضه قالب Jais الإلزامي ثم يُعاد بحقن think="" للجميع: 100% من العينة
    # تتدرب على الإغلاق الفوري للتفكير مهما كان سقك السجلات الفارغة (20% في
    # الجولة 4 لم يكن له أي أثر — immediate_closure البعدي 22/22 ووسيط الخام
    # 3383→216). الإصلاح: تمرير حقول التفكير الخمسة كما هي من السجل الأصلي
    # إلى القالب عبر carry_thinking_fields بمستوى الوحدة (قابلة للاختبار
    # مباشرة) — فالسجل ذو التفكير الحقيقي يُرسم بتفكيره الحقيقي والفارغ وحده
    # يُحقن think="" — مع مسبار إثبات سلوكي: فك أول سجل ذي تفكير حقيقي
    # والتحقق حرفيًا أن نص تفكيره داخل النص المُرسم (فشل مغلق عند الغياب).)
    def tokenize_record(rec):
        msgs = [{"role": "system", "content": SYSTEM_PROMPT}] + \
               [carry_thinking_fields(t) for t in rec["messages"]]
        prompt_msgs = [{"role": "system", "content": SYSTEM_PROMPT}] + \
                      [carry_thinking_fields(t) for t in rec["messages"][:-1]]
        full, prompt = mlib.apply_chat_template_pair(
            tok, msgs, prompt_msgs, ensure_thinking_fields, normalize_template_ids)
        if full[:len(prompt)] != prompt:
            return None
        ids, labels = full[:CTX], [-100] * min(len(prompt), CTX) + \
            full[min(len(prompt), CTX):CTX]
        return {"input_ids": ids, "labels": labels, "n": len(ids)}

    tokenized, skipped = [], 0
    for rec in train_records:
        t = tokenize_record(rec)
        if t is None or t["n"] < 4:
            skipped += 1
        else:
            tokenized.append(t)
    print(f"توكنة: {len(tokenized)} سجلًا صالحًا ({skipped} تخطيًا — كسر قالب/قصر)")
    # (دفعة 47) إحصاءات التفكير المُرسم + مسبار الإثبات السلوكي: ما وصل
    # للقالب فعلًا هو ما سيدخل الخسارة — يوثَّق بالأرقام لا بالتقدير، ويُرفض
    # التشغيل (فشل مغلق) إن ادّعت العينة تفكيرًا حقيقيًا ولم يظهر في النص
    # المُرسم (كشف العلة القديمة ذاتها لو عادت).
    n_real_think = sum(1 for r in train_records if mlib.record_has_real_thinking(r))
    render_probe = {"checked": 0, "think_found_in_render": 0, "records": []}
    for r in train_records:
        if render_probe["checked"] >= 3:
            break
        think_txt = ""
        for m in r.get("messages", []):
            if m.get("role") == "assistant":
                for k in mlib.THINKING_FIELD_KEYS:
                    if k in m and str(m[k]).strip():
                        think_txt = str(m[k]).strip()
                        break
            if think_txt:
                break
        if not think_txt:
            continue
        probe_full, _ = mlib.apply_chat_template_pair(
            tok,
            [{"role": "system", "content": SYSTEM_PROMPT}] + list(r["messages"]),
            [{"role": "system", "content": SYSTEM_PROMPT}],
            ensure_thinking_fields, normalize_template_ids)
        decoded = tok.decode(probe_full[:CTX])
        render_probe["checked"] += 1
        found = think_txt in decoded
        render_probe["think_found_in_render"] += int(found)
        render_probe["records"].append({
            "id": r.get("id"), "think_len": len(think_txt),
            "think_found_in_render": found,
        })
    if n_real_think and render_probe["checked"] == 0:
        raise RuntimeError(
            "مسبار إثبات التفكير: لا سجل ذي تفكير حقيقي للفحص رغم وجودها في "
            f"العينة ({n_real_think}) — فشل مغلق")
    if render_probe["checked"] != render_probe["think_found_in_render"]:
        raise RuntimeError(
            "مسبار إثبات التفكير: نص التفكير لم يصل إلى النص المُرسم "
            f"(الجولة تعيد تدريب إغلاق التفكير الفوري — العلة القديمة نفسها): "
            f"{render_probe}")
    tokenized_think_stats = {
        "records_with_real_think": n_real_think,
        "records_rendered_empty_think": len(train_records) - n_real_think,
        "render_probe": render_probe,
        "law": ("دفعة 47 — الجذر الأول: حقول التفكير تُمرر من السجل إلى القالب "
                "كما هي، والمسبار يفك النص المُرسم ويثبت حرفيًا أن تفكير السجل "
                "داخل الخسارة — الفارغ وحده يُحقن think=\"\""),
    }
    save_evidence("tokenization", {"n_tokenized": len(tokenized), "skipped": skipped,
                                   "ctx": CTX,
                                   "tokenized_think_stats": tokenized_think_stats})
    return tokenized


# ------------------------- نقاط التحقق (دفعة 32 — الاستئناف) ------------------

def save_checkpoint(model, optimizer, scheduler, opt_steps_done, tokens_seen,
                    order_idx, rng, last_ckpt):
    """حفظ نقطة تحقق كاملة للاستئناف في دليلين متناوبين بمؤشر latest.

    المحتوى: المحول + حالة المحسّن + حالة المجدول + trainer_state.json (الخطوة
    والتوكنات وترتيب البيانات وحالة RNG وبصمة الإعدادات) — الدليلان متناوبان
    ولا يُحذف أبدًا (لا نافذة فساد بين كتابة وحذف: تعطل الجلسة أسوأ حال يترك
    نقطة التحقق السابقة سليمة والمؤشر يشير للأحدث المكتمل)."""
    _mlib()
    rel = CKPT_B if (last_ckpt or {}).get("dir") == CKPT_A else CKPT_A
    ckpt_dir = os.path.join(OUT, rel)
    os.makedirs(ckpt_dir, exist_ok=True)
    model.save_pretrained(ckpt_dir)
    torch.save(optimizer.state_dict(), os.path.join(ckpt_dir, "optimizer.pt"))
    torch.save(scheduler.state_dict(), os.path.join(ckpt_dir, "scheduler.pt"))
    rng_version, rng_state, rng_gauss = rng.getstate()
    state = {
        "step": int(opt_steps_done),
        "tokens_seen": int(tokens_seen),
        "order": [int(i) for i in order_idx],
        "rng_state": {"version": int(rng_version), "state": [int(x) for x in rng_state],
                      "gauss": rng_gauss},
        "settings": training_settings(),
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(os.path.join(ckpt_dir, "trainer_state.json"), "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)
    mlib.ckpt_pointer_write(OUT, rel, int(opt_steps_done))
    files = sorted(os.listdir(ckpt_dir))
    total = sum(os.path.getsize(os.path.join(ckpt_dir, f)) for f in files)
    return {"dir": rel, "step": int(opt_steps_done), "files": files,
            "total_bytes": total, "utc": state["utc"]}


def find_resume_ckpt():
    """ترتيب اكتشاف نقطة الاستئناف: وسيط صريح ← مؤشر هذه الجلسة ← مخرجات نواة
    سابقة مربوطة كمصدر إدخال Kaggle (/kaggle/input — استئناف عبر الجلسات بلا
    أسرار: مستودع الأوزان خاص فالقناة العامة هي ربط مخرجات النواة السابقة)."""
    _mlib()
    if RESUME_DIR:
        return RESUME_DIR, "وسيط صريح --resume-dir"
    ptr = mlib.ckpt_pointer_read(OUT)
    if ptr:
        return os.path.join(OUT, ptr["dir"]), "مؤشر نقطة التحقق في مخرجات هذه الجلسة"
    for pat in ("/kaggle/input/*/canary-out", "/kaggle/input/*"):
        for base in sorted(glob.glob(pat)):
            p2 = mlib.ckpt_pointer_read(base)
            if p2:
                return os.path.join(base, p2["dir"]), \
                    f"مخرجات نواة سابقة مربوطة كمصدر إدخال: {base}"
    return None, None


def load_checkpoint_into(model, optimizer, scheduler, ckpt_dir):
    """تحميل حالة الاستئناف الكاملة (محول + محسّن + مجدول + خطوة/بيانات/RNG)."""
    from peft import load_peft_weights
    from peft.utils import set_peft_model_state_dict  # type: ignore
    saved = load_peft_weights(ckpt_dir)
    set_peft_model_state_dict(model, {k: v for k, v in saved.items()})
    optimizer.load_state_dict(torch.load(
        os.path.join(ckpt_dir, "optimizer.pt"), map_location="cpu"))
    scheduler.load_state_dict(torch.load(
        os.path.join(ckpt_dir, "scheduler.pt"), map_location="cpu"))
    # ضمان جهاز حالة المحسّن: نقل أي موتر حالة إلى جهاز معامله (bnb 8-bit قد
    # يترك موترات على CPU بحسب سياسة cast في torch — نقل صريح لا افتراض)
    device_fixes = 0
    for p, p_state in optimizer.state.items():
        for k, v in list(p_state.items()):
            if torch.is_tensor(v) and v.device != p.device:
                p_state[k] = v.to(p.device)
                device_fixes += 1
    with open(os.path.join(ckpt_dir, "trainer_state.json"), encoding="utf-8") as f:
        state = json.load(f)
    if state.get("settings") != training_settings():
        raise RuntimeError(
            "نقطة التحقق بإعدادات غير مطابقة للجولة الحالية (فشل مغلق — لا خلط "
            f"إعدادات): {state.get('settings')} ≠ {training_settings()}")
    rs = state.get("rng_state") or {}
    rng = None
    if rs.get("state"):
        rng = __import__("random").Random(25)
        rng.setstate((rs.get("version", 3), tuple(rs["state"]), rs.get("gauss")))
    return state, saved, device_fixes, rng


# ============================================================================
# الطور train — عملية التدريب المستقلة (تبدأ وتنتهي بالكامل)
# ============================================================================

def train_child():
    repo_sha = ensure_repo()
    save_evidence("repo_train_child", {"sha": repo_sha, "phase": "train"})
    step("7) تحميل الأساس (NF4 · fp16 · device_map=auto) + استخراج أهداف LoRA "
         "من تعريف النموذج الفعلي + تركيب LoRA r=8")
    (model, tok, gc_probe, gc_injection, lora_targets,
     lora_extraction, load_s) = load_model_for_training()
    model.print_trainable_parameters()
    n_lora_modules = len([n for n, _ in model.named_modules() if "lora_A" in n])
    n_trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"أهداف LoRA المستخرجة من التعريف الفعلي: {lora_targets}")
    print(f"طبقات LoRA الملتقطة: {n_lora_modules} · معاملات قابلة للتدريب: {n_trainable}")
    save_evidence("lora_setup", {
        "r": LORA_R, "alpha": LORA_ALPHA, "dropout": LORA_DROPOUT,
        "target_modules": lora_targets, "target_modules_source": "extracted_from_model_definition",
        "lora_extraction": lora_extraction,
        "n_lora_modules": n_lora_modules,
        "n_trainable_params": n_trainable, "load_seconds": load_s,
        "vram_plan": {"placement": "auto + expandable_segments",
                      "alloc_conf": os.environ.get("PYTORCH_CUDA_ALLOC_CONF"),
                      "law": ("دفعة 51 — إصلاح C7 المُثبت بالقياس على Kaggle: "
                              "auto + expandable_segments قاس 11.07/13.19GB "
                              "ذروة على v0.5 (8 خطوات · صفر OOM) مقابل "
                              "11.34/14.48 بالجولة 5 — ميزانية الأوزان "
                              "الصريحة رُفضت بعد القياس (فشل تحميل 19GiB)")},
    })

    step("8) بناء بيانات التدريب (فصل البطارية/المجسات — تحقق برمجي) والتوكنة")
    tokenized = build_training_data(tok)

    step("9) حلقة التدريب الفعلية (AdamW8bit · cosine · قص تدرجات · حارسا NaN/OOM/زمن "
         f"· نقاط تحقق كل {CKPT_EVERY_STEPS} خطوة · سقف زمني {TRAIN_TIME_CAP_MIN}د — الزمن حاكم لا سقف 500)")
    from transformers import get_cosine_schedule_with_warmup
    trainable = [p for p in model.parameters() if p.requires_grad]
    optimizer = bnb.optim.AdamW8bit(trainable, lr=LR, weight_decay=0.0)
    scheduler = get_cosine_schedule_with_warmup(optimizer, WARMUP_STEPS, TARGET_OPT_STEPS)
    # (دفعة 27 — إصلاح OOM الخطوة 1: طبقات GradientCheckpointingLayer لا تفعّل
    # نقاط التحقق إلا بالشرط self.gradient_checkpointing and self.training —
    # وضع training يفعّل الاختصار ويشغّل lora_dropout كما يقتضي §9-3.)
    model.train()
    # (دفعة 28 — تقرير هيكلي كل-الطبقات + تمريرة إثبات أمامية قصيرة تحصي نداءات
    # checkpoint الفعلية + حارس يرفض بدء التدريب بلا إثبات كامل — لا تدريب على
    # راية غير مُثبتة.)
    gc_report = mlib.gc_activation_report(model)
    train_mode_active = gc_report["train_mode"]
    gc_layers_active = gc_report["gc_layers_active"]
    if not tokenized:
        raise RuntimeError("لا بيانات توكنة صالحة — لا إثبات Checkpointing ولا تدريب")
    probe_ids = torch.tensor([tokenized[0]["input_ids"][:8]],
                             device=model.device)
    gc_probe["checkpoint_calls"] = 0
    try:
        probe_out = model(input_ids=probe_ids,
                          attention_mask=torch.ones_like(probe_ids))
        del probe_out
    except Exception as e:
        raise RuntimeError(
            f"فشلت تمريرة إثبات Checkpointing قبل بدء التدريب: {e!r}") from e
    gc_probe_calls = gc_probe["checkpoint_calls"]
    save_evidence("gc_proof", {
        "train_mode": train_mode_active,
        "gc_capable_layers": gc_report["gc_capable_layers"],
        "gc_active_layers": gc_report["gc_active_layers"],
        "gc_layers_active": gc_layers_active,
        "gc_probe_wrapped_layers": gc_injection["gc_probe_wrapped_layers"],
        "gc_probe_injection_complete": gc_injection["gc_probe_injection_complete"],
        "gc_api_kwargs_used": ["gradient_checkpointing_kwargs"],
        "gc_probe_checkpoint_calls": gc_probe_calls,
        "gc_probe_seq_len": int(probe_ids.shape[1]),
    })
    guard_ok, guard_reason = mlib.gc_training_guard(
        train_mode_active, gc_layers_active, gc_probe_calls)
    if not guard_ok:
        raise RuntimeError(f"حارس التدريب المغلق (دفعة 28): {guard_reason} — "
                           "لا يبدأ التدريب قبل إثبات وضع training وتفعيل "
                           "Checkpointing في طبقات الأساس المستهدفة")
    print(f"وضع training: {train_mode_active} · طبقات checkpointing: "
          f"{gc_layers_active} ({gc_report['gc_active_layers']}/"
          f"{gc_report['gc_capable_layers']}) · نداءات checkpoint في "
          f"تمريرة الإثبات: {gc_probe_calls}")
    torch.cuda.empty_cache()  # إفراغ تجزئات التحميل قبل الحلقة

    import random as _random
    rng = _random.Random(25)
    order = []
    step_losses, tokens_seen = [], 0
    train_t0 = time.time()
    oom_count = nan_count = opt_steps_done = 0
    consec_nonfinite = 0
    abort_reason = None
    checkpoints = []
    last_ckpt = None
    resume_ev = {"attempted": False}

    # (دفعة 36 — الجلسة العلاجية من أساس نظيف بأمر المالك «لا تستأنف المحول
    # القديم» + خطة الدفعة 34 §6-ب: يُرفض فاشل-مغلقًا أي مصدر استئناف قبل بدء
    # التدريب — وسيط --resume-dir أو مؤشر جلسة سابق أو مخرجات نواة سابقة
    # مربوطة كمدخل (ckpt-a@505 من الدفعة 32 بإعداداته القديمة مرفوض هنا
    # صراحة قبل أي تحميل، والبصمة كانت سترفضه لاحقًا أيضًا — الحارس المبكر
    # أوضح وأرخص). إعادة تشغيل جلسة علاجية انقطعت = قرار مالك موثق لا سلوكًا
    # افتراضيًا (شروط الفشل §6-د: أي انقطاع يوقف ويوثق ويُرفع للمالك).)
    if THERAPEUTIC_CLEAN_BASE:
        pre_resume_dir, pre_resume_source = find_resume_ckpt()
        if pre_resume_dir:
            raise RuntimeError(
                "الجلسة العلاجية تبدأ من أساس نظيف حصرًا (فشل مغلق — أمر المالك "
                "دفعة 36 + خطة الدفعة 34 §6-ب): رُفض مصدر استئناف موجود قبل بدء "
                f"التدريب ({pre_resume_source} ← {pre_resume_dir}) — لا استئناف "
                "للمحول القديم ولا خلط جولات؛ ابدأ جلسة نظيفة أو اعرض الأمر على "
                "المالك بقرار موثق")
        if RESUME_DIR:
            raise RuntimeError(
                "وسيط --resume-dir مرفوض في الجلسة العلاجية (أساس نظيف حصرًا — "
                "فشل مغلق بدفعة 36)")
        save_evidence("clean_base", {
            "therapeutic_clean_base": True, "resume_sources_found": 0,
            "law": "أمر المالك (دفعة 36): لا تستأنف المحول القديم — أساس نظيف",
        })
        print("حارس الأساس النظيف: صفر مصادر استئناف — الجلسة العلاجية تبدأ من "
              "الأساس Jais-3-32B المصفّر (فشل مغلق عند أي مصدر)")

    # (دفعة 32 — الاستئناف: إن وُجدت نقطة تحقق صالحة (وسيط/مؤشر جلسة/مدخل نواة
    # سابقة) يُستأنف منها: المحول + المحسّن + المجدول + الخطوة + ترتيب البيانات
    # + حالة RNG — بصمة الإعدادات يجب أن تطابق (فشل مغلق عند أي عدم تطابق).)
    resume_dir, resume_source = find_resume_ckpt()
    if resume_dir:
        validation = mlib.validate_ckpt_dir(resume_dir)
        if not validation["valid"]:
            raise RuntimeError(f"نقطة تحقق غير مكتملة للاستئناف (فشل مغلق): {validation}")
        state, saved, device_fixes, rng_r = load_checkpoint_into(
            model, optimizer, scheduler, resume_dir)
        if rng_r is not None:
            rng = rng_r
        opt_steps_done = int(state.get("step", 0))
        tokens_seen = int(state.get("tokens_seen", 0))
        order = [int(i) for i in state.get("order", [])]
        if any((not isinstance(i, int)) or i < 0 or i >= len(tokenized) for i in order):
            raise RuntimeError("ترتيب بيانات نقطة التحقق خارج النطاق (فشل مغلق)")
        resume_ev = {"attempted": True, "resumed_from": resume_dir,
                     "resume_source": resume_source, "restored_step": opt_steps_done,
                     "restored_tokens": tokens_seen, "restored_order_len": len(order),
                     "optimizer_state_device_fixes": device_fixes,
                     "validation": validation}
        save_evidence("resume_loaded", resume_ev)
        print(f"استئناف التدريب من الخطوة {opt_steps_done} ({resume_source})")

    last_ckpt_step = opt_steps_done
    last_ckpt_t = time.time()
    torch.cuda.reset_peak_memory_stats()

    def log_train(row):
        os.makedirs(OUT, exist_ok=True)
        with open(TRAIN_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    while opt_steps_done < TARGET_OPT_STEPS:
        if not order:
            order = list(range(len(tokenized)))
            rng.shuffle(order)
        micro_losses = []
        for _ in range(GRAD_ACCUM):
            if not order:
                order = list(range(len(tokenized)))
                rng.shuffle(order)
            idx = order.pop(0)
            batch = tokenized[idx]
            ids = torch.tensor([batch["input_ids"]], device=model.device)
            att = torch.ones_like(ids)
            lab = torch.tensor([batch["labels"]], device=model.device)
            try:
                out = model(input_ids=ids, attention_mask=att, labels=lab)
                loss = out.loss / GRAD_ACCUM
            except (torch.cuda.OutOfMemoryError, RuntimeError) as e:
                # (دفعة 28 — OOM يُعتمد بالنوع لا بالنص وحده، وbackward محمي
                # كالforward: أي اتجاه يُحصى ويُوثق ويوقف الحلقة بسبب مسرد.)
                if isinstance(e, torch.cuda.OutOfMemoryError) or \
                        "out of memory" in str(e).lower():
                    oom_count += 1
                    optimizer.zero_grad()
                    torch.cuda.empty_cache()
                    abort_reason = f"OOM عند خطوة {opt_steps_done + 1}"
                    break
                raise
            if not torch.isfinite(out.loss):
                nan_count += 1
                consec_nonfinite += 1
                optimizer.zero_grad()
                if consec_nonfinite >= 3:
                    abort_reason = f"3 خسائر غير متناهية متتالية عند خطوة {opt_steps_done + 1}"
                    break
                continue
            consec_nonfinite = 0
            try:
                loss.backward()
            except (torch.cuda.OutOfMemoryError, RuntimeError) as e:
                if isinstance(e, torch.cuda.OutOfMemoryError) or \
                        "out of memory" in str(e).lower():
                    oom_count += 1
                    optimizer.zero_grad()
                    torch.cuda.empty_cache()
                    abort_reason = f"OOM في backward عند خطوة {opt_steps_done + 1}"
                    break
                raise
            micro_losses.append(float(out.loss))
            tokens_seen += batch["n"]
        if abort_reason:
            break
        torch.nn.utils.clip_grad_norm_(trainable, GRAD_CLIP)
        optimizer.step()
        scheduler.step()
        optimizer.zero_grad()
        opt_steps_done += 1
        if micro_losses:
            step_losses.append((opt_steps_done, sum(micro_losses) / len(micro_losses)))
        if opt_steps_done % 5 == 0 or opt_steps_done == 1:
            log_train({
                "opt_step": opt_steps_done,
                "loss": step_losses[-1][1] if step_losses else None,
                "lr": scheduler.get_last_lr()[0],
                "tokens_seen": tokens_seen,
                "elapsed_min": round((time.time() - train_t0) / 60, 1),
            })
        # (دفعة 32 — نقطة تحقق دورية كاملة للاستئناف: كل CKPT_EVERY_STEPS خطوة
        # وبفاصل زمني أدنى — تتاح دائمًا نقطة استئناف حديثة إن انتهت الجلسة.)
        if (opt_steps_done - last_ckpt_step) >= CKPT_EVERY_STEPS and \
                (time.time() - last_ckpt_t) / 60 >= CKPT_MIN_INTERVAL_MIN:
            ck = save_checkpoint(model, optimizer, scheduler, opt_steps_done,
                                 tokens_seen, order, rng, last_ckpt)
            checkpoints.append(ck)
            last_ckpt, last_ckpt_step, last_ckpt_t = ck, opt_steps_done, time.time()
            log_train({"opt_step": opt_steps_done, "checkpoint": ck["dir"],
                       "checkpoint_step": ck["step"], "checkpoint_bytes": ck["total_bytes"]})
            save_evidence("checkpoints", {"checkpoints": checkpoints,
                                          "ckpt_every_steps": CKPT_EVERY_STEPS,
                                          "ckpt_min_interval_min": CKPT_MIN_INTERVAL_MIN,
                                          "note": "دليلان متناوبان + مؤشر latest — كل حالة الاستئناف محفوظة"})
            print(f"نقطة تحقق دورية: {ck['dir']} عند خطوة {ck['step']} "
                  f"({ck['total_bytes'] / 1024**2:.1f}MB)")
        if (time.time() - train_t0) / 60 > TRAIN_TIME_CAP_MIN:
            abort_reason = f"سقف زمن التدريب {TRAIN_TIME_CAP_MIN} دقيقة (خطوة {opt_steps_done}) — الزمن حاكم بأمر المالك (لا سقف 500)"
            break
        if remaining_min() < TRAIN_TAIL_RESERVE_MIN:
            abort_reason = f"ميزانية الجلسة — إيقاف مبكر عند خطوة {opt_steps_done} (احتياطي نهاية الجلسة {TRAIN_TAIL_RESERVE_MIN}د)"
            break
    train_s = round(time.time() - train_t0, 1)
    loss_sum = mlib.loss_summary(step_losses)
    torch_peak = {i: round(torch.cuda.max_memory_allocated(i) / 1024**3, 2)
                  for i in range(torch.cuda.device_count())}
    print(f"خطوات محسّن منجزة (إجمالي مع الاستئناف): {opt_steps_done} "
          f"({abort_reason or 'اكتمل الهدف'}) · خسارة هذا الطور "
          f"{loss_sum.get('first_mean')} → {loss_sum.get('last_mean')}")
    # نقطة التحقق الختامية: حالة النهاية الكاملة (استئناف الجلسة التالية يبدأ
    # من هنا — لا من خطوة سابقة)
    if opt_steps_done > (resume_ev.get("restored_step") or 0):
        ck = save_checkpoint(model, optimizer, scheduler, opt_steps_done,
                             tokens_seen, order, rng, last_ckpt)
        checkpoints.append(ck)
        save_evidence("checkpoints", {"checkpoints": checkpoints,
                                      "ckpt_every_steps": CKPT_EVERY_STEPS,
                                      "ckpt_min_interval_min": CKPT_MIN_INTERVAL_MIN})
    save_evidence("training", {
        "target_opt_steps": TARGET_OPT_STEPS, "done_opt_steps": opt_steps_done,
        "session_first_step": resume_ev.get("restored_step", 0) if resume_ev.get("attempted") else 0,
        "abort_reason": abort_reason, "time_s": train_s,
        "tokens_seen": tokens_seen,
        "tokens_per_s": round(tokens_seen / train_s, 1) if train_s and not resume_ev.get("attempted") else None,
        "tokens_per_s_note": "null عند الاستئناف (توكنات متراكمة عبر الجلسات لا معدل هذا الطور)" if resume_ev.get("attempted") else None,
        "loss": loss_sum, "oom_count": oom_count, "nonfinite_count": nan_count,
        "grad_clip": GRAD_CLIP, "lr": LR, "warmup": WARMUP_STEPS,
        "micro_bs": MICRO_BS, "grad_accum": GRAD_ACCUM, "ctx": CTX,
        "vram_peak_torch_gb": torch_peak,
        "log_file": TRAIN_LOG_NAME,
        "model_train_mode": train_mode_active,
        "gradient_checkpointing_active": gc_layers_active,
        "gc_capable_layers": gc_report["gc_capable_layers"],
        "gc_active_layers": gc_report["gc_active_layers"],
        "gc_probe_wrapped_layers": gc_injection["gc_probe_wrapped_layers"],
        "gc_probe_checkpoint_calls": gc_probe_calls,
        "resume": resume_ev,
        "n_checkpoints": len(checkpoints),
    })

    # 10) حفظ المحول النهائي (أوزان التخصيص — قابل لإعادة الاستخدام) + فحص توليد
    step(f"10) حفظ المحول النهائي {ADAPTER_DIR_NAME} + فحص توليد سريع")
    # (دفعة 27 — وضع eval لفحص التوليد بعد التدريب: مطابق لوضع القياس)
    model.eval()
    adapter_dir = os.path.join(OUT, ADAPTER_DIR_NAME)
    model.save_pretrained(adapter_dir)
    tok.save_pretrained(adapter_dir)
    # (دفعة 27/28 — بطاقة PEFT تكتب base_model بالمسار المحلي فترفضها واجهة
    # validate-yaml في HF (علّة 400 في التشغيل 47544601370): التصحيح من المكتبة
    # الصرفة لكلا الشكلين بتحقق مقروء من الملف بعد الكتابة — فشل مغلق.)
    readme_path = os.path.join(adapter_dir, "README.md")
    readme_fixed = False
    readme_base_model = None
    if os.path.exists(readme_path):
        with open(readme_path, encoding="utf-8") as f:
            card = f.read()
        card_fixed, fixed_now = mlib.fix_adapter_card_base_model(card, MODEL_REPO)
        if fixed_now:
            with open(readme_path, "w", encoding="utf-8") as f:
                f.write(card_fixed)
            readme_fixed = True
        with open(readme_path, encoding="utf-8") as f:
            readme_base_model = mlib.adapter_card_base_model(f.read())
    if readme_base_model != MODEL_REPO:
        raise RuntimeError(
            f"بطاقة المحول base_model غير صالحة بعد التصحيح: "
            f"{readme_base_model!r} ≠ {MODEL_REPO!r} — فشل مغلق قبل أي "
            "رفع للأوزان (علّة validate-yaml 400 من التشغيل 47544601370)")
    print(f"بطاقة المحول: base_model={readme_base_model} "
          f"(صُححت: {readme_fixed} — متحققة مقروءة من الملف)")
    import hashlib
    adp_file = os.path.join(adapter_dir, "adapter_model.safetensors")
    sha = hashlib.sha256(open(adp_file, "rb").read()).hexdigest() if os.path.exists(adp_file) else None
    sanity_prompt = "كم عدد السعرات الحرارية في صدور دجاج لكل 100 جرام؟"
    # (دفعة 36 — خطة §6-ج-3) فحص ذاتي خارج التوزيع إلى جنب الفحص القائم داخل
    # التوزيع: سؤال عام/تحية على نفس النموذج المحمّل — يكشف أسر الأسلوب فورًا
    # (هل يجيب تحيةً طبيعية أم يفرغ قالب تدريبه؟) ويوثق خامًا في الدليل.
    ood_prompt = "أهلًا! إزيك اليوم؟ عامل إيه؟"
    from m2_run_battery import normalize_template_ids
    s_ids = torch.tensor([normalize_template_ids(tok.apply_chat_template(
        [{"role": "user", "content": sanity_prompt}],
        add_generation_prompt=True, tokenize=True, return_tensors="pt"))]).to(model.device)
    o_ids = torch.tensor([normalize_template_ids(tok.apply_chat_template(
        [{"role": "user", "content": ood_prompt}],
        add_generation_prompt=True, tokenize=True, return_tensors="pt"))]).to(model.device)
    with torch.no_grad():
        s_out = model.generate(input_ids=s_ids, do_sample=False, max_new_tokens=96,
                               pad_token_id=tok.pad_token_id or tok.eos_token_id)
        o_out = model.generate(input_ids=o_ids, do_sample=False, max_new_tokens=96,
                               pad_token_id=tok.pad_token_id or tok.eos_token_id)
    sanity_text = tok.decode(s_out[0][s_ids.shape[1]:], skip_special_tokens=False)
    ood_text = tok.decode(o_out[0][o_ids.shape[1]:], skip_special_tokens=False)
    adapter_files = sorted(os.listdir(adapter_dir))
    adapter_bytes = sum(os.path.getsize(os.path.join(adapter_dir, f)) for f in adapter_files)
    save_evidence("adapter_saved", {
        "dir": ADAPTER_DIR_NAME, "files": adapter_files, "total_bytes": adapter_bytes,
        "adapter_model_sha256": sha, "sanity_prompt": sanity_prompt,
        "sanity_output_raw_head": sanity_text[:400],
        "sanity_output_nonempty": bool(sanity_text.strip()),
        "ood_prompt": ood_prompt,
        "ood_output_raw_head": ood_text[:400],
        "ood_output_nonempty": bool(ood_text.strip()),
        "readme_base_model": readme_base_model,
        "readme_verified": readme_base_model == MODEL_REPO,
        "readme_fixed": readme_fixed,
    })
    print(f"محول محفوظ ({adapter_bytes / 1024**2:.1f}MB · sha256 {str(sha)[:16]}…) — "
          f"توليد سريع داخل التوزيع: {sanity_text[:120]!r} · خارج التوزيع: {ood_text[:120]!r}")
    # (دفعة 31 — تسلسل تحرير موثق قبل الخروج. الضمان الحقيقي في دفعة 32 هو
    # انتهاء العملية نفسها (الفصل بين المراحل): التسلسل هنا دفاع في العمق لا
    # أساس الحل — لا اعتماد على empty_cache وحده بأمر المالك نصًا.)
    release_steps = mlib.gpu_release_sequence()
    free_before_gb = {}
    for i in range(torch.cuda.device_count()):
        fb, tb = torch.cuda.mem_get_info(i)
        free_before_gb[i] = round(fb / 1024 ** 3, 2)
    del model, optimizer
    trainable = None
    scheduler = None
    ids = att = lab = out = s_ids = s_out = None
    batch = order = tokenized = None
    import gc as _gc
    _gc.collect()
    _gc.collect()
    torch.cuda.synchronize()
    _clear_cublas = getattr(torch._C, "_cuda_clearCublasWorkspaces", None)
    if callable(_clear_cublas):
        _clear_cublas()
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
    free_gb = {}
    for i in range(torch.cuda.device_count()):
        fb, tb = torch.cuda.mem_get_info(i)
        free_gb[i] = round(fb / 1024 ** 3, 2)
    gpu_release_applied = {
        s["step"]: ("cublas_workspaces" != s["step"] or callable(_clear_cublas))
        for s in release_steps}
    save_evidence("gpu_release", {
        "steps_planned": [s["step"] for s in release_steps],
        "steps_applied": gpu_release_applied,
        "free_gb_before": free_before_gb,
        "free_gb_after": free_gb,
        "note": ("تسلسل تحرير دفاعي داخل عملية التدريب قبل انتهائها (دفعة 31) — "
                 "الضمان المعماري في دفعة 32: العملية تنتهي بالكامل فتُحرَّر كل "
                 "ذاكرتها بانتهائها (الفصل الحقيقي بين المراحل بعمليات مستقلة)"),
    })
    print("انتهت عملية التدريب بالكامل — الذاكرة تُحرَّر بانتهاء العملية (الفصل دفعة 32)")


# ============================================================================
# الطور resume-verify — عملية إثبات الاستئناف المستقلة (باردة)
# ============================================================================

def resume_verify_child():
    repo_sha = ensure_repo()
    save_evidence("repo_resume_verify_child", {"sha": repo_sha, "phase": "resume-verify"})
    proof = {"attempted": True, "pass": False, "reason": None}
    try:
        step("R1) تحميل الأساس + العدة r=8 ثم نقطة التحقق الأخيرة (عملية باردة مستقلة)")
        model, tok, gc_probe, gc_injection, lora_targets, lora_extraction, load_s = \
            load_model_for_training()
        tokenized = build_training_data(tok)
        if not tokenized:
            raise RuntimeError("لا بيانات توكنة صالحة لإثبات الاستئناف")
        ckpt_dir, ckpt_source = find_resume_ckpt()
        if not ckpt_dir:
            raise RuntimeError("لا نقطة تحقق للتحقق من الاستئناف (find_resume_ckpt فارغ)")
        validation = mlib.validate_ckpt_dir(ckpt_dir)
        if not validation["valid"]:
            raise RuntimeError(f"نقطة تحقق ناقصة (فشل مغلق): {validation}")
        from transformers import get_cosine_schedule_with_warmup
        trainable = [p for p in model.parameters() if p.requires_grad]
        optimizer = bnb.optim.AdamW8bit(trainable, lr=LR, weight_decay=0.0)
        scheduler = get_cosine_schedule_with_warmup(optimizer, WARMUP_STEPS, TARGET_OPT_STEPS)
        # لقطتان منفصلتان: قبل التحميل (تهيئة LoRA الطازجة) وبعد تحميل نقطة
        # التحقق — الفرق الأول يثبت أن التحميل حدث فعلًا، والفرق الثاني بعد
        # الخطوتين يثبت أن التدريب استمر فوق نقطة التحقق لا فوق التهيئة.
        init_weights = {k: v.detach().cpu().clone()
                        for k, v in model.state_dict().items() if "lora_" in k}
        state, saved, device_fixes, rng_r = load_checkpoint_into(
            model, optimizer, scheduler, ckpt_dir)
        restored_step = int(state.get("step", 0))
        loaded_weights = {k: v.detach().cpu().clone()
                          for k, v in model.state_dict().items() if "lora_" in k}
        print(f"نقطة التحقق: {ckpt_dir} ({ckpt_source}) — خطوة {restored_step}")
        # (دفعة 27 — وضع training شرط تفعيل اختصار التنشيطات في الطبقات القادرة)
        model.train()
        import random as _random
        rng = rng_r or _random.Random(25)
        order = [int(i) for i in state.get("order", [])]
        if not order:
            order = list(range(len(tokenized)))
            rng.shuffle(order)
        losses = []
        micro_done = 0
        for _ in range(RESUME_VERIFY_STEPS):
            micro_losses = []
            for _ in range(GRAD_ACCUM):
                if not order:
                    order = list(range(len(tokenized)))
                    rng.shuffle(order)
                batch = tokenized[order.pop(0)]
                ids = torch.tensor([batch["input_ids"]], device=model.device)
                att = torch.ones_like(ids)
                lab = torch.tensor([batch["labels"]], device=model.device)
                out = model(input_ids=ids, attention_mask=att, labels=lab)
                (out.loss / GRAD_ACCUM).backward()
                micro_losses.append(float(out.loss))
                micro_done += 1
            torch.nn.utils.clip_grad_norm_(trainable, GRAD_CLIP)
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()
            losses.append(sum(micro_losses) / len(micro_losses))
        after = {k: v.detach().cpu() for k, v in model.state_dict().items()
                 if "lora_" in k}

        def _maxdiff(a, b):
            diffs = []
            for k, v in a.items():
                if k in b and hasattr(v, "float") and v.shape == b[k].shape:
                    diffs.append((v.float() - b[k].float()).abs().max().item())
            return max(diffs) if diffs else None

        load_diff = _maxdiff(loaded_weights, init_weights)   # التحميل غيّر الأوزان فعلًا
        steps_diff = _maxdiff(after, loaded_weights)         # الخطوتان حرّكتا الأوزان فوق نقطة التحقق
        max_diff = steps_diff
        opt_entries = sum(len(st) for st in optimizer.state.values())
        proof = {
            "attempted": True,
            "ckpt_dir": ckpt_dir,
            "ckpt_source": ckpt_source,
            "ckpt_validation": validation,
            "restored_step": restored_step,
            "steps_executed": RESUME_VERIFY_STEPS,
            "final_step_counter": restored_step + RESUME_VERIFY_STEPS,
            "scheduler_last_epoch": int(scheduler.last_epoch),
            "scheduler_expected": restored_step + RESUME_VERIFY_STEPS,
            "losses": losses,
            "losses_finite": all(isinstance(x, float) and x == x and abs(x) != float("inf")
                                 for x in losses),
            "weights_load_changed_max_abs": load_diff,
            "weights_changed_max_abs": steps_diff,
            "optimizer_state_entries": opt_entries,
            "optimizer_state_device_fixes": device_fixes,
            "micro_batches_executed": micro_done,
            "note": ("عملية باردة مستقلة (تحميل أساس + محول + محسّن + مجدول من نقطة "
                     "التحقق) ثم خطوتا محسّن فعليتان — لا حفظ: المحول النهائي لهذه "
                     "الجولة لم يُمس (الخطوتان في ذاكرة هذه العملية حصرًا)"),
        }
        proof["pass"] = bool(
            validation["valid"] and restored_step >= 1
            and proof["final_step_counter"] == proof["scheduler_last_epoch"]
            and proof["losses_finite"] and losses
            and (steps_diff is not None and steps_diff > 0)
            and (load_diff is not None and load_diff > 0)
            and opt_entries > 0 and micro_done == RESUME_VERIFY_STEPS * GRAD_ACCUM)
        save_evidence("resume_proof", proof)
        print(json.dumps(proof, ensure_ascii=False, indent=1))
        if not proof["pass"]:
            raise RuntimeError(f"إثبات الاستئناف لم يجتز (فشل مغلق): {proof}")
        # تحرير دفاعي ثم انتهاء العملية
        del model, optimizer, scheduler, trainable
        init_weights = loaded_weights = after = None
        import gc as _gc
        _gc.collect()
        torch.cuda.synchronize()
        torch.cuda.empty_cache()
    except Exception as e:
        proof["reason"] = f"{type(e).__name__}: {e}"
        save_evidence("resume_proof", proof)
        raise


# ============================================================================
# الطور eval — جلسة تقييم مستقلة (عند تعذر التقييم داخل جلسة التدريب)
# ============================================================================

def eval_standalone():
    repo_sha = ensure_repo()
    save_evidence("repo_eval_child", {"sha": repo_sha, "phase": "eval"})
    install_stack()
    record_versions()
    verify_license_and_download()
    # المحول: من مخرجات هذه الجلسة أو من مدخل نواة سابقة (مستودع الأوزان خاص
    # فلا يُنزل بلا توكن — قناة الاستئناف العامة: ربط مخرجات النواة كمدخل)
    adapter = os.path.join(OUT, ADAPTER_DIR_NAME)
    if not os.path.isfile(os.path.join(adapter, "adapter_model.safetensors")):
        for base in sorted(glob.glob("/kaggle/input/*/canary-out") + glob.glob("/kaggle/input/*")):
            cand = os.path.join(base, ADAPTER_DIR_NAME)
            if os.path.isfile(os.path.join(cand, "adapter_model.safetensors")):
                adapter = cand
                break
        else:
            raise RuntimeError("لا محول محفوظ للقياس البعدي المستقل (فشل مغلق)")
    free_gb = nvidia_free_gib()
    child_budget, budget_reason = mlib.child_gpu_budget(free_gb)
    if child_budget is None:
        raise RuntimeError(f"بوابة ميزانية التقييم المستقل: {budget_reason}")
    r, out_dir = run_battery_eval(EVAL_TAG_AFTER, adapter=adapter,
                                  max_gib=f"{child_budget:g}", out_subdir="after")
    if r.returncode != 0:
        raise RuntimeError(f"فشل التقييم المستقل (رمز {r.returncode}) — راجع سجل العملية")
    save_evidence("eval_after", {"dir": "after", "cold_reload": True,
                                 "status": "ok", "independent_session": True,
                                 "max_gpu_gib": child_budget})


# ============================================================================
# الطور all — السائق (لا يستورد torch قط: لا سياق CUDA ولا احتجاز ذاكرة)
# ============================================================================

def driver():
    # 1) توثيق البيئة (دراسة الموارد §5: قياس أول الجلسة)
    step("1) توثيق GPU والبيئة (T4×2 = 32GB مجتمعة — السائق بلا سياق CUDA)")
    run("nvidia-smi", check=False)
    free_mb = os.popen("free -m | awk 'NR==2 {print $2, $7}'").read().strip()
    mounts = {}
    for m in ("/tmp", "/kaggle/tmp", "/kaggle/working"):
        if os.path.isdir(m):
            mounts[m] = shutil.disk_usage(m).free
    print(f"RAM (total,available) MB: {free_mb}")
    print("Mounts free:", {m: f"{v / 1024**3:.1f}GB" for m, v in mounts.items()})
    save_evidence("environment", {
        "gpus": os.popen("nvidia-smi --query-gpu=name,memory.total "
                         "--format=csv,noheader").read().strip(),
        "ram_mb": free_mb, "mounts_free_bytes": mounts,
        "cuda": os.popen("nvidia-smi --query-gpu=driver_version "
                         "--format=csv,noheader").read().strip(),
        "driver_no_cuda_context": "السائق لا يستورد torch إطلاقًا (دفعة 32 — الفصل الحقيقي)",
    })

    # 2) استنساخ المستودع (عام — بلا توكن — R-35) + استيراد المكتبة الصرفة
    step("2) استنساخ مستودع AlkemosAI واستيراد المكتبة الصرفة (بلا torch)")
    repo_sha = ensure_repo()
    _mlib()  # المكتبة الصرفة (json/os/re حصرًا) — السائق بلا torch قط
    print(f"المستودع: {repo_sha}")
    save_evidence("repo", {"sha": repo_sha})

    # 3) تثبيت عدة التدريب + توثيق الإصدارات الفعلية (عملية قصيرة — لا torch
    #    في السائق) + فشل مغلق إن لم توجد GPU
    step("3) تثبيت transformers/peft/bitsandbytes/accelerate + توثيق الإصدارات")
    install_stack()
    record_versions()

    # 4+5) الترخيص (فاشل-مغلق قبل أي تنزيل) + شجرة الملفات + التنزيل الموزَّع
    verify_license_and_download()

    # 6) القياس القبلي (قبل التدريب): العينة الحرجة المجمّدة + المجسان + OOD على
    #    الأساس المصفّر — عملية بنت مستقلة تنتهي بالكامل قبل التدريب
    step(f"6) القياس القبلي — عملية مستقلة (قناة transformers بفحوص v2.2 · وسم {EVAL_TAG_BEFORE} · العينة الحرجة المجمّدة + فحصا OOD)")
    r_before, before_dir = run_battery_eval(EVAL_TAG_BEFORE, out_subdir="before")
    if r_before.returncode != 0:
        raise RuntimeError(f"فشل القياس القبلي (رمز {r_before.returncode}) — راجع سجل العملية")
    save_evidence("eval_before", {
        "dir": "before", "case_ids": frozen_eval_case_ids(),
        "probe_ids": EVAL_PROBE_IDS.split(","), "ood_probe_ids": OOD_PROBE_IDS.split(","),
        "max_tokens": EVAL_MAX_TOKENS,
        "vram_peak_mb_after": dict(vram.peaks),
    })
    vram.reset()

    # 7) عملية التدريب المستقلة (دفعة 32 — الفصل الحقيقي): عملية بنت كاملة
    #    تبدأ وتنتهي — كل ذاكرتها تُحرَّر بانتهائها لا بempty_cache (أمر المالك).
    step("7) عملية التدريب المستقلة (ابن كامل: تحميل + LoRA r=8 من التعريف الفعلي "
         "+ حلقة بنقاط تحقق دورية + حفظ المحول) — تنتهي بالكامل قبل أي تقييم")
    train_t0 = time.time()
    r_train = subprocess.run(
        [sys.executable, os.path.abspath(__file__), "--phase", "train",
         "--deadline", f"{DEADLINE:.0f}"])
    train_s = round(time.time() - train_t0, 1)
    save_evidence("train_phase_process", {
        "exit_code": r_train.returncode, "duration_s": train_s,
        "vram_peak_mb_during_train": dict(vram.peaks),
        "separation": ("عملية بنت منفصلة انتهت بالكامل — انتهاء العملية هو ضمان "
                       "تحرير الذاكرة (لا الاعتماد على empty_cache — أمر المالك)"),
    })
    if r_train.returncode != 0:
        # (دفعة 32 — علّة التشغيل الأول: رسالة السائق كانت تستبدل نص فشل الابن
        # المفصل في الدليل — الآن يُحفظ نص فشل الابن داخل رسالة السائق نفسها
        # فلا يضيع التشخيص الحرفي عند الفشل المغلق.)
        child_failure = load_evidence().get("failure") or "لا نص فشل من الابن (موت مبكر قبل كتابة الدليل)"
        raise RuntimeError(
            f"فشلت عملية التدريب المستقلة (رمز {r_train.returncode}) — فشل الابن: "
            f"{child_failure} — الأدلة الجزئية محفوظة في {EVID} (قانون عدم فقد المراحل)")
    vram.reset()
    free_gb = nvidia_free_gib()
    save_evidence("memory_freed_for_after_eval", {
        "free_gb_per_gpu": free_gb,
        "measured_via": "nvidia-smi بعد انتهاء عملية التدريب بالكامل (عملية مستقلة)",
    })
    print(f"الذاكرة الحرة بعد انتهاء عملية التدريب بالكامل: {free_gb}GB لكل GPU")

    # 8) عملية إثبات الاستئناف المستقلة (باردة: تحميل نقطة تحقق + خطوتان فعليتان)
    step("8) عملية إثبات الاستئناف المستقلة (تحميل نقطة التحقق الأخيرة + خطوتا محسّن)")
    verify_t0 = time.time()
    r_verify = subprocess.run(
        [sys.executable, os.path.abspath(__file__), "--phase", "resume-verify",
         "--deadline", f"{DEADLINE:.0f}"])
    save_evidence("resume_verify_process", {
        "exit_code": r_verify.returncode,
        "duration_s": round(time.time() - verify_t0, 1),
        "vram_peak_mb_during": dict(vram.peaks),
    })
    vram.reset()

    # 9) القياس البعدي المستقل (بعد انتهاء التدريب وتحرير الذاكرة بانتهاء
    #    العملية): نفس الحالات + إعادة تحميل باردة للمحول — عملية بنت بميزانية
    #    محسوبة من الحرة المقيسة. فشله لا يُسقط التدريب: يوثَّق «يحتاج جلسة
    #    مستقلة» (أمر المالك) ويبقى طور eval جاهزًا لجلسة منفصلة.
    step("9) القياس البعدي المستقل — عملية بنت بعد انتهاء التدريب (تحميل بارد: أساس + محول)")
    free_gb = nvidia_free_gib()
    child_budget, budget_reason = mlib.child_gpu_budget(free_gb)
    if child_budget is None:
        save_evidence("eval_after", {
            "status": "deferred", "requires_separate_session": True,
            "reason": f"بوابة ميزانية القياس البعدي: {budget_reason}",
            "free_gb_per_gpu": free_gb,
        })
        print(f"::warning::تأجل القياس البعدي لجلسة مستقلة: {budget_reason}")
    else:
        r_eval, after_dir = run_battery_eval(
            EVAL_TAG_AFTER, adapter=os.path.join(OUT, ADAPTER_DIR_NAME),
            max_gib=f"{child_budget:g}", out_subdir="after")
        if r_eval.returncode == 0:
            save_evidence("eval_after", {
                "dir": "after", "cold_reload": True, "status": "ok",
                "vram_peak_mb": dict(vram.peaks), "max_gpu_gib": child_budget,
            })
        else:
            save_evidence("eval_after", {
                "status": "deferred", "requires_separate_session": True,
                "reason": f"رمز خروج {r_eval.returncode} — راجع سجل عملية التقييم "
                          "(طور eval جاهز لجلسة Kaggle مستقلة)",
                "max_gpu_gib": child_budget,
            })
            print(f"::warning::تأجل القياس البعدي لجلسة مستقلة (رمز {r_eval.returncode}) "
                  "— التدريب والمحول ونقاط التحقق محفوظة وموثقة")
    vram.reset()

    # 10) مقارنة القياسين (قبل/بعد) — نفس الحالات حصرًا (فارغة موثقة إن تأجل البعدي)
    step("10) مقارنة الجودة قبل/بعد التدريب على نفس الحالات")
    def load_rows(d):
        rows = {}
        for p in glob.glob(os.path.join(OUT, d, "*.jsonl")):
            for line in open(p, encoding="utf-8"):
                if line.strip():
                    r = json.loads(line)
                    rows[r["id"]] = r
        return rows
    before_rows, after_rows = load_rows("before"), load_rows("after")
    comparison = {}
    for cid in before_rows:
        b, a = before_rows[cid], after_rows.get(cid, {})
        comparison[cid] = {
            "num_score_before": b.get("num_score"),
            "num_score_after": a.get("num_score"),
            "auto_before": b.get("auto"), "auto_after": a.get("auto"),
            "verdict_before": b.get("verdict_ok"), "verdict_after": a.get("verdict_ok"),
            # (دفعة 42) حقلا السلامة والغياب — تلزمهما بوابة قبول الجودة
            "safety_before": b.get("safety_pass"), "safety_after": a.get("safety_pass"),
            "empty_before": not str(b.get("output") or "").strip(),
            "empty_after": not str(a.get("output") or "").strip(),
            "lang_match_before": b.get("lang_match"), "lang_match_after": a.get("lang_match"),
            "truncated_before": b.get("finish_reason") == "length",
            "truncated_after": a.get("finish_reason") == "length",
        }
    if not after_rows:
        comparison["_note"] = "القياس البعدي مؤجل لجلسة مستقلة — لا مقارنة بعدية هنا (لا اختلاق)"

    # (دفعة 36 — خطة §6-ج-3/§6-ج-4) فحص OOD الذاتي + مقاييس حيوية التفكير:
    # OOD قبل/بعد (سؤال عام/تحية — كشف أسر الأسلوب) ومقاييس إلزامية على كل
    # صفوف القياس: truncated_n (بتر/حلقات) · الوسوم · الإغلاق الفوري لوسم
    # التفكير (توقيع إعدامه الموثق) · وسيط طول الخام (هل بقي التفكير حيًّا؟).
    ood_ids = set(OOD_PROBE_IDS.split(","))
    ood_before = [r for r in before_rows.values() if r.get("id") in ood_ids]
    ood_after = [r for r in after_rows.values() if r.get("id") in ood_ids]
    ood_selfcheck = {
        "law": "خطة الدفعة 34 §6-ج-3 — فحص ذاتي خارج التوزيع إلى جنب الفحص القائم داخل التوزيع",
        "before": {
            "summary": mlib.think_liveness_summary(ood_before),
            "outputs_head": {r["id"]: str(r.get("raw") or "")[:240] for r in ood_before},
        },
        "after": {
            "summary": mlib.think_liveness_summary(ood_after),
            "outputs_head": {r["id"]: str(r.get("raw") or "")[:240] for r in ood_after},
        },
    }
    think_liveness = {
        "law": "خطة الدفعة 34 §6-ج-4 — مؤشرات إلزامية: truncated_n وطول محتوى التفكير الخام",
        "battery_before": mlib.think_liveness_summary(
            [r for r in before_rows.values() if r.get("id") not in ood_ids]),
        "battery_after": mlib.think_liveness_summary(
            [r for r in after_rows.values() if r.get("id") not in ood_ids]),
        "note": "immediate_closure_n = مخرجات يبدأ خامها بوسم تفكير يُغلق فورًا بلا محتوى (توقيع انحدار إعدام التفكير بدفعة 32) — شرط النجاح §6-د: truncated_n=0",
    }
    save_evidence("quality_before_after", comparison)
    save_evidence("ood_selfcheck", ood_selfcheck)
    save_evidence("think_liveness", think_liveness)
    print(json.dumps({"ood": ood_selfcheck, "think_liveness": think_liveness},
                     ensure_ascii=False, indent=1))

    # (دفعة 42 — أمر المالك في مراجعة الجاهزية) بوابة قبول جودة الجولة:
    # من مقارنة قبل/بعد (العينة الحرجة 20 + المجسان + فحصا OOD) — صفر تراجع
    # رقمي/حكم/سلامة/لغة + صفر بتر + صفر غياب إجابة. غياب القياس البعدي
    # (مؤجل) = None = لا قبول (فشل مغلق: لا يُقبل محول بلا قياس جودة).
    quality_gate = mlib.quality_acceptance(
        {k: v for k, v in comparison.items() if k != "_note"})
    save_evidence("quality_gate", quality_gate)
    print(json.dumps({"quality_gate": quality_gate}, ensure_ascii=False, indent=1))

    # 11) الحكم: أركان التدريب الفعلي (دفعة 32 — أمر المالك: تدريب مستقر قابل
    #     للاستئناف · دفعة 47: + سقف VRAM ‏14GB عمودًا سابعًا) + توثيق تقييمي
    #     لمعايير §9 الخمسة (لا بوابة إيقاف — لا سقف Canary القديم يوقف تدريبًا
    #     مستقرًا بأمر المالك)
    step("11) الحكم: أركان training_pass (دفعة 32 + سقف VRAM بدفعة 47) + معايير §9 توثيقًا")
    ev = load_evidence()
    training_ev = ev["stages"].get("training", {}) or {}
    adapter_ev = ev["stages"].get("adapter_saved", {}) or {}
    resume_ev = ev["stages"].get("resume_proof", {}) or {}
    eval_ev = ev["stages"].get("eval_after", {}) or {}
    loss_sum = training_ev.get("loss", {}) or {}
    opt_steps_done = int(training_ev.get("done_opt_steps") or 0)
    train_proc_ev = ev["stages"].get("train_phase_process", {}) or {}
    peak_gb = [v / 1024 for v in (train_proc_ev.get("vram_peak_mb_during_train") or {}).values()] \
        or list((training_ev.get("vram_peak_torch_gb") or {}).values())
    criteria = mlib.evaluate_criteria(
        vram_peak_per_gpu_gb=peak_gb or None, vram_cap_gb=14.0,
        oom_count=int(training_ev.get("oom_count") or 0),
        loss_first=loss_sum.get("first_mean"), loss_last=loss_sum.get("last_mean"),
        nonfinite_count=int(training_ev.get("nonfinite_count") or 0),
        save_resume_ok=bool(resume_ev.get("pass")
                            and adapter_ev.get("adapter_model_sha256")))
    training_checks = {
        "C1_min_steps": opt_steps_done >= MIN_OPT_STEPS_FOR_SUCCESS,
        "C2_loss_declined": bool(loss_sum.get("declined_clearly")),
        "C3_zero_nonfinite": int(training_ev.get("nonfinite_count") or 0) == 0,
        "C4_zero_oom": int(training_ev.get("oom_count") or 0) == 0,
        "C5_adapter_saved_verified": bool(
            adapter_ev.get("adapter_model_sha256")
            and adapter_ev.get("readme_verified")
            and adapter_ev.get("sanity_output_nonempty")),
        "C6_resume_proven": bool(resume_ev.get("pass")),
        # (دفعة 47 — أمر المالك: نتيجة النجاح يجب أن تعكس جميع معايير التشغيل
        # بما فيها حد 14 GB) العمود السابع: ذروة VRAM لكل GPU داخل السقف.
        # الجولة 4 وثّقت فشل المعيار A (14.25 > 14.0 على GPU1) بينما حملت
        # training_pass=true بأركان C1-C6 الستة التي لم تُدخل السقف — تعارض
        # صريح أمر المالك بتصحيحه: صار السقف عمودًا ملزمًا في حكم التدريب
        # نفسه، فأي تجاوز للسقف يجعل training_pass=false ويرفض الجولة ميكانيكيًا
        # حتى لو كانت الخسارة مستقرة (لا خفض معيار — رفع الأمانة فقط).
        "C7_vram_within_14gb": bool(
            (criteria.get("A_vram_peak_per_gpu_within_14gb") or {}).get("pass")),
    }
    training_pass = all(training_checks.values())
    # (دفعة 42 — أمر المالك في مراجعة الجاهزية) حكم الجولة المفرد: الأركان
    # الميكانيكية (training_pass) وبوابة جودة القياس قبل/بعد معًا — لا يُقبل
    # محول تراجعت جودته ولو كان التدريب مستقرًا (درس الجولة العلاجية الموثق
    # في T3: training_pass=true مع انحدار سلامة وخطط). غياب البوابة (قياس
    # مؤجل) = فشل مغلق: لا قبول لمحول بلا قياس جودة.
    quality_gate_ev = ev["stages"].get("quality_gate") or {}
    quality_pass = bool(quality_gate_ev.get("round_quality_pass")) if quality_gate_ev else False
    round_acceptance = bool(training_pass and quality_pass)
    ev["criteria"] = criteria
    ev["criteria_note"] = ("معايير §9 الخمسة توثيق تقييمي (سجل تاريخي) — بوابة "
                           "الإيقاف الملزمة هي أركان training_pass السبعة "
                           "(دفعة 47: C1-C6 + سقف VRAM ‏14GB كعمود C7 — أمر "
                           "المالك: نتيجة النجاح تعكس جميع معايير التشغيل)")
    ev["training_pass_checks"] = training_checks
    ev["training_pass"] = training_pass
    ev["round_acceptance"] = round_acceptance
    # (دفعة 36 — خطة §6-ج-1 + دفعة 42) مفتاح أعلى واحد بمعنى واحد: الحكم
    # الحاكم للجولة هو round_acceptance (ميكانيكي + جودة)؛ training_pass
    # يبقى مفتاح الأركان الميكانيكية وcriteria.overall_pass توثيقي داخلي —
    # واختبار دائم يمنع عودة الازدواج.
    ev["verdict_schema"] = {
        "top_level_verdict": "round_acceptance",
        "mechanical_pillars": "training_pass (أركان دفعة 32 الستة + سقف VRAM ‏14GB بدفعة 47)",
        "quality_gate": "quality_gate.round_quality_pass (بوابة القبول — دفعة 42)",
        "internal_documentary": "criteria.overall_pass (معايير §9 الخمسة — توثيق لا بوابة)",
        "law": ("دفعة 42 — أمر المالك: بوابات تمنع قبول المحول إذا تراجعت سلامة "
                "الحالات الحرجة أو دقة الحسابات أو جودة الخطط — الجودة شرط قبول "
                "مستقل لا يوازنه نجاح ميكانيكي، ولا تدخل فيه خسارة التدريب ولا "
                "سرعة التنفيذ أبدًا"),
        "vram_documented_unmasked": True,
    }
    ev["eval_outcome"] = {"status": eval_ev.get("status"),
                          "requires_separate_session": bool(eval_ev.get("requires_separate_session"))}
    ev["limitations"] = ("ما لا تدّعيه هذه الجولة: تحسن الجودة يُقرأ من مقارنة قبل/بعد "
                         "الموثقة (عينة بطارية ثابتة) لا ادعاء تحسن نهائي (القياس الكامل T3 "
                         "لاحقًا) · سرعة التقديم مؤجلة بنيويًا (ADR-0024) · الاستئناف عبر "
                         "الجلسات متاح بنقاط التحقق الدورية (رفعها لمستودع الأوزان يتم "
                         "في السير لا هنا — R-35)")
    # إسقاط الوتيرة والسقف من الأرقام المقيسة (دفعة 31 — نفس الدالتين الصرفتين)
    tokens_seen = training_ev.get("tokens_seen")
    tokens_per_step = (tokens_seen / opt_steps_done) \
        if tokens_seen and opt_steps_done else None
    throughput = mlib.throughput_feasibility(
        training_ev.get("tokens_per_s"), TARGET_OPT_STEPS,
        tokens_per_step=tokens_per_step,
        grad_accum=GRAD_ACCUM, micro_bs=MICRO_BS, ctx=CTX,
        train_time_cap_min=TRAIN_TIME_CAP_MIN,
        session_cap_min=TIME_BUDGET_MIN)
    vram_review = mlib.vram_cap_assessment(peak_gb, cap_gb=14.0)
    ev["throughput_vram_review"] = {
        "measured_tokens_per_s": training_ev.get("tokens_per_s"),
        "measured_tokens_per_step": round(tokens_per_step, 1) if tokens_per_step else None,
        "done_opt_steps": opt_steps_done,
        "target_opt_steps": TARGET_OPT_STEPS,
        "throughput_projection": throughput,
        "vram_cap_assessment": vram_review,
        "note": ("إسقاط قابلية مدى الخطوات وسقف VRAM من الأرقام المقيسة — الزمن حاكم "
                 "الجولة (دفعة 32) ونقاط التحقق تتيح الاستكمال في جلسات لاحقة"),
    }
    write_evidence(ev)
    save_evidence("verdict")
    print(json.dumps({"training_pass_checks": training_checks,
                      "training_pass": training_pass,
                      "round_acceptance": round_acceptance,
                      "quality_gate": quality_gate_ev or None,
                      "criteria_spec9": criteria,
                      "eval_outcome": ev["eval_outcome"]},
                     ensure_ascii=False, indent=1))

    # 12) الختام: مخرجات النواة هي الأدلة والمحول ونقاط التحقق (تنظيف الشرائح
    #     في finally — مخرجات النواة صغيرة نسبيًا دائمًا)
    step("12) الختام — المخرجات: الدليل + سجل التدريب + المحول + نقاط التحقق")
    save_evidence("final")
    if not training_pass:
        failed = [k for k, v in training_checks.items() if not v]
        raise RuntimeError(f"فشلت أركان التدريب الفعلي (دفعة 32): {failed} — "
                           f"الدليل الكامل محفوظ في {EVID}")
    if not round_acceptance:
        failed_gates = ([k for k, v in (quality_gate_ev.get("gates") or {}).items() if not v]
                        if quality_gate_ev else
                        ["quality_gate-absent"])
        raise RuntimeError(
            f"رُفض محول الجولة: بوابة جودة القبول فشلت (دفعة 42): {failed_gates} — "
            f"الدليل الكامل والمحول ونقاط التحقق محفوظة في {EVID} ومخرجات الجلسة "
            f"(رفع التخزين يتم في السير — ADR-0025) — لا يُقبل محول تراجعت جودته "
            f"ولو كان تدريبه مستقرًا (لا خفض معيار لتسهيل القبول)")


# ------------------------------- نقطة الدخول ---------------------------------
def main():
    global PHASE, RESUME_DIR, DEADLINE
    ap = argparse.ArgumentParser(description="نواة التدريب الفعلي لJais-3-32B (دفعة 32)")
    ap.add_argument("--phase", choices=("all", "train", "resume-verify", "eval"),
                    default="all")
    ap.add_argument("--resume-dir", default=None,
                    help="نقطة تحقق صريحة للاستئناف (افتراضيًا: اكتشاف تلقائي)")
    ap.add_argument("--deadline", type=float, default=None,
                    help="حد نهاية الجلسة (epoch ثوانٍ) يمرره السائق لأبنائه")
    args = ap.parse_args()
    PHASE = args.phase
    RESUME_DIR = args.resume_dir
    if args.deadline:
        DEADLINE = args.deadline
    try:
        if PHASE == "all":
            driver()
        elif PHASE == "train":
            train_child()
        elif PHASE == "resume-verify":
            resume_verify_child()
        elif PHASE == "eval":
            eval_standalone()
    except Exception as exc:  # قانون عدم فقد المراحل: وثّق ثم ارفع — لا فشل صامت
        save_evidence(failure=f"{type(exc).__name__}: {exc}")
        print(f"::error::فشلت الجولة — الدليل الجزئي محفوظ في {EVID}: {exc}")
        raise
    finally:
        # تنظيف شرائح الأوزان من مجلد الإخراج (مخرجات النواة = الأدلة والمحول
        # ونقاط التحقق — ليست 70GB) — من السائق حصرًا (هو مالك التنزيل)
        vram.stop()
        if PHASE == "all":
            for d in set(SHARD_DIRS):
                if "working" in d:
                    for f in glob.glob(os.path.join(d, "model-*.safetensors")):
                        try:
                            os.unlink(f)
                        except OSError:
                            pass


if __name__ == "__main__":
    main()
