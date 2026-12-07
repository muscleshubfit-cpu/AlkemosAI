# AlkemosAI

**AlkemosAI — مشروع مستقل لبناء نظام معرفي مملوك يتعلم ويتراكم، تخصصه الحاكم (ADR-0021) مدرب لياقة شخصي ذكي بمستوى احترافي عالمي (عربي فصحى/مصري + إنجليزي)، مع رؤية موسعة موثقة (ADR-0026): بنك معرفة مستقل عن النموذج، وعقل موحد، وتطبيق مستقل قيد التصميم | A standalone project building an owned, accumulative intelligence system — an AI personal trainer at world-class professional level (MSA/Egyptian Arabic + English), plus a documented extension (ADR-0026): a model-independent Knowledge Bank, a Unified Brain, and a standalone app in design**

<div dir="rtl" align="right">

## ما هذا المستودع؟ (مراجعة v2.3 — 2026-12-07 UTC — ADR-0026)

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
- **الحالة الحالية (دفعة 33 — 2026-12-07 UTC — ADR-0026):** دفعة **توثيقية خالصة** أسست رؤية **بنك المعرفة والعقل الموحد والتطبيق المستقل** (قرار ADR-0026 + [المرجع المعماري المركزي](docs/04-architecture/unified-brain-architecture-2026-12-07.md) + [سجل المصادر الموحد](references/source-registry.md) + تحديث نقاط الدخول) — **توسيع اتجاهي فوق البرنامج القائم لا يفتح أي باب تشغيلي بذاته**: تنفيذ التطبيق المستقل خلف **D-19** · جسر الأدوات قراءة-فقط من الموقع خلف **D-20** · البيانات الحقيقية خلف **D-17/D-15**. **مسار النموذج (آخر حالة فعلية — دفعة 32 ختام 2026-12-07):** تدريب M3 اكتمل بأركانه الستة (505/3000 خطوة QLoRA على Jais-3-32B بقناة Kaggle · خسارة 0.960→0.303 · صفر OOM/NaN · محول ونقاط تحقق مرفوعة على HF `Alkemos/alkemosai-weights` باستئناف بارد مُثبت) — **وبأمانة كاملة: انحدار جودة موثق على مجسات الثبات قبل/بعد، وقرار مزيج البيانات (عينة/معدل/أفق) معلق على المالك**. **M4-ذاكرة:** المحرك `engine/` مبني ومختبر — **436/436 فحصًا أُعيد تشغيلها حيًا في دفعة 33** — فوق fixtures اصطناعية حصرًا؛ التشغيل على بيانات حقيقية معلق بحزمة **D-17**، وصفر أمثلة معتمدة عبر G-EX حتى الآن، وطبقة المهارات بنية فارغة. **C1 نشط** (21 digest — آخر تشغيل 2026-12-07T06:04Z عند `b8cf8b13` = رأس المصدر). سابقًا: دفعة 32 (التدريب الفعلي وإصلاحاته) · دفعة 25 (D-5/ADR-0025: ‏Jais-3-32B أساسًا) · دفعة 24 (ADR-0024: التدريب أولًا والتشغيل مؤجل) · دفعة 17 (ADR-0023: الهوية الموحدة) · دفعة 12 (إغلاق M1 وفتح M2) · دفعة 11 (ADR-0021: تخصص المدرب).
- مسموح: البحث والتخطيط والتوثيق والفحص/الرصد القرائي قراءة-فقط. ممنوع دون موافقة مستقلة: تعديل كود Alkemos أو مزوديه أو خوادمه (أو إنتاجه ولو لتحسين SEO)، الشراء أو الاشتراكات، بدء التدريب، فتح أي تدفق بيانات عملاء.
- **قانون التوقيت (ADR-0013):** كل طابع مخزن UTC (ISO-8601 بلاحقة Z)؛ المحلي يوثق بإزاحته (المالك: Africa/Cairo).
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

**Status (batch 33 — 2026-12-07 UTC, ADR-0026):** a **documentation-only batch** established the Knowledge Bank + Unified Brain + standalone-app vision (ADR-0026 + central architecture reference + unified source registry + entry-point updates) — a prospective extension opening no operational door by itself (app = D-19 · tool bridge = D-20 · real data = D-17/D-15, all pending). **Model track (batch 32, 2026-12-07):** M3 training completed with all six pillars (505/3000 steps QLoRA on Jais-3-32B via Kaggle · loss 0.960→0.303 · zero OOM/NaN · adapter + checkpoints on HF `Alkemos/alkemosai-weights` with proven cold-resume) — **with full honesty: a proven quality regression on stability probes, and the data-mix decision (sample/rate/horizon) is pending with the owner**. **M4-memory:** the engine is built and tested — **436/436 re-run live in batch 33** — over synthetic fixtures only; real-data activation awaits D-17, zero G-EX-approved examples so far, skills layer empty. **C1 active** (21 digests, latest 2026-12-07T06:04Z at `b8cf8b13`). Earlier: batch 32 (actual training + fixes) · batch 25 (D-5/ADR-0025 Jais-3-32B) · batch 24 (ADR-0024 training-first) · batch 17 (ADR-0023 unified identity) · batch 12 (M1 closed, M2 opened) · batch 11 (ADR-0021). **No user is served; no financial commitment created; Alkemos production untouched. Time law (ADR-0013):** all stored timestamps UTC; local times documented with their offset. **Governance:** owner Ahmed approves every production- or budget-affecting decision; no secrets ever (`SECURITY.md`); new sessions start at `STATE.md`.
