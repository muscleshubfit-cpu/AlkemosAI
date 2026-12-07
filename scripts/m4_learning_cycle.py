#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 — دورة التعلم المرشحة: تجميع E1 + إشارات استبدال E3 مجمعة، فوق مصادر خطط JSONL.

الخطوة 2-3 من دورة التعلم السبعية (الخطة §4) — محكومة بعقد D-15/D-17 (دفعة 36):
مصادر الخطط مدخلات تجميع E1 حصرًا، والمخرجات bucket/key/payload/sample_size
حصرًا بأرضية ≥ 3، والنواتج «مرشحة» حصرًا: لا تدخل المعرفة العامة (المستوى ب)
إلا عبر بوابة G-K بتوقيع المالك — لا اعتماد تلقائي أبدًا.

E2 (النموذج المرجعي الفردي) خارج هذا الجسر قطعًا (D-15/D-17 + خطة تجميع
المعرفة §5-ب — تصحيح الدفعة 33 النافذ): لا يُنتج من مصادر الخطط في هذا
المسار إطلاقًا — دوال E2 في engine/learning/nutrition.py نقل مرجعي من EVO
لفهم سلوكه وفحصه حصرًا ولا توصل بأي مسار بيانات هنا (اختبار سلبي دائم
في scripts/test_m4_learning_cycle.py يثبت عدم إنتاجها).

المدخل:
  --input   ملف JSONL لصفوف المصادر (شكل NutritionPlanSource):
            {"origin": "plans|meal_plans|external_plans", "approved": bool,
             "goalText": str|null, "content": {...}, "totals": {...}|null}
  --swaps   (اختياري) ملف JSONL لأحداث الاستبدال: {"old": {...}, "new": {...}}
  --out     مسار تقرير المرشحين (الافتراضي: memory/inbox/learning/<تاريخ>-<بصمة8>-candidates.md)

حدود الأمان:
- أداة قراءة-فقط فوق ملفات يعدها المتصل — لا تلمس EVO ولا أي قاعدة بيانات.
- أرضية الصدق على كل المخرجات بلا استثناء (sample_size ≥ 3): عائلات الهدف
  وعدد الوجبات وتكرار الأصناف في engine/learning/nutrition.py، وإشارات
  الاستبدال هنا بالتجميع داخل التشغيل ثم أرضية EVO_SWAP_MIN_COUNT = 3 —
  إشارة من حدث واحد لا تُعرض أبدًا.
- النص الحر (overview/notes/goalText الخام) لا يدول أبدًا — الهدف يصنّف
  حصرًا إلى (fat-loss/muscle-gain/maintain) — مجهولية بالبناء (تدقيق §3).
- أسماء الوجبات لا تخرج من هذه الدورة إطلاقًا (كانت تخرج مع هيكل E2 قبل
  المراجعة التصحيحية للدفعة 36 — أُغلق المسار).

الخروج: 0 نظيف (مع أو بلا مرشحين) · 1 خطأ مدخل.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from engine.learning import nutrition as nut  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent


def _utc_today() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _read_jsonl(path: Path) -> list:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def _bump_swap_signal(table: dict, ref: dict) -> None:
    """تراكم إشارة استبدال واحدة: عدّاد لكل مفتاح مطبّع + صور العرض الخام.

    كل حدث يساهم مرة واحدة لكل صنف (الفرق داخل الحدث مُطبّع ومُزال التكرار
    في diff_food_names) — نفس معنى تراكم merge_swap_payload في EVO لكن داخل
    التشغيل الواحد.
    """
    key = str((ref or {}).get("key") or "").strip()
    if not key:
        return
    raw = str((ref or {}).get("display") or key).strip()
    sig = table.setdefault(key, {"count": 0, "display": {}})
    sig["count"] += 1
    sig["display"][raw] = sig["display"].get(raw, 0) + 1


def _swap_drafts(bucket_name: str, table: dict) -> list:
    """مسودات إشارات صنف واحد (swap_removed/swap_added) — فوق الأرضية حصرًا.

    أرضية EVO_SWAP_MIN_COUNT = 3 أحداث لكل صنف: الإشارة الرقيقة تُحجب ولا
    تُعرض في التقرير أبدًا (عقد D-17-ب: كل المخرجات ≥ 3).
    """
    drafts = []
    for key, sig in table.items():
        if sig["count"] < nut.EVO_SWAP_MIN_COUNT:
            continue
        display = key
        best = -1
        for raw, n in sig["display"].items():
            if n > best:
                best = n
                display = raw
        drafts.append(
            {
                "bucket": bucket_name,
                "key": key,
                "payload": {"count": sig["count"], "display": display},
                "sample_size": sig["count"],
            }
        )
    return drafts


def run_cycle(sources: list, swap_events: list | None = None):
    """تشغيل الدورة فوق المصادر — يعيد (مسودات الأنماط E1، مسودات الاستبدال E3).

    E2 خارج هذا الجسر قطعًا (D-15/D-17 — خطة تجميع المعرفة §5-ب): لا هيكل
    مرجعي فردي ولا أي مخرج من خطة واحدة يُنتج هنا إطلاقًا. كل المخرجات
    bucket/key/payload/sample_size بأرضية ≥ 3.
    """
    drafts = nut.aggregate_nutrition_patterns(sources)
    removed: dict = {}
    added: dict = {}
    for event in swap_events or []:
        diff = nut.diff_food_names(event.get("old"), event.get("new"))
        for ref in diff["removed"]:
            _bump_swap_signal(removed, ref)
        for ref in diff["added"]:
            _bump_swap_signal(added, ref)
    swap_drafts = _swap_drafts("swap_removed", removed) + _swap_drafts("swap_added", added)
    swap_drafts.sort(key=lambda d: (d["bucket"], d["key"]))
    return drafts, swap_drafts


def render_report(input_path: Path, input_sha: str, sources_count: int,
                  drafts: list, swap_drafts: list, generated_at: str) -> str:
    lines = [
        '<div dir="rtl" align="right">',
        "",
        "# دورة تعلم مرشحة — تجميع E1 وإشارات E3 (M4)",
        "",
        f"> مولّد: `scripts/m4_learning_cycle.py` · التاريخ: **{generated_at} (UTC)** · المصادر: **{sources_count} خطة**",
        f"> المدخل: `{input_path.name}` @ sha256 `{input_sha[:16]}…` · الأداة قراءة-فقط ولا تلمس EVO.",
        "> **هذا التقرير «مرشح» حصرًا — لا يدخل المعرفة العامة إلا عبر بوابة G-K بتوقيع المالك — لا اعتماد تلقائي أبدًا.**",
        "> **عقد الجسر (D-15/D-17 — دفعة 36): مصادر الخطط مدخلات تجميع E1 حصرًا — كل المخرجات bucket/key/payload/sample_size بأرضية ≥ 3.**",
        "",
    ]
    if not drafts:
        lines += ["- لا مسودات أنماط: المدخل دون أرضية الصدق (`sample_size ≥ 3`) أو بلا أرقام قابلة للاستخدام — العينة الرقيقة تُحجب ولا تُقدَّم كمعرفة.", ""]
    else:
        lines += [
            "## مسودات الأنماط (E1) — مرشحة لـ G-K",
            "",
            "| الدلو | المفتاح | حجم العينة | الحمولة |",
            "|---|---|---|---|",
        ]
        for d in sorted(drafts, key=lambda x: (x["bucket"], x["key"])):
            payload = json.dumps(d["payload"], ensure_ascii=False)
            lines.append(f"| `{d['bucket']}` | {d['key']} | {d['sample_size']} | `{payload}` |")
        lines.append("")
    lines += [
        "## النموذج المرجعي (E2) — خارج هذا الجسر قطعًا",
        "",
        "- **لا يُنتج من مصادر الخطط في هذا المسار إطلاقًا** (المراجعة التصحيحية للدفعة 36): D-15/D-17 تقصر مصادر الخطط على مدخلات تجميع E1 حصرًا، وخطة تجميع المعرفة §5-ب تُبقي E2 exemplar خارج الجسر حتى تحقق مستقل + إثبات حقوق + أساس موافقة + قرار مالك صريح.",
        "- عينة واحدة (sample_size = 1) ليست مجهولة الهوية ولا خالية من مخاطر إعادة التعرف بلا إثبات مستقل (تصحيح الدفعة 33 النافذ) — لذلك لا يعرض هذا التقرير أي هيكل مرجعي ولا أي محتوى من خطة فردية.",
        "",
    ]
    if swap_drafts:
        lines += [
            "## إشارات الاستبدال (E3) — مرشحة بأرضية ≥ 3 أحداث لكل صنف",
            "",
            "| الدلو | المفتاح | عدد الأحداث | الحمولة |",
            "|---|---|---|---|",
        ]
        for d in swap_drafts:
            payload = json.dumps(d["payload"], ensure_ascii=False)
            lines.append(f"| `{d['bucket']}` | {d['key']} | {d['sample_size']} | `{payload}` |")
        lines += [
            "",
            "*ما دون أرضية الاستبدال (3 أحداث لكل صنف) حُجب من هذا الجدول — لا تُعرض إشارة من حدث واحد أبدًا.*",
            "",
        ]
    else:
        lines += ["## إشارات الاستبدال (E3)", "", "- لا إشارة تجتاز الأرضية (≥ 3 أحداث لكل صنف) — الإشارات الرقيقة تُحجب ولا تُقدَّم كمعرفة.", ""]
    lines += [
        "---",
        "",
        "*أرضية الصدق محكومة داخل الوحدات النقية والأداة: كل مخرجات هذه الدورة (أنماط E1 وإشارات E3) دون 3 خطط/أحداث حُجبت تلقائيًا من هذا التقرير — وE2 خارج هذا الجسر قطعًا (D-15/D-17).*",
        "",
        "</div>",
        "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="دورة التعلم المرشحة (E1+E3 المجمع) — مرشحون فقط")
    parser.add_argument("--input", required=True, help="ملف JSONL لمصادر الخطط")
    parser.add_argument("--swaps", default=None, help="ملف JSONL اختياري لأحداث الاستبدال")
    parser.add_argument("--out", default=None, help="مسار تقرير المرشحين")
    args = parser.parse_args(argv)

    input_path = Path(args.input)
    if not input_path.is_file():
        print(f"خطأ: ملف المدخل غير موجود: {input_path}", file=sys.stderr)
        return 1
    sources = _read_jsonl(input_path)
    swap_events = _read_jsonl(Path(args.swaps)) if args.swaps else []
    input_sha = hashlib.sha256(input_path.read_bytes()).hexdigest()
    generated_at = _utc_today()

    drafts, swap_drafts = run_cycle(sources, swap_events)

    if args.out:
        out_path = Path(args.out)
    else:
        inbox = REPO_ROOT / "memory" / "inbox" / "learning"
        inbox.mkdir(parents=True, exist_ok=True)
        out_path = inbox / f"{generated_at}-{input_sha[:8]}-candidates.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        render_report(input_path, input_sha, len(sources), drafts, swap_drafts, generated_at),
        encoding="utf-8",
    )
    print(f"دورة التعلم المرشحة: {len(sources)} مصدرًا → {len(drafts)} مسودة أنماط · "
          f"{len(swap_drafts)} إشارة استبدال تجتاز الأرضية · لا مخرجات E2 (خارج الجسر قطعًا)")
    print(f"التقرير (مرشح فقط): {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
