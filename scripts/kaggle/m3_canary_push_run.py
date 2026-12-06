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
#      للمحول إلى مستودع الأوزان) — سقف 360 دقيقة.
#
# الاستخدام (داخل السير):
#   KAGGLE_API_TOKEN=... python3 scripts/kaggle/m3_canary_push_run.py \
#     --kaggle-user alkemosai --download-dir /tmp/kernel-out \
#     [--collect-only] [--max-wait-minutes 330]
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


def main():
    ap = argparse.ArgumentParser(description="دفع/مراقبة/جمع نواة Canary لJais-3-32B")
    ap.add_argument("--kaggle-user", required=True, help="اسم مستخدم Kaggle (مالك النواة)")
    ap.add_argument("--download-dir", required=True, help="مجلد تنزيل مخرجات النواة")
    ap.add_argument("--collect-only", action="store_true",
                    help="بلا دفع — مراقبة آخر نسخة قائمة وجمع مخرجاتها")
    ap.add_argument("--max-wait-minutes", type=int, default=330,
                    help="سقف الانتظار (دقيقة — افتراضي 330)")
    ap.add_argument("--poll-seconds", type=int, default=60)
    ap.add_argument("--resume-kernel", default=None,
                    help="(دفعة 32) مرجع نواة سابقة (user/slug) تُربط مخرجاتها "
                         "كمصدر إدخال للنواة الجديدة — استئناف التدريب من نقطة "
                         "تحققها عبر الجلسات (بلا أسرار: مستودع الأوزان خاص "
                         "فربط مخرجات النواة القناة العامة)")
    args = ap.parse_args()

    kernel_ref = f"{args.kaggle_user}/{KERNEL_SLUG}"
    print(f"النواة: {kernel_ref} · الأساس: {MODEL_REPO}")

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

    try:
        q = api.quota_view()
        quota_before = {"gpu": _quota_hrs(q.gpu_quota), "tpu": _quota_hrs(q.tpu_quota),
                        "refresh": str(q.quota_refresh_time)}
        print("حصة GPU قبل التشغيل:", json.dumps(quota_before["gpu"], ensure_ascii=False),
              "· التجديد:", quota_before["refresh"])
    except Exception as e:  # noqa: BLE001
        print(f"تحذير: تعذر قراءة الحصة قبل التشغيل ({e})")
        quota_before = None

    os.makedirs(args.download_dir, exist_ok=True)

    if not args.collect_only:
        # 3) بناء مجلد النواة (ميتاداتا + مصدر النواة كما هو) ثم الدفع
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
            "enable_gpu": True,           # GPU T4×2 (سحبت P100 — 2026-09-15)
            "enable_tpu": False,
            "enable_internet": True,      # استنساخ المستودع + تنزيل الأوزان (عام)
            "machine_shape": "NvidiaTeslaT4",
            # (دفعة 32 — استئناف عبر الجلسات: ربط مخرجات نواة سابقة كمدخل اختياري؛
            # النواة تكتشف نقطة التحقق في /kaggle/input تلقائيًا (find_resume_ckpt))
            "kernel_sources": [args.resume_kernel] if args.resume_kernel else [],
            "dataset_sources": [], "competition_sources": [],
            "model_sources": [],
        }
        with open(os.path.join(kdir, "kernel-metadata.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
        print("ميتاداتا النواة:", json.dumps(meta, ensure_ascii=False))
        resp = api.kernels_push(kdir)
        if resp is None or getattr(resp, "error", None):
            raise SystemExit(f"فشل دفع النواة: {getattr(resp, 'error', 'لا استجابة')}")
        print(f"دُفعت النواة — النسخة {resp.version_number} · {resp.url}")

    # 4) المراقبة حتى حالة نهائية أو سقف الوقت
    deadline = time.time() + args.max_wait_minutes * 60
    status, failure = None, ""
    while True:
        r = api.kernels_status(kernel_ref)
        status = r.status.name if hasattr(r.status, "name") else str(r.status)
        failure = r.failure_message or ""
        print(f"[{time.strftime('%H:%M:%S')}] حالة النواة: {status}"
              + (f" — {failure}" if failure else ""), flush=True)
        if status in TERMINAL_OK or status in TERMINAL_FAIL:
            break
        if time.time() > deadline:
            print(f"::warning::انتهى سقف الانتظار ({args.max_wait_minutes} دقيقة) والنواة {status} — "
                  "النواة تكمل على Kaggle؛ أعِد التشغيل بcollect-only لجمع النتائج")
            raise SystemExit(2)
        time.sleep(args.poll_seconds)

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
