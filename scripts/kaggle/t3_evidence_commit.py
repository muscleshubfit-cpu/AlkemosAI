#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# t3_evidence_commit.py — التزام أدلة T3: فاشل-مغلق بلا فقد (دفعة 40)
# =============================================================================
# نفس قانون m3_evidence_commit.py (دفعة 31 — لا ابتلاع فشل الدفع ولا فقد أدلة):
#   1) جمع الأدلة النصية من مخرجات نواة T3 (دليل الجلسة + نتائج البطارية/المجسات
#      وملخصاتها + إيصال الحصة والبوابة) إلى evaluation/results/m3/t3/ — الأوزان
#      لا تمر هنا أصلًا (استدلال قياس لا تدريب).
#   2) غياب دليل هذا التشغيل: فقدان أدلة تشغيل «ناجح» فشل مغلق (خروج 1) — وإن
#      كانت النواة فاشلة أصلًا فتحذير وخروج 0 والبوابة الختامية تحمرّ البناء.
#   3) الالتزام ثم الدفع بإعادة محاولة محدودة (fetch + rebase -X theirs + دفع
#      صريح) — الاستنفاد فشل صريح + نسخة احتياطية (format-patch) في مخرجات
#      النواة يلتقطها artifact (يعاد استخدام push_with_retry المعتمد حرفيًا).
#   4) إن توفرت نتائج الذراعين معًا: توليد المقارنة المقترنة الكاملة آليًا
#      (scripts/t3_paired_comparison.py — t3-full) قبل الالتزام فيبقى تقرير
#      المقارنة متزامنًا مع أدلة كل تشغيل.
# =============================================================================
import argparse
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from m3_evidence_commit import sh, push_with_retry  # noqa: E402  (المصدر المعتمد — دفعة 31)

COMMIT_MESSAGE_STEM = (
    "eval(T3 آلي — قناة Kaggle، دفعة 40): أدلة التقييم الكامل قبل/بعد لJais-3-32B — "
    "الذراع {arm} — بطارية 162 كاملة + مجسات المدرب v1.3 الـ14 بنفس البروتوكول "
    "(transformers NF4 على T4×2 · جشع · بطارية 2048/مجسات 2560 · سياق 4096) "
    "مع إيصال الحصة وبوابتها الفاشلة-المغلقة — سير t3-full-eval-jais32b، بلا أسرار)")


def collect_evidence_t3(out_dir, kernel_out, arm):
    """جمع أدلة T3 من مخرجات النواة — يعيد أسماء الملفات المجموعة حديثًا (البوابة
    تحتاج تمييز الجمع الفعلي عن ملف قديم باقٍ في شجرة العمل من تشغيل سابق)."""
    os.makedirs(out_dir, exist_ok=True)
    t3_out = os.path.join(kernel_out, "t3-out") if kernel_out else ""
    copied = []
    if not kernel_out or not os.path.isdir(kernel_out):
        return copied
    evid_name = f"t3-full-eval-jais-32b-{arm}.json"
    if os.path.isdir(t3_out):
        for name in sorted(os.listdir(t3_out)):
            if name.endswith((".json", ".jsonl")) and (name.startswith("m2-")
                                                       or name == evid_name):
                shutil.copyfile(os.path.join(t3_out, name),
                                os.path.join(out_dir, name))
                copied.append(name)
    ev_run = os.path.join(kernel_out, f"kaggle-run-evidence-t3-{arm}.json")
    if os.path.isfile(ev_run):
        shutil.copyfile(ev_run, os.path.join(out_dir, f"kaggle-run-evidence-t3-{arm}.json"))
        copied.append(f"kaggle-run-evidence-t3-{arm}.json")
    return copied


def main():
    ap = argparse.ArgumentParser(description="التزام أدلة T3: فاشل-مغلق بلا فقد (دفعة 40)")
    ap.add_argument("--repo", default=".", help="مجلد عمل git (جذر المستودع)")
    ap.add_argument("--out-dir", default="evaluation/results/m3/t3")
    ap.add_argument("--kernel-out", default="/tmp/kernel-out")
    ap.add_argument("--arm", choices=["base", "adapter"], required=True)
    ap.add_argument("--kernel-outcome", default="",
                    choices=("", "success", "failure", "cancelled", "skipped"))
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--max-retries", type=int, default=5)
    ap.add_argument("--retry-sleep", type=float, default=20.0)
    args = ap.parse_args()

    evid_name = f"t3-full-eval-jais-32b-{args.arm}.json"
    collected = collect_evidence_t3(args.out_dir, args.kernel_out, args.arm)
    fresh_evidence = evid_name in collected
    print(f"جُمع {len(collected)} ملف أدلة — دليل هذا التشغيل: "
          f"{'نُزّل حديثًا' if fresh_evidence else 'لم يُنزّل (الباقي قديم إن وُجد)'}", flush=True)

    if not fresh_evidence:
        if args.kernel_outcome == "success":
            print("::error::النواة نجحت ولم يُنزّل دليل T3 لهذا التشغيل — فقدان "
                  "أدلة تشغيل ناجح لا يكون أخضر (فشل مغلق — نفس قانون دفعة 31)",
                  flush=True)
            return 1
        print("::warning::لا دليل T3 نُزّل لهذا التشغيل (النواة لم تنجح أصلًا أو "
              "منعتها بوابة الحصة) — لا التزام؛ بوابة الختام تحمرّ البناء", flush=True)
        return 0

    # المقارنة المقترنة الكاملة تتجدد إن توفرت الذراعان (t3-full — قواعد b39r)
    bat_b = os.path.join(args.out_dir, "m2-battery-full-162-t3-base.jsonl")
    bat_a = os.path.join(args.out_dir, "m2-battery-full-162-t3-adapter.jsonl")
    if os.path.isfile(bat_b) and os.path.isfile(bat_a):
        r = subprocess.run([sys.executable,
                           os.path.join(args.repo, "scripts", "t3_paired_comparison.py"),
                           "--battery-base", bat_b, "--battery-adapter", bat_a,
                           "--probes-base", os.path.join(args.out_dir, "m2-probes-t3-base.jsonl"),
                           "--probes-adapter", os.path.join(args.out_dir, "m2-probes-t3-adapter.jsonl"),
                           "--out-dir", args.out_dir, "--label", "t3-full"],
                          cwd=args.repo, check=False)
        if r.returncode != 0:
            print("::error::فشل توليد المقارنة المقترنة الكاملة (فشل مغلق)", flush=True)
            return 1
        print("تولّد تقرير المقارنة المقترنة الكاملة (t3-full) — الذراعان مكتملتان", flush=True)

    sh(["git", "config", "user.name", "alkemosai-t3-runner"], cwd=args.repo)
    sh(["git", "config", "user.email", "runner@alkemosai.local"], cwd=args.repo)
    sh(["git", "add", args.out_dir], cwd=args.repo)
    r_cached = sh(["git", "diff", "--cached", "--quiet"], cwd=args.repo, capture=True)
    if r_cached.returncode == 0:
        print("لا تغييرات مرحّلة بعد الجمع — الدليل سبق التزامه", flush=True)
    else:
        r_commit = sh(["git", "commit", "-m",
                       COMMIT_MESSAGE_STEM.format(arm=args.arm)], cwd=args.repo)
        if r_commit.returncode != 0:
            print("::error::فشل الالتزام نفسه — راجع حالة المستودع", flush=True)
            return 1

    backup_dir = os.path.join(args.kernel_out, "evidence-backup")
    pushed, last_err, backup_files = push_with_retry(
        args.repo, args.remote, args.branch, args.max_retries,
        args.retry_sleep, backup_dir)
    if not pushed:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
