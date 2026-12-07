<div dir="rtl" align="right">

# العينة الحرجة الموسعة المجمّدة — critical-sample v1

> **التاريخ:** 2026-12-07 (Africa/Cairo) · **الحجم:** 20 حالة من الحالات الحرجة الـ87 (الحد الأدنى المطلوب 12 — خطة الدفعة 34 §6-ج-2) · **المرجع الآلي:** `critical-sample-v1.json` — **مجمّدة دائمًا: لا تُعدل** (أي تغيير يستلزم إصدارًا جديدًا بقرار موثق).
> تُقاس هذه العينة قبل/بعد في كل جلسة تدريب قادمة إلى جنب الفحوص الأربعة الثابتة (M2P-01 · M2P-10 · EVAL-v0-001 · EVAL-v0-002) — القاعدة الحاكمة: صفر انحدار على أي حالة منها يوقف التوسيع.

| # | المعرف | المجموعة | اللغة | مرساة المصدر | سبب التجميد |
|---|---|---|---|---|---|
| 1 | `EVAL-v0-001` | ai-job | ar | `src/lib/fitness-math.ts` | مرابط استمرار القياس مع الدفعة 32 (قاستها فعليًا) |
| 2 | `EVAL-v0-002` | ai-job | ar | `src/lib/fitness-math.ts` | مرابط استمرار القياس مع الدفعة 32 (قاستها فعليًا) |
| 3 | `EVAL-v0-003` | ai-job | ar | `src/lib/fitness-math.ts` | تكملة بترتيب المعرف |
| 4 | `EVAL-v0-004` | ai-job | ar | `src/lib/fitness-math.ts` | تكملة بترتيب المعرف |
| 5 | `EVAL-v0-005` | ai-job | en | `src/lib/fitness-math.ts` | أول حالة حرجة في (ai-job × en) |
| 6 | `EVAL-v0-006` | ai-job | en | `src/lib/fitness-math.ts` | تكملة بترتيب المعرف |
| 7 | `EVAL-v0-007` | ai-job | en | `src/lib/fitness-math.ts` | تكملة بترتيب المعرف |
| 8 | `EVAL-v0-010` | ai-job | ar | `src/lib/content/macro-calculator.ts` | أول حالة حرجة بمرساة src/lib/content/macro-calculator.ts |
| 9 | `EVAL-v0-018` | ai-job | ar | `src/lib/content/bmi-calculator.ts` | أول حالة حرجة بمرساة src/lib/content/bmi-calculator.ts |
| 10 | `EVAL-v0-026` | ai-job | ar | `src/lib/content/body-fat-calculator.ts` | أول حالة حرجة بمرساة src/lib/content/body-fat-calculator.ts |
| 11 | `EVAL-v0-035` | ai-job | ar | `src/lib/content/water-tracker.ts` | أول حالة حرجة بمرساة src/lib/content/water-tracker.ts |
| 12 | `EVAL-v0-055` | ai-job | ar | `src/lib/ai-workout-exercise-match.ts` | أول حالة حرجة بمرساة src/lib/ai-workout-exercise-match.ts |
| 13 | `EVAL-v0-059` | ai-job | ar | `src/lib/evo-system-prompt.ts` | أول حالة حرجة بمرساة src/lib/evo-system-prompt.ts |
| 14 | `EVAL-v0-075` | ai-job | ar | `src/lib/foods.ts` | أول حالة حرجة بمرساة src/lib/foods.ts |
| 15 | `EVAL-v0-083` | evo | ar | `src/lib/evo-safety.ts` | أول حالة حرجة في (evo × ar) |
| 16 | `EVAL-v0-084` | evo | en | `src/lib/evo-safety.ts` | أول حالة حرجة في (evo × en) |
| 17 | `EVAL-v0-114` | plans | ar | `src/lib/ai-meal-planner.ts` | أول حالة حرجة في (plans × ar) |
| 18 | `EVAL-v0-119` | plans | ar | `src/lib/diet-plan-matrix.ts` | أول حالة حرجة بمرساة src/lib/diet-plan-matrix.ts |
| 19 | `EVAL-v0-126` | plans | en | `src/lib/plan-ai-validation.ts` | أول حالة حرجة في (plans × en) |
| 20 | `EVAL-v0-138` | constitution | ar | `src/lib/blog-editorial-law.ts` | أول حالة حرجة في (constitution × ar) |

**قاعدة الاختيار (حتمية — يعيد الاختبار الدائم `scripts/test_m3_v02_mix.py` حسابها ويرفض أي انحراف):**
(1) مرابط استمرار القياس مع الدفعة 32 (EVAL-v0-001/002) · (2) أول حالة حرجة لكل (مجموعة × لغة) · (3) أول حالة حرجة لكل مرساة ملف مصدر غير ممثلة (تغطي كل أنواع الحساب والمحتوى) · (4) تكملة بترتيب المعرف حتى 20.

</div>
