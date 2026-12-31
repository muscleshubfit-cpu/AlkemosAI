<div dir="rtl" align="right">

# LICENSE-LOG — v0.6-grounded

> سُجلت الأصول في 2027-01-01 (Africa/Cairo) مع إنتاج الإصدار. المرجع الحاكم
> للحقوق: [`../../references/data-rights.md`](../../references/data-rights.md).

## 1. المصدر

- لقطات `alkemos-aws@64e991cbb09c635077ca363e14ed361196da4cb2` قراءة-فقط:
  `foods.json` و`exercises.json` و`diet-plan-matrix.json` و`fitness-math.json`.
- المعادلات من `src/lib/fitness-math.ts`، وقيم الأغذية من `src/lib/foods.ts`،
  والتمارين من `src/lib/exercises.ts` وقانون المطابقة، والأنظمة من
  `src/lib/diet-plan-matrix.ts`.
- فئات WHO للBMI من `memory/cards/CARD-0005-bmi-who-categories.md`.
- السجلات الطبية الخمسون عينة حتمية من `datasets/v0.2/sft-medical-ar.jsonl`.

## 2. الملفات والحقوق

| الملف | العدد | المنبع وأساس الحق | الترخيص |
|---|---:|---|---|
| `sft-derivation-ar.jsonl` | 300 | قوانين حساب Alkemos من اللقطات + صياغة أصلية مولدة | ملك Alkemos |
| `sft-derivation-en.jsonl` | 200 | قوانين حساب Alkemos من اللقطات + صياغة أصلية مولدة | ملك Alkemos |
| `sft-bmi-ar.jsonl` | 40 | معادلة BMI وفئات WHO الموثقة + صياغة أصلية | ملك Alkemos |
| `sft-exercises-ar.jsonl` | 251 | مكتبة تمارين المنصة وقانون المطابقة | ملك Alkemos |
| `sft-foods-ar.jsonl` | 300 | قيم أغذية المنصة بالسلاگ + تحجيم حسابي | ملك Alkemos |
| `sft-plans-ar.jsonl` | 43 | مصفوفة الأنظمة ومستوياتها + حساب 4/4/9 | ملك Alkemos |
| `sft-medical-ar.jsonl` | 50 | عينة من v0.2 المعتمد، بالإحالة والتحذير الطبي | ملك Alkemos |

## 3. القيود

- لا بيانات مستخدمين ولا PII. الفصل الصارم عن التقييم مفحوص برمجيًا.
- لا تدريب بهذا المزيج إلا بأمر مالك مستقل.
- البصمات في `MANIFEST.json`، ونتيجة التدقيق الحسابي في
  `DERIVATION-AUDIT.json`. أي تغيير في ملفات JSONL يبطل تطابق البيّنة.

</div>
