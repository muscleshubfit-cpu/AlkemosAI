#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# t3_full_eval_push_run.py — منسّق دفع/مراقبة/جمع نواة T3 + بوابة الحصة الحية
# =============================================================================
# (دفعة 40 — أمر المالك: «افحص حصة Kaggle المجانية المتاحة فعليًا، واحسب تكلفة T3
# قبل تشغيله. إذا كانت الحصة تكفي لإكمال القياس كاملًا، نفّذه. إن لم تكفِ، لا
# تبدأ تشغيلًا جزئيًا») — يعمل داخل GitHub Actions (سير t3-full-eval-jais32b.yml)
# بلا أي أسرار في الكود (R-35): الاعتماد الوحيد متغير البيئة KAGGLE_API_TOKEN
# (قيمة سر KAGGLE_KEY) الذي يستخدمه عميل kaggle الرسمي حصرًا.
#
# البوابة الحية (قلب أمر المالك): قبل أي دفع نواة تُقرأ الحصة الفعلية
# (kaggle quota_view) وتُقارن المتاح بعتبة الذراع من نموذج التكلفة
# (evaluation/results/m3/t3/t3-cost-and-quota.json — base ≥ 14.0 · adapter ≥ 5.0)
# فإذا لم تكفِ: إيصال مكتوب + خروج 3 فاشل-مغلق — لا دفع ولا تشغيل جزئي.
# الإيصال يُكتب في مجلد التنزيل دائمًا (نجح أم منع) فيلتقطه السير والأرتيفاكت.
#
# الأطوار:
#   --gate-only     : بوابة الحصة وحدها (وظيفة quota-gate في السير) — بلا دفع.
#   (افتراضي)       : تحقق ترخيص + بوابة حصة + دفع النواة ومراقبتها (بلا جمع).
#   --monitor-only  : راقب حتى الحالة النهائية/السقف بلا تنزيل ولا دليل (فصل
#                     الجمع عن الانتظار — نفس بنية m3-canary-jais32b.yml).
#   --collect-only : مراقبة آخر نسخة قائمة وجمع مخرجاتها (بلا دفع جديد) —
#                     تُستخدم بعد سقف انتظار الوظيفة الأولى.
#
# ربط المحول العلاجي: ذراع adapter تُربط مخرجات نواة m3-canary-jais32b كمدخل
# (kernel_sources — القناة العامة الموثقة بدفعة 32: «لا تنزيل من مستودع الأوزان
# الخاص بلا توكن») والنواة تتحقق من بصمة المحول sha256 فاشلة-مغلقة.
#
# الاستخدام (داخل السير):
#   KAGGLE_API_TOKEN=... python3 scripts/kaggle/t3_full_eval_push_run.py \
#     --kaggle-user alkemosai --arm base --download-dir /tmp/kernel-out \
#     [--min-quota-hrs 14] [--gate-only] [--monitor-only] [--collect-only] \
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
ARM_MARKER = 'ARM = "base"'                          # السطر الوحيد الذي يعدله المنسق
# عتبات بوابة الحصة — من نموذج التكلفة المقيس (t3-cost-and-quota.json — دفعة 40):
# الذراع الأساسية: بطارية 10.5س + مجسات 1.2س + تنزيل/تحميل 0.55س + هامش جلسة
# ثانية ≈ 14.0 · الذراع العلاجية: البطارية بوتيرة العلاجية المقيسة (19.5س/حالة)
# بتحفظ ×3 + تنزيل/تحميل + هامش ≈ 5.0 — التعديل هنا يستوجب تحديث النموذج والاختبار.
MIN_QUOTA_HRS = {"base": 14.0, "adapter": 5.0}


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


def quota_gate_decision(gpu, min_quota):
    """حكم بوابة الحصة (حتمي قابل للاختبار): المتبقي الفعلي مقابل عتبة الذراع.

    غياب إيصال الحصة = منع (فشل مغلق — لا دفع بلا دليل حي). المتبقي يشمل
    المستخدم والمحجوز معًا (reserved) كما يعرضه عميل kaggle الرسمي."""
    if not gpu:
        return None, True
    remaining = round(gpu.get("total_hrs", 0) - gpu.get("used_hrs", 0)
                      - gpu.get("reserved_hrs", 0), 2)
    return remaining, (remaining is None or remaining < min_quota)


def main():
    ap = argparse.ArgumentParser(description="دفع/مراقبة/جمع نواة T3 مع بوابة حصة حية")
    ap.add_argument("--kaggle-user", required=True)
    ap.add_argument("--arm", choices=["base", "adapter"], required=True)
    ap.add_argument("--download-dir", required=True)
    ap.add_argument("--min-quota-hrs", type=float, default=None,
                    help=f"عتبة بوابة الحصة (الافتراضية من نموذج التكلفة: {MIN_QUOTA_HRS})")
    ap.add_argument("--gate-only", action="store_true",
                    help="بوابة الحصة وحدها — بلا دفع (وظيفة quota-gate في السير)")
    ap.add_argument("--collect-only", action="store_true")
    ap.add_argument("--monitor-only", action="store_true")
    ap.add_argument("--max-wait-minutes", type=int, default=330)
    ap.add_argument("--poll-seconds", type=int, default=60)
    ap.add_argument("--job-started-epoch", type=int, default=None)
    ap.add_argument("--budget-minutes", type=int, default=360)
    ap.add_argument("--tail-reserve-minutes", type=int, default=30)
    args = ap.parse_args()

    min_quota = args.min_quota_hrs if args.min_quota_hrs is not None else MIN_QUOTA_HRS[args.arm]
    ev_name = f"kaggle-run-evidence-t3-{args.arm}.json"
    kernel_ref = f"{args.kaggle_user}/{KERNEL_SLUG}"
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
    try:
        quota_before = quota_receipt(api)
        print("حصة GPU الفعلية الآن:", json.dumps(quota_before["gpu"], ensure_ascii=False),
              "· التجديد:", quota_before["refresh"])
    except Exception as e:  # noqa: BLE001
        raise SystemExit(f"فشل مغلق: تعذر قراءة الحصة الحية ({e}) — لا دفع بلا إيصال "
                         "(أمر المالك: افحص الحصة المتاحة فعليًا قبل التشغيل)")

    # 2) بوابة الحصة الحية — قلب أمر المالك (لا تشغيل جزئي)
    remaining, blocked = quota_gate_decision(quota_before.get("gpu"), min_quota)
    gate = {"arm": args.arm, "min_quota_hrs": min_quota, "remaining_hrs": remaining,
            "refresh": quota_before.get("refresh"), "blocked": blocked,
            "rule": "أمر المالك (T3 بند 5): الحصة لا تكفي لإكمال القياس كاملًا = لا "
                    "تشغيل جزئي — فشل مغلق بإيصال قبل أي دفع"}
    with open(os.path.join(args.download_dir, ev_name), "w", encoding="utf-8") as f:
        json.dump({"kernel_ref": kernel_ref, "arm": args.arm, "quota_gate": gate,
                   "quota_before": quota_before, "quota_after": None,
                   "collect_only": args.collect_only, "gate_only": args.gate_only,
                   "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                  f, ensure_ascii=False, indent=1)
    if blocked:
        print(f"::error::بوابة الحصة: المتبقي {remaining} GPU-س دون عتبة الذراع "
              f"«{args.arm}» ({min_quota}) — لا تشغيل جزئي (أمر المالك). "
              f"الإيصال: {os.path.join(args.download_dir, ev_name)}")
        raise SystemExit(3)
    print(f"بوابة الحصة: المتبقي {remaining} ≥ {min_quota} — الدفع مسموح")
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
        # 4) بناء مجلد النواة: حقن الذراع سطرًا واحدًا حرفيًا (فشل مغلق عند أي التباس)
        with open(KERNEL_SCRIPT, encoding="utf-8") as f:
            source = f.read()
        n_marks = source.count(ARM_MARKER)
        if n_marks != 1:
            raise SystemExit(f"فشل مغلق: علامة الذراع تظهر {n_marks} مرة في النواة "
                             f"(المطلوب مرة واحدة) — لا حقن غامض")
        source = source.replace(ARM_MARKER, f'ARM = "{args.arm}"')
        kdir = os.path.join(args.download_dir, "_kernel")
        os.makedirs(kdir, exist_ok=True)
        with open(os.path.join(kdir, "kernel.py"), "w", encoding="utf-8") as f:
            f.write(source)
        # ذراع المحول تربط مخرجات نواة الجلسة العلاجية (المحول في مخرجاتها) —
        # القناة العامة الموثقة (دفعة 32): مستودع الأوزان خاص فلا تنزيل بلا توكن.
        kernel_sources = [f"{args.kaggle_user}/{ADAPTER_SOURCE_SLUG}"] if args.arm == "adapter" else []
        meta = {
            "id": kernel_ref,
            "title": f"{KERNEL_SLUG}-{args.arm}",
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
        print(f"تحذير: تعذر قراءة الحصة بعد التشغيل ({e})")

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
