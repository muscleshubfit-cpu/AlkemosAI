#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""m3_freeze_critical_sample.py — تجميد العينة الحرجة الموسعة (دفعة 35 — §6-ج من خطة الدفعة 34).

الغرض: سد ثغرة «صفر انحدار لا يُثبت من 4 نقاط» — عينة ثابتة ≥12 حالة من
الحالات الحرجة الـ87 في البطارية، بمعرفات مجمّدة دائمًا تُقاس قبل/بعد في
كل جلسة تدريب قادمة (استمرارية القياس مع الفحوص الأربعة الثابتة:
M2P-01 · M2P-10 · EVAL-v0-001 · EVAL-v0-002 — المجسان ليسا من الـ87).

قاعدة الاختيار (حتمية بالكامل — قابلة لإعادة الحساب من البطارية نفسها):
  1. مرابط الاستمرار: أول حالتين قيستا فعليًا في الدفعة 32 من البطارية
     (EVAL-v0-001 · EVAL-v0-002) — لا ينكسر خط القياس.
  2. أول حالة حرجة لكل (مجموعة × لغة) — تمثيل المجموعات الأربع واللغتين.
  3. أول حالة حرجة لكل مرساة مصدر (source anchor) غير ممثلة — تمثيل كل
     أنواع الحساب/المحتوى (سعرات · ماكروز · BMI · دهن · ماء · أطعمة · خطط ·
     دستور · EVO...).
  4. تكملة بترتيب المعرف حتى 16 حالة (فوق الحد الأدنى 12 بهامش).

التجميد: الملف JSON هو المرجع الدائم — لا يعدل أبدًا (أي تغيير مستقبلي
يستلزم إصدارًا جديدًا v2 بقرار موثق). الاختبار الدائم test_m3_v02_mix.py
يعيد حساب القاعدة ويرفض أي انحراف بين الملف المجمد والقاعدة.

الخروج: 0 نجاح · 1 فشل (الملف المجمد لا يطابق القاعدة).
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BATTERY = ROOT / "evaluation" / "alkemos-eval-v0.jsonl"
OUT_JSON = ROOT / "evaluation" / "critical-sample-v1.json"
OUT_MD = ROOT / "evaluation" / "critical-sample-v1.md"
SAMPLE_SIZE = 20
DATE_CAIRO = "2026-12-07"


def load_critical() -> list:
    rows = []
    for line in BATTERY.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        d = json.loads(line)
        if d.get("critical"):
            rows.append(d)
    return sorted(rows, key=lambda r: r["id"])


def anchor_of(source: str) -> str:
    """مرساة المصدر: مسار الملف (قبل #) — تجمّع حالات النوع الواحد
    (كل حالات الأطعمة ستة ملفها واحد foods.ts فتعد مرساة واحدة)."""
    return source.split(":", 1)[1].split("#", 1)[0] if ":" in source else source


def compute_selection(critical: list) -> list:
    selected, reasons = {}, {}

    def add(cid, why):
        if cid not in selected:
            selected[cid] = why

    # 1) مرابط الاستمرار مع الدفعة 32
    for cid in ("EVAL-v0-001", "EVAL-v0-002"):
        add(cid, "مرابط استمرار القياس مع الدفعة 32 (قاستها فعليًا)")
    # 2) أول حالة حرجة لكل (مجموعة × لغة)
    for row in critical:
        key = (row["group"], row["lang"])
        if not any(r["group"] == key[0] and r["lang"] == key[1] and r["id"] in selected
                   for r in critical):
            add(row["id"], f"أول حالة حرجة في ({key[0]} × {key[1]})")
    # 3) أول حالة حرجة لكل مرساة مصدر غير ممثلة
    for row in critical:
        a = anchor_of(row["source"])
        if not any(anchor_of(r["source"]) == a and r["id"] in selected for r in critical):
            add(row["id"], f"أول حالة حرجة بمرساة {a}")
    # 4) تكملة بترتيب المعرف حتى السقف (الخطوات 1-3 محمية من القص)
    for row in critical:
        if len(selected) >= SAMPLE_SIZE:
            break
        add(row["id"], "تكملة بترتيب المعرف")
    # الترتيب النهائي بترتيب المعرف (كل ممثلي الخطوات 1-3 داخل العينة بلا قص)
    ids = sorted(selected)
    return ids, {i: selected[i] for i in ids}


def main() -> int:
    critical = load_critical()
    if len(critical) != 87:
        print(f"فشل: عدد الحالات الحرجة {len(critical)} != 87 الموثق")
        return 1
    ids, reasons = compute_selection(critical)
    if len(ids) < 12:
        print(f"فشل: العينة {len(ids)} < 12 الحد الأدنى")
        return 1
    by_id = {r["id"]: r for r in critical}
    sample = {
        "version": "v1",
        "date_cairo": DATE_CAIRO,
        "time_law": "ADR-0027 (Africa/Cairo)",
        "purpose": ("عينة حرجة موسعة ثابتة بمعرفات مجمّدة — تُقاس قبل/بعد في كل جلسة "
                    "تدريب (خطة الدفعة 34 §6-ج-2: صفر انحدار لا يُثبت من 4 نقاط)"),
        "rule": ("(1) مرابط EVAL-v0-001/002 · (2) أول حرجة لكل (مجموعة×لغة) · "
                 "(3) أول حرجة لكل مرساة ملف مصدر · (4) تكملة بترتيب المعرف حتى 20"),
        "frozen_ids": ids,
        "size": len(ids),
        "battery_sha256": hashlib.sha256(BATTERY.read_bytes()).hexdigest(),
        "members": [{"id": i, "group": by_id[i]["group"], "lang": by_id[i]["lang"],
                     "source_anchor": anchor_of(by_id[i]["source"]),
                     "why_frozen": reasons[i]} for i in ids],
    }
    OUT_JSON.write_text(json.dumps(sample, ensure_ascii=False, indent=1) + "\n",
                        encoding="utf-8")
    # الوثيقة البشرية المرافقة
    lines = [
        '<div dir="rtl" align="right">',
        "",
        "# العينة الحرجة الموسعة المجمّدة — critical-sample v1",
        "",
        f"> **التاريخ:** {DATE_CAIRO} (Africa/Cairo) · **الحجم:** {len(ids)} حالة من الحالات الحرجة الـ87 "
        "(الحد الأدنى المطلوب 12 — خطة الدفعة 34 §6-ج-2) · **المرجع الآلي:** `critical-sample-v1.json` "
        "— **مجمّدة دائمًا: لا تُعدل** (أي تغيير يستلزم إصدارًا جديدًا بقرار موثق).",
        "> تُقاس هذه العينة قبل/بعد في كل جلسة تدريب قادمة إلى جنب الفحوص الأربعة الثابتة "
        "(M2P-01 · M2P-10 · EVAL-v0-001 · EVAL-v0-002) — القاعدة الحاكمة: صفر انحدار على أي حالة منها يوقف التوسيع.",
        "",
        "| # | المعرف | المجموعة | اللغة | مرساة المصدر | سبب التجميد |",
        "|---|---|---|---|---|---|",
    ]
    for n, i in enumerate(ids, 1):
        m = next(x for x in sample["members"] if x["id"] == i)
        lines.append(f"| {n} | `{i}` | {m['group']} | {m['lang']} | "
                     f"`{m['source_anchor']}` | {m['why_frozen']} |")
    lines += [
        "",
        "**قاعدة الاختيار (حتمية — يعيد الاختبار الدائم `scripts/test_m3_v02_mix.py` حسابها ويرفض أي انحراف):**",
        "(1) مرابط استمرار القياس مع الدفعة 32 (EVAL-v0-001/002) · (2) أول حالة حرجة لكل (مجموعة × لغة) · "
        "(3) أول حالة حرجة لكل مرساة ملف مصدر غير ممثلة (تغطي كل أنواع الحساب والمحتوى) · "
        "(4) تكملة بترتيب المعرف حتى 20.",
        "",
        "</div>",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"العينة المجمدة: {len(ids)} حالة → {OUT_JSON.name} + {OUT_MD.name}")
    for i in ids:
        print("  -", i)
    return 0


if __name__ == "__main__":
    sys.exit(main())
