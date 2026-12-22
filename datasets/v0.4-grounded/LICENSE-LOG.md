<div dir="rtl" align="right">

# LICENSE-LOG — سجل الترخيص والمصدر (إصدار v0.4-grounded)

> أُنشئ بدفعة 47 (2026-12-22 Africa/Cairo) — معالجة جذرية لإعدام التفكير
> وإخفاق التأريض في الجولة 4.
> **قاعدة هذا الملف (datasets/README ق2/ق8):** لا يُدرج في هذا الإصدار أي ملف
> بيانات إلا مسجلًا هنا في نفس الدفعة التي أُنتج فيها. الحقوق المرجعية
> الكاملة في [`../../references/data-rights.md`](../../references/data-rights.md)
> — وعند أي تعارض فسجل الحقوق هو الحاكم.

## 1. المصدر الأساسي لهذا الإصدار

- المستودع: `muscleshubfit-cpu/alkemos-aws` (قراءة-فقط — ADR-0012) على التزام
  الالتزام `64e991cbb09c635077ca363e14ed361196da4cb2` (رأس main لحظة
  الاستخراج 2026-12-22) — عبر اللقطات المرجعية الحرفية
  `references/alkemos/*.json` (بيّنة الاستخراج `EXTRACTION.json` تحمل بصمات
  sha256 للملفات الأربعة المصدرية).
- **كل قيمة رقمية أو معرّف في هذا المزيج مشتق برمجيًا** من اللقطات عبر طبقة
  الأرض `scripts/alkemos_grounding.py` (توليد المولّد
  `scripts/m3_build_v04_grounded.py`) — لا رقم مكتوب يدويًا ولا من بيانات
  تدريب سابقة (بيانات التدريب ليست مرجعًا للحقيقة أبدًا).

## 2. الأصول المستهدفة وحقوقها

| الأصل | الملفات | المنبع/الترخيص | أساس الحق (data-rights §2) |
|---|---|---|---|
| قيم الأغذية (سلاگ/اسم/قيم كل 100غ) | `sft-foods-ar.jsonl` | alkemos-aws ‏`src/lib/foods.ts` — كود Alkemos المملوك | صف «قيم منصة Alkemos» — فارق مُتعلم مملوك |
| مكتبة التمارين (سلاگ/أسماء/فئات/عتاد/عضلات) | `sft-exercises-ar.jsonl` | alkemos-aws ‏`src/lib/exercises.ts` + قانون `src/lib/ai-workout-exercise-match.ts` | صف «مكتبات المنصة» — فارق مُتعلم مملوك |
| توزيعات الأنظمة ومستوياتها | `sft-plans-ar.jsonl` | alkemos-aws ‏`src/lib/diet-plan-matrix.ts` | صف «مصفوفة المنصة» — فارق مُتعلم مملوك |
| معادلات الاشتقاق (BMR/TDEE/الهدف/الماكروز) | `sft-derivation-ar.jsonl` | alkemos-aws ‏`src/lib/fitness-math.ts#calculateCalorieTargets` (تقريب JS الحرفي) | صف «قوانين الحساب» — فارق مُتعلم مملوك |
| نصوص الأسئلة والأجوبة والتفكير (الصياغة العربية) | كل الملفات | مولّدة حتميًا بدفعة 47 خصيصًا لهذا المزيج | ملك Alkemos (محتوى أصلي على قوانين موثقة) |

## 3. سجل الملفات الفعلية

| الملف | عدد السجلات | المصدر | الترخيص | تاريخ الإدراج |
|---|---|---|---|---|
| `sft-foods-ar.jsonl` | 400 | alkemos-aws @ `64e991cb` — عبر `references/alkemos/foods.json` | ملك Alkemos (قيم منصة + صياغة أصلية) | 2026-12-22 (دفعة 47) |
| `sft-exercises-ar.jsonl` | 251 | alkemos-aws @ `64e991cb` — عبر `references/alkemos/exercises.json` | ملك Alkemos | 2026-12-22 (دفعة 47) |
| `sft-plans-ar.jsonl` | 22 | alkemos-aws @ `64e991cb` — عبر `references/alkemos/diet-plan-matrix.json` | ملك Alkemos | 2026-12-22 (دفعة 47) |
| `sft-derivation-ar.jsonl` | 300 | alkemos-aws @ `64e991cb` — عبر `references/alkemos/fitness-math.json` | ملك Alkemos | 2026-12-22 (دفعة 47) |

البصمات الحرفية لكل ملف في `MANIFEST.json` (يُثبت الاختبار الدائم
`scripts/test_m3_v04_grounded.py` إعادة التوليد بايت-ببايت).

## 4. قيود هذا الإصدار

- **لا تدريب بهذا المزيج إلا بأمر المالك بجولة قادمة** (دفعة 47 تجهيز فقط).
- لا يمس هذا الإصدار مزيج v0.3 المجمّد ولا أي دليل جولات سابقة.
- تركيبات مدخلات الحالات المحمية مستبعدة صراحة (شخصيات البطارية الحسابية ·
  تركيبات نظام+مستوى · تركيبات غذاء+وزن) — حماية القياس البعدي من التلوث.
