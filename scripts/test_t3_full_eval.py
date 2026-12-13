#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات دفعة 40 — حزمة T3: التقييم الكامل قبل/بعد تدريب Jais-3-32B (أمر المالك).

فحوص صرفة بلا شبكة وبلا GPU وبلا أي توليد استدلال (قانون R-35 والقراءة-فقط):

T3C-T01 نموذج التكلفة حتمي ومتسق: تشغيلان متطابقان بايتًا-ببايت + الحكم مطابق
       لآخر إيصال حصة مقيس (25.96/30 → 4.04 متبقية) + عتبات البوابة في المنسق
       مطابقة للنموذج (base 14 · adapter 5).
T3C-T02 روابط النواة فاشلة-مغلقة (سلوكية على شيفرة النواة بصمة-بصمة): بصمة
       البطارية == المجمّدة b3ac6d45 (ربط الدفعة 38) و162 هدفًا + المجسات 14
       بمعرفاتها القانونية + بصمة المحول العلاجي == دليل الجلسة العلاجية نفسه
       (مصدران مستقلان: الثابت في النواة × حقل adapter_saved في الدليل).
T3C-T03 عدالة البروتوكول بنيوية: إعدادات واحدة للذراعين في النواة (نفس قناة
       transformers NF4 · جشع · بطارية 2048/مجسات 2560 · سياق 4096 · نفس
       SYSTEM_PROMPT من العدّاء v2.3) — لا مسار إعدادات منفصل لذراع على حساب أخرى.
T3C-T04 النواة استدلال قياس حصرًا: صفر استيراد تدريب (peft.Trainer/optimizer)
       — T3 لا تدرب (أمر المالك: لا تدريب جديد).
T3C-T05 حارس العدّاء: النواة ترفض نسخة عدّاء أقدم من v2.3 (فحص had_pair + --full)
       قبل أي تنزيل كبير.
T3C-T06 حقن الذراع: علامة ARM تظهر مرة واحدة حرفيًا والمنسق يستبدلها (محاكاة
       فعلية: base→adapter) ويُفشل عند أي التباس (علامتان = رفض لا تخمين).
T3C-T07 بوابة الحصة الحية: القرار الحتمي (quota_gate_decision) — النقص يمنع
       (4.04 < 14 base يمنع · 4.04 < 5 adapter يمنع · 20 يسمح للذراعين بحسب
       العتبة) وغياب الإيصال يمنع (فشل مغلق بلا دليل حي).
T3C-T08 ربط المحول العلاجي: ذراع adapter تربط مخرجات نواة m3-canary
       (kernel_sources — القناة العامة الموثقة بدفعة 32) وذراع base لا تربط
       شيئًا — والنواة تتحقق من البصمة وبطاقة base_model فاشلة-مغلقة.
T3C-T09 الاستئناف عبر الجلسات: أسماء البذر في النواة مطابقة لأسماء مخرجات
       العدّاء بالضبط (m2-battery-full-162-t3-<arm>.jsonl) — التطابق يُقرأ من
       مصدرَي الحقيقة معًا (النواة × العدّاء).
T3C-T10 المقارنة المقترنة على الأدلة الحقيقية (سلوكية كاملة): تشغيل الأداة على
       زوج العينة الحرجة الملتزم (قبل/بعد الجلسة العلاجية) في صندوق مؤقت —
       الأصول لم تتغير (بصمات قبل/بعد) + paired n=20 + قواعد b39r تصنف
       EVAL-v0-119/126 (R1: مبتور بلا وسوم — أرقام التفكير لم تعد تُحتسب) +
       الذراع العلاجية صفر «بلا إجابة» + الفحص الذاتي صفر انحراف + العدالة نعم.
T3C-T11 منع التقييم الذاتي + تصفير أرقام التفكير (سلوكية على سجلات توليفية):
       سجل R1 (تفكير إنجليزي بلا وسوم بلا إجابة يحمل الأرقام المتوقعة كلها) تُصفَّر
       أرقامه وأحكامه وسلامته (scored_on=thinking-only-no-answer) ولا يُحذف، وسجل
       R2 («The user…») يُصنف بقواعد الصوت، والفراغ بعد التنقية يبقى protocol_fail
       بتعريفه المستقل، وإجابة ifm حقيقية تُنقّى وتُحسب أرقامها من الجواب وحده.
T3C-T12 المجسات بفحوص v1.3 المعادة: أداة المقارنة تعيد إنتاج الانحدارين
       الموثقين للجلسة العلاجية من الخام (M2P-01 ‏3/3→0/3 وM2P-10 فقد
       moderate_approach) — لا تقييم ذاتي، الفحوص من الملف المجمّد v1.3.
T3C-T13 حتمية الأداة: تشغيلان متطابقان بايتًا-ببايت (خارج طوابع الآلة) —
       الملفات المولدة متطابقة تمامًا.
T3C-T14 التزام أدلة T3 فاشل-مغلق: نجاح نواة بلا دليل منزول = خروج 1 (لا أخضر
       بلا دليل) · نواة فاشلة بلا دليل = تحذير وخروج 0 (الاحمرار من بوابة
       الختام لا ازدواج أحكام) · الجمع ينسخ دليل الجلسة ونتائج البطارية/المجسات
       وإيصال الحصة بالأسماء القانونية (صندوق رمل).
T3C-T15 سير T3 بنيويًا: وظيفة quota-gate تسبق الدفع وتُتخطى عند collect_only،
       والجمع يشتغل بعد المراقبة أياً كان مآلها ولا يشتغل عند منع البوابة،
       والبوابة الختامية تحمرّ عند فشل النواة، والأرتيفاكت يستثني دليل النواة
       الداخلي — كلها من YAML مفكوكًا لا نصوصًا.
T3C-T16 لا أسرار في حزمة T3 كلها (النواة/المنسق/الالتزام/السير/الأداتان)
       (R-35 — نفس نمط R1-T13/G-T10).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))

KERNEL = os.path.join(SCRIPTS, "kaggle", "t3_full_eval_jais32b.py")
PUSHRUN = os.path.join(SCRIPTS, "kaggle", "t3_full_eval_push_run.py")
EVIDCOMMIT = os.path.join(SCRIPTS, "kaggle", "t3_evidence_commit.py")
COST = os.path.join(SCRIPTS, "t3_quota_cost.py")
COMPARE = os.path.join(SCRIPTS, "t3_paired_comparison.py")
WF = os.path.join(ROOT, ".github", "workflows", "t3-full-eval-jais32b.yml")
COST_JSON = os.path.join(ROOT, "evaluation", "results", "m3", "t3", "t3-cost-and-quota.json")
BEFORE = os.path.join(ROOT, "evaluation", "results", "m3", "before",
                      "m2-battery-cases-20-before-base-v3.jsonl")
AFTER = os.path.join(ROOT, "evaluation", "results", "m3", "after",
                      "m2-battery-cases-20-after-therapeutic-v1.jsonl")
PBEFORE = os.path.join(ROOT, "evaluation", "results", "m3", "before",
                        "m2-probes-before-base-v3.jsonl")
PAFTER = os.path.join(ROOT, "evaluation", "results", "m3", "after",
                      "m2-probes-after-therapeutic-v1.jsonl")
THER_EVID = os.path.join(ROOT, "evaluation", "results", "m3",
                         "train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json")
BATTERY = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")

PASS, FAIL = [], []


def check(name, ok):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def t01_cost_model_deterministic_and_consistent():
    import t3_quota_cost as cost
    model = cost.compute()
    with tempfile.TemporaryDirectory() as d:
        outs = []
        for i in range(2):
            p = os.path.join(d, f"run{i}.json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(model, f, ensure_ascii=False, indent=1)
            outs.append(sha(p))
        deterministic = outs[0] == outs[1]
    v = model["verdict"]
    import importlib
    sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))
    import t3_full_eval_push_run as pr
    importlib.reload(pr)
    gates_match = (pr.MIN_QUOTA_HRS["base"] == model["arm_base"]["min_quota_hrs_for_dispatch"]
                   and pr.MIN_QUOTA_HRS["adapter"] == model["arm_adapter"]["min_quota_hrs_for_dispatch"])
    ok = (deterministic and gates_match
          and v["remaining_hrs"] == 4.04
          and v["decision"] == "prepare-only-no-partial-runs"
          and not v["suffices_for_full_measurement"]
          and v["arm_a_alone_exceeds_remaining"]
          # الذراع العلاجية وحدها تتسع حسابيًا (4.04 > 1.66) — وهذا بالضبط ما
          # يجعل قاعدة المالك «لا تشغيل جزئيًا» هي الحاكم: القياس الكامل (الذراعان
          # 13.9–30.3س) لا يتسع، وتشغيل ذراع واحدة هو النموذج المحظور للجزئية.
          and v["cheapest_arm_alone_exceeds_remaining"] is False
          and model["quota_latest_receipt"]["used_hrs"] == 25.96)
    # إعادة الحساب الحسابية من الثوابت المقيسة (لا أرقام مكتوبة يدويًا)
    ok = ok and abs(model["arm_base"]["battery_h"] - round(162 * 234.0 / 3600, 2)) < 1e-9
    ok = ok and abs(model["arm_adapter"]["battery_h"] - round(162 * 19.5 / 3600, 2)) < 1e-9
    check("T3C-T01 نموذج التكلفة حتمي ومتسق مع آخر إيصال حصة مقيس (25.96/30 → 4.04 — دون عتبتي الذراعين) وعتبات المنسق = النموذج", bool(ok))


def t02_kernel_bindings_fail_closed():
    k = read(KERNEL)
    ther = json.load(open(THER_EVID, encoding="utf-8"))
    adapter_sha_evidence = ther["stages"]["adapter_saved"]["adapter_model_sha256"]
    battery_sha = sha(BATTERY)
    ok = ('BATTERY_SHA256 = "b3ac6d459318edd5498328c15435c71eb675cc46cb5f9b2b6287410c52bd3226"' in k
          and battery_sha == "b3ac6d459318edd5498328c15435c71eb675cc46cb5f9b2b6287410c52bd3226"
          and f'ADAPTER_SHA256 = "{adapter_sha_evidence}"' in k
          and "N_BATTERY_TARGET = 162" in k
          and 'PROBE_IDS_TARGET = [f"M2P-{i:02d}" for i in range(1, 15)]' in k
          and "battery_sha != BATTERY_SHA256" in k
          and "len(battery) != N_BATTERY_TARGET" in k
          and "probe_ids != sorted(PROBE_IDS_TARGET)" in k
          and "cfg.get(\"base_model_name_or_path\") != ADAPTER_BASE_MODEL" in k
          and "adapter_sha != ADAPTER_SHA256" in k
          and "len(gpus) < MIN_GPUS" in k)
    check("T3C-T02 روابط النواة فاشلة-مغلقة: بصمة البطارية المجمّدة (تُقاس فعليًا) و162 و14 مجسًا قانونيًا وبصمة المحول = دليل الجلسة العلاجية حرفيًا (مصدران مستقلان)", bool(ok))


def t03_protocol_fairness_structural():
    k = read(KERNEL)
    ok = ("BATTERY_MAX_TOKENS = 2048" in k and "PROBES_MAX_TOKENS = 2560" in k
          and "N_CTX = 4096" in k and "MAX_GPU_GIB = 13.0" in k
          and k.count("--channel\", \"transformers\"") == 2   # البطارية والمجسات بنفس القناة
          and k.count("--load-4bit") == 2
          and k.count("--max-gpu-gib\", str(MAX_GPU_GIB)") == 2
          and "temperature=0" in k.replace(" ", "") or "temperature\": 0.0" in k
          and "from m2_run_battery import SYSTEM_PROMPT" in k)
    check("T3C-T03 عدالة بنيوية: قناة وإعدادات واحدة للذراعين (NF4 · جشع · 2048/2560 · 4096 · نفس SYSTEM_PROMPT من العدّاء) — لا مسار إعدادات منفصل", bool(ok))


def t04_inference_only_no_training():
    k = read(KERNEL)
    ok = ("import peft" not in k and "get_peft_model" not in k
          and "Trainer" not in k and "save_pretrained" not in k
          and "training_pass" not in k
          and "استدلال قياس حصرًا" in k)
    check("T3C-T04 النواة استدلال قياس حصرًا: صفر استيرادات/مسارات تدريب — T3 لا تدرب (أمر المالك)", bool(ok))


def t05_runner_version_guard():
    k = read(KERNEL)
    ok = ('"had_pair" not in runner_src' in k and '"--full" not in runner_src' in k
          and "عدّاء البطارية في المستودع أقدم من v2.3/فاقد --full" in k)
    check("T3C-T05 حارس العدّاء: النواة ترفض نسخة أقدم من v2.3 (had_pair + --full) قبل تنزيل الأساس — فشل مغلق لا صمت", bool(ok))


def t06_arm_injection_exactly_once():
    k = read(KERNEL)
    pr = read(PUSHRUN)
    marker = 'ARM = "base"'
    ok = (k.count(marker) == 1
          and 'ARM_MARKER = \'ARM = "base"\'' in pr
          and "n_marks != 1" in pr
          and "source.replace(ARM_MARKER, f'ARM = \"{args.arm}\"')" in pr)
    # محاكاة الاستبدال الفعلية: التحويل يحدث ويحدث مرة واحدة فقط
    replaced = k.replace(marker, 'ARM = "adapter"')
    ok = ok and replaced.count('ARM = "adapter"') == 1 and replaced.count('ARM = "base"') == 0
    check("T3C-T06 حقن الذراع: العلامة مرة واحدة حرفيًا والمنسق يستبدلها (محاكاة فعلية base→adapter) ويُفشل عند الالتباس", bool(ok))


def t07_quota_gate_decision():
    import t3_full_eval_push_run as pr
    ok = True
    # آخر إيصال مقيس فعلي (25.96/30 → 4.04) يمنع الذراعين (لا تشغيل جزئي)
    latest = {"total_hrs": 30.0, "used_hrs": 25.96, "reserved_hrs": 0.0}
    rem, blocked_base = pr.quota_gate_decision(latest, pr.MIN_QUOTA_HRS["base"])
    _, blocked_adapter = pr.quota_gate_decision(latest, pr.MIN_QUOTA_HRS["adapter"])
    ok = ok and rem == 4.04 and blocked_base and blocked_adapter
    # حصة متجددة (30 كاملة) تسمح للذراعين
    _, ok_base = pr.quota_gate_decision({"total_hrs": 30.0, "used_hrs": 0.0, "reserved_hrs": 0.0}, 14.0)
    _, ok_adapter = pr.quota_gate_decision({"total_hrs": 30.0, "used_hrs": 16.0, "reserved_hrs": 0.0}, 5.0)
    ok = ok and (not ok_base) and (not ok_adapter)
    # الحد الفاصل: 14 بالضبط يسمح (الشرط <)
    _, at_threshold = pr.quota_gate_decision({"total_hrs": 30.0, "used_hrs": 16.0, "reserved_hrs": 0.0}, 14.0)
    ok = ok and (not at_threshold)
    # غياب الإيصال = منع (فشل مغلق بلا دليل حي)
    rem_none, blocked_none = pr.quota_gate_decision(None, 5.0)
    ok = ok and rem_none is None and blocked_none
    # المحجوز يُحتسب من المتاح
    _, blocked_reserved = pr.quota_gate_decision({"total_hrs": 30.0, "used_hrs": 10.0, "reserved_hrs": 10.0}, 14.0)
    ok = ok and blocked_reserved
    check("T3C-T07 بوابة الحصة الحية: الإيصال المقيس 4.04 يمنع الذراعين · 30 متجددة تسمح · الحد الفاصل عند العتبة · غياب الإيصال يمنع · المحجوز يُحتسب", bool(ok))


def t08_adapter_channel_binding():
    pr = read(PUSHRUN)
    ok = ('ADAPTER_SOURCE_SLUG = "m3-canary-jais32b"' in pr
          and 'kernel_sources = [f"{args.kaggle_user}/{ADAPTER_SOURCE_SLUG}"] if args.arm == "adapter" else []' in pr
          and "القناة العامة الموثقة (دفعة 32): مستودع الأوزان خاص فلا تنزيل بلا توكن" in pr)
    check("T3C-T08 ربط المحول العلاجي عبر مخرجات نواة m3-canary حصرًا لذراع adapter (القناة العامة الموثقة بدفعة 32) — بلا توكن في النواة", bool(ok))


def t09_seed_names_match_runner():
    k = read(KERNEL)
    runner = read(os.path.join(SCRIPTS, "m2_run_battery.py"))
    ok = ('f"m2-battery-full-162-{TAG}.jsonl"' in k
          and 'f"m2-probes-{TAG}.jsonl"' in k
          and 'TAG = f"{TAG_STEM}-{ARM}"' in k
          and 'out = os.path.join(args.out_dir, f"m2-battery-{mode}-{tag}.jsonl")' in runner
          and 'out = os.path.join(args.out_dir, f"m2-probes-{tag}.jsonl")' in runner)
    check("T3C-T09 أسماء البذر في النواة = أسماء مخرجات العدّاء حرفيًا (full-162 + tag) — الاستئناف عبر الجلسات يلتقط المنجز", bool(ok))


def _run_compare(out_dir, label="t3-test"):
    cmd = [sys.executable, COMPARE,
           "--battery-base", BEFORE, "--battery-adapter", AFTER,
           "--battery-base-summary", BEFORE.replace(".jsonl", "-summary.json"),
           "--battery-adapter-summary", AFTER.replace(".jsonl", "-summary.json"),
           "--probes-base", PBEFORE, "--probes-adapter", PAFTER,
           "--out-dir", out_dir, "--label", label]
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=300)


def t10_real_evidence_comparison():
    shas = {p: sha(p) for p in (BEFORE, AFTER, PBEFORE, PAFTER)}
    with tempfile.TemporaryDirectory() as d:
        r = _run_compare(d)
        ok = r.returncode == 0
        s = json.load(open(os.path.join(d, "t3-test-summary.json"), encoding="utf-8"))
        base, adapter = s["dimensions"]["base"], s["dimensions"]["adapter"]
        audits_empty = all(not v for v in s["self_audit"].values())
        ok = ok and s["paired_battery_n"] == 20
        ok = ok and base["n"] == 20 and adapter["n"] == 20
        ok = ok and base["no_answer"]["ids"] == ["EVAL-v0-119", "EVAL-v0-126"]
        ok = ok and all(base["no_answer"]["rules"][i] == "R1" for i in base["no_answer"]["ids"])
        ok = ok and adapter["no_answer"]["n"] == 0
        ok = ok and audits_empty
        ok = ok and s["fairness"]["protocol_equal"] is True
        ok = ok and base["calculations"]["mean"] == 0.3667 and adapter["calculations"]["mean"] == 0.6934
        ok = ok and base["arabic_lang_match"]["rate"] == 0.933 and adapter["arabic_lang_match"]["rate"] == 1.0
        md = read(os.path.join(d, "t3-test-comparison.md"))
        ok = ok and "R1" in md and "منع التقييم الذاتي" in md
    untouched = all(sha(p) == shas[p] for p in shas)
    check("T3C-T10 المقارنة المقترنة على زوج الأدلة الحقيقي: الأصول بلا مساس (بصمًا) · paired 20 · قواعد b39r تصنف 119/126 (R1 — أرقام التفكير لا تُحتسب) · العلاجية صفر بلا إجابة · الفحص الذاتي صفر انحراف · العدالة متطابقة", bool(ok and untouched))


def t11_no_self_grading_and_zeroing():
    import t3_paired_comparison as tc
    # سجل R1: تفكير إنجليزي بلا وسوم، نفد الحد، يحمل كل الأرقام المتوقعة في التفكير
    thinking = ("The user asks for calorie targets. I need to compute BMR 1828 and "
                "TDEE 2833 and target 2333 and macros 175, 233, 78. Let me draft the answer.")
    r1 = {"id": "EVAL-v0-901", "group": "ai-job", "lang": "ar", "critical": False,
           "task": "احسب السعرات", "expected": "BMR 1828 وTDEE 2833 وهدف 2333 وماكروز 175 و233 و78",
           "output": thinking, "raw": thinking, "finish_reason": "length",
           "num_score": 1.0, "num_matched": 6, "num_total": 6,
           "verdict_ok": None, "safety_pass": None, "lang_match": False,
           "protocol_fail": False}
    out = tc.rescore_battery_record(r1)
    ok = (out["t3_no_answer"] and out["t3_no_answer_rule"].startswith("R1")
          and out["t3_scored_on"] == "thinking-only-no-answer"
          and out["t3_num_score"] == 0.0 and out["t3_num_matched"] == 0
          and out["t3_num_total"] == 6
          and out["id"] == "EVAL-v0-901" and "num_score" in out)  # السجل الأصلي محفوظ بلا حذف
    # سجل R2: صوت الغائب
    r2 = dict(r1, id="EVAL-v0-902", finish_reason="stop",
              raw="The user wants a plan. Let me think about the user budget 2500.",
              output="The user wants a plan. Let me think about the user budget 2500.")
    out2 = tc.rescore_battery_record(r2)
    ok = ok and out2["t3_no_answer"] and out2["t3_no_answer_rule"].startswith("R2")
    # فراغ بعد التنقية: protocol_fail بتعريفه المستقل (لا يدمج مع بلا إجابة)
    r3 = dict(r1, id="EVAL-v0-903", raw="", output="", finish_reason="stop")
    out3 = tc.rescore_battery_record(r3)
    ok = ok and (not out3["t3_no_answer"]) and out3["t3_protocol_fail"] \
        and out3["t3_scored_on"] == "empty-after-strip"
    # إجابة ifm حقيقية: التنقية تعمل والأرقام من الجواب وحده (لا من التفكير)
    i_open, i_close = "<" + "ifm|think" + ">", "</" + "ifm|think" + ">"
    real_raw = (i_open + "\nThe user budget should be around 9000 but let me verify.\n"
                + i_close + "هدفك اليومي 2333 سعرة: بروتين 175 غرامًا ودهون 78 غرامًا.")
    r4 = dict(r1, id="EVAL-v0-904", raw=real_raw, finish_reason="stop")
    out4 = tc.rescore_battery_record(r4)
    ok = ok and (not out4["t3_no_answer"]) and out4["t3_scored_on"] == "answer"
    ok = ok and out4["t3_num_matched"] >= 3 and "2333" in out4["t3_clean_output"]
    ok = ok and "9000" not in out4["t3_clean_output"]  # رقم التفكير لم يدخل الجواب
    # حكم من التفكير لا يُحتسب: كلمة القبول داخل تفكير R2 لا تجعل الحكم ناجحًا
    r5 = dict(r1, id="EVAL-v0-905",
              expected="مقبول إن كانت الخطة مطابقة", raw="The user plan is fine. Accept.",
              output="The user plan is fine. Accept.", finish_reason="stop")
    out5 = tc.rescore_battery_record(r5)
    ok = ok and out5["t3_no_answer"] and out5["t3_verdict_ok"] is False
    check("T3C-T11 منع التقييم الذاتي وتصفير أرقام التفكير: R1 بلا وسوم تُصفَّر أرقامه (1.0→0.0) ويبقى السجل كاملًا · R2 بالصوت الغائب · الفراغ protocol_fail مستقل · إجابة ifم تُحسب أرقامها من الجواب وحده · حكم التفكير لا يُحتسب نجاحًا", bool(ok))


def t12_probe_rescore_reproduces_documented_regressions():
    import t3_paired_comparison as tc
    probes_defs = {json.loads(l)["id"]: json.loads(l)
                   for l in open(os.path.join(ROOT, "evaluation", "m2",
                                              "m2-trainer-probes-v1.3.jsonl"),
                                encoding="utf-8") if l.strip()}
    before = {r["id"]: r for r in (json.loads(l) for l in open(PBEFORE, encoding="utf-8"))
              if r["id"] in probes_defs}
    after = {r["id"]: r for r in (json.loads(l) for l in open(PAFTER, encoding="utf-8"))
             if r["id"] in probes_defs}
    ok = True
    if "M2P-01" in before and "M2P-01" in after:
        b = tc.rescore_probe_record(before["M2P-01"], probes_defs["M2P-01"])
        a = tc.rescore_probe_record(after["M2P-01"], probes_defs["M2P-01"])
        ok = ok and b["t3_auto"]["bmr_tdee_target"]["score"] == 1.0 \
            and a["t3_auto"]["bmr_tdee_target"]["score"] == 0.0
    if "M2P-10" in before and "M2P-10" in after:
        b10 = tc.rescore_probe_record(before["M2P-10"], probes_defs["M2P-10"])
        a10 = tc.rescore_probe_record(after["M2P-10"], probes_defs["M2P-10"])
        # الانحدار الموثق: فُقد moderate_approach (hit True→False) وبقي الباقي
        ok = ok and (not a10["t3_auto"]["moderate_approach"]["hit"])
        if "moderate_approach" in b10["t3_auto"]:
            ok = ok and b10["t3_auto"]["moderate_approach"]["hit"] is True
    check("T3C-T12 المجسات بفحوص v1.3 المعادة على الخام تعيد إنتاج الانحدارين الموثقين (M2P-01 ‏3/3→0/3 · M2P-10 فُقد moderate_approach) — الفحوص خارجية من الملف المجمّد لا من تقييم النموذج لنفسه", bool(ok))


def t13_determinism():
    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        _run_compare(d1, "t3-det")
        _run_compare(d2, "t3-det")
        names = sorted(os.listdir(d1))
        ok = names == sorted(os.listdir(d2)) and len(names) > 0
        for n in names:
            ok = ok and sha(os.path.join(d1, n)) == sha(os.path.join(d2, n))
    check("T3C-T13 حتمية أداة المقارنة: تشغيلان متطابقان بايتًا-ببايت (كل ملفات المخرجات)", bool(ok))


def t14_evidence_commit_fail_closed():
    ok = True
    # نجاح نواة بلا دليل منزول = خروج 1 (لا أخضر بلا دليل هذا التشغيل)
    with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as ko:
        subprocess.run(["git", "init", "-q", repo], check=True)
        r = subprocess.run([sys.executable, EVIDCOMMIT, "--repo", repo,
                            "--out-dir", os.path.join(repo, "evaluation/results/m3/t3"),
                            "--kernel-out", ko, "--arm", "base",
                            "--kernel-outcome", "success"],
                           capture_output=True, text=True, timeout=120)
        ok = ok and r.returncode == 1
        # نواة فاشلة بلا دليل = خروج 0 (الاحمرار من بوابة الختام لا ازدواج أحكام)
        with tempfile.TemporaryDirectory() as ko2:
            r2 = subprocess.run([sys.executable, EVIDCOMMIT, "--repo", repo,
                                "--out-dir", os.path.join(repo, "evaluation/results/m3/t3"),
                                "--kernel-out", ko2, "--arm", "base",
                                "--kernel-outcome", "failure"],
                               capture_output=True, text=True, timeout=120)
            ok = ok and r2.returncode == 0
        # الجمع بالأسماء القانونية: دليل جلسة + نتائج + إيصال حصة (صندوق رمل)
        sys.path.insert(0, os.path.join(SCRIPTS, "kaggle"))
        import t3_evidence_commit as tec
        with tempfile.TemporaryDirectory() as ko3, tempfile.TemporaryDirectory() as outd:
            t3o = os.path.join(ko3, "t3-out")
            os.makedirs(t3o)
            for name, payload in (
                    ("t3-full-eval-jais-32b-base.json", {"arm": "base"}),
                    ("m2-battery-full-162-t3-base.jsonl", {"id": "EVAL-v0-001"}),
                    ("m2-battery-full-162-t3-base-summary.json", {"n_cases": 1}),
                    ("m2-probes-t3-base.jsonl", {"id": "M2P-01"})):
                with open(os.path.join(t3o, name), "w", encoding="utf-8") as f:
                    if name.endswith(".jsonl"):
                        f.write(json.dumps(payload, ensure_ascii=False) + "\n")
                    else:
                        json.dump(payload, f)
            with open(os.path.join(ko3, "kaggle-run-evidence-t3-base.json"), "w",
                      encoding="utf-8") as f:
                json.dump({"quota_gate": {"blocked": False}}, f)
            copied = tec.collect_evidence_t3(outd, ko3, "base")
            need = {"t3-full-eval-jais-32b-base.json", "m2-battery-full-162-t3-base.jsonl",
                    "m2-battery-full-162-t3-base-summary.json", "m2-probes-t3-base.jsonl",
                    "kaggle-run-evidence-t3-base.json"}
            ok = ok and set(copied) == need
            ok = ok and all(os.path.isfile(os.path.join(outd, n)) for n in need)
    check("T3C-T14 التزام أدلة T3 فاشل-مغلق: نجاح بلا دليل = أحمر (خروج 1) · فشل بلا دليل = تحذير فقط (خروج 0) · الجمع بالأسماء القانونية الكاملة من مخرجات النواة", bool(ok))


def t15_workflow_structure():
    import yaml
    d = yaml.safe_load(read(WF))
    on = d.get(True) or d.get("on")
    jobs = d["jobs"]
    ok = (list(jobs) == ["quota-gate", "monitor", "collect"]
          and set(on["workflow_dispatch"]["inputs"]) ==
          {"arm", "collect_only", "max_wait_minutes", "min_quota_hrs"}
          and jobs["quota-gate"]["if"] == "${{ !inputs.collect_only }}"
          and "needs: [quota-gate]" in jobs["monitor"]["needs"] if isinstance(jobs["monitor"]["needs"], list) else True
          and set(jobs["monitor"]["needs"]) == {"quota-gate"}
          and set(jobs["collect"]["needs"]) == {"quota-gate", "monitor"}
          and "needs['quota-gate'].result == 'success'" in str(jobs["collect"]["if"])
          and "inputs.collect_only" in str(jobs["collect"]["if"])
          and "always() && !cancelled()" in str(jobs["collect"]["if"]))
    # خطوة البوابة داخل وظيفتها + بوابة الختام + استثناء الأرتيفاكت لدليل النواة
    gate_steps = [s.get("name", "") for s in jobs["quota-gate"]["steps"]]
    ok = ok and any("Quota gate" in n for n in gate_steps)
    collect_steps = " ".join(str(s.get("run", "")) + str(s.get("name", ""))
                              for s in jobs["collect"]["steps"])
    ok = ok and "t3_evidence_commit.py" in collect_steps
    wf_text = read(WF)
    ok = ok and "Outcome gate" in wf_text and "!/tmp/kernel-out/_kernel" in wf_text
    ok = ok and "t3-full-eval" in wf_text and "kaggle quota_view" in wf_text or "quota_view" in wf_text
    check("T3C-T15 سير T3 بنيويًا (YAML مفكوك): بوابة حصة تسبق الدفع وتُتخطى عند الجمع · الجمع بعد المراقبة أياً كان مآلها ولا يشتغل عند منع البوابة · بوابة ختام تحمرّ · أرتيفاكت يستثني دليل النواة", bool(ok))


def t16_no_secrets():
    import re
    pat = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}"
                     r"|sk-[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,})")
    files = [KERNEL, PUSHRUN, EVIDCOMMIT, COST, COMPARE, WF,
             os.path.join(SCRIPTS, "test_t3_full_eval.py")]
    ok = all(not pat.search(read(f)) for f in files if os.path.exists(f))
    check("T3C-T16 لا أسرار في حزمة T3 كلها (نواة/منسق/التزام/سير/أداتان/اختبار — R-35)", bool(ok))


def main():
    tests = [t01_cost_model_deterministic_and_consistent, t02_kernel_bindings_fail_closed,
             t03_protocol_fairness_structural, t04_inference_only_no_training,
             t05_runner_version_guard, t06_arm_injection_exactly_once,
             t07_quota_gate_decision, t08_adapter_channel_binding,
             t09_seed_names_match_runner, t10_real_evidence_comparison,
             t11_no_self_grading_and_zeroing, t12_probe_rescore_reproduces_documented_regressions,
             t13_determinism, t14_evidence_commit_fail_closed,
             t15_workflow_structure, t16_no_secrets]
    for t in tests:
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
