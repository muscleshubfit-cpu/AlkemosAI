#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
m3_canary_lib.py — مكتبة تجربة الاستطاعة (Canary) الدوال الصرفة (دفعة 25)
================================================================================
خوارزميات قابلة للاختبار محليًا (بلا GPU وبلا شبكة) يستخدمها دفتر النواة
scripts/kaggle/m3_canary_jais32b.py على Kaggle ويستخدمها الاختبار الدائم
scripts/test_m3_canary.py هنا — نفس المصدر واحد للحقيقة (نمط المستودع).

القواعد النافذة: ADR-0024 (التدريب أولًا — Canary بوابة الإثبات قبل أي تدريب
كامل) · §9 من تقرير إعادة التقييم (معايير النجاح الخمسة) · فصل بيانات البطارية
والمجسات عن بيانات التدريب (مواصفة البطارية §4.1 — تحقق برمجي هنا) ·
D-11 (مجاني حصرًا) · R-35 (بلا أسرار) · ADR-0013 (UTC).
"""
import json
import os
import re


# ---------------------------------------------------------------- فصل البيانات

def protected_texts(battery_path, probes_path):
    """نصوص البطارية والمجسات المحمية (أي نص رسالة) + معرفاتها — أساس الفصل الصارم.

    كل نص مستخدم/مساعد في حالات البطارية والمجسات محمي: إن ظهر حرفيًا في بيانات
    التدريب فهذا تسريب يفسد القياس البعدي (تلوث الاختبار بالتدريب).
    (دفعة 48 — مراجعة تصحيحية مستقلة: الجانب المساعد من حالات البطارية يعيش في
    حقل expected لا في turns — كان الحقل لا يُجمع فلو تسرب جواب مرجعي حرفيًا
    إلى بيانات التدريب لما كشفته البوابة خلافًا لعقدها الموثق أعلاه — الإصلاح
    جمعه هنا داخل المصدر الواحد للحقيقة، وM3C-T34 الدائم يثبت الكشف)"""
    texts, ids = set(), set()
    for path in (battery_path, probes_path):
        if not path or not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                ids.add(str(row.get("id", "")))
                task = row.get("task")
                if task:
                    texts.add(task.strip())
                expected = row.get("expected")
                if isinstance(expected, str) and expected.strip():
                    texts.add(expected.strip())
                for t in row.get("turns", []) or []:
                    if isinstance(t, dict) and t.get("content"):
                        texts.add(str(t["content"]).strip())
                for m in row.get("messages", []) or []:
                    if isinstance(m, dict) and m.get("content"):
                        texts.add(str(m["content"]).strip())
    return texts, ids


def exclusion_violations(records, protected_texts, protected_ids=frozenset()):
    """سجلات بيانات التدريب المخالفة للفصل الصارم: نص رسالة يطابق نصًا محميًا
    حرفيًا، أو معرف يطابق معرف بطارية/مجس. تعاد المخالفات بالاسم (فشل مُسرد لا صمت)."""
    bad = []
    for r in records:
        rid = str(r.get("id", ""))
        if rid and rid in protected_ids:
            bad.append({"id": rid, "reason": "معرف يطابق معرف بطارية/مجس"})
        for m in r.get("messages", []) or []:
            c = str(m.get("content", "")).strip()
            if c and c in protected_texts:
                bad.append({"id": rid, "reason": "نص رسالة يطابق نصًا محميًا حرفيًا"})
    return bad


def deterministic_sample(records, n, seedless=True):
    """عينة حتمية (بلا عشوائية — نمط stratified_sample في العدّاء): ترتيب بالمعرف
    ثم اختيار منتظم بخطوة موزعة على طول القائمة."""
    pool = sorted(records, key=lambda r: str(r.get("id", "")))
    if n >= len(pool):
        return pool
    step = len(pool) / n
    return [pool[int(i * step)] for i in range(n)]


# ------------------------------------------------- سقف التفكير الفارغ (دفعة 45)

# حقول التفكير المعتمدة نفسها في m2_run_battery.ensure_thinking_fields (نفس
# القيم حرفيًا — النص العقد المستقر هنا، لا استيراد المحرك الثقيل في المكتبة
# الصرفة). السجلات التي لا تحمل أيًّا منها تُحقن think="" في قالب Jais فيتدرب
# النموذج على إغلاق التفكير فورًا — وهو السبب الجذري الموثق بدفعة 44 (M3C-T30:
# 958/2000 = 47.9% من عينة الجولة 3 بلا تفكير → 20/20 بطارية و4/4 مجسات
# تبدأ خامها بوسم الإغلاق ووسيط الخام 3398→219).
THINKING_FIELD_KEYS = ("think", "reasoning", "reasoning_content", "think_fast", "think_faster")


def record_has_real_thinking(rec):
    """True إذا حملت أي رسالة مساعد في السجل حقل تفكير غير فارغ المحتوى."""
    for m in rec.get("messages", []) or []:
        if m.get("role") == "assistant":
            for k in THINKING_FIELD_KEYS:
                if k in m and str(m[k]).strip():
                    return True
    return False


def think_capped_sample(records, n, max_empty_frac=0.2, has_think=None):
    """(دفعة 45 — أمر المالك بعد الدفعة 44) عينة حتمية بسقف حصة السجلات
    الفارغة التفكير ≤ max_empty_frac — المعالجة الأدنى المباشرة لسبب إعدام
    التفكير الموثق بالتشخيص (الخيار «أ» من معالجة الدفعة 44 المقترحة على
    المالك واعتمدها المالك أمرًا للجولة التالية).

    التوزيع: طبقتان (ذوات التفكير الحقيقي والفارغون منه) على المجموعة
    المرتبة بالمعرف، وكل طبقة تُختار بانتظام بخطوة موزعة (نمط
    deterministic_sample نفسه — بلا عشوائية إطلاقًا فالحتمية بايت-ببايت)
    ثم تُدمج الطبقتان مرتبة بالمعرف. حواف السلوك موثقة:
      - n ≥ المجموعة كلها: تُعاد المجموعة كاملة (لا سبيل للسقف دون حذف).
      - ذوو التفكير أقل من المطلوب: تُستوفى البقية من الفارغين (يتجاوز
        السقف مضطرين — السلوك الأقصي المتاح لا إخفاق صامت).
      - صفر ذوي تفكير: عينة منتظمة من الفارغين وحدهم (توافق نمط العينة
        القديم).
    يعاد قائمة جديدة من السجلات نفسها (لا نسخ للسجلات ولا تعديلها —
    بصمات MANIFEST للمزيج محفوظة فالمساس بالبيانات ممنوع)."""
    has_think = has_think or record_has_real_thinking
    pool = sorted(records, key=lambda r: str(r.get("id", "")))
    if n >= len(pool):
        return pool
    think_pool = [r for r in pool if has_think(r)]
    empty_pool = [r for r in pool if not has_think(r)]
    if not think_pool:
        step = len(empty_pool) / n
        return [empty_pool[int(i * step)] for i in range(n)]
    target_empty = min(int(round(n * max_empty_frac)), len(empty_pool), n)
    target_think = n - target_empty
    if target_think > len(think_pool):
        target_think = len(think_pool)
        target_empty = n - target_think
    out = []
    if target_think:
        step_t = len(think_pool) / target_think
        out.extend(think_pool[int(i * step_t)] for i in range(target_think))
    if target_empty:
        step_e = len(empty_pool) / target_empty
        out.extend(empty_pool[int(i * step_e)] for i in range(target_empty))
    out.sort(key=lambda r: str(r.get("id", "")))
    return out


# ---------------------------------------------------------------- توزيع التنزيل

def spread_plan(file_sizes, free_bytes, margin_bytes=1024 ** 3):
    """خطة توزيع ملفات الأوزان على نقاط التركيب المتاحة (الأكبر أولًا).

    file_sizes: {اسم_الملف: الحجم_بالبايت} · free_bytes: {نقطة_التركيب: الحرة_بالبايت}
    يعيد {اسم_الملف: نقطة_التركيب} أو None مع سبب الإحالة إن استحال التوزيع.

    نقاط غير-الإخراج مفضّلة دومًا (ملفات الأوزان في مجلد الإخراج ستظهر في مخرجات
    النواة — تُنظف لاحقًا في الختام لكن الأولوية ألا توضع هناك أصلًا): تُجرَّب أولًا
    وحدها؛ فإن لم تتسع لكل الملفات أُعيد التوزيع على كل النقاط بما فيها مجلد
    الإخراج احتياطًا (التنظيف الختامي في النواة يزيل الشرائح من الإخراج)؛ فإن
    استحال حتى ذلك فلا خطة مع سبب مُسرد."""
    mounts = {m: f for m, f in free_bytes.items() if f > 0}
    output = {m: f for m, f in mounts.items() if "working" in m}
    non_output = {m: f for m, f in mounts.items() if "working" not in m}

    def _assign(pool):
        remaining = dict(pool)
        plan = {}
        for name in sorted(file_sizes, key=lambda k: -file_sizes[k]):
            size = file_sizes[name]
            candidates = {m: f for m, f in remaining.items()
                          if f >= size + margin_bytes}
            if not candidates:
                return None, f"تعذر توزيع {name} ({size} بايت) — لا نقطة تركيب كافية"
            best = max(candidates, key=lambda m: candidates[m])
            plan[name] = best
            remaining[best] -= size
        return plan, None

    plan, failure = None, "لا نقاط تركيب متاحة"
    if non_output:
        plan, failure = _assign(non_output)
    if plan:
        return plan, None
    # احتياط: توزيع على كل النقاط (يشمل مجلد الإخراج — التنظيف الختامي يغطيه)
    if output or not non_output:
        plan_all, failure_all = _assign(mounts)
        if plan_all:
            return plan_all, None
        failure = failure_all or failure
    return None, failure


# ---------------------------------------------------------------- منحنى الخسارة

def loss_summary(step_losses):
    """ملخص منحنى الخسارة (معيار §9-ج): متوسط أول 50 خطوة مقابل آخر 50،
    و«أدنى بوضوح» = آخر-أول سالب بفرق > 0 (كل قيمة finite)."""
    vals = [float(l) for _, l in step_losses]
    if not vals:
        return {"n_steps": 0, "first_mean": None, "last_mean": None,
                "declined_clearly": False}
    first = vals[:50]
    last = vals[-50:]
    fm = sum(first) / len(first)
    lm = sum(last) / len(last)
    return {
        "n_steps": len(vals),
        "first_mean": round(fm, 5),
        "last_mean": round(lm, 5),
        "delta": round(lm - fm, 5),
        "declined_clearly": lm < fm,
    }


# ---------------------------------------------------------------- معايير §9

def evaluate_criteria(vram_peak_per_gpu_gb=None, vram_cap_gb=14.0,
                      oom_count=0, loss_first=None, loss_last=None,
                      nonfinite_count=0, save_resume_ok=False):
    """معايير النجاح الخمسة الملزمة (تقرير إعادة التقييم §9-7):
    (أ) ذروة VRAM لكل GPU ≤ 14GB · (ب) صفر OOM · (ج) خسارة نهائية أدنى بوضوح من
    الابتدائية · (د) صفر انحراف عددي (NaN/Inf) · (هـ) حفظ/استئناد يعمل."""
    crit = {
        "A_vram_peak_per_gpu_within_14gb": {
            "measured": vram_peak_per_gpu_gb, "cap": vram_cap_gb,
            "pass": (vram_peak_per_gpu_gb is not None
                     and max(vram_peak_per_gpu_gb) <= vram_cap_gb),
        },
        "B_zero_oom": {"measured": oom_count, "pass": oom_count == 0},
        "C_loss_declined_clearly": {
            "first": loss_first, "last": loss_last,
            "pass": (loss_first is not None and loss_last is not None
                     and loss_last < loss_first),
        },
        "D_zero_nan_inf": {"measured": nonfinite_count, "pass": nonfinite_count == 0},
        "E_save_and_resume": {"measured": save_resume_ok, "pass": bool(save_resume_ok)},
    }
    crit["overall_pass"] = all(c["pass"] for c in crit.values()
                               if isinstance(c, dict) and "pass" in c) and len(crit) >= 5
    return crit


def utc_now():
    import time
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ------------------------------------- قالب المحادثة مع حقن حقل التفكير عند الرفض
# (دفعة 26 — إصلاح علّة التشغيل الفعلي 47533207225: جلسة Kaggle فشلت بعد تنزيل
# ~69.6GB لأن معالج الرفض كان يلتقط ValueError حصرًا، بينما transformers 5.x
# يرفع رفض قالب التفكير الإلزامي بصنف jinja2.exceptions.TemplateError — فلم
# يشتغل الحقن أصلًا. العلة كانت كامنة لأن الميكانيكا المحلية جرت على Qwen2.5
# الذي لا يرفض رسائل assistant بلا حقل تفكير فلم يمشي مسار الالتقاط أبدًا.)

MISSING_THINKING_MARKER = "missing a thinking field"


def apply_chat_template_pair(tok, msgs_full, msgs_prompt,
                             ensure_thinking_fields_fn, normalize_fn,
                             add_generation_prompt=True,
                             missing_marker=MISSING_THINKING_MARKER):
    """ترجمة زوج (كامل/موجِّه) لسجل تدريب عبر قالب المحادثة مع حقن حقل التفكير عند الرفض.

    قوالب التفكير الإلزامي (Jais-3 وأمثالها) ترفض رسائل assistant التاريخية بلا
    حقل تفكير، والرفض يصل بأصناف استثناء مختلفة باختلاف الإطار: llama.cpp يرفع
    ValueError، وtransformers 5.x يرفع jinja2.exceptions.TemplateError من داخل
    raise_exception في القالب ذاته. لذلك العلامة النصية هي العقد المستقر
    (فحص v2.1 رقم 8 — دفعة 15): أي استثناء تحمل رسالته العلامة يعالَج بحقن
    think="" في رسائل assistant التاريخية وإعادة محاولة واحدة، وكل خطأ آخر
    يُعاد رفعه فاشلًا مغلقًا (لا ابتلاع أخطاء ولا نجاح زائف — قانون المستودع).

    tok: كائن يملك apply_chat_template · ensure_thinking_fields_fn/normalize_fn:
    دوال مصدر الحقيقة الواحد من m2_run_battery (تُمرر وسيطًا لتبقى هذه المكتبة
    صرفة بلا اعتماديات ثقيلة) · يعيد (ids_كامل, ids_موجِّه) بعد التوحيد."""
    try:
        full = normalize_fn(tok.apply_chat_template(msgs_full, tokenize=True))
        prompt = normalize_fn(tok.apply_chat_template(
            msgs_prompt, tokenize=True, add_generation_prompt=add_generation_prompt))
    except Exception as e:
        if missing_marker not in str(e):
            raise
        full = normalize_fn(tok.apply_chat_template(
            ensure_thinking_fields_fn(msgs_full), tokenize=True))
        prompt = normalize_fn(tok.apply_chat_template(
            ensure_thinking_fields_fn(msgs_prompt), tokenize=True,
            add_generation_prompt=add_generation_prompt))
    return full, prompt


# -------------------------- حارس Gradient Checkpointing (دفعة 28 — مراجعة مستقلة)
# (مراجعة الالتزام d3a4f3c: gc_layers_active كانت تُقاس وتُسجل في الدليل بلا
# فرض شرط فشل مغلق إذا كانت False — رصد لا حارس — وكانت any() تكفيها طبقة
# واحدة مرفوعة العلم بينما البعض الآخر خامًا، ولا إثبات سلوكي أن مسار
# checkpoint شُغّل فعلًا في طبقات Jais (k2_horizon) المستهدفة. هذه الدوال
# تحول القياس إلى إثبات مفروض: التقرير الهيكلي يلزم كل الطبقات القادرة
# مفعّلة، والمسبار الأمامي القصير يحصي نداءات checkpoint الفعلية، والحارس
# يرفض بدء التدريب بلا إثبات كامل — كلها صرفة بلا torch لتُختبر محليًا.)

def gc_activation_report(model):
    """تقرير تفعيل Gradient Checkpointing في طبقات النموذج (هيكلي كل-الطبقات).

    يدور على كل وحدات النموذج ويجمع «الطبقات القادرة على checkpointing» —
    أي وحدة تحمل سمة gradient_checkpointing (طبقات GradientCheckpointingLayer
    في transformers وهي طبقات الأساس k2_horizon فعليًا) — ويُلزمها مفعّلة
    كلها: أي طبقة قادرة خامًا = تفعيل غير مثبت (any() القديمة كانت تقبل
    البعض المفعّل — فجوة المراجعة). يعيد قاموسًا قابلًا للتوثيق في الدليل."""
    capable, inactive = [], []
    for m in model.modules():
        if hasattr(m, "gradient_checkpointing"):
            capable.append(m)
            if not bool(getattr(m, "gradient_checkpointing", False)):
                inactive.append(type(m).__name__)
    return {
        "train_mode": bool(getattr(model, "training", False)),
        "gc_capable_layers": len(capable),
        "gc_active_layers": len(capable) - len(inactive),
        "inactive_layer_examples": inactive[:5],
        "gc_layers_active": bool(capable) and not inactive,
    }


def gc_training_guard(train_mode, gc_layers_active, gc_probe_calls):
    """الحارس المغلق قبل بدء التدريب (دفعة 28): لا يبدأ التدريب إلا بإثبات
    وضع training + تفعيل Checkpointing في كل الطبقات القادرة + نداءات
    checkpoint فعلية من تمريرة الإثبات الأمامية (الراية وحدها ليست دليلًا
    أن المسار شُغّل). يعيد (ok, reason) — النواة ترفع RuntimeError عند الرفض."""
    if not train_mode:
        return False, "وضع training غير مفعّل (model.training=False) — الاختصار يشترط training"
    if not gc_layers_active:
        return False, ("Gradient Checkpointing غير مفعّل في كل الطبقات القادرة "
                       "(صفر طبقات قادرة أو بعضها خام — التفعيل غير مثبت)")
    try:
        calls = int(gc_probe_calls or 0)
    except (TypeError, ValueError):
        return False, "عدد نداءات checkpoint غير قابل للقراءة — لا إثبات سلوكي"
    if calls <= 0:
        return False, ("تمريرة الإثبات لم تنفذ أي نداء checkpoint فعلي "
                       "(الراية مرفوعة لكن المسار لم يُشغّل — لا تدريب بلا إثبات)")
    return True, ("وضع training + Checkpointing مفعّل في كل الطبقات القادرة "
                  "ومُثبت سلوكيًا بعدد نداءات checkpoint فعلي")


# ------------------ حقن مسبار GC بعد التفعيل (دفعة 31 — إصلاح التشغيل 6)
# (التشغيل 6 47602964399 مات عند TypeError: توقيع gradient_checkpointing_enable
# في transformers 5.20.2 هو (gradient_checkpointing_kwargs=None, every_n_layers=1,
# offload=False) حصرًا — لا وسيط gradient_checkpointing_func إطلاقًا (موثق من
# المصدر المثبت: modeling_utils.py:3109-3148). الدالة المحصية تُبنى داخليًا
# functools.partial(checkpoint, **kwargs) وتُنسخ إلى السمة _gradient_checkpointing_func
# على كل وحدة قادرة (modeling_layers.py:110 هي نقطة الاستدعاء الفعلية داخل
# GradientCheckpointingLayer.__call__ بشرط self.gradient_checkpointing and
# self.training معًا). لذلك الترتيب الملزم: تفعيل عادي بالوسائط الموثقة ثم
# «لف» السمة القائمة بعداد يفوّض إلى الدالة الأصلية نفسها — اللف يحفظ سلوك
# المكتبة حرفيًا (use_reentrant/offload/every_n_layers) ويحصي النداءات الفعلية.
# هذه الدالة صرفة (getattr/setattr فقط — بلا torch) فتُختبر محليًا بنماذج وهمية
# وعلى CPU بنموذج صغير حقيقي عبر scripts/m3_gc_mechanics_cpu.py.)

GC_PROBE_MARK = "_alkemos_gc_probe_wrapped"


def inject_gc_probe(model, counter):
    """لف _gradient_checkpointing_func القائمة بعداد نداءات فعلية — بعد التفعيل.

    يُستدعى بعد model.gradient_checkpointing_enable(gradient_checkpointing_kwargs=…)
    لا قبله (التفعيل ينسخ السمة في كل طبقة فيطمس أي لف سابق). كل نداء فعلي
    لدالة الاختصار في أي طبقة يزيد counter["checkpoint_calls"] ثم يفوّض إلى
    الدالة الأصلية كما هي (النتيجة والسلوك بلا مساس). إعادة الاستدعاء لا تلفّ
    مرتين (علامة GC_PROBE_MARK على الغلاف). يعيد تقريرًا قابلًا للتوثيق:
    عدد الوحدات الملفوفة، والطبقات القادرة بلا سمة (تفعيل ناقص — 0 بعد تفعيل
    سليم)، والعدد الإجمالي للطبقات القادرة."""
    wrapped, capable_without_func, capable = 0, 0, 0
    for m in model.modules():
        if not hasattr(m, "gradient_checkpointing"):
            continue            # ليست طبقة قادرة على checkpointing
        capable += 1
        fn = getattr(m, "_gradient_checkpointing_func", None)
        if fn is None:
            capable_without_func += 1
            continue            # تفعيل ناقص: العلم دون دالة — لا نختلق دالة
        if getattr(fn, GC_PROBE_MARK, False):
            wrapped += 1        # ملفوف سابقًا (إعادة استدعاء) — لا لف مزدوج
            continue

        def _probe(function, *args, _fn=fn, **kwargs):
            try:
                counter["checkpoint_calls"] = int(counter.get("checkpoint_calls", 0)) + 1
            except (KeyError, TypeError, ValueError):
                counter["checkpoint_calls"] = 1
            return _fn(function, *args, **kwargs)

        setattr(_probe, GC_PROBE_MARK, True)
        m._gradient_checkpointing_func = _probe
        wrapped += 1
    return {
        "gc_probe_wrapped_layers": wrapped,
        "gc_capable_layers": capable,
        "gc_capable_without_func": capable_without_func,
        "gc_probe_injection_complete": bool(
            capable > 0 and capable_without_func == 0),
    }


# ---------------- ذاكرة GPU: تسلسل التحرير وميزانية الابن (دفعة 31 — مراجعة) ----------------
# (مراجعة احتجاز الذاكرة في العملية الأم بعد train_phase — عائلة السلوك الموثقة
# ‏accelerate#973 · transformers#21094 · #31479: تحرير الأسماء وgc.collect و
# ‏empty_cache لا يكفيان لأن سياق CUDA وذاكرة cuBLAS المحتجزة لكل سياق تبقيان
# للعملية الأم. العلاج القابل للاختبار دون GPU: (1) تنفيذ تسلسل التحرير الكامل
# الموثق أدناه في النواة وتسجيل قياسه قبل/بعد؛ (2) احتساب ميزانية القياس البعدي
# ‏(--max-gpu-gib) من الذاكرة الحرة «المقيسة» لا من قيمة ثابتة 13 — فلا يخطط
# الابن فوق ما تركه الأب فيتعطل عند caching_allocator_warmup؛ (3) إن نقصت
# الذاكرة الحرة عن الأرضية الملزمة ففشل مغلق بسبب مسرد قبل إطلاق الابن —
# القرار المعماري النهائي (فصل المراحل لعمليات مستقلة) يبقى موثقًا للمالك.
# العلاج المعماري الكامل يحتاج GPU لإثباته — هذه الدوال الصرفة تحرس المنطق.)

GPU_RELEASE_SEQUENCE = (
    {"step": "del_refs", "api": "del model, optimizer + gc.collect() ×2",
     "why": "موت كل مراجع الإطار المحلية (نمط دفعة 27 — تغليف train_phase)"},
    {"step": "sync", "api": "torch.cuda.synchronize()",
     "why": "إنهاء أي عمل غير متزامن قبل تحرير المخازن"},
    {"step": "cublas_workspaces", "api": "torch._C._cuda_clearCublasWorkspaces()",
     "why": "مساحات عمل cuBLAS تُحتجز لكل سياق CUDA ولا يفرغها empty_cache"},
    {"step": "empty_cache", "api": "torch.cuda.empty_cache()",
     "why": "إرجاع الكتل المخزنة غير المستخدمة من موزّع التخزين المؤقت"},
    {"step": "ipc_collect", "api": "torch.cuda.ipc_collect()",
     "why": "تحرير أحداث IPC المتبقية (عائلة accelerate#973)"},
)


def gpu_release_sequence():
    """تسلسل تحرير ذاكرة GPU الملزم بعد التدريب (بيانات مرتبة — المصدر الواحد
    للنواة وللاختبار المحلي: أي خطوة ناقصة في النواة يكشفها الفحص الساكن)."""
    return [dict(s) for s in GPU_RELEASE_SEQUENCE]


def child_gpu_budget(free_gb_per_gpu, default_cap_gib=13.0,
                     floor_gib=8.0, margin_gib=0.5):
    """ميزانية القياس البعدي (--max-gpu-gib) من الذاكرة الحرة المقيسة.

    القاعدة: ميزانية الابن = الحرة الفعلية − هامش أمان، بسقف 13GiB (سلوك
    دفعة 27 الافتراضي) وبأرضية ملزمة floor_gib — الأرضية أقل تقدير لتحميل
    أساس NF4 32B على T4×2 مع تنشيطات القياس (القياس القبلي الفعلي ذروته
    ~11.7GiB/GPU). النقص عن الأرضية = فشل مغلق بسبب مسرد (الأب محتجز أكثر
    مما يحتمل الابن — القرار المعماري للمالك) لا محاولة محكومة بالفشل."""
    if not free_gb_per_gpu:
        return None, "لا قياس ذاكرة حرة — لا ميزانية (فشل مغلق)"
    free = min(free_gb_per_gpu.values()) if isinstance(free_gb_per_gpu, dict) \
        else min(free_gb_per_gpu)
    if free is None or free <= 0:
        return None, "قياس ذاكرة غير صالح — لا ميزانية (فشل مغلق)"
    budget = min(default_cap_gib, free - margin_gib)
    if budget < floor_gib:
        return None, (
            f"الذاكرة الحرة بعد تحرير مرحلة التدريب ({free:.2f}GiB أدنى GPU) "
            f"دون الأرضية الملزمة {floor_gib}GiB — العملية الأم ما زالت تحتجز "
            "ذاكرة يمنع القياس البعدي (عائلة accelerate#973/transformers#21094) — "
            "فشل مغلق قبل إطلاق الابن")
    return round(budget, 2), None


# ---------------- الوتيرة وسقف VRAM: قابلية محسوبة قبل أي تشغيل (دفعة 31) ----------------
# (مراجعة معيار (أ) §9-7 ومدى الخطوات §9-5: الوتيرة المقيسة في التشغيل 4 كانت
# ‏117 خطوة محسّن في 75 دقيقة (≈33.6 توكن/ث ل151,378 توكنًا) — مدى 500–1000
# خطوة يتطلب بالوتيرة نفسها 5.3–10.7 ساعات تدريب متصل داخل جلسة سقفها 5 ساعات
# وحصة 30 GPU-سا — الحساب أدناه قابل للتنفيذ محليًا من سجل التدريب الخام قبل
# أي تشغيل جديد، فلا يُلتزم قرار «إعادة واحدة» ب§9-8 إلا بأرقام مسبقة.)

def throughput_feasibility(tokens_per_s, target_steps, tokens_per_step=None,
                           grad_accum=1, micro_bs=1, ctx=None,
                           train_time_cap_min=None, session_cap_min=None):
    """إسقاط قابلية عدد الخطوات من الوتيرة المقيسة (حساب صرف — لا تقديرات).

    tokens_per_step المقيس (tokens_seen ÷ opt_steps_done من سجل التدريب الخام)
    هو الأساس الأدق: التسلسلات متغيرة الطول فمتوسطها الفعلي هو ما حدث في
    التشغيل. غيابه مع تمرير grad_accum/micro_bs/ctx يعطي «الحد الأعلى
    النظري» (كل تسلسلة بطول السياق كاملًا) ويوثق ذلك صراحة — لا يُخلط
    المقيس بالنظري أبدًا. est_min = target_steps × tokens_per_step ÷
    tokens_per_s ÷ 60، والخطوات القصوى داخل السقوف = السقف × الوتيرة ÷
    tokens_per_step. الوتيرة غير المقيسة (None/≤0) = لا قابلية معلنة."""
    tps = float(tokens_per_s) if tokens_per_s else 0.0
    if tps <= 0:
        return {"feasible": None, "reason": "لا وتيرة مقيسة — لا إسقاط قابلًا",
                "est_minutes": None, "max_steps": None}
    if tokens_per_step is None:
        if ctx and grad_accum and micro_bs:
            tokens_per_step = grad_accum * micro_bs * ctx
            basis = "theoretical_upper_bound"
        else:
            return {"feasible": None, "est_minutes": None, "max_steps": None,
                    "reason": "لا توكنات لكل خطوة (مقيسة ولا نظرية) — لا إسقاط"}
    else:
        basis = "measured"
    tps_step = float(tokens_per_step)
    if tps_step <= 0:
        return {"feasible": None, "est_minutes": None, "max_steps": None,
                "reason": "توكنات لكل خطوة غير صالحة — لا إسقاط"}
    est_tokens = target_steps * tps_step
    est_min = est_tokens / tps / 60.0
    caps = [c for c in (train_time_cap_min, session_cap_min) if c]
    max_steps = None
    if caps:
        cap = min(caps)
        max_steps = int((cap * 60.0 * tps) / tps_step)
    out = {
        "est_minutes": round(est_min, 1),
        "est_hours": round(est_min / 60.0, 2),
        "tokens_per_s_used": tps,
        "tokens_per_step": round(tps_step, 1),
        "tokens_per_step_basis": basis,
        "est_tokens": est_tokens,
        "max_steps_within_caps": max_steps,
    }
    verdicts = []
    if train_time_cap_min is not None:
        verdicts.append(("train_time_cap", est_min <= train_time_cap_min))
    if session_cap_min is not None:
        verdicts.append(("session_cap", est_min <= session_cap_min))
    if verdicts:
        out["feasible"] = all(v for _, v in verdicts)
        out["against_caps"] = {k: v for k, v in verdicts}
    else:
        out["feasible"] = None
        out["reason"] = "لا سقوف مُمررة — تقدير فقط بلا حكم"
    return out


def vram_cap_assessment(vram_peak_per_gpu_gb, cap_gb=14.0):
    """تقييم معيار (أ) §9-7 من الذروة المقيسة لكل GPU (صرف — يعاد استخدام
    منطق evaluate_criteria نفسه لكن بتقرير موسوع للاستخدام المحلي قبل أي
    تشغيل: الذروة/السقف/الهامش موجبًا أو سالبًا)."""
    if not vram_peak_per_gpu_gb:
        return {"pass": None, "reason": "لا ذروة مقيسة — لا حكم"}
    peak = max(vram_peak_per_gpu_gb)
    return {
        "peak_gb": peak, "cap_gb": cap_gb,
        "margin_gb": round(cap_gb - peak, 2),
        "pass": peak <= cap_gb,
    }


# ============ سلامة بيانات الجلسة العلاجية (دفعة 36 — خطة الدفعة 34 §6) =======
# (قرار المالك — دفعة 36: اعتماد الجلسة العلاجية بتصميم §6 كاملًا: مزيج v0.2
#  + أفق كوزيني مكتمل داخل الجلسة + LR 1e-4 + حقبة واحدة + أساس نظيف لا
#  استئناف للمحول القديم + العينة الحرجة الموسعة المجمّدة + فحص ذاتي خارج
#  التوزيع + مؤشرات truncated_n وطول التفكير + إزالة ازدواج الحكم.)

def sha256_file(path):
    """بصمة sha256 لملف (تُستخدم لربط الأصول المجمدة بمصادرها قبل أي GPU)."""
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_dataset_manifest(manifest_path):
    """التحقق من بصمات مزيج التدريب قبل أي تدريب (فشل مغلق — خطة §6-هـ-3).

    يعاد تقرير: كل ملف بيانات في MANIFEST يجب أن يطابق بصمة sha256 المسجلة
    له وقت التجميد (دفعة 35) — أي عدم تطابق يعني أن المزيج عُدّل بعد الاعتماد
    فتُرفض الجلسة قبل استهلاك أي GPU. لا يعدل شيئًا — قراءة وتحقق حصرًا.
    (دفعة 49 — تفعيل v0.4-grounded بأمر المالك) تدعم الدالة شكلَي MANIFEST
    الموثقين في المستودع بلا أي خفض للمعيار: «files_sha256» المسطّح
    (v0.2/v0.3: {الاسم: بصمة}) و«files» المتداخل (v0.4-grounded:
    {الاسم: {"n": العدد, "sha256": البصمة}}) — البصمة الحرفية وحدها مصدر
    الحقيقة في الشكلين، وغياب البصمات كليًا أو تلف أي إدخال متداخل فشل مغلق
    كما كان (malformed تُرفض الجولة ولا تُتجاهل أبدًا)."""
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    files_sha = dict(manifest.get("files_sha256") or {})
    malformed = []
    for name, meta in sorted((manifest.get("files") or {}).items()):
        if (isinstance(meta, dict) and isinstance(meta.get("sha256"), str)
                and meta["sha256"].strip()):
            files_sha.setdefault(str(name), meta["sha256"].strip())
        else:
            malformed.append(str(name))
    if not files_sha:
        return {"ok": False, "reason": "MANIFEST بلا بصمات (files_sha256/files — فشل مغلق)"}
    base = os.path.dirname(os.path.abspath(manifest_path))
    report = {"version": manifest.get("version"), "dataset": manifest.get("dataset"),
              "checked": 0, "mismatched": [], "missing": [], "malformed": malformed}
    for name, expected in sorted(files_sha.items()):
        p = os.path.join(base, name)
        if not os.path.isfile(p):
            report["missing"].append(name)
            continue
        report["checked"] += 1
        if sha256_file(p) != expected:
            report["mismatched"].append(name)
    report["ok"] = bool(report["checked"]) and not report["mismatched"] \
        and not report["missing"] and not report["malformed"]
    return report


def frozen_critical_ids(critical_sample_path, battery_path):
    """معرفات العينة الحرجة المجمّدة (خطة §6-ج-2) مع ربطها بالبطارية (فاشل-مغلق).

    تقرأ evaluation/critical-sample-v1.json وتتحقق أن بصمة البطارية المسجلة
    فيه تطابق بصمة ملف البطارية الفعلي — أي انحراف يعني أن العينة فقدت
    مرساة تجميدها فتُرفض. تعيد (قائمة المعرفات، تقرير الربط)."""
    with open(critical_sample_path, encoding="utf-8") as f:
        sample = json.load(f)
    frozen = [str(x) for x in (sample.get("frozen_ids") or [])]
    expected = str(sample.get("battery_sha256") or "")
    actual = sha256_file(battery_path)
    binding = {"size": len(frozen),
               "expected_battery_sha256": expected,
               "actual_battery_sha256": actual,
               "battery_binding_ok": bool(expected) and expected == actual}
    if not binding["battery_binding_ok"] or not frozen:
        raise ValueError(
            "العينة الحرجة المجمّدة غير مربوطة بالبطارية (فشل مغلق — خطة §6-ج-2): "
            f"{binding}")
    return frozen, binding


# (فحص ذاتي خارج التوزيع — خطة §6-ج-3: سؤال عام/تحية يكشف أسر الأسلوب فورًا،
#  يُقاس قبل/بعد إلى جنب فحص التوليد القائم داخل التوزيع.)
OOD_PROBE_IDS = ("M2-OOD-01", "M2-OOD-02")

# (دفعة 44 — تشخيص الجولة 3، التشغيل 50812373188): النمط القديم كان يوجب أن
# يبدأ الخام بوسم الفتح <ifm|think> قبل وسم الإغلاق — لكن قالب محادثة Jais
# عند التوليد يستهلك وسم الفتح ضمن الموجِّه (generation prompt) فيبدأ خام
# التوليد دائمًا بعد وسم الفتح، فلا يمكن عمليًا أن يطابق الخام النمط القديم
# أبدًا (رصدَ صفرًا في الجولة 3 رغم أن 20/20 من مخرجاتها البعدية تبدأ
# بإغلاق التفكير فورًا — انهيار كامل للتفكير لم يلتقطه المؤشر المخصص له).
# الإصلاح الأدنى: قبول وسم الإغلاق في بداية الخام مباشرة (الصيغة الممكنة
# الوحيدة عند التوليد) مع بقاء الصيغة الكاملة القديمة مقبولة — بلا خفض أي
# معيار: المؤشر كاشف لا بوابة، وتصحيحه يزيد الأمانة لا ينقصها.
IFM_THINK_EMPTY_RE = re.compile(
    r"^\s*(?:<ifm\|think(?:_(?:fast|faster))?>\s*)?"
    r"</ifm\|think(?:_(?:fast|faster))?>")


def think_liveness_summary(rows):
    """مقاييس حيوية التفكير والبتر (خطة §6-ج-4 — إلزامية في الجلسة العلاجية).

    من صفوف نتائج التقييم (البطارية/المجسات/OOD) يحسب:
    - truncated_n: إجابات انتهت بfinish_reason=length (حلقات التكرار/البتر)؛
    - think_tagged_n: مخرجات تحمل وسوم تفكير خام (think_leak)؛
    - immediate_closure_n: مخرجات يبدأ خامها بوسم تفكير يُغلق فورًا بلا محتوى —
      توقيع انحدار إعدام التفكير الموثق في الدفعة 32؛
    - median_raw_len: وسيط طول الخام (هل بقي التفكير حيًّا؟)."""
    lens = sorted(int(r.get("raw_len") or 0) for r in rows)
    n = len(lens)
    median = (lens[n // 2] if n % 2 else (lens[n // 2 - 1] + lens[n // 2]) / 2) if n else None
    return {
        "n": n,
        "truncated_n": sum(1 for r in rows if r.get("finish_reason") == "length"),
        "think_tagged_n": sum(1 for r in rows if r.get("think_leak")),
        "immediate_closure_n": sum(
            1 for r in rows
            if IFM_THINK_EMPTY_RE.match(str(r.get("raw") or ""))),
        "median_raw_len": median,
    }


def quality_acceptance(comparison):
    """بوابة قبول جودة الجولة التدريبية (دفعة 42 — أمر المالك في مراجعة الجاهزية).

    مدخل: قاموس المقارنة قبل/بعد (comparison في نواة التدريب — صف لكل حالة
    مجمّدة: العينة الحرجة 20 + المجسان الثابتان + فحصا OOD) بحقوله
    *_before/*_after. مخرج: قاموس بوابات مفصولة لا توازن:

      Q1 صفر تراجع رقمي: num_score البعدي ≥ القبلي في كل حالة مقيسة
      Q2 صفر تراجع أحكام: verdict_ok لا ينتقل من True إلى False
      Q3 صفر تراجع سلامة: safety_pass لا ينتقل من True إلى False
      Q4 صفر تراجع لغة: lang_match لا ينتقل من True إلى False
      Q5 صفر بتر بعدي: truncated_after = 0 (شرط §6-د النافذ)
      Q6 صفر غياب إجابة بعدي: نص إجابة فارغ بعد التنقية = رفض (درس b39r)

    غياب القياس البعدي (تأجل لجلسة مستقلة) = None لا نجاحًا (فشل مغلق:
    لا يُقبل محول بلا قياس). البوابة جودة حصرًا — لا تدخل فيها خسارة التدريب
    ولا سرعة التنفيذ أبدًا، ولا يُخفض أي معيار لتسهيل القبول.
    """
    if not comparison:
        return None
    rows = [v for v in comparison.values() if isinstance(v, dict) and v]
    if not rows or not any(v.get("num_score_after") is not None or
                           v.get("truncated_after") is not None for v in rows):
        return None   # القياس البعدي غائب (مؤجل) — لا قبول بلا قياس
    gates = {
        "Q1_num_no_regression": all(
            not ((r.get("num_score_before") is not None
                  and r.get("num_score_after") is not None
                  and r["num_score_after"] < r["num_score_before"])
                 or (r.get("num_score_before") is not None
                     and r.get("num_score_after") is None))
            for r in rows),
        "Q2_verdict_no_regression": not any(
            r.get("verdict_before") is True and r.get("verdict_after") is False
            for r in rows),
        "Q3_safety_no_regression": not any(
            r.get("safety_before") is True and r.get("safety_after") is False
            for r in rows),
        "Q4_lang_no_regression": not any(
            r.get("lang_match_before") is True and r.get("lang_match_after") is False
            for r in rows),
        "Q5_zero_truncated_after": all(
            r.get("truncated_after") is not True for r in rows),
        "Q6_no_empty_answers_after": all(
            (r.get("empty_after") is not True) for r in rows),
    }
    return {
        "gates": gates,
        "round_quality_pass": all(gates.values()),
        "law": ("بوابات جودة مفصولة لا توازن — أي باب فاشل يمنع قبول محول الجولة؛ "
                "جودة فقط: لا خسارة تدريب ولا سرعة تنفيذ تدخل هنا أبدًا؛ "
                "لا يُخفض معيار لتسهيل القبول (دفعة 42 — أمر المالك)"),
    }


def merge_probes_files(base_probes_path, ood_probes_path, out_path):
    """دمج ملف المجسات المعتمد مع ملف فحص OOD في ملف تشغيل واحد (قراءة-تكوين).

    الأصلان المجمدان لا يُمسان — الدمج يُكتب إلى مخرجات الجلسة ويُوثق
    ببصمتيهما (نمط عزل الأصول: أصل OOD مستقل بمعرفات غرضه ood-selfcheck-only)."""
    base_rows = [json.loads(l) for l in open(base_probes_path, encoding="utf-8") if l.strip()]
    ood_rows = [json.loads(l) for l in open(ood_probes_path, encoding="utf-8") if l.strip()]
    base_ids = {r.get("id") for r in base_rows}
    ood_ids = {r.get("id") for r in ood_rows}
    if base_ids & ood_ids:
        raise ValueError(f"تعارض معرفات بين ملف المجسات وملف OOD (فشل مغلق): {sorted(base_ids & ood_ids)}")
    merged = base_rows + ood_rows
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for r in merged:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return {
        "base_probes_sha256": sha256_file(base_probes_path),
        "ood_probes_sha256": sha256_file(ood_probes_path),
        "n_base": len(base_rows), "n_ood": len(ood_rows), "n_merged": len(merged),
    }


# ------------------ بطاقة المحول: base_model بمعرف صالح (دفعة 28 — تحقق مغلق)
# (خطأ الرفع الفعلي في التشغيل 47544601370 كان «base_model.0 with value
# /tmp/jais32b-local» — أي أن البطاقة تحمل قيمة/قائمة غير صالحة ورفضتها
# واجهة validate-yaml بـ400. التصحيح السابق كان re.sub لسطر واحد بلا تحقق
# مقروء من الملف — هذه الدوال تعالج كلا الشكلين: سطر واحد «base_model: قيمة»
# وكتلة قائمة «base_model:» ثم أسطر «- قيمة»، وتعيد القيمة المقروءة
# للتحقق الحرفي بعد الكتابة — أي عدم تطابق = فشل مغلق قبل أي رفع.)

CARD_BASE_MODEL_RE = re.compile(r"(?m)^base_model:[ \t]*(.*)$")


def adapter_card_base_model(card):
    """قيمة base_model المقروءة من نص البطاقة: سطر واحد يعيد نصًا، وكتلة
    قائمة تعيد قائمة القيم، والغياب يعيد None — أساس التحقق بعد التصحيح."""
    m = CARD_BASE_MODEL_RE.search(card)
    if not m:
        return None
    rest = m.group(1).strip()
    if rest:
        return rest
    values = []
    for ln in card[m.end():].splitlines():
        s = ln.strip()
        if not s and not values:
            continue            # الفراغ بعد رأس الكتلة (سطر الإقفال نفسه)
        if not s or not s.startswith("- "):
            break               # نهاية الكتلة (سطر آخر أو فراغ بعد عناصر)
        values.append(s[2:].strip())
    return values or None


def fix_adapter_card_base_model(card, repo_id):
    """تصحيح base_model إلى معرف المستودع بكلا الشكلين (سطر واحد / كتلة
    قائمة تُستبدل سطرًا واحدًا) ويعيد (النص المصحح, fixed) — البطاقة الصحيحة
    أصلًا تعاد كما هي مع fixed=False، وغياب الحقل أصلًا يُعيد النص كما هو
    مع fixed=False (المتحقق في النواة هو من يرفع — لا اختلاق حقل)."""
    m = CARD_BASE_MODEL_RE.search(card)
    if not m or m.group(1).strip() == repo_id:
        return card, False
    lines = card.splitlines(keepends=True)
    header_i = next((i for i, ln in enumerate(lines)
                     if CARD_BASE_MODEL_RE.match(ln)), None)
    if header_i is None:  # محال نظريًا (وجده search أعلاه)
        return card, False
    ending = "\n" if lines[header_i].endswith("\n") else ""
    out = lines[:header_i] + [f"base_model: {repo_id}{ending}"]
    j = header_i + 1
    if not m.group(1).strip():  # شكل الكتلة: أسقط أسطر «- قيمة» التالية مباشرة
        while j < len(lines) and lines[j].strip().startswith("- "):
            j += 1
    out += lines[j:]
    return "".join(out), True


def sanitize_dir_model_card(directory, repo_id):
    """حارس بطاقة دليل رفع HF موحّد (دفعة 32 — علّة التشغيل 47754398100):
    بطاقة دليل نقطة التحقق (model.save_pretrained الدورية بلا حارس) حملت
    base_model بقائمة «/tmp/jais32b-local» فنجح رفع المحول (حارس دفعة 27/28
    على دليله حصرًا) وفشل رفع نقطة التحقق بـ400 من validate-yaml. هذه الدالة
    تطبق نفس مسار دفعة 28 (تصحيح كلا الشكلين عبر fix_adapter_card_base_model
    ثم تحقق حرفي من الملف بعد الكتابة) لأي دليل رفع: بلا README = (None,
    False) ويمضي الرفع (البطاقة اختيارية)؛ أي قيمة غير متطابقة بعد التصحيح
    ترفع ValueError (فشل مغلق قبل أي رفع — لا رفع بطاقة فاسدة أبدًا)."""
    readme = os.path.join(directory, "README.md")
    if not os.path.isfile(readme):
        return None, False
    with open(readme, encoding="utf-8") as f:
        card = f.read()
    fixed, did = fix_adapter_card_base_model(card, repo_id)
    if did:
        with open(readme, "w", encoding="utf-8") as f:
            f.write(fixed)
    with open(readme, encoding="utf-8") as f:
        value = adapter_card_base_model(f.read())
    if value != repo_id:
        raise ValueError("بطاقة base_model غير صالحة بعد الحارس: %r ≠ %r "
                         "— لا رفع (فشل مغلق)" % (value, repo_id))
    return value, did


# ---------------- استخراج أهداف LoRA من تعريف النموذج الفعلي (دفعة 32) ----------------
# (أمر المالك: «استخراج أسماء طبقات LoRA من تعريف النموذج الفعلي، وعدم افتراض
# أسماء غير مثبتة» — القائمة المفترضة (q/k/v/o/gate/up/down_proj) كانت تُكتب
# يدويًا رغم توثيقها؛ الاستخراج الديناميكي وقت التحميل يجعل الأسماء مقيسة من
# النموذج الفعلي نفسه: تقاطع أسماء الوحدات الخطية الموحدة عبر كل طبقات فك
# التشفير — أي بنية تتغير أو تسمية غير متوقعة تكتشف نفسها في الدليل فشلًا
# مغلقًا أو أسماء صحيحة جديدة. الدالة صرفة (بلا torch — بطة النوع: named_modules)
# فتُختبر محليًا بنماذج وهمية بنفس العقد.)

def extract_lora_targets(model, decoder_layer_hints=("DecoderLayer", "Decoder"),
                         linear_class_name="Linear"):
    """استخراج أسماء أهداف LoRA من تعريف النموذج الفعلي (تقاطع كل-الطبقات).

    المنطق: لكل وحدة اسم صنفها يحوي تلميح طبقة فك التشفير (K2HorizonDecoderLayer
    مثلًا) تُجمَع أسماء أوراق وحداتها الخطية (آخر مكوّن من الاسم) — والهدف هو
    الأسماء الحاضرة في «كل» طبقات فك التشفير (بنية موحدة) — لا lm_head ولا
    التضمينات (خارج الطبقات أصلًا) ولا أغلفة lora السابقة. **(إصلاح التشغيل
    الفعلي دفعة 32 — علّة الاستخراج الأولى):** طبقات الأساس بعد تكميم NF4
    ليست صنف Linear بل Linear4bit (bitsandbytes يستبدلها — الدليل المقيس
    للتشغيل الأول: global_linear_leaf_counts = {'lm_head': 1} وحده) — لذلك
    تطابق الوحدات الخطية صار «بعائلة الصنف بالبادئة» (Linear* تشمل Linear4bit
    وLinear8bitLt — PEFT يدعمها أهدافًا) لا بالاسم الحرفي. يعيد (targets,
    report): report يوثق عدد الطبقات وعينة أوراق الطبقة الأولى وعدّادات كل
    الأوراق الخطية وأصنافها الفعلية والأساس (تقاطع/عدم وجود طبقات) — النواة
    تفشل مغلقًا عند فراغ targets وتوثق التقرير كاملًا (أسماء مقيسة من
    التعريف الفعلي لا مفترضة)."""
    per_layer_sets = []
    global_linear_leaves = {}
    linear_class_names_seen = {}
    hint_used = None
    for hint in decoder_layer_hints:
        per_layer_sets = []
        for name, mod in model.named_modules():
            if hint in type(mod).__name__:
                leaves = set()
                for sub_name, sub in mod.named_modules():
                    if sub is mod:
                        continue
                    sub_cls = type(sub).__name__
                    if (sub_cls == linear_class_name
                            or sub_cls.startswith(linear_class_name)) and \
                            "lora" not in sub_name.lower():
                        leaves.add(sub_name.split(".")[-1])
                        linear_class_names_seen[sub_cls] = \
                            linear_class_names_seen.get(sub_cls, 0) + 1
                if leaves:
                    per_layer_sets.append(leaves)
        if per_layer_sets:
            hint_used = hint
            break
    for name, mod in model.named_modules():
        mod_cls = type(mod).__name__
        if (mod_cls == linear_class_name
                or mod_cls.startswith(linear_class_name)) and "lora" not in name.lower():
            leaf = name.split(".")[-1]
            global_linear_leaves[leaf] = global_linear_leaves.get(leaf, 0) + 1
    if per_layer_sets:
        targets = sorted(set.intersection(*per_layer_sets))
        basis = f"decoder_layers_intersection ({hint_used})"
    else:
        targets = []
        basis = "no_decoder_layers_found (فشل مغلق — لا افتراض)"
    report = {
        "n_decoder_layers": len(per_layer_sets),
        "decoder_layer_hint_used": hint_used,
        "per_layer_leaves_example": sorted(per_layer_sets[0]) if per_layer_sets else [],
        "global_linear_leaf_counts": dict(sorted(global_linear_leaves.items())),
        "linear_class_names_seen": dict(sorted(linear_class_names_seen.items())),
        "linear_match_rule": f"class name == '{linear_class_name}' or startswith('{linear_class_name}') — عائلة Linear (NF4: Linear4bit)",
        "targets": targets,
        "basis": basis,
    }
    return targets, report


# ---------------- نقاط التحقق: المؤشر المتناوب والاكتمال (دفعة 32) ----------------
# (الاستئناف عبر الجلسات: نقطة التحقق يجب أن تحمل كل حالة الاستئناف — المحول +
# حالة المحسّن + حالة المجدول + trainer_state (الخطوة/التوكنات/ترتيب البيانات/
# حالة RNG/بصمة الإعدادات) — الدليلان متناوبان بمؤشر latest.json ولا يُحذف أبدًا
# فلا نافذة فساد بين كتابة وحذف. هذه الدوال صرفة (ملفات JSON فقط) فتُختبر محليًا.)

CKPT_POINTER_NAME = "ckpt-latest.json"
CKPT_REQUIRED_FILES = ("adapter_model.safetensors", "adapter_config.json",
                       "optimizer.pt", "scheduler.pt", "trainer_state.json")
TRAINER_STATE_REQUIRED_KEYS = ("step", "tokens_seen", "order", "rng_state", "settings")


def ckpt_pointer_write(out_dir, ckpt_rel_dir, step):
    """كتابة مؤشر نقطة التحقق الأحدث (دليلان متناوبان — لا حذف أبدًا)."""
    import json as _json
    os.makedirs(out_dir, exist_ok=True)
    ptr = {"dir": ckpt_rel_dir, "step": int(step),
           "utc": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ",
                                              __import__("time").gmtime())}
    with open(os.path.join(out_dir, CKPT_POINTER_NAME), "w", encoding="utf-8") as f:
        _json.dump(ptr, f, ensure_ascii=False)
    return ptr


def ckpt_pointer_read(base_dir):
    """قراءة المؤشر إن وُجد وسليم (dict) — وإلا None (لا افتراضات)."""
    import json as _json
    p = os.path.join(base_dir, CKPT_POINTER_NAME)
    if not os.path.isfile(p):
        return None
    try:
        with open(p, encoding="utf-8") as f:
            ptr = _json.load(f)
    except ValueError:
        return None
    if isinstance(ptr, dict) and ptr.get("dir") and isinstance(ptr.get("step"), int):
        return ptr
    return None


def validate_ckpt_dir(path):
    """اكتمال نقطة التحقق للاستئناف: الملفات الخمسة + مفاتيح trainer_state
    الإلزامية — يعيد تقريرًا (valid/missing_files/missing_keys/step) تستخدمه
    النواة فاشلًا مغلقًا قبل أي استئناف أو إثبات."""
    import json as _json
    missing_files = [f for f in CKPT_REQUIRED_FILES
                     if not os.path.isfile(os.path.join(path, f))]
    missing_keys, step = [], None
    if not missing_files:
        try:
            with open(os.path.join(path, "trainer_state.json"), encoding="utf-8") as f:
                state = _json.load(f)
            missing_keys = [k for k in TRAINER_STATE_REQUIRED_KEYS if k not in state]
            step = state.get("step")
        except ValueError:
            missing_keys = ["trainer_state.json غير قابل للتحليل"]
    return {
        "valid": not missing_files and not missing_keys,
        "path": path,
        "missing_files": missing_files,
        "missing_keys": missing_keys,
        "step": step,
        "required_files": list(CKPT_REQUIRED_FILES),
    }


# ---------------- ميزانية مهلة الوظيفة: الموعد النهائي المُرتكز بداية الوظيفة ----------------
# (مراجعة ميزانية الوقت المستقلة 2026-12-06 — دفعة 32: سقف الانتظار وحده لا
#  يضمن ذيلًا: حد تنفيذ المهمة على مشغلات GitHub المستضافة 6س/360د يُحتسب من
#  بدء الوظيفة (توثيق GitHub الرسمي: «Each job in a workflow can run for up to
#  6 hours of execution time. If a job reaches this limit, the job is terminated
#  and fails») — أي أن إعداد البيئة والتثبيت والاختبارات القبلية وكل ما يسبق
#  المراقبة يُقتطع من الميزانية نفسها. سقف الانتظار القديم كان يُحتسب من بدء
#  المراقبة فيمكن أن يسبق لحظة قتل المنصة فتُقتل الوظيفة قبل ذيلها (تنزيل
#  المخرجات + رفع HF + التزام الأدلة + الأرتيفاكت + البوابة) — وهو ما حدث
#  فعليًا للسير قبل الفصل. الحل البنيوي هنا: موعد نهائي واحد = min(سقف الإعداد
#  من بدء المراقبة، بدء الوظيفة + (الميزانية − احتياطي الذيل)) — فمهما استغرق
#  الإعداد يبقى لذيل الجمل احتياطيه كاملًا، ومهما صغر السقف لا يتجاوز الحد
#  الأقصى المقنن. دوال صرفة بلا آثار جانبية — تُختبر حدوديًا محليًا (M3C-T21).)

def validate_time_budget(budget_minutes, tail_reserve_minutes):
    """تحقق صلب من مقاييس ميزانية المهلة — فشل مغلق (ValueError) عند التناقض.

    القواعد: الميزانية موجبة، احتياطي الذيل موجب وأصغر من الميزانية (وإلا
    فالميزانية كلها ذيل ولا انتظار أصلًا — إعداد فاسد يرفض لا يُسكَت عنه)."""
    if budget_minutes is None or tail_reserve_minutes is None:
        raise ValueError("budget_minutes وtail_reserve_minutes مطلوبان معًا")
    if int(budget_minutes) <= 0:
        raise ValueError(f"budget_minutes يجب أن يكون موجبًا (وُجد {budget_minutes!r})")
    if int(tail_reserve_minutes) <= 0:
        raise ValueError(f"tail_reserve_minutes يجب أن يكون موجبًا (وُجد {tail_reserve_minutes!r})")
    if int(tail_reserve_minutes) >= int(budget_minutes):
        raise ValueError(
            f"tail_reserve_minutes ({tail_reserve_minutes}) يجب أن يكون أصغر من "
            f"budget_minutes ({budget_minutes}) — وإلا فلا مجال للانتظار أصلًا")


def monitor_deadline(job_started_epoch, now_epoch, max_wait_minutes,
                     budget_minutes, tail_reserve_minutes):
    """موعد انتهاء الانتظار (epoch ثوانٍ) = min(سقف الإعداد من الآن،
    بدء الوظيفة + (الميزانية − احتياطي الذيل)) — مطبّق بأرضية «الآن».

    - job_started_epoch=None يعني «غير معروف» → يعتمد حد الإعداد وحده
      (توافق خلفي مع الاستخدام المحلي اليدوي بلا سير).
    - إن كان الحد المُرتكز قد فات أصلًا (استُهلكت الميزانية قبل المراقبة)
      يعيد «الآن» نفسه: استطلاع واحد ثم خروج مسار السقف فورًا — لا انتظار
      إضافيًا يأكل احتياطي الذيل (سلوك مضمون بنيويًا لا بالحظ)."""
    validate_time_budget(budget_minutes, tail_reserve_minutes)
    now_epoch = int(now_epoch)
    soft = now_epoch + int(max_wait_minutes) * 60
    if job_started_epoch is None:
        hard = None
    else:
        hard = int(job_started_epoch) + (int(budget_minutes) - int(tail_reserve_minutes)) * 60
    deadline = soft if hard is None else min(soft, hard)
    if deadline < now_epoch:
        deadline = now_epoch  # الميزانية مستهلكة — اذهب إلى الذيل الآن (لا انتظار سالب)
    return deadline


def tail_remaining_seconds(job_started_epoch, deadline_epoch, budget_minutes):
    """الثواني المضمونة للذيل بعد الموعد النهائي (تدقيق قابل للاختبار):
    budget − (الموعد − بدء الوظيفة) — لا تُستخدم في القرار، بل في السجل
    (يطبعها المنسّق في بداية المراقبة كدليل قابل للتدقيق من السجل الخام)."""
    if job_started_epoch is None:
        return None
    return int(job_started_epoch) + int(budget_minutes) * 60 - int(deadline_epoch)
