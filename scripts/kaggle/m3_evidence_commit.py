#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# m3_evidence_commit.py — التزام أدلة Canary في المستودع: فاشل-مغلق بلا فقد
# =============================================================================
# (دفعة 31 — إصلاح ضعف السير الموثق بدفعة 29 §3: خطوة التزام الأدلة كانت تبتلع
#  فشل الدفع لأن حلقة الإعادة القديمة تنتهي بأمر sleep يعيد 0 فتنجح الخطوة بلا
#  دفع (فُقد توثيق التشغيل 5 كاملًا بتعارض rebase مع 7867c21)، كما لا تعالج
#  تعارضات rebase على ملفات الأدلة التي تحمل الاسم نفسه بين تشغيلين متزامنين.)
#
# المنطق المستخرج حرفيًا من السير إلى هنا (مصدر واحد للحقيقة قابل للاختبار
# محليًا — M3C-T16 يبني مستودعات رملية ويختبر كل حالة):
#   1) جمع الأدلة النصية من مخرجات النواة (الأوزان لا تُلحق بgit — مرجع HF فقط).
#   2) غياب دليل النواة: فشل مغلِق إذا كانت النواة ناجحة (فقدان أدلة تشغيل ناجح
#      لا يجوز أن يكون أخضر) وتحذير + خروج 0 إذا كانت النواة فاشلة أصلًا (بوابة
#      الختام تحمرّ البناء — لا ازدواج أحكام).
#   3) الالتزام ثم الدفع بإعادة محاولة محدودة: fetch + rebase بحل التعارض
#      لصالح أدلتنا الجديدة (-X theirs — في rebase «الخصم» هو التزامنا المعاد
#      وضعه فتفوز أدلة التشغيل الأحدث على الملفات الاسمية المتطابقة) ثم دفع
#      صريح HEAD:main يشتغل من detached HEAD أيضًا.
#   4) استنفاد المحاولات = فشل صريح (خروج 1) + نسخة احتياطية كاملة للأدلة غير
#      المدفوعة (format-patch في مجلد مخرجات النواة فيلتقطها artifact) — لا فقد
#      أدلة أي تشغيل أبدًا: إما في git أو في artifact أو في كليهما.
#
# الاستخدام (داخل سير m3-canary-jais32b.yml — المدخلات عبر env/وسائط لا قالبيًا):
#   python3 scripts/kaggle/m3_evidence_commit.py \
#     --out-dir evaluation/results/m3 --kernel-out /tmp/kernel-out \
#     --kernel-outcome "${KERNEL_OUTCOME}" [--max-retries 5] [--retry-sleep 20]
# =============================================================================
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

EVIDENCE_JSON = "train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json"
TRAINING_LOG = "train-jais-32b-r8-v2-therapeutic-training-log.jsonl"
# (دفعة 44 — تشخيص الجولة 3، التشغيل 50812373188): الثوابت أعلاه أسماء الجلسة
# العلاجية (ج2) المضمّنة تاريخيًا — والجولة 3 (v3) تنتج أسماء مختلفة
# (train-jais-32b-qlora-r8-t4x2-v3.json وtrain-jais-32b-r8-v3-training-log.jsonl)
# فلم يتعرف عليها fresh_evidence أصلًا: تشغيل الجولة 3 جمع 12 ملفًا لكنه لم
# يلتزم (نواة فاشلة = لا التزام بالتصميم)، ولو نجحت النواة لكانت أدلتها
# فُقدت من git بالاسم الأعمى (فشل مغلق كاذب: «النواة نجحت ولم يُنزّل دليل
# canary» مع وجود الدليل نازلًا فعلًا). الإصلاح الأدنى: وسيطا --evidence-json
# و--training-log يمررهما السير بأسماء جولته (الافتراضي = الثوابت التاريخية
# بلا كسر توافق)، وسجل التدريب يجمع بمعامل لا باسم ثابت.
CKPT_POINTER = "ckpt-latest.json"
COMMIT_MESSAGE = (
    "train(M3 آلي — قناة Kaggle، دفعة 36 — الجلسة العلاجية): أدلة التدريب من أساس نظيف لJais-3-32B — "
    "QLoRA NF4 r=8 · سياق 1024 على T4×2 بفصل عمليات مستقلة · مزيج v0.2 المعتمد (سقف فئة 40% + تفكير حقيقي) "
    "· أفق كوزيني مكتمل داخل الجلسة 250 خطوة = حقبة واحدة من عينة 2000 · LR 1e-4 · أساس نظيف (حارس يرفض أي مصدر استئناف) "
    "+ قياس قبل/بعد على العينة الحرجة المجمّدة 20 + M2P-01/M2P-10 + فحصا OOD + مؤشرات حيوية التفكير "
    "+ محول ونقاط تحقق بمستودع الأوزان — سير m3-canary-jais32b، بلا أسرار)")


def sh(cmd, cwd=None, check=True, capture=False):
    """تشغيل أمر git — المخرجات مطبوعة عند الفشل (لا فشل صامت)."""
    r = subprocess.run(cmd, cwd=cwd, check=False, text=True,
                       capture_output=capture)
    if check and r.returncode != 0:
        print(f"::warning::فشل الأمر ({r.returncode}): {' '.join(map(str, cmd))}"
              + (f" — {r.stderr.strip()[:300]}" if r.stderr else ""), flush=True)
    return r


def collect_evidence(out_dir, kernel_out, training_log=None):
    """جمع الأدلة النصية من مخرجات النواة (نفس منطق السير القائم حرفيًا).

    يعيد قائمة «أسماء الملفات المجموعة حديثًا» — البوابة تحتاج تمييز الجمع
    الفعلي هذا التشغيل عن ملف قديم باقٍ في شجرة العمل من تشغيل سابق
    (المستودع يوثق أدلة كل تشغيل باسم ثابت — وجود الملف لا يعني نزول دليل
    هذا التشغيل).

    training_log: اسم ملف سجل التدريب لهذه الجولة (دفعة 44 — كان ثابتًا
    باسم الجلسة العلاجية ج2 فتجاهل سجل أي جولة أخرى)."""
    before_dir = os.path.join(out_dir, "before")
    after_dir = os.path.join(out_dir, "after")
    os.makedirs(before_dir, exist_ok=True)
    os.makedirs(after_dir, exist_ok=True)
    canary_out = os.path.join(kernel_out, "canary-out") if kernel_out else ""
    training_log = training_log or TRAINING_LOG
    copied = []
    if not os.path.isdir(kernel_out or ""):
        return copied
    if os.path.isdir(canary_out):
        # (دفعة 32 — أسماء أدلة الجولة الجديدة train-*: لا تلمس أدلة التشغيلات
        # السابقة (canary-jais-32b-qlora-t4x2-r1.json ورفقاؤها تبقى في الشجرة)
        # — أمر المالك: لا حذف ولا استبدال للأدلة السابقة.)
        for name in sorted(os.listdir(canary_out)):
            if (os.path.isfile(os.path.join(canary_out, name))
                    and ((name.startswith("train-") and name.endswith(".json"))
                         or name == training_log or name == CKPT_POINTER)):
                shutil.copyfile(os.path.join(canary_out, name),
                                os.path.join(out_dir, name))
                copied.append(name)
        for side in ("before", "after"):
            src = os.path.join(canary_out, side)
            if os.path.isdir(src):
                for name in sorted(os.listdir(src)):
                    if name.endswith(".jsonl") or name.endswith("-summary.json"):
                        dst_dir = before_dir if side == "before" else after_dir
                        shutil.copyfile(os.path.join(src, name),
                                        os.path.join(dst_dir, name))
                        copied.append(f"{side}/{name}")
    for src_name, dst_name in (
            ("kaggle-run-evidence.json", "kaggle-run-evidence-train-v1.json"),
            ("hf-upload.json", "hf-upload-train-v1.json"),
            # (دفعة 49 — بطاقة محول الجولة 5 كما كانت بطاقات الجولات السابقة
            # توثق في شجرة الأدلة) — الأدلة الاسمية الثابتة للجولات القديمة
            # باقية بلا مساس (adapter-r8-adapter-config.json و
            # adapter-r8-therapeutic-adapter-config.json و
            # adapter-r8-v4-adapter-config.json).
            ("canary-out/adapter-r8-v5/adapter_config.json",
             "adapter-r8-v5-adapter-config.json"),
            ("canary-out/adapter-r8-v4/adapter_config.json",
             "adapter-r8-v4-adapter-config.json"),
            ("canary-out/adapter-r8-therapeutic/adapter_config.json",
             "adapter-r8-therapeutic-adapter-config.json")):
        src = os.path.join(kernel_out, src_name)
        if os.path.isfile(src):
            shutil.copyfile(src, os.path.join(out_dir, dst_name))
            copied.append(dst_name)
    return copied


def backup_unpushed(repo, backup_dir, base="origin/main"):
    """نسخة احتياطية كاملة للأدلة غير المدفوعة — لا فقد أدلة أي تشغيل.

    يكتب رقعة (format-patch) لكل التزاماتنا بعد نقطة ال base في مجلد النسخة
    الاحتياطية (داخل مخرجات النواة فيلتقطها artifact) ويعيد قائمة الملفات."""
    os.makedirs(backup_dir, exist_ok=True)
    sh(["git", "format-patch", "--always", "-o", backup_dir,
        f"{base}..HEAD"], cwd=repo, check=False)
    return [f for f in sorted(os.listdir(backup_dir))
            if f.endswith(".patch")] if os.path.isdir(backup_dir) else []


def push_with_retry(repo, remote, branch, max_retries, retry_sleep,
                     backup_dir):
    """الدفع بإعادة محاولة محدودة — الفشل بعد الاستنفاد صريح (لا ابتلاع).

    كل محاولة: fetch ← rebase بحل تعارض أدلتنا لصالح الجديد (-X theirs) ←
    دفع صريح HEAD:branch (يشتغل من detached HEAD). فشل rebase يُجهض ويعاد (لا
    يعلق المستودع في حالة rebase). الاستنفاد = نسخة احتياطية + إعادة (False, reason, files)."""
    pushed = False
    last_err = ""
    backup_files = []
    for attempt in range(1, max_retries + 1):
        r_fetch = sh(["git", "fetch", remote, branch],
                     cwd=repo, check=False, capture=True)
        if r_fetch.returncode != 0:
            last_err = f"fetch فشل: {(r_fetch.stderr or '').strip()[:200]}"
            print(f"[محاولة {attempt}/{max_retries}] {last_err}", flush=True)
            time.sleep(retry_sleep)
            continue
        r_rebase = sh(["git", "rebase", "-X", "theirs", f"{remote}/{branch}"],
                      cwd=repo, check=False, capture=True)
        if r_rebase.returncode != 0:
            last_err = f"rebase فشل: {(r_rebase.stderr or '').strip()[:200]}"
            print(f"[محاولة {attempt}/{max_retries}] {last_err} — إجهاض وإعادة",
                  flush=True)
            sh(["git", "rebase", "--abort"], cwd=repo, check=False, capture=True)
            time.sleep(retry_sleep)
            continue
        r_push = sh(["git", "push", remote, f"HEAD:{branch}"],
                    cwd=repo, check=False, capture=True)
        if r_push.returncode == 0:
            pushed = True
            print(f"نجح الدفع في المحاولة {attempt}/{max_retries}", flush=True)
            break
        last_err = f"push فشل: {(r_push.stderr or '').strip()[:200]}"
        print(f"[محاولة {attempt}/{max_retries}] {last_err}", flush=True)
        time.sleep(retry_sleep)
    if not pushed:
        backup_files = backup_unpushed(repo, backup_dir)
        print(f"::error::استنفدت محاولات الدفع ({max_retries}) — آخر خطأ: "
              f"{last_err} — نسخة احتياطية للأدلة غير المدفوعة: {backup_files}",
              flush=True)
    return pushed, last_err, backup_files


def main():
    ap = argparse.ArgumentParser(
        description="التزام أدلة Canary: فاشل-مغلق بلا فقد (دفعة 31)")
    ap.add_argument("--out-dir", default="evaluation/results/m3")
    ap.add_argument("--kernel-out", default="/tmp/kernel-out")
    ap.add_argument("--kernel-outcome", default="",
                    choices=("", "success", "failure", "cancelled", "skipped"),
                    help="مآل خطوة النواة من السير")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--max-retries", type=int, default=5)
    ap.add_argument("--retry-sleep", type=float, default=20.0,
                    help="ثوانٍ النوم بين المحاولات (تُصغَّر في الاختبار المحلي)")
    ap.add_argument("--repo", default=".", help="مجلد عمل git (جذر المستودع)")
    ap.add_argument("--commit-message", default=COMMIT_MESSAGE)
    # (دفعة 44 — تشخيص الجولة 3، التشغيل 50812373188): أسماء أدلة الجولة
    # قابلة للتمرير بدل الثوابت التاريخية (ج2) — السير يمرر أسماء جولته فلا
    # تُفقد أدلة أي جولة ناجحة بالاسم الأعمى (فشل الجولة 3 كشف الثابت).
    # الافتراضي = الثوابت التاريخية (توافق خلفي كامل).
    ap.add_argument("--evidence-json", default=EVIDENCE_JSON,
                    help="اسم ملف دليل النواة لهذه الجولة (train-*.json)")
    ap.add_argument("--training-log", default=TRAINING_LOG,
                    help="اسم ملف سجل التدريب لهذه الجولة")
    args = ap.parse_args()

    # 1) جمع الأدلة (منطق السير القائم حرفيًا) — الفارق الجوهري: البوابة تحكم
    # على «الجمع الفعلي هذا التشغيل» لا على وجود ملف قديم باقٍ في شجرة العمل
    # من تشغيل سابق (المستودع يوثق الأدلة باسم ثابت — وجود الملف لا يعني
    # نزول دليل هذا التشغيل)
    collected = collect_evidence(args.out_dir, args.kernel_out,
                                 training_log=args.training_log)
    evidence_file = os.path.join(args.out_dir, args.evidence_json)
    fresh_evidence = args.evidence_json in collected
    print(f"جُمع {len(collected)} ملف أدلة — دليل هذا التشغيل: "
          f"{'نُزّل حديثًا' if fresh_evidence else 'لم يُنزّل (الباقي في الشجرة قديم إن وُجد)'}",
          flush=True)

    # 2) غياب دليل هذا التشغيل: فقدان أدلة تشغيل «ناجح» = فشل مغلق لا نجاح
    # أخضر — ملف قديم باقٍ في شجرة العمل ليس دليلًا لهذا التشغيل
    if not fresh_evidence:
        if args.kernel_outcome == "success":
            print("::error::النواة نجحت ولم يُنزّل دليل canary لهذا التشغيل — "
                  "فقدان أدلة تشغيل ناجح لا يكون أخضر (فشل مغلق — دفعة 31؛ "
                  "أي ملف باقٍ في شجرة العمل من تشغيل سابق لا يعتبر دليلًا)",
                  flush=True)
            return 1
        print("::warning::لا دليل canary نُزّل لهذا التشغيل (النواة لم تنجح "
              "أصلًا — انظر خطوة kernel) — لا التزام؛ بوابة الختام تُبقي "
              "البناء أحمر", flush=True)
        return 0

    # 3) الالتزام (لا التزام فارغًا)
    sh(["git", "config", "user.name", "alkemosai-m3-canary-runner"], cwd=args.repo)
    sh(["git", "config", "user.email", "runner@alkemosai.local"], cwd=args.repo)
    sh(["git", "add", args.out_dir], cwd=args.repo)
    r_cached = sh(["git", "diff", "--cached", "--quiet"], cwd=args.repo, capture=True)
    if r_cached.returncode == 0:
        print("لا تغييرات مرحّلة بعد الجمع — الدليل سبق التزامه", flush=True)
    else:
        r_commit = sh(["git", "commit", "-m", args.commit_message], cwd=args.repo)
        if r_commit.returncode != 0:
            print("::error::فشل الالتزام نفسه — راجع حالة المستودع", flush=True)
            return 1

    # 4) الدفع بإعادة محاولة محدودة — الاستنفاد فشل صريح + نسخة احتياطية
    backup_dir = os.path.join(args.kernel_out, "evidence-backup")
    pushed, last_err, backup_files = push_with_retry(
        args.repo, args.remote, args.branch, args.max_retries,
        args.retry_sleep, backup_dir)
    if not pushed:
        print(json.dumps({
            "pushed": False, "last_error": last_err,
            "backup_dir": "kernel-out/evidence-backup",
            "backup_files": backup_files,
        }, ensure_ascii=False), flush=True)
        print("::error::فشل دفع أدلة التشغيل بعد استنفاد المحاولات — الأدلة "
              "محفوظة في رقعة احتياطية داخل مخرجات النواة (تُرفع artifact) "
              "وفي شجرة العمل — البناء أحمر (دفعة 31: فشل الدفع ليس نجاحًا)",
              flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
