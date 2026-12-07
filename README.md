# AlkemosAI

**AlkemosAI — مشروع مستقل لبناء نظام معرفي مملوك يتعلم ويتراكم، تخصصه الحاكم (ADR-0021) مدرب لياقة شخصي ذكي بمستوى احترافي عالمي (عربي فصحى/مصري + إنجليزي)، مع رؤية موسعة موثقة (ADR-0026): بنك معرفة مستقل عن النموذج، وعقل موحد، وتطبيق مستقل قيد التصميم | A standalone project building an owned, accumulative intelligence system — an AI personal trainer at world-class professional level (MSA/Egyptian Arabic + English), plus a documented extension (ADR-0026): a model-independent Knowledge Bank, a Unified Brain, and a standalone app in design**

<div dir="rtl" align="right">

## ما هذا المستودع؟ (مراجعة v2.5 — 2026-12-07 Africa/Cairo — دفعة 35)

هذا هو المقر الدائم لمشروع **AlkemosAI**: مشروع مستقل هدفه بناء **نظام معرفي مملوك يتعلم ويتراكم، تخصصه الحاكم (القرار الاستراتيجي ADR-0021 — دفعة 11) أن يعمل النموذج مدرب لياقة شخصيًا ذكيًا بمستوى احترافي عالمي** — يفهم علوم التغذية والتدريب، ويحسب السعرات والماكروز بدقة، ويصمم أنظمة غذائية وبرامج تدريبية شخصية، ويحلل حالة العميل وتقدمه ويكتشف أخطاء خططه، ويحاور عملاءه بالعربية الفصحى والمصرية والإنجليزية ويتابعهم ويعدل خططهم كمدرب محترف حقيقي. نموذج يتعلم على دفعات فوق نماذج مفتوحة بتراخيص تسمح بالتملك (Apache-2.0/MIT فقط)، محاطًا بأربع طبقات تراكم مملوكة (معرفة وبيانات · ذاكرة · **مهارات** · أوزان)، يستمد معرفته أساسًا من **مستودع Alkemos الأساسي (`alkemos-aws`)** عبر **مراقب اكتشاف تلقائي** لكل إضافة أو تعديل مستقبلي، ويبني **بحثًا خارجيًا مستقلًا** (فصل صارم بين الجمع والاعتماد) — ويعتمد كل تعلم جديدًا فقط عبر **بوابات تقييم ثنائية اللغة** (G-K/G-S/G-Q). كل الأصول في ملفات مملوكة قابلة للنقل بين الاستضافات. **كتابة المقالات وSEO/GEO/AEO وإنتاج المحتوى مؤجلة إلى مرحلة لاحقة بعد نضج النموذج (سجل تأجيل موحد — بلا حذف أي أصل).**

**التوسيع الموثق (ADR-0026 — 2026-12-07 — دفعة 33):** فوق هذا البرنامج وبدون إيقافه، اعتمد المالك اتجاهًا استراتيجيًا موسعًا: **بنك معرفة** أصل مستقل عن النموذج بتسع طبقات (معرفة علمية · مراجع ومصادر خارجية · محتوى Alkemos/EVO المسموح · خبرات وأنماط مستخلصة · قواعد حساب وتخطيط · مهارات وإجراءات · ذاكرة عملاء فردية معزولة · أمثلة تدريب · أوزان كطبقة لا مخزن وحيد)، و**عقل موحد** قادر مستقبلًا على أداء وظائف المدرب كاملة وتنفيذ طلبات العملاء عبر **بوابة أدوات بعقود موثقة وصلاحيات وتتبع**، و**تطبيق مستقل بجانب موقع Alkemos** لإدارة المنظومة كلها — كله **تصميم موثق لا يفتح أي باب تشغيلي بذاته** (كل باب خلف قرار مالكه). المرجع الملزم: [المرجع المعماري المركزي](docs/04-architecture/unified-brain-architecture-2026-12-07.md).

**ما ليس عليه هذا المشروع (غير الأهداف — ADR-0007):** لا يُشغَّل لخدمة المستخدمين، ولا يستبدل أو يعدّل نظام الذكاء الاصطناعي الحالي في Alkemos، ولا يمس إنتاج Alkemos أو خوادمه أو قواعد بياناته أو مزوديه (ولا حتى تعديلات «تحسين SEO» — مخرجات الخبرة توصيات فقط)، وليس واجهة لتجميع واجهات برمجية. **غير الأهداف تظل نافذة حرفيًا حتى فتح كل باب بقرار مالك مستقل موثق (ADR-0026 §القرار 7).** **العلنية مؤقتة للمراجعة فقط، ويتحول المستودع إلى خاص عند اكتمال المشروع (ADR-0019/D-14).**

## الوثيقة المركزية

| الملف | الغرض |
|---|---|
| [`STATE.md`](STATE.md) | **أول ملف تقرؤه في أي جلسة** — الحالة الحية والقرارات المعلقة |
| [`docs/04-architecture/unified-brain-architecture-2026-12-07.md`](docs/04-architecture/unified-brain-architecture-2026-12-07.md) | **المرجع المعماري المركزي (ADR-0026)** — بنك المعرفة بتسع طبقات · العقل الموحد · التطبيق المستقل · بوابة الأدوات · حدود Alkemos/EVO/AlkemosAI · مصفوفة الحالة الصادقة |
| [`references/source-registry.md`](references/source-registry.md) | **سجل المصادر الموحد** — أدلة المستودعين (مسار · التزام · تاريخ تحقق · ما يثبته وما لا يثبته · حالة الاعتماد) |
| [`PLAN.md`](PLAN.md) | **الخطة المعمارية والتنفيذية v2.2** — أربع طبقات + منظومتا دخول + مسارات M + C + سجل التأجيل (ADR-0021) — معتمدة بقرار D-11 ومحدّدة بالقرارات حتى ADR-0025 |
| [`VISION.md`](VISION.md) | الرؤية، أعمدة الملكية (11)، سلّما النمو A0–A5 والاستقلالية Aut0–Aut3 |
| [`MASTER_ROADMAP.md`](MASTER_ROADMAP.md) | خارطة الطريق: المسارات M/C والبوابات والختم T1 |
| [`DECISIONS.md`](DECISIONS.md) | سجل القرارات (مع `decisions/ADR/` — ADR-0001 حتى ADR-0026) |
| [`COST_MODEL.md`](COST_MODEL.md) | نموذج التكاليف — **صفر التزامات حاليًا** + فرز «مجاني الآن مقابل موارد مستقبلية» |
| [`ZERO_COST_PLAN.md`](ZERO_COST_PLAN.md) | بحث المواقع المجانية وحدودها (مرجع ساري) |
| [`ALKEMOS_BASELINE.md`](ALKEMOS_BASELINE.md) | خط أساس Alkemos المُقيس (مرجع ساري + فحص لاحق 2026-11-21) |
| [`RISK_REGISTER.md`](RISK_REGISTER.md) | سجل المخاطر (R-01 حتى R-64) |
| [`SECURITY.md`](SECURITY.md) | سياسات الأسرار والخصوصية والرصد والبحث |

## هيكل المستودع (طبقات التراكم الأربع + خط الدخول)

```
datasets/     الطبقة أ — المعرفة والبيانات المملوكة (JSONL + بطاقات، موثقة الترخيص)
memory/       الطبقة ب — الذاكرة v2 (بطاقات بتعارضات ونسخ + سجل التعلم + صناديق مراجعة)
skills/       الطبقة د — المهارات المكتسبة (SKILL.md موثقة مقيمة الجودة — بوابة G-S)
training/     إعدادات وتقارير دفعات التدريب (تُنشأ عند M3)
evaluation/   بطارية التقييم ثنائية اللغة + النتائج الموقعة (بوابة كل تعلم)
registry/     سجل النماذج: إصدارات ← أصول (HF/Releases) + المؤشر الأفضل
research/     خط الدخول: مراقب المصدر الأساسي (alkemos-aws) + البحث الخارجي (مرشحون فقط)
references/   سجلات المصادر والحقوق: sources-log (خارجي) · data-rights (الملكية) · source-registry (أدلة المستودعين)
```

## نقطة الانطلاق (فحص حي)

- **خط الأساس المُقيس (2026-11-21 UTC — المصدر الأساسي alkemos-aws @ `ed57082`):** **868 تمرينًا** ثنائي اللغة · **8,162 صنف طعام** · 7 برامج · 24 خطة غذائية · 151 مقالًا منشورًا · 169 مرجعًا غذائيًا · دستور تحرير بـ14 جهة علمية بيضاء.
- **آخر تحقق مباشر (2026-12-07 UTC — المصدر @ `b8cf8b13` — دفعة 33):** منظومة Alkemos الإنتاجية كاملة (أدوات مجانية · مخططا AI · مدربون B2B · مدفوعات · كتالوج مفتوح 147,971) + **EVO بآلياته الخمس المنشطة** (ذاكرة شخصية · تعلم أسبوعي E1/E2/E3 · تغذية راجعة · تقييمات وكاش — تعلمه استرجاعي وأوزان مزوديه مجمدة) — وكل دليل بمساره والتزامه في [سجل المصادر الموحد](references/source-registry.md).
- **أصول النظام البيئي:** 30 مهارة SEO جاهزة (MIT — استيرادها مؤجل بقرار ADR-0021) · محرك سلطة white-hat كامل (خاص) · أداة قراءة إنترنت للوكلاء (MIT).
- **بيئات مجانية مثبتة (حصص قابلة للتغيير من مزوديها — ليست ضمانات):** Kaggle 30 GPU-س/أسبوع (بلا SLA — آخر قياس 11.99/30 والتجديد 2026-12-12) · GHA بلا حد **للمستودع العام** · HF ‏100GB تخزين خاص · Releases ≤2GB/ملف — بلا بطاقة بنكية.
- **AWS:** الإنتاج يعمل بتكلفة $0 مُقيس — يُحمَل ولا يُوسَّع.

## الحوكمة

- **المالك:** أحمد (`muscleshubfit@gmail.com`) — كل قرار تنفيذي يمس الإنتاج أو الميزانية يحتاج موافقته الموثقة.
- **الحالة الحالية (دفعة 35 — 2026-12-07 Africa/Cairo — تنفيذ المرحلة الأولى من خطة الدفعة 34):** دفعة **تنفيذية CPU مجانية** ([تقرير الدفعة 35](docs/01-strategy/batch-35/batch-35-report.md)): **بيانات التدريب v0.2 جاهزة للجلسة العلاجية من حيث البيانات والأدلة والاختبارات** ([أدلة الجاهزية](datasets/v0.2/READINESS.md)) — (1) **KB-C حزمة السياسات** `engine/knowledge/kbc.py` من البطاقات المعتمدة CARD-0001..0008 (تنفيذ حرفي بقيم ذهبية مطابقة للبطارية والمجس M2P-01 وصفر انجراف عن m1)؛ (2) **مزيج v0.2**: 4,522 سجلًا في 10 ملفات بست فئات — **سقف الفئة 40% محقق** (الأطعمة 60.75%→35.4%) وفئات جديدة ثلاث (اشتقاق حسابي بتفكير حقيقي في think · إحالة طبية من دروع CARD-0013 وحدود CARD-0008 · حوار متعدد الأدوار) بفحوص فصل صفر مخالفات؛ (3) **العينة الحرجة الموسعة مجمّدة** (20 حالة بقاعدة حتمية) + **دورة الاشتقاق KB-A** بأول مرشح ملتزم وإثبات إعادة إنتاج v0.1 بايتًا-ببايت؛ (4) اختبارات المحرك 490/490 (KB-C 54 جديدة) + كواشف انحدار المزيج 23/23 — **والفحوص الأربعة المتقادرة بحالتها الموروثة**؛ (5) **قانون توقيت القاهرة ADR-0027** + تصحيح تاريخ الدفعة 34 — **الجلسة العلاجية وقرار المزيج وD-15/D-17 تنتظر المالك (لا GPU ولا Kaggle ولا مساس بإعدادات التدريب المعتمدة ولا بالإنتاج)**. سابقًا: دفعة 34 ([تقريرها](docs/01-strategy/batch-34/batch-34-report.md)) — مراجعة العودة إلى المسار الأساسي: دفعة **مراجعة وتوثيق فقط**: فحص حي جديد للمستودعين + اختبارات المحرك **436/436 أعيد تشغيلها** + قياس انجراف المحتوى منذ اشتقاق v0.1 (المكتبات المنسّقة مستقرة — والإضافات الجديدة أصول غير مربوطة بلا آلية اشتقاق دورية) + إعادة التحقق من مراجعة جذر الانحدار (مطابقة) — ومخرجاتها: **التصنيف الرباعي لما يمكن التعلم منه** (مربوط · غير مربوط · مشروط/محظور — E1 مشروط وE2 مستبعد وبيانات العملاء محظورة · يحتاج بناء) + **تصميم بنك المعرفة التنفيذي** (KB-A دورة اشتقاق دورية · KB-C حزمة سياسات من CARD-0001..0008 تولّد أمثلة اشتقاق بتفكير حقيقي) + **خطة معالجة الانحدار** (مزيج v0.2 متوازن + أفق مكتمل + أساس نظيف + عينة حرجة موسعة + شروط نجاح/فشل ملزمة — جلسة علاجية واحدة ≈6.9 GPU-س بعد تجدد حصة Kaggle 2026-12-12، **لا GPU قبل إثبات جاهزية البيانات وقرار المالك**) — **الأساس Jais-3-32B يبقى (ADR-0025)** والانحدار مثبت من مدخلات التدريب لا من الأساس. سابقًا: دفعة 33 (ADR-0026: بنك المعرفة والعقل الموحد والتطبيق المستقل — توثيقية) · دفعة 32 (التدريب الفعلي وإصلاحاته) · دفعة 25 (D-5/ADR-0025: ‏Jais-3-32B أساسًا) · دفعة 24 (ADR-0024: التدريب أولًا والتشغيل مؤجل) · دفعة 17 (ADR-0023: الهوية الموحدة) · دفعة 12 (إغلاق M1 وفتح M2) · دفعة 11 (ADR-0021: تخصص المدرب).
- مسموح: البحث والتخطيط والتوثيق والفحص/الرصد القرائي قراءة-فقط. ممنوع دون موافقة مستقلة: تعديل كود Alkemos أو مزوديه أو خوادمه (أو إنتاجه ولو لتحسين SEO)، الشراء أو الاشتراكات، بدء التدريب، فتح أي تدفق بيانات عملاء.
- **قانون توقيت القاهرة (ADR-0027 — دفعة 35):** كل تاريخ مجرد في التوثيق والتقارير وملفات الحالة يُكتب بتوقيت Africa/Cairo بصرف النظر عن منطقة الوكيل (لا يُستخدم تاريخ جهاز الوكيل أبدًا)؛ طوابع الآلة المخزنة تبقى ISO-8601 UTC بلاحقة Z (طبقة ADR-0013)؛ طابع الالتزام في git هو المرجع عند أي التباس.
- **العلنية مؤقتة للمراجعة** (ADR-0019): قاعدة «لا يوضع في العلني ما لا يصح بقاؤه عامًا أبدًا» — والتحول إلى خاص عند الاكتمال بقرار D-14.
- **لا أسرار هنا أبدًا** — انظر `SECURITY.md`.

## كيف تعمل أي جلسة جديدة؟

1. اقرأ `STATE.md` (الحالة والقرارات المعلقة).
2. اقرأ `PLAN.md` (الخطة المعروضة) وADR ذات الصلة — **وللمهام المعمارية والتكاملية ورؤية العقل الموحد: [المرجع المعماري المركزي](docs/04-architecture/unified-brain-architecture-2026-12-07.md) و[سجل المصادر الموحد](references/source-registry.md)**.
3. عند إنجاز أي دفعة: حدّث `STATE.md` + سجّل القرار (ADR عند الحاجة) + commit/push إلى `main` (طوابع UTC).

</div>

---

# AlkemosAI (English)

**What this repository is:** the permanent home of the AlkemosAI project, now an **owned, accumulative intelligence system whose governing specialty (strategic decision ADR-0021) is an AI personal trainer at world-class professional level**: a specialized model (Modern Standard Arabic / Egyptian Arabic / English) trained in gated batches on ownership-friendly open weights (Apache-2.0/MIT only) — understanding nutrition and training science, calculating calories and macros precisely, designing personalized diet and training programs, analyzing client cases and progress, detecting plan errors and contradictions, and conversing with clients and following up like a real professional coach. It is surrounded by **four owned accumulation layers** (data & knowledge · memory with conflict detection & versioning · **skills** · weights), fed primarily by the **main Alkemos production repository (`alkemos-aws`) through an automatic change-discovery watcher**, plus an **independent external-research pipeline** (strict separation between collection and adoption). Every new learning — knowledge, skill, or weights — passes a **bilingual acceptance gate** (G-K/G-S/G-Q). All assets live in owned, portable files. **Article writing, SEO/GEO/AEO and content production are deferred to a later phase after model maturity (a unified deferral register — nothing deleted).**

**Documented extension (ADR-0026, 2026-12-07):** above this program, a strategic extension is adopted as direction — a model-independent **Knowledge Bank** (nine separated layers), a **Unified Brain** eventually able to perform full coach functions and execute client requests through a contract-based **Tools Gateway** (registered, versioned, permissioned, fully traced), and a **standalone app** beside the Alkemos site managing the whole system — all **documented design that opens no operational door by itself**; every gate stays behind its owner decision (D-19 app · D-20 tool bridge · D-17/D-15 real data). Binding reference: [Unified Brain Architecture (Arabic)](docs/04-architecture/unified-brain-architecture-2026-12-07.md) · evidence: [Source Registry](references/source-registry.md).

**Explicit non-goals (ADR-0007):** never run to serve users; never replace or modify Alkemos's current AI system; never touch Alkemos production, servers, databases or providers (including production SEO changes — the expertise track produces recommendations only); not an API-aggregation facade. **They remain literally in force until each gate is explicitly opened by an owner decision (ADR-0026).** **The repository is public temporarily for review only and converts to private at project completion (ADR-0019 / decision D-14).**

**Status (batch 35 — 2026-12-07 Africa/Cairo):** an **execution batch (CPU-only, zero cost)** — Phase 1 of the batch-34 plan: **training data v0.2 is ready for the remedial session** (data + evidence + tests): the **KB-C policy pack** (CARD-0001..0008), a **balanced v0.2 mix** (4,522 records, 10 files, six categories, 40% category cap enforced — foods down from 60.75% to 35.4%, real thinking in `think`, medical-referral and multi-turn-dialogue categories), a **frozen extended critical sample** (20 cases), the **KB-A periodic derivation cycle** (first committed candidate + byte-identical v0.1 rebuild proof), engine tests **490/490** (KB-C +54) and mix regression tests **23/23** — the **Cairo time law (ADR-0027)** now governs documentation dates (machine stamps stay UTC). The remedial session, the mix decision and D-15/D-17 await the owner (no GPU, no Kaggle, no approved-training-settings changes). Earlier: batch 34 — a **review & documentation-only batch** ([batch-34 report](docs/01-strategy/batch-34/batch-34-report.md)): fresh live inspection of both repos, engine tests **436/436 re-run**, content-drift measurement since the v0.1 derivation (curated libraries byte-stable; new additions unlinked with no periodic derivation mechanism), and independent re-verification of the quality-regression root-cause review (confirmed). Outputs: a four-way classification of learnable sources (linked · unlinked · conditional/prohibited — E1 conditional, E2 excluded, customer data forbidden · needs-building), an **executable Knowledge Bank design** (KB-A periodic derivation cycle · KB-C policy pack from CARD-0001..0008 generating real-thinking derivation examples), and a **regression remediation plan** (balanced v0.2 mix + completed cosine horizon + clean base + expanded frozen critical sample + binding success/fail conditions — one remedial session ≈6.9 GPU-h after the 2026-12-12 Kaggle quota renewal, **no GPU before data-readiness proof and owner approval**). **Base model Jais-3-32B stays (ADR-0025)** — the regression is proven to come from training inputs, not the base. Earlier: batch 33 (ADR-0026 knowledge bank / unified brain / standalone app — documentation only) · batch 32 (actual training + fixes) · batch 25 (D-5/ADR-0025 Jais-3-32B) · batch 24 (ADR-0024 training-first) · batch 17 (ADR-0023 unified identity) · batch 12 (M1 closed, M2 opened) · batch 11 (ADR-0021). **No user is served; no financial commitment created; Alkemos production untouched. Time law (ADR-0027):** documentation dates in Africa/Cairo regardless of agent timezone (machine-stored stamps stay ISO-8601 UTC per ADR-0013). **Governance:** owner Ahmed approves every production- or budget-affecting decision; no secrets ever (`SECURITY.md`); new sessions start at `STATE.md`.
