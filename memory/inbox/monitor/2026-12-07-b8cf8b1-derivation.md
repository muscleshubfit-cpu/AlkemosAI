# مرشح اشتقاق من دورة KB-A — 2026-12-07 (`b8cf8b1`)

> النطاق: `32b6387…b8cf8b1` · المصدر: GitHub API العام قراءة-فقط · المخرج **مرشح** حصرًا: نشر أي إصدار بيانات تغيير مدروس في `m1_build_datasets.py` (SOURCE_SHA + EXPECTED) تحت مراجعة G-K — لا اشتقاق آلي.

**الحكم:** **يستحق التزام الاشتقاق مرشح إصدار جديد** — الملفات القابلة للاشتقاق المتغيرة: `src/lib/foods.ts`. راجع طبيعة التغيير أولًا (قياس الدفعة 34: تغيير foods.ts بين 32b63874 وb8cf8b13 توثيقي فقط — 3 أسطر تعليق ترويسة لا تمس البيانات؛ إن كان كذلك فالإصدار الجديد اختياري توثيقي وبيانات v0.1 ليست متقادمة).

## تصنيف الملفات المتغيرة

- غير-معرفي: **677 ملفًا** (حوكمة/بنية/بناء/توثيق تشغيلي) — لا تدخل صناديق المراجعة.

الملفات ذات الصلة بالاشتقاق (حصرها):

| الملف | التصنيف | نوع الأصل | أحقية الترخيص (data-rights) |
|---|---|---|---|
| `src/lib/__tests__/list-all-subscriptions-pagination.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/data/subscriptions.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/supabase/types.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/store-guards.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/store-links.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/store-separation.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/store-guards.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/store-link.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/store-server.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/store-admin.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/store-admin.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/store-link-verify.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/store-disclosure.test.tsx` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/share-unify.test.tsx` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-admin.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-disclosure.test.tsx` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-guards.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-links.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-separation.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/affiliate-store-admin.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/affiliate-store-guards.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/affiliate-store-link-verify.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/affiliate-store-link.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/affiliate-store-server.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/homepage-adoption.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-category-image.test.tsx` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-analytics.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-automation-core.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-fetch-run.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/amazon-creators-api.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/affiliate-store-analytics.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/affiliate-store-automation.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/affiliate-store-fetch.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/affiliate-store-linking.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/amazon-creators-api.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/upgrade-retention.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-program-links.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-linking-anchors.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/food-catalog-gate-core-sources.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/food-catalog-migration-contract.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/food-search-unification.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/food-catalog-search.ts` | يحتاج-تحقق-ترخيص | الكتالوج المفتوح (OFF/USDA/CNF) | مصادره الثلاثة تحتاج تحقق ترخيص مستقل قبل أي اشتقاق تدريبي — قرار المالك |
| `src/lib/__tests__/food-search-off-hardening.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/food-logs-diary.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/data/food-logs.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/data/index.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/i18n.tsx` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/surface-locale.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `supabase/migrations/20261129080000_0135_food_logs_diary_foundation.sql` | محظور | يوميات العملاء الغذائية (الجدول وبنيته وسجلاته) | بيانات عملاء — محظورة مطلقًا: لا تُشتق ولا تُدرّب مهما كان الملف (سجلًا أو بنية جدول) |
| `scripts/qa/food_logs_rls_battery.py` | محظور | يوميات العملاء الغذائية (الجدول وبنيته وسجلاته) | بيانات عملاء — محظورة مطلقًا: لا تُشتق ولا تُدرّب مهما كان الملف (سجلًا أو بنية جدول) |
| `src/lib/__tests__/plan-edit-fixes-pins.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/serving-options-micros.test.tsx` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/nutrition-totals.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/food-library-merge.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/plan-food-grounding-full-regression.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/food-library-merge.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/barcode-scan.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/data/food-custom.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/foods-shared.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/validation/schemas.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/ai-p2-2-quality-tier.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/ai-registry.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/meal-scan.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/ai-job-processors.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/ai-jobs.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/ai-provider.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/ai-registry.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/ai-router.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/ai/schemas-meal-scan.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/meal-scan-shared.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/meal-scan.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/memberships.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/tier-limits.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/blog-research-grounding.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/plan-food-grounding-v2.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/plan-food-grounding-v2.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/plan-generator.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/plan-grounding-enrichment-wiring.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/label-ocr.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/ai/schemas-label-ocr.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/label-ocr-shared.ts` | يحتاج-تحقق-ترخيص | مسح الملصقات بالصورة | أصل جديد — يحسم بقرار مالك |
| `src/lib/label-ocr.ts` | يحتاج-تحقق-ترخيص | مسح الملصقات بالصورة | أصل جديد — يحسم بقرار مالك |
| `src/lib/custom-food-values.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/ai-jobs-p2-5-retry-backoff.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/meal-ideas.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/plan-pool-billing.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/ai/schemas-meal-ideas.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/meal-ideas-shared.ts` | يحتاج-تحقق-ترخيص | أفكار الوجبات | أصل جديد — يحسم بقرار مالك |
| `src/lib/meal-ideas.ts` | يحتاج-تحقق-ترخيص | أفكار الوجبات | أصل جديد — يحسم بقرار مالك |
| `src/lib/__tests__/gsc-ar-weekly-monitor-p1i.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/egypt-food-pack.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/egypt-food-pack.ts` | يحتاج-تحقق-ترخيص | حزمة الأطعمة المصرية | أصل جديد غير مربوط بالبنك — ترخيصه للاشتقاق التدريبي يحسم بقرار مالك |
| `src/lib/__tests__/plan-pool-aggregation.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/tier-limits.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/adaptive-tdee-f5a.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/nutrition/adaptive-tdee.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/weekly-card-f5b.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/nutrition/weekly-card-shared.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/nutrition/weekly-card.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/affiliate-store-feed.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/affiliate-store-feed.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/coach-widgets-f5g.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/nutrition/coach-widgets-shared.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/nutrition/coach-widgets.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/coach-widgets-route-f5g.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/data-export-f5d.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/data-export-routes-f5d.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/food-import-parser.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/food-import-types.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/nutrition/data-export.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/evo-diary-patterns-f5h.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/member-profile-f5h.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/member-profile-routes-f5h.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/evo-learning-runner.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/evo-nutrition-learning.ts` | E1-فقط-خلف-D-15/D-17 | تعلم اليوميات E1 (تجميعات) | جسر m4_learning_cycle جاهز (9/9) — لا يشتق قبل D-15 + D-17-ب؛ E2 exemplar مستبعد (تصحيح الدفعة 33) |
| `src/lib/nutrition/member-profile-shared.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/nutrition/member-profile.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/diary-knowledge-sample-harness.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/nutrition/diary-knowledge-harness.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/comparisons.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/macro-accuracy-guide.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/data-credits-content.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/foods-methodology.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/memberships-schema-surface.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/faq-content.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/memberships-faq.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/marketing-msa-surface.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/site-content/home.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/__tests__/catalog-browse-discovery.test.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/nutrition-tools-shared.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/site-content/static-pages.ts` | معرفي-غير-مربوط | كود معرفي جديد | يُوثق في data-rights عند ترشيحه عبر G-K |
| `src/lib/foods.ts` | قابل-للاشتقاق | المكتبة المنسّقة للأطعمة | ملك Alkemos + نطاقات USDA معربة [غير متحقق للنشر الخارجي] — الاستخدام الداخلي/التدريبي موثق في LICENSE-LOG |

## الخطوة التالية لكل صنف

- **قابل للاشتقاق (1):** يستحق مرشح إصدار جديد (vX.Y): تحديث `SOURCE_SHA` في m1 إلى `b8cf8b1` + مراجعة `EXPECTED` + إخراج إلى مجلد إصدار جديد + CHANGELOG + LICENSE-LOG ثم مراجعة G-K — لا يمس v0.1 أبدًا.
- **يحتاج-تحقق ترخيص (6):** يقف عند هذا المرشح موسومًا [يحتاج-تحقق] — لا يُشتق تدريبيًا قبل تحقق ترخيص منابعه وقرار المالك (الكتالوج المفتوح: OFF/USDA/CNF).
- **E1 فقط خلف القرارات (1):** الجسر جاهز (`m4_learning_cycle.py` — 9/9) ولا يُفتح إلا بعد D-15 + D-17-ب؛ E2 exemplar مستبعد صراحة (تصحيح الدفعة 33).
- **محظور (2):** بيانات عملاء — لا تدخل AlkemosAI إطلاقًا؛ يُنقل النمط/الكود فقط (منقول فعلًا إلى engine/).
- **معرفي غير مربوط (122):** مرشح معرفي عبر G-K عند ترشيحه — يُوثق في data-rights في نفس الدفعة.

## عقد إعادة الإنتاج

- `--verify-rebuild` يعيد تشغيل m1 على SHA الاشتقاق المثبت ويطابق المخرجات بايتًا-ببايت مع v0.1 المنشور — إثبات أن الأداة والكاش والحتمية قائمون (بصمات المقارنة في سجل التشغيل).
