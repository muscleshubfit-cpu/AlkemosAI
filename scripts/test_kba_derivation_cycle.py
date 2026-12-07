#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات دورة الاشتقاق KB-A (دفعة 35 — تصميم الدفعة 34 §5-ب).

القوانين تحت الاختبار:
- التصنيف الحتمي لكل ملف بمرساة اشتقاق (قابل/يحتاج-تحقق/E1-خلف-القرارات/محظور).
- الرفض الفاشل-المغلق: الأداة ترفض الاشتقاق من بيانات العملاء ومن الأصول غير
  المحسومة الترخيص ومن مسار E1 قبل قراراته — بغض النظر عن المتصل.
- مرشح الدورة الملتزم صحيح البنية (حكم + تصنيف + خطوة تالية لكل صنف).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kba_derivation_cycle as kba  # noqa: E402

ROOT = os.path.dirname(HERE)
CANDIDATE = os.path.join(ROOT, "memory", "inbox", "monitor",
                         "2026-12-07-b8cf8b1-derivation.md")


def main():
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond)))
        mark = "✓" if cond else "✗"
        print(f"  {mark} {name}" + (f" — {detail}" if (detail and not cond) else ""))

    # ── 1) التصنيف الحتمي ──
    check("التصنيف: المكتبة المنسّقة → قابل-للاشتقاق",
          kba.classify_file("src/lib/foods.ts")["class"] == "قابل-للاشتقاق")
    check("التصنيف: قوانين الحساب → قابل-للاشتقاق",
          kba.classify_file("src/lib/fitness-math.ts")["class"] == "قابل-للاشتقاق")
    check("التصنيف: الكتالوج المفتوح → يحتاج-تحقق-ترخيص",
          kba.classify_file("src/lib/food-catalog-search.ts")["class"] == "يحتاج-تحقق-ترخيص")
    check("التصنيف: الحزمة المصرية → يحتاج-تحقق-ترخيص",
          kba.classify_file("src/lib/egypt-food-pack.ts")["class"] == "يحتاج-تحقق-ترخيص")
    check("التصنيف: تعلم EVO → E1-فقط-خلف-D-15/D-17",
          kba.classify_file("src/lib/evo-nutrition-learning.ts")["class"] == "E1-فقط-خلف-D-15/D-17")
    check("التصنيف: ترحيل evo_nutrition_patterns → E1-فقط-خلف-D-15/D-17",
          kba.classify_file("supabase/migrations/0080_x.sql")["class"] == "E1-فقط-خلف-D-15/D-17")
    check("التصنيف: ذاكرة العميل (evo-memory) → محظور",
          kba.classify_file("src/lib/evo-memory.ts")["class"] == "محظور")
    check("التصنيف: ترحيل food_logs → محظور",
          kba.classify_file("supabase/migrations/20261129080000_0135_food_logs_diary_foundation.sql")["class"] == "محظور")
    check("التصنيف: ترحيل evo_memory → محظور",
          kba.classify_file("supabase/migrations/0078_evo_memory.sql")["class"] == "محظور")
    check("التصنيف: ملف كود معرفي جديد → معرفي-غير-مربوط",
          kba.classify_file("src/lib/some-new-asset.ts")["class"] == "معرفي-غير-مربوط")
    check("التصنيف: توثيق تشغيلي → غير-معرفي",
          kba.classify_file("docs/README.md")["class"] == "غير-معرفي")
    check("التصنيف: كل مخرجات التصنيف تحمل أحقية الترخيص",
          all("license" in kba.classify_file(p) for p in
              ("src/lib/foods.ts", "src/lib/evo-memory.ts", "docs/x.md")))

    # ── 2) الرفض الفاشل-المغلق ──
    def _refused(paths):
        try:
            kba.assert_derivable([kba.classify_file(p) for p in paths])
            return False
        except PermissionError:
            return True

    check("الرفض: بيانات العملاء (evo-memory) تُرفض قطعًا",
          _refused(["src/lib/evo-memory.ts"]))
    check("الرفض: ترحيل food_logs يُرفض قطعًا",
          _refused(["supabase/migrations/20261129080000_0135_food_logs_diary_foundation.sql"]))
    check("الرفض: الكتالوج المفتوح يُرفض قبل تحقق الترخيص",
          _refused(["src/lib/food-catalog-search.ts"]))
    check("الرفض: مسار E1 يُرفض قبل D-15 + D-17-ب",
          _refused(["src/lib/evo-nutrition-learning.ts"]))
    ok = False
    try:
        kba.assert_derivable([kba.classify_file("src/lib/foods.ts")])
        ok = True
    except PermissionError:
        ok = False
    check("القبول: المكتبات الموثقة وحدها تعبر", ok)

    # ── 3) مرشح الدورة الملتزم ──
    text = open(CANDIDATE, encoding="utf-8").read() if os.path.exists(CANDIDATE) else ""
    check("المرشح الملتزم موجود", bool(text), CANDIDATE)
    check("المرشح: الحكم يوثق تغيير foods.ts التوثيقي (قياس الدفعة 34)",
          "foods.ts" in text and "توثيقي" in text)
    check("المرشح: يحمل وسم [يحتاج-تحقق] للأصول غير المحسومة",
          "[يحتاج-تحقق]" in text)
    check("المرشح: يوثق بوابة E1 (D-15 + D-17-ب) واستبعاد E2",
          "D-15 + D-17-ب" in text and "E2 exemplar مستبعد" in text)
    check("المرشح: يوثق حظر بيانات العملاء",
          "محظور" in text and "بيانات عملاء" in text)
    check("المرشح: لا اشتقاق آلي — النشر تغيير مدروس في m1 تحت G-K",
          "لا اشتقاق آلي" in text and "G-K" in text)
    check("المرشح: عقد إعادة الإنتاج موثق",
          "عقد إعادة الإنتاج" in text)

    # ── 4) بنية مرشح اصطناعية (لا شبكة) ──
    sample = [
        {"path": "src/lib/foods.ts", "status": "modified"},
        {"path": "src/lib/food-catalog-search.ts", "status": "added"},
        {"path": "src/lib/evo-memory.ts", "status": "modified"},
        {"path": "docs/README.md", "status": "modified"},
    ]
    classified = kba.classify_changed(sample)
    md = kba.build_candidate_md("32b63874", "b8cf8b13", classified, "https://x/y")
    check("بناء المرشح: يذكر الحكم والخطوات لكل صنف",
          "الحكم" in md and "قابل للاشتقاق" in md and "يحتاج-تحقق" in md and "محظور" in md)
    check("بناء المرشح: يستثني غير-المعرفي من الجدول ويوثق عدده",
          "1 ملفًا" in md and "| `docs/README.md`" not in md)

    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed}/{len(results)} اختبارًا ناجحًا")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
