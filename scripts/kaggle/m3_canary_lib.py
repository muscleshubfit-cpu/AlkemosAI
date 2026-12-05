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


# ---------------------------------------------------------------- فصل البيانات

def protected_texts(battery_path, probes_path):
    """نصوص البطارية والمجسات المحمية (أي نص رسالة) + معرفاتها — أساس الفصل الصارم.

    كل نص مستخدم/مساعد في حالات البطارية والمجسات محمي: إن ظهر حرفيًا في بيانات
    التدريب فهذا تسريب يفسد القياس البعدي (تلوث الاختبار بالتدريب)."""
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
