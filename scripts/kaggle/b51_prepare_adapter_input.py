#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# b51_prepare_adapter_input.py — تجهيز محول الجولة 5 كقناة إدخال حتمية للنواة
# =============================================================================
# (دفعة 51 — تشغيل 3): مخرجات نواة canary (الجولة 5) لا تصل عبر kernel_sources
# لأن Kaggle يرفق مخرجات آخر نسخة **ناجحة** فقط (وكل جولات 3/4/5 انتهت ERROR
# برفض بواباتها — فوصَل محول الجلسة العلاجية القديم r8-therapeutic بدل v5)،
# ومستودع الأوزان على HF خاص فلا تنزيل بلا توكن داخل نواة بلا أسرار (R-35).
#
# القناة الحتمية هنا: ننزّل مخرجات canary الأحدث عبر kernels_output (يعمل
# مع أي حالة نهائية — به نزّل السير أدلة الجولة 5 نفسها) ثم نرفع مجلد
# المحول adapter-r8-v5 كـ **Dataset خاص** على Kaggle (public=False افتراضيًا
# في dataset_create_new — لا يُنشر علنًا) يحمله السير للنواة عبر
# dataset_sources — فتراه النواة تحت /kaggle/input/<slug>/.
#
# القواعد: يشتغل داخل GHA بسر KAGGLE_API_TOKEN حصرًا (لا يطبع أسرارًا) ·
# Dataset خاص افتراضيًا · معالجة Kaggle للـDataset غير متزامنة فننتظر جاهزيته ·
# التنفيذ idempotent: وجود الداتاسيت مسبقًا = تحديث نسخة جديدة.
# =============================================================================
import argparse
import json
import os
import shutil
import sys
import time

CANARY_KERNEL_SLUG = "m3-canary-jais32b"


def main():
    ap = argparse.ArgumentParser(description="تجهيز محول الجولة 5 كداتاسيت إدخال خاص")
    ap.add_argument("--kaggle-user", required=True)
    ap.add_argument("--canary-kernel", default=None,
                    help="مرجع نواة canary (افتراضيًا <user>/m3-canary-jais32b)")
    ap.add_argument("--dataset-slug", default="b51-adapter-r8-v5",
                    help="سلاگ داتاسيت الإدخال (افتراضي b51-adapter-r8-v5)")
    ap.add_argument("--work-dir", default="/tmp/adapter-input")
    ap.add_argument("--wait-minutes", type=int, default=12,
                    help="أقصى انتظار جاهزية معالجة الداتاسيت (دقائق)")
    args = ap.parse_args()

    canary_ref = args.canary_kernel or f"{args.kaggle_user}/{CANARY_KERNEL_SLUG}"
    dataset_ref = f"{args.kaggle_user}/{args.dataset_slug}"

    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except Exception as e:  # noqa: BLE001
        raise SystemExit(f"تعذر استيراد عميل kaggle: {e}")
    api = KaggleApi()
    api.authenticate()

    # 1) تنزيل أحدث مخرجات canary (kernels_output يعمل مع أي حالة نهائية)
    out_dir = os.path.join(args.work_dir, "canary-out")
    os.makedirs(out_dir, exist_ok=True)
    print(f"تنزيل مخرجات {canary_ref} (آخر نسخة — أي حالة)...")
    api.kernels_output(canary_ref, path=out_dir, force=True)
    # مخرجات canary تُنزَّل ببنية مجلد العمل نفسها: canary-out/...
    adapter_dir = None
    for cand in (os.path.join(out_dir, "canary-out", "adapter-r8-v5"),
                 os.path.join(out_dir, "adapter-r8-v5")):
        if os.path.isfile(os.path.join(cand, "adapter_model.safetensors")):
            adapter_dir = cand
            break
    if not adapter_dir:
        for dirpath, dirnames, filenames in os.walk(args.work_dir):
            if os.path.basename(dirpath) == "adapter-r8-v5" and \
                    "adapter_model.safetensors" in filenames:
                adapter_dir = dirpath
                break
    if not adapter_dir:
        raise SystemExit("فشل مغلق: محول الجولة 5 (adapter-r8-v5) غير موجود "
                         "في مخرجات canary المنزّلة — راجع kernels_output")
    size = sum(os.path.getsize(os.path.join(adapter_dir, f))
               for f in os.listdir(adapter_dir))
    print(f"المحول موجود: {adapter_dir} ({size / 1024**2:.1f}MB)")

    # 2) مجلد الداتاسيت: ملفات المحول مسطحة (dir_mode=skip — بلا مجلدات فرعية)
    ds_dir = os.path.join(args.work_dir, "dataset")
    if os.path.exists(ds_dir):
        shutil.rmtree(ds_dir)
    os.makedirs(ds_dir)
    for f in sorted(os.listdir(adapter_dir)):
        shutil.copyfile(os.path.join(adapter_dir, f), os.path.join(ds_dir, f))
    # بطاقة الداتاسيت (تُقرأ عند الإدخال: لا أسرار)
    card = {
        "title": "b51 adapter r8 v5 input (private)",
        "id": dataset_ref,
        "licenses": [{"name": "apache-2.0"}],
    }
    with open(os.path.join(ds_dir, "dataset-metadata.json"), "w",
              encoding="utf-8") as f:
        json.dump(card, f, ensure_ascii=False, indent=1)

    # 3) الرفع كداتاسيت خاص (public=False افتراضي) — مع معالجة الوجود المسبق
    print(f"رفع الداتاسيت الخاص {dataset_ref} (public=False)...")
    created = False
    try:
        res = api.dataset_create_new(folder=ds_dir, public=False, quiet=True,
                                    dir_mode="skip")
        print("الاستجابة:", str(res)[:200])
        created = True
    except Exception as e:  # noqa: BLE001
        # الوجود المسبق → إصدار جديد عبر dataset_create_version
        msg = str(e)
        print(f"محاولة الإنشاء: {msg[:200]}")
        if "exists" in msg.lower() or "409" in msg or "conflict" in msg.lower():
            try:
                api.dataset_create_version(folder=ds_dir, quiet=True,
                                           dir_mode="skip")
                print("أُنشئ إصدار جديد من الداتاسيت الموجود")
                created = True
            except Exception as e2:  # noqa: BLE001
                raise SystemExit(f"فشل تحديث الداتاسيت الموجود: {e2}")
        else:
            raise SystemExit(f"فشل رفع الداتاسيت: {e}")
    if not created:
        raise SystemExit("فشل رفع الداتاسيت (لا استجابة)")

    # 4) انتظار جاهزية معالجة الداتاسيت (غير متزامنة على Kaggle)
    deadline = time.time() + args.wait_minutes * 60
    status = None
    while time.time() < deadline:
        try:
            status = api.dataset_status(dataset_ref)
            print(f"حالة الداتاسيت: {status}")
            s = str(status).lower()
            if "ready" in s or "complete" in s:
                break
        except Exception as e:  # noqa: BLE001
            print(f"استعلام الحالة: {e}")
        time.sleep(20)
    print(json.dumps({
        "dataset_ref": dataset_ref,
        "status": str(status),
        "adapter_files": sorted(os.listdir(ds_dir)),
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }, ensure_ascii=False))
    print(f"DATASET_READY={dataset_ref}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
