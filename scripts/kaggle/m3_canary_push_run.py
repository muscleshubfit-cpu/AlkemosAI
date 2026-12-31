#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# m3_canary_push_run.py — منسّق دفع/مراقبة/جمع نواة تجربة الاستطاعة (Canary)
# =============================================================================
# (دفعة 25) يشتغل داخل GitHub Actions (سير m3-canary-jais32b.yml) — بلا أي أسرار
# في الكود (R-35): الاعتماد الوحيد متغير البيئة KAGGLE_API_TOKEN (قيمة سر
# KAGGLE_KEY في المستودع) الذي يستخدمه عميل kaggle الرسمي حصرًا.
#
# القنوات الثلاث (نفس نمط m2_kaggle_push_run.py الدائم):
#   1) تحقق حي من ترخيص الأساس (inception42/Jais-3-32B — apache-2.0) قبل أي دفع
#      (ADR-0011/ADR-0022 — فشل مغلق).
#   2) دفع نواة Canary (scripts/kaggle/m3_canary_jais32b.py) كنواة خاصة على جلسة
#      GPU T4×2 (machine_shape NvidiaTeslaT4 · الإنترنت مفعّل) ومراقبتها حتى
#      الاكتمال/الخطأ/سقف الانتظار.
#   3) تنزيل مخرجات النواة (دليل canary-out: دليل المعايير + المحول + القياسان
#      قبل/بعد + سجل التدريب) إلى مجلد محلي ليلتزمها السير (التزام + رفع HF
#      للمحول إلى مستودع الأوزان).
#
# (مراجعة ميزانية الوقت 2026-12-06 — دفعة 32) الموعد النهائي للانتظار صار
#   **مُرتكزًا ببدء الوظيفة** لا ببدء المراقبة: deadline = min(سقف الإعداد
#   من بدء المراقبة، بدء الوظيفة + (ميزانية 360د − احتياطي الذيل)) — حد
#   تنفيذ المهمة على مشغلات GitHub المستضافة 6س من بدء الوظيفة (توثيق
#   GitHub: «Each job in a workflow can run for up to 6 hours of execution
#   time. If a job reaches this limit, the job is terminated and fails»)
#   والإعداد/التثبيت/الاختبارات القبلية تُقتطع منه — فالارتكاز وحده يضمن
#   بقاء احتياطي الذيل (تنزيل + رفع HF + التزام + أرتيفاكت) مهما طالت
#   المقدمات. ووضع --monitor-only (وظيفة المراقبة في السير) لا ينزّل ولا
#   يكتب دليلًا: الجمع في وظيفة collect المستقلة بميزانية 360د كاملة جديدة
#   (فصل الجمع عن الانتظار — أولوية المالك) — مخرجات النواة تظل على
#   خوادم Kaggle لالتقاطها من أي تشغيل لاحق.
#
# (دفعة 42 — أمر المالك في مراجعة الجاهزية) بوابة الحصة الحية فاشلة-مغلق قبل
#   أي دفع لجلسة تدريب: تُقرأ حصة Kaggle فعليًا (kaggle quota_view) لحظة
#   الإطلاق — غياب الإيصال أو فشل قراءته = خروج أحمر بلا دفع (لا نجاح زائف)،
#   والمتبقي المحسوب (المجموع − المستخدم − المحجوز) دون الحد الأدنى لوحدة
#   العمل المفيدة لجلسة التدريب (ميزانية الجلسة 510د = 8.5 GPU-س + هامش 0.25)
#   = خروج أحمر بإيصال مكتوب بلا دفع — والمسؤولية النمط نفسه المعتمد في
#   منسق T3 (بوابة وحدة العمل المفيدة — دفعة 41).
#
# (دفعة 43 — إصلاح خلل المراجعة المستقلة قبل إطلاق الجولة 3) وضع الجمع
#   (collect_only) يتجاوز قراءة الحصة وبوابتها بالكامل: كان استدعاء
#   quota_view يحدث قبل تفرع collect_only فتعذر قراءة الحصة يوقف الجمع رغم
#   أن الجمع لا يستهلك GPU — الآن صفر استدعاءات حصة في مسار الجمع قبل
#   المراقبة فيجمع مخرجات نواة قائمة حتى عند تعذر واجهة الحصة، وقراءة
#   الحصة بعد الجمع تبقى للسجل فقط (تعذرها تحذير لا فشلًا)، وبوابة الدفع
#   التدريبي الحية الفاشلة-مغلقة باقية كما هي بلا خفض معيار (M3C-T28).
#
# الاستخدام (داخل السير):
#   KAGGLE_API_TOKEN=... python3 scripts/kaggle/m3_canary_push_run.py \
#     --kaggle-user alkemosai --download-dir /tmp/kernel-out \
#     [--collect-only] [--monitor-only] [--max-wait-minutes 330] \
#     [--job-started-epoch <epoch>] [--budget-minutes 360] \
#     [--tail-reserve-minutes 30] [--min-quota-hrs 8.75] [--gate-only]
# =============================================================================

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
KERNEL_SCRIPT = os.path.join(HERE, "m3_canary_jais32b.py")
MODEL_REPO = "inception42/Jais-3-32B"          # الأساس الموصى به (ADR-0024)
ALLOWED_LICENSES = ("apache-2.0", "mit")         # ADR-0011
KERNEL_SLUG = "m3-canary-jais32b"
TERMINAL_OK = {"COMPLETE"}
TERMINAL_FAIL = {"ERROR", "CANCEL_REQUESTED", "CANCEL_ACKNOWLEDGED"}


def sh(cmd, **kw):
    print(f"$ {' '.join(cmd)}", flush=True)
    return subprocess.run(cmd, check=False, **kw)


def hf_verify(repo_path, retries=5, pause=15):
    """تحقق حي قراءة-فقط قبل الدفع (فاشل-مغلق) مع إعادة محاولة عند 429/5xx."""
    out = {"repo": repo_path}
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(
                f"https://huggingface.co/api/models/{repo_path}", method="GET")
            req.add_header("User-Agent", "AlkemosAI-M3-canary")
            with urllib.request.urlopen(req, timeout=60) as r:
                meta = json.loads(r.read().decode())
            tags = [t[len("license:"):] for t in meta.get("tags", [])
                    if t.startswith("license:")]
            out.update({
                "license_tags": tags, "gated": bool(meta.get("gated", False)),
                "license_ok": any(t.lower() in ALLOWED_LICENSES for t in tags),
                "revision": meta.get("sha"), "attempts": attempt,
            })
            return out
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503) and attempt < retries:
                time.sleep(pause * attempt)
                continue
            break
        except Exception as e:  # noqa: BLE001
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(pause)
    out["license_ok"] = False
    out["error"] = last_err
    return out


def _quota_hrs(qobj):
    if qobj is None or qobj.total_time_allowed is None:
        return None
    return {
        "used_hrs": round(qobj.time_used.total_seconds() / 3600, 2) if qobj.time_used else 0.0,
        "reserved_hrs": round(qobj.time_reserved.total_seconds() / 3600, 2) if qobj.time_reserved else 0.0,
        "total_hrs": round(qobj.total_time_allowed.total_seconds() / 3600, 2),
    }


def build_arg_parser():
    """معاملات المنسّق في دالة مستقلة لفحص الافتراضيات سلوكيًا دون شبكة."""
    ap = argparse.ArgumentParser(description="دفع/مراقبة/جمع نواة Canary لJais-3-32B")
    ap.add_argument("--kaggle-user", required=True, help="اسم مستخدم Kaggle (مالك النواة)")
    ap.add_argument("--download-dir", required=True, help="مجلد تنزيل مخرجات النواة")
    ap.add_argument("--collect-only", action="store_true",
                    help="بلا دفع — مراقبة آخر نسخة قائمة وجمع مخرجاتها")
    ap.add_argument("--max-wait-minutes", type=int, default=330,
                    help="سقف الانتظار من بدء المراقبة (دقيقة — افتراضي 330؛ "
                         "الموعد النهائي الفعلي min(هذا، الحد المُرتكز ببدء "
                         "الوظيفة))")
    ap.add_argument("--poll-seconds", type=int, default=60)
    ap.add_argument("--monitor-only", action="store_true",
                    help="(مراجعة دفعة 32) راقب حتى الحالة النهائية/السقف "
                         "بلا تنزيل ولا كتابة دليل — الجمع في وظيفة مستقلة "
                         "(فصل الجمع عن الانتظار)")
    ap.add_argument("--job-started-epoch", type=int, default=None,
                    help="لحظة بدء الوظيفة (epoch ثوانٍ — من خطوة تسجيلها في "
                         "السير؛ غيابها = الآن: توافق خلفي للاستخدام اليدوي)")
    ap.add_argument("--budget-minutes", type=int, default=360,
                    help="ميزانية تنفيذ الوظيفة على المشغل (حد المنصة 6س=360د "
                         "من بدء الوظيفة — توثيق GitHub)")
    ap.add_argument("--tail-reserve-minutes", type=int, default=30,
                    help="دقائق محجوزة حصرًا لذيل الجمع بعد الانتظار (تنزيل "
                         "المخرجات + رفع HF + التزام الأدلة + الأرتيفاكت)")
    ap.add_argument("--resume-kernel", default=None,
                    help="(دفعة 32) مرجع نواة سابقة (user/slug) تُربط مخرجاتها "
                         "كمصدر إدخال للنواة الجديدة — استئناف التدريب من نقطة "
                         "تحققها عبر الجلسات (بلا أسرار: مستودع الأوزان خاص "
                         "فربط مخرجات النواة القناة العامة)")
    ap.add_argument("--min-quota-hrs", type=float, default=8.75,
                    help="(دفعة 42) الحد الأدنى للمتبقي من حصة GPU بالساعات قبل "
                         "دفع جلسة تدريب (افتراضي 8.75 = ميزانية الجلسة 510د/60 "
                         "+ هامش 0.25) — البوابة فاشلة-مغلقة: دونها خروج أحمر "
                         "بإيصال مكتوب بلا دفع")
    ap.add_argument("--gate-only", action="store_true",
                    help="(دفعة 42) قراءة الحصة الحية وكتابة الإيصال فقط — بلا "
                         "دفع (فحص الاستطاعة قبل الإطلاق الفعلي)")
    return ap


def build_kernel_metadata(args, kernel_ref):
    """ميتاداتا الدفع في دالة صرفة: T4×2 حصرًا وبلا resume افتراضي."""
    return {
        "id": kernel_ref,
        "title": KERNEL_SLUG,
        "code_file": "kernel.py",
        "language": "python",
        "kernel_type": "script",
        "is_private": True,
        "enable_gpu": True,           # GPU T4×2 (سحبت P100 — 2026-09-15)
        "enable_tpu": False,
        "enable_internet": True,      # استنساخ المستودع + تنزيل الأوزان (عام)
        "machine_shape": "NvidiaTeslaT4",
        # استئناف اختياري صريح فقط؛ النواة تكتشف نقطة التحقق في /kaggle/input.
        "kernel_sources": [args.resume_kernel] if args.resume_kernel else [],
        "dataset_sources": [], "competition_sources": [],
        "model_sources": [],
    }


def main():
    args = build_arg_parser().parse_args()

    kernel_ref = f"{args.kaggle_user}/{KERNEL_SLUG}"
    print(f"النواة: {kernel_ref} · الأساس: {MODEL_REPO}")

    # 0) تحقق صلب من مقاييس ميزانية المهلة قبل أي دفع/مراقبة (فاشل-مغلق):
    # احتياطي الذيل موجب وأصغر من الميزانية — إعداد فاسد يُرفض لا يُسكَت عنه
    sys.path.insert(0, HERE)
    import m3_canary_lib as mlib
    try:
        mlib.validate_time_budget(args.budget_minutes, args.tail_reserve_minutes)
    except ValueError as e:
        raise SystemExit(f"إعداد ميزانية المهلة فاسد (فشل مغلق): {e} — "
                         f"budget={args.budget_minutes}د · "
                         f"tail_reserve={args.tail_reserve_minutes}د")

    # 1) تحقق حي من ترخيص الأساس قبل أي استهلاك (فاشل-مغلق)
    v = hf_verify(MODEL_REPO)
    print("تحقق HF الحي:", json.dumps(v, ensure_ascii=False))
    if not v.get("license_ok"):
        raise SystemExit(f"فشل تحقق الترخيص الحي لـ{MODEL_REPO} — "
                         f"المسموح {ALLOWED_LICENSES} حصرًا (ADR-0011/ADR-0022)")

    # 2) عميل Kaggle (KAGGLE_API_TOKEN — لا يطبع أي سر)
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except Exception as e:  # noqa: BLE001
        raise SystemExit(f"تعذر استيراد عميل kaggle (هل ثُبت؟): {e}")
    api = KaggleApi()
    api.authenticate()

    # (دفعة 42) بوابة وحدة العمل المفيدة لجلسة التدريب — فاشلة-مغلق قبل أي دفع.
    # (دفعة 43 — إصلاح خلل المراجعة المستقلة قبل إطلاق الجولة 3) وضع الجمع
    # (collect_only) يتجاوز قراءة الحصة وبوابتها بالكامل: كان استدعاء
    # api.quota_view() يحدث قبل التفرع فتعذّر قراءة الحصة يوقف الجمع رغم أن
    # جمع مخرجات نواة قائمة لا يستهلك GPU ولا يحتاج واجهة الحصة أصلًا (فصل
    # الجمع عن بوابة الاستهلاك — نفس قانون منسق T3 دفعة 41). الآن: صفر
    # استدعاءات حصة في مسار الجمع قبل المراقبة (قراءة الحصة بعد الجمع تبقى
    # للسجل فقط وتعذّرها تحذير لا فشلًا)، وأي دفع تدريبي جديد يبقى خلف
    # البوابة الحية الفاشلة-مغلقة كما هو: قراءة فعلية لحظة الإطلاق + عتبة
    # وحدة العمل المفيدة + إيصال وخروج أحمر بلا دفع (لا خفض معيار).
    quota_before = None
    if args.collect_only:
        print("وضع الجمع (collect_only): بوابة الحصة متخطاة بنيويًا — جمع نتائج "
              "تشغيل قائم بلا استهلاك حصة وبلا قراءة حصة قبل الجمع")
        os.makedirs(args.download_dir, exist_ok=True)
    else:
        try:
            q = api.quota_view()
            quota_before = {"gpu": _quota_hrs(q.gpu_quota), "tpu": _quota_hrs(q.tpu_quota),
                            "refresh": str(q.quota_refresh_time)}
            print("حصة GPU قبل التشغيل:", json.dumps(quota_before["gpu"], ensure_ascii=False),
                  "· التجديد:", quota_before["refresh"])
        except Exception as e:  # noqa: BLE001
            raise SystemExit(
                f"بوابة الحصة الحية (دفعة 42 — فشل مغلق): تعذر قراءة حصة Kaggle قبل "
                f"الدفع ({e}) — لا دفع جلسة تدريب بلا إيصال حصة فعلي. أعد المحاولة "
                "أو شغّل فحص البنية (infra-connectivity-check) أولًا.")
        gpu = quota_before["gpu"]
        remaining = round(gpu["total_hrs"] - gpu["used_hrs"] - gpu["reserved_hrs"], 2)
        gate = {
            "law": ("دفعة 42 — بوابة الحصة الحية فاشلة-مغلق قبل أي دفع لجلسة تدريب: "
                    "الحصة تُقرأ فعليًا لحظة الإطلاق والمتبقي المحسوب يجب أن يستوعب "
                    "ميزانية الجلسة كاملة (TIME_BUDGET_MIN=510د = 8.5 GPU-س + هامش "
                    "0.25) — دونها خروج أحمر بإيصال بلا دفع؛ صفر تجاوز للحافة"),
            "min_useful_hrs": args.min_quota_hrs,
            "used_hrs": gpu["used_hrs"], "reserved_hrs": gpu["reserved_hrs"],
            "total_hrs": gpu["total_hrs"], "remaining_hrs": remaining,
            "refresh": quota_before["refresh"],
            "gate_pass": bool(remaining >= args.min_quota_hrs),
            "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        os.makedirs(args.download_dir, exist_ok=True)
        with open(os.path.join(args.download_dir, "train-quota-gate.json"), "w",
                  encoding="utf-8") as f:
            json.dump(gate, f, ensure_ascii=False, indent=1)
        print("بوابة الحصة:", json.dumps({k: gate[k] for k in
              ("min_useful_hrs", "remaining_hrs", "gate_pass", "refresh")},
              ensure_ascii=False))
        if args.gate_only:
            print("وضع الفحص فقط (--gate-only): لا دفع — الإيصال مكتوب")
            return 0
        if not gate["gate_pass"]:
            raise SystemExit(
                f"بوابة الحصة الحية (دفعة 42): المتبقي {remaining} GPU-س دون وحدة "
                f"العمل المفيدة لجلسة التدريب ({args.min_quota_hrs}) — لا دفع الآن "
                f"(إيصال مكتوب في train-quota-gate.json). الاستئناف بعد التجديد أو "
                "بأمر المالك.")

    os.makedirs(args.download_dir, exist_ok=True)

    if not args.collect_only:
        # 3) بناء مجلد النواة (ميتاداتا + مصدر النواة كما هو) ثم الدفع
        kdir = os.path.join(args.download_dir, "_kernel")
        os.makedirs(kdir, exist_ok=True)
        with open(KERNEL_SCRIPT, encoding="utf-8") as f:
            source = f.read()
        with open(os.path.join(kdir, "kernel.py"), "w", encoding="utf-8") as f:
            f.write(source)
        meta = build_kernel_metadata(args, kernel_ref)
        with open(os.path.join(kdir, "kernel-metadata.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
        print("ميتاداتا النواة:", json.dumps(meta, ensure_ascii=False))
        resp = api.kernels_push(kdir)
        if resp is None or getattr(resp, "error", None):
            raise SystemExit(f"فشل دفع النواة: {getattr(resp, 'error', 'لا استجابة')}")
        print(f"دُفعت النواة — النسخة {resp.version_number} · {resp.url}")

    # 4) المراقبة حتى حالة نهائية أو سقف الوقت
    # (مراجعة ميزانية الوقت 2026-12-06 — دفعة 32: الموعد النهائي مُرتكز ببدء
    #  الوظيفة لا ببدء المراقبة: min(سقف الإعداد، بدء الوظيفة + الميزانية −
    #  احتياطي الذيل) — حد المنصة 360د يُحتسب من بدء الوظيفة شاملًا الإعداد
    #  والتثبيت والاختبارات القبلية، فالارتكاز وحده يضمن بقاء احتياطي الذيل
    #  مهما طالت المقدمات؛ والقيمة تُطبع في السجل الخام كدليل تدقيق.)
    job_started = args.job_started_epoch if args.job_started_epoch is not None else int(time.time())
    now0 = int(time.time())
    deadline = mlib.monitor_deadline(job_started, now0, args.max_wait_minutes,
                                     args.budget_minutes, args.tail_reserve_minutes)
    tail_sec = mlib.tail_remaining_seconds(job_started, deadline, args.budget_minutes)
    print(f"ميزانية الانتظار: بدء الوظيفة={job_started} · الآن={now0} · "
          f"سقف الإعداد={args.max_wait_minutes}د · ميزانية الوظيفة={args.budget_minutes}د · "
          f"احتياطي الذيل={args.tail_reserve_minutes}د · الموعد النهائي={int(deadline)} · "
          f"المتبقي للذيل بعد الموعد={tail_sec}ث"
          + (" · تنبيه: بدء الوظيفة غير معروف — الحد المُرتكز معطّل (توافق خلفي)"
             if args.job_started_epoch is None else ""))
    status, failure = None, ""
    while True:
        r = api.kernels_status(kernel_ref)
        status = r.status.name if hasattr(r.status, "name") else str(r.status)
        failure = r.failure_message or ""
        print(f"[{time.strftime('%H:%M:%S')}] حالة النواة: {status}"
              + (f" — {failure}" if failure else ""), flush=True)
        if status in TERMINAL_OK or status in TERMINAL_FAIL:
            break
        if time.time() >= deadline:
            # (مراجعة ميزانية الوقت) >= لا > : عند استهلاك الميزانية قبل المراقبة
            # يُخرج من الاستطلاع الأول نفسه بلا نوم إضافي — لا دورة انتظار زائدة
            # تأكل من احتياطي الذيل (سلوك مضمون يُختبر حدوديًا في M3C-T22 حالة-د).
            print(f"::warning::انتهى سقف الانتظار ({args.max_wait_minutes} دقيقة أو الحد "
                  f"المُرتكز ببدء الوظيفة {args.budget_minutes - args.tail_reserve_minutes} دقيقة) "
                  f"والنواة {status} — النواة تكمل على Kaggle؛ الجمع في وظيفة collect "
                  "المستقلة أو أعِد التشغيل بcollect-only")
            raise SystemExit(2)
        time.sleep(args.poll_seconds)

    # 4-ب) (مراجعة دفعة 32) وضع المراقبة-فقط: لا تنزيل ولا دليل — وظيفة
    # الجمع المستقلة (بميزانية 360د كاملة جديدة) تجمع مخرجات النواة من
    # Kaggle (تبقى مرفقة بالنسخة عند أي حالة نهائية COMPLETE/ERROR).
    if args.monitor_only:
        print(f"المراقبة فقط: الحالة النهائية {status}"
              + (f" — {failure}" if failure else "")
              + " — لا تنزيل هنا؛ وظيفة الجمع المستقلة تنزّل المخرجات وترفع وتلتزم")
        if status in TERMINAL_FAIL:
            raise SystemExit(1)
        raise SystemExit(0)

    # 5) جلب المخرجات (حتى عند الخطأ — الأدلة الجزئية أدلة) والحصة بعدها
    files, _ = api.kernels_output(kernel_ref, path=args.download_dir, force=True)
    print("ملفات المخرجات المنزّلة:", files)
    try:
        q = api.quota_view()
        quota_after = {"gpu": _quota_hrs(q.gpu_quota), "tpu": _quota_hrs(q.tpu_quota),
                       "refresh": str(q.quota_refresh_time)}
        print("حصة GPU بعد التشغيل:", json.dumps(quota_after["gpu"], ensure_ascii=False))
    except Exception as e:  # noqa: BLE001
        quota_after = None
        print(f"تحذير: تعذر قراءة الحصة بعد التشغيل ({e})")

    evidence = {
        "kernel_ref": kernel_ref,
        "kernel_url": f"https://www.kaggle.com/code/{kernel_ref}",
        "model_repo": MODEL_REPO, "hf_verify": v,
        "status": status, "failure_message": failure or None,
        "quota_before": quota_before, "quota_after": quota_after,
        "collect_only": args.collect_only,
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(os.path.join(args.download_dir, "kaggle-run-evidence.json"), "w",
              encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)

    if status in TERMINAL_FAIL:
        print(f"::error::النواة انتهت بحالة {status} — {failure}")
        raise SystemExit(1)
    print(f"اكتملت النواة ({status}) — المخرجات في {args.download_dir}")


if __name__ == "__main__":
    main()
