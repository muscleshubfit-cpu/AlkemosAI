<div dir="rtl" align="right">

# training/ — الطبقة ج: إعدادات ومخرجات دفعات التدريب

## الجولة السادسة المجهزة (تحديث 2027-01-01 Africa/Cairo)

**حالة التجهيز فقط — لم تُطلق الجولة ولم تُستهلك حصة أو GPU في معالجة
التدقيق.** الإطلاق قرار مالك مستقبلًا مع احترام بوابة الحصة والجودة كاملة.

| الإعداد | القيمة المعتمدة | أساس المطابقة |
|---|---|---|
| الأساس | `inception42/Jais-3-32B` | ADR-0025 |
| البيانات | `v0.6-grounded` — 1184 سجلًا | تصحيح سلاسل TDEE؛ v0.5 المجمد لم يُمس |
| QLoRA | NF4/FP16 · double-quant · r=8 · α=16 · dropout=0.05 | المواصفة المعتمدة واختبار M3C-T39 |
| الدفعة | micro-batch=1 · grad-accum=8 | نفس الاختبار |
| المحسّن | LR=1e-4 · warmup=20 · cosine · 250 خطوة | نفس الاختبار |
| السياق | 1024 | نفس الاختبار |
| الجهاز | Kaggle `NvidiaTeslaT4` ×2 — P100 مسحوب | ADR-0025 + ميتاداتا الدفع الفعلية |
| المخصص | `device_map=auto` + `expandable_segments:True` قبل torch | قياس B51 الخام + M3C-T36 |
| سقف C7 | **14.0GB لكل GPU** — 14.01 يرفض | M3C-T37؛ لا رفع إلى 15 |
| البدء | أساس نظيف؛ `kernel_sources=[]` و`resume-kernel=None` افتراضيًا | M3C-T38/T39؛ أي resume صريح يرفضه حارس الأساس النظيف |
| القبول | `round_acceptance = training_pass AND quality_pass` | C1–C7 وQ1–Q6 دون توازن أو خفض |

## أدلة الذاكرة وحدودها

قياس B51 الخام على **v0.5**: `Tesla T4 ×2`، `auto`،
`expandable_segments:True`، 8 خطوات، صفر OOM، وذروة
`11.0674/13.1865GB` تحت سقف 14.0. دليل `run1-b51-mitigation-evidence.json`
هو مصدر هذه القيم. لم يُعد قياس v0.6 على GPU لأن هذه الدفعة تمنع ذلك؛
لا يُدّعى قياس جديد للذاكرة. القياس الرسمي وبوابات الجولة يبقيان إلزاميين
عند أي إطلاق مستقبلي.

## الفحوص المحلية (CPU فقط)

```bash
python3 scripts/audit_derivation_chains.py --dataset v0.6-grounded
python3 scripts/test_m3_v06_grounded.py
python3 scripts/test_m3_canary.py
python3 scripts/test_m3_round6_mutations.py
```

مصفوفة الطفرات تنفّذ شاهدًا سليمًا و15 طفرة في نسخ ظل مؤقتة. يجب أن تفشل
الاختبارات المسؤولة عن كل طفرة، مع بقاء نسخة العمل دون تغيير.

## ما لا يعيش هنا

- **الأوزان نفسها** (المحولات/GGUF): في التخزين الثلاثي (HF خاص + GitHub
  Releases + نسخة محلية) — وروابطها وSHA256 في `registry/` (ADR-0009).
- بيانات التدريب: في `datasets/`. بطاريات التقييم: في `evaluation/`.

## البيئات المعتمدة

Kaggle أساسًا (30 GPU-س/أسبوع) · Colab احتياطًا · GHA CPU للتحضير
والاختبارات — كلها مجانية بلا بطاقة (ADR-0010).

</div>
