#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# m3_gc_mechanics_cpu.py — تحقق ميكانيكا تفعيل Gradient Checkpointing ومسباره
#                          محليًا على CPU مجاني (دفعة 31)
# =============================================================================
# (إصلاح علّة التشغيل 6 47602964399: النواة ماتت عند TypeError لأن مسبار دفعة 28
#  مرّر وسيط gradient_checkpointing_func غير الموجود في توقيع transformers 5.20.2.
#  نمط دفعة 25 المعتمد: «تحقق ميكانيكا كامل محليًا على نموذج صغير» قبل أي دفع
#  إلى Kaggle وقبل استهلاك أي حصة GPU — علّتا كتلة دفعة 28 المتتاليتان (تظليل
#  torch ثم توقيع API) كانتا قابلتين للكشف هنا.)
#
# الغرض: إثبات ميكانيكي مُوثَّق على CPU بنموذج صغير حقيقي (jais2 — نفس عائلة
# GradientCheckpointingLayer التي ينتمي إليها K2HorizonDecoderLayer في الكود
# البعيد للأساس inception42/Jais-3-32B الموثوق بtrust_remote_code) بأن:
#   (1) نجاح التفعيل: gradient_checkpointing_enable بوسائط transformers 5.20.2
#       الموثقة (gradient_checkpointing_kwargs/every_n_layers/offload حصرًا)
#       يفعّل كل الطبقات القادرة (تقرير mlib.gc_activation_report كل-الطبقات).
#   (2) تنفيذ نداءات checkpoint فعلية: تمريرة أمامية قصيرة بوضع training تحصي
#       نداءات عبر السمة _gradient_checkpointing_func (modeling_layers.py:110)
#       وتدفق التدرج عبر نقاط التحقق إلى معاملات LoRA (backward حقيقي).
#   (3) صحة عدّاد المسبار: العدد مساوٍ لعد الطبقات القابلة للاختصار في كل
#       تمريرة (لا أكثر ولا أقل)، والإعادة تصفّره، وeval/التعطيل لا يحصيان،
#       والغلاف يفوّض النتيجة الأصلية كما هي، والحقن «قبل» التفعيل يُطمَس
#       (إثبات أن الترتيب الملزم «التفعيل ثم الحقن» ليس تفضيلًا بل شرطًا).
#   (4) عدم وجود تظليل للمتغير torch: فحص AST ذاتي على هذه الملفات الثلاثة
#       (النواة + هذا السكربت + المكتبة) — لا استيراد مجرد لtorch داخل أي
#       دالة أبدًا (علّة التشغيل 5 47582834631 — M3C-T14).
#   (0) إعادة إنتاج علّة التشغيل 6 ميكانيكيًا: استدعاء بالوسيط الملغو يرفع
#       TypeError فعليًا — إثبات أن النمط القديم يفشل والجديد يعمل.
#
# ما لا يثبته (حدود معلنة): لا يثبت قابلية تدريب Jais-3-32B على T4×2 (حصر
# تجربة Canary على Kaggle بمواصفة §9) ولا سلوك VRAM (لا GPU هنا — CPU حصرًا)
# ولا NF4/bitsandbytes (على CPU) — يثبت ميكانيكا تفعيل Checkpointing والمسبار
# والحارس على البنية نفسها (GradientCheckpointingLayer) بالإصدار نفسه 5.20.2.
#
# القواعد النافذة: مجاني حصرًا (CPU — صفر GPU — أمر المالك) · بلا شبكة (نموذج
# مبني من config محليًا بلا تنزيل) · بلا أسرار (R-35) · ADR-0013 (UTC) · قانون
# عدم فقد المراحل (كتابة تدريجية) · مصدر واحد للحقيقة (m3_canary_lib).
#
# الاستخدام:  python3 scripts/m3_gc_mechanics_cpu.py
#             (يتطلب torch/transformers==5.20.2/peft مثبتة — يشتغل من جذر
#             المستودع، ويكتب دليله evaluation/results/m3/gc-mechanics-cpu-r1.json)
# =============================================================================
import argparse
import ast
import inspect
import json
import os
import sys
import time
import traceback

import torch  # مستوى الوحدة حصرًا — لا استيراد torch داخل أي دالة (M3C-T14)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "kaggle"))

import m3_canary_lib as mlib  # noqa: E402

OUT_DIR = os.path.join(ROOT, "evaluation", "results", "m3")
EVID = os.path.join(OUT_DIR, "gc-mechanics-cpu-r1.json")
KERNEL = os.path.join(ROOT, "scripts", "kaggle", "m3_canary_jais32b.py")
LIB = os.path.join(ROOT, "scripts", "kaggle", "m3_canary_lib.py")
SELF = os.path.abspath(__file__)

# نموذج ميكانيكي صغير: نفس عائلة GradientCheckpointingLayer (jais2) — ليس
# مرشحًا ولا دليل جودة (قانون الدفعة 21/25) — مبني من config بلا شبكة.
TINY = dict(vocab_size=512, hidden_size=64, intermediate_size=128,
            num_hidden_layers=3, num_attention_heads=4, num_key_value_heads=2,
            max_position_embeddings=256, torch_dtype="float32")
GC_KWARGS = {"use_reentrant": False}      # نفس وسيط النواة حرفيًا
LORA_R, LORA_ALPHA, LORA_DROPOUT = 16, 16, 0.05   # §9-3 حرفيًا كما في النواة
LORA_TARGET = ["q_proj", "k_proj", "v_proj", "o_proj",
               "gate_proj", "up_proj", "down_proj"]  # §9-3 — الإسقاطات السبعة نفسها

evidence = {
    "mechanics": "M3 — تحقق ميكانيكا تفعيل Gradient Checkpointing والمسبار محليًا على CPU (دفعة 31 — إصلاح علّة التشغيل 6)",
    "spec_ref": "docs/01-strategy/batch-31/batch-31-report.md (المهمة 2 — نمط دفعة 25)",
    "is_candidate_measurement": False,
    "stages": {},
    "checks": {},
}


def step(msg):
    print(f"\n{'=' * 70}\n== {msg}\n{'=' * 70}", flush=True)


def save_evidence(stage=None, more=None):
    if stage:
        evidence["stages"][stage] = evidence["stages"].get(stage) or {}
        if more:
            evidence["stages"][stage].update(more)
    evidence["utc"] = mlib.utc_now()
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(EVID, "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)


def check(name, ok):
    evidence["checks"][name] = bool(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)
    return bool(ok)


def build_tiny_model():
    """نموذج jais2 صغير من config محلي — بلا شبكة وبلا أوزان مثبتة."""
    from transformers import AutoConfig, AutoModelForCausalLM
    cfg = AutoConfig.for_model("jais2", **TINY)
    model = AutoModelForCausalLM.from_config(cfg)
    model.config.use_cache = False
    return model


def count_gc_layers(model):
    """عدد طبقات GradientCheckpointingLayer — وحدات الاستدعاء الفعلية للمسبار."""
    from transformers.modeling_layers import GradientCheckpointingLayer
    return sum(1 for m in model.modules()
               if isinstance(m, GradientCheckpointingLayer))


def probe_ids_for(model, n=8):
    return torch.randint(0, TINY["vocab_size"], (1, n))


def no_torch_shadowing(path):
    """فحص AST: صفر استيراد مجرد (بلا as) لاسم جذر torch داخل أي دالة (M3C-T14)."""
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    shadowing = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for sub in ast.walk(node):
                if isinstance(sub, ast.Import):
                    for alias in sub.names:
                        if alias.asname is None and alias.name.split(".")[0] == "torch":
                            shadowing.append((node.name, sub.lineno, alias.name))
    return shadowing


def main():
    ap = argparse.ArgumentParser(description="تحقق ميكانيكا GC ومسباره محليًا على CPU")
    ap.add_argument("--keep-going", action="store_true",
                    help="لا تتوقف عند أول فشل — وثّق كل الفحوص ثم اخفق")
    args = ap.parse_args()
    t0 = time.time()
    failures = []

    # 0) الإصدارات + التوقيع الفعلي من المكتبة المثبتة (المصدر — لا الذاكرة)
    step("0) الإصدارات وتوقيع API الفعلي من المصدر المثبت")
    import transformers
    import peft
    sig = inspect.signature(
        transformers.PreTrainedModel.gradient_checkpointing_enable)
    sig_params = list(sig.parameters)
    versions = {"torch": torch.__version__, "transformers": transformers.__version__,
                "peft": peft.__version__, "cuda_available": torch.cuda.is_available(),
                "device": "cpu"}
    print(json.dumps(versions, indent=1))
    print("توقيع gradient_checkpointing_enable الفعلي:", sig_params)
    save_evidence("versions_and_signature", {
        **versions, "gc_enable_signature": sig_params,
        "gradient_checkpointing_func_in_signature": "gradient_checkpointing_func" in sig_params,
    })
    if "cuda_available" in versions and versions["cuda_available"]:
        # حارس القواعد: هذا التحقق CPU حصرًا — لا GPU في هذه الجلسة أبدًا
        raise SystemExit("قاعدة الدفعة: CPU حصرًا — torch.cuda.is_available=True وجدت GPU — أوقف")
    failures.append(not check(
        "sig_no_gradient_checkpointing_func_kwarg",
        "gradient_checkpointing_func" not in sig_params))
    failures.append(not check(
        "sig_documented_params_present",
        {"gradient_checkpointing_kwargs", "every_n_layers", "offload"} <= set(sig_params)))

    # 1) إعادة إنتاج علّة التشغيل 6 ميكانيكيًا: الوسيط الملغو يرفع TypeError
    step("1) إعادة إنتاج علّة التشغيل 6 (TypeError بالوسيط الملغو) — النمط القديم يفشل")
    m_bug = build_tiny_model()
    reproduced = None
    try:
        m_bug.gradient_checkpointing_enable(
            gradient_checkpointing_func=lambda *a, **k: None,
            gradient_checkpointing_kwargs=GC_KWARGS)
    except TypeError as e:
        reproduced = f"{type(e).__name__}: {e}"
    print(("أُعيد إنتاجها: " + reproduced[:120]) if reproduced else "لم تُعد إنتاجها (!)")
    save_evidence("run6_bug_reproduction", {
        "pattern": "gradient_checkpointing_enable(gradient_checkpointing_func=…, gradient_checkpointing_kwargs=…)",
        "raised": reproduced,
        "reproduced": reproduced is not None,
    })
    failures.append(not check("run6_typeerror_reproduced", reproduced is not None))
    del m_bug

    # 2) التفعيل الصحيح + الحقن بعده + تقرير كل-الطبقات (مسار النواة حرفيًا)
    step("2) التفعيل بالوسائط الموثقة ثم حقن المسبار — تقرير كل-الطبقات")
    model = build_tiny_model()
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs=GC_KWARGS)
    gc_probe = {"checkpoint_calls": 0}
    injection = mlib.inject_gc_probe(model, gc_probe)
    model.enable_input_require_grads()
    from peft import LoraConfig, get_peft_model
    model = get_peft_model(model, LoraConfig(
        r=LORA_R, lora_alpha=LORA_ALPHA, lora_dropout=LORA_DROPOUT,
        target_modules=LORA_TARGET, bias="none", task_type="CAUSAL_LM"))
    gc_report = mlib.gc_activation_report(model)
    n_gc_layers = count_gc_layers(model)
    n_lora = len([n for n, _ in model.named_modules() if "lora_A" in n])
    print(json.dumps({"injection": injection, "gc_report": gc_report,
                      "n_gc_layers": n_gc_layers, "n_lora_modules": n_lora},
                     ensure_ascii=False, indent=1))
    save_evidence("activation_and_injection", {
        "gc_kwargs": GC_KWARGS, "injection_report": injection,
        "gc_activation_report": gc_report, "n_gc_layers": n_gc_layers,
        "n_lora_modules": n_lora,
        "lora": {"r": LORA_R, "alpha": LORA_ALPHA, "dropout": LORA_DROPOUT,
                 "targets": LORA_TARGET},
    })
    failures.append(not check("activation_all_capable_layers_on",
                              gc_report["gc_layers_active"] is True
                              and gc_report["gc_active_layers"] == gc_report["gc_capable_layers"]
                              and gc_report["gc_capable_layers"] > 0))
    failures.append(not check("injection_complete_after_enable",
                              injection["gc_probe_injection_complete"] is True
                              and injection["gc_probe_wrapped_layers"] == injection["gc_capable_layers"]
                              and injection["gc_capable_without_func"] == 0))
    failures.append(not check("capable_layers_match_gc_layer_count",
                              gc_report["gc_capable_layers"] >= n_gc_layers > 0))

    # 3) نداءات checkpoint فعلية + تدفق التدرج عبر نقاط التحقق إلى LoRA
    step("3) تمريرة الإثبات (مسار النواة حرفيًا): model.train() ثم تمريرة قصيرة")
    model.train()
    ids = probe_ids_for(model)
    out = model(input_ids=ids, attention_mask=torch.ones_like(ids))
    calls_first = gc_probe["checkpoint_calls"]
    print(f"نداءات checkpoint بعد تمريرة training واحدة: {calls_first} "
          f"(طبقات قابلة للاختصار: {n_gc_layers})")
    # الحارس المغلق (دفعة 28) على الأرقام الفعلية نفسها التي تحكم النواة
    guard_ok, guard_reason = mlib.gc_training_guard(
        gc_report["train_mode"], gc_report["gc_layers_active"], calls_first)
    print(f"الحارس: ok={guard_ok} — {guard_reason}")
    save_evidence("probe_forward", {
        "seq_len": int(ids.shape[1]),
        "checkpoint_calls": calls_first, "n_gc_layers": n_gc_layers,
        "guard_ok": guard_ok, "guard_reason": guard_reason,
    })
    failures.append(not check("real_checkpoint_calls_executed",
                              calls_first == n_gc_layers and calls_first > 0))
    failures.append(not check("gc_training_guard_passes_on_real_numbers", guard_ok))
    # backward حقيقي: التدرج يعبر نقاط التحقق إلى معاملات LoRA
    # (ملاحظة ميكانيكية موثقة: PEFT يهيّئ lora_B بالصفر فيكون تدرج lora_A
    # صفرًا بالضبط في أول backward (سلسلة عبر أوزان صفرية) والتدرج غير الصفري
    # يظهر في lora_B — الفحص إذن على معاملات LoRA كلها ويوثّق كلا العددين)
    labels = ids.clone()
    out2 = model(input_ids=ids, attention_mask=torch.ones_like(ids), labels=labels)
    calls_after_second_fwd = gc_probe["checkpoint_calls"]
    out2.loss.backward()
    calls_after_backward = gc_probe["checkpoint_calls"]
    lora_A_params = [(n, p) for n, p in model.named_parameters() if "lora_A" in n]
    lora_B_params = [(n, p) for n, p in model.named_parameters() if "lora_B" in n]
    n_lora_grads = sum(1 for _, p in lora_A_params + lora_B_params if p.grad is not None)
    grad_nonzero = any(float(p.grad.abs().sum()) > 0
                       for _, p in lora_A_params + lora_B_params if p.grad is not None)
    n_B_nonzero = sum(1 for _, p in lora_B_params
                      if p.grad is not None and float(p.grad.abs().sum()) > 0)
    print(f"backward: خسارة {float(out2.loss):.4f} · معاملات LoRA بتدرج: "
          f"{n_lora_grads}/{len(lora_A_params) + len(lora_B_params)} · "
          f"lora_B غير صفري: {n_B_nonzero}/{len(lora_B_params)}")
    save_evidence("backward_grad_flow", {
        "loss": float(out2.loss), "n_lora_with_grad": n_lora_grads,
        "grad_nonzero": grad_nonzero, "n_lora_B_nonzero": n_B_nonzero,
        "n_lora_A_total": len(lora_A_params), "n_lora_B_total": len(lora_B_params),
        "lora_A_grad_zero_by_design": all(
            p.grad is not None and float(p.grad.abs().sum()) == 0
            for _, p in lora_A_params),
        "calls_after_second_fwd": calls_after_second_fwd,
        "calls_after_backward": calls_after_backward,
        "backward_delta_through_wrapper": calls_after_backward - calls_after_second_fwd,
    })
    failures.append(not check("gradient_flows_through_checkpoints_to_lora",
                              n_lora_grads > 0 and grad_nonzero and n_B_nonzero > 0))
    model.zero_grad()

    # 4) صحة العداد: تكرار/تصفير/eval/تعطيل/ترتيب-الحقن — لا أكثر ولا أقل
    step("4) صحة العداد: تكرار · تصفير · eval لا يحصي · تعطيل يوقف · الحقن قبل التفعيل يُطمس")
    # (أ) التكرار: كل تمريرة training تضيف n_gc_layers بالضبط (كانت قبل هذا
    # القياس تمريرتا الإثبات (out وout2) وbackward لا يمر عبر الغلاف —
    # إعادة الحساب الداخلية في checkpoint تستدعي الدالة المحفوظة لا مدخل الطبقة)
    calls_before_stage4 = gc_probe["checkpoint_calls"]
    _ = model(input_ids=ids, attention_mask=torch.ones_like(ids))
    calls_after_stage4_fwd = gc_probe["checkpoint_calls"]
    check_repeat = (calls_after_stage4_fwd == calls_before_stage4 + n_gc_layers)
    print(f"تكرار: {calls_before_stage4} → {calls_after_stage4_fwd} "
          f"(Δ={calls_after_stage4_fwd - calls_before_stage4} · طبقات {n_gc_layers})")
    # (ب) التصفير: العداد قابل للتصفير (النواة تفععلها قبل تمريرة الإثبات)
    gc_probe["checkpoint_calls"] = 0
    _ = model(input_ids=ids, attention_mask=torch.ones_like(ids))
    calls_after_reset = gc_probe["checkpoint_calls"]
    check_reset = (calls_after_reset == n_gc_layers)
    # (ج) eval + no_grad: لا نداءات — الشرط self.training يحكم البوابة
    model.eval()
    with torch.no_grad():
        _ = model(input_ids=ids, attention_mask=torch.ones_like(ids))
    calls_eval = gc_probe["checkpoint_calls"]
    check_eval = (calls_eval == calls_after_reset)   # لم يزد شيئًا
    # (د) التعطيل: gradient_checkpointing_disable يوقف المسار (وأثره يطمس الغلاف)
    model.gradient_checkpointing_disable()
    model.train()
    _ = model(input_ids=ids, attention_mask=torch.ones_like(ids))
    calls_disabled = gc_probe["checkpoint_calls"]
    check_disabled = (calls_disabled == calls_eval)  # لم يزد شيئًا
    # (هـ) الترتيب الملزم: الحقن «قبل» التفعيل يُطمَس بالسمة المنسوخة — عداد صفر
    m_order = build_tiny_model()
    probe_early = {"checkpoint_calls": 0}
    m_order.gradient_checkpointing_enable(gradient_checkpointing_kwargs=GC_KWARGS)  # تفعيل أولًا
    mlib.inject_gc_probe(m_order, probe_early)
    m_order.gradient_checkpointing_enable(gradient_checkpointing_kwargs=GC_KWARGS)  # تفعيل ثانٍ يطمس
    m_order.train()
    _ = m_order(input_ids=probe_ids_for(m_order),
                attention_mask=torch.ones_like(probe_ids_for(m_order)))
    calls_early_then_enable = probe_early["checkpoint_calls"]
    check_order = (calls_early_then_enable == 0)   # الغلاف القديم استُبدل — عداد صفر
    # (و) إعادة الحقن بعد التفعيل يعيد العد (النمط الملزم قابل للاستعادة)
    mlib.inject_gc_probe(m_order, probe_early)
    probe_early["checkpoint_calls"] = 0
    _ = m_order(input_ids=probe_ids_for(m_order),
                attention_mask=torch.ones_like(probe_ids_for(m_order)))
    check_reinject = (probe_early["checkpoint_calls"] == count_gc_layers(m_order))
    results = {
        "repeat_adds_n_layers_exactly": check_repeat,
        "calls_before_stage4": calls_before_stage4,
        "calls_after_stage4_fwd": calls_after_stage4_fwd,
        "delta_per_forward": calls_after_stage4_fwd - calls_before_stage4,
        "n_gc_layers": n_gc_layers,
        "after_reset_forward": calls_after_reset,
        "eval_nograd_no_calls": check_eval,
        "calls_after_eval_forward": calls_eval,
        "disable_stops_calls": check_disabled,
        "calls_after_disabled_forward": calls_disabled,
        "inject_before_enable_gets_stomped": check_order,
        "calls_early_then_enable": calls_early_then_enable,
        "reinject_after_enable_restores_counting": check_reinject,
    }
    print(json.dumps(results, ensure_ascii=False, indent=1))
    save_evidence("counter_correctness", results)
    for k in ("repeat_adds_n_layers_exactly", "after_reset_forward",
              "eval_nograd_no_calls", "disable_stops_calls",
              "inject_before_enable_gets_stomped",
              "reinject_after_enable_restores_counting"):
        failures.append(not check(k, results[k]))

    # 5) التفويض يحفظ السلوك: الغلاف يعيد ناتج الدالة الأصلية (لا يبتلع شيئًا)
    step("5) الغلاف يفوّض ويحفظ السلوك: الناتج الأصلي والنداء الحقيقي")
    seen = {"called": 0, "ret": None}

    def orig_fn(function, *args, **kwargs):
        seen["called"] += 1
        seen["ret"] = function(*args, **kwargs)
        return seen["ret"]

    class FakeCapable:
        gradient_checkpointing = True

        def __init__(self):
            self._gradient_checkpointing_func = orig_fn

        def modules(self):
            return [self]

    fake = FakeCapable()
    fake_counter = {"checkpoint_calls": 0}
    inj = mlib.inject_gc_probe(fake, fake_counter)
    sentinel = torch.tensor([1.0, 2.0])
    ret = fake._gradient_checkpointing_func(lambda *a: a[0] * 3, sentinel)
    delegate_ok = (seen["called"] == 1 and torch.equal(ret, sentinel * 3)
                   and torch.equal(seen["ret"], sentinel * 3)
                   and fake_counter["checkpoint_calls"] == 1
                   and inj["gc_probe_wrapped_layers"] == 1)
    # إعادة الاستدعاء لا تلف مرتين
    inj2 = mlib.inject_gc_probe(fake, fake_counter)
    ret2 = fake._gradient_checkpointing_func(lambda *a: a[0] * 3, sentinel)
    no_double_wrap = (inj2["gc_probe_wrapped_layers"] == 1
                      and fake_counter["checkpoint_calls"] == 2
                      and torch.equal(ret2, sentinel * 3))
    print(f"تفويض سليم: {delegate_ok} · لا لف مزدوج: {no_double_wrap}")
    save_evidence("delegation_preserves_behavior", {
        "delegates_and_returns_original": delegate_ok,
        "no_double_wrap_on_reinjection": no_double_wrap,
    })
    failures.append(not check("wrapper_delegates_original_fn", delegate_ok))
    failures.append(not check("reinject_no_double_wrap", no_double_wrap))

    # 6) لا تظليل للمتغير torch — فحص AST على النواة وهذا السكربت والمكتبة
    step("6) فحص تظليل torch (AST) على النواة + السكربت + المكتبة")
    shadow_results = {}
    for label, path in (("kernel", KERNEL), ("mechanics_self", SELF), ("lib", LIB)):
        shadow_results[label] = no_torch_shadowing(path)
        print(f"{label}: {'نظيف' if not shadow_results[label] else shadow_results[label]}")
    save_evidence("no_torch_shadowing", {k: v for k, v in shadow_results.items()})
    failures.append(not check("no_torch_shadowing_all_files",
                              all(not v for v in shadow_results.values())))

    # الخلاصة
    overall = not any(failures)
    evidence["overall_mechanics_pass"] = overall
    evidence["n_checks"] = len(evidence["checks"])
    evidence["n_failed_checks"] = int(sum(failures))
    evidence["elapsed_min"] = round((time.time() - t0) / 60, 1)
    evidence["limitations"] = (
        "ميكانيكا تفعيل Checkpointing والمسبار على CPU حصرًا بنموذج jais2 صغير من "
        "config (نفس عائلة GradientCheckpointingLayer للأساس) بالإصدار 5.20.2 — "
        "لا يثبت قابلية تدريب Jais-3-32B على T4×2 (حصر Canary على Kaggle بمواصفة "
        "§9) ولا سلوك VRAM/NF4 (لا GPU هنا) ولا جودة أي مرشح.")
    save_evidence("verdict")
    print(f"\n== الخلاصة: {evidence['n_checks'] - int(sum(failures))}/"
          f"{evidence['n_checks']} فحوص · overall_mechanics_pass={overall} ==")
    if not overall and not args.keep_going:
        for name, ok in evidence["checks"].items():
            if not ok:
                print(f"FAILED: {name}")
        raise SystemExit(1)
    if not overall:
        raise SystemExit(1)
    print(f"OK — دليل ميكانيكا GC على CPU: {os.path.relpath(EVID, ROOT)}")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # قانون عدم فقد المراحل: وثّق ثم ارفع
        evidence["failure"] = f"{type(exc).__name__}: {exc}"
        evidence["traceback_tail"] = traceback.format_exc()[-2000:]
        save_evidence("failure")
        print(f"::error::فشل تحقق ميكانيكا GC — الدليل محفوظ في {EVID}: {exc}")
        raise
