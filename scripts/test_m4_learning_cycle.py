#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات أداة دورة التعلم المرشحة (scripts/m4_learning_cycle.py).

أُعيدت كتابتها بالمراجعة التصحيحية المستقلة للدفعة 36 (2026-12-07 Africa/Cairo)
لتثبت من الكود عقد D-15/D-17 النافذ لمسار مصادر الخطط:
- E1 حصرًا: مخرجات bucket/key/payload/sample_size بأرضية ≥ 3 على كل الدلاء.
- E2 خارج الجسر قطعًا: لا هيكل مرجعي فردي ولا أي محتوى من خطة واحدة.
- إشارات E3 لا تُعرض إلا فوق أرضية 3 أحداث لكل صنف.
- مجهولية بالبناء: النص الحر (overview/notes) واسم العميل لا يظهران أبدًا.
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from scripts import m4_learning_cycle as cyc  # noqa: E402


def _plan(cal, goal="تخفيس الوزن", approved=True, origin="plans",
          overview="خطة العميل أحمد لتخفيس الوزن", unique_food=None):
    """خطة اصطناعية — النص الحر يحمل اسمًا يجب ألا يتسرب أبدًا."""
    breakfast_items = [{"food": "بيض مسلوق", "amount": "3 بيضات", "calories": 234}]
    if unique_food:
        breakfast_items.append({"food": unique_food, "calories": 99})
    return {
        "origin": origin,
        "approved": approved,
        "goalText": goal,
        "content": {
            "overview": overview,
            "daily_calories": cal,
            "macros": {"protein_g": 120, "carbs_g": 150, "fat_g": 45},
            "meals": [
                {"name": "الإفطار", "total_calories": 500, "items": breakfast_items},
                {"name": "الغداء", "total_calories": 700,
                 "items": [{"food": "صدر دجاج مشوي", "calories": 250}]},
            ],
        },
    }


def _swap_event(old_food, new_food):
    return {
        "old": {"meals": [{"name": "الإفطار", "items": [{"food": "بيض مسلوق"}, {"food": old_food}]}]},
        "new": {"meals": [{"name": "الإفطار", "items": [{"food": "بيض مسلوق"}, {"food": new_food}]}]},
    }


UNIQUE_FOODS = ["صنف فريد للخطة الأولى", "صنف فريد للخطة الثانية", "صنف فريد للخطة الثالثة"]


def main():
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond)))
        mark = "✓" if cond else "✗"
        print(f"  {mark} {name}" + (f" — {detail}" if (detail and not cond) else ""))

    with tempfile.TemporaryDirectory() as tmp:
        # ── مدخل فوق الأرضية: 3 خطط (هدف واحد) + 4 أحداث استبدال ─────────────
        src_path = os.path.join(tmp, "plans.jsonl")
        with open(src_path, "w", encoding="utf-8") as fh:
            for cal, unique in zip((1600, 1500, 1700), UNIQUE_FOODS):
                fh.write(json.dumps(_plan(cal, unique_food=unique), ensure_ascii=False) + "\n")
        swaps_path = os.path.join(tmp, "swaps.jsonl")
        with open(swaps_path, "w", encoding="utf-8") as fh:
            for _ in range(3):
                fh.write(json.dumps(_swap_event("خبز بلدي", "سمك مشوي"), ensure_ascii=False) + "\n")
            fh.write(json.dumps(_swap_event("خبز شوفان فاخر نادر", "توست أسمر نادر جدًا"),
                                ensure_ascii=False) + "\n")

        out_path = os.path.join(tmp, "candidates.md")
        code = cyc.main(["--input", src_path, "--swaps", swaps_path, "--out", out_path])
        check("الأداة: تشغيل نظيف (خروج 0)", code == 0)
        report = open(out_path, encoding="utf-8").read()

        # ── العقد والتوثيق ────────────────────────────────────────────────────
        check("التقرير: كتب فعليًا وموسوم «مرشح حصرًا» بلا اعتماد تلقائي",
              "مرشح" in report and "لا اعتماد تلقائي أبدًا" in report)
        check("التقرير: عقد الجسر موثق (D-15/D-17 — مدخلات تجميع E1 حصرًا وأرضية ≥3)",
              "D-15/D-17" in report and "أرضية ≥ 3" in report)
        check("التقرير: توثيق المدخل ببصمة sha256 + قراءة-فقط",
              "sha256" in report and "قراءة-فقط" in report)

        # ── E1: الأنماط المجمعة فوق الأرضية تصل ─────────────────────────────
        check("E1: مسودة سعرات فوق الأرضية (متوسط 1600 من 3 خطط)",
              "calories_by_goal" in report and "1600" in report)
        check("E1: دلو عدد الوجبات فوق الأرضية (3 خطط)",
              "meal_count" in report and '"count": 3' in report)
        check("E1: تكرار الأصناف المشتركة واصل (بيض مسلوق في 3 خطط)",
              "food_frequency" in report and "بيض مسلوق" in report)

        # ── سلبي — E2: لا مخرجات فردية من هذا المسار أبدًا ──────────────────
        check("سلبي E2: لا هيكل مرجعي فردي — لا بوابة G-EX ولا حقل daily_calories",
              "G-EX" not in report and '"daily_calories"' not in report)
        check("سلبي E2: أسماء الوجبات لا تخرج من الدورة إطلاقًا",
              "الإفطار" not in report and "الغداء" not in report)
        check("سلبي E2: كميات خطة فردية لا تخرج («3 بيضات» غائبة)", "3 بيضات" not in report)
        check("سلبي E2: قسم التقرير يوثق خروج E2 من الجسر قطعًا",
              "خارج هذا الجسر قطعًا" in report)

        # ── سلبي — الفردية والمجهولية ───────────────────────────────────────
        check("سلبي فردية: صنف فريد في خطة واحدة لا يظهر (الأصناف الفريدة الثلاثة محجوبة)",
              all(f not in report for f in UNIQUE_FOODS))
        check("سلبي مجهولية: اسم العميل والنص الحر لا يتسربان", "أحمد" not in report and "overview" not in report)

        # ── E3: فوق الأرضية يصل وما دونها يُحجب ─────────────────────────────
        check("E3: إشارة الاستبدال المكررة (3 أحداث) واصلة — خبز بلدي",
              "swap_removed" in report and "خبز بلدي" in report)
        check("E3: البديل المتكرر (3 أحداث) واصل — سمك مشوي",
              "swap_added" in report and "سمك مشوي" in report)
        check("سلبي E3: إشارة من حدث واحد محجوبة (خبز شوفان فاخر نادر/توست أسمر نادر جدًا)",
              "خبز شوفان فاخر نادر" not in report and "توست أسمر نادر جدًا" not in report)

        # ── وحدة مباشرة على run_cycle — عقد المخرجات ────────────────────────
        sources = [json.loads(json.dumps(_plan(cal, unique_food=u))) for cal, u in zip((1600, 1500, 1700), UNIQUE_FOODS)]
        swaps = [_swap_event("خبز بلدي", "سمك مشوي") for _ in range(3)]
        swaps.append(_swap_event("خبز شوفان فاخر نادر", "توست أسمر نادر جدًا"))
        drafts, swap_drafts = cyc.run_cycle(sources, swaps)
        check("سلبي أرضية شاملة: كل مخرجات run_cycle (E1+E3) بـ sample_size ≥ 3",
              all(d["sample_size"] >= 3 for d in drafts + swap_drafts) and len(drafts) > 0 and len(swap_drafts) > 0)
        check("سلبي exemplar: لا دلو exemplar في أي مخرج (E2 خارج الجسر)",
              all(d["bucket"] != "exemplar" for d in drafts + swap_drafts))
        dumped = json.dumps([drafts, swap_drafts], ensure_ascii=False)
        check("سلبي تسرب: لا نص حر ولا أسماء وجبات ولا حقول خطة فردية في مخرجات run_cycle",
              all(s not in dumped for s in ("أحمد", "الإفطار", "الغداء", "overview", "daily_calories", "3 بيضات")))

        # ── سلبي — العينة الرقيقة كل الدلاء محجوبة ──────────────────────────
        thin_path = os.path.join(tmp, "thin.jsonl")
        with open(thin_path, "w", encoding="utf-8") as fh:
            for cal in (1600, 1500):
                fh.write(json.dumps(_plan(cal), ensure_ascii=False) + "\n")
        thin_out = os.path.join(tmp, "thin-candidates.md")
        cyc.main(["--input", thin_path, "--out", thin_out])
        thin_report = open(thin_out, encoding="utf-8").read()
        check("سلبي أرضية (خطتان): كل الدلاء محجوبة — لا سعرات/ماكروز/عدد وجبات/تكرار أصناف",
              not any(b in thin_report for b in
                      ("calories_by_goal", "macros_by_goal", "meal_count", "food_frequency")))
        check("سلبي أرضية (خطة واحدة): run_cycle يعيد صفر مخرجات إطلاقًا",
              cyc.run_cycle([_plan(1600)], []) == ([], []))

        # ── مدخل مفقود ──────────────────────────────────────────────────────
        check("الأداة: مدخل مفقود = خروج 1", cyc.main(["--input", os.path.join(tmp, "لا_يوجد.jsonl")]) == 1)

    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed}/{len(results)} اختبارًا ناجحًا")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
