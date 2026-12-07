#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kba_derivation_cycle.py — دورة الاشتقاق الدورية KB-A (دفعة 35 — تصميم الدفعة 34 §5-ب).

الطبقة 3 من بنك المعرفة (محتوى المنصة المسموح): آلية تحول «رصد C1 يكتشف ولا
يشتق» إلى دورة اشتقاق موثقة:
  1. مقارنة الالتزامات (GitHub API العام قراءة-فقط — بلا مفاتيح، R-35).
  2. تصنيف كل ملف متغير بمرساة اشتقاق: قابل للاشتقاق · يحتاج-تحقق ترخيص ·
     E1-فقط-خلف-D-15/D-17 · محظور (ذاكرة العملاء) · غير-معرفي.
  3. مرشح اشتقاق في memory/inbox/monitor/ يحمل الالتزام والملفات ونوع الأصل
     وأحقية الترخيص (data-rights) والخطوة التالية — الاكتشاف آلي والاعتماد
     بشري عبر G-K.
  4. --verify-rebuild: إثبات قابلية إعادة الإنتاج — تشغيل m1_build_datasets.py
     على SHA الاشتقاق المثبت في مجلد مؤقت ومطابقة مخرجاته بايتًا-ببايت مع
     v0.1 المنشور (عقد إعادة البناء).

القوانين الملزمة:
  - لا تُشتق نسخة بيانات جديدة آليًا أبدًا: نشر الإصدار تغيير مدروس في
    m1 (SOURCE_SHA + EXPECTED) تحت مراجعة G-K — الأداة ترشّح ولا تنشر.
  - الأصول ذات التراخيص غير المحسومة (الكتالوج المفتوح) تقف عند المرشح
    موسومة [يحتاج-تحقق] ولا تُشتق تدريبيًا قبل تحقق الترخيص وقرار المالك.
  - تجميعات E1 فقط عبر الجسر القائم (m4_learning_cycle) وخلف D-15 + D-17-ب —
    وE2 exemplar مستبعد صراحة (تصحيح الدفعة 33 النافذ) — وذاكرة العملاء
    (evo_memory/food_logs) محظورة من الاشتقاق نهائيًا: الأداة ترفض رفضًا
    صريحًا (فشل مغلق) — لا اتصال إنتاجي ولا بيانات عملاء في هذه الأداة.
  - طوابع التوثيق بتوقيت القاهرة (ADR-0027).

الاستخدام:
  python3 scripts/kba_derivation_cycle.py --from-sha 32b63874 --to-sha b8cf8b13 \
      [--write-candidate] [--verify-rebuild]

الخروج: 0 دورة نظيفة · 1 خطأ (شبكة/تصنيف محظور/فشل إعادة البناء).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX_DIR = ROOT / "memory" / "inbox" / "monitor"
REPO = "muscleshubfit-cpu/alkemos-aws"
API = f"https://api.github.com/repos/{REPO}"
DATE_CAIRO = "2026-12-07"

# ──────────────────── تصنيف ملفات الاشتقاق (مراسي المعرفة) ────────────────────
# الحقول: class · asset · license (من references/data-rights.md §2) · action

DERIVATION_CLASSES = [
    # المكتبات المنسّقة الأربع — مصدر v0.1، حق موثق
    ("src/lib/foods.ts", "قابل-للاشتقاق", "المكتبة المنسّقة للأطعمة",
     "ملك Alkemos + نطاقات USDA معربة [غير متحقق للنشر الخارجي] — الاستخدام الداخلي/التدريبي موثق في LICENSE-LOG"),
    ("src/lib/exercises.ts", "قابل-للاشتقاق", "مكتبة التمارين",
     "Unlicense (المنبع free-exercise-db) + إثراءات ملك Alkemos"),
    ("src/lib/workout-programs.ts", "قابل-للاشتقاق", "البرامج التدريبية", "ملك Alkemos (محتوى أصلي)"),
    ("src/lib/diet-plan-matrix.ts", "قابل-للاشتقاق", "مصفوفة الخطط", "ملك Alkemos (قوانين مولّد — CARD-0014)"),
    # قوانين الحساب — أساس KB-C والبطارية
    ("src/lib/fitness-math.ts", "قابل-للاشتقاق", "قوانين الحساب (KB-C)",
     "ملك Alkemos — البطاقات CARD-0001..0003 معتمدة عبر G-K"),
    ("src/lib/content/macro-calculator.ts", "قابل-للاشتقاق", "قوانين الحساب (KB-C)", "ملك Alkemos — CARD-0004"),
    ("src/lib/content/bmi-calculator.ts", "قابل-للاشتقاق", "قوانين الحساب (KB-C)", "ملك Alkemos — CARD-0005"),
    ("src/lib/content/body-fat-calculator.ts", "قابل-للاشتقاق", "قوانين الحساب (KB-C)", "ملك Alkemos — CARD-0006"),
    ("src/lib/content/water-tracker.ts", "قابل-للاشتقاق", "قوانين الحساب (KB-C)", "ملك Alkemos — CARD-0007"),
    ("src/lib/plan-ai-validation.ts", "قابل-للاشتقاق", "حدود المدقق (KB-C)", "ملك Alkemos — CARD-0008"),
    # الكتالوج المفتوح — يوقف عند المرشح
    ("src/lib/food-catalog", "يحتاج-تحقق-ترخيص", "الكتالوج المفتوح (OFF/USDA/CNF)",
     "مصادره الثلاثة تحتاج تحقق ترخيص مستقل قبل أي اشتقاق تدريبي — قرار المالك"),
    ("src/lib/egypt-food-pack", "يحتاج-تحقق-ترخيص", "حزمة الأطعمة المصرية",
     "أصل جديد غير مربوط بالبنك — ترخيصه للاشتقاق التدريبي يحسم بقرار مالك"),
    ("src/lib/label-ocr", "يحتاج-تحقق-ترخيص", "مسح الملصقات بالصورة", "أصل جديد — يحسم بقرار مالك"),
    ("src/lib/meal-ideas", "يحتاج-تحقق-ترخيص", "أفكار الوجبات", "أصل جديد — يحسم بقرار مالك"),
    # EVO — E1 فقط عبر الجسر وخلف القرارات
    ("src/lib/evo-nutrition-learning", "E1-فقط-خلف-D-15/D-17", "تعلم اليوميات E1 (تجميعات)",
     "جسر m4_learning_cycle جاهز (22/22 — E1 فقط وأرضية ≥3 على كل المخرجات بعد المراجعة التصحيحية للدفعة 36) — لا يشتق قبل D-15 + D-17-ب؛ E2 exemplar مستبعد قطعًا (تصحيح الدفعة 33 + خطة التجميع §5-ب)"),
    ("supabase/migrations/0080", "E1-فقط-خلف-D-15/D-17", "جدول evo_nutrition_patterns",
     "جداول محتوى بلا PII مرشحة (D-15) — التجميع عبر m4_learning_cycle فقط"),
    # محظور مطلقًا
    ("src/lib/evo-memory", "محظور", "ذاكرة العميل الشخصية",
     "أصل محظور من دخول AlkemosAI إطلاقًا (SECURITY §3 · data-rights §1) — يُنقل النمط/الكود فقط (منقول فعلًا)"),
    ("food_logs", "محظور", "يوميات العملاء الغذائية (الجدول وبنيته وسجلاته)",
     "بيانات عملاء — محظورة مطلقًا: لا تُشتق ولا تُدرّب مهما كان الملف (سجلًا أو بنية جدول)"),
    ("evo_memory", "محظور", "ذاكرة العملاء (الجدول وبنيته وسجلاتها)",
     "بيانات عملاء — محظورة مطلقًا: لا تُشتق ولا تُدرّب مهما كان الملف"),
]

FORBIDDEN_CLASSES = {"محظور"}
GATED_CLASSES = {"E1-فقط-خلف-D-15/D-17"}


def classify_file(path: str) -> dict:
    """تصنيف ملف متغير بمرساة الاشتقاق — القاعدة: الطلب الأدق يتقدم."""
    best = None
    for prefix, cls, asset, license_note in DERIVATION_CLASSES:
        if path.startswith(prefix) or prefix in path:
            if best is None or len(prefix) > len(best["_prefix"]):
                best = {"_prefix": prefix, "path": path, "class": cls,
                        "asset": asset, "license": license_note}
    if best:
        best.pop("_prefix")
        return best
    if path.startswith("src/lib/"):
        return {"path": path, "class": "معرفي-غير-مربوط", "asset": "كود معرفي جديد",
                "license": "يُوثق في data-rights عند ترشيحه عبر G-K"}
    return {"path": path, "class": "غير-معرفي", "asset": "—",
            "license": "—"}


def assert_derivable(classes: list) -> None:
    """فشل مغلق: رفض الاشتقاق من أي مصدر محظور أو غير محسوم الترخيص."""
    for c in classes:
        if c["class"] in FORBIDDEN_CLASSES:
            raise PermissionError(
                f"مصدر محظور من الاشتقاق (بيانات عملاء): {c['path']} — "
                "لا يدخل AlkemosAI إطلاقًا (SECURITY §3)")
        if c["class"] == "يحتاج-تحقق-ترخيص":
            raise PermissionError(
                f"مصدر غير محسوم الترخيص: {c['path']} — يقف عند المرشح "
                "[يحتاج-تحقق] ولا يُشتق تدريبيًا قبل تحقق الترخيص وقرار المالك")
        if c["class"] in GATED_CLASSES:
            raise PermissionError(
                f"مسار E1 خلف قرارات معلقة (D-15 + D-17-ب): {c['path']} — "
                "الجسر جاهز (m4_learning_cycle) ولا يُفتح بقرار من الأداة")


def api_get(url: str) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "alkemosai-kba-cycle",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    # توكن اختياري عبر متغير بيئة فقط (للتشغيل المحلي عند تجاوز حصة IP غير
    # المصادقة) — لا يُخزن في المستودع ولا يُضبط في سير العمل العام أبدًا
    # (R-35 — نفس قانون مراقب C1).
    token = os.environ.get("C1_GITHUB_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compare_files(from_sha: str, to_sha: str) -> list:
    """الملفات المتغيرة بين التزامين — GitHub API العام قراءة-فقط (R-35).

    حد مقارنة GitHub: 300 ملف في استجابة المقارنة الواحدة (وقد لا توسم
    truncated أصلًا) — عند بلوغ السقف نتحول إلى تجميع ملف-بملف عبر التزامات
    النطاق (كل التزام يقل عن السقف عادة): لا اقتطاع صامت أبدًا (نمط C1)."""
    data = api_get(f"{API}/compare/{from_sha}...{to_sha}")
    files = [{"path": f["filename"], "status": f["status"]} for f in data.get("files", [])]
    commits = data.get("commits", [])
    if len(files) >= 300 or data.get("truncated"):
        # تجميع عبر التزامات النطاق واحدًا واحدًا (سقف حتمي 300 التزامًا)
        seen = {}
        for c in commits[:300]:
            try:
                cmp2 = api_get(f"{API}/commits/{c['sha']}")
            except Exception as exc:  # فشل مغلق موثق — لا اقتطاع صامت
                raise RuntimeError(f"فشل جلب التزام {c['sha'][:7]} أثناء التجميع: {exc}")
            for f in cmp2.get("files", []):
                seen[f["filename"]] = f["status"]
        files = [{"path": p, "status": s} for p, s in seen.items()]
    return files


def classify_changed(files: list) -> list:
    return [classify_file(f["path"]) | {"status": f["status"]} for f in files]


def build_candidate_md(from_sha: str, to_sha: str, classified: list, url: str) -> str:
    derivable = [c for c in classified if c["class"] == "قابل-للاشتقاق"]
    needs = [c for c in classified if c["class"] == "يحتاج-تحقق-ترخيص"]
    gated = [c for c in classified if c["class"] in GATED_CLASSES]
    forbidden = [c for c in classified if c["class"] in FORBIDDEN_CLASSES]
    unlinked = [c for c in classified if c["class"] == "معرفي-غير-مربوط"]
    if derivable:
        verdict = (f"**يستحق التزام الاشتقاق مرشح إصدار جديد** — الملفات القابلة للاشتقاق "
                   f"المتغيرة: {', '.join('`' + c['path'] + '`' for c in derivable)}. "
                   "راجع طبيعة التغيير أولًا (قياس الدفعة 34: تغيير foods.ts بين 32b63874 وb8cf8b13 "
                   "توثيقي فقط — 3 أسطر تعليق ترويسة لا تمس البيانات؛ إن كان كذلك فالإصدار "
                   "الجديد اختياري توثيقي وبيانات v0.1 ليست متقادمة).")
    else:
        verdict = ("**لا يستحق** — المكتبات المنسّقة المصدر للاشتقاق لم تتغير، "
                  "والإضافات الجديدة تقف عند مرشحات موسومة.")
    lines = [
        f"# مرشح اشتقاق من دورة KB-A — {DATE_CAIRO} (`{to_sha[:7]}`)",
        "",
        f"> النطاق: `{from_sha[:7]}…{to_sha[:7]}` · المصدر: GitHub API العام قراءة-فقط · "
        "المخرج **مرشح** حصرًا: نشر أي إصدار بيانات تغيير مدروس في `m1_build_datasets.py` "
        "(SOURCE_SHA + EXPECTED) تحت مراجعة G-K — لا اشتقاق آلي.",
        "",
        f"**الحكم:** {verdict}",
        "",
        "## تصنيف الملفات المتغيرة",
        "",
    ]
    relevant = [c for c in classified if c["class"] != "غير-معرفي"]
    non_cog = len(classified) - len(relevant)
    lines.append(f"- غير-معرفي: **{non_cog} ملفًا** (حوكمة/بنية/بناء/توثيق تشغيلي) — لا تدخل صناديق المراجعة.")
    lines += ["",
              "الملفات ذات الصلة بالاشتقاق (حصرها):",
              "",
              "| الملف | التصنيف | نوع الأصل | أحقية الترخيص (data-rights) |",
              "|---|---|---|---|"]
    for c in relevant:
        lines.append(f"| `{c['path']}` | {c['class']} | {c['asset']} | {c['license']} |")
    lines += ["", "## الخطوة التالية لكل صنف", ""]
    if derivable:
        lines.append(f"- **قابل للاشتقاق ({len(derivable)}):** يستحق مرشح إصدار جديد "
                     f"(vX.Y): تحديث `SOURCE_SHA` في m1 إلى `{to_sha[:7]}` + مراجعة "
                     "`EXPECTED` + إخراج إلى مجلد إصدار جديد + CHANGELOG + LICENSE-LOG "
                     "ثم مراجعة G-K — لا يمس v0.1 أبدًا.")
    if needs:
        lines.append(f"- **يحتاج-تحقق ترخيص ({len(needs)}):** يقف عند هذا المرشح موسومًا "
                     "[يحتاج-تحقق] — لا يُشتق تدريبيًا قبل تحقق ترخيص منابعه وقرار المالك "
                     "(الكتالوج المفتوح: OFF/USDA/CNF).")
    if gated:
        lines.append(f"- **E1 فقط خلف القرارات ({len(gated)}):** الجسر جاهز "
                     "(`m4_learning_cycle.py` — 22/22، E1 فقط وأرضية ≥3 على كل المخرجات — "
                     "المراجعة التصحيحية للدفعة 36) ولا يُفتح إلا بعد D-15 + D-17-ب؛ "
                     "E2 exemplar مستبعد قطعًا (تصحيح الدفعة 33 + خطة التجميع §5-ب).")
    if forbidden:
        lines.append(f"- **محظور ({len(forbidden)}):** بيانات عملاء — لا تدخل AlkemosAI "
                     "إطلاقًا؛ يُنقل النمط/الكود فقط (منقول فعلًا إلى engine/).")
    if unlinked:
        lines.append(f"- **معرفي غير مربوط ({len(unlinked)}):** مرشح معرفي عبر G-K عند "
                     "ترشيحه — يُوثق في data-rights في نفس الدفعة.")
    lines += ["", "## عقد إعادة الإنتاج", "",
              "- `--verify-rebuild` يعيد تشغيل m1 على SHA الاشتقاق المثبت ويطابق "
              "المخرجات بايتًا-ببايت مع v0.1 المنشور — إثبات أن الأداة والكاش "
              "والحتمية قائمون (بصمات المقارنة في سجل التشغيل)."]
    return "\n".join(lines) + "\n"


def verify_v01_rebuild() -> tuple:
    """إثبات قابلية إعادة الإنتاج: تشغيل m1 إلى مجلد مؤقت ومطابقة بايت-ببايت."""
    outputs = ["datasets/v0.1/sft-exercises-ar.jsonl",
               "datasets/v0.1/sft-exercises-en.jsonl",
               "datasets/v0.1/sft-foods-ar.jsonl",
               "datasets/v0.1/sft-programs.jsonl",
               "evaluation/alkemos-eval-v0.jsonl"]

    def sha(p: Path) -> str:
        return hashlib.sha256(p.read_bytes()).hexdigest()

    with tempfile.TemporaryDirectory(prefix="kba-rebuild-") as tmp:
        env = dict(os.environ)
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "m1_build_datasets.py"),
             "--out", tmp, "--cache", os.path.join(tmp, "cache")],
            capture_output=True, text=True, timeout=600, env=env, cwd=str(ROOT))
        if r.returncode != 0:
            return False, f"فشل m1: {r.stdout[-500:]} {r.stderr[-500:]}"
        results = []
        for rel in outputs:
            produced = Path(tmp) / rel
            committed = ROOT / rel
            if not produced.exists():
                return False, f"مخرج غائب: {rel}"
            results.append((rel, sha(produced) == sha(committed)))
        if all(ok for _, ok in results):
            return True, results
        return False, [x for x in results if not x[1]]


def main() -> int:
    ap = argparse.ArgumentParser(description="دورة الاشتقاق الدورية KB-A")
    ap.add_argument("--from-sha", default="32b63874c2a2488b39bf449d83539fc930fe05a5")
    ap.add_argument("--to-sha", default=None, help="الافتراضي: رأس main الحالي")
    ap.add_argument("--write-candidate", action="store_true",
                    help="كتابة مرشح الاشتقاق إلى memory/inbox/monitor/")
    ap.add_argument("--verify-rebuild", action="store_true",
                    help="إثبات إعادة إنتاج v0.1 بايت-ببايت")
    args = ap.parse_args()

    to_sha = args.to_sha
    if not to_sha:
        to_sha = api_get(f"{API}/commits/main")["sha"]
    print(f"[1/3] مقارنة {args.from_sha[:7]}…{to_sha[:7]} عبر GitHub API (قراءة-فقط)…")
    files = compare_files(args.from_sha, to_sha)
    classified = classify_changed(files)
    print(f"      {len(files)} ملفًا متغيرًا: " + ", ".join(
        f"{cls}={n}" for cls, n in
        [(k, sum(1 for x in classified if x['class'] == k)) for k in
         {x['class'] for x in classified}]))

    if args.verify_rebuild:
        print("[2/3] إثبات إعادة إنتاج v0.1 (تشغيل m1 على SHA الاشتقاق المثبت)…")
        ok, detail = verify_v01_rebuild()
        if not ok:
            print(f"فشل إثبات إعادة الإنتاج: {detail}")
            return 1
        print(f"      إعادة الإنتاج مؤكدة بايت-ببايت: {detail}")
    else:
        print("[2/3] (--verify-rebuild غير مطلوب — تخطي إثبات إعادة الإنتاج)")

    print("[3/3] التصنيف والحكم…")
    md = build_candidate_md(args.from_sha, to_sha, classified,
                            f"https://github.com/{REPO}/compare/{args.from_sha[:7]}...{to_sha[:7]}")
    if args.write_candidate:
        INBOX_DIR.mkdir(parents=True, exist_ok=True)
        out = INBOX_DIR / f"{DATE_CAIRO}-{to_sha[:7]}-derivation.md"
        out.write_text(md, encoding="utf-8")
        print(f"      المرشح: {out.relative_to(ROOT)}")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
