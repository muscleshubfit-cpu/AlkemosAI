#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# b51_push_run.py — منسّق دفع/مراقبة/جمع نواة تجارب الدفعة 51 المحدودة
# =============================================================================
# (دفعة 51 — أمر المالك: استغل الحصة المتبقية في تجارب محدودة السقف) مشتق
# من نمط m3_canary_push_run.py الدائم بنفس القوانين:
#   1) تحقق حي من ترخيص الأساس (apache-2.0) قبل أي دفع (فشل مغلق).
#   2) بوابة الحصة الحية فاشلة-مغلق قبل أي دفع: تُقرأ حصة Kaggle فعليًا
#      لحظة الإطلاق (quota_view) — غياب الإيصال أو فشل قراءته = خروج أحمر
#      بلا دفع؛ والمتبقي (المجموع − المستخدم − المحجوز) دون عتبة التجربة
#      المحدودة = خروج أحمر بإيصال بلا دفع.
#      العتبة: min-quota-hrs (افتراضي 2.5 = سقف جلسة التجربة 150د/60 + هامش
#      0) — التجربة محدودة السقف زمنيًا فلا تحتاج ميزانية جولة كاملة (8.75).
#   3) دفع النواة scripts/kaggle/b51_mitigation_probe.py كنواة خاصة على جلسة
#      GPU T4×2 مع ربط مخرجات نواة canary (الجولة 5) كمصدر إدخال — يوصل
#      محول الجولة 5 المرفوض إلى نواة التجربة بلا أي أسرار (R-35: مستودع
#      الأوزان خاص فالقناة العامة هي ربط مخرجات النواة).
#   4) المراقبة حتى حالة نهائية أو سقف الانتظار ثم تنزيل المخرجات وكتابة
#      دليل التشغيل (kaggle-run-evidence.json) — لا أسرار في المخرجات.
#
# الاستخدام (داخل سير b51-mitigation-probe.yml):
#   KAGGLE_API_TOKEN=... python3 scripts/kaggle/b51_push_run.py \
#     --kaggle-user alkemosai --download-dir /tmp/kernel-out \
#     --adapter-kernel alkemosai/m3-canary-jais32b \
#     [--max-wait-minutes 200] [--min-quota-hrs 2.5] [--gate-only]
# ============================================================================

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
KERNEL_SCRIPT = os.path.join(HERE, "b51_mitigation_probe.py")
MODEL_REPO = "inception42/Jais-3-32B"          # ADR-0025
ALLOWED_LICENSES = ("apache-2.0",)              # ADR-0011
KERNEL_SLUG = "b51-mitigation-probe"
TERMINAL_OK = {"COMPLETE"}
TERMINAL_FAIL = {"ERROR", "CANCEL_REQUESTED", "CANCEL_ACKNOWLEDGED"}
SESSION_CAP_MIN = 140    # (تشغيل 2) سقف جلسة التجربة داخل النواة — مشدود بهامش الحصة


def sh(cmd, **kw):
    print(f"$ {' '.join(map(str, cmd))}", flush=True)
    return subprocess.run(cmd, check=False, **kw)


def hf_verify(repo_path, retries=5, pause=15):
    """تحقق حي قراءة-فقط قبل الدفع (فاشل-مغلق) مع إعادة محاولة عند 429/5xx."""
    out = {"repo": repo_path}
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(
                f"https://huggingface.co/api/models/{repo_path}", method="GET")
            req.add_header("User-Agent", "AlkemosAI-B51")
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


def main():
    ap = argparse.ArgumentParser(description="دفع/مراقبة/جمع نواة تجارب الدفعة 51")
    ap.add_argument("--kaggle-user", required=True)
    ap.add_argument("--download-dir", required=True)
    ap.add_argument("--collect-only", action="store_true",
                    help="بلا دفع — مراقبة آخر نسخة قائمة وجمع مخرجاتها "
                         "(بلا قراءة حصة: الجمع لا يستهلك GPU — فصل دفعة 43)")
    ap.add_argument("--monitor-only", action="store_true",
                    help="راقب حتى الحالة النهائية/السقف بلا تنزيل ولا دليل — "
                         "الجمع في وظيفة مستقلة (فصل الجمع عن الانتظار)")
    ap.add_argument("--adapter-kernel", default="alkemosai/m3-canary-jais32b",
                    help="مرجع نواة canary تُربط مخرجاتها كمصدر إدخال — "
                         "يوصل مخرجات آخر نسخة ناجحة فقط (تشغيل 2 وصل "
                         "r8-therapeutic!) فلا يعتمد عليه وحده")
    ap.add_argument("--adapter-dataset", default=None,
                    help="(تشغيل 3) سلاگ داتاسيت خاص يحمل محول الجولة 5 "
                         "(b51-adapter-r8-v5) — القناة الحتمية: يُرفع من "
                         "مخرجات canary بb51_prepare_adapter_input.py ثم "
                         "يُرفق dataset_sources")
    ap.add_argument("--max-wait-minutes", type=int, default=200,
                    help="سقف مراقبة النواة (افتراضي 200 = سقف الجلسة 150 + "
                         "التنزيل والتثبيت والوصول إلى GPU)")
    ap.add_argument("--poll-seconds", type=int, default=60)
    ap.add_argument("--job-started-epoch", type=int, default=None)
    ap.add_argument("--budget-minutes", type=int, default=360,
                    help="ميزانية وظيفة GHA (حد المنصة 6س من بدء الوظيفة)")
    ap.add_argument("--tail-reserve-minutes", type=int, default=30)
    ap.add_argument("--min-quota-hrs", type=float, default=0.75,
                    help="بوابة الحصة الحية: الحد الأدنى للمتبقي قبل الدفع "
                         "(تشغيل 4: 0.75 — جلسة الاستدلال ~40د = 0.67 GPU-س "
                         "أقصى + هامش عن المتبقي 1.49)")
    ap.add_argument("--gate-only", action="store_true",
                    help="قراءة الحصة الحية وكتابة الإيصال فقط — بلا دفع")
    args = ap.parse_args()

    # (دفعة 52 — جولة المراجعة الثانية) الوسيطان متنافيان — فشل مغلق قبل أي
    # تفاعل مع Kaggle (قبل تحقق HF الحي وقبل استيراد عميل kaggle ومصادقته):
    # --gate-only (قراءة الحصة وكتابة الإيصال ثم توقف) لا يجتمع مع
    # --collect-only (جمع بلا قراءة حصة أصلًا — فصل دفعة 43). الاجتماع كان
    # يجعل مسار الجمع يبتلع الفحص بصمت (بوابة الحصة داخل فرع «ليس جمعًا»
    # حصرًا فلا تُنفَّذ أبدًا) — السير يرفض التركيبة نفسها في حارس المدخلات
    # قبل تثبيت kaggle أصلًا، وهذا الدفاع الثاني في السكربت نفسه.
    if args.gate_only and args.collect_only:
        raise SystemExit(
            "تعارض وسائط (فشل مغلق قبل أي تفاعل مع Kaggle): --gate-only "
            "(قراءة الحصة وكتابة الإيصال ثم توقف) لا يجتمع مع --collect-only "
            "(جمع بلا قراءة حصة أصلًا — فصل دفعة 43) — شغّل فحص الحصة أولًا "
            "ثم الجمع وحده، أو أزل أحد الوسيطين. لا يبدأ أي اتصال قبل حل "
            "التعارض.")

    kernel_ref = f"{args.kaggle_user}/{KERNEL_SLUG}"
    print(f"النواة: {kernel_ref} · الأساس: {MODEL_REPO} · سقف الجلسة: {SESSION_CAP_MIN}د")

    # 0) فحص صلب لميزانية المهلة (فاشل-مغلق)
    import m3_canary_lib as mlib
    try:
        mlib.validate_time_budget(args.budget_minutes, args.tail_reserve_minutes)
    except ValueError as e:
        raise SystemExit(f"إعداد ميزانية المهلة فاسد (فشل مغلق): {e}")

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

    # 3) بوابة الحصة الحية (فاشلة-مغلق قبل أي دفع — نفس قانون دفعة 42).
    #    (فصل دفعة 43): وضع الجمع يتجاوز قراءة الحصة بنيويًا — الجمع لا
    #    يستهلك GPU ولا يحتاج واجهة الحصة أصلًا.
    quota_before = None
    if args.collect_only:
        print("وضع الجمع (collect_only): بوابة الحصة متخطاة بنيويًا — جمع نتائج "
              "تشغيل قائم بلا استهلاك حصة وبلا قراءة حصة قبل الجمع")
        os.makedirs(args.download_dir, exist_ok=True)
    else:
        try:
            q = api.quota_view()
        except Exception as e:  # noqa: BLE001
            raise SystemExit(
                f"بوابة الحصة الحية (فشل مغلق): تعذر قراءة حصة Kaggle قبل الدفع "
                f"({e}) — لا دفع تجربة بلا إيصال حصة فعلي. أعد المحاولة أو شغّل "
                "فحص البنية أولًا.")
        quota_before = {"gpu": _quota_hrs(q.gpu_quota), "tpu": _quota_hrs(q.tpu_quota),
                        "refresh": str(q.quota_refresh_time)}
        print("حصة GPU قبل التشغيل:", json.dumps(quota_before["gpu"], ensure_ascii=False),
              "· التجديد:", quota_before["refresh"])
    gpu = (quota_before or {}).get("gpu") or {}
    if not args.collect_only:
        remaining = round(gpu["total_hrs"] - gpu["used_hrs"] - gpu["reserved_hrs"], 2)
        gate = {
            "law": ("دفعة 51 — بوابة الحصة الحية فاشلة-مغلق قبل أي دفع تجربة: الحصة "
                    "تُقرأ فعليًا لحظة الإطلاق والمتبقي المحسوب يجب أن يستوعب سقف "
                    f"جلسة التجربة المحدودة المشدودة ({SESSION_CAP_MIN}د = "
                    f"{SESSION_CAP_MIN / 60:g} GPU-س) بهامش — دونها خروج أحمر بإيصال "
                    "بلا دفع؛ صفر تجاوز للحافة"),
            "min_useful_hrs": args.min_quota_hrs,
            "used_hrs": gpu["used_hrs"], "reserved_hrs": gpu["reserved_hrs"],
            "total_hrs": gpu["total_hrs"], "remaining_hrs": remaining,
            "refresh": quota_before["refresh"],
            "gate_pass": bool(remaining >= args.min_quota_hrs),
            "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        os.makedirs(args.download_dir, exist_ok=True)
        with open(os.path.join(args.download_dir, "b51-quota-gate.json"), "w",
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
                f"بوابة الحصة الحية: المتبقي {remaining} GPU-س دون عتبة التجربة "
                f"({args.min_quota_hrs}) — لا دفع الآن (الإيصال في "
                "b51-quota-gate.json). الاستئناف بعد التجديد أو بأمر المالك.")

    # 4) بناء مجلد النواة (ميتاداتا + المصدر كما هو) ثم الدفع — بلا دفع في وضع الجمع
    if not args.collect_only:
        kdir = os.path.join(args.download_dir, "_kernel")
        os.makedirs(kdir, exist_ok=True)
        with open(KERNEL_SCRIPT, encoding="utf-8") as f:
            source = f.read()
        with open(os.path.join(kdir, "kernel.py"), "w", encoding="utf-8") as f:
            f.write(source)
        meta = {
            "id": kernel_ref,
            "title": KERNEL_SLUG,
            "code_file": "kernel.py",
            "language": "python",
            "kernel_type": "script",
            "is_private": True,
            "enable_gpu": True,           # GPU T4×2
            "enable_tpu": False,
            "enable_internet": True,      # استنساخ المستودع العام + تنزيل الأساس
            "machine_shape": "NvidiaTeslaT4",
            # محول الجولة 5 من مخرجات نواة canary — قناة عامة بلا أسرار (R-35)
            "kernel_sources": [args.adapter_kernel],
            # (تشغيل 4 — إصلاح علة القناة): كان المفتاح مكررًا (سطرنا وقيمة
            # فارغة لاحقة في القاموس) فطغت الفارغة — بايثون يجعل آخر مفتاح
            # يفوز فوصل الدفع بلا مصادر داتاسيت رغم نجاح رفع الداتاسيت
            # ("Ok"/"ready") — الإصلاح: المفتاح في موضع واحد حصريًا.
            "dataset_sources": ([args.adapter_dataset]
                                 if args.adapter_dataset else []),
            "competition_sources": [],
            "model_sources": [],
        }
        with open(os.path.join(kdir, "kernel-metadata.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
        print("ميتاداتا النواة:", json.dumps(meta, ensure_ascii=False))
        resp = api.kernels_push(kdir)
        if resp is None or getattr(resp, "error", None):
            raise SystemExit(f"فشل دفع النواة: {getattr(resp, 'error', 'لا استجابة')}")
        print(f"دُفعت النواة — النسخة {resp.version_number} · {resp.url}")

    # 5) المراقبة حتى حالة نهائية أو سقف الوقت (مُرتكز ببدء الوظيفة)
    job_started = args.job_started_epoch if args.job_started_epoch is not None else int(time.time())
    now0 = int(time.time())
    deadline = mlib.monitor_deadline(job_started, now0, args.max_wait_minutes,
                                     args.budget_minutes, args.tail_reserve_minutes)
    print(f"ميزانية الانتظار: بدء الوظيفة={job_started} · سقف الإعداد="
          f"{args.max_wait_minutes}د · الميزانية={args.budget_minutes}د · "
          f"احتياطي الذيل={args.tail_reserve_minutes}د · الموعد={int(deadline)}")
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
            print(f"::warning::انتهى سقف الانتظار والنواة {status} — النواة "
                  "تلتزم بسقوفها الداخلية وتكمل على Kaggle؛ الجمع بإعادة "
                  "التشغيل بلا دفع (أو collect يدوي)")
            raise SystemExit(2)
        time.sleep(args.poll_seconds)

    # 5-ب) وضع المراقبة-فقط: لا تنزيل ولا دليل — وظيفة الجمع المستقلة تجمع
    if args.monitor_only:
        print(f"المراقبة فقط: الحالة النهائية {status}"
              + (f" — {failure}" if failure else ""))
        raise SystemExit(1 if status in TERMINAL_FAIL else 0)

    # 6) جلب المخرجات (حتى عند الخطأ — الأدلة الجزئية أدلة) + الحصة بعدها
    files, _ = api.kernels_output(kernel_ref, path=args.download_dir, force=True)
    print("ملفات المخرجات المنزّلة:", files)
    try:
        q = api.quota_view()
        quota_after = {"gpu": _quota_hrs(q.gpu_quota), "tpu": _quota_hrs(q.tpu_quota),
                       "refresh": str(q.quota_refresh_time)}
        burned = round(quota_after["gpu"]["used_hrs"] - gpu["used_hrs"], 2) if gpu else None
        print("حصة GPU بعد التشغيل:", json.dumps(quota_after["gpu"], ensure_ascii=False),
              f"· استهلاك الجلسة ≈ {burned} GPU-س")
    except Exception as e:  # noqa: BLE001
        quota_after = None
        print(f"تحذير: تعذر قراءة الحصة بعد التشغيل ({e})")

    evidence = {
        "kernel_ref": kernel_ref,
        "kernel_url": f"https://www.kaggle.com/code/{kernel_ref}",
        "model_repo": MODEL_REPO, "hf_verify": v,
        "adapter_kernel_source": args.adapter_kernel,
        "status": status, "failure_message": failure or None,
        "quota_before": quota_before, "quota_after": quota_after,
        "session_cap_min": SESSION_CAP_MIN,
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(os.path.join(args.download_dir, "kaggle-run-evidence-b51.json"), "w",
              encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)

    if status in TERMINAL_FAIL:
        print(f"::error::النواة انتهت بحالة {status} — {failure}")
        raise SystemExit(1)
    print(f"اكتملت النواة ({status}) — المخرجات في {args.download_dir}")


if __name__ == "__main__":
    main()
