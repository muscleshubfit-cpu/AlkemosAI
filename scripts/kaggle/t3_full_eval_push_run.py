#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# t3_full_eval_push_run.py — منسّق دفع/مراقبة/جمع نواة T3 + بوابة الحصة الحية
# =============================================================================
# (دفعة 40 — أمر المالك: «افحص حصة Kaggle المجانية المتاحة فعليًا… واحسب تكلفة T3
# قبل تشغيله») — يعمل داخل GitHub Actions (سير t3-full-eval-jais32b.yml)
# بلا أي أسرار في الكود (R-35): الاعتماد الوحيد متغير البيئة KAGGLE_API_TOKEN
# (قيمة سر KAGGLE_KEY) الذي يستخدمه عميل kaggle الرسمي حصرًا.
#
# (دفعة 41 — أمر المالك النافذ على بوابة دفعة 40): «افحص بوابة الحصة والاستئناف
# وصحّح أي عائق يمنع استغلال الرصيد المتاح. اقرأ حصة Kaggle الفعلية لحظة
# الإطلاق، ولا تشترط توفر رصيد يكفي تقييم T3 كاملًا. أطلق التقييم الفعلي فورًا
# بالقدر الذي تسمح به الحصة. احفظ النتائج الجزئية وبصماتها وحالة التقدم
# باستمرار مع دعم الاستئناف. افصل جمع نتائج التشغيلات القائمة عن بوابة استهلاك
# GPU؛ نفّذ الجمع والتنزيل حتى لو لم تبقَّ حصة جديدة. لا تبدأ تشغيلًا لا تكفي
# الحصة لوحدة عمل مفيدة وآمنة. راقب الاستهلاك وتوقف بأمان قبل تجاوز الحصة».
#
# البوابة الجديدة (قلب الإصلاح): قبل أي دفع تُقرأ الحصة الفعلية الحية
# (kaggle quota_view — فاشل-مغلق بلا إيصال) ثم تُبنى خطة التشغيل من نموذج
# التكلفة المقيس نفسه (scripts/t3_quota_cost.py — min_useful_hrs/plan_run):
#   - الحد الأدنى = وحدة عمل مفيدة وآمنة (تنزيل/تحميل المقيس + ≥5 حالات بالوتيرة
#     التحفظية + ذيل النواة) — دون ذلك: إيصال مكتوب وخروج 3 ولا دفع.
#   - عند السماح: ميزانية التشغيل (budget_hrs) تُحقن في النواة (علامة
#     GPU_BUDGET_H الوحيدة) فتتوقف النواة بلطف قبل حافة الحصة — التشغيل الجزئي
#     المفيد مسموح، والذراع الأساسية أولًا (يُحجز للذراع العلاجية كلفة اكتمالها
#     إن أمكن) ثم العلاجية بالمتبقي.
#   - جمع المخرجات (collect-only) منفصل بنيويًا عن بوابة الاستهلاك: يُنفذ دائمًا
#     ولو لم تبقَ حصة — فلا تضيع نتائج تشغيل قائم خلف البوابة.
#
# الأطوار:
#   --gate-only     : قراءة الحصة الحية + خطة التشغيل وحدها (بلا دفع) — إيصال مكتوب.
#   (افتراضي)       : تحقق ترخيص + بوابة حصة + دفع النواة ومراقبتها (بلا جمع).
#   --monitor-only  : راقب حتى الحالة النهائية/السقف بلا تنزيل ولا دليل (فصل
#                     الجمع عن الانتظار — نفس بنية m3-canary-jais32b.yml).
#   --collect-only : مراقبة آخر نسخة قائمة وجمع مخرجاتها (بلا دفع جديد — وبلا
#                     بوابة حصة: الجمع لا يستهلك GPU) — تُستخدم بعد سقف انتظار
#                     وظيفة المراقبة أو عند نفاد الحصة.
#
# ربط المحول العلاجي: ذراع adapter تُربط مخرجات نواة m3-canary-jais32b كمدخل
# (kernel_sources — القناة العامة الموثقة بدفعة 32: «لا تنزيل من مستودع الأوزان
# الخاص بلا توكن») والنواة تتحقق من بصمة المحول sha256 فاشلة-مغلقًا.
#
# الاستخدام (داخل السير):
#   KAGGLE_API_TOKEN=... python3 scripts/kaggle/t3_full_eval_push_run.py \
#     --kaggle-user alkemosai --arm base --download-dir /tmp/kernel-out \
#     [--min-quota-hrs 1.45] [--gate-only] [--monitor-only] [--collect-only] \
#     [--max-wait-minutes 330] [--job-started-epoch <epoch>] \
#     [--budget-minutes 360] [--tail-reserve-minutes 30]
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
KERNEL_SCRIPT = os.path.join(HERE, "t3_full_eval_jais32b.py")
MODEL_REPO = "inception42/Jais-3-32B"            # الأساس الحاكم (ADR-0025)
ADAPTER_SOURCE_SLUG = "m3-canary-jais32b"          # نواة الجلسة العلاجية (مخرجاتها تحمل المحول)
ALLOWED_LICENSES = ("apache-2.0", "mit")            # ADR-0011
KERNEL_SLUG = "t3-full-eval-jais32b"
TERMINAL_OK = {"COMPLETE"}
TERMINAL_FAIL = {"ERROR", "CANCEL_REQUESTED", "CANCEL_ACKNOWLEDGED"}
ARM_MARKER = 'ARM = "base"'                          # السطر الوحيد الذي يعدله المنسق (الذراع)
BUDGET_MARKER = "GPU_BUDGET_H = None"                # (دفعة 41) العلامة الثانية: ميزانية الحصة الحية
# مصدر الحقيقة الوحيد للعتبات والميزانيات = نموذج التكلفة المقيس نفسه
# (scripts/t3_quota_cost.py): min_useful_hrs (وحدة العمل المفيدة الآمنة — base 1.45 ·
# adapter 0.85 من الوتائر المقيسة) + plan_run (ميزانية التشغيل من الحصة الحية:
# الأساسية أولًا مع حجز اكتمال العلاجية إن أمكن — سقف جلسة 11.5س — هامش أمان 0.25س).
# التعديل هنا يستوجب تحديث النموذج والاختبارات (T3C-T01/T07).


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
            req.add_header("User-Agent", "AlkemosAI-T3")
            with urllib.request.urlopen(req, timeout=60) as r:
                meta = json.loads(r.read().decode())
            tags = [t[len("license:"):] for t in meta.get("tags", [])
                    if t.startswith("license:")]
            out.update({"license_tags": tags, "gated": bool(meta.get("gated", False)),
                        "license_ok": any(t.lower() in ALLOWED_LICENSES for t in tags),
                        "revision": meta.get("sha"), "attempts": attempt})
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


def quota_receipt(api):
    """قراءة الحصة الفعلية الحية — الإيصال الملزم لحظة الدفع (أمر المالك)."""
    q = api.quota_view()
    return {"gpu": _quota_hrs(q.gpu_quota), "tpu": _quota_hrs(q.tpu_quota),
            "refresh": str(q.quota_refresh_time)}


def remaining_gpu_hrs(gpu):
    """المتبقي الفعلي من الحصة (ساعات) — المحجوز يُحتسب ضمن المستهلك؛
    غياب الإيصال = None (فشل مغلق بلا دليل حي)."""
    if not gpu:
        return None
    return round(gpu.get("total_hrs", 0) - gpu.get("used_hrs", 0)
                 - gpu.get("reserved_hrs", 0), 2)


def _cost_model():
    """استيراد نموذج التكلفة من المستودع (مصدر الحقيقة الحتمي للعتبات والميزانيات)."""
    sys.path.insert(0, os.path.dirname(HERE))
    import t3_quota_cost
    return t3_quota_cost


def gate_decision(gpu, arm, min_useful_override=None, cost=None):
    """قرار بوابة الحصة الحية (حتمي قابل للاختبار — دفعة 41): خطة نموذج التكلفة.

    غياب إيصال الحصة = منع (فشل مغلق — لا دفع بلا دليل حي). المتبقي الفعلي
    (إجمالي − مستخدم − محجوز) يدخل plan_run فتعود الخطة: منع دون وحدة العمل
    المفيدة الآمنة، أو ميزانية تشغيل تُحقن في النواة (تشغيل جزئي مسموح)."""
    cost = cost or _cost_model()
    remaining = remaining_gpu_hrs(gpu)
    return cost.plan_run(remaining, arm, min_useful_override=min_useful_override)


def main():
    ap = argparse.ArgumentParser(description="دفع/مراقبة/جمع نواة T3 مع بوابة حصة حية")
    ap.add_argument("--kaggle-user", required=True)
    ap.add_argument("--arm", choices=["base", "adapter"], required=True)
    ap.add_argument("--download-dir", required=True)
    ap.add_argument("--min-quota-hrs", type=float, default=None,
                    help="تجاوز الحد الأدنى لوحدة العمل المفيدة للذراع (ساعات — "
                         "الافتراضي من نموذج التكلفة المقيس: base 1.45 · adapter 0.85)")
    ap.add_argument("--gate-only", action="store_true",
                    help="قراءة الحصة الحية + خطة التشغيل وحدها — بلا دفع")
    ap.add_argument("--collect-only", action="store_true")
    ap.add_argument("--monitor-only", action="store_true")
    ap.add_argument("--max-wait-minutes", type=int, default=330)
    ap.add_argument("--poll-seconds", type=int, default=60)
    ap.add_argument("--job-started-epoch", type=int, default=None)
    ap.add_argument("--budget-minutes", type=int, default=360)
    ap.add_argument("--tail-reserve-minutes", type=int, default=30)
    args = ap.parse_args()

    ev_name = f"kaggle-run-evidence-t3-{args.arm}.json"
    # (دفعة 41 — إصلاح فوري) بصمة النواة = العنوان بالضميمة: Kaggle يشتق slug
    # النواة من «title» لا من «id» في kernel-metadata.json — فوجب أن يكونا
    # متطابقين (برهان التشغيل الأول 49212173187: النسخة 1 دُفعت سليمة بslug
    # t3-full-eval-jais32b-base من العنوان بينما استُقصي id بلا الضميمة → 403
    # kernels.get) — الضميمة حتمية لكل ذراع فتدفع الاستئنافات نسخًا جديدة لنفس
    # النواة (لا نواة جديدة لكل دفع).
    kernel_slug_arm = f"{KERNEL_SLUG}-{args.arm}"
    kernel_ref = f"{args.kaggle_user}/{kernel_slug_arm}"
    print(f"النواة: {kernel_ref} · الذراع: {args.arm} · الأساس: {MODEL_REPO}")

    # 0) فحص صلب لميزانية المهلة قبل أي دفع/مراقبة (فاشل-مغلق — نفس قانون m3)
    sys.path.insert(0, HERE)
    import m3_canary_lib as mlib
    try:
        mlib.validate_time_budget(args.budget_minutes, args.tail_reserve_minutes)
    except ValueError as e:
        raise SystemExit(f"إعداد ميزانية المهلة فاسد (فشل مغلق): {e}")

    os.makedirs(args.download_dir, exist_ok=True)

    # 1) عميل Kaggle (KAGGLE_API_TOKEN — لا يطبع أي سر) + إيصال الحصة الحية
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except Exception as e:  # noqa: BLE001
        raise SystemExit(f"تعذر استيراد عميل kaggle (هل ثُبت؟): {e}")
    api = KaggleApi()
    api.authenticate()
    quota_before = None
    try:
        quota_before = quota_receipt(api)
        print("حصة GPU الفعلية الآن:", json.dumps(quota_before["gpu"], ensure_ascii=False),
              "· التجديد:", quota_before["refresh"])
    except Exception as e:  # noqa: BLE001
        if args.collect_only:
            # (دفعة 41) الجمع منفصل عن بوابة الاستهلاك: تعذر قراءة الحصة لا يمنع
            # جمع نتائج تشغيل قائم — تحذير فقط (الجمع لا يستهلك GPU أصلًا).
            print(f"::warning::تعذر قراءة الحصة الحية ({e}) — الجمع يتابع بلا بوابة "
                  "(collect-only لا يستهلك GPU — دفعة 41)")
        else:
            raise SystemExit(f"فشل مغلق: تعذر قراءة الحصة الحية ({e}) — لا دفع بلا "
                             "إيصال (أمر المالك: اقرأ الحصة الفعلية لحظة الإطلاق)")

    # 2) بوابة الحصة الحية — منفصلة بنيويًا عن الجمع (دفعة 41)
    gate = None
    if args.collect_only:
        gate = {"arm": args.arm, "skipped_for_collect": True,
                "rule": "دفعة 41: جمع نتائج التشغيلات القائمة منفصل عن بوابة استهلاك "
                        "GPU — يُنفذ ولو لم تبقَ حصة جديدة"}
        print("وضع الجمع فقط: لا بوابة حصة ولا دفع — جمع مخرجات آخر نسخة قائمة")
    else:
        plan = gate_decision(quota_before.get("gpu") if quota_before else None,
                             args.arm, args.min_quota_hrs)
        gate = {"arm": args.arm, "plan": plan,
                "quota_gpu": (quota_before or {}).get("gpu"),
                "refresh": (quota_before or {}).get("refresh"),
                "rule": "دفعة 41 — أمر المالك: لا يُشترط رصيد يكفي T3 كاملًا؛ الحد "
                        "الأدنى = وحدة عمل مفيدة وآمنة، وعند السماح تُحقن ميزانية "
                        "التشغيل في النواة فتتوقف بلطف قبل حافة الحصة"}
        with open(os.path.join(args.download_dir, ev_name), "w", encoding="utf-8") as f:
            json.dump({"kernel_ref": kernel_ref, "arm": args.arm, "quota_gate": gate,
                       "quota_before": quota_before, "quota_after": None,
                       "collect_only": args.collect_only, "gate_only": args.gate_only,
                       "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                      f, ensure_ascii=False, indent=1)
        if plan["blocked"]:
            print(f"::error::بوابة الحصة: {plan['block_reason']} — المتبقي "
                  f"{plan.get('remaining_hrs')} GPU-س دون الحد الأدنى لوحدة عمل مفيدة "
                  f"للذراع «{args.arm}» ({plan['min_useful_hrs']}) — لا دفع يستهلك الحصة "
                  "بلا إنجاز مفيد (أمر المالك دفعة 41). "
                  f"الإيصال: {os.path.join(args.download_dir, ev_name)}")
            raise SystemExit(3)
        print(f"بوابة الحصة: المتبقي {plan['remaining_hrs']} ≥ الحد الأدنى "
              f"{plan['min_useful_hrs']} — ميزانية هذه الجلسة {plan['budget_hrs']} GPU-س "
              f"(حجز علاجي {plan['adapter_reserve_hrs']}) — التشغيل الجزئي المفيد مسموح")
        if args.gate_only:
            print("وضع البوابة فقط: لا دفع (وظيفة quota-gate في السير) — الإيصال مكتوب")
            raise SystemExit(0)

    # 3) تحقق حي من ترخيص الأساس قبل أي دفع (فاشل-مغلق)
    if not args.collect_only:
        v = hf_verify(MODEL_REPO)
        print("تحقق HF الحي:", json.dumps(v, ensure_ascii=False))
        if not v.get("license_ok"):
            raise SystemExit(f"فشل تحقق الترخيص الحي لـ{MODEL_REPO} — "
                             f"المسموح {ALLOWED_LICENSES} حصرًا (ADR-0011/ADR-0022)")

    if not args.collect_only:
        # 4) بناء مجلد النواة: حقن الذراع والميزانية — كل علامة مرة واحدة حرفيًا
        #    (فاشل-مغلق عند أي التباس — لا حقن غامض أبدًا)
        with open(KERNEL_SCRIPT, encoding="utf-8") as f:
            source = f.read()
        n_marks = source.count(ARM_MARKER)
        if n_marks != 1:
            raise SystemExit(f"فشل مغلق: علامة الذراع تظهر {n_marks} مرة في النواة "
                            f"(المطلوب مرة واحدة) — لا حقن غامض")
        source = source.replace(ARM_MARKER, f'ARM = "{args.arm}"')
        budget = plan["budget_hrs"]
        n_budget_marks = source.count(BUDGET_MARKER)
        if n_budget_marks != 1:
            raise SystemExit(f"فشل مغلق: علامة الميزانية تظهر {n_budget_marks} مرة في "
                            "النواة (المطلوب مرة واحدة) — لا حقن غامض")
        source = source.replace(BUDGET_MARKER, f"GPU_BUDGET_H = {budget}")
        kdir = os.path.join(args.download_dir, "_kernel")
        os.makedirs(kdir, exist_ok=True)
        with open(os.path.join(kdir, "kernel.py"), "w", encoding="utf-8") as f:
            f.write(source)
        print(f"نواة محقونة: ARM={args.arm} · GPU_BUDGET_H={budget} GPU-س (من الحصة الحية)")
        # ذراع المحول تربط مخرجات نواة الجلسة العلاجية (المحول في مخرجاتها) —
        # القناة العامة الموثقة (دفعة 32): مستودع الأوزان خاص فلا تنزيل بلا توكن.
        kernel_sources = [f"{args.kaggle_user}/{ADAPTER_SOURCE_SLUG}"] if args.arm == "adapter" else []
        meta = {
            "id": kernel_ref,
            "title": kernel_slug_arm,
            "code_file": "kernel.py",
            "language": "python",
            "kernel_type": "script",
            "is_private": True,
            "enable_gpu": True,
            "enable_tpu": False,
            "enable_internet": True,
            "machine_shape": "NvidiaTeslaT4",
            "kernel_sources": kernel_sources,
            "dataset_sources": [], "competition_sources": [], "model_sources": [],
        }
        with open(os.path.join(kdir, "kernel-metadata.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
        print("ميتاداتا النواة:", json.dumps(meta, ensure_ascii=False))
        resp = api.kernels_push(kdir)
        if resp is None or getattr(resp, "error", None):
            raise SystemExit(f"فشل دفع النواة: {getattr(resp, 'error', 'لا استجابة')}")
        print(f"دُفعت النواة — النسخة {resp.version_number} · {resp.url}")

    # 5) المراقبة حتى حالة نهائية أو سقف الوقت (الموعد النهائي مُرتكز ببدء الوظيفة)
    job_started = args.job_started_epoch if args.job_started_epoch is not None else int(time.time())
    now0 = int(time.time())
    deadline = mlib.monitor_deadline(job_started, now0, args.max_wait_minutes,
                                     args.budget_minutes, args.tail_reserve_minutes)
    tail_sec = mlib.tail_remaining_seconds(job_started, deadline, args.budget_minutes)
    print(f"ميزانية الانتظار: بدء الوظيفة={job_started} · الموعد النهائي={int(deadline)} "
          f"· المتبقي للذيل بعد الموعد={tail_sec}ث")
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
            print(f"::warning::انتهى سقف الانتظار والنواة {status} — النواة تكمل على "
                  "Kaggle؛ أعِد التشغيل بcollect_only=true (نفس نمط m3-canary)")
            raise SystemExit(2)
        time.sleep(args.poll_seconds)

    if args.monitor_only:
        print(f"المراقبة فقط: الحالة النهائية {status} — لا تنزيل هنا؛ وظيفة الجمع "
              "المستقلة تنزّل المخرجات وتلتزم")
        if status in TERMINAL_FAIL:
            raise SystemExit(1)
        raise SystemExit(0)

    # 6) جلب المخرجات (حتى عند الخطأ — الأدلة الجزئية أدلة) والحصة بعدها
    files, _ = api.kernels_output(kernel_ref, path=args.download_dir, force=True)
    print("ملفات المخرجات المنزّلة:", files)
    try:
        quota_after = quota_receipt(api)
        print("حصة GPU بعد التشغيل:", json.dumps(quota_after["gpu"], ensure_ascii=False))
    except Exception as e:  # noqa: BLE001
        quota_after = None
        print(f"::warning::تعذر قراءة الحصة بعد التشغيل ({e})")

    evidence = {
        "kernel_ref": kernel_ref,
        "kernel_url": f"https://www.kaggle.com/code/{kernel_ref}",
        "arm": args.arm, "model_repo": MODEL_REPO,
        "status": status, "failure_message": failure or None,
        "quota_gate": gate, "quota_before": quota_before, "quota_after": quota_after,
        "collect_only": args.collect_only, "gate_only": args.gate_only,
        "battery_max_tokens": 2048, "probes_max_tokens": 2560, "n_ctx": 4096,
        "full_162": True,
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(os.path.join(args.download_dir, ev_name), "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)

    if status in TERMINAL_FAIL:
        print(f"::error::النواة انتهت بحالة {status} — {failure} — الأدلة الجزئية "
              "(إن نُزّلت) في مجلد التنزيل ويلتزمها السير (لا إخفاق مخفي)")
        raise SystemExit(1)
    print(f"اكتملت النواة ({status}) — المخرجات في {args.download_dir}")


if __name__ == "__main__":
    main()
