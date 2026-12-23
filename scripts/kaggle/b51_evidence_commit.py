#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# b51_evidence_commit.py — التزام أدلة تجارب الدفعة 51: فاشل-مغلق بلا فقد
# =============================================================================
# (دفعة 51) مشتق من نمط m3_evidence_commit.py الدائم (دفعة 31) بنفس القوانين،
# لأدلة نواة التجارب المسطحة (b51-*.json/jsonl من مخرجات النواة):
#   1) جمع الأدلة النصية من مخرجات النواة إلى evaluation/results/b51/.
#   2) غياب دليل هذا التشغيل: فشل مغلق إذا كانت النواة ناجحة (فقدان أدلة
#      تشغيل ناجح لا يكون أخضر) وتحذير + خروج 0 إذا كانت فاشلة أصلًا
#      (بوابة الختام تحمرّ البناء — لا ازدواج أحكام).
#   3) الالتزام ثم الدفع بإعادة محاولة محدودة: fetch + rebase بحل التعارض
#      لصالح أدلتنا الجديدة (-X theirs) ثم دفع صريح HEAD:main.
#   4) استنفاد المحاولات = فشل صريح + رقعة احتياطية كاملة داخل مخرجات
#      النواة (تلتقطها artifact) — لا فقد أدلة أي تشغيل أبدًا.
#
# الاستخدام (داخل سير b51-mitigation-probe.yml — المدخلات عبر وسيطات لا قالبيًا):
#   python3 scripts/kaggle/b51_evidence_commit.py \
#     --out-dir evaluation/results/b51 --kernel-out /tmp/kernel-out \
#     --kernel-outcome "${KERNEL_OUTCOME}" [--max-retries 5]
# =============================================================================
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

EVIDENCE_JSON = "b51-mitigation-evidence.json"
COMMIT_MESSAGE = (
    "b51(آلي — قناة Kaggle، دفعة 51 — تجارب التخفيفات المحدودة): أدلة نواة "
    "b51-mitigation-probe — قياس تخفيفات الاستدلال على محول الجولة 5 المرفوض "
    "(أذرع raw/mitigated/langdir + طبقة التأريض الحسابي عند الاستدلال) ومسبار "
    "VRAM A/B (خطة إصلاح C7 {0:10.25, 1:8.75}GiB مقابل auto الخام) على مزيج "
    "v0.5-grounded — سقوف زمنية صارمة بلا تدريب كامل، أمر المالك، بلا أسرار")


def sh(cmd, cwd=None, check=True, capture=False):
    r = subprocess.run(cmd, cwd=cwd, check=False, text=True,
                       capture_output=capture)
    if check and r.returncode != 0:
        print(f"::warning::فشل الأمر ({r.returncode}): {' '.join(map(str, cmd))}"
              + (f" — {(r.stderr or '').strip()[:300]}" if r.stderr else ""), flush=True)
    return r


def collect_evidence(out_dir, kernel_out):
    """جمع الأدلة المسطحة لهذه التجربة من مخرجات النواة — يعيد أسماء المجموعة.

    (دفعة 51 — تشغيل 2): kernels_output ينزل مخرجات النواة ببنية مجلد العمل
    نفسها — ملفات النواة تحت kernel_out/b51-out/ (تشغيل B51 الأول فُقد
    الالتزام لأن البحث كان مسطحًا) بينما ملفات المنسق في جذر kernel_out.
    يُبحث في الموقعين (توافق كامل)."""
    copied = []
    if not kernel_out or not os.path.isdir(kernel_out):
        return copied
    for name in (EVIDENCE_JSON, "b51-rows-raw.jsonl", "b51-rows-mitigated.jsonl",
                 "b51-rows-langdir.jsonl", "b51-overlay-reports.json",
                 "b51-quota-gate.json", "kaggle-run-evidence-b51.json"):
        for sub in ("", "b51-out"):
            src = os.path.join(kernel_out, sub, name)
            if os.path.isfile(src):
                os.makedirs(out_dir, exist_ok=True)
                shutil.copyfile(src, os.path.join(out_dir, name))
                copied.append(name)
                break
    return copied


def backup_unpushed(repo, backup_dir, base="origin/main"):
    os.makedirs(backup_dir, exist_ok=True)
    sh(["git", "format-patch", "--always", "-o", backup_dir,
        f"{base}..HEAD"], cwd=repo, check=False)
    return [f for f in sorted(os.listdir(backup_dir))
            if f.endswith(".patch")] if os.path.isdir(backup_dir) else []


def push_with_retry(repo, remote, branch, max_retries, retry_sleep, backup_dir):
    """الدفع بإعادة محاولة محدودة — الفشل بعد الاستنفاد صريح (لا ابتلاع)."""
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
            print(f"[محاولة {attempt}/{max_retries}] {last_err} — إجهاض وإعادة", flush=True)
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
              f"{last_err} — نسخة احتياطية: {backup_files}", flush=True)
    return pushed, last_err, backup_files


def main():
    ap = argparse.ArgumentParser(description="التزام أدلة تجارب الدفعة 51")
    ap.add_argument("--out-dir", default="evaluation/results/b51")
    ap.add_argument("--kernel-out", default="/tmp/kernel-out")
    ap.add_argument("--kernel-outcome", default="",
                    choices=("", "success", "failure", "cancelled", "skipped"))
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--max-retries", type=int, default=5)
    ap.add_argument("--retry-sleep", type=float, default=20.0)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--commit-message", default=COMMIT_MESSAGE)
    args = ap.parse_args()

    collected = collect_evidence(args.out_dir, args.kernel_out)
    fresh_evidence = EVIDENCE_JSON in collected
    print(f"جُمع {len(collected)} ملف أدلة — دليل هذه التجربة: "
          f"{'نُزّل حديثًا' if fresh_evidence else 'لم يُنزّل'}", flush=True)

    if not fresh_evidence:
        if args.kernel_outcome == "success":
            print("::error::النواة نجحت ولم يُنزّل دليل b51 لهذا التشغيل — فقدان "
                  "أدلة تشغيل ناجح لا يكون أخضر (فشل مغلق — نفس قانون دفعة 31)",
                  flush=True)
            return 1
        print("::warning::لا دليل b51 نُزّل لهذا التشغيل (النواة لم تنجح أصلًا) — "
              "لا التزام؛ بوابة الختام تُبقي البناء أحمر", flush=True)
        return 0

    sh(["git", "config", "user.name", "alkemosai-b51-runner"], cwd=args.repo)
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

    backup_dir = os.path.join(args.kernel_out, "evidence-backup")
    pushed, last_err, backup_files = push_with_retry(
        args.repo, args.remote, args.branch, args.max_retries,
        args.retry_sleep, backup_dir)
    if not pushed:
        print(json.dumps({"pushed": False, "last_error": last_err,
                          "backup_files": backup_files}, ensure_ascii=False),
              flush=True)
        print("::error::فشل دفع أدلة التجربة بعد استنفاد المحاولات — الأدلة "
              "محفوظة في رقعة احتياطية داخل مخرجات النواة (تُرفع artifact) "
              "وفي شجرة العمل — البناء أحمر", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
