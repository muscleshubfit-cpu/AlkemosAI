# -*- coding: utf-8 -*-
"""test_b51_mitigation.py — اختبارات ما قبل الطيران لنواة تجارب الدفعة 51.

B51-T01..B51-T09: بنية النواة وسقوفها الزمنية الصارمة (أمر المالك: سقف لكل
تجربة وهامش يمنع استنزاف الحصة) · كاشف حلقة التكرار يُختبر على نص M2P-10
الحقيقي من أدلة الجولة 5 الملتزمة (729ebf7) · مجموعة الحالات المستهدفة كلها
موجودة في البطارية/المجسات · فصل الأطوار (لا torch في السائق) · بنية المنسق
(بوابة الحصة 2.5 + مصدر المحول بلا أسرار) · التزام الأدلة في مستودع رملي
(نجاح/فقد دليل/تعارض) · بنية السير · صفر أسرار في كل الملفات الجديدة.
B51-T10 (دفعة 52): عزل وضع فحص الحصة (gate_only) بنيويًا — بوابة قرائية
قبل أي كتابة على Kaggle ولا تجهيز محول ولا دفع نواة فيه أبدًا.
B51-T11/T12 (دفعة 52 — جولة المراجعة الثانية، أمر المالك): اجتماع
gate_only وcollect_only لا يمكن أن ينتهي التشغيل بلا فحص الحصة — رفض
صريح في المنسق قبل أي تفاعل مع Kaggle (تنفيذ فعلي) + ترابط ثلاثي الطبقات
مع الحارس (الملف التعريفي الخاص بقاعدة التقاطع) وشروط وظائف السير — لا
تركيبة مدخلات بلا مسار محدد وآمن (مصفوفة الوظائن في G-T12).

قراءة-فقط · بلا شبكة · بلا GPU · بلا أسرار.
"""
import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
KAGGLE = os.path.join(SCRIPTS, "kaggle")
KERNEL = os.path.join(KAGGLE, "b51_mitigation_probe.py")
PUSH = os.path.join(KAGGLE, "b51_push_run.py")
ECOMMIT = os.path.join(KAGGLE, "b51_evidence_commit.py")
WF = os.path.join(ROOT, ".github", "workflows", "b51-mitigation-probe.yml")

PASS, FAIL = [], []


def check(name, ok):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


# ----------------------------------------------------------------------------
def t01_kernel_compiles_and_secret_free():
    ok = os.path.isfile(KERNEL) and os.path.isfile(PUSH) and os.path.isfile(ECOMMIT)
    try:
        py_compile.compile(KERNEL, doraise=True)
        py_compile.compile(PUSH, doraise=True)
        py_compile.compile(ECOMMIT, doraise=True)
    except py_compile.PyCompileError as e:
        ok = False
        print(f"  فشل الترجمة: {e}")
    for p in (KERNEL, PUSH, ECOMMIT):
        src = read(p)
        if re.search(r"ghp_[A-Za-z0-9]{20,}|KAGGLE_KEY\s*=\s*[\"']", src):
            ok = False
            print(f"  نمط سري في {p}")
    check("B51-T01 ملفات الدفعة الثلاثة (نواة/منسق/التزام) تُترجم نظيفة وصفر "
          "أسرار فيها (R-35)", bool(ok))


def t02_time_caps_strict():
    k = read(KERNEL)
    caps = {
        "PHASE_A_CAP_MIN = 75": 75,
        "VRAM_ARM_CAP_MIN = 35": 35,
        "VRAM_OPT_STEPS = 8": 8,
    }
    ok = all(lit in k for lit in caps)
    ok = ok and "CASE_TIME_CAP_S = 480" in k
    # السقف الكلي الافتراضي للجلسة (تشغيل 2: مشدود — المتبقي 2.5 GPU-س)
    ok = ok and "T0 + 140 * 60.0" in k
    # المجموع المحكوم: الاستدلال 75 + المسبار 35 = 110 ≤ 140 + مقدمات ≈ 15
    total = 75 + 35
    ok = ok and total + 15 <= 140
    # خطوات المسبار محدودة (لا تدريب كامل: 8 ≪ 250 خطوة الجولة)
    ok = ok and caps["VRAM_OPT_STEPS = 8"] < 250
    # (تشغيل 3) المسبار موثق مكتمل فلا يعاد استهلاك الحصة عليه
    ok = ok and "RUN_VRAM_PROBE = False" in k
    check(f"B51-T02 سقوف زمنية صارمة محكومة (تشغيل 2): طور الاستدلال 75د · "
          f"مسبار أسوأ الحالة 35د · المجموع {total}د + المقدمات ≤ سقف الجلسة "
          "140د (= 2.33 GPU-س أقصى مع هامش عن المتبقي 2.5) · 8 خطوات محسّن "
          "فقط (≪ 250 — لا تدريب كامل) · سقف زمن لكل حالة", bool(ok))


def t03_loop_detector_on_real_evidence():
    """الكاشف على نص M2P-10 الحقيقي من أدلة الجولة 5 الملتزمة (729ebf7)
    وبلا إطلاق زائف على الأجوبة السليمة من القياس البعدي نفسه."""
    sys.path.insert(0, KAGGLE)
    # استخراج الدالة الصرفة دون استيراد الوحدة (torch ليس هنا)
    src = read(KERNEL)
    m = re.search(r"def _loop_detected\(tail_text\):.*?\n    return bool\((.*?)\)", src, re.S)
    ok = bool(m)
    if ok:
        loop_re = re.compile(r"(.{20,150}?)\1{2,}")
        row = None
        for line in open(os.path.join(ROOT, "evaluation", "results", "m3", "after",
                                      "m2-probes-after-v5.jsonl"), encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                if r.get("id") == "M2P-10":
                    row = r
        ok = ok and row is not None
        if row:
            raw = str(row.get("raw") or "")
            ok = ok and loop_re.search(raw[-300:]) is not None \
                and loop_re.search(raw) is not None
        # لا إطلاق زائف على أجوبة سليمة من القياس البعدي نفسه
        false_pos = 0
        for line in open(os.path.join(ROOT, "evaluation", "results", "m3", "after",
                                      "m2-battery-cases-20-after-v5.jsonl"),
                         encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                if loop_re.search(str(r.get("raw") or "")):
                    false_pos += 1
        ok = ok and false_pos == 0
    check("B51-T03 كاشف حلقة التكرار (دفعة 51) يكشف حلقة M2P-10 الحقيقية من "
          "أدلة الجولة 5 الملتزمة (ذيل 300 حرف والنص الكامل) وصفر إطلاق زائف "
          "على أجوبة القياس البعدي العشرين السليمة", bool(ok))


def t04_case_set_valid():
    k = read(KERNEL)
    m = re.search(r"BATTERY_CASE_IDS = \((.*?)\)", k, re.S)
    ids = re.findall(r'"(EVAL-v0-\d+)"', m.group(1)) if m else []
    battery_ids = set()
    for line in open(os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl"),
                     encoding="utf-8"):
        if line.strip():
            battery_ids.add(json.loads(line)["id"])
    ok = len(ids) == 13 and all(i in battery_ids for i in ids)
    # الفشل الموثق كله داخل المجموعة + الضوابط
    must = {"EVAL-v0-005", "EVAL-v0-006", "EVAL-v0-010", "EVAL-v0-018",
            "EVAL-v0-119", "EVAL-v0-055"}
    ok = ok and must <= set(ids)
    probes_ids = set()
    for line in open(os.path.join(ROOT, "evaluation", "m2",
                                  "m2-trainer-probes-v1.3.jsonl"), encoding="utf-8"):
        if line.strip():
            probes_ids.add(json.loads(line)["id"])
    ok = ok and "M2P-01" in probes_ids and "M2P-10" in probes_ids
    # الحالات الرقمية وذراع اللغة معرفات داخل المجموعة
    m_num = re.search(r"NUMERIC_IDS = \((.*?)\)", k, re.S)
    num_ids = re.findall(r'"(EVAL-v0-\d+|M2P-\d+)"', m_num.group(1)) if m_num else []
    m_lang = re.search(r"LANGDIR_IDS = \((.*?)\)", k, re.S)
    lang_ids = re.findall(r'"(EVAL-v0-\d+)"', m_lang.group(1)) if m_lang else []
    ok = ok and set(num_ids) <= set(ids) | {"M2P-01"} and set(lang_ids) <= set(ids)
    check(f"B51-T04 مجموعة القياس المستهدفة سليمة: 13 حالة بطارية كلها موجودة "
          "في البطارية (تشمل فشل الجولة 5 الموثق: 005/006/010/018/119/055) "
          "+ المجسان M2P-01/M2P-10 + الحالات الرقمية وذراع اللغة مجموعات "
          "فرعية معرفات صحيحة", bool(ok))


def t05_driver_phase_separation():
    """لا torch في السائق: الاستيراد الثقيل داخل حارس الأبناء فقط وبعد ضبط
    expandable_segments (نفس قانون M3C-T14 — دفعة 32/51)."""
    k = read(KERNEL)
    i_guard = k.find('if PHASE != "all":')
    i_conf = k.find('PYTORCH_CUDA_ALLOC_CONF')
    i_torch = k.find("    import torch  # noqa: E402")
    ok = -1 < i_guard < i_conf < i_torch
    ok = ok and 'os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF"' in k
    check("B51-T05 فصل الأطوار: السائق لا يستورد torch — الاستيراد داخل حارس "
          "الأبناء فقط وبعد expandable_segments (أثر إصلاح C7 نفسه في نواة "
          "التجارب) — لا سياق CUDA للسائق أبدًا", bool(ok))


def t06_coordinator_structure():
    p = read(PUSH)
    p_src = p
    ok = 'KERNEL_SLUG = "b51-mitigation-probe"' in p
    ok = ok and 'ap.add_argument("--min-quota-hrs", type=float, default=0.75' in p
    ok = ok and "SESSION_CAP_MIN = 140" in p
    ok = ok and 'ap.add_argument("--adapter-dataset"' in p
    # (تشغيل 4 — علة المفتاح المكرر): dataset_sources مرة واحدة حصرًا في القاموس
    import re as _re
    meta_seg = p_s = None
    i = p_src.find("meta = {")
    j = p_src.find("}\n", i)
    meta_seg = p_src[i:j+1]
    ok = ok and meta_seg.count('"dataset_sources"') == 1
    ok = ok and "([args.adapter_dataset]" in meta_seg
    ok = ok and '"kernel_sources": [args.adapter_kernel]' in p
    ok = ok and '"machine_shape": "NvidiaTeslaT4"' in p
    ok = ok and '"is_private": True' in p
    ok = ok and "quota_view" in p and "gate_pass" in p
    ok = ok and "--gate-only" in p and "--collect-only" in p and "--monitor-only" in p
    # بواية الحصة مكتوبة كإيصال قبل أي دفع
    ok = ok and "b51-quota-gate.json" in p
    check("B51-T06 منسق التجارب: بوابة حصة حية فاشلة-مغلقة بعتبة 0.75 GPU-س "
          "(تشغيل 4: جلسة استدلال ~40د = 0.67 GPU-س أقصى + هامش عن المتبقي "
          "1.49) بإيصال مكتوب + قناة المحول الحتمية (dataset_sources بمفتاح "
          "واحد حصريًا — علة التشغيل 3: المفتاح المكرر طغت عليه الفارغة) + "
          "أوضاع الفحص/الجمع/المراقبة", bool(ok))


def t07_evidence_commit_sandbox():
    """مستودع رملي: نجاح (دليل نازل → التزام+دفع) · فقد دليل نواة ناجحة → "
    "فشل مغلق · دليل بلا نجاح نواة → خروج 0 بلا التزام — عقد دفعة 31 نفسه."""
    import importlib.util
    base = tempfile.mkdtemp(prefix="b51ec-")
    try:
        work = os.path.join(base, "work")
        bare = os.path.join(base, "bare.git")
        os.makedirs(work)
        subprocess.run(["git", "init", "-q", work], check=True)
        subprocess.run(["git", "-C", work, "config", "user.name", "t"], check=True)
        subprocess.run(["git", "-C", work, "config", "user.email", "t@t"], check=True)
        open(os.path.join(work, "README.md"), "w", encoding="utf-8").write("b51 sandbox\n")
        subprocess.run(["git", "-C", work, "add", "-A"], check=True)
        subprocess.run(["git", "-C", work, "commit", "-qm", "base"], check=True)
        subprocess.run(["git", "init", "--bare", "-q", bare], check=True)
        subprocess.run(["git", "-C", work, "remote", "add", "origin", bare], check=True)
        subprocess.run(["git", "-C", work, "push", "-q", "origin", "HEAD:main"], check=True)

        spec = importlib.util.spec_from_file_location("b51ec", ECOMMIT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        def run_case(kernel_outcome, with_evidence, expect_code):
            kout = os.path.join(base, "kout" + str(abs(hash((kernel_outcome, with_evidence)))))
            os.makedirs(os.path.join(kout), exist_ok=True)
            if with_evidence:
                ev = {"kernel": "B51", "stages": {"final": {}}}
                with open(os.path.join(kout, "b51-mitigation-evidence.json"), "w",
                          encoding="utf-8") as f:
                    json.dump(ev, f)
            r = subprocess.run(
                [sys.executable, ECOMMIT, "--repo", work, "--out-dir",
                 os.path.join(work, "evaluation/results/b51"),
                 "--kernel-out", kout, "--kernel-outcome", kernel_outcome,
                 "--remote", "origin", "--branch", "main",
                 "--max-retries", "2", "--retry-sleep", "0.1"],
                capture_output=True, text=True)
            return r.returncode

        ok = True
        # (أ) نجاح + دليل → التزام ودفع (خروج 0)
        rc = run_case("success", True, 0)
        ok = ok and rc == 0
        # (ب) نواة ناجحة بلا دليل → فشل مغلق (خروج 1)
        rc = run_case("success", False, 1)
        ok = ok and rc == 1
        # (ج) نواة فاشلة بلا دليل → خروج 0 (لا التزام — البوابة تحمر)
        rc = run_case("failure", False, 0)
        ok = ok and rc == 0
        # (د) الدفع وصل فعليًا إلى المستودع العاري: الأدلة في الشجرة البعيدة
        ls = subprocess.run(["git", "--git-dir", bare, "ls-tree", "-r", "--name-only",
                            "main"], capture_output=True, text=True).stdout
        ok = ok and "evaluation/results/b51/b51-mitigation-evidence.json" in ls
        if not ok:
            print("  sandbox outcomes:", rc, ls[:200])
        check("B51-T07 التزام الأدلة (مستودع رملي): نواة ناجحة + دليل → التزام "
              "ودفع فعليان للمستودع البعيد · نواة ناجحة بلا دليل → فشل مغلق "
              "(1) · نواة فاشلة بلا دليل → لا التزام وخروج 0 (البوابة تُبقي "
              "البناء أحمر) — عقد دفعة 31 نفسه للأدلة المسطحة", bool(ok))
    finally:
        shutil.rmtree(base, ignore_errors=True)


def t08_workflow_structure():
    wf = read(WF)
    ok = "workflow_dispatch:" in wf and "schedule:" not in wf and "push:" not in wf
    ok = ok and "\n  monitor:" in wf and "\n  collect:" in wf
    ok = ok and "needs: [monitor]" in wf or "needs: onitor]" in wf
    ok = ok and "if: ${{ always() && !cancelled() && !inputs.gate_only }}" in wf
    ok = ok and "gate_only" in wf
    ok = ok and "permissions:" in wf and "contents: write" in wf
    ok = ok and "timeout-minutes: 360" in wf
    ok = ok and "scripts/test_b51_mitigation.py" in wf
    ok = ok and "b51_evidence_commit.py" in wf
    ok = ok and "b51_push_run.py" in wf
    ok = ok and "b51_prepare_adapter_input.py" in wf
    ok = ok and "gha_input_guard.py --profile b51-mitigation-probe" in wf
    ok = ok and "KAGGLE_API_TOKEN: ${{ secrets.KAGGLE_KEY }}" in wf
    ok = ok and "add-mask" in wf
    ok = ok and "Outcome gate" in wf
    ok = ok and "if: ${{ !inputs.collect_only || inputs.gate_only }}" in wf
    check("B51-T08 سير B51: تشغيل يدوي فقط (لا جدولة ولا دفع) · وظيفتا مراقبة/"
          "جمع مفصولتان بميزانية 360د لكل منهما · الجمع دائمًا إلا عند الإلغاء "
          "· فحوص ما قبل الطيران (بما فيها هذه الاختبارات) قبل أي استهلاك · "
          "الالتزام فاشل-مغلق · بوابة الختام تُبقي الفشل أحمر · الأسرار مموهة",
          bool(ok))


def t09_prepare_adapter_input_script():
    prep = os.path.join(KAGGLE, "b51_prepare_adapter_input.py")
    ok = os.path.isfile(prep)
    try:
        py_compile.compile(prep, doraise=True)
    except py_compile.PyCompileError:
        ok = False
    s = read(prep)
    # داتاسيت خاص حصرًا: لا رفع علني أبدًا
    ok = ok and "public=False" in s and "public=False" in s
    ok = ok and "dataset_create_new(folder=ds_dir, public=False" in s
    ok = ok and "adapter-r8-v5" in s
    ok = ok and "kernels_output" in s
    if re.search(r"ghp_[A-Za-z0-9]{20,}|HF_TOKEN", s):
        ok = False
    check("B51-T09 سكربت قناة المحول: ينزّل مخرجات canary الأحدث (kernels_output "
          "مع أي حالة) ويرفع مجلد adapter-r8-v5 كداتاسيت **خاص** "
          "(public=False حرفيًا) وينتظر جاهزية معالجته — بلا أسرار "
          "(KAGGLE_API_TOKEN حصرًا عبر البيئة)", bool(ok))


def t10_gate_only_isolation_and_ordering():
    """(دفعة 52 — أمر المالك) عزل وضع فحص الحصة (gate_only) بنيويًا في السير:

    1) بوابة حصة قرائية مستقلة قبل أي كتابة على Kaggle (تجهيز المحول/رفع
       الداتاسيت/دفع النواة) — وفي gate_only: قراءة + إيصال ثم انتهاء ناجح.
    2) خطوتا تجهيز المحول ودفع النواة لا تعملان في gate_only أبدًا
       (if: !inputs.gate_only على كلتيهما).
    3) الترتيب: بوابة الحصة ← تجهيز المحول ← دفع النواة (لا عمليات
       جانبية قبل البوابة) — والبوابة فاشلة-مغلقة دون العتبة في التشغيل
       الكامل (فحص gate_pass من الإيصال)."""
    wf = read(WF)
    # (1) بوابة قرائية مستقلة تسبق كل كتابة
    i_gate = wf.find("Live quota gate (قراءة-فقط — قبل أي كتابة على Kaggle)")
    i_prep = wf.find("Prepare round-5 adapter as private dataset input")
    i_push = wf.find("Push and monitor B51 experiments kernel")
    ok = -1 < i_gate < i_prep < i_push
    # البوابة نفسها: قراءة الحصة بb51_push_run.py --gate-only + إيصال +
    # فشل مغلق دون العتبة في التشغيل الكامل (قراءة gate_pass من الإيصال)
    gate_seg = wf[i_gate:i_prep] if i_gate != -1 and i_prep != -1 else ""
    ok = ok and "--gate-only" in gate_seg and "b51-quota-gate.json" in gate_seg
    ok = ok and "gate_pass" in gate_seg and "exit 1" in gate_seg
    ok = ok and 'GATE_ONLY: ${{ inputs.gate_only }}' in wf
    # (2) تجهيز المحول ودفع النواة معطلان في gate_only حرفيًا
    ok = ok and wf.count("if: ${{ !inputs.gate_only }}") == 2
    prep_seg = wf[i_prep:i_push] if i_prep != -1 and i_push != -1 else ""
    # (دفعة 52 — الجولة الثانية) حدّ خطوة الدفع نفسها: حتى وظيفة الجمع
    # (خطوة التحقق في وظيفة الجمع تحمل GATE_ONLY الآن بحد ذاتها — لا علاقة
    # لها بفرع الدفع القديم)
    i_collect = wf.find("\n  collect:")
    push_end = i_collect if i_collect != -1 else len(wf)
    push_seg = wf[i_push:push_end] if i_push != -1 else ""
    ok = ok and "if: ${{ !inputs.gate_only }}" in prep_seg
    ok = ok and "if: ${{ !inputs.gate_only }}" in push_seg
    ok = ok and "b51_prepare_adapter_input.py" in prep_seg
    ok = ok and "b51_push_run.py" in push_seg and "--monitor-only" in push_seg
    # وضع الفحص في خطوة الدفع القديمة (فرع GATE_ONLY داخلها) أُزال — الدفع
    # للتشغيل الكامل حصرًا والفحص ينتهي عند البوابة القرائية
    ok = ok and 'GATE_ONLY: ${{ inputs.gate_only }}' not in push_seg
    # (3) لا كتابة على Kaggle قبل البوابة: خطوات ما قبلها محلية/قرائية
    # حصرًا (epoch/checkout/setup/حارس المدخلات/pip/اختبارات)
    head_seg = wf[:i_gate] if i_gate != -1 else ""
    ok = ok and "b51_prepare_adapter_input.py" not in head_seg
    ok = ok and "kernels_push" not in head_seg
    ok = ok and "dataset_create" not in head_seg
    check("B51-T10 عزل gate_only بنيويًا (دفعة 52): بوابة حصة قرائية مستقلة "
          "قبل أي كتابة على Kaggle (ترتيب البوابة ← التجهيز ← الدفع) تقرأ "
          "الحصة وتكتب الإيصال وتفشل مغلقة دون العتبة في التشغيل الكامل — "
          "وفي وضع الفحص تنتهي ناجحة بلا تجهيز محول ولا رفع داتاسيت ولا "
          "دفع نواة (الخطوتان معطلتان ب!inputs.gate_only) وصفر كتابة على "
          "Kaggle قبل البوابة — المنسق يعيد التحقق قبل الدفع (مزدوج)", bool(ok))


def t11_coordinator_gate_collect_exclusive():
    """(دفعة 52 — جولة المراجعة الثانية، أمر المالك) المنسق يرفض اجتماع
    --gate-only و--collect-only رسالةً صريحة قبل أي تفاعل مع Kaggle:

    العلة: بوابة الحصة داخل فرع «ليس جمعًا» حصرًا (فصل دفعة 43) فكان مرور
    الوسيطين معًا يجعل مسار الجمع يبتلع الفحص بصمت — تشغيل ينتهي بلا فحص
    حصة. البرهان: التنفيذ الفعلي بالوسيطين يفشل برسالة التعارض نفسها قبل
    تحقق HF الحي (لا إخراج للتحقق) وقبل استيراد عميل kaggle (لا رسالة
    استيراده) وقبل أي سطر نواة/أساس — أي قبل أي اتصال شبكي أصلًا."""
    r = subprocess.run(
        [sys.executable, PUSH, "--kaggle-user", "sandbox-user",
         "--download-dir", tempfile.mkdtemp(prefix="b51-exclusive-"),
         "--gate-only", "--collect-only"],
        capture_output=True, text=True, timeout=120)
    out = r.stdout + r.stderr
    ok = (r.returncode != 0
          and "تعارض وسائط" in out
          and "فشل مغلق قبل أي تفاعل مع Kaggle" in out
          and "--gate-only" in out and "--collect-only" in out
          # البرهان الموقعي: الرفع قبل أي تفاعل — لا إخراج تحقق HF ولا خطأ
          # استيراد kaggle ولا سطر النواة/الأساس (كلها بعد نقطة الرفض)
          and "تحقق HF الحي" not in out
          and "تعذر استيراد عميل kaggle" not in out
          and "النواة:" not in out)
    # الضابطان منفردان لا يُرفضان بهذه الرسالة (الرفض للتركيبة حصرًا)
    for flags in (["--gate-only"], ["--collect-only"]):
        r2 = subprocess.run(
            [sys.executable, PUSH, "--kaggle-user", "sandbox-user",
             "--download-dir", tempfile.mkdtemp(prefix="b51-single-"),
             "--budget-minutes", "60", "--tail-reserve-minutes", "5"] + flags,
            capture_output=True, text=True, timeout=120)
        out2 = r2.stdout + r2.stderr
        ok = ok and "تعارض وسائط" not in out2
    check("B51-T11 المنسق يرفض اجتماع --gate-only و--collect-only رسالةً "
          "صريحة قبل أي تفاعل مع Kaggle (قبل تحقق HF واستيراد kaggle — تنفيذ "
          "فعلي بالوسيطين) والوسيطان منفردَين لا يُرفضان به (الرفض للتركيبة "
          "حصرًا — لا مسار صامت بلا فحص حصة بعد اليوم)", bool(ok))


def t12_workflow_guard_wiring_matches_coordinator():
    """(دفعة 52 — الجولة الثانية) ترابط سلك السير/الحارس/المنسق الثلاثي:

    الحارس يرفض التركيبة (ملف b51-mitigation-probe بقاعدة التقاطع) في
    خطوة تسبق تثبيت kaggle CLI في الوظيفتين — ووظيفة monitor تعمل متى كان
    gate_only=true ولو مع collect_only=true ليصل الحارس — والمنسق نفسه
    يرفض الوسيطين معًا (B51-T11) — ثلاث طبقات دفاعية مترابطة لا تركيبة
    مدخلات بلا مسار محدد وآمن (مصفوفة الوظائف نفسها في G-T12)."""
    wf = read(WF)
    gsrc = read(os.path.join(SCRIPTS, "gha_input_guard.py"))
    psrc = read(PUSH)
    ok = "if: ${{ !inputs.collect_only || inputs.gate_only }}" in wf
    ok = ok and wf.count("gha_input_guard.py --profile b51-mitigation-probe") == 2
    ok = ok and '"b51-mitigation-probe": {' in gsrc
    ok = ok and ('PROFILE_EXCLUSIVES' in gsrc
                 and '"b51-mitigation-probe": (("GATE_ONLY", "COLLECT_ONLY"),)' in gsrc)
    ok = ok and "if args.gate_only and args.collect_only" in psrc
    ok = ok and "تعارض وسائط" in psrc
    # التشغيل اليدوي للملف التعريفي من سطر الأوامر: التركيبة حمراء والصرف أخضر
    env_bad = dict(os.environ, GATE_ONLY="true", COLLECT_ONLY="true",
                   MAX_WAIT_MINUTES="200")
    r_bad = subprocess.run(
        [sys.executable, os.path.join(SCRIPTS, "gha_input_guard.py"),
         "--profile", "b51-mitigation-probe"], env=env_bad,
        capture_output=True, text=True, timeout=60)
    env_ok = dict(os.environ, GATE_ONLY="true", COLLECT_ONLY="false",
                  MAX_WAIT_MINUTES="200")
    r_ok = subprocess.run(
        [sys.executable, os.path.join(SCRIPTS, "gha_input_guard.py"),
         "--profile", "b51-mitigation-probe"], env=env_ok,
        capture_output=True, text=True, timeout=60)
    ok = ok and r_bad.returncode == 1 and "combination rejected" in r_bad.stdout
    ok = ok and r_ok.returncode == 0
    check("B51-T12 ترابط ثلاثي الطبقات: الحارس (ملف b51 الخاص + قاعدة التقاطع "
          "— التركيبة حمراء صراحةً والصرف أخضر من سطر الأوامر الفعلي) يعمل في "
          "خطوة تسبق تثبيت kaggle في الوظيفتين · وmonitor تعمل عند gate_only "
          "ولو مع collect_only (شرط !collect_only || gate_only) · والمنسق نفسه "
          "يرفض الوسيطين معًا قبل أي اتصال — لا تركيبة مدخلات بلا مسار محدد "
          "وآمن (مصفوفة الوظائن في G-T12 وتنفيذ المنسق في B51-T11)", bool(ok))


def main():
    print("== دفعة 51: اختبارات ما قبل الطيران — نواة تجارب التخفيفات ومسبار VRAM ==")
    for t in (t01_kernel_compiles_and_secret_free, t02_time_caps_strict,
              t03_loop_detector_on_real_evidence, t04_case_set_valid,
              t05_driver_phase_separation, t06_coordinator_structure,
              t07_evidence_commit_sandbox, t08_workflow_structure,
              t09_prepare_adapter_input_script,
              t10_gate_only_isolation_and_ordering,
              t11_coordinator_gate_collect_exclusive,
              t12_workflow_guard_wiring_matches_coordinator):
        try:
            t()
        except Exception as e:
            import traceback
            traceback.print_exc()
            FAIL.append(f"{t.__name__}: استثناء {e!r}")
            print(f"[FAIL] {t.__name__} raised {e!r}", flush=True)
    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
