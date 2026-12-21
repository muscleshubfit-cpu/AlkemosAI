#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# t3_evidence_commit.py — التزام أدلة T3: فاشل-مغلق بلا فقد (دفعة 40 · دفعة 41)
# =============================================================================
# نفس قانون m3_evidence_commit.py (دفعة 31 — لا ابتلاع فشل الدفع ولا فقد أدلة):
#   1) جمع الأدلة النصية من مخرجات نواة T3 (دليل الجلسة + نتائج البطارية/المجسات
#      وملخصاتها + إيصال الحصة والبوابة) إلى evaluation/results/m3/t3/ — الأوزان
#      لا تمر هنا أصلًا (استدلال قياس لا تدريب).
#   2) غياب دليل هذا التشغيل: فقدان أدلة تشغيل «ناجح» فشل مغلق (خروج 1) — وإن
#      كانت النواة فاشلة أصلًا فتحذير وخروج 0 والبوابة الختامية تحمرّ البناء.
#   3) (دفعة 41 — أمر المالك: «احفظ النتائج الجزئية وبصماتها وحالة التقدم
#      باستمرار مع دعم الاستئناف دون إعادة الحالات المكتملة. لا تحذف أو تستبدل
#      أي نتائج سابقة»): نتائج jsonl تُدمج بالمعرف — الملتزم سابقًا يفوز عند
#      التكرار والجديد يُضاف (لا حذف ولا استبدال)، ويُكتب ملف تقدم
#      t3-progress.json ببصمة sha256 لكل سجل (بصمات الحالات) وأعداد كل ذراع
#      واكتمالها — الاستئناف يبذر من الملتزم فيعيد فقط الناقص.
#   4) (دفعة 41 — أمر المالك: «لا تدّعِ اكتمال التقييم أو المقارنة قبل اكتمال
#      جميع الحالات والذراعين»): المقارنة المقترنة الكاملة (t3-full) لا تُولد
#      إلا باكتمال الذراعين فعلًا (162 بطارية + 14 مجسًا لكل ذراع) — وجود
#      الملفين وحده لا يكفي (comparison_ready).
#   5) الالتزام ثم الدفع بإعادة محاولة محدودة (fetch + rebase -X theirs + دفع
#      صريح) — الاستنفاد فشل صريح + نسخة احتياطية (format-patch) في مخرجات
#      النواة يلتقطها artifact (يعاد استخدام push_with_retry المعتمد حرفيًا).
# =============================================================================
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from m3_evidence_commit import sh, push_with_retry  # noqa: E402  (المصدر المعتمد — دفعة 31)

COMMIT_MESSAGE_STEM = (
    "eval(T3 آلي — قناة Kaggle، دفعة 41): أدلة تقييم Jais-3-32B — "
    "الذراع {arm} — نتائج جزئية/كاملة مدموجة بالمعرف (لا حذف ولا استبدال) "
    "مع بصمات الحالات وحالة التقدم وإيصال الحصة وخطة البوابة الحية "
    "(وحدة العمل المفيدة + ميزانية التشغيل) — سير t3-full-eval-jais32b، بلا أسرار)")

# (دفعة 42 — قانون عدم استبدال أدلة T3 السابقة) أسماء جولة 3: وسم t3v3
# لا يتصادم مع أدلة t3 جولة 2 المحفوظة في evaluation/results/m3/t3/ (162+14
# والالتزامان 5fc4edc/42c9960 والمقارنة t3-full — كلها باقية لم تُمس).
BATTERY_STEM = "m2-battery-full-162-t3v3-{arm}.jsonl"
PROBES_STEM = "m2-probes-t3v3-{arm}.jsonl"
N_BATTERY_TARGET = 162
N_PROBES_TARGET = 14


def count_jsonl(path):
    if not os.path.isfile(path):
        return 0
    return sum(1 for l in open(path, encoding="utf-8") if l.strip())


def merge_jsonl_by_id(dst_path, src_path):
    """دمج نتائج جلسة جديدة فوق الملتزم السابق — بلا حذف ولا استبدال (دفعة 41).

    السجلات الملتزمة سابقًا تفوز عند تكرار المعرف (لا تُستبدل أبدًا — أمر
    المالك)، والمعرفات الجديدة فقط تُضاف بترتيب قدومها من ملف الجلسة.
    يعيد ملخصًا حتميًا قابلًا للتدقيق: {kept, added_ids, src_n, dst_n_after}."""
    kept_lines, seen = [], set()
    if os.path.exists(dst_path):
        for l in open(dst_path, encoding="utf-8"):
            if not l.strip():
                continue
            kept_lines.append(l)
            try:
                seen.add(json.loads(l)["id"])
            except Exception:  # noqa: BLE001 — سجل تالف يبقى محفوظًا كما هو (لا فقد)
                pass
    added = []
    if os.path.exists(src_path):
        for l in open(src_path, encoding="utf-8"):
            if not l.strip():
                continue
            try:
                rid = json.loads(l)["id"]
            except Exception:  # noqa: BLE001
                kept_lines.append(l)
                continue
            if rid not in seen:
                kept_lines.append(l)
                seen.add(rid)
                added.append(rid)
    with open(dst_path, "w", encoding="utf-8") as f:
        f.writelines(kept_lines)
    return {"kept": len(kept_lines) - len(added), "added_ids": added,
            "src_n": count_jsonl(src_path), "dst_n_after": len(kept_lines)}


def record_fingerprints(path):
    """بصمات الحالات (دفعة 41): sha256 لكل سجل (بسطره الحرفي) مع معرفه —
    حتمية كاملة، تثبت سلامة كل حالة عبر الجلسات (برهان عدم التلاعب)."""
    fps = []
    if os.path.exists(path):
        for l in open(path, encoding="utf-8"):
            if not l.strip():
                continue
            try:
                rid = json.loads(l)["id"]
            except Exception:  # noqa: BLE001
                rid = None
            fps.append({"id": rid,
                        "sha256": hashlib.sha256(l.encode("utf-8")).hexdigest()})
    return fps


def file_sha256(path):
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def comparison_ready(out_dir):
    """لا مقارنة كاملة قبل اكتمال الذراعين فعلًا (دفعة 41 — أمر المالك): وجود
    الملفات وحده لا يكفي — 162 بطارية + 14 مجسًا لكل ذراع بشهادة العدّ الفعلي."""
    for arm in ("base", "adapter"):
        if count_jsonl(os.path.join(out_dir, BATTERY_STEM.format(arm=arm))) != N_BATTERY_TARGET:
            return False
        if count_jsonl(os.path.join(out_dir, PROBES_STEM.format(arm=arm))) != N_PROBES_TARGET:
            return False
    return True


def write_progress(out_dir):
    """حالة التقدم الدائمة (دفعة 41): أعداد كل ذراع وبصمات كل حالة واكتمالها
    وحكم المقارنة — يُكتب بعد كل جمع فيبقى المستودع دليلًا حيًا للتقدم."""
    arms = {}
    for arm in ("base", "adapter"):
        bat = os.path.join(out_dir, BATTERY_STEM.format(arm=arm))
        prb = os.path.join(out_dir, PROBES_STEM.format(arm=arm))
        nbat, nprb = count_jsonl(bat), count_jsonl(prb)
        arms[arm] = {
            "battery": {"file": os.path.basename(bat), "n": nbat,
                        "target": N_BATTERY_TARGET, "complete": nbat == N_BATTERY_TARGET,
                        "file_sha256": file_sha256(bat),
                        "case_fingerprints": record_fingerprints(bat)},
            "probes": {"file": os.path.basename(prb), "n": nprb,
                       "target": N_PROBES_TARGET, "complete": nprb == N_PROBES_TARGET,
                       "file_sha256": file_sha256(prb),
                       "case_fingerprints": record_fingerprints(prb)},
        }
    progress = {
        "kernel": "T3 — التقييم الكامل قبل/بعد تدريب Jais-3-32B (دفعة 41 — حالة التقدم)",
        "policy": "استئناف بلا إعادة الحالات المكتملة (الدمج بالمعرف) · لا اكتمال "
                  "للتقييم أو المقارنة قبل الذراعين كاملة (162+14 لكل ذراع)",
        "arms": arms,
        "comparison_ready": comparison_ready(out_dir),
        "utc": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime()),
    }
    with open(os.path.join(out_dir, "t3-progress.json"), "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=1)
    return progress


def collect_evidence_t3(out_dir, kernel_out, arm):
    """جمع أدلة T3 من مخرجات النواة — دمج بلا استبدال للنتائج (دفعة 41).

    يعيد ملخص الملفات المجمعة: {copied: [...], merged: {name: merge_summary}} —
    البوابة تحتاج تمييز الجمع الفعلي عن ملف قديم باقٍ من تشغيل سابق."""
    os.makedirs(out_dir, exist_ok=True)
    t3_out = os.path.join(kernel_out, "t3-out") if kernel_out else ""
    copied, merged = [], {}
    if not kernel_out or not os.path.isdir(kernel_out):
        return {"copied": copied, "merged": merged}
    evid_name = f"t3-full-eval-jais-32b-{arm}.json"
    if os.path.isdir(t3_out):
        for name in sorted(os.listdir(t3_out)):
            src = os.path.join(t3_out, name)
            if not os.path.isfile(src):
                continue
            if name == evid_name or name.endswith("-summary.json") \
                    or name.startswith("t3-baseline") or name == "t3-progress.json":
                # دليل الجلسة يُنسخ فوق القديم (دليل هذا التشغيل)؛ ملخصات جلسة
                # العدّاء تخص جلسة الإنتاج وحدها فتُنسخ كأدلة خام؛ المقارنات
                # السابقة لا تُلمس هنا (تتولد من الملفات المدموجة عند الاكتمال).
                shutil.copyfile(src, os.path.join(out_dir, name))
                copied.append(name)
            elif name.endswith(".jsonl") and name.startswith("m2-"):
                # (دفعة 41) نتائج الحالات تُدمج بالمعرف — لا حذف ولا استبدال
                merged[name] = merge_jsonl_by_id(os.path.join(out_dir, name), src)
            elif name.endswith(".json"):
                shutil.copyfile(src, os.path.join(out_dir, name))
                copied.append(name)
    ev_run = os.path.join(kernel_out, f"kaggle-run-evidence-t3-{arm}.json")
    if os.path.isfile(ev_run):
        shutil.copyfile(ev_run, os.path.join(out_dir, f"kaggle-run-evidence-t3-{arm}.json"))
        copied.append(f"kaggle-run-evidence-t3-{arm}.json")
    return {"copied": copied, "merged": merged}


def main():
    ap = argparse.ArgumentParser(description="التزام أدلة T3: فاشل-مغلق بلا فقد (دفعة 41)")
    ap.add_argument("--repo", default=".", help="مجلد عمل git (جذر المستودع)")
    ap.add_argument("--out-dir", default="evaluation/results/m3/t3-v3")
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
    fresh_evidence = evid_name in collected["copied"]
    print(f"جُمع {len(collected['copied'])} ملف أدلة + دمج {len(collected['merged'])} "
          f"ملف نتائج — دليل هذا التشغيل: "
          f"{'نُزّل حديثًا' if fresh_evidence else 'لم يُنزّل (الباقي قديم إن وُجد)'}", flush=True)
    for name, summary in collected["merged"].items():
        print(f"  [merge] {name}: محفوظ {summary['kept']} + مضاف {len(summary['added_ids'])} "
              f"(الجلسة {summary['src_n']}) → المجموع {summary['dst_n_after']}", flush=True)

    if not fresh_evidence:
        if args.kernel_outcome == "success":
            print("::error::النواة نجحت ولم يُنزّل دليل T3 لهذا التشغيل — فقدان "
                  "أدلة تشغيل ناجح لا يكون أخضر (فشل مغلق — نفس قانون دفعة 31)",
                  flush=True)
            return 1
        print("::warning::لا دليل T3 نُزّل لهذا التشغيل (النواة لم تنجح أصلًا أو "
              "منعتها بوابة الحصة) — لا التزام؛ بوابة الختام تحمرّ البناء", flush=True)
        return 0

    # (دفعة 41) حالة التقدم + بصمات الحالات — تُكتب بعد كل جمع ناجح (دليل حي)
    progress = write_progress(args.out_dir)
    for arm, st in progress["arms"].items():
        print(f"  [progress] {arm}: بطارية {st['battery']['n']}/{N_BATTERY_TARGET} · "
              f"مجسات {st['probes']['n']}/{N_PROBES_TARGET}", flush=True)

    # المقارنة المقترنة الكاملة تتجدد فقط باكتمال الذراعين فعليًا (162+14 لكل
    # ذراع) — لا ادعاء اكتمال قبل ذلك (أمر المالك دفعة 41)
    #
    # (دفعة 41 — استكمال: برهان التشغيل الفعلي لا محاكاة) توليد t3-full الآلي
    # الأول (التزام 42c9960) استُدعي بلا ملخصي القياس فخرج جدول العدالة «—»
    # (fairness من ملخصي العدّاء: القناة/الوسم والنمط وحد الرموز — دعم موجود
    # في الأداة واختبار T3C-T10 يستعمله) — الإصلاح من الجذر: تمرير ملخصَي
    # البطارية الملتزمين بجوار النتائج (نمط -summary.json المعياري للعدّاء).
    if comparison_ready(args.out_dir):
        r = subprocess.run([sys.executable,
                           os.path.join(args.repo, "scripts", "t3_paired_comparison.py"),
                           "--battery-base", os.path.join(args.out_dir, BATTERY_STEM.format(arm="base")),
                           "--battery-adapter", os.path.join(args.out_dir, BATTERY_STEM.format(arm="adapter")),
                           "--battery-base-summary",
                           os.path.join(args.out_dir,
                                       BATTERY_STEM.format(arm="base").replace(".jsonl", "-summary.json")),
                           "--battery-adapter-summary",
                           os.path.join(args.out_dir,
                                       BATTERY_STEM.format(arm="adapter").replace(".jsonl", "-summary.json")),
                           "--probes-base", os.path.join(args.out_dir, PROBES_STEM.format(arm="base")),
                           "--probes-adapter", os.path.join(args.out_dir, PROBES_STEM.format(arm="adapter")),
                           "--out-dir", args.out_dir, "--label", "t3-v3"],
                          cwd=args.repo, check=False)
        if r.returncode != 0:
            print("::error::فشل توليد المقارنة المقترنة الكاملة (فشل مغلق)", flush=True)
            return 1
        print("تولّد تقرير المقارنة المقترنة الكاملة (t3-v3) — الذراعان مكتملتان "
              "فعليًا (162+14 لكل ذراع)", flush=True)
    else:
        print("المقارنة المقترنة الكاملة لا تتولد بعد — ذراع واحدة على الأقل ناقصة "
              "(لا ادعاء اكتمال قبل الذراعين — أمر المالك دفعة 41)", flush=True)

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
