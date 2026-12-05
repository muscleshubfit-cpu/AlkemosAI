#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# m3_local_mechanics.py — تحقق ميكانيكا مسار Canary كاملًا محليًا على CPU مجاني
# =============================================================================
# (دفعة 25 — نمط «تحقق ميكانيكا كامل محليًا على نموذج صغير» المعتمد بدفعة 21:
#  يُنفَّذ قبل دفع نواة Canary إلى Kaggle وقبل استهلاك أي حصة GPU — كشف خلل
#  transformers 5.x (BatchEncoding) هنا كان سيُحرق ساعة GPU قبل اكتشافه.)
#
# الغرض: تنفيذ مسار Canary نفسه (المراحل 6→13 من نواة m3_canary_jais32b.py)
# على نموذج صغير على CPU المجاني المتاح لهذه الجلسة — **ميكانيكا فقط لا قياس
# مرشح** (النموذج الصغير ليس مرشحًا ولا يوثق قياس جودته كدليل — قانون الدفعة 21
# نفسه): قياس قبلي بنفس فحوص v2.2 على نفس معرفات القياس → LoRA بنفس إعدادات
# §9 (r16 α16 dropout0.05 على الإسقاطات السبعة نفسها) بتدريب فعلي بخطوات محسّن
# حقيقية → حفظ محول قابل لإعادة الاستخدام → إعادة تحميل باردة (عملية جديدة عبر
# القناة) → قياس بعدي بنفس الحالات → مقارنة → دليل JSON.
#
# ما لا يثبته (حدود معلنة — أهمها): لا يثبت قابلية تدريب Jais-3-32B على T4×2
# (هذا حصر تجربة Canary على Kaggle بمواصفة §9) ولا جودة أي مرشح — بل سلامة
# مسار العدة فقط: قناة transformers + قالب المحادثة + توكنة التدريب بأقنعة
# الخسارة + فصل البيانات + حلقة التدريب + حفظ/استئناد المحول + إعادة التحميل
# البارد + القياس قبل/بعد عبر نفس القناة والفحوص.
#
# القواعد النافذة: ADR-0024 (لا تدريب كامل قبل Canary الناجح على Kaggle) ·
# مجاني حصرًا (CPU — صفر GPU) · فصل صارم برمجي (m3_canary_lib) · بلا أسرار
# (R-35 — النموذج عام) · ADR-0013 (UTC) · قانون عدم فقد المراحل (كتابة تدريجية).
#
# الاستخدام:  python3 scripts/m3_local_mechanics.py [--model-repo Qwen/Qwen2.5-0.5B-Instruct]
#             (يتطلب torch/transformers/peft مثبتة — يشتغل من جذر المستودع)
# =============================================================================
import argparse
import glob
import hashlib
import json
import os
import subprocess
import sys
import time

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "scripts", "kaggle"))

import m3_canary_lib as mlib  # noqa: E402
from m3_canary_lib import deterministic_sample, loss_summary, utc_now  # noqa: E402
from m2_run_battery import (SYSTEM_PROMPT, normalize_template_ids,  # noqa: E402
                              from_pretrained_any_dtype)

DEFAULT_MODEL_REPO = "Qwen/Qwen2.5-0.5B-Instruct"   # apache-2.0 · صغير · ليس مرشحًا
LICENSE_ALLOWED = ("apache-2.0",)
LORA_R, LORA_ALPHA, LORA_DROPOUT = 16, 16, 0.05    # §9-3 حرفيًا (r16 α16 d0.05)
LORA_TARGET = ["q_proj", "k_proj", "v_proj", "o_proj",
               "gate_proj", "up_proj", "down_proj"]  # §9-3 — الإسقاطات السبعة نفسها
N_RECORDS = 24                                      # عينة تدريب ميكانيكية (فصل صارم)
OPT_STEPS = 8                                       # خطوات محسّن فعلية كافية للمنحنى
MICRO_BS, GRAD_ACCUM = 1, 4
LR, WARMUP = 2e-4, 2
CTX = 512                                           # سياق ميكانيكي مضغوط (CPU)
EVAL_CASE_IDS = "EVAL-v0-001,EVAL-v0-002"           # نفس معرفات قياس Canary
EVAL_PROBE_IDS = "M2P-01,M2P-10"
EVAL_MAX_TOKENS = 96                                # ميكانيكا فقط — بروتوكول ≥2048 للقياس الحقيقي
OUT_DIR = os.path.join(ROOT, "evaluation", "results", "m3")
EVID = os.path.join(OUT_DIR, "local-mechanics-cpu-r1.json")

evidence = {
    "mechanics": "M3 — تحقق ميكانيكا مسار Canary محليًا على CPU (قبل دفع Kaggle)",
    "spec_ref": "docs/11-training-first-reselection/reselection-report-v1.md §9 (دفعة 25 — عدة الجلسة المحلية)",
    "is_candidate_measurement": False,  # قانون الدفعة 21: نموذج صغير ليس مرشحًا — جودته ليست دليلًا
    "limitations": ("ميكانيكا فقط: يثبت سلامة مسار العدة (قناة transformers + قالب + توكنة بأقنعة "
                    "خسارة + فصل بيانات + تدريب LoRA فعلي + حفظ/استئناد محول + إعادة تحميل بارد "
                    "+ قياس قبل/بعد بنفس الفحوص) — لا يثبت قابلية تدريب Jais-3-32B على T4×2 "
                    "(حصر Canary على Kaggle) ولا جودة أي مرشح (بروتوكول الجودة ≥2048 توكن "
                    "والبطارية الكاملة هو قياس T3 المفصول) · max_tokens=96 هنا ميكانيكي حصرًا."),
    "stages": {},
}


def step(msg):
    print(f"\n{'=' * 70}\n== {msg}\n{'=' * 70}", flush=True)


def save_evidence(stage=None, more=None):
    if stage:
        evidence["stages"][stage] = evidence["stages"].get(stage) or {}
        if more:
            evidence["stages"][stage].update(more)
    evidence["utc"] = utc_now()
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(EVID, "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)


def run_eval(out_sub, tag, adapter=None):
    """تشغيل القياس عبر m2_run_battery.py — نفس القناة والفحوص التي تستخدمها Canary."""
    cmd = [sys.executable, "scripts/m2_run_battery.py",
           "--channel", "transformers", "--model", LOCAL_MODEL,
           "--case-ids", EVAL_CASE_IDS, "--probe-ids", EVAL_PROBE_IDS,
           "--max-tokens", str(EVAL_MAX_TOKENS),
           "--out-dir", os.path.join(WORK, out_sub), "--tag", tag]
    if adapter:
        cmd += ["--adapter", adapter]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    print(r.stdout[-1500:] if r.stdout else "", flush=True)
    if r.returncode != 0:
        print(r.stderr[-2000:] if r.stderr else "", file=sys.stderr, flush=True)
        raise RuntimeError(f"فشل القياس ({tag}) — رمز {r.returncode}")
    rows = {}
    for p in glob.glob(os.path.join(WORK, out_sub, "*.jsonl")):
        for line in open(p, encoding="utf-8"):
            if line.strip():
                rec = json.loads(line)
                rows[rec["id"]] = rec
    return rows


def main():
    global LOCAL_MODEL, WORK
    ap = argparse.ArgumentParser(description="تحقق ميكانيكا مسار Canary محليًا (CPU)")
    ap.add_argument("--model-repo", default=DEFAULT_MODEL_REPO)
    ap.add_argument("--work", default="/tmp/m3-mech")
    args = ap.parse_args()
    WORK, LOCAL_MODEL = args.work, os.path.join(args.work, "model")
    t0 = time.time()

    step("0) تحقق حي من ترخيص النموذج الصغير (فاشل-مغلق — نمط §9-2 نفسه)")
    import urllib.request
    api = json.loads(urllib.request.urlopen(urllib.request.Request(
        f"https://huggingface.co/api/models/{args.model_repo}",
        headers={"User-Agent": "AlkemosAI-local-mechanics"}), timeout=60).read())
    tags = [t.split(":", 1)[1] for t in api.get("tags", []) if t.startswith("license:")]
    if not any(t.lower() in LICENSE_ALLOWED for t in tags):
        raise RuntimeError(f"فشل تحقق الترخيص الحي: {tags} — المسموح {LICENSE_ALLOWED} حصرًا")
    save_evidence("model_license", {"repo": args.model_repo, "license_tags": tags,
                                    "revision": api.get("sha"),
                                    "not_candidate": True})

    step("1) تنزيل النموذج الصغير (عام — بلا توكن)")
    from huggingface_hub import snapshot_download
    dl_t0 = time.time()
    LOCAL_MODEL = snapshot_download(args.model_repo, local_dir=LOCAL_MODEL)
    dl_s = round(time.time() - dl_t0, 1)
    save_evidence("download", {"seconds": dl_s})

    step("2) القياس القبلي — نفس معرفات قياس Canary عبر القناة نفسها")
    before = run_eval("before", "before-base")
    save_evidence("eval_before", {"ids": sorted(before),
                                  "deviation": {"max_tokens": EVAL_MAX_TOKENS,
                                                "reason": "ميكانيكا CPU — بروتوكول ≥2048 للقياس الحقيقي"}})

    step(f"3) التدريب الفعلي: LoRA r={LORA_R} + {OPT_STEPS} خطوات محسّن حقيقية على CPU")
    from transformers import AutoModelForCausalLM, AutoTokenizer, get_cosine_schedule_with_warmup
    from peft import LoraConfig, get_peft_model
    tok = AutoTokenizer.from_pretrained(LOCAL_MODEL)
    model = from_pretrained_any_dtype(
        AutoModelForCausalLM, LOCAL_MODEL, torch.bfloat16)
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    model = get_peft_model(model, LoraConfig(
        r=LORA_R, lora_alpha=LORA_ALPHA, lora_dropout=LORA_DROPOUT,
        target_modules=LORA_TARGET, bias="none", task_type="CAUSAL_LM"))
    model.print_trainable_parameters()
    n_lora_modules = len([n for n, _ in model.named_modules() if "lora_A" in n])

    records = []
    for f in glob.glob(os.path.join(ROOT, "datasets", "v0.1", "sft-*.jsonl")):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                records.append(json.loads(line))
    prot_texts, prot_ids = mlib.protected_texts(
        os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl"),
        os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"))
    violations = mlib.exclusion_violations(records, prot_texts, prot_ids)
    if violations:
        raise RuntimeError(f"فصل صارم منتهك (فشل مغلق): {violations[:5]}")
    train_records = deterministic_sample(records, N_RECORDS)
    save_evidence("training_data", {"pool": len(records), "sample_n": len(train_records),
                                    "protected_texts": len(prot_texts), "violations": 0})

    def tokenize_record(rec):
        msgs = [{"role": "system", "content": SYSTEM_PROMPT}] + \
               [{"role": t["role"], "content": t["content"]} for t in rec["messages"]]
        full = normalize_template_ids(tok.apply_chat_template(msgs, tokenize=True))
        prompt_msgs = [{"role": "system", "content": SYSTEM_PROMPT}] + \
                      [{"role": t["role"], "content": t["content"]} for t in rec["messages"][:-1]]
        prompt = normalize_template_ids(tok.apply_chat_template(
            prompt_msgs, tokenize=True, add_generation_prompt=True))
        if full[:len(prompt)] != prompt:
            return None
        ids, labels = full[:CTX], [-100] * min(len(prompt), CTX) + \
            full[min(len(prompt), CTX):CTX]
        return {"input_ids": ids, "labels": labels, "n": len(ids)}

    tokenized = [t for t in (tokenize_record(r) for r in train_records) if t and t["n"] >= 4]
    print(f"توكنة: {len(tokenized)} سجلًا صالحًا من {len(train_records)}")

    trainable = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable, lr=LR, weight_decay=0.0)
    scheduler = get_cosine_schedule_with_warmup(optimizer, WARMUP, OPT_STEPS)
    step_losses, order, opt_done = [], [], 0
    train_t0 = time.time()
    while opt_done < OPT_STEPS:
        if not order:
            order = tokenized[:]
            order.reverse()
        micro_losses = []
        for _ in range(GRAD_ACCUM):
            batch = order.pop()
            ids = torch.tensor([batch["input_ids"]])
            lab = torch.tensor([batch["labels"]])
            out = model(input_ids=ids, attention_mask=torch.ones_like(ids), labels=lab)
            (out.loss / GRAD_ACCUM).backward()
            micro_losses.append(float(out.loss))
        torch.nn.utils.clip_grad_norm_(trainable, 1.0)
        optimizer.step()
        scheduler.step()
        optimizer.zero_grad()
        opt_done += 1
        step_losses.append((opt_done, sum(micro_losses) / len(micro_losses)))
        print(f"  خطوة {opt_done}/{OPT_STEPS} · خسارة {step_losses[-1][1]:.4f} · "
              f"lr {scheduler.get_last_lr()[0]:.2e}", flush=True)
    train_s = round(time.time() - train_t0, 1)
    loss = loss_summary(step_losses)
    # (دفعة 25 — إصلاح حكم العينة الصغيرة) مواصفة §9 (أول50/آخر50) مصممة لـ500 خطوة؛
    # مع 8 خطوات تقارن القائمة بنفسها (first==last دائمًا) — قارن نصفي الدورة بدلًا منها
    half = max(1, len(step_losses) // 2)
    first_half = sum(l for _, l in step_losses[:half]) / half
    second_half = sum(l for _, l in step_losses[half:]) / max(1, len(step_losses) - half)
    small_n_declined = second_half < first_half
    save_evidence("training", {
        "done_opt_steps": opt_done, "time_s": train_s,
        "loss": loss,
        "loss_small_n": {"first_half_mean": round(first_half, 5),
                          "second_half_mean": round(second_half, 5),
                          "declined": small_n_declined,
                          "why": "مقارنة نصفي الدورة — أول50/آخر50 (§9) مصممة لـ500 خطوة"}, "lr": LR, "warmup": WARMUP,
        "micro_bs": MICRO_BS, "grad_accum": GRAD_ACCUM, "ctx": CTX,
        "lora": {"r": LORA_R, "alpha": LORA_ALPHA, "dropout": LORA_DROPOUT,
                 "targets": LORA_TARGET, "n_lora_modules": n_lora_modules},
        "n_trainable_params": int(sum(p.numel() for p in trainable)),
        "real_optimizer_steps": True,  # خطوات محسّن فعلية بتدرجات حقيقية — لا محاكاة
    })

    step("4) حفظ المحول (أوزان التخصيص) + بصمة sha256 + إعادة تحميل باردة")
    adapter_dir = os.path.join(WORK, "adapter-r16")
    model.save_pretrained(adapter_dir)
    tok.save_pretrained(adapter_dir)
    adp = os.path.join(adapter_dir, "adapter_model.safetensors")
    sha = hashlib.sha256(open(adp, "rb").read()).hexdigest() if os.path.exists(adp) else None
    del model, optimizer
    torch.cuda.empty_cache() if torch.cuda.is_available() else None
    import gc
    gc.collect()
    # إعادة تحميل باردة داخل هذه العملية: أساس جديد + PeftModel فوق الملف المحفوظ
    base = from_pretrained_any_dtype(AutoModelForCausalLM, LOCAL_MODEL, torch.bfloat16)
    from peft import PeftModel
    reloaded = PeftModel.from_pretrained(base, adapter_dir)
    reloaded.eval()
    q = "ما هو الماء؟"
    ids = torch.tensor([normalize_template_ids(tok.apply_chat_template(
        [{"role": "user", "content": q}], add_generation_prompt=True,
        tokenize=True, return_tensors="pt"))])
    with torch.no_grad():
        out = reloaded.generate(input_ids=ids, do_sample=False, max_new_tokens=32,
                                pad_token_id=tok.pad_token_id or tok.eos_token_id)
    cold_gen = tok.decode(out[0][ids.shape[1]:], skip_special_tokens=False)
    save_evidence("adapter", {"dir": os.path.basename(adapter_dir),
                              "files": sorted(os.listdir(adapter_dir)),
                              "bytes": sum(os.path.getsize(os.path.join(adapter_dir, f))
                                           for f in os.listdir(adapter_dir)),
                              "adapter_model_sha256": sha,
                              "cold_reload_generation_nonempty": bool(cold_gen.strip()),
                              "cold_gen_head": cold_gen[:200]})
    del base, reloaded
    gc.collect()

    step("5) القياس البعدي — نفس الحالات عبر عملية جديدة (إعادة تحميل باردة حقيقية)")
    after = run_eval("after", "after-adapter", adapter=adapter_dir)

    step("6) مقارنة قبل/بعد + الخلاصة الميكانيكية")
    comparison = {}
    for cid in sorted(before):
        b, a = before[cid], after.get(cid, {})
        comparison[cid] = {
            "num_score_before": b.get("num_score"), "num_score_after": a.get("num_score"),
            "verdict_before": b.get("verdict_ok"), "verdict_after": a.get("verdict_ok"),
            "lang_match_before": b.get("lang_match"), "lang_match_after": a.get("lang_match"),
            "ntok_before": b.get("ntok"), "ntok_after": a.get("ntok"),
        }
    mechanics_ok = bool(
        len(before) == 4 and len(after) == 4
        and small_n_declined and sha and cold_gen.strip()
        and n_lora_modules > 0)
    evidence["quality_before_after"] = comparison
    evidence["overall_mechanics_pass"] = mechanics_ok
    evidence["elapsed_min"] = round((time.time() - t0) / 60, 1)
    save_evidence("verdict")
    print(json.dumps({"overall_mechanics_pass": mechanics_ok, "loss": loss,
                      "n_ids_before": len(before), "n_ids_after": len(after),
                      "adapter_sha256": str(sha)[:16]}, ensure_ascii=False, indent=1))
    if not mechanics_ok:
        raise SystemExit("فشل تحقق الميكانيكا — انظر الدليل")
    print(f"OK — دليل الميكانيكا: {os.path.relpath(EVID, ROOT)}")


if __name__ == "__main__":
    main()
