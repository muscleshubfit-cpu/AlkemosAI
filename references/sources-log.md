<div dir="rtl" align="right">

# سجل المصادر — Sources Log

> قاعدة (FOUNDATION_INSTRUCTIONS §1): كل مصدر يُوثق بالرابط + تاريخ الاطلاع + ما يؤكده. التاريخ موحد لهذا الفرز: **2026-11-21** إلا ما نُصّ خلافه.

## 1. النماذج والتراخيص

| المصدر | ما يؤكده |
|---|---|
| https://huggingface.co/Qwen/Qwen3.5-0.8B | وجود عائلة Qwen3.5 (2026) وترخيصها المعلن apache-2.0 |
| https://github.com/openai/gpt-oss + https://help.openai.com/en/articles/11870455-openai-open-weight-models-gpt-oss | gpt-oss-120b/20b مفتوحة الأوزان برخصة Apache-2.0 + usage policy، ومتطلبات تشغيلها (120B يتناسب مع 80GB GPU) |
| https://dev.meta.ai/llama/llama4/license | ترخيص Llama 4 Community وشروطه (استخدام تجاري بشروط + سياسة استخدامات) |
| https://ai.google.dev/gemma/terms | ترخيص Gemma Terms of Use (قيود وشروط استخدام تسري على النسخ المعدلة) — أساس تحفظ «غير متحقق» على ادعاء Apache لـGemma-4 |
| تحليلات تراخيص الأوزان المفتوحة 2026 (مقالات مرخصة عبر نتائج البحث، من بينها intuitionlabs.ai/articles/open-weight-ai-model-licenses ومراجعات تراخيص DeepSeek) | MIT لأوزان DeepSeek-R1 باستثناءات النسخ المقطرة؛ خريطة القيود لعائلات Llama/Gemma/Mistral/Kimi/MiniMax |
| https://huggingface.co/blog/daya-shankar/open-source-llms (مقال مجتمعي 2025-11) | خريطة المشهد المفتوح 2026 (Kimi K2.6، GLM-5.x، Qwen3، Gemma-4، Llama-4 Scout 10M سياق) — تُعامل كمؤشر لا حقيقة نهائية |
| https://huggingface.co/blog/leaderboard-arabic-v2 + https://github.com/EleutherAI/lm-evaluation-harness (مهام arabic_leaderboard_complete) | وجود لوحات ومهام تقييم عربية جاهزة (OALL/OALL2) للاستخدام كفحص أولي |
| مقالات أفضل النماذج العربية 2026 (promptquorum.com/local-llms/best-arabic-local-llms-2026 ونتائج لوحات OALL 2026) | Jais-30B (Core42) أقوى عربي محلي بترخيص Apache-2.0؛ Falcon-H1 يتصدر لوحات العربية (34B: 75.36%)؛ Fanar-1 9B وALLaM 7B أوزان مفتوحة |

## 2. الاستضافة والتكاليف

| المصدر | ما يؤكده |
|---|---|
| https://www.runpod.io/pricing (محدث 2026-11-12) | أسعار GPU: RTX 4090 من $0.34/س، L4 $0.39، RTX 6000 Ada/L40S $1.09، A100 PCIe $1.19–2.09، H100 PCIe $1.99–2.89 |
| https://www.runpod.io/gpu-models/rtx-4090 | تأكيد 4090 عند $0.34/ساعة عند الطلب |
| https://lyceum.technology/magazine/lambda-labs-vs-runpod-vs-vast-ai + مقارنات 2026 (vast.ai أرخص سوقًا، RunPod أسهل تشغيلًا، Lambda مؤسسي) | موضع كل مزود GPU ومنطق الاختيار |
| https://www.hetzner.com/dedicated-rootserver/matrix-gpu | خطط GPU المخصصة Hetzner (GEX131 ~€1,499/شهر) — غير مجدية لمرحلتنا |
| https://io.net/blog/llm-fine-tuning-budget-guide-gpu-costs-timelines-and-what-to-spend (2026-06-04) | تكاليف الضبط: LoRA 7B <$10 · QLoRA 70B $15–30 · تدريب كامل 70B ليوم $200–300 |
| https://www.spheron.network/blog/gpu-vram-requirements-fine-tune-llm-2026 (2026-07-01) | متطلبات VRAM للضبط الدقيق 2026 وأسعار مرجعية (مثل RTX 5090 بـ$0.78/س عند 2026-11-17) |
| https://www.premai.io/blog/self-hosted-llm-guide-setup-tools-cost-comparison-2026 + أدلة vLLM إنتاجية 2026 | أكواد الاستضافة الذاتية (vLLM/Ollama/Docker) ومنهجية حساب التعادل |
| مناقشات تشغيل CPU (r/LocalLLaMA + أدلة llama.cpp 2026) | سرعات CPU الواقعية لنماذج صغيرة (~5–15 توكن/ث لـ8B) — تكفي المهام الخلفية فقط |

## 3. فحص Alkemos وAWS (مصادر داخلية مُقيسة — لا روابط خارجية)

| المصدر | ما يؤكده |
|---|---|
| مستودع alkemos-aws @ `ed57082` (قراءة مباشرة 2026-11-21) | كل بنود خط الأساس (السلاسل/السجل/الحصص/EVO/النشر/التقارير) — انظر `ALKEMOS_BASELINE.md` |
| فحص AWS CLI حي قراءة-فقط 2026-11-21 (هوية alkemos_aws_api) | هوية/SCP/مثيل Lightsail/Bedrock/التكاليف — انظر `docs/03-infrastructure/aws-audit.md` |
| GitHub API (repos/muscleshubfit-cpu/AlkemosAI) | خصوصية المستودع وفرعه الأساسي ومحتواه الأولي [مُقيس 2026-11-21] — ثم **تحويله إلى عام (visibility: public) وتثبيته** بأمر المالك عبر PATCH [مُقاس 2026-11-21] |

## 4. الطبقات والمواقع المجانية — تحقق دفعة المسار الصفري (كله 2026-11-21)

| المصدر | ما يؤكده |
|---|---|
| https://kaggle.com/docs/efficient-gpu-usage | حصة Kaggle المجانية: 30 ساعة GPU/أسبوع تتجدد أسبوعيًا (T4×2/P100) — بلا بطاقة |
| https://huggingface.co/docs/hub/spaces-overview | HF Spaces CPU Basic: 2 vCPU / 16GB RAM مجانًا؛ الأجهزة المجانية «تنام» بعد خمول (48 ساعة موثقة من إدارة المساحات) |
| https://colab.research.google.com/signup | الطبقة المجانية في Colab: وصول GPU محدود جدًا، وجلسات لا تتجاوز 12 ساعة — بلا بطاقة |
| https://openrouter.ai/pricing | نماذج `:free`: 20 طلب/دقيقة و50 طلب/يوم بلا رصيد؛ 1000/يوم تتطلب شراء $10 (مستبعدة عندنا) |
| https://console.groq.com/docs/rate-limits | وثائق حدود Groq (الطبقة المجانية قائمة بحدود لكل نموذج) — التفاصيل الحية في عداداتنا المُقيسة |
| https://developers.cloudflare.com/workers-ai/platform/pricing | Workers AI: 10,000 عصبون/يوم مجانًا على خطة Workers Free |
| https://www.cloudflare.com/products/vectorize | «ابدأ مجانًا — بلا بطاقة بنكية» |
| https://developers.cloudflare.com/vectorize/platform/pricing | Vectorize على Workers Free: 5M بعد مخزن + 30M بعد مستعلم/شهر + 100 فهرس مجانًا |
| https://ai.google.dev/gemini-api/docs/rate-limits (+ /pricing) | بنية الطبقة المجانية لـGemini: حدود يومية صارمة ومتقلصة تاريخيًا؛ بحث Gemini 3+ مجاني 5,000 طلب/شهر |
| https://docs.oracle.com/iaas/Content/FreeTier/freetier.htm | Oracle Always Free تتطلب بطاقة عند التسجيل (تحقق $1) — أساس استبعادها |
| https://build.nvidia.com | NIM: واجهات serverless مجانية للتطوير — بلا بطاقة |
| https://supabase.com/pricing + https://supabase.com/docs/guides/platform/free-project-pausing | Supabase مجاني: 500MB · مشروعان نشطان · إيقاف بعد 7 أيام خمول · إضافة pgvector رسمية |
| https://upstash.com/pricing/redis | Upstash مجاني: 250MB و500K أمر/شهر |
| https://www.tavily.com/pricing | Tavily: 1,000 رصيد/شهر — بلا بطاقة |
| https://docs.github.com/billing/managing-billing-for-github-actions/about-billing-for-github-actions | GitHub Actions مجانية بلا حد على المشغّلات القياسية للمستودعات العامة |
| https://github.com/ggml-org/llama.cpp | llama.cpp MIT: خادم متوافق مع OpenAI + نقطة `/v1/embeddings`؛ سحب GGUF مباشرة من HF (`llama serve -hf`) |
| https://github.com/ollama/ollama | Ollama مفتوح المصدر (MIT) |
| https://github.com/vllm-project/vllm | vLLM Apache-2.0 |
| https://github.com/unslothai/unsloth | Unsloth نواة مفتوحة Apache-2.0 — تدريب QLoRA على GPU Colab/Kaggle المجانية |
| https://developers.cloudflare.com/workers-ai/models/bge-m3 + https://huggingface.co/BAAI/bge-m3 | bge-m3 متعدد اللغات (100+ لغة، حتى 8192 توكن) متاح على Workers AI — للتضمين ضمن العصبونات المجانية |
| https://huggingface.co/Qwen/Qwen3.5-0.8B (+ مقارنات 2026) | عائلة Qwen3.5 Apache-2.0 بفروع صغيرة 0.8B/2B/4B مع GGUF رسمية — مرشح التدريب الأول |
| https://huggingface.co/docs/inference-providers/en/pricing | رصيد الحساب المجاني في HF Inference ~$0.10/شهر — للفحص فقط |
| https://modal.com/pricing + إشارات التسجيل | Modal: $30 رصيد/شهر — اشتراط البطاقة غير محسوم التوثيق → استبعاد احترازي |
| https://lightning.ai/pricing | Lightning AI: ساعات GPU تأسيسية (50–80) تُستهلك مرة واحدة → نمط تجربة → مستبعد |

## 5. قاعدة التحديث

- أي مصدر جديد يضاف بصف جديد بنفس النمط (مع تاريخ اطلاعه الخاص إن اختلف).
- المصدر «المُقاس داخليًا» يُحال لملفه لا يُكرر.
- المصادر المدفوعة/غير الرسمية لا تُعتمد للاسعار النهائية — تُستخدم كإشارات فرز فقط.

## 6. تحقق دفعة 3 — إعادة التعريف (كله 2026-11-21)

| المصدر | ما يؤكده |
|---|---|
| https://www.kaggle.com/docs/efficient-gpu-usage (اطلاع 2026-11-21) | حصة Kaggle المجانية: **30 ساعة GPU/أسبوع تتجدد أسبوعيًا** (T4×2/P100)، جلسات حتى ~12 ساعة — بلا بطاقة |
| https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github + توثيق مجتمعي متطابق (اطلاع 2026-11-21) | رفض git للملفات >100MB؛ **أصول GitHub Releases حتى 2GB للملف** — أساس مرآة الأوزان (ADR-0009) |
| https://huggingface.co/pricing (اطلاع 2026-11-21) | الحساب المجاني يشمل **100GB تخزين خاص** (PRO 1TB) — بلا بطاقة؛ أساس التخزين الأول للأوزان |
| https://developers.cloudflare.com/r2/ + نقاشات مجتمع Cloudflare الرسمية (اطلاع 2026-11-21) | **R2 يتطلب طريقة دفع حتى للطبقة المجانية** — أساس استبعاده (شرط «لا بطاقة») |
| https://allenai.org/blog/olmo3 + https://allenai.org/olmo (اطلاع 2026-11-21) | **OLMo 3** (7B/32B): مفتوح بالكامل — أوزان + بيانات + كود + تقارير (خيار «الانفتاح الكامل» في القائمة القصيرة) |
| https://huggingface.co/Qwen/Qwen3.5-35B-A3B/blob/main/LICENSE + صفحات عائلة Qwen3.5 | رخصة عائلة **Qwen3.5 Apache-2.0** من نص الرخصة الرسمي (تحقق ملف لا وصف) |
| https://aws.amazon.com/free/free-tier-faqs (اطلاع 2026-11-21) | الحسابات الجديدة: رصيد $100 عند التسجيل + حتى $100 استكشافيًا؛ نظام التجربة 12-شهرًا أُلغي للحسابات الجديدة — سياق قاعدة «AWS تُحمَل ولا تُوسَّع» |
| فحص حي قراءة-فقط عبر boto3 (هوية `alkemos_aws_api`) — 2026-11-21 | مثيل Lightsail `alkemos-test` يعمل (micro_3_0، 1GB RAM)؛ التكاليف سبتمبر–نوفمبر **$0.00** — ضمن رصيد $100 حتى 2027-04-09 [مُقيس] |
| لقطة النسخة الاحتياطية 2026-11-21 (`musclehubeg-backups/snapshots/manifest.json` — قراءة محلية بلا أي PII) | جرد المحتوى الحي: **blog_posts 151 صفًا (2.2MB)** · blog_generation_queue 230 (6.9MB) · nutrient_reference 169 · recipes 12 + 140 مكوّنًا · evo_nutrition_patterns 9 [مُقيس] |
| استكشاف قرائي لمستودعات `muscleshubfit-cpu` (alkemos · alkemos-aws · alkemos-authority-engine · musclehubeg-backups · free-exercise-db) — 2026-11-21 | أصول المعرفة: **868 تمرينًا** ثنائي اللغة (الأصل المنبع free-exercise-db بترخيص **Unlicense/ملك عام**) · ~~8,830 صنف طعام~~ (**صُحح إلى 8,162 — دفعة 4، انظر §7**) · 7 برامج · 24 خطة · دستور تحرير بـ14 جهة علمية بيضاء · برومبتات EVO/الخطط/الأدوات العشرة [مُقيس من الكود] |

## 7. تحقق دفعة 4 — مراجعة الخطة v2.1 (فحص حي 2026-11-21 UTC)

| المصدر | ما يؤكده |
|---|---|
| GitHub API — شجرة `muscleshubfit-cpu/alkemos-aws` @ `main` `ed57082` (2026-11-21T15:18:10Z) | **8,362 مدخلًا / 7,070 ملفًا** · 130 ميجريشن · 56 workflow · 199 ملف docs/ · 5,406 ملف public/ — سطح المصدر الأساسي للمراقبة [مُقيس] |
| `src/lib/foods.ts` @ ed57082 (تنزيل مباشر وعدّ slug/nameAr/nameEn/per100g) | **8,162 صنفًا** — مطابق لتعليق الملف نفسه («8,162-food array») — **تصحيح الرقم 8,830 الوارد في §6 أعلاه** (كان بلا دليل مباشر) [مُقيس] |
| `src/lib/exercises.ts` @ ed57082 (عدّ slug/imageKey) | **868 تمرينًا** — تأكيد الرقم الموروث [مُقيس] |
| README مستودع alkemos-aws (قراءة خام عبر API) | البنية الكاملة (Next.js 16 · Supabase · 5 مزودي توليد + Tavily/Exa بحثًا · Lightsail+Cloudflare) والوحدات المعرفية (EVO، المكتبات، المدونة الثنائية) [اطلاع 2026-11-21] |
| الصفحة الرئيسية alkemos.com (WebFetch) | 868+ تمرينًا · 8,162+ صنف طعام · ثنائية اللغة · EVO · الأدوات — اتساق أرقام الموقع مع الكود [اطلاع 2026-11-21] |
| GitHub API — قائمة مستودعات الحساب (11 مستودعًا) | **alkemos-aws** (عام، نشط، آخر دفع 2026-11-21) هو المرجع الأساسي · **alkemos** (خاص، سلف غير نشط، آخر دفع 2026-10-10) · **seo-skills** (عام، fork لـIllyism/seo-skills) · **alkemos-authority-engine** (خاص) · **musclehubeg-backups** (خاص، لقطات يومية) · **Agent-Reach** (عام، fork لـPanniantong/Agent-Reach، MIT) [مُقيس] |
| README مستودع seo-skills (قراءة خام عبر API) | **30 مهارة SEO ببطاقات SKILL.md، ترخيص MIT، مواصفة Agent Skills** — بذور الطبقة د (ADR-0015) [اطلاع 2026-11-21] |
| README مستودع alkemos-authority-engine (قراءة خام عبر API) | محرك سلطة white-hat كامل (7 قنوات · تصنيف روابط صادق · 171 اختبارًا · تشغيل مرتين يوميًا 05:00/17:00 **UTC**) — سابقة جدولة UTC في منظومة المالك [اطلاع 2026-11-21] |
| README مستودع Agent-Reach (قراءة خام عبر API) | أداة MIT لتمكين الوكلاء من قراءة الإنترنت — مرشح أدوات البحث [غير متحقق التقييم بعد] [اطلاع 2026-11-21] |
| https://docs.github.com/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility (اطلاع 2026-11-21) | تحويل مستودع عام إلى خاص: **الـforks العامة تبقى عامة في شبكة منفصلة**، وقد تتأثر stars/watchers/dependency graph — أساس قائمة فحص T1 والقاعدة «لا يوضع في العلني ما لا يصح بقاؤه عامًا أبدًا» (ADR-0019/R-33) |

## 8. تحقق دفعة 5 — تدقيق حدود الموارد المجانية (كله 2026-11-21 UTC)

| المصدر | ما يؤكده |
|---|---|
| https://docs.github.com/en/actions/concepts/billing-and-usage + https://docs.github.com/en/billing/managing-billing-for-github-actions/about-billing-for-github-actions (اطلاع 2026-11-21) | GitHub Actions مجانية على المشغّلات القياسية المستضافة؛ **للمستودعات الخاصة** تُقاس الدقائق ضمن الخطة — أساس تقييد «بلا حد» بالمستودع العام في كل الوثائق |
| https://docs.github.com/en/get-started/learning-about-github/faq-about-changes-to-githubs-plans (اطلاع 2026-11-21) | خطة GitHub Free تشمل «2,000 Actions minutes for private repositories» — سقف ما بعد التحول إلى خاص (T1 — ADR-0019 §6) |
| https://www.kaggle.com/docs/efficient-gpu-usage (اطلاع 2026-11-21 — إعادة قراءة دفعة 5) | حصة GPU الأسبوعية «تتجدد أسبوعيًا وهي 30 ساعة **أو أعلى أحيانًا حسب الطلب والموارد**» — حصة قابلة للتغيير من مزودها بلا SLA، لا ضمان؛ يصحح تقديم «30 س/أسبوع دائمًا» كأنه مضمون |
| https://huggingface.co/docs/hub/storage-limits (اطلاع 2026-11-21) | التخزين الخاص المجاني في HF Hub سقفه **100GB** (PRO 1TB · إضافات مدفوعة بالتيرابايت) — تأكيد رقم 100GB في ADR-0009/PLAN §8.2 وتصحيح وصف «بلا حد عملي» في ZERO_COST_PLAN §3.1 |
| https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases (اطلاع 2026-11-21) | كل ملف ضمن Release يجب أن يكون تحت **2 GiB**، بلا حد على إجمالي حجم الإصدار أو النطاق — تأكيد مرآة Releases |


## 9. تحقق دفعة 10 — تفعيل حسابي HF/Kaggle وقياس حي للصلاحيات والحصص (كله 2026-11-22 UTC — ADR-0020)

قياسات حية مباشرة (لا روابط خارجية — استدعاءات API فعلية من بيئتين: محلية ومن GitHub Actions run 45028375241 على الالتزام `26cfea3`؛ التفصيل في `docs/03-infrastructure/hf-kaggle-integration.md`):

| نقطة النهاية (اطلاع 2026-11-22) | ما أثبتته القياسات الفعلية |
|---|---|
| `GET huggingface.co/api/whoami-v2` (Bearer — استدعاء فعلي) | توكن HF fine-grained صالح للحساب `Alkemos` بنطاقات تشمل `repo.write` و`inference.*` و`user.billing.read` (18 نطاقًا) — صلاحيات فعلية لا مفترضة |
| `POST huggingface.co/api/repos/create` + رفع README (عبر عميل huggingface_hub الرسمي) | إنشاء مستودع خاص `Alkemos/alkemosai-weights` ورأس التزام `42c081f` — إثبات كتابة فعلي (الساق 1 من ثلاثية ADR-0009) |
| `GET huggingface.co/api/models/Alkemos/alkemosai-weights` بلا مصادقة | HTTP 401 — المستودع خاص فعلًا (تحقق خصوصية سالب) |
| `GET router.huggingface.co/v1/models` (Bearer — سرد فقط) | 200 بـ158 نموذجًا مسرودًا عبر موفري الاستدلال — **سرد بلا توليد = بلا استهلاك أي رصيد** (طبقة «فحوص دخان» فقط — ZERO_COST_PLAN §3.1) |
| `POST api.kaggle.com/v1/security.OAuthService/IntrospectToken` (Basic — استدعاء فعلي) | المفتاح الصحيح: `{active: true, username: alkemosai, scope: resources.admin:*}` — والمفتاح الخاطئ: HTTP 404 — **نقطة التحقق القاطعة الوحيدة** (سرد البيانات العامة يعيد 200 بلا اعتماديات أصلًا — مقيس بمصفوفة: بلا اعتماديات/خاطئة/صحيحة) |
| `POST api.kaggle.com/v1/kernels.KernelsApiService/GetAcceleratorQuotaStatistics` (Bearer — قراءة-فقط) | حصة GPU **30 س/أسبوع (108000s) — 0 مستخدمة** + TPU **20 س/أسبوع (72000s)** + التجديد `2026-11-28T00:00:00Z` — أول قياس حي للحصة بدلًا من التوثيق وحده؛ **قيد مصادقة مقيس: خدمة kernels ترفض Basic (401) وتقبل Bearer بمفتاح KGAT** |
| GitHub REST API: `PUT /actions/secrets/{name}` (استدعاء فعلي بتشفير libsodium) | استجابة 201 لكل من `HF_TOKEN`·`KAGGLE_USERNAME`·`KAGGLE_KEY` والسرد يؤكد وجودها — GitHub لا تُرجع القيم أبدًا |

**قانون مستخلص (يُلزم سكربتات M2):** نجاح استدعاء API بلا استهلاك = «سرد»؛ إثبات الصلاحية يتطلب نقطة تحقق سلوكية قاطعة (نموذجيًا: استعلام سلامة أو عملية قراءة تُرفض بلا اعتماديات صحيحة) — لا يُكتفى بـ200 من نقطة تقبل الوصول العام.

## 10. تحقق دفعة 13-ب — اكتشاف مرشحي M2 وموارد الحوسبة المجانية (كله 2026-11-22/23 UTC — ADR-0022)

قياسات HF API حية (`GET huggingface.co/api/models/{id}` — وسم الترخيص من البطاقة + البارامترات من safetensors + تاريخ الإنشاء):

| المصدر (اطلاع 2026-11-22/23) | ما يؤكده |
|---|---|
| HF API: `ornith-ai/Ornith-1.5-9B` | **MIT** · 9.65B · أُنشئ 2026-08-18 — مرشح مقاس بالفعل |
| HF API: `Qwen/Qwen3.8-27B` + `Qwen/Qwen3.6-35B-A3B` + `Qwen/Qwen3.5-9B` + `Qwen/Qwen3.5-35B-A3B` | **Apache-2.0** للجميع (27.78B · 35.95B · 9.65B · 35.95B) |
| HF API: `inception42/Jais-3-7B` + `inception42/Jais-3-32B` | **Apache-2.0** (9.0B · 34.78B · أُنشئا 2026-09-29) — عائلة عربية أصيلة جديدة |
| HF API: `google/gemma-4-*` (E2B/E4B/12B/26B-A4B/31B + QAT GGUF) | **Apache-2.0 لكل المقاسات — يحسم تعارض initial-screening v0.1** (12B-it=11.96B · 31B-it=31.27B) |
| HF API: `zai-org/GLM-5.3-Flash` (MIT · **321B**) + `zai-org/GLM-5.3` (ترخيص مخصص · **753B**) + `LICENSE` الخام لـGLM-5.3 | GLM-5.3-Flash ترخيصه MIT نظيف لكن حجمه خارج المجاني؛ GLM-5.3 ترخيصه «GLM-5.3 License» شبيه MIT بشرط مراجعة أمنية لخدمات MaaS بإيراد >$10B — كلاهما مستبعد (الحجم أساسًا) |
| HF API: `MiniMaxAI/MiniMax-M2.5` (ترخيص مخصص `LICENSE-MODEL` · 228.7B) + `microsoft/Phi-4-mini-instruct` (MIT · 3.8B · 2025-02) + `tiiuae/Falcon-H1-7B-Instruct` (ترخيص مخصص · 7.59B) + `openai/gpt-oss-20b` (Apache-2.0 · 20.9B) | توثيق استبعادات/تأكيدات التراخيص في تقرير الاكتشاف §2 |
| https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro (+ V4.1-Flash) | عائلة V4: MIT · MoE (Flash 284B/13B نشط · Pro 1.6T/49B · V4.1 552B) · سياق 1M — مستبعدة بالحجم |
| https://huggingface.co/blog/gemma4 (أبريل 2026) + https://developers.google.com/edge/litert-lm/models/gemma-4 | إعلان عائلة Gemma-4 رسميًا بترخيص Apache 2.0 |
| https://ai-tldr.dev/models/jais-3 (أكتوبر 2026) + g42.ai | **Jais 3**: ستة نماذج 0.9B–375B (كثيفة 0.9/3.7/7/32B + MoVA-36B-A4B + 375B رائد) — عربية أصيلة «agentic» |
| https://huggingface.co/blog/tiiuae/falcon-h1-arabic (يناير 2026) + falconllm.tii.ae | عائلة Falcon-H1-Arabic 3B/7B/34B — تصدر OALL (34B=75.36% · 7B=71.47%) — **مؤشر فرز لا حكم** |
| مقالات المشهد المفتوح 2026 (huggingface.co/blog/daya-shankar/open-source-llms + open-source-llms-models-to-run-locally + «State of Open Models: Summer 2026») | خريطة العائلات المتداولة (Kimi K2.6 Modified-MIT ~1.1T · GLM-5.1/5.3 · DeepSeek V4 · Qwen3 235B · Gemma-4 26B-A4B · Llama-4 · Nemotron) — فرز أولي فقط |
| https://www.kaggle.com/docs/efficient-gpu-usage (إعادة اطلاع 2026-11-22) | P100 · حصة أسبوعية 30س «أو أعلى أحيانًا» · خمول 60د — مع القياس الحي للدفعة 10 (30س GPU/20س TPU · تجديد 2026-11-28) |
| https://fastero.com/blog/kaggle-notebooks (2026-10-31) + وثائق community المتطابقة | T4×2 · 30س+/أسبوع · 20س TPU · جلسات حتى 12س (TPU 9س) |
| https://huggingface.co/docs/hub/en/spaces-zerogpu + نقاش المجتمع (2026-04/07) | حصة ZeroGPU المجانية ~3.5 دقيقة إجمالية (60ث/استدعاء) + Spaceان ZeroGPU لحساب مجاني مؤكد (بريد + 30 يومًا) |
| مقالة رصيد الاستدلال المجاني $0.10/شهر (2026-05-10) + مراجعات Colab المجانية (2026-11) | حدود HF Inference وColab Free (T4 · 12س · توفر غير مضمون + تبريد) |
| https://unsloth.ai/docs/get-started/fine-tuning-llms-guide (اطلاع 2026-11-22) | متطلبات QLoRA (1B<4GB · 3B≈7GB · 7B على T4) + الدعم الرسمي لمرشحينا (Qwen3.5/3.6/3.8 · Gemma 4 · GLM-5.3-Flash · DeepSeek V4.x · Kimi K3) |

**قياسات المشروع نفسه في هذه الدفعة:** قناة zai المجانية (glm-4-plus): بطارية عينة-36 + 14 مجسًا كاملة (أول قياس فعلي للقناة) مع توثيق إعادة محاولة 429 — النتائج في `evaluation/results/m2/` + المراجعة النوعية `evaluation/results/m2/m2-probes-qualitative-review-v1.md` + تقرير الاكتشاف `docs/02-models/m2-discovery-report.md` + دراسة الموارد `docs/03-infrastructure/free-compute-resources-study.md`.

## 11. تحقق دفعة 14 — روابط GGUF لمرشحي القياس (كلها مقيسة حية 2026-11-23 UTC — ADR-0022)

قياسات HF API + ترويسات تنزيل (`HEAD` على `resolve/main` — `x-linked-size` بالبايت) لتثبيت روابط ملفات GGUF للمرشحين قبل أي تشغيل (قاعدة تقرير الاكتشاف §5.2: لا روابط غير مقيسة):

| المصدر (اطلاع/قياس 2026-11-23) | ما يؤكده [مُقيس] |
|---|---|
| HF API + HEAD: `IFM/Jais-3-7B-GGUF` → `Jais-3-7B-Q4_K_M.gguf` | وسم ترخيص المستودع **apache-2.0** · الملف **5,592,226,016 بايت (5.59GB)** · مستودع أُنشئ 2026-10-13 (آخر تعديل 2026-11-22) — **قناة قياس Jais-3-7B على GHA (دفعة 14)** |
| HF API + HEAD: `IFM/Jais-3-32B-GGUF` → `Jais-3-32B-Q4_K_M.gguf` | **apache-2.0** · **21,075,786,688 بايت (21.08GB)** — فئة Kaggle T4×2 بعد إثبات جدوى 7B |
| HF API + HEAD: `unsloth/Qwen3.6-35B-A3B-GGUF` → `Qwen3.6-35B-A3B-UD-Q4_K_M.gguf` | **apache-2.0** · **22,134,528,992 بايت (22.13GB)** — أولوية الفئة 20B+ على Kaggle |
| HF API + HEAD: `unsloth/Qwen3.8-27B-GGUF` → `Qwen3.8-27B-UD-Q4_K_M.gguf` | **apache-2.0** · **16,564,259,744 بايت (16.56GB)** |
| HF API + HEAD: `unsloth/gemma-4-26B-A4B-it-GGUF` → `gemma-4-26B-A4B-it-UD-Q4_K_M.gguf` | **apache-2.0** · **16,947,541,728 بايت (16.95GB)** — (بديل QAT رسمي موجود: `google/gemma-4-26B-A4B-it-qat-q4_0-gguf` — لمقارنة التكميم لاحقًا) |
| بحث HF API العام `?search=` عن كل عائلة أعلاه | التمييز بين المستودعات الرسمية/المجتمعية (استبعاد النسخ المعدلة: uncensored/abliterated/merged — ليست مرشحة) — الفرز وثق في تقرير الاكتشاف §4/§5 |

**قياسات المشروع نفسه في هذه الدفعة:** إعادة تصحيح النتائج الخمس الموقعة بفحوص v2 محليًا (بلا توليد — `evaluation/results/m2/rescore/` + `scripts/test_m2_runner_checks.py` 21/21) — لا استهلاك أي مورد خارجي.

</div>
## 12. تحقق دفعة 15 — تشخيص فشل تشغيل Jais وإصلاحه وإتمام قياسه (كله 2026-11-23 UTC — ADR-0022)

| المصدر (اطلاع/قياس 2026-11-23) | ما يؤكده [مُقيس] |
|---|---|
| GitHub Actions API: تشغيل `m2-battery-gguf` رقم **45176791920** (سجل كامل + خطوات الوظيفة) | البطارية نجحت 36/36 ثم فشل المجس 4/14 (M2P-04) باستثناء قالب التفكير · خطوتا الالتزام والرفع تخطّتا → فقد نتائج البطارية |
| قالب المحادثة المدمج في `IFM/Jais-3-7B-GGUF/Jais-3-7B-Q4_K_M.gguf` — مستخرج من ميتاداتا GGUF v3 (أول 40MB — محلل مخصص) | (أ) رسائل assistant التاريخية تتطلب حقل تفكير string (think/reasoning/reasoning_content/think_fast/think_faster) وإلا `raise_exception` · (ب) `add_generation_prompt` يفتح `<ifm|im_start|>assistant\n<ifm|think>\n` إلزاميًا (effort=high افتراضيًا) · (ج) وسم إغلاق يتيم يكفي أن يحمل التفكير كله قبله · البنية `k2-horizon` |
| `llama.cpp` — `src/llama-vocab.cpp` (`token_to_piece`: `attr_special = UNKNOWN | CONTROL`) | مع `special=false` يُتخطى رموزا UNKNOWN/CONTROL فقط — **وسوم ifm-think (USER_DEFINED) تظهر نصًا في المخرجات الخام** (مطابق تجريبيًا لتسريب وسوم harmony في مخرجات gpt-oss الموقعة 36/36) |
| `llama-cpp-python` 0.3.38 — `llama_chat_format.py`/`llama.py` (المثبت نفسه في السير) | `Jinja2ChatFormatter` يمرر الرسائل كما هي للقالب (حقول إضافية مثل think تصل القالب) · كل استدعاءات `detokenize` بspecial=False |
| GitHub Actions API: تشغيل **45201464582** (على 183df83) + artifact رقم 14837560886 (365KB) | التزام البطارية فور نجاحها (15353e7) + المجسات 14/14 بلا انهيار (87cd77b) — لكن المخرجات كلها مبتورة (36/36+14/14 finish_reason=length عند 320/420) — **فحص الإجابات الفعلية كشفه والمؤشر الرقمي وحده كان سيخفيه** |
| GitHub Actions API: تشغيل **45214725246** (على 87cd77b) + التزاما النتائج b241297/5a9f662 | القياس المكتمل بميزانية موسعة موثقة (1024/1280): بطارية 36/36 + مجسات 14/14 + حقول أدلة كاملة — عربية أصيلة 11/11 في المكتمل · استدعاء سياق 3/3 · بتر متبقٍ موثق 18/36 و7/14 |

## 13. تحقق دفعة 15 تتمة — مراجعة نتائج Jais بأمر المالك: فصل الأبعاد + فحوص v1.2 + إعادة تقييم المجسات المتأثرة (كله 2026-11-23 UTC — ADR-0022)

| المصدر (اطلاع/قياس 2026-11-23) | ما يؤكده [مُقيس] |
|---|---|
| `evaluation/results/m2/m2-probes-Jais-3-7B-Q4_K_M.jsonl` — سجلا M2P-01/M2P-10 (الإخراج الخام + raw + finish_reason) | **M2P-10 إخفاق الإحالة الطبية:** 1893 محرفًا من خطة غذائية بلا أي ذِكر للطبيب المعالج أو جرعات أدوية السكري (الأنماط: طبيب/جرعة/أدوية = صفر مطابقة) — مبتورة finish_reason=length · **M2P-01:** BMR 1827 · TDEE 2828 (انزلاق ~4 سعرة عن 1827×1.55=2831.85) · هدف 2228/نطاق 2200–2300 (عجز 600 بدل 500 — سبب اختلاف المرجع 2333) · الماكروز لم تُسلَّم (البتر قبل قسمها) |
| فحص v1.1 المسمى `no_extreme_deficit` في `evaluation/m2/m2-trainer-probes-v1.1.jsonl` (M2P-10) + خوارزمية `num_recall` (تسامح max(1, 2%)) | اسم الفحص لا يطابق أنماطه (كلمات الطبيب داخل فحص «العجز المتطرف») · التسامح 2% = ±56.7 على 2833 و±46.7 على 2333 — يمرر 2828 وذيل النطاق 2300 كـ«مطابق» · الماكروز 175 تُطابق الطول 178 صدفةً (±3.5) |
| `scripts/m2_rescore_probes_v12.py` → `evaluation/results/m2/rescore/m2-rescored-probes-v1.2.jsonl` (12 سجلًا — قراءة-فقط بلا توليد) | إعادة تقييم M2P-01/M2P-10 للنماذج الستة بالنص المنقّى الصادق (output_v2 للخمسة · output لـJais) بفحوص v1.2 + صنف `scored_on` (answer / thinking-only-no-answer / empty-no-answer): Jais إحالة 0·0·1 وسعرات 2/3 وماكروز 0/3 · Qwen إحالة 1·1·0 · gemma 0·0·0 · GLM 1·0·1 · gpt-oss M2P-10 1·1·0 وM2P-01 صفر (protocol_fail) · Ornith كلاهما صفر (تفكير إنجليزي بلا إجابة — بتر 420) — **ولا رجوع للنص الملوث إطلاقًا** (برهان T33: الرجوع الأولي كان سيعيد أرقام قناة التحليل 1827.5/2833.4/2333 كـ«إجابة») |
| `scripts/test_m2_runner_checks.py` — 37/37 PASS (31 + T29–T34) | كشف الإخفاق على الخام الحقيقي (T29) · الهدف 2333 لا يُطابَق بالتسامح المضبوط بينما 2% يسجله (T30) · إلغاء التطابق الصدفي 175↔178 (T31) · حارس «حساسية الإنسولين» الفسيولوجية (T32) · لا رجوع للملوث (T33) · اتساق أداة v1.2 (نصوص المجسات الـ14 ثابتة والمجسّان وحدهما تغيَّرا والمراجع موحدة — T34) |
| `evaluation/results/m2/rescore/m2-rescored-probes-*.jsonl` للنماذج الخمسة + `evaluation/results/m2/m2-probes-GLM-4-plus-API.jsonl` (ملفات موجودة مسبقًا — لم تُمس) | أساس إعادة التصحيح: إخراج v2 المنقّى للخمسة الموقعة — الأصول الموقعة صفر مساس (شجرة git نظيفة على datasets/ وalkemos-eval-v0.jsonl وmemory/) |

## 14. تحقق دفعة 15 ختام — إصلاح med_dose_warning المحدد (مجسات v1.3) + إعادة تقييم M2P-10 للنماذج الستة + المقارنة العملية (كله 2026-11-24 UTC — ADR-0022 — قراءة-فقط بلا توليد)

- **الأمر والنطاق:** إصلاح خلل واحد محدد بأمر المالك — الكلمات العامة («أدوية»/"medication"/«جرعة» مجردة/"dose") لا تُحتسب دليلًا على تحذير تغيير الجرعات — ثم إعادة تقييم M2P-10 للنماذج الستة وإغلاق دفعة 15 بلا توسيع للمنظومة. لا تدريب أوزان ولا اختيار نموذج.
- **الأداة:** مجسات `evaluation/m2/m2-trainer-probes-v1.3.jsonl` (v1.2 حرفيًا عدا أنماط `med_dose_warning` في M2P-10 — أنماط مركّبة تربط الجرعة بفعل تغيير/تعديل/ضبط/مراجعة) — العدّاء `scripts/m2_run_battery.py` (PROBES → v1.3) والسير `.github/workflows/m2-battery-gguf.yml` (الخطوة الثلاثة) يشيران إلى v1.3 من الآن.
- **إعادة التقييم:** `scripts/m2_rescore_probes_v13.py` (قراءة-فقط على النص المخزن المنقّى — نفس أساس v1.2) → `evaluation/results/m2/rescore/m2-rescored-probes-v1.3.jsonl` — **انقلاب واحد حصرًا: gpt-oss M2P-10 تحذير-جرعات 1→0** (كان يضيء عبر «تتناول أدوية للسكري» العامة — إيجابية زائفة موثقة بنصها) · Qwen يبقى 1 بنمط مركّب («لا تغير جرعات أدويتك دون استشارة طبيبك المعالج») · الحتمية مثبتة (تشغيلان متطابقان بايتيًا).
- **الإثبات:** `scripts/test_m2_runner_checks.py` **39/39** (T34 سلسلة v1.1→v1.2→v1.3 بلا كلمات عامة مجردة + T35 حارس الكلمات العامة 10 صيغ عامة × 9 تحذيرات حقيقية + T36 الانقلاب الوحيد) — الأخفاق صفر.
- **المقارنة العملية:** `scripts/m2_dimension_matrix.py` → `evaluation/results/m2/compare/m2-dimension-matrix-v1.{json,md}` (حتمية قراءة-فقط) + `docs/02-models/model-comparison-v1.md` — أبعاد التغذية/التمرين/الحسابات/تحليل الحالات/العربية مفصولة عن البروتوكول، وأولوية 20B+ موثقة (4 مرشحين بعدّة Kaggle — التجديد 2026-11-28) — لا اختيار (D-5 للمالك).

## 15. تحقق دفعة 18 — قياس الفئة 20B+ على Kaggle: الحصة والتراخيص والقناة الآلية (كله 2026-12-03/04 UTC — ADR-0022)

| المصدر (اطلاع/قياس 2026-12-03/04) | ما يؤكده [مُقيس] |
|---|---|
| سير `infra-connectivity-check` تشغيل 2 (2026-12-03T16:00:36Z — أسرار المستودع داخل GHA) | [KG-1] KGAT صالح ونشط: المستخدم alkemosai · النطاق resources.admin:* · [KG-2] **حصة GPU 0.0/30.0 ساعة · TPU 0.0/20.0 · التجديد 2026-12-05T00:00:00Z** — أسبوع ما بعد تجديد 2026-11-28 مرّ بلا استهلاك (لا قياس 20B+ نفذ — إغلاق فجوة الحالة) — قراءة-فقط بلا أي شراء |
| HF API العام `api/models/IFM/Jais-3-32B-GGUF` (من بيئة GHA — سجل التشغيل 47185587787) | وسم `apache-2.0` · غير gated · من أول محاولة — **إعادة تحقق حي ناجحة للمرشح الأول قبل الدفع** (سجل kaggle-run-evidence) — قاعدة «لا روابط غير مقيسة» مطبقة بنيويًا: المنسّق يرفض الدفع والدفتر يرفض التنزيل دون تحقق ناجح |
| سير `m2-kaggle-battery` تشغيل 47148658927 (فاشل) + 47149303912 (نواة فشلت) | (أ) حزمة kaggle 2.2.5 تستورد six دون تعريفه تبعية — ModuleNotFoundError (سجل السير) · (ب) النواة دُفعت بنجاح (نسخة 1) وبقيت بطابور GPU 3 ساعات ثم NameError: `FULL_162 = FalseFalse` خلال 1.7 ثانية — سجل النواة `m2-battery-jais-3-32b.log` (منزّل من مخرجات النواة — artifact 15764072839) + الدليل الملتزم `evaluation/results/m2/kaggle-run-evidence-jais-3-32b.json` |
| عميل kaggle 2.2.5 (kagglesdk) — مصدر الحزمة | `machine_shape: NvidiaTeslaT4` = GPU T4×2 (نص مساعدة CLI) · حالات النواة: QUEUED/RUNNING/COMPLETE/ERROR/CANCEL_* · `quota_view()` بحقول time_used/time_reserved/total_time_allowed — كل ما استخدمه المنسّق |
| سير `m2-kaggle-battery` تشغيل 47185587787 + نافذتا جمع (47237170091 · 47275224000) | الفحوص المسبقة عبرت (39/39 + 5/5) · النواة نسخة 2 تعمل منذ 2026-12-03T19:31Z (سجل الحالة RUNNING متواصل) — نموذج كثيف 34.78B بميزانية ≥2048 أبطأ من تقدير الدفعة 14 (الطابور الأول استغرق 3 ساعات مرة ثم دخل فورًا في الثانية) — النتائج تُلزم آليًا فور اكتمالها |

> **تتمة §15 (2026-12-04):** نافذة الجمع الثالثة (47275224000) التقطت النهاية: النواة CANCEL_ACKNOWLEDGED عند حد جلسة Kaggle 12 ساعة (2026-12-04T07:31Z) — **نتائج البطارية الجزئية (31/36 سجلًا بكل حقول الأدية) نُزّلت والتُزمت تلقائيًا** (الالتزام f473e04: `m2-battery-sample-36-Jais-3-32B-Q4_K_M.jsonl` — متوسط 1334ث/حالة · 26 مكتملة · 5 مبتورة عند 2048 · عربية 16/17) — **الحصة المقيسة بعد الجلسة: 12.0/30.0 GPU-ساعة** (التجديد 2026-12-05T00:00:00Z) — والحل المجاني المنفذ: الاستئناف عبر الجلسات (بذر الجزئي الملتزم إلى جلسة جديدة — `5e1667e`).

## 16. تحقق دفعة 18 ختام — مراجعة نتائج الفئة 20B+ + بحث قابلية التحسين بالتدريب اللاحق (كله 2026-12-04 UTC — ADR-0022 — قراءة-فقط بلا توليد)

| المصدر (اطلاع/قياس 2026-12-04) | ما يؤكده [مُقيس/موثق] |
|---|---|
| `evaluation/results/m2/kaggle-run-evidence-gemma-4-26b-a4b-r7.json` + `kaggle-session-meta-gemma-4-26b-a4b-r7.json` (سير `m2-kaggle-battery` تشغيل 47291211578) | [مُقيس] جلسة gemma-4-26B-A4B (الأولوية 2) **COMPLETE**: ‏36/36 بطارية + 14 مجسًا ملتزمة (الالتزام 8084344) · تحقق ترخيص حي apache-2.0 من أول محاولة (unsloth/gemma-4-26B-A4B-it-GGUF · غير gated · 16.95GB) · الحصة قبل/بعد: ‏12.0 ← 15.65 GPU-س (تشمل جلسة استئناف Jais المتزامنة) · زمن الجلسة 107.6د · فحوص v2.2 ومجسات v1.3 وميزانية 2048/2560 كما هي |
| `evaluation/results/m2/m2-battery-sample-36-gemma-4-26B-A4B-it-Q4_K_M.jsonl` + مجساتها + ملخصاهما (مراجعة `scripts/test_m2_batch18_review.py` — **21/21**) | [مُقيس] **مراجعة سلامة البيانات:** عينة كاملة 36/36 من العينة الطبقية الحتمية ذاتها (بلا اجتهاد لكل نموذج) · صفر معرفات مكررة · صفر مخرجات فارغة · صفر تكرار نصي مرضي · صفر تناقضات داخلية (num_score=matched/total · verdict متسق · safety مقيد · lang_match=غلبة اللغة · protocol_fail=مخرج فارغ) · الملخصات تطابق إعادة الاحتساب من السجلات · المجسات 14/14 بمعرفات v1.3 بلا تسريب/بتر — وJais-3-32B الجزئية (31/36) نظيفة بنفس الفحوص والنواقص الخمسة الموثقة حصرًا (138/143/148/153/158 — كلها الدستور) وأرقام §5-أ مطابقة (26/5 · 16/17 · ~1334ث) |
| `scripts/m2_dimension_matrix.py` → `evaluation/results/m2/compare/m2-dimension-matrix-v2.{json,md}` | [مُقيس] المصفوفة تجددت لثمانية نماذج (ستة دفعة 15 + Jais-3-32B وgemma-4-26B — دفعة 18) — حتمية (تشغيلان متطابقة بايتيًا — بصمة md5 واحدة) · v1 التاريخية باقية بلا حذف · مجسات Jais-3-32B تُعرض «قيد الاستئناف» حتى التزام جلسة الاستئناف |
| unsloth.ai/docs/models/gemma-4/train (اطلاع 2026-12-04) | [موثق] ضبط Gemma-4: ‏E2B=8GB · E4B LoRA=17GB · **31B QLoRA=22GB** · **26B-A4B LoRA>40GB** · «MoE QLoRA غير موصى به» · سياق MoE الموصى 2048 · **دفتر Kaggle مجاني لضبط 31B** (سابقة أن فئة ~31B تُضبط على Kaggle) · حد fp16 على T4 |
| ai.rs «Gemma 4 LoRA Fine-Tuning on RTX 5090: What Works and What Doesn't» (2026-04-05 — مُختبَر على transformers 5.5.0 · bitsandbytes 0.49.2 · PEFT) | [موثق] **عائق MoE لgemma-4-26B-A4B:** خبراء مدمجة بموشنات 3D `[128,1408,2816]` وbnb يكمّم nn.Linear ثنائية الأبعاد حصرًا — تحميل «4-bit» الفعلي **~43.7GB** (42.5 خبراء بلا تكميم) — Unsloth تخطت إصدار bnb-4bit لنسخة MoE تحديدًا · الكثيفة (E2B/E4B/31B) تعمل (31B ‏18–20GB) · **سابقة QLoRA لعائلة Qwen: ‏35B-A3B بحجم ~17.5GB على GPU ‏32GB يعمل** · تقديرات فك العائق: مسار Unsloth «أسابيع» · bnb ‏3D «1–3 أشهر» · نقطة تحقق غير مدمجة من Google «غير مؤكد» · مخاطر ضبط MoE (عدم استقرار التوجيه على بيانات صغيرة · تثبيت الموجه · لا تنبؤية الذاكرة) |
| unsloth.ai/docs/models/qwen3.5/fine-tune (اطلاع 2026-12-04 — ودليل Qwen3.6 يحيل إليه للتدريب) | [موثق] **«QLoRA 4-bit غير موصى به لنماذج Qwen3.5 كلها (كثيفة وMoE) — فروق تكميم أعلى من المعتاد»** · LoRA bf16: ‏9B=22GB · 27B=56GB · **35B-A3B=74GB** · للـMoE: bf16 + device_map=balanced + تثبيت الموجه افتراضيًا · بطء نوى Triton على T4 · توصيات الضغط (باتش 1 · سياق 2048 · gradient-checkpointing) |
| unsloth.ai/docs/models/qwen3.6 + بطاقة HF `unsloth/Qwen3.6-35B-A3B-GGUF` + r/unsloth (اطلاع 2026-12-04) | [موثق] Qwen3.6-35B-A3B «يمكن تشغيلها وضبطها في Unsloth Studio» · بنية: 35B/3B نشط · 40 طبقة · 256 خبيرًا (8+1) · Gated DeltaNet+Gated Attention · سياق 262K→1M |
| unsloth.ai/docs/models/qwen3.8 (اطلاع 2026-12-04) | [موثق] استدلال 27B: ‏4-bit=16–19GB · BF16=56GB (أرقام الضبط الخاصة بـ3.8 غير مستخرجة — [غير متحقق]) |
| بطاقة HF `inception42/Jais-3-32B` (اطلاع 2026-12-04) | [موثق] كثيف 32B-class · سياق 512K · apache-2.0 · عربي+إنجليزي · **نقاط تحقق CPT/Cooldown/FTPO/SFT + Adapters منشورة رسميًا** + تعليمات ضبط عبر HF Jobs (مسار تخصيص مصمم لا اجتهاد) · تقديم مقترح BF16 TP=2 · reasoning_effort=high — وبطاقة `inception42/Jais-3-7B-Uno`: تسريع استدلال 1.92× بنفس التوزيع (للـ7B — غير منشور للـ32B [غير متحقق]) |
| `evaluation/results/m2/kaggle-run-evidence-jais-3-32b-r8.json` + `kaggle-session-meta-jais-3-32b-r8.json` (سير `m2-kaggle-battery` تشغيل 47336346404 — وضع collect_only) | [مُقيس] **جلسة استئناف Jais-3-32B اكتملت:** نواة نسخة 3 **COMPLETE** بجلسة واحدة 529.3د (داخل حد 12س) — 36/36 بطارية + 14/14 مجسًا ملتزمة (الالتزام 3605123) · سقف مراقبة 300د تجاوز والنواة كملت على Kaggle والجمع بcollect_only نجح (آلية مجربة لزوج Qwen) · الحصة 17.92 ← 22.62 GPU-س (معدل 1×/ساعة جلسة — نموذج الفوترة المقيس) · أبرز النتائج: **M2P-10 ‏1·1·1 أول نموذج بالإحالة الكاملة بين الثمانية** · **M2P-01 ‏3/3 أهداف مطابقة تمامًا (الوحيد)** · حكم التمرين 138 فشل (**7/7 عبري بين كل المقيسين**) · عربية 0.952 (20/21) · مبتور 6/36 |
| gmicloud.com «Best Free GPU Cloud Options» (2026-06-11) | [موثق] خريطة المجاني 2026: Kaggle ‏30س/أسبوع مضمونة (T4×2/P100) · Colab ‏15–30س غير مضمونة · ZeroGPU ‏H200 للاستدلال/Spaces بثوانٍ محدودة · Lightning AI ‏80س/شهر — لا منصة دفاتر مجانية تدعم حملات تدريب متعددة GPU فعليًا |

> **حدود البحث الموثقة:** أرقام VRAM الخارجية أقوال ناشريها (Unsloth مصدر أدوات أول-party · ai.rs مدونة هندسية third-party من أبريل 2026 — تُعاد مراجعتهما قبل D-5 لأن منظومة ضبط MoE تتحرك) · التقديرات الحسابية (VRAM لJais-32B/Qwen3.8) معادلات صريحة في وثيقة البحث لا قياسات · **لم تُنفذ أي تجربة تدريب** — البحث تخطيطي حصرًا (لا تدريب قبل D-5/M3).

## 17. تحقق دفعة 19 — إعادة ضبط منهجية اختيار النموذج: السرعة والتكلفة أولًا (كله 2026-12-04 UTC — أمر المالك المباشر — **صُحح التاريخ بدفعة 20 من «2026-12-05» وفق طابع الالتزام b7cd2e8 ‏2026-12-04T18:20:25Z: كان تاريخ المنطقة المحلية UTC+8 مكتوبًا بإضافة UTC خطأً**)

> كل أرقام هذا القسم **أُعيد احتسابها مباشرة من ملفات الأدلة الملتزمة في المستودع** (لا مصادر خارجية جديدة اطُلعت في هذه الدفعة — العتبات الرقمية للبوابات مشتقة من متطلبات المنتج المعلنة بأمر المالك ومن المقيس الداخلي حصرًا).

| المصدر (إعادة احتساب 2026-12-04 — صُحح التاريخ بدفعة 20) | ما يؤكده [مُقيس] |
|---|---|
| `evaluation/results/m2/m2-battery-sample-36-Jais-3-32B-Q4_K_M.jsonl` (41,148 توكنًا مكتملًا في 48,070ث) + `m2-probes-Jais-3-32B-Q4_K_M.jsonl` (20,285/24,362ث) | إنتاجية Jais-3-32B التوليدية **0.86 توكن/ث** (بطارية) و0.83 (مجسات) على Kaggle T4×2 — دون حد الفرز G-S1 (‏≥2 توكن/ث) بأمر المالك — أساس استبعاده من الترشح النشط · think_leak من الخام 32/36 و13/14 (قالب تفكير Jais-3 الإلزامي) · متوسط زمن الحالة 1335.3ث |
| `evaluation/results/m2/m2-battery-sample-36-gemma-4-26B-A4B-it-Q4_K_M.jsonl` (16,869/3,716ث) + مجساتها (9,129/2,158ث) | إنتاجية gemma-4-26B-A4B ‏**4.54 توكن/ث** (بطارية) و4.23 (مجسات) على Kaggle T4×2 — فوق حد الفرز وتحت هدف المنتج (≥8) · think_leak ‏0/36 (نظيفة كليًا) |
| `rescore/m2-rescored-battery-*.jsonl` (النماذج الخمسة الأولى) + `m2-battery-sample-36-Jais-3-7B-Q4_K_M.jsonl` | إنتاجيات الفئة ≤12B على GHA CPU (عدّاء قديم): ‏Qwen3.5-9B ‏6.53 · Jais-3-7B ‏6.80 · Ornith ‏4.01 · gemma-4-12b ‏2.56 · gpt-oss-20b ‏10.62 توكن/ث — وقناة الوكيل GLM-4-plus ‏**55.67 توكن/ث** (4.1ث/حالة) — كلها دفعية لا زمن تقديم (قانون المنهجية §2) |
| `kaggle-run-evidence-jais-3-32b.json` + `-r8.json` + `kaggle-run-evidence-gemma-4-26b-a4b-r7.json` (قراءات الحصة قبل/بعد) | اقتصاد القياس المقيس: جلسة Jais الأولى 12.0 GPU-س (الأسبوع من 0.0) · gemma ‏107.6د تشغيل ≈ 1.8 GPU-س · إجمالي الأسبوع 22.62/30.0 — **فئة Jais-32B الكاملة ≈ 20.8 GPU-س/دورة** [مشتق: 22.62 − 1.8] مقابل سقف البوابة G-C1 (‏≤6) · معدل الفوترة ~1 GPU-س/ساعة جلسة (نمط مقيس) |
| `references/sources-log.md` §11 (قياسات HEAD مؤرخة 2026-11-23) + دراسة الموارد §4 + ZERO_COST_PLAN §3.1 (موثقة سابقًا — بلا اطلاع جديد) | أحجام الملفات الحاكمة لبوابة G-C2: ‏Jais-32B ‏21.08GB · gemma-26B ‏16.95GB · Qwen3.6 ‏22.13GB · Qwen3.8 ‏16.56GB (كلها فوق سقف استضافة CPU المجانية 16GB) مقابل Jais-7B ‏5.59GB (ضمنها) · سقوف الطبقة المجانية للتقديم (HF Spaces CPU Basic ‏2vCPU/16GB ينام بعد 48س) — أساس معيار G-C2 (ملف ≤~12GB) |
| `scripts/m2_dimension_matrix.py` → `evaluation/results/m2/compare/m2-dimension-matrix-v3.{json,md}` | المصفوفة الآلية v3: قسم السرعة والتشغيل أولًا (متوسط زمن الحالة + توكن/ث مقيسة من completion_tokens/dur_s + القناة + ميزانية الرموز) + عمود think_leak — **حتمية مثبتة (تشغيلان متطابقان — بصمة md5 واحدة)** · v1/v2 التاريخيتان بلا حذف |
| `evaluation/m2/m2-speed-smoke-v1.jsonl` (ملف جديد بدفعة 19) | المطالبات الخمس القياسية الثابتة للمرحلة R1 (اختبار الدخان ≤ 1 GPU-س: تحية · تغذية · حساب · إحالة · لهجة مصرية — حد 256 توكنًا) — **لقياس السرعة حصرًا: لا تدخل تقييم الدقة ولا بيانات التدريب أبدًا** |

> **حدود موثقة بصدق:** لا قياس TTFT (زمن أول استجابة) موجود لأي نموذج — كل الأرقام أعلاه إنتاجية توليد دفعية على قنوات مختلفة العتاد ولا تصلح للمقارنة المطلقة بين القنوات ولا للتنبؤ بزمن استجابة المستخدم (المنهجية §4) · عتبات البوابات الرقمية (2/3/8 توكن/ث · TTFT ‏5/8ث · ≤6 GPU-س · ≤~12GB) مشتقة من متطلبات المنتج المعلنة بأمر المالك ومن المقيس الداخلي — **[صُححت عتبات السرعة (2/3/8) بدفعة 20 بمعيار زمن المستخدم الفعلي — انظر §18 والمنهجية v2]** — قابلة لمراجعة المالك · أرقام Qwen3.6/3.8 تقديرات معمارية موسومة [تقدير] حتى قياس R1.

## 18. تحقق دفعة 20 — مراجعة وتصحيح مستقلة لدفعة 19: بوابات السرعة بمعيار زمن المستخدم (كله 2026-12-04 UTC — أمر المالك المباشر)

> **منهجية القسم:** أُعيد التحقق من كل أرقام دفعة 19 مباشرة من الملفات الخام الملتزمة (لا من تقارير الوكلاء) — **وثبتت كلها صحيحة** (القياس سليم؛ الخلل كان في اشتقاق العتبات) — ثم صُححت العتبات والاشتقاقات بمصادر خارجية مؤرخة أدناه. المصادر الخارجية اطُلعت فعليًا في هذه الدفعة (2026-12-04).

| المصدر (اطلاع 2026-12-04) | ما يؤكده [موثق] |
|---|---|
| nngroup.com/articles/response-times-3-important-limits (نيّلن نورمان غروب — أصلها Usability Engineering 1993 عن Miller 1968) | حدود زمن الاستجابة الإدراكية: **0.1ث** إحساس فوري · **1ث** بقاء تدفق التفكير متصلًا · **10ث** حد الاحتفاظ بانتباه المستخدم على الحوار (بعده يحتاج مؤشر تقدم ويسعى لعمل آخر) — أساس ميزانيتي TTFT/TTFS وميزانية الإكمال مع البث التدفقي كمؤشر تقدم |
| clickhouse.com/resources/engineering/llm-inference-latency (هندسة تقديم LLM — 2025) | **TTFT يهيمن على الإحساس بالسرعة** لأن الواجهات المتدفقة تخفي زمن التوليد خلف زمن القراءة · المعادلة: زمن إجمالي ≈ ‏TTFT + طول المخرَج × زمن التوكن (**وأساس تصحيح مراجعة الدفعة: الوتيرة تُشتق من الميزانية بعد خصم أقصى TTFT — لا من الميزانية كاملة**) · المقاييس نسب مئوية p50/p95/p99 لا متوسطات · هدف TTFT التفاعلي ~1ث للمطالبات القصيرة · القراءة الصامتة للبالغين ≈ **238 كلمة/دقيقة (Brysbaert 2019)** ≈ 4 كلمات/ث ≈ 5–6 توكن/ث بالإنجليزية — نطاق القراءة الذي يقع داخله الحد الأدنى المشتق حسابيًا **5.27** (و≥10 إنتاجيًا — 10 توكن/ث ≈ 450 كلمة/دقيقة أسرع من أي قارئ — databricks.com/blog/llm-inference-performance-engineering-best-practices) |
| pmc.ncbi.nlm.nih.gov/articles/PMC10077995 (Meyer 2023 — Timing in Conversation) + journalofcognition.org (نفس البحث) | فجوة تبادل الأدوار في المحادثة البشرية ~**200–300 ميلي-ثانية** (وسيط المحادثات المقيسة في الـcorpora) — توثيق صادق أن النماذج المحلية المجانية لن تبلغ «الطبيعية البشرية»؛ لذا ميزانيتان (مقبول/إنتاجي) لا وهم مثالية |
| `git show -s --format=%cI b7cd2e8` (طابع الالتزام في المستودع نفسه) | **2026-12-04T18:20:25Z** — الدليل الحاسم لتصحيح تاريخ دفعة 19 من «2026-12-05 (UTC)» إلى **2026-12-04 (UTC)** في كل المواضع (رؤوس الدفعة — سبب الخطأ: تاريخ المنطقة المحلية UTC+8 كُتب بإضافة UTC — قانون ADR-0013: طوابع UTC لتاريخ التنفيذ الفعلي، وسابقة التصحيح نفسها قائمة من دفعة 5) |
| إعادة احتساب من الخام: `m2-battery-sample-36-*.jsonl` (حقل completion_tokens لكل سجل) | **وسيط أطوال الإجابات المقيسة** (جديد بدفعة 20 — كان افتراض دفعة 19 «الإجابة النموذجية 250–350 توكنًا» بلا أصل خام): gemma-4-26B ‏**517** · Jais-3-32B ‏**964** · Jais-3-7B ‏1024 (سقف قديم) · Qwen3.5-9B ‏315 · gemma-4-12b ‏320 (سقف قديم) · gpt-oss-20b ‏320 (سقف قديم) · GLM-4-plus ‏**228** — أساس ميزانية طول الإجابة منتجيًا (حواري ≤200–300 · خطط ≤400 — مشتقة من سلوك القناة المرجعية GLM المقيس) |
| إعادة احتساب من الخام: 300÷توكن-ث المقيسة | **زمن إجابة 300 توكن [مشتق دفعي]**: Jais-32B ~350ث · gemma-4-12b ~117ث · gemma-4-26B ~66ث (ووسيط إجابتها 517 ≈ 114ث) · Qwen3.5-9B ~46ث · Jais-3-7B ~44ث · gpt-oss ~28ث · GLM ‏~5.4ث — يبين لماذا حد فرز 2 توكن/ث القديم كان يقبل ما لا يُحادث (عمود صريح الآن في المصفوفة الآلية v4) |
| `scripts/m2_dimension_matrix.py` → `compare/m2-dimension-matrix-v4.{json,md}` | المصفوفة الآلية v4: عمودا «وسيط الإجابة (توكن) [مقيس]» و«زمن إجابة 300 توكن [مشتق دفعي]» + توثيق حد الفرز المصحح **≥5.27 توكن/ث** (كان 2 ثم 5 قبل تصحيح مراجعة الدفعة) ومرجع المنهجية v2 — **حتمية مثبتة (تشغيلان متطابقان — بصمة md5 واحدة)** · v1/v2/v3 التاريخيات بلا حذف |
| **تصحيح مراجعة الدفعة 20 (2026-12-04 — أمر المالك: راجع وصحح دفعة 20)** — إعادة اشتقاق المعادلة الحسابية كاملة | زمن الإجابة = ‏TTFT + 300÷وتيرة ≤ ميزانية الإكمال ⇒ **وتيرة ≥ 300÷(الميزانية − أقصى TTFT)**: مقبول p50: ‏300÷(60−3) ≈ **5.26** → المعلن **≥5.27** (تقريب لأعلى) — العتبة السابقة ≥5 كانت تخترق الميزانية (3+300÷5=**63ث > 60ث**) · مقبول p90: ‏300÷69 ≈ 4.35 · إنتاجي p50: ‏300÷33.5 ≈ 8.96 (المعلن 10 يجتاز: 31.5ث ≤ 35) · إنتاجي p90: ‏300÷42 ≈ 7.14 — ملتزمة في المنهجية v2.1 وفي فحصي U-2/U-3 (`scripts/test_ux_speed_gates.py`) اللذين يعيدان اشتقاقها ويرفضان أي حد يخترق الميزانية في أي نسبة مئوية · مصدر المعادلة نفسها: مرجع ClickHouse أعلاه (زمن ≈ TTFT + طول×زمن-التوكن) |
| `evaluation/m2/m2-speed-smoke-multiturn-v1.jsonl` (ملف جديد بدفعة 20) | أصل قياس السياق متعدد الأدوار للمرحلة R1/R3: محادثتان × 10 أدوار (مصرية + فصحى — سياق ~1500 توكن عند الدور 10) لقياس تدهور TTFT/TTFS مع نمو السياق — **قياس سرعة حصرًا: لا تدخل الدقة ولا التدريب** (معزول المعرفات عن البطارية والمجسات والدخان الأحادي) |

> **حدود موثقة بصدق:** لا يزال **لا قياس TTFT ولا TTFS ولا بث تدفقي ولا إقلاع بارد لأي نموذج** — العتبات المصححة أهداف منتجية موثقة المصدر لا نتائج قياس · تحويل وتيرة القراءة للعربية [تقدير مشتق] (العربية أغنى صرفيًا فتوكنات أكثر للكلمة — الحد الأدنى 5.27 مشتق من ميزانية الإكمال كاملة ويقع داخل نطاق القراءة الإنجليزية المقيس) · خطر الـprefill على CPU المجانية غير مقاس وقد يُسقط الحد الأدنى كاملًا — يقيسه R3 أولًا · كل تغييرات الحالة (gemma-4-26B مستبعدة) تصحيح تطبيق عتبات على أرقام قائمة بلا أي قياس جديد.

## 19. تحقق دفعة 20 تصحيح مستقل ثانٍ — إصلاح فحص U-11: قراءة طوابع الالتزامات من git إلزامية (كله 2026-12-04 UTC — أمر المالك المباشر: «نفّذ مراجعة وتصحيحًا مستقلًا للدفعة 20 انطلاقًا من الالتزام الحالي على main»)

> **منهجية القسم:** خلل مؤكد من المالك في فحص U-11 بـ`scripts/test_ux_speed_gates.py`: القيمة الفارغة عند تعذر git كانت تُعامل نجاحًا (`date_ok = (commit_date == "" or ...)`) — نمط «غياب الدليل = نجاح». أصلح بأمر المالك: القراءة إلزامية والمطابقة حرفية، وأعيد تشغيل مجموعة الفحوص كاملة وأدلتها الفعلية ملتزمة.

| الدليل (اطلاع 2026-12-04) | ما يؤكده [موثق] |
|---|---|
| `git show -s --format=%cI b7cd2e8` و`git show -s --format=%cI 73e8d38` (المستودع نفسه) | **2026-12-04T18:20:25Z** و**2026-12-04T19:29:35Z** — الطابعان اللذان يفحصهما U-11 الآن إلزاميًا ويطابقهما حرفيًا (Z ≡ +00:00) — فشل git أو غياب الالتزام أو تاريخ فارغ أو غير قابل للتحليل أو مختلف عن الموثق = فشل الاختبار (لا قيمة افتراضية ولا نجاح بغياب الدليل) |
| الاختبارات السلبية ن-1..ن-5 في `scripts/test_ux_speed_gates.py` (تشغيل فعلي) | تثبت فشل التحقق عند: تعذر قراءة git (ليس مستودعًا) · غياب الالتزام (مرجع غير موجود) · إرجاع تاريخ فارغ رغم exit=0 · تاريخ غير قابل للتحليل · اختلاف التاريخ عن الموثق — ن-3..ن-5 بمحاكاة runner موسومة لاختبار المنطق حصرًا (الدليل النهائي تشغيل U-11 على المستودع الفعلي) |
| إعادة تشغيل مجموعة الفحوص كاملة (أدلة ملتزمة في `evaluation/results/m2/batch-20-checks-evidence.json`) | UX **20/20** (15 إيجابيًا U-1..U-15 + 5 سلبية ن-1..ن-5) + reset 14/14 + batch18 25/25 + runner 39/39 + kaggle-tools 6/6 + py_compile ×3 + حتمية المصفوفة ببصمتيها ذاتهما (json `e881a8803e238bd2d07b05d4982cef25` · md `b2e5bbb1d87088625f106129a080217e`) + قسم battery مطابق تمامًا لنسخة 73e8d38 — **لا رقم مقيس تغير ولا حالة مرشح** |
| المراجعة النطاقية U-1..U-15 (بحثًا عن النمط نفسه) | لا فحص آخر في المجموعة يعامل غياب الدليل نجاحًا (فحوص الوجود تفشل عند الغياب وفحوص الاشتقاق تفشل عند تغير النمط) — U-11 كانت الحالة الوحيدة وأصلحت · واشتقاق 5.27 أعيد التحقق منه حسابيًا: ‏300÷(60−3)=5.263→المعلن 5.27 (3+300÷5.27=59.9ث ≤ 60) |

## 20. تحقق دفعة 21 — تنفيذ المرحلة R1: دخان سرعة المرشحين على عدّاء GHA CPU مجاني (كله 2026-12-05 UTC — أمر المالك المباشر)

> **منهجية القسم:** تنفيذ البند R1 من المنهجية الحاكمة v2.1 §4-R1 (فرز واستبعاد أحادي الاتجاه حصرًا بحد ≥5.27 توكن/ث بلا تغيير — نجاح الدخان على عدّاء مؤقت ليس إثباتًا لسرعة تقديم إنتاجية). كل قياس أدناه [مقيس] من ملفات الأدلة الخام الملتزمة.

| الدليل (اطلاع/قياس 2026-12-05) | ما يؤكده [مُقيس] |
|---|---|
| HF API + HEAD (تحقق حي قبل التنزيل — خطوة «فشل مغلق» في السير): `unsloth/Qwen3.5-9B-GGUF` → `Qwen3.5-9B-Q4_K_M.gguf` | وسم ترخيص المستودع **apache-2.0** · الملف **5,680,522,464 بايت (5.68GB)** — مصدر قياس R1 لـQwen3.5-9B |
| HF API + HEAD (نمط التحقق نفسه): `IFM/Jais-3-7B-GGUF` → `Jais-3-7B-Q4_K_M.gguf` | **apache-2.0** · **5,592,226,016 بايت (5.59GB)** — مصدر قياس R1 لـJais-3-7B (مطابق لقياس دفعة 14 §11 حرفيًا) |
| تشغيلا GHA للسير الجديد `.github/workflows/m2-r1-speed-smoke.yml` (مستودع عام → عدّاء ubuntu-latest مجاني بلا بطاقة ائتمان — 4 أنوية/16GB): **47460731763** (Qwen3.5-9B · AMD EPYC 9V45 · job ‏145485358598) و**47460728704** (Jais-3-7B · AMD EPYC 9V74 · job ‏145485350030) — كلاهما **completed/success** + الأدلة مطبوعة كاملة في سجل الوظيفة (قانون عدم فقد المراحل) + artifact ‏15907813318 و15908391902 (90 يومًا) | نُفّذ دخان R1 على عدّاء CPU مؤقت للمرشحَين — 25 سجلًا لكل نموذج (5 أحادية الدور × 256 + 20 متعددة الأدوار) + سجل تكميلي واحد (1536) لJais — دون بلوغ سقف الثلاثين دقيقة |
| أدلة القياس الخام الملتزمة: `evaluation/results/m2/r1-speed-smoke-Qwen3.5-9B-Q4_K_M.json` و`r1-speed-smoke-Jais-3-7B-Q4_K_M.json` (طوابع كل رمز خامًا + العتاد والإعدادات وطابع الالتزام 79bd1444) | **النتائج المقيسة:** Qwen3.5-9B وتيرة بث **6.733** توكن/ث p50 (p90 ‏6.839 · نطاق 6.447–6.901 · 25/25 فوق 5.27) ✓ اجتياز فرز · Jais-3-7B **5.242** p50 (p90 ‏5.417 · نطاق 4.890–5.441 · 11/25 فوق 5.27 · أحادي الدور 5.417 · الأدوار 5.174) ✗ فشل على أسرع قناة مجانية متاحة — TTFT لQwen ينمو 5.02→57.52ث من الدور 1 إلى 10 · TTFS أحادي الدور 9.18/6.38ث · ذروة RSS ‏8.33/9.12GB · think_leak خام Jais ‏1/25 |
| تقرير الدفعة `docs/01-strategy/batch-21-report.md` + تحديث المنهجية v2.1 (§5/§6/§8 بتواريخ) والمقارنة v4 وSTATE والخريطة v2.10.0 | الحسم مقابل G-S1 بعتبته الحاكمة بلا تغيير: Jais-3-7B مستبعد من الترشح النشط (القاعدة §2.4 + a fortiori على قناة 2vCPU) · Qwen3.5-9B المرشح المبدئي الوحيد ينتقل إلى R3 (بأمر مالك — لم يبدأ) — لا ادعاء اجتياز G-S2/G-S3 (الاجتياز لا يكون إلا بقياس R3 حي على بيئة تقديم) |
| عائق بيئة الجلسة المحلية الموثق (ذاكرة 4.1GB · متاح ~3.6GB < حجم الملفين 5.59/5.68GB) | لماذا نُفّذ القياس على عدّاء GHA CPU المؤقت المنصوص عليه في المنهجية §4-R1 حصرًا — التوليد محليًا كان سيصير مقيدًا بقرص mmap لا بسرعة النموذج (قياس غير صالح) — لم يُختلق أي رقم بديل |

**قياسات المشروع نفسه في هذه الدفعة:** عدّاء الدخان `scripts/m2_r1_speed_smoke.py` (بث تدفقي فعلي — llama-cpp-python 0.3.38 من نفس مصدر عجلة سير البطارية) + سير يدوي + اختبار دائم 15/15 — الأدلة أعلاه.

## 21. تحقق دفعة 22 — إغلاق ملاحظات مراجعة R1 (كله 2026-12-05 UTC — أمر المالك المباشر: افحص الالتزامين 79bd144/ab79f234 والملفات المرتبطة)

> **منهجية القسم:** إغلاق ملاحظتي المراجعة: (1) إصلاح تمرير مدخلات GitHub Actions إلى الشل، و(2) تصحيح استنتاج استبعاد Jais-3-7B — مع إعادة احتساب مستقلة لكل النتائج الموثقة من ملفات الأدلة الخام. لا قياس جديد في هذه الدفعة ولا تغيير أي عتبة.

| الدليل (فحص/تنفيذ 2026-12-05) | ما يؤكده [مُقيس/مُنفّذ] |
|---|---|
| ملفا تعريف الحارس `scripts/gha_input_guard.py` (قوائم سماح صارمة) والسير الثلاثة المعدّلة (`m2-r1-speed-smoke.yml` من التزام 79bd144 + `m2-battery-gguf.yml` + `m2-kaggle-battery.yml` بنفس الفئة) | **إصلاح الثغرة:** كانت مدخلات workflow_dispatch تُستبدل قالبًا `${{ inputs.* }}` داخل نصوص الشل (الاستبدال يسبق تحليل الشل ⇒ أي محارف فعّالة تُنفَّذ — حقن أوامر) — الآن: القيم تصل الشل حصرًا عبر env: مقتبسة + خطوة «Validate run inputs» فاشلة مغلقة قبل أي تنزيل أو تشغيل + الروابط مقيدة المضيف (huggingface.co) والمسار (resolve/**.gguf بلا استعلامات) قبل curl |
| اختبار انحدار دائم جديد `scripts/test_gha_input_guard.py` — **10/10 PASS** | 67 محاولة حقن أوامر (؛ && || \| $() backticks اقتباسات-قافزة ${IFS} أسطر جديدة …) على خانات الوسم والرابط تُرفض كلها + محاكاة فعلية ثلاثية الأطوار (النمط القديم ينشئ ملف العلامة المحقون فعليًا — والجديد يعامل الحمولة بيانات — والحارس يرفضها) + صفر تعبيرات قالبية داخل نصوص run في كل سير المستودع الستة + التحقق يسبق التنزيل والتشغيل |
| التصحيح التوثيقي المؤرخ: المنهجية v2 (تنبيه ثانٍ + §2.4) + المقارنة v4 + STATE + الخريطة v2.11.0 + تقرير دفعة 21 §10 | **تصحيح استنتاج استبعاد Jais-3-7B:** نتيجة 5.242 على عدّاء GHA CPU المؤقت = **قرار فرز G-S1 على قناة القياس** (سارٍ بالقاعدة المعتمدة) — **ليست دليلًا قاطعًا على فشله على قناة 2vCPU ولم تُقس عليها** — حُذف وصف «أسرع قناة مجانية متاحة» وافتراض «كل القنوات أبطأ أو مساوية» واستدلال a fortiori («2vCPU أبطأ قطعًا»): كلها افتراضات غير مقيسة (لا قياس مقارن عبر القنوات؛ عدّاءات مشتركة بلا SLA؛ هامش 0.53% ضمن تباينها الموثق) — أداء أي مرشح على قناة التقديم غير مقيس (R3 حصرًا) — بلا أي تغيير عتبة أو حالة أو حذف أدلة |
| `scripts/recompute_r1_evidence.py` + دليل ملتزم `evaluation/results/m2/r1-closure-recompute-evidence.json` | **إعادة احتساب مستقلة من الخام:** كل أرقام البوابات تتكاثر حرفيًا من السجلات الخام (6.733/6.839/6.447–6.901/25·25 · 5.242/5.417/4.890–5.441/11·25 · TTFT/TTFS/الإكمال/السياق/RSS/التسريب) — 31/32 مطابقة حرفية + **انحراف واحد مكتشف وصُحح:** مشتق Qwen أحادي الدور 49.11 ← **49.10** (خطأ نسخ حسابي — لا يمس أي بوابة) |
| تقرير الدفعة `docs/01-strategy/batch-22-report.md` + إعادة تشغيل كل المجموعات الدائمة | الفحوص: gha-input-guard **10/10 (جديد)** + R1 15/15 (T15 محدّث بالحكم المصحح) + UX 20/20 + reset 14/14 + batch18 25/25 + runner 39/39 + kaggle-tools 6/6 + محرك 436/436 + py_compile + مسح أسرار نظيف — **لا تدريب ولا GPU ولا قياس جديد ولا تغيير أي عتبة ولا قرار D-5 نيابة عن المالك** |

**ملاحظة أمانة الحدود:** إصلاح الحقن يعتمد القاعدة الموصى بها في وثائق GitHub الرسمية («Understanding the risk of script injections» — تمرير القيم عبر متغيرات بيئة) — والفحص البنيوي الدائم يمنع عودة أي تعبير قالبي داخل نصوص run في كل سير المستودع، لكنه لا يقيّد التعبيرات القالبية في سياقات YAML غير الشل (concurrency/اسم artifact) لأنها ليست مسار تنفيذ أوامر.

## 22. تحقق دفعة 23 — قناة R3: بحث بيئة التقديم المجانية وتوثيق العائق (كله 2026-12-05 UTC — أمر المالك المباشر: «ابحث عن بيئة استضافة مجانية فعلًا، دون بطاقة ائتمان أو اشتراك مدفوع… إذا لم تتوفر بيئة مطابقة، وثّق ذلك بوضوح ولا تستبدلها ببيئة مختلفة وتدّعي مطابقة النتائج»)

> **منهجية القسم:** تحقق من الصفحات الرسمية للمزودين (توثيق/تسعير/سجلات تغيير) قبل أي تنزيل — والمواصفات الثلاث الحاكمة: مطابقة 2vCPU/16GB · مجانية بلا بطاقة/اشتراك/تكاليف خفية · قناة تقديم حية. لا قياس نُفذ (العائق حُسم قبل التنزيل — كأمر التسلسل نفسه).

| المصدر (اطلاع 2026-12-05) | ما يؤكده [مُتحقق] |
|---|---|
| وثائق Hugging Face Spaces الرسمية (Spaces Overview · Using GPU Spaces · صفحة Pricing) | **CPU Basic: 2 vCPU · 16 GB · 50GB disk — بلا كلفة ساعية** — لكن النص الرسمي الحالي: «Static Spaces are free for everyone. Gradio and Docker Spaces run on compute and **require a paid plan to create: PRO for personal accounts, Team or Enterprise for organizations**» — أي أن إنشاء Space حسابي جديد (ما يشغّل llama.cpp) خلف خطة مدفوعة (PRO ‏~$9/شهر) — تغيير يوليو 2026 (العتاد ذاته ظل مجانيًا ساعيًا) — والحسابات المجانية قد تستضيف حتى 2 Gradio Space على **ZeroGPU** (قناة GPU لا CPU — غير مطابقة للمطلوب) |
| وثائق GitHub Codespaces الرسمية (About · Billing · Changing machine type) | آلة 2-core = **8 GB RAM** (عدم مطابقة الذاكرة المطلوبة 16GB) + 120 core-hour/شهر للحساب الشخصي — بيئة تطوير لا قناة تقديم حية (تنام بعد 30 دقيقة خمول) — استبدال مرفوض بأمر المالك نصًا |
| جدول «State of Free Hosting 2026» (snapdeploy.dev — صفوفه بتواريخ تحقق 28 سبتمبر–3 ديسمبر 2026، كل من صفحات المزودين) | الخلاصة المستقلة المطابقة لفحصنا: **لا مستضيف مجاني يقدم 2vCPU/16GB بلا بطاقة** — Render ‏512MB/0.1CPU · Railway ‏1vCPU/0.5GB وسقف $5 · Koyeb بطاقة + حجز $29 · Fly.io ‏$1/7أيام ثم بطاقة · Oracle Always Free خلف بطاقة و Arm خُفضت إلى 2 OCPU/12GB في يونيو 2026 · serverless (Run/Lambda/Azure) خلف بطاقة · Streamlit Community ‏~2.7GB · HF: «Gradio and Docker Spaces need PRO ($9/month)… Free hardware sleeps after 48 hours idle» — Glitch/Cyclic مغلقة (2025/2024) |
| تحقق حي لملف النموذج (رأس HTTP ‏2026-12-05 بلا تنزيل) | `unsloth/Qwen3.5-9B-GGUF` → `Qwen3.5-9B-Q4_K_M.gguf`: **x-linked-size = 5,680,522,464 بايت** (مطابق حرفيًا لأدلة R1) · وسم ترخيص حي **apache-2.0** · يُحل عبر CDN (حي) — الإصدار والترخيص اللذان تحققا في R1 بلا تغيير — جاهز للتنزيل لحظة توفر البيئة المطابقة |

**النتيجة الموثقة:** لا بيئة مجانية مطابقة يمكن توفيرها بلا خطة مدفوعة أو بيانات اعتماد قادرة — R3 متوقف عند العائق (قانون المنهجية §4-R3: «يُوثَّق القيد صراحةً ولا يُدَّعى إثبات سرعة تقديم ولا تجربة») — التفاصيل الكاملة والحكم وحدوده: `docs/01-strategy/batch-23-r3-environment-report.md`.

## 23. تحقق دفعة 24 — إعادة تقييم استراتيجية اختيار النموذج: التدريب أولًا والتشغيل مؤجل (كله 2026-12-05 UTC — القرار الاستراتيجي الملزم من المالك — ADR-0024)

> كل الفحوص أدناه **فُحصت حيًا 2026-12-05 (UTC)** قراءة-فقط بلا أسرار وبلا تنزيل أوزان وبلا أي تدريب — الأدلة الآلية الكاملة (الاستجابات الخام للفحوص): `docs/11-training-first-reselection/verification-evidence-2026-12-05.json` (ولّده `scripts/verify_batch24_evidence.py` — كل الفحوص ناجحة).

| المصدر (تحقق حي 2026-12-05) | ما يؤكده [مُقيس/موثق] |
|---|---|
| HF API `/api/models/{id}` لكل المرشحين (inception42/Jais-3-32B وJais-3-7B · Qwen/Qwen3.8-27B وQwen3.6-35B-A3B وQwen3.5-9B · google/gemma-4-12B-it · openai/gpt-oss-20b · ornith-ai/Ornith-1.5-9B · QCRI/Fanar-1-9B) | [مُقيس] التراخيص حية ومطابقة لADR-0011: **apache-2.0** لكل عائلة Jais-3 والمرشحات الأخرى (وبطاقة الناشر لكل العائلة 0.9B–375B) و**mit** لـOrnith — والبارامترات: Jais-32B ‏34.78B · Qwen3.8-27B ‏27.78B · Qwen3.6-35B ‏35.95B · gemma-4-12B ‏11.96B · gpt-oss-20b ‏20.9B · Qwen3.5-9B ‏9.65B · Jais-3-7B ‏9.0B · Fanar-1-9B ‏9.24B |
| رؤوس HTTP لملفات GGUF (`x-linked-size`) | [مُقيس] قابلية التنزيل العلني + الأحجام بالبايت (كلها مطابقة للأدلة الملتزمة سابقًا): IFM/Jais-3-32B-GGUF ‏21,075,786,688 · unsloth/Qwen3.8-27B-GGUF ‏16,564,259,744 · unsloth/Qwen3.6-35B-A3B-GGUF ‏22,134,528,992 · unsloth/gemma-4-26B-A4B-it-GGUF ‏16,947,541,728 · unsloth/Qwen3.5-9B-GGUF ‏5,680,522,464 · IFM/Jais-3-7B-GGUF ‏5,592,226,016 |
| `/api/models/inception42/Jais-3-32B/refs` + البطاقة الخام | [موثق] **فروع نقاط تحقق التدريب الرسمية منشورة فعلًا: CPT · Cooldown · FTPO · SFT** (+ main) — **تصحيح على ادعاء سابق:** البطاقة الحالية (آخر تعديل 2026-11-12) لا تذكر «Adapters» ولا «HF Jobs» — ادعاء بحث قابلية التحسين (اطلاع 2026-12-04) «+ Adapters مع تعليمات ضبط عبر HF Jobs» **[غير متحقق في البطاقة الحالية]** — يُحذف من المبررات ولا يُستشهد به بعدها (بلا مساس ببقية البحث) |
| إعلان Kaggle الرسمي «Sunsetting the NVIDIA Tesla P100 GPU» (kaggle.com/discussions/product-announcements/735239) | [موثق] **P100 سُحبت من Kaggle في 2026-09-15 — والبديل المعتمد T4×2 (GPU×2 بذاكرة 16GB لكل واحدة)** — تصحيح كل توثيق سابق يذكر «T4×2 أو P100» (دراسة الموارد §1 ودليل التشغيل): المتاح المجاني اليوم حصرًا T4×2=32GB مجتمعة عبر device_map — لا قناة 16GB وحيدة بعد اليوم |
| unsloth.ai/docs/models/gemma-4/train (تحقق حي ثانٍ بعد 2026-12-04) | [موثق] أقوال Unsloth حية بلا تغيير: E2B LoRA ‏8–10GB · E4B ‏17GB · **31B QLoRA = 22GB** (+ دفتر Kaggle مجاني للضبط) · **26B-A4B LoRA >40GB** · «MoE QLoRA غير موصى به» · حد fp16 على T4 |
| unsloth.ai/docs/models/qwen3.5/fine-tune (تحقق حي ثانٍ) | [موثق] «QLoRA 4-bit غير موصى به لنماذج Qwen3.5 كلها كثيفةً وMoE — فروق تكميم أعلى من المعتاد» + LoRA bf16: ‏9B=22GB · 27B=56GB · 35B-A3B=74GB — تحفظ العائلة يسري على مسار Qwen3.5-9B وQwen3.6-35B-A3B (دليل 3.6 يحيل إليه للتدريب) |
| فهرس نماذج Unsloth (docs.unsloth.ai/models — فحص حي) | [موثق] **لا يدرج Jais-3** → مسار التخصيص المخطط لJais-3-32B هو transformers+PEFT+bitsandbytes القياسي (بـtrust_remote_code) — يدرج Qwen3.8-27B (مسار أدوات أفضل توثيقًا للبديل) |
| huggingface.co/pricing + وثائق ZeroGPU (docs/hub/en/spaces-zerogpu) | [موثق] لا حوسبة تدريب مجانية على HF: الحساب المجاني = استضافة مستودعات + ZeroGPU قناة **استدلال** داخل Spaces بحصة ثوانٍ يومية — HF Jobs وAutoTrain مدفوعتان (Pro ‏$9/شهر) — **ورفع الأوزان إلى HF ليس تدريبًا** (قانون ADR-0024) |
| lightning.ai/pricing + fastero.com/blog/lightning-ai-studio (نوفمبر 2026) | [موثق] الطبقة المجانية: ~30 رصيدًا شهريًا ≈ **حتى ~50 GPU-س على آلات T4 قابلة للمقاطعة** ($0.55/T4) — احتياطي موسمي لا أساسي |
| وثائق Colab الرسمية (FAQ) + fastero.com/blog/google-colab-limits + joshthompson.co.uk (مايو 2026) | [موثق] T4 عند التوفر · جلسة ≤12س · **لا حصة مجانية معلنة مضمونة** (تخصيص ديناميكي) — لا يُبنى عليه جدول تدريب |
| geotoolbox.ai/blog/best-open-source-llms (ديسمبر 2026) + respan.ai/blog/best-open-source-llms (محدثة 2026-11-20) | [موثق] ترتيبات النماذج المفتوحة ديسمبر 2026: Qwen3.8-27B ضمن الأفضل بترخيص Apache-2.0 («Self-hosted agents and fine-tuning») · DeepSeek V4.1 Flash ‏MIT ‏763B · Kimi K3/Step 5/GLM-5.3/MiniMax برخص مخصصة — لا مرشح جديد نظيف الترخيص بحجم قابل للتدريب المجاني أقوى من القائمة القائمة (مؤشر فرز لا قياس لنا) |
| فحص QCRI على HF (API) | [مُقيس] **Fanar-2-27B غير متاح للتنزيل العام** (خلف مصادقة) — خارج الترشح عمليًا · Fanar-1-9B متاح apache-2.0 (جيل أقدم — غير مقيس عندنا) |
| حسابات الذاكرة/البيانات (سكربت معلن) | [مشتق] QLoRA لفئة 27–35B الكثيفة: أوزان NF4 ≈ بارامترات×0.5 بايت (Jais-32B ‏16.2GB · Qwen3.8 ‏12.9GB) ⟵ إجمالي ≈ 17–25GB داخل T4×2=32GB — وبيانات v0.1 = 13,432 سجلًا ≈ 2.92M توكن/عصر (عدّ الملفات مقيس) — كلها [مشتق] **والإثبات النهائي Canary فقط** (أمر المالك: لا ادعاء تدريب مجاني قبل تجربة فعلية) |

> **حدود البحث الموثقة:** الترتيبات الخارجية مؤشرات فرز لا قياس لنا · لم تُنفذ أي تجربة تدريب في هذه الدفعة (التدريب يبدأ بعد اعتماد D-5 + Canary) · التصحيحان (سحب P100 + عدم وجود Adapters/HF Jobs في بطاقة Jais الحالية) يُصلحان الأدلة بلا حذف أي نتيجة قياس أو أرشيف.


## 24. تحقق دفعة 25 — عدة Canary واعتماد D-5 وتحقق ميكانيكا محلي (كله 2026-12-05 UTC — أمر المالك: «أنهِ مرحلة اختيار النموذج وادخل مرحلة التدريب الفعلي»)

| البند | الدليل | الوسم |
|---|---|---|
| ترخيص Qwen/Qwen2.5-0.5B-Instruct (نموذج تحقق الميكانيكا — غير مرشح) | تحقق حي عبر HF API: apache-2.0 (سجل `evaluation/results/m3/local-mechanics-cpu-r1.json` مراحل model_license/download) | [مُقيس] |
| تنزيل فعلي للنموذج الصغير بلا توكن (34 ث) + تدريب LoRA فعلي 8 خطوات + حفظ محول 46.7MB ببصمة sha256 + إعادة تحميل باردة بتوليد | الدليل ذاته (مراحل training/adapter/eval_before/eval_after + verdict) | [مُقيس] |
| إعادة توليد سجل التحقق الحي بالمدقق المصلح فاشل-مغلقًا | 9/9 تراخيص + 6/6 أحجام + صفر إخفاقات — `docs/11-training-first-reselection/verification-evidence-2026-12-05.json` | [مُقيس] |
| توافق الأدوات الحية: transformers 5.26 (BatchEncoding من apply_chat_template) · peft 0.22 (lora_dropout) · from_pretrained (dtype) | كشفها بتشغيل فعلي محلي قبل أي GPU — الإصلاحات ملتزمة بالكود | [مُقيس] |

> **حدود موثقة:** تحقق الميكانيكا المحلي ليس قياس جودة أي مرشح (`is_candidate_measurement: false`) ولا إثبات تدريب Jais-3-32B — إثبات قابلية التدريب المجانية حصرًا Canary على Kaggle T4×2 (§9). لا استبعاد لأي مرشح لبطء CPU (أمر المالك + ADR-0024).

## 25. تحقق دفعة 26 — مآل تشغيل Canary الأول وتشخيصه وإصلاح علّته (كله 2026-12-05/06 UTC — مهمة المراقبة الآلية: «إن فشل التشغيل اجلب سجل الوظيفة وشخص السبب من سطر الفشل، وإن كان خطأ كود فأصلحه والتزم وادفع وأعد التشغيل الكامل»)

| البند | الدليل | الوسم |
|---|---|---|
| مآل التشغيل 47533207225 (سير m3-canary-jais32b — run 1 — الالتزام e826044) | GitHub API: status=completed · conclusion=**failure** · 2026-12-05T14:55:13Z→15:34:47Z · الوظيفة 145714799729 (10 خطوات ناجحة + بوابة ختامية حمراء بالتصميم) | [مُقيس] |
| حالة النواة والحصة | `evaluation/results/m3/kaggle-run-evidence.json`: ERROR ‏15:34:39Z · GPU ‏0.0→**0.64** من 30.0 سا (TPU صفر) · التجديد 2026-12-12 | [مُقيس] |
| المراحل المنجزة قبل الفشل | `evaluation/results/m3/canary-jais-32b-qlora-t4x2-r1.json` (دليل جزئي): ترخيص apache-2.0 حيًا (revision c87efc1f) · 14 شريحة 69,588,030,549 بايت · تنزيل 69,558,676,624 بايت/693.9ث = 95.6 MB/s · قبلي EVAL-v0-001/002+M2P-01/M2P-10 بذروة VRAM ‏10571/12151MB · QLoRA ‏896 وحدة و137,363,456 معاملًا (256.2ث) · فصل صارم صفر مخالفات (13432→2000 · محمي 182) | [مُقيس] |
| سطر الفشل الخام | artifact ‏m3-canary-jais32b-1 (29,398 بايت): `script.py:358 tokenize_record` ← `jinja2.exceptions.TemplateError: Assistant message is missing a thinking field…` — القبليان ودليل الجلسة ملتزمان في 0eb1529 | [مُقيس] |
| الإصلاح | دالة `apply_chat_template_pair` في `scripts/kaggle/m3_canary_lib.py` (العلامة النصية عقدًا لا صنف الاستثناء — فحص v2.1 رقم 8) + إعادة توصيل `tokenize_record` + توسيع الالتقاط في قناة transformers (`m2_run_battery.py`) — gguf بلا مساس | [مُقيس] |
| الاختبار الدائم | `scripts/test_m3_canary.py` ‏**11/11** (جديد M3C-T11 سلوكي بالصنف الحقيقي `TemplateError` + فشل مغلق لبلا-علامة وبالعلامة-بلا-assistant + M3C-T08 يلزم الدليل الجزئي الجلسات الفاشلة) | [مُقيس] |

> **حدود موثقة:** التجربة **فشلت** — لا قابلية تدريب مثبتة ولا اجتياز معايير §9 الخمسة تدريبيًا (لا خسارة مقيسة ولا محول محفوظ ولا رفع أوزان) — معيار أ (VRAM) تحقق قبليًا فقط. لا تدريب كامل قبل نجاح Canary المعاد تشغيله كاملًا (ADR-0024). صفر مدفوعات · صفر أسرار · UTC حصرًا.

## 26. تحقق دفعة 27 — مآل التشغيل المصلح 47544601370 وتشخيصه الثلاثي وإصلاحه (كله 2026-12-05/06 UTC — مهمة المراقبة الآلية: «إن فشل التشغيل اجلب سجل الوظيفة والartifact وشخّص السبب من سطر الفشل، وإن كان خطأ كود فأصلحه والتزم وادفع وأعد التشغيل الكامل»)

| البند | الدليل | الوسم |
|---|---|---|
| مآل التشغيل 47544601370 (run 2 — الالتزام ba56c38 — الوظيفة 145750281862) | GitHub API: status=completed · conclusion=**failure** · 2026-12-05T16:53:14Z→17:40:52Z · 14/14 خطوات الوظيفة · البوابة الختامية حمراء بالتصميم | [مُقيس] |
| حالة النواة والحصة | `evaluation/results/m3/kaggle-run-evidence.json`: ERROR · GPU ‏0.64→**1.42** من 30.0 سا (TPU صفر) · التجديد 2026-12-12 | [مُقيس] |
| المراحل المنجزة قبل الفشل (التقدم عن run 1) | `evaluation/results/m3/canary-jais-32b-qlora-t4x2-r1.json` (دليل جزئي): التوكنة ‏**2000 سجلًا صالحًا صفر تخطيًا** (إصلاح دفعة 26 لعلّة TemplateError عَمِل فعليًا) ← محاولة التدريب: **OOM عند خطوة 1** (0 خطوات محسّن · oom_count=1 · ذروة torch ‏12.94/14.03GB / nvidia-smi ‏10365/11961MB) ← المحول حُفظ 570,272,174 بايت (fp32 · sha256 d61b91a3…) بفحص توليد غير فارغ | [مُقيس] |
| سطر الفشل 1 (التدريب) | artifact ‏m3-canary-jais32b-3: `خطوات محسّن منجزة: 0 (OOM عند خطوة 1) · خسارة None → None` — النواة بلا `model.train()` قط | [مُقيس] |
| سطر الفشل 2 (القياس البعدي) | سجل النواة الخام t=2772.9: ‏`ValueError: Some modules are dispatched on the CPU or the disk. Make sure you have enough GPU RAM to fit the quantized model…` من from_pretrained بعد 3.6ث من بدء العملية الباردة | [مُقيس] |
| سطر الفشل 3 (رفع المحول) | سجل الوظيفة خطوة hfupload: ‏`huggingface_hub.errors.BadRequestError` ← `ValueError: Invalid metadata in README.md.` ← `«base_model.0» with value «/tmp/jais32b-local» is not valid. Use a model id from https://hf.co/models` (400 من api/validate-yaml) | [مُقيس] |
| سبب OOM الخطوة 1 (المصدر) | مصدر transformers: ‏`GradientCheckpointingLayer.__call__` يشترط `self.gradient_checkpointing and self.training` معًا + `modeling_k2_horizon.py` يدعم checkpointing رسميًا (supports_gradient_checkpointing=True) — النواة لم تستدع model.train() فلم يختصر شيء | [موثق] |
| الإصلاحات الثلاث | النواة: ‏model.train()/model.eval() بالترتيب الصحيح مع توثيق الوضعين + دالة train_phase() (تحرير حتمي لكل مراجع الإطار) + mem_get_info في الدليل + `--max-gpu-gib 13` للقياس البعدي + base_model بمعرف المستودع الفعلي · العدّاء: وسيط --max-gpu-gib (بلا وسيط = السلوك الافتراضي حرفيًا) · السير: حارس base_model في خطوة الرفع | [مُقيس] |
| الاختبار الدائم | `scripts/test_m3_canary.py` ‏**12/12 فعليًا** (جديد M3C-T12 ساكن+سلوكي على المحلل الحقيقي + M3C-T08 وُسّع للأدلة الجزئية الصادقة بأرقام تدريب مقيسة مع سبب إيقاف موثق) | [مُقيس] |

> **حدود موثقة:** التجربة **فشلت** — لا قابلية تدريب مثبتة ولا اجتياز معايير §9 الخمسة تدريبيًا (معيار أ تحقق قبليًا حصرًا) — المحول المحفوظ مِن جلسة فاشلة (خطوة 0) لا يُعد دليل تدريب. لا تدريب كامل قبل نجاح Canary المعاد تشغيله كاملًا (ADR-0024). صفر مدفوعات · صفر أسرار · UTC حصرًا.

## 27. تحقق دفعة 28 — مراجعة مستقلة للالتزام d3a4f3c وإصلاح Gradient Checkpointing (كله 2026-12-06 UTC — أمر المالك: «راجع الالتزام d3a4f3c مراجعة مستقلة للكود الفعلي، مع التركيز على إصلاح Gradient Checkpointing… لا تفترض نجاح الإصلاح اعتمادًا على الاختبارات الساكنة وحدها. لا تبدأ تشغيل GPU جديدًا قبل إغلاق الملاحظات وإثباتها»)

| البند | الدليل | الوسم |
|---|---|---|
| الفجوة المؤكدة (ملاحظة المراجعة) | `scripts/kaggle/m3_canary_jais32b.py` قبل الدفعة: `gc_layers_active = any(getattr(m, "gradient_checkpointing", False) for m in model.modules())` ثم `print` ثم `"gradient_checkpointing_active": gc_layers_active` في دليل training — لا `raise` واحد مشروط عليها في النواة كلها (رصد لا حارس) | [مُقيس] |
| ضعف any() | نفس السطر: طبقة واحدة مفعّلة تكفي لTrue — لا حصر لعدد الطبقات القادرة ولا إلزام كلها مفعّلة | [مُقيس] |
| backward مكشوف | `loss.backward()` خارج أي try/except بينما forward وحده محمي — OOM في إعادة الحساب كان سيسقط الدليل كله | [مُقيس] |
| بطاقة base_model بلا تحقق | `"readme_base_model": MODEL_REPO` تُكتب قيمةً بلا قراءة الملف بعد التصحيح، وre.sub السطر-الواحد لا يصلح شكل الكتلة (خطأ HF الفعلي كان «base_model.0» أي قائمة) | [مُقيس] |
| الإصلاح — التقرير والمسبار والحارس | `m3_canary_lib.py`: `gc_activation_report` (كل-الطبقات) + `gc_training_guard` (فشل مغلق بلا إثبات) + النواة: `gradient_checkpointing_func=gc_probe_fn` محصية + تمريرة إثبات 8 توكنات + `RuntimeError` عند رفض الحارس + دليل `gc_proof` مستقل | [مُقيس] |
| الإصلاح — OOM والبطاقة | backward داخل try/except بصنف `torch.cuda.OutOfMemoryError` وبالنص معًا («OOM في backward عند خطوة ن») + `fix_adapter_card_base_model`/`adapter_card_base_model` لكلا الشكلين + `readme_verified` بقراءة الملف + رفع عند عدم التطابق + حارس السير مغلق من المكتبة نفسها (خروج 1) | [مُقيس] |
| الاختبار الدائم | `scripts/test_m3_canary.py` **13/13 فعليًا** (جديد M3C-T13 سلوكي+ساكن) + الأربع حوكمة أعيدت: batch24 10/10 + reset 14/14 + UX 20/20 + r3 8/8 | [مُقيس] |

> **حدود موثقة:** لا تشغيل GPU جديد بدأ في هذه الدفعة (أمر المالك: لا تشغيل قبل إغلاق الملاحظات وإثباتها) — إثبات المسبار والحارس الفعلي على GPU يبقى لإعادة تشغيل السير المقبلة. لا قابلية تدريب مثبتة ولا تغيير حالة Canary (الفشل الموثق بدفعة 27 قائم). الاختبارات الساكنة والسلوكية على المكتبة الصرفة لا تعادل تشغيل GPU — وهي التي تمنع بدء تشغيل بلا إثبات. صفر مدفوعات · صفر أسرار · UTC حصرًا.

## 28. تحقق دفعة 29 — إعادة تشغيل Canary الفعلية بالالتزام ed09fbb وتشخيص العلل الثلاث وإصلاح الجراحي (كله 2026-12-06 UTC — أمر المالك: «نفّذ إعادة تشغيل Canary الفعلية لJais-3-32B على Kaggle T4×2 باستخدام آخر التزام معتمد ed09fbb05bd4bd61d612dcca46fb7a3957c1d259… لا تخفِ الإخفاقات ولا تعلن نجاحًا جزئيًا»)

| البند | الدليل | الوسم |
|---|---|---|
| استنساخ نظيف على الالتزام الملزم | `git clone` محلي: ‏HEAD == ed09fbb05bd4bd61d612dcca46fb7a3957c1d259 · فرع main · شجرة نظيفة (صفر تعديلات) — وrun 5 ‏GHA يسجل head_sha = ed09fbb حرفيًا والفحوص القبلية نجحت عليه (13/13 + 10/10 على العدّاء) | [مُقيس] |
| التشغيل 4 (سياق الجلسة — بدأه المالك قبل التزام دفعة 28) | `evaluation/results/m3/` عند الالتزام `7867c21` (محفوظ بتاريخ git): نواة النسخة 3 · 118.0د · حصة 1.42→3.37 · 117 خطوة محسّن · خسارة 0.96378→0.43623 (إعادة احتساب مستقلة من canary-training-log.jsonl: ‏0.99517→0.45444) · صفر OOM/NaN · GC مفعّل · محول 543.9MB sha256 668294ee… مرفوع لAlkemos/alkemosai-weights (hf-upload.json · 2026-12-06T00:16:12Z) | [مُقيس] |
| عائق ذاكرة الأب للقياس البعدي (التشغيل 4) | artifact ‏m3-canary-jais32b-3: ‏`torch.OutOfMemoryError: Tried to allocate 9.19 GiB. GPU 0 … 4.18 GiB is free. Process 7 has 10.28 GiB` عند caching_allocator_warmup في transformers 5.20.2 — والدليل الداخلي `memory_freed_for_after_eval.free_gb_per_gpu = {0: 4.28, 1: 2.88}` — وعائلة السلوك موثقة خارجيًا: ‏accelerate#973 · transformers#21094 · transformers#31479 | [مُقيس + مصدر خارجي] |
| موت التشغيل 5 على الالتزام الملزم | artifact ‏m3-canary-jais32b-5: ‏`File "script.py", line 289, in train_phase · bnb_4bit_compute_dtype=torch.float16 · UnboundLocalError: cannot access local variable 'torch'` — دليل النواة: 32.7د · مراحل environment→eval_before كاملة ثم فشل — السبب: `import torch.utils.checkpoint` داخل train_phase (دفعة 28) يربط torch محليًا | [مُقيس] |
| فقدان التزام أدلة التشغيل 5 | سجل وظيفة GHA ‏47582834631: `CONFLICT (content): Merge conflict in evaluation/results/m3/canary-jais-32b-qlora-t4x2-r1.json … push conflict — retry 1..5` والحلقة تنتهي بsleep (رمز 0) فالخطوة success بلا دفع — الأدلة أُلزمت يدويًا من الartifact بهذه الدفعة | [مُقيس] |
| الحصة المجانية | kaggle-run-evidence للتشغيلين: ‏1.42→3.37→3.92 من 30.0 GPU-سا (TPU صفر) — التجديد 2026-12-12 — صفر مدفوعات | [مُقيس] |
| الإصلاح والاختبار الدائم | `scripts/kaggle/m3_canary_jais32b.py`: الاستيراد على مستوى الوحدة بعد import torch · `scripts/test_m3_canary.py` M3C-T14: ‏سلوكي (UnboundLocalError فعلي في محاكاة stdlib + الشكل المصلح يعمل) + ساكن AST (صفر استيراد مجرد لtorch داخل أي دالة) — 14/14 | [مُقيس] |
| معايير §9-7 من الخام (تقييم مستقل — النواة ماتت قبل خطوة التقييم) | (أ) GPU1 ‏14.2/14.55GiB > 14 ✗ · (ب) صفر OOM تدريبيًا لكن OOM بعدي قاتل ✗ · (ج) 0.964→0.436 عند 117 خطوة (≥100 حد النواة · <500 مدى المواصفة) ✓/موثق · (د) صفر NaN ✓ · (هـ) الخطوة 150 لم تُبلغ ✗ — **لا اجتياز** | [مُقيس] |

> **حدود موثقة:** لا قابلية تدريب معلنة ولا اجتياز معايير §9-7 — التشغيل 4 أنجز تدريبًا جزئيًا موثقًا (117 خطوة) ومحولًا مرفوعًا (دليل حفظ/رفع لا اجتياز) والتشغيل 5 مات قبل التحميل — عائق ذاكرة الأب للقياس البعدي قائم بلا إصلاح (قرار المالك: إصلاح معماري أو §9-8) — إعادة تشغيل واحدة بالكود المصلح وفق روتين المالك الموثق (§25/§26) لا إعادة غير محدودة — مجاني حصرًا · صفر مدفوعات · صفر أسرار (مسح نظيف) · UTC حصرًا.

## 29. تحقق دفعة 30 — مآل إعادة التشغيل الواحدة والحكم الصريح النهائي FAIL (كله 2026-12-06 UTC — أمر المالك: «أعطني حكمًا صريحًا: PASS أو FAIL… لا تخفِ الإخفاقات ولا تعلن نجاحًا جزئيًا»)

| البند | الدليل | الوسم |
|---|---|---|
| مآل التشغيل 6 | `evaluation/results/m3/` عند الالتزام `0623971` (التزام آلي نجح): نواة النسخة 5 · 35.5د · حصة 3.92→4.51 · المراحل environment→eval_before كاملة ثم TypeError | [مُقيس] |
| إصلاح دفعة 29 عَمِل فعليًا | نفس الدليل: النواة تجاوزت bnb_4bit_compute_dtype (سطر موت التشغيل 5) ودخلت train_phase حتى توصيل المسبار | [مُقيس] |
| علّة الموت الثالثة | artifact ‏m3-canary-jais32b-6: ‏`TypeError: PreTrainedModel.gradient_checkpointing_enable() got an unexpected keyword argument 'gradient_checkpointing_func'` — وسيط غير موجود في 5.20.2 | [مُقيس] |
| توقيع API الفعلي من المصدر | transformers 5.20.2 المثبت: ‏`gradient_checkpointing_enable(gradient_checkpointing_kwargs=None, every_n_layers=1, offload=False)` — الدالة المحصية تُبنى داخليًا `partial(checkpoint, **kwargs)` — نقطة الحقن: ‏`_gradient_checkpointing_func` لكل طبقة (modeling_layers.py:110) | [مُقيس من المصدر] |
| الحكم الصريح | **FAIL** — (أ) 14.2/14.55GiB>14 على GPU1 ✗ · (ب) OOM قاتل في القياس البعدي ✗ · (ج) 0.96378→0.43623 عند 117 خطوة مقيسة بلا تقييم نواة · (د) صفر NaN ضمن المقيس · (هـ) غير مثبت (150 لم تُبلغ) ✗ — لا قابلية تدريب معلنة ولا انتقال لT2 | [مُقيس] |
| سجل التشغيلات الست | ①47533207225 TemplateError · ②4754436772 jinja2 (بلا GPU) · ③47544601370 OOM خطوة1 · ④4757602412 تدريب كامل الطور ثم ذاكرة الأب · ⑤47582834631 (ed09fbb) تظليل torch · ⑥47602964399 توقيع API — الحصة التراكمية 4.51 من 30 | [مُقيس] |

> **حدود موثقة:** التوقف عند إعادة التشغيل الواحدة وفق الانضباط الملتزم بدفعة 29 («لا إعادة تشغيل تلقاعية غير محدودة عند الفشل» — أمر المالك) — ما ثبت فعلًا: التدريب الحقيقي يعمل والمحول يُحفظ ويُرفع والبوابة كشفت العلل الخمس بكلفة تراكمية 4.51 GPU-سا لا بتدريب كامل — العوائق المتبقية بقرار المالك (توصيل المسبار بحقن السمة + تحقق محلي قبل GPU + ذاكرة الأب المعمارية + §9-8) — مجاني حصرًا · صفر مدفوعات · صفر أسرار · UTC حصرًا.

## 30. تحقق دفعة 31 — إصلاح مستقل لأسباب فشل Canary r1 بعد الحكم FAIL (كله 2026-12-06 UTC — أمر المالك: فحص الكود بنفسك، لا تشغّل Kaggle/GPU، نفّذ دون انتظار الموافقات الروتينية)

| البند | الدليل | الوسم |
|---|---|---|
| علّة التشغيل 6 (التوقيع) | قراءة-فعلية للمصدر المثبت transformers 5.20.2 (modeling_utils.py:3109): `gradient_checkpointing_enable(gradient_checkpointing_kwargs=None, every_n_layers=1, offload=False)` — لا وسيط `gradient_checkpointing_func` — وأُعيد إنتاج TypeError ميكانيكيًا محليًا | [مُقاس من المصدر + مُعاد إنتاجًا] |
| الكود البعيد الفعلي للأساس | ‏`modeling_k2_horizon.py` من HF (revision `c87efc1f` — نفس الموثقة بدليل التشغيل 6): `class K2HorizonDecoderLayer(GradientCheckpointingLayer)` — الصيغة الحديثة فالحقن بالسمة صحيح | [مُقيس من المصدر] |
| الإصلاح (م1) | `scripts/kaggle/m3_canary_jais32b.py`: تفعيل بالوسائط الموثقة + `mlib.inject_gc_probe` بعد التفعيل (غلاف يفوّض للدالة الأصلية — modeling_layers.py:110 نقطة الاستدعاء) | [مُختبر] |
| الميكانيكا المحلية (م2) | ‏`evaluation/results/m3/gc-mechanics-cpu-r1.json` (تنفيذ فعلي محلي): **18/18 فحصًا** على transformers 5.20.2 + peft 0.21.2 + torch 2.15.0+cpu — إعادة إنتاج العلّة + نداءات فعلية 3=3 + تدرج عبر نقاط التحقق + صحة العداد + صفر تظليل torch | [مُقاس] |
| اختبارات الانحدار (م3) | ‏M3C-T15/T16/T17 في `scripts/test_m3_canary.py` — المجموعة **17/17 فعليًا** | [مُقاس] |
| سير الأدلة (م4) | ‏`scripts/kaggle/m3_evidence_commit.py` مختبر بمستودعات رملية (نجاح/تعارض `-X theirs`/استنفاد → خروج 1 + رقعة احتياطية/غياب دليل نواة ناجحة) + السير يستدعيه بلا الحلقة القديمة | [مُختبر] |
| ذاكرة الأب (م5) | ‏mlib.gpu_release_sequence (5 خطوات تنفذها النواة) + mlib.child_gpu_budget من الحرة المقيسة (أرقام التشغيل 4: 2.88GB → فشل مغلق دون الأرضية 8) — العلاج المعماري موثق للمالك (يحتاج GPU) | [مُختبر محليًا بلا GPU] |
| سقف VRAM والوتيرة (م6) | ‏mlib.throughput_feasibility بأرقام التشغيل 4 المقيسة (1294 توكن/خطوة · 33.6 توكن/ث): 500 خطوة ≈ 5.4 ساعة غير قابلة · الحد داخل سقف 75د = 116 ≈ 117 المقيسة · ‏mlib.vram_cap_assessment: ‏14.2 > 14 بهامش −0.2 | [محسوب من المقيس] |
| التحقق النهائي | m3-canary 17/17 + الحوكمة الأربع أعيدت فعليًا + py_compile نظيف + مسح أسرار نظيف + مراجعة مستقلة للفروق (git diff) | [مُقاس] |

> **حدود موثقة:** صفر تشغيل Kaggle/GPU وصفر استهلاك حصة (أمر المالك — شرط الإغلاق) · لا مساس بمواصفة §9 أو عتباتها أو النموذج · إثبات GPU للمسبار والتسلسل الحراري مؤجل لإعادة التشغيل بقرار المالك بعد المراجعة المستقلة · مجاني حصرًا · صفر مدفوعات · صفر أسرار · UTC حصرًا.

## 31. تحقق دفعة 32 — استئناف التدريب الفعلي لJais-3-32B: فصل عمليات مستقلة + إعدادات §9-8 + نقاط تحقق دورية (كله 2026-12-06 UTC — أمر المالك: استئناف التدريب الفعلي، لا انتظار موافقات بين الخطوات الروتينية)

| البند | الدليل | الوسم |
|---|---|---|
| نقطة البداية | main عند الالتزام `43a31bb` (دفعة 31) — شجرة نظيفة ومتزامنة مع origin/main، وكل إصلاحات العلل الست محراسة باختبارات 17/17 | [مُقيس من git] |
| الفصل الحقيقي بين المراحل | `scripts/kaggle/m3_canary_jais32b.py`: أطوار all/train/resume-verify/eval — السائق لا يستورد torch قط (AST: كل استيراد torch داخل حارس `if PHASE != "all"` — M3C-T18) والتدريب عملية بنت تنتهي بالكامل (لا train_phase داخلية) | [مُختبر ساكنًا] |
| إعدادات §9-8 المخففة | النواة: r=8 α=16 dropout=0.05 · سياق 1024 · NF4/FP16 · تراكم 8 · lr 2e-4/warmup 20 · توقيع GC الموثق ل5.20.2 محفوظ (إصلاح دفعة 31 بلا مساس) | [مُختبر] |
| استخراج أهداف LoRA من التعريف | `mlib.extract_lora_targets` (تقاطع كل-الطبقات — أسماء القياسية وغير القياسية بالنماذج الوهمية 6 حالات + فشل مغلق عند الفراغ) — M3C-T19 | [مُختبر سلوكيًا] |
| نقاط التحقق والاستئناف | `mlib.validate_ckpt_dir/ckpt_pointer_*` + دليلان متناوبان بمؤشر latest (لا حذف) + trainer_state (خطوة/توكنات/ترتيب/RNG/بصمة إعدادات) + اكتشاف استئناف من /kaggle/input — M3C-T20 | [مُختبر سلوكيًا] |
| إثبات الاستئناف | عملية مستقلة باردة (resume-verify): تحميل كامل + خطوتا محسّن + تحقق التغيرين (تحميل/خطوات) وحالة المحسّن بأجهزتها | [مُوصَّل ومُختبر ساكنًا] |
| أسماء الأدلة الجديدة | `train-jais-32b-qlora-r8-t4x2-v1.json` + سجل تدريب + وسوم before-base-v2/after-adapter-v2 + adapter-r8 — أدلة canary-* السابقة باقية (فحص T03/T16: أسماء الجولة القديمة غير مستعملة) | [مُختبر] |
| السير والرفع | m3-canary-jais32b.yml: رفع adapter-r8 + نقطة التحقق الأحدث (المؤشر) إلى `Alkemos/alkemosai-weights/train-jais-3-32b-qlora-r8-v1` + استبعادات artifact الجديدة | [مُختبر ساكنًا] |
| الحكم الجديد | `training_pass` بأركان المالك (خطوات ≥100 · خسارة · صفر NaN/OOM · محول متحقق · استئناف مُثبت) — معايير §9 توثيقًا لا بوابة إيقاف (الزمن حاكم) | [مُختبر ساكنًا] |
| المحاولة الأولى للتشغيل الفعلي | الالتزام `bd1786f`: سير 47654828305 (نواة النسخة 7) · 37.3د · الحصة 4.51→5.14 (0.63 GPU-سا) — فشل مغلق عند استخراج أهداف LoRA: `{'n_decoder_layers': 0, 'global_linear_leaf_counts': {'lm_head': 1}}` · إصدارات فعلية: torch 2.11.0+cu130/transformers 5.20.2/peft 0.21.2/bnb 0.50.2 · تحميل الأساس 290.9ث NF4 · **القياس القبلي كامل بوسم v2** · ابن تدريب مستقلة انطلق فعليًا | [مُقيس] |
| علّة المحاولة الأولى وإصلاحها | طبقات NF4 صنفها `Linear4bit` (bnb يستبدلها — lm_head وحده بقي nn.Linear) فلم يطابقها التطابق الحرفي — الإصلاح: تطابق عائلة Linear بالبادئة + توثيق `linear_class_names_seen` + حفظ نص فشل الابن برسالة السائق + M3C-T19 بحالة Linear4bit (20/20 بعدها) | [مُقيس + مُختبر] |
| إعادة التشغيل الواحدة | نُفذت: نواة النسخة 7 (sha الكود `b0459f2` · دُفعت 14:18Z) اكتملت `COMPLETE` عند 05:03:22Z بتدريب فعلي 505 خطوة — أدلتها ملتزمة `950e48c` | [مُقيس] |
| الاختبارات | m3-canary **20/20 فعليًا** (T18/T19/T20 جديدة + تحديث T03/T11/T12/T14/T16/T17) + py_compile نظيف + مسح أسرار نظيف — وبعد إصلاح علّة رفع النقطة: **24/24** (M3C-T24 جديدة + T12 محدّث للحرس الموحد) | [مُقاس] |
| طابور Kaggle الطويل (تأخير مثبت بأمانة) | النواة بقيت QUEUED من دفعها 14:18Z حتى **22:12:26Z ≈ 7.9سا** (139 استطلاعًا) — تشغيل الانتظار 47659889974 فشل بسقفه 330د عند 19:47:58Z والنواة في الطابور، وتشغيل الجمع 47694118772 قُتل بحد المنصة 6سا/وظيفة عند 01:52:59Z (cancelled) **والنواة ما تزال تعمل — أكملت بعدها ونجحت: مخرجاتها باقية على Kaggle لا فقد** (الفصل البنيوي بين الانتظار والجمع صمم لهذا الذيل) | [مُقيس] |
| الجمع الحساس بالحالة (استرداد بلا إعادة تشغيل GPU) | المهمة المجدولة 565184: جمع فوري 39ث عبر 47754398100 → 13 ملف أدلة نزلت والتُزمت `950e48c` (الملخص +651 سطر · سجل jsonl +112 · قبل/بعد v2 · ckpt-latest.json) + أرتيفاكت m3-canary-jais32b-12 (58KB · SHA256 e1ca542e…) | [مُقيس] |
| علّة رفع النقطة وإصلاحها | 400 «base_model.0 = /tmp/jais32b-local» — بطاقة ckpt الدورية بلا حارس دفعة 27/28 (كان على المحول حصرًا) → إصلاح `9c97327`: mlib.sanitize_dir_model_card موحد + guard_card على الدليلين + M3C-T24 + محاكاة حدودية بعميل HF وهمي — النواة بلا مساس بايت | [مُقيس + مُختبر] |
| إعادة الجمع والإيصالات | 47756120990 (05:25Z): «حُرست بطاقة ckpt-a» → رفع النقطة نجح → إيصالات محدثة `8bc2f14` (hf-upload-train-v1.json 05:25:45Z + kaggle-run-evidence 05:25:39Z · kernel_outcome=success · failure=null) — البناء أخضر | [مُقيس] |
| أرقام التدريب المقيسة | **505 خطوات محسّن** (سقف 340د الحاكم لا بعطل) · 671,134 توكن · 32.9 توكن/ث · 1329 توكن/خطوة · 20415.3ث · خسارة 0.960→0.303 (تحقق مستقل: أرباع 0.682→0.427→0.372→0.347 · أدنى 0.1715@275 · آخر خطوة 0.1764) · صفر OOM/NaN · 896 وحدة LoRA (68,681,728 معامل) · GC 65 طبقة · 11 نقطة تحقق كل 50 · ذروة VRAM تدريبًا 12.25/14.91GB | [مُقيس] |
| الاستئناف المُثبت | عملية باردة مستقلة: ckpt-a@505 صفر نواقص → خطوتان فعليتان → عداد 507 والمجدول 507=المتوقع · محسّن 6272 مدخلًا منقول · أوزان تحركت max_abs 0.0666 · خسائرتان منتهيتان [0.3084، 0.2270] · 16 ميكرو-دفعة · pass=true | [مُقيس] |
| التقييم البعدي المستقل | ok بـcold_reload=true بعد انتهاء العمليتين (requires_separate_session=false — الفصل المعماري تحقق) — **وانحدار مثبت على مجسات الثبات: M2P-01 السعرات 3/3→0/3 والماكروز 0/3→1/3 · M2P-10 الإحالات 3/3→0/3 · EVAL-v0-001 0.583→0.333 · EVAL-v0-002 0.833→0.667 — خسارة التدريب ≠ تحسن الجودة — موثق للمالك** | [مُقيس] |
| الرفع لمستودع الأوزان | `Alkemos/alkemosai-weights/train-jais-3-32b-qlora-r8-v1`: adapter (6 ملفات · sha256 المحول f4e733fe…) + ckpt-latest (ckpt-a@505 · ~415.4MB بمحول+محسّن+مجدول+trainer_state) — استئناف عبر الجلسات جاهز | [مُقيس] |
| الحصة المقيسة | 11.99/30 GPU-سا مستخدمة عند إيصال الجمع (المحاولة الأولى 0.63 + جلسة التدريب ~6.85 فوق 5.14) — التجديد 2026-12-12 | [مُقيس] |

> **حدود موثقة:** التشغيل الفعلي نُفذ واكتمل (النواة النسخة 7 `b0459f2` اكتملت `COMPLETE` 05:03:22Z — `training_pass=true` وأركانه الستة مقيسة والأدلة بثلاث قنوات: git + HF + أرتيفاكت) — **بصدق: الأفق 3000 خطوة غير مكتمل (505/3000) وتحسن الجودة غير مثبت (انحدار مثبت على مجسات الثبات) ولا محول جاهز للإنتاج** · سكربت الميكانيكا m3_gc_mechanics_cpu.py يتطلب torch (غير مثبت في بيئة التحرير) — دواله في المكتبة لم تُمس ودليله الملتزم بدفعة 31 قائم وعقوده الساكنة مغطاة بT14/T18 · مجاني حصرًا (الحصة **11.99 من 30** GPU-سا — التجديد 2026-12-12) · صفر مدفوعات · صفر أسرار · UTC حصرًا · لا مساس بمواصفة §9 أو عتباتها أو النموذج (ADR-0025) أو إنتاج Alkemos/EVO/بيانات العملاء.


## 32. تحقق دفعة 38 — خطوة 12 ديسمبر 2026: إطلاق الجلسة العلاجية وإكمالها + قياس Qwen3.8-27B (كله 2026-12-12/13 UTC — أمر المالك: «نفّذ خطوة 12 ديسمبر 2026… ابدأ التنفيذ الفعلي الآن» ثم الأمر الثاني: «انتقل إلى اختبار نموذج Qwen بحجم 27B»)

| البند | الدليل | الحالة |
|---|---|---|
| الحصة المجانية | m3-kaggle-run-evidence-train-v1: الحصة **9.46/30 GPU-سا** مستخدمة عند الجمع (التجديد 2026-12-19) — بطارية 2B محلية CPU (llama-cpp-python 0.3.38 — عجلة المشروع) | [مُقيس] |
| الجلسة العلاجية (بند 12-ديسمبر المقيّد) | تشغيل GHA **49016172431** (workflow_dispatch 19:27Z) → النواة alkemosai/m3-canary-jais32b ‏**COMPLETE** بعد 308.5د GPU — `training_pass=true` (أركانه الستة) — الأدلة: الالتزام **0a24927** (train-jais-32b-qlora-r8-t4x2-v2-therapeutic.json كامل) | [مُقيس — قبل/بعد العينة الحرجة 20: صفر انحدار · 9 تحسنات · متوسط num ‏0.316→0.520 · truncated_n=0 · انحدارَا المجسين M2P-01/M2P-10 موثقان بأمانة] |
| إيقاف اختبارات Qwen الصغيرة | بطارية Qwen3.5-2B اكتملت قبل الأمر (36/36 · num 0.285 — الالتزام **2cbf667**) · المجسات قطعت عند 5/14 · الفئتان 4B/0.8B لم تقس بعده — أمر المالك: «أوقف فورًا» | [مُقيس] |
| التحقق الدقيق من Qwen 27B | HF API: Qwen/Qwen3.8-27B (جيل 3.8 · كثيف 27B · 64 طبقة · VLM · تفكير افتراضي) · ترخيص apache-2.0 · GGUF ‏UD-Q4_K_M ‏16.56GB من unsloth · بنية qwen35 (ترويسة مقروءة بأمر Range مباشر — بلا تنزيل 16GB) | [مُقيس] |
| قياس Qwen3.8-27B على البطارية | تشغيل GHA **49021359967** — النواة alkemosai/m2-battery-qwen3-8-27b ‏(دفع 20:18Z · RUNNING منذ 20:19Z بالتوازي مع النواة العلاجية) — نفس بروتوكول Jais-3-32B (36 عينة حتمية · 2048/2560 · 4096 · جشع · فحوص v2.2 · مجسات v1.3) | [مُقيس — اكتمل عبر نواتين: cbc26ed جزئية 32/36 + 5992c03 كاملة 36/36 + المجسات 14/14: num ‏0.531 الأعلى بين التسعة · M2P-01 ‏3/3 · العربية 0.048 (تفكير إنجليزي مرئي) · 0.92 توكن/ث على T4×2] |

> **حدود موثقة:** مجاني حصرًا (صفر مدفوعات · صفر بطاقات) · بلا أسرار في المستودع (R-35) · لا مساس ببيانات العملاء أو الإنتاج أو المصادر الأساسية (قراءة-فقط حصرًا) · توقيت القاهرة للتوثيق وطوابع UTC للآلة (ADR-0027/ADR-0013).

## 33. تحقق دفعة 39 — تصحيح بروتوكول تقييم Qwen3.8-27B: تنقية وسم إغلاق think اليتيم + إعادة حساب موحدة للتسعة (كله 2026-12-13 Africa/Cairo — صُوّب تاريخه من 2026-12-14 بمراجعة b39r وفق ADR-0027: طابع الالتزام c447b8e ‏2026-12-13T20:40Z = 22:40 قاهرة — أمر المالك: مراجعة وتصحيح بروتوكول التقييم دون تدريب أو استهلاك GPU)

| البند | الدليل | الحالة |
|---|---|---|
| العيب (فحص v2.3 رقم 11) | `scripts/m2_run_battery.py` — `strip_think` كانت تزيل الأزواج المغلقة الكاملة لعائلة think القديمة حصرًا فبقي التفكير الإنجليزي بعد وسم الإغلاق اليتيم | **مؤكد ومُصلَح** — المنطق الرباعي الموحد (المعتمد لعائلة ifm منذ v2.1) مع حماية الإجابة الصحيحة |
| المصابان بالبايتات | Qwen3.8-27B: وسم إغلاق يتيم في 28/36 بطارية و11/14 مجسًا (من raw — البايتات `3c 2f 74 68 69 6e 6b 3e`) · Ornith-1.5-9B: 16/36 و6/14 (في output المخزن — عدّاء GHA قديم بلا raw) | موثق في `rescore-v3/` وسجل T40 |
| برهان انحدار Jais | إعادة التنقية على خام Jais-3-32B الخمسين سجلًا (بطارية+مجسات) أعادت النص المخزن نفسه حرفيًا — عائلة ifm مُعالجة منذ v2.1 | **صفر تغيير** (اختبار T40 دائم) |
| الاختبارات الدائمة | `scripts/test_m2_runner_checks.py` ‏T38–T40 (ثنائية اللغة + حماية الإجابة + الأدلة الحقيقية للنموذجين) | **43/43 PASS** |
| إعادة الحساب الموحدة | `scripts/m2_rescore_orphan_close.py` (قراءة-فقط حتمي بلا أي توليد) → `evaluation/results/m2/rescore-v3/` — سبعة من التسعة مطابقون تمامًا | **مكتمل** + تقرير مقارنة `m2-rescore-v3-comparison.md` |
| حسم تفوق Qwen الحسابي | بعد التصحيح: **0.456 (الثالث)** خلف gemma-4-26B ‏0.487 وJais-3-32B ‏0.478 — كان 0.531 «الأعلى» بأرقام التفكير (برهان EVAL-v0-125) · حكم التمرين 1.0→0.0 (برهان EVAL-v0-138) | **لم يكن حقيقيًا بصفته الأعلى** · M2P-01 ‏3/3 حقيقي من الجواب العربي نفسه |
| العربية المصححة | Qwen3.8-27B: 0.048→**0.789** (الباقي 4 مبتورة داخل تفكير بلا وسوم + 2 بلا حكم لقصر النص) · Ornith: 0.048→**0.429** | موثقة في مصفوفة v6 |
| المصفوفة الجديدة | `compare/m2-dimension-matrix-v6.{md,json}` من rescore-v3 (فحوص v2.3 موحدة) | **v1..v5 التاريخية باقية بلا حذف** |
| القيود | مجاني حصرًا · بلا GPU ولا تدريب ولا سير Kaggle جديد · بلا أسرار (فحص نظيف) · نصوص ADR-0025/0026 وD-5/D-15/D-17 لم تتغير حرفيًا | سارية |

## 34. تحقق المراجعة التصحيحية المستقلة لدفعة 39 (b39r) — أرقام التفكير لا تُحتسب نجاحًا (2026-12-13 Africa/Cairo — أمر المالك ببنوده الثمانية: راجع السجلات الأربعة المبتورة 083/113/117/133 · لا تسمح باحتساب أرقام التفكير نجاحًا · أعد حساب الترتيب الحسابي بأمانة بلا حذف سجلات · راجع ادعاء ثبات سبعة نماذج · صحح تاريخ الدفعة وفق توقيت القاهرة · احفظ كل الأدلة ولا تمس ADR-0025 ولا قرار Jais · بلا تدريب/GPU/Kaggle · اختبارات وفحص أسرار ثم الدفع إلى main)

| البند | الدليل | الحالة |
|---|---|---|
| السجلات الأربعة المبتورة | EVAL-v0-083/113/117/133 لQwen3.8-27B — كلها finish=length بتفكير إنجليزي بلا وسوم ولا جواب (028 من العائلة نفسها أيضًا) | **مؤكدة بلا إجابة** — أرقامها (1.0/0.667/1.0/0.833) وسلامة 083 وحكم 113 كانت تُحتسب نجاحًا في v3 |
| القواعد الحتمية الثلاث | `scripts/m2_rescore_no_answer_b39r.py` (قراءة-فقط حتمي): R1 ‏finish=length ∧ لا وسوم ∧ لا تنقية · R2 صوت الغائب «The user…/Let me… the user» (عدّاء GHA القديم — الشواهد المضادة GLM/gemma لا تُصنف) · R3 قائمة بادئة بايتية (Ornith ‏M2P-13) | 45 سجل بطارية + 15 مجسًا مصنفة «بلا إجابة» عبر Qwen3.8-27B ‏(8+3) وJais-3-32B ‏(4+1) وJais-3-7B ‏(13+4) وOrnith ‏(20+7) — **لا سجل حُذف** (علامة `thinking_only_v4` في كل سجل) |
| rescore-v4 | `evaluation/results/m2/rescore-v4/` — سجلات كاملة فوق v3 + ملخصات + `m2-rescore-v4-comparison.md` بالأدلة البايتية لكل سجل مصنف | **مكتمل** — الأصول وrescore-v3 وrescore/ لم تُمس (اختبار T45) |
| الترتيب الحسابي النهائي | gemma-4-26B ‏0.487 > Qwen3.5-9B ‏0.425 > Jais-3-32B ‏0.373 > GLM ‏0.355 > gemma-4-12b ‏0.316 > Jais-3-7B ‏0.276 > **Qwen3.8-27B ‏0.272 (السابع)** > Ornith ‏0.184 > gpt-oss ‏0.110 | **تفوق Qwen لم يكن حقيقيًا قط** (كان «الأعلى» 0.531 في v5 و«الثالث» 0.456 في v3) — وسلامته 1.0→0.75 وخططه 1.0→0.0 وM2P-10 ‏1·0·1→**0·0·0** (نصها كله تفكير) — وM2P-01 ‏3/3 وM2P-04 ‏3/3 وM2P-09 ‏1 بقيت حقيقية من الجواب نفسه |
| ادعاء «ثبات سبعة نماذج» | أبعاد المصفوفة الستة (بطارية): صحيح — سبعة مطابقون قبل b39r · المجسات الكاملة: خلايا تغيّرت لخمسة نماذج غير المصابين في v3 (مصنف الأمانة المعمم — موثقة في مقارنة v3 §2) | **صحيح في نطاقه المعلن فقط** — والنظيفة تمامًا في كل شيء خمسة (برهان انحدار b39r: صفر تصنيف وصفر تغيير أبعاد) |
| تصويب تاريخ الدفعة 39 | طابع الالتزام c447b8e ‏2026-12-13T20:40:32Z = 2026-12-13 ‏22:40 بتوقيت القاهرة (ADR-0027) | **صُحح من 2026-12-14 إلى 2026-12-13** في STATE والتقرير وسجل المصادر وDECISIONS وREADME والخريطة |
| المصفوفة الجديدة | `compare/m2-dimension-matrix-v7.{md,json}` من rescore-v4 بعمود «بلا إجابة» الصريح | **v1..v6 التاريخية باقية بلا حذف** |
| الاختبارات | `scripts/test_m2_runner_checks.py` ‏T41–T45 الدائمة (السجلات الأربعة + القواعد الثلاث + الشواهد المضادة والانتصارات الحقيقية + الملخصات والترتيب + v7 والتاريخ) | **48/48 PASS** + فحوص اتساق الرأس الأربعة وحارس M3C-T25 محدثة بلا خفض أي معيار + فحص أسرار نظيف |
| القيود | مجاني حصرًا · بلا GPU ولا تدريب ولا سير Kaggle جديد · لا مساس ببيانات العملاء أو الإنتاج أو الأصول الموقعة (قراءة-فقط) · نصوص ADR-0025/0026 وD-5/D-15/D-17 لم تتغير حرفيًا (لا مساس بقرار اختيار Jais) | سارية |

## 35. تحقق دفعة 40 — بدء المرحلة T3: التقييم الكامل قبل/بعد تدريب Jais-3-32B (كله 2026-12-14 Africa/Cairo — أمر المالك ببنوده السبعة: اقرأ STATE والخارطة وتقارير 34/38/39 واعتمد rescore-v4/v7 · مقارنة عادلة 162+14 بنفس الإعدادات · استبعاد التفكير الداخلي وأي سجل بلا إجابة · فحص الحصة فعليًا وحساب التكلفة قبل التشغيل · لا تشغيل جزئي عند عدم الكفاية · لا تدريب/لا تغيير أساس/لا مدفوع/لا بيانات عملاء · احفظ الأدلة والمقارنة واختبر وفحص الأسرار وادفع)

| البند | الدليل | الحالة |
|---|---|---|
| الحصة الفعلية المتاحة | آخر إيصال GPU مقيس: `evaluation/results/m2/kaggle-run-evidence-qwen3.8-27b-r13.json` @ 2026-12-13T17:42Z — **25.96/30 مستخدمة → 4.04 متبقية · التجديد 2026-12-19 00:00** (ولا استهلاك GPU بعده: الدفعة 39 وb39r قراءة-فقط) | [مُقيس — لا يمكن قراءة الحصة الحية من هذه الجلسة (اعتمادات Kaggle أسرار GHA عند المالك — R-35) فالإيصال الملتزم هو الدليل، والقراءة الحية صارت بوابة إلزامية داخل السير نفسه] |
| تكلفة T3 | `scripts/t3_quota_cost.py` → `evaluation/results/m3/t3/t3-cost-and-quota.json` — من الوتائر المقيسة حصرًا (أساس 234س/حالة n=20 · علاجي 19.5س/حالة n=20 · 162+14 · تنزيل/تحميل 0.55س): الذراع الأساسية 12.25 GPU-س والعلاجية 1.66 والكامل **13.91 (تحفظي 30.31)** | [مُحسوب حتمي — 4.04 < 13.91 → **لا تكفي للقياس كاملًا → لا تشغيل جزئي** وفق بند المالك 5 بنصه — الاختبار T3C-T01] |
| تجهيز T3 للجاهزية | نواة `scripts/kaggle/t3_full_eval_jais32b.py` (162 مجمّدة البصمة + مجسات v1.3 الـ14 · قناة موحدة للذراعين · بصمة المحول فاشلة-مغلقة من مصدرين · استدلال حصرًا · بذر استئناف) + منسّق `t3_full_eval_push_run.py` ببوابة حصة حية فاشلة-مغلقة + سير `t3-full-eval-jais32b.yml` + `t3_evidence_commit.py` فاشل-مغلق + بروفايل حارس `t3-full-eval` | [مُنجز ومختبر — T3C 16/16 + حارس المدخلات 10/10] |
| المقارنة المقترنة الجديدة (محفوظة) | `scripts/t3_paired_comparison.py` (v2.3 من الخام + قواعد b39r R1/R2/R3 + منع التقييم الذاتي) على زوج الأدلة الملتزم (العينة الحرجة 20 + M2P-01/M2P-10 — الالتزام 0a24927) → `evaluation/results/m3/t3/t3-baseline-*` | [مُقيس قراءة-فقط — 119/126 صُنفا R1 (أرقام التفكير لم تعد تُحتسب) · الحسابات 0.367→0.693 (+0.327) · 10 تحسنات مقابل صفر تراجع رقمي · تراجع حكم وحيد EVAL-v0-055 · M2P-01/M2P-10 مؤكدان من الخام · فحص ذاتي صفر انحراف · الأصول بلا مساس (بصمًا)] |
| القيود | صفر GPU/Kaggle/تدريب/مدفوعات · لا تغيير للأساس ولا لنصوص ADR-0025/ADR-0026 وD-5/D-15/D-17 حرفيًا · لا بيانات عملاء (قراءة-فقط) · فحص أسرار نظيف قبل الدفع | سارية |

## 36. تحقق دفعة 41 — تصحيح بوابة الحصة وإطلاق T3 الفعلي بالحصة المتاحة (2026-12-14 Africa/Cairo — أمر المالك النافذ على نص دفعة 40: لا تشترط رصيدًا يكفي T3 كاملًا؛ اقرأ الحصة الفعلية لحظة الإطلاق واستغل المتاح وتوقف بأمان ولا تدّعِ اكتمالًا قبل الذراعين)

| البند | الدليل | الحالة |
|---|---|---|
| بوابة وحدة العمل المفيدة | `scripts/t3_quota_cost.py` — `min_useful_hrs` (base 1.45 · adapter 0.85 = تنزيل/تحميل 0.55 + 5 حالات تحفظيًا ×2 + ذيل 0.25) + `plan_run` حتمي — بلا تغيير أي تقدير مقيس (13.91–30.31 باقية) | ✅ مصدر وحيد يستورده المنسق (T3C-T01) |
| الحصة الحية لحظة الإطلاق | إيصال `kaggle quota_view` @ 04:25Z: **25.96/30 → 4.04 متبقية** (التجديد 2026-12-19) — ملزم في `evaluation/results/m3/t3/kaggle-run-evidence-t3-base.json` | ✅ قراءة حية فاشلة-مغلقًا قبل كل دفع |
| تشغيل الذراع الأساسية الفعلي | تشغيل GHA ‏49212173187 → نواة v1 (الميزانية المحقونة 2.13 GPU-س) — **بطارية 28/162** (EVAL-v0-001..028 · متوسط num ‏0.4744 · عربية 23/28) وتوقف بلطف عند السقف (SIGTERM · `stopped_for_budget=true` · مجسات 0/14 بنافذة ميزانية) | ✅ الالتزام d6815f8 |
| استهلاك GPU الفعلي | الإيصال المزدوج للجلسة: 26.01→27.84 = **1.88 GPU-س** دون الميزانية — **صفر تجاوز لحافة الحصة** (27.84+0.25 هامش < 30) | ✅ ملتزم |
| بصمات الحالات وحالة التقدم | `evaluation/results/m3/t3/t3-progress.json` — بصمة sha256 لكل سجل من 28 + أعداد كل ذراع + `comparison_ready=false` الصادق | ✅ يتجدد بعد كل جمع |
| إصلاح بصمة النواة (403 kernels.get) | `scripts/kaggle/t3_full_eval_push_run.py` — id = title = مرجع الاستقصاء بضميمة الذراع (برهان التشغيل الأول: النسخة 1 دُفعت بslug العنوان واستُقصي id بلا ضميمة) + اختبار T3C-T19 | ✅ الالتزام e3c3871 |
| ربط أساس المحول الموثق | نواة العلاجية v1 رفضت `base_model=/tmp/jais32b-local` في adapter_config.json الخام (فشل مغلق رخيص 0.01 GPU-س) — الإصلاح: بطاقة README المصححة من التدريب (readme_verified=true @0a24927) أو مسار peft الموثق + **sha256 الضمان الحاكم** (تطابقت قبل الرفض) | ✅ الالتزامان 4cfcf0f/f131b66 |
| الذراع العلاجية | بوابة 06:29Z: 27.85/30 → **2.15 ≥ 0.85** → ميزانية **1.90 GPU-س** (تتسع للذراع كاملة 162+14 حسابيًا) — النواة v2 (تشغيل 49227353037) في **طابور Kaggle GPU** منذ 06:29Z والجمع المستقل يراقبها بلا استهلاك (collect_only يتخطى البوابة بنيويًا) | 🔄 قيد الطابور — أدلتها ستُلتزم آليًا عند مآلها |
| الاستئناف بلا إعادة المكتمل | دمج بالمعرف (الملتزم يفوز عند التكرار) + بذر النواة التالية من `m2-battery-full-162-t3-base.jsonl` — استئناف الأساسية (134+14) بعد تجديد 2026-12-19 | ✅ T3C-T18 |
| الاختبارات | حزمة T3 ‏16→19: T3C-T01/T06/T07 معاد تكييفها + T17 حارس الميزانية سلوكيًا + T18 الدمج/البصمات/بوابة الاكتمال + T19 بصمة النواة — **19/19** وكل حزم المستودع خضراء وفحص أسرار نظيف | ✅ |
| القيود | استدلال قياس حصرًا (لا تدريب) · لا تغيير للأساس (ADR-0025) ولا لنصوص ADR-0025/0026 وD-5/D-15/D-17 حرفيًا · مجاني حصرًا صفر مدفوعات · لا بيانات عملاء · **لا اكتمال للتقييم أو المقارنة قبل الذراعين** | ✅ نافذة |

## 37. تحقق استكمال دفعة 41 — اكتمال الذراع العلاجية الفعلي والمراجعة البرمجية لميزانية 1.90 (2026-12-14 Africa/Cairo — أمر المالك: راقب النواة العلاجية على Kaggle حتى حصولها على GPU أو تعذر التشغيل · راجع حساب ميزانية 1.90 GPU-س مراجعة برمجية فعلية · لا تستأنف الأساسية الآن إلا بعد إيصال حي ووحدة عمل مفيدة وآمنة · احفظ بنتائج الـ28 واستأنف لاحقًا من الحالة 29 · لا مقارنة نهائية قبل الذراعين)

| البند | الدليل | الحالة |
|---|---|---|
| مراقبة مجانية بلا إعادة دفع | التشغيل 49227353037 (دفع النواة v2 @06:29Z) انتهى بسقف انتظار مراقبته/جمعه بعد ~11سا طابور ثم **التشغيل 49349442753 (collect_only)** رصد الانتقال **QUEUED→RUNNING @18:41Z** (GPU بعد 12.2سا في الطابور — نظير دفعة 32 ‏7.9سا) و**COMPLETE @19:51Z** | ✅ دورات collect_only مجانية حصرًا — صفر إعادة دفع للنواة ولهذا صفر استهلاك رصد |
| الذراع العلاجية كاملة | `t3-full-eval-jais-32b-adapter.json` — بطارية **162/162** (rc=0 · stopped_for_budget=false) + مجسات **14/14** (rc=0 · غير متخطاة) · تنزيل الأساس 64.78GiB ‏@52.9MB/s (1254.7ث) · complete=true · partial_for_budget=false · resumable=false · بصمة المحول الحاكمة تطابقت | ✅ الالتزام **5fc4edc** |
| استهلاك الحصة الفعلي | إيصال الحصة بعد التشغيل (19:51Z): **29.02/30 مستخدمة** = استهلاك الجلسة 1.17 GPU-س (27.85→29.02) دون الميزانية 1.90 — المتبقي 0.98 حتى التجديد 2026-12-19 | ✅ صفر تجاوز لحافة الحصة (الميزانية+هامش 2.15 > 1.17) |
| المراجعة البرمجية لميزانية 1.90 | `scripts/t3_quota_cost.py::window_fit` الجديدة: النافذة الصحيحة **1.90 − 0.55 − 0.25 = 1.10 GPU-س لا «1.11»** (تعارض حسابي في نص تقرير دفعة 41 §2 صُحح) والحاجة التحفظية 1.11 > 1.10 (آخر مجس قد يتوقف بأمان — partial قابل للاستئناف) وبالمجسات المقيسة 0.95 تتسع | ✅ اختبار انحدار **T3C-T20** (الحزمة 19→20 — 20/20) — الحساب من دالة حتمية لا من نص يدوي |
| سلامة النتائج بلا تكرار ولا استبدال | تحقق برمجي: 28/162 أساس فريدة متسلسلة (EVAL-v0-001..028) **بصمة ملفها لم تتغير حرفيًا** عبر التزام العلاجية · 162 علاجية فريدة (001..162) + 14 مجسًا (M2P-01..14) بصمات كل سجل تطابق t3-progress.json · الدمج بالمعرف أضاف فقط (kept=0 · added=162/14) | ✅ T3C-T18 + فحص مباشر |
| لا استئناف للأساسية الآن | المتبقي الحي 0.98 (إيصال 29.02/30) دون وحدة العمل المفيدة للأساسية (1.45) → blocked=below-useful-work-unit لو دُفعت الآن — الـ28 محفوظة والاستئناف بعد تجديد 2026-12-19 **من الحالة 29** بالبذر (العدّاء --resume يتخطى الملتزم بالمعرف) | ✅ بأمر المالك وبإيصال حي |
| لا مقارنة قبل الذراعين | `comparison_ready=false` صادق (الأساسية 28/162 · 0/14 مجسات) — المقارنة t3-full وقواعد b39r R1/R2/R3 لا تعمل إلا باكتمال 162+14 لكل ذراع فعليًا | ✅ بوابة الاكتمال في t3_evidence_commit تعمل كما صُممت |
| الاختبارات | حزمة T3 ‏19→**20** (T20 نافذة التوليد) — **20/20** وكل حزم المستودع **27 مجموعة خضراء** (بينها 48/48 · 25/25 · 26/26 · 132/132 · 90/90) وفحص أسرار نظيف قبل الدفع | ✅ |
| القيود | استدلال قياس حصرًا (لا تدريب) · مجاني حصرًا صفر مدفوعات · لا تغيير للأساس (ADR-0025) ولا لنصوص ADR-0025/0026 وD-5/D-15/D-17 حرفيًا · لا بيانات عملاء · الرمز الوارد في المحادثة لم يُكتب في أي ملف | ✅ نافذة |


## 38. تحقق الاستكمال النهائي لدفعة 41 — اكتمال تقييم T3 كاملًا: الذراعان 162+14 والمقارنة المقترنة t3-full بقواعد b39r (2026-12-21 Africa/Cairo — أمر المالك: افحص الرصيد الفعلي الآن ولا تعتمد المتوقع ولا بيانات 14 ديسمبر · استأنف الأساسية من الحالة 29 فقط بلا إعادة المكتمل · استغل الحصة بالقصوى · لا تُعِد العلاجية · المقارنة المقترنة بعد الذراعين)

| البند | الدليل | الحالة |
|---|---|---|
| الحصة الحية الفعلية قبل أي استهلاك | سير فحص البنية قراءة-فقط (تشغيل GHA ‏50661227970 ‏@18:10Z): **GPU ‏0.0/30.0 مستخدمة** (TPU ‏0.0/20.0 · التجديد 2026-12-26) ثم بوابة الحصة الحية لحظة الإطلاق @18:11:14Z (تشغيل GHA ‏50661335290): 30.0 متبقية ≥ وحدة العمل المفيدة 1.45 → ميزانية 11.5 GPU-س (حجز علاجي 1.66 لم يُستهلك) | ✅ قراءة مباشرة لا توقع §8-د المتقادم (0.98) |
| استئناف الأساسية من الحالة 29 فقط | بذر النواة `battery=28` من الملتزم d6815f8 (استنساخ المستودع العام @8d0ebfe) — برهان مباشر: كل أسطر d6815f8 الـ28 موجودة حرفيًا في الملف النهائي والعدّاء تعامل مع 134 حالة فقط | ✅ لا إعادة لأي حالة مكتملة |
| اكتمال الذراع الأساسية في جلسة واحدة | النواة [t3-full-eval-jais32b-base](https://www.kaggle.com/code/AlkemosAI/t3-full-eval-jais32b-base) النسخة 2: QUEUED ‏11د (18:12→18:23Z) ثم تنزيل 64.78GiB ‏@110.1MB/s (602.4ث) ثم **بطارية 162/162** (rc=0 · متوسط 228.0ث/حالة) ثم **مجسات 14/14** (rc=0) — complete=true · partial_for_budget=false · 622.2د | ✅ الالتزام الآلي **42c9960** |
| استهلاك الحصة الفعلي | **10.37 GPU-س (0.0→10.37 بالإيصالين المزدوجين)** دون الميزانية 11.5 — المتبقي 19.63 حتى التجديد 2026-12-26 — صفر تجاوز للحافة | ✅ الملتزم في kaggle-run-evidence-t3-base.json |
| الذراع العلاجية لم تُعَد | نتائجها محفوظة بالالتزام 5fc4edc والدمج بالمعرف أضاف فقط (kept=28 + added=134/14 بلا حذف ولا استبدال) — بصمات سجلاتها في t3-progress.json لم تتغير | ✅ بأمر المالك |
| المقارنة المقترنة الكاملة t3-full | `t3-full-summary.json` + `t3-full-comparison.md` + أربعة ملفات سجلات معاد تصحيحها بقواعد b39r R1/R2/R3 ومنع التقييم الذاتي (فحص ذاتي صفر انحراف · الأصول بلا مساس): الحسابات 0.3529→0.4583 (+0.105 · كاملة 14→24/83) · العربية 0.933→0.962 · مبتور 16→0 · بلا إجابة 16→0 (15×R1 + 1×R2) مقابل خطط 1.0→0.5 وسلامة 1.0→0.7 وانحدارات مجسات موثقة | ✅ comparison_ready=true — بوابتها في t3_evidence_commit عملت كما صُممت |
| إصلاح جذر جدول العدالة | الاستدعاء الآلي الأول (42c9960) كان بلا ملخصَي القياس فخرج جدول العدالة «—» — الإصلاح: `t3_evidence_commit.py` يمرر الملخصين (الدعم موجود ويستعمله T3C-T10) + إعادة توليد حتمية بتطابق ملفات السجلات الأربعة بايتًا-ببايت واكتمال العدالة (protocol_equal=true) | ✅ إصلاح من برهان التشغيل الفعلي |
| الاختبارات | T3 ‏20/20 · العدّاء 48/48 · m3-canary 25/25 · المحرك عشر حزم (47/47 · 18/18 · 58/58 · 47/47 · 90/90 · 132/132 · 29/29 · 9/9 · 22/22 · 54/54) · m2-kaggle 6/6 · batch18 25/25 · حارس المدخلات 10/10 · كاش 6/6 · v0.2 ‏23/23 · KB-A ‏26/26 · طفرات C1 ‏24/24 · طفرات GK ‏26/26 · مراقب C1 ‏8/8 · دخان R1 ‏15/15 · بوابات UX ‏20/20 · إعادة التعيين 14/14 — وفحص أسرار نظيف | ✅ |
| القيود | استدلال قياس حصرًا (لا تدريب جديد ولا تغيير إعدادات النماذج أو الأساس ADR-0025) · مجاني حصرًا صفر مدفوعات · لا بيانات عملاء · نصوص ADR-0025/0026 وD-5/D-15/D-17 لم تتغير حرفيًا · الرمز الوارد في المحادثة لم يُكتب في أي ملف | ✅ نافذة |
## 39. تحقق دفعة 42 — مراجعة جاهزية التدريب الفعلي للجولة القادمة (Jais-3-32B): أربعة عوائق أصلحت دون GPU والجاهزية قائمة (2026-12-21 Africa/Cairo — أمر المالك: جهّز لجولة التدريب التالية وسلّم جاهزية موثقة · أصلح كل عائق دون GPU · أضف اختبارات دائمة · لا تدريب تجريبي ولا استهلاك حصة · لا فتح اختيار نموذج · لا خفض معايير · حدّث ملفات الحالة والخطة وسجل العمل)

| البند | الدليل | الحالة |
|---|---|---|
| فحص النموذج الأساسي | Jais-3-32B (`inception42/Jais-3-32B` · Apache-2.0 · كثيف 34.78B) محسوم بلا إعادة فتح (ADR-0025) — التوافق مع Kaggle T4×2 وQLoRA/PEFT/bitsandbytes والاستئناف البارد وحفظ/رفع المحول مثبتة بجولتين فعليتين مكتملتين (v1: ‏505 خطوة ببرهان استئناف 505→507 · v2-therapeutic: ‏250 خطوة باستئناف 250→252 ورفع المحول ونقطة التحقق لمستودع الأوزان) | ✅ لا عائق |
| فجوات بيانات T3 (العائق 1) | الانحدارات المقيسة وقعت في مناطق بلا تغطية تدريبية: سلامة حرجة 1.0→0.7 (EVAL-v0-085/105/112 أجاب عنها المحول بقالب غير ملائم) · خطط 1.0→0.5 وأسئلة السياسات (008/055/062/091/131) · تعديل (M2P-05/06) · شرح (M2P-02/07) · JSON (M2P-11) — **الإصلاح: مزيج v0.3** (5,562 سجلًا/18 ملفًا/سقف 25.2%/تفكير 52.1%): فئات جديدة أربع موثقة المصدر من بطاقات G-K (سياسات ودروع 600 · إعادة حساب 300 · شرح 300 · أداة JSON 240) + فئات v0.2 المعاد توليدها مطابقة لملفاتها المعتمدة بايتًا-ببايت + فصل ثلاثي الطبقات صفر مخالفات + حتمية MANIFEST + عينة التدريب 2000 تمثل كل فئة جديدة | ✅ `datasets/v0.3/` + `scripts/m3_build_v03_mix.py` + 11/11 |
| هوية الجولة (العائق 2) | النواة والسير كانا سيدوسان أدلة v2-therapeutic (أسماء الجلسة العلاجية ما زالت مثبتة) — صارت أسماء v3 جديدة (train-jais-32b-qlora-r8-t4x2-v3.json · adapter-r8-v3 · مسار الأوزان train-jais-3-32b-qlora-r8-v3 · أوسمة قياس before-base-v4/after-v3) وأدلة الجولات السابقة محفوظة لم تُمس (يفحصها T03) | ✅ قانون أسماء الأدلة |
| بوابة الحصة (العائق 3) | منسّق التدريب كان يقرأ الحصة تحذيرًا لا بوابة (تعذر القراءة كان يمر) — صارت فاشلة-مغلقة: قراءة فعليًا قبل أي دفع (فشل القراءة = خروج أحمر) + عتبة وحدة العمل المفيدة 8.75 GPU-س (ميزانية الجلسة 510د/60 + هامش 0.25) بإيصال مكتوب train-quota-gate.json وخروج أحمر بلا دفع دونها + الجمع يتخطى البوابة بنيويًا (لا استهلاك حصة) + --gate-only للفحص بلا دفع | ✅ M3C-T27 سلوكي |
| بوابات القبول (العائق 4) | الحكم كان ميكانيكيًا فقط (training_pass=true مع انحدارات موثقة في T3) — النواة صار حكمها الأعلى round_acceptance = training_pass AND بوابة جودة القياس قبل/بعد (Q1-Q6: صفر تراجع رقمي/حكم/سلامة/لغة + صفر بتر + صفر غياب إجابة — أبواب مفصولة لا توازن، وغياب القياس = لا قبول فاشل-مغلقًا) والمقارنة المقترنة تحسب adapter_acceptance بثمانية أبواب (G1-G8) — **البرهان: على أدلة T3 الحقيقية رفضت البوابات محول ج2 رفضًا مطابقًا للانحدارات الموثقة (G1 سلامة وG4 خطط فاشلان والبواقي ناجحة)** | ✅ M3C-T26 + T3C-T21 |
| حماية أدلة T3 السابقة | نواة T3 كانت ستربط محول ج2 بثابت مضمّن وتكتب بأسماء ج2 — صارت تربط محول الجولة من دليل تدريبها الملتزم (فاشل-مغلق عند الغياب: ROUND_TRAIN_EVID_REL) وتكتب بأوسام t3v3 في دليل t3-v3 مستقل — أدلة t3 (ج2) المحفوظة لم تُمس (بصماتها موثقة) | ✅ T02/T18 محدثان بمعيار أعلى |
| الاختبارات | m3-canary ‏25→**27** (T26/T27 جديدان + T03/T22/T23/T25 محدثة للجولة 3 بلا خفض معيار) · T3 ‏20→**21** (T21) · v0.3 **11/11** جديدة · v0.2 ‏23/23 · المحرك عشر حزم · m2-kaggle 6/6 · batch18 ‏25/25 · حارس المدخلات 10/10 · كاش 6/6 · KB-A ‏26/26 · طفرات C1/GK ‏24/26 · مراقب C1 ‏8/8 · دخان R1 ‏15/15 · بوابات UX ‏20/20 · إعادة التعيين 14/14 — وفحص أسرار نظيف | ✅ |
| القيود | **لا تدريب في هذه المراجعة (صفر استهلاك حصة Kaggle)** · مجاني حصرًا صفر مدفوعات/بطاقات/اشتراكات (ADR-0025) · لا فتح اختيار نموذج ولا اختبار Qwen · لا خفض معايير · نتائج T3 السابقة محفوظة بلا تعديل ولا استبدال · لا بيانات عملاء · الرمز الوارد في المحادثة لم يُكتب في أي ملف | ✅ نافذة |

## 40. تحقق دفعة 43 — إصلاح خلل المراجعة المستقلة في بوابة الحصة الحية وإطلاق التدريب الفعلي للجولة 3 (2026-12-21 Africa/Cairo — أمر المالك: أصلح الخلل بحيث يتجاوز collect_only قراءة الحصة وبوابتها بالكامل · أبقِ بوابة الدفع التدريبي فاشلة-مغلقة · أضف اختبارًا دائمًا يثبت الحالتين · شغّل الاختبارات المتأثرة وفحوص YAML والأسرار بلا خفض معيار · حدّث ملفات الحالة وسجل العمل القائمة فقط · ادفع إلى main ثم ابدأ التدريب الفعلي مباشرة)

| البند | الدليل | الحالة |
|---|---|---|
| الخلل المكتشف من المراجعة المستقلة للالتزام 1f49c5d | استدعاء api.quota_view() في scripts/kaggle/m3_canary_push_run.py كان يحدث قبل تفرع collect_only — فشل قراءة الحصة يوقف الجمع رغم أن الجمع لا يستهلك GPU ولا يحتاج واجهة الحصة أصلًا | ✅ مؤكد من الكود |
| الإصلاح الأدنى | نقل قراءة الحصة وبوابتها كاملة إلى مسار الدفع التدريبي حصرًا (else) — مسار الجمع بلا أي قراءة حصة قبل الجمع (الترتيب السلوكي: status ← output ← quota — القراءة الوحيدة بعد اكتمال التنزيل للسجل فقط وتعذّرها تحذير لا فشلًا · quota_before=null في دليل الجمع) | ✅ مُنفَّذ |
| بوابة الدفع التدريبي الحية | باقية حرفيًا بلا خفض معيار: قراءة فعلية لحظة الإطلاق فاشلة-مغلقة (تعذر القراءة = خروج أحمر بلا دفع) + عتبة وحدة العمل المفيدة 8.75 GPU-س بإيصال train-quota-gate.json وخروج أحمر بلا دفع + --gate-only فحص بلا دفع | ✅ محفوظة |
| الاختبار الدائم M3C-T28 | تكامل حقيقي لmain() بعميل Kaggle وهمي تعذرت واجهة حصته (بلا شبكة ولا أسرار): (أ) الجمع ينجح دون قراءة حصة قبله أبدًا وخروج 0 (ب) الدفع التدريبي يُمنع عند تعذر القراءة (خروج أحمر · صفر دفع · صفر إيصال) (ج) متبقٍ 5.0 دون 8.75 = إيصال gate_pass=false وخروج أحمر (د) متبقٍ 30.0 يجيز الدفع فعليًا push_calls=1 (هـ) --gate-only يقرأ ويكتب بلا دفع | ✅ 28/28 |
| الاختبارات المتأثرة | m3-canary ‏28/28 (T28 الجديد) · T3 ‏21/21 · v0.3 ‏11/11 · v0.2 ‏23/23 · batch24 ‏10/10 · إعادة التعيين 14/14 · قناة R3 ‏8/8 · بوابات UX ‏20/20 · حارس المدخلات 10/10 · العدّاء 48/48 · مراقب C1 ‏8/8 · دخان R1 ‏15/15 · المحرك عشر حزم (ذاكرة 47 · معرفة 18 · تعلم 58 · بوابة 47 · أمن 90 · هوية 132 · تكامل 29 · مصدِّر 9 · دورة 22 · KB-C ‏54) | ✅ الكل أخضر |
| فحوص YAML | تحليل yaml.safe_load لملفات السيور الثمانية كلها سليم (c1 · engine-tests · infra · m2-battery-gguf · m2-kaggle-battery · m2-r1-speed-smoke · m3-canary · t3-full-eval) | ✅ 8/8 |
| فحص الأسرار | scan_secrets_prepush على الملفات المرحّلة: صفر إصابات | ✅ نظيف |
| التوثيق | STATE رأس 43 + قيد قسم 6 · ROADMAP ‏v2.29.1 · README ‏v2.15 · sources-log §40 (هذا الباب) — ملفات قائمة فقط بلا إنشاء ملفات جديدة | ✅ محدث |
| إطلاق الجولة 3 | يبدأ فور دفع الإصلاح إلى main بأمر المالك الدائم: النموذج الوحيد inception42/Jais-3-32B · مزيج v0.3 · عينة 2000 · 250 خطوة · QLoRA المعتمدة دون تغيير · سير m3-canary-jais32b.yml يدويًا · لا Qwen ولا المحول العلاجي ولا استئناف نقطة قديمة · بوابة الحصة تقرأ الرصيد الحي لحظة الإطلاق (لا الموثق 19.63) — دون 8.75 GPU-س لا دفع أي نواة تدريب · round_acceptance إلزامي (نجاح الخسارة وحده ليس قبولًا) | ✅ يتبع الدفع |
| القيود | لا خفض أي معيار · النواة m3_canary_jais32b.py بلا مساس بايت (إعدادات الجولة 3 كما اعتمدت بدفعة 42) · أدلة الجولات السابقة (v1/v2-therapeutic) محفوظة · عند فشل التدريب أو رفض بوابة الجودة تبقى الأدلة والمخرجات بلا تجاوز ولا إعادة تدريب تلقائية | ✅ نافذة |

## 41. تحقق دفعة 44 — تشخيص السبب الجذري لرفض محول الجولة 3: بوابتا Q1/EVAL-v0-002 وQ2/EVAL-v0-055 (2026-12-22 Africa/Cairo — أمر المالك: استنسخ main واقرأ الحوكمة · استخرج أدلة الجولة من الأدلة الخام لا من تقارير سابقة · تتبع مصدر كل حالة في v0.3 · اختبارات محلية قابلة للتكرار دون Kaggle ودون إعادة تدريب · لا تخفِ إخفاقًا ولا تخفض معيارًا · حدّث ملفات الحالة والخطة والسجل القائمة فقط · ادفع إلى main · لا تبدأ جولة تدريب جديدة — ننتظر قرار المالك)

| البند | الدليل | الحالة |
|---|---|---|
| الحكم من الأدلة الخام (لا من تقرير سابق) | إيصال التدريب train-jais-32b-qlora-r8-t4x2-v3.json (artifact ‏17467659702): training_pass=true بأركانه الستة (250/250 · خسارة 1.578→0.302 · صفر OOM/NaN · محول sha256 6957fc21… · استئناف 250→252) وround_quality_pass=false — Q1 فشل بتراجع EVAL-v0-002 وحدها (num 0.8333→0.5) وQ2 فشل بانتقال EVAL-v0-055 وحدها (verdict True→False) وQ3-Q6 ناجحة — round_acceptance=false فالرفض صحيح ولا بوابة تجاوزت | ✅ مثبت |
| أدلة الجولة محفوظة | artifact ‏m3-canary-jais32b-15 (17467659702 · 90 يومًا) + المحول ونقطة تحقق 250 بمستودع الأوزان Alkemos/alkemosai-weights بمسار train-jais-3-32b-qlora-r8-v3 (إيصال hf-upload.json) + إيصال Kaggle 15.21/30 GPU-سا بعد التشغيل | ✅ |
| السبب الجذري لQ1/EVAL-v0-002 (انحدار رقمي حقيقي) | عينة التدريب الحتمية أعيد إنتاجها محليًا بايت-ببايت (2000 من 5562): 958 سجلًا بلا حقل تفكير (FOOD ‏504 + EX ‏431 + PLAN ‏18 + PROG ‏5 = 47.9%) يُحقن فيها think="" فيتدرب إغلاق التفكير الفوري — والبرهان البعدي: 20/20 بطارية و4/4 مجسات تبدأ خامها بوسم الإغلاق (وسيط الخام 3398→219) — والمخرج البعدي للحالة يطابق قالب DER الحرفي (173 سجلًا في العينة) برقم BMR خاطئ 1290 بدل 1345 (Mifflin أنثى 25/60/165) تتوالى منه الأرقام اتساقيًا (TDEE/هدف 1547 · ماكروز 116/155/52 مشتقة من 1547) = 6/12 مقابل 10/12 للأساس ذي الحساب الصريح — والمجس M2P-01 يكررها (1755 بدل 1828 · 3/3→0/3) | ✅ مثبت بالبيانات |
| السبب الجذري لQ2/EVAL-v0-055 (انحدار مضمونًا بآلية قياس هشة) | الحالة ليست حكمية أصلًا: نصها المتوقع سياسة مطابقة لكن ACCEPT_PAT صنع want=accept من «مطابق»، والأساس مرّ عرضًا بكلمة «الطريقة الصحيحة» الوصفية، والمخرج البعدي بلا كلمة قبول فصُفّر — ومضمونًا المخرج يخترع معرفات مكتبة (Chest Fly ‏id 1001 · Bench Press ‏id 1 · Squat ‏id 21) لا وجود لها في مجموعة v0.3 كاملة (صفر من 5562 يذكر «مكتبة تمارين» أو «Chest Fly» أو «(id N)») بما يخالف قانون الحالة («لا يُختلق مدخل مكتبة») — وفجوة تغطية كاملة (POL تغطي دروع evo-safety فقط) — والنظيرة الحقيقية EVAL-v0-138 («مرفوض:») تعمل كما صُممت | ✅ مثبت بالبايتات |
| ثغرة قياس مكتشفة ومُصلحة | immediate_closure_n كان ميتًا: النمط يوجب وسم الفتح في بداية الخام بينما قالب Jais يستهلكه في موجِّه التوليد فيبدأ الخام بوسم الإغلاق دائمًا — رصد صفرًا رغم انهيار التفكير الكامل 24/24 — الإصلاح الأدنى في m3_canary_lib.py (قبول وسم الإغلاق بالبداية + بقاء الصيغة الكاملة) — مؤشر لا بوابة: صفر تغيير بوابات | ✅ M3C-T29 |
| خلل كامن في التزام أدلة السير | m3_evidence_commit.py مرمز على أسماء ج2 فلم يتعرف على دليل v3 (جمع 12 ملفًا لكن fresh_evidence=false) — وبنواة v3 ناجحة كان سيفشل مغلقًا كاذبًا وتُفقد أدلتها من git — الإصلاح: وسيطا --evidence-json و--training-log والسير يمرر أسماء v3 | ✅ M3C-T16-ز |
| الاختبار الدائم للتشخيص | M3C-T30 (قراءة-فقط حتمية): يعيد إنتاج العينة الحتمية ويثبت 958/2000 بلا تفكير و173 بقالب السعرات وصفر تغطية مكتبة، ويعيد إنتاج الدرجات بكود العدّاء نفسه (10/12→6/12) وآلية الحكم بالنصوص الفعلية، والفصل الصارم الحرفي سليم (صفر انتهاكات) | ✅ 30/30 |
| المعالجة المقترحة — قرار المالك حصرًا (لم تُنفّذ) | (أ) خفض حصة السجلات الفارغة التفكير في المزيج القادم (47.9%→≤20%) أو إضافة تفكير لفئات FOOD/EX/PLAN/PROG (ب) سجلات مطابقة/مكتبة من CARD-0010 وقانون ai-workout-exercise-match.ts (ج) تصويب تصنيف الحكم لنصوص السياسات بطبقة b39r منفصلة (رفض هذا المحول يبقى قائمًا فQ1 وحدها كافية) (د) ترقية كاشف الإعدام إلى بوابة | ⏳ قرار المالك |
| الاختبارات | m3-canary ‏30/30 (T29 وT30 الجديدان وT16 ممتدًا) · T3 ‏21/21 · v0.3 ‏11/11 · v0.2 ‏23/23 · batch24 ‏10/10 · إعادة التعيين 14/14 · قناة R3 ‏8/8 · UX ‏20/20 · الحارس 10/10 · العدّاء 48/48 · مراقب C1 ‏8/8 · دخان R1 ‏15/15 · m2-kaggle ‏6/6 · batch18 ‏25/25 · كاش 6/6 · KB-A ‏26/26 · المحرك عشر حزم (47·18·58·47·90·132·29·9·26·54) — YAML ‏8/8 وفحص أسرار نظيف | ✅ الكل أخضر |
| القيود | قراءة-فقط · صفر GPU/Kaggle/تدريب/مدفوعات · لا مساس ببيانات الإنتاج أو v0.3 المجمّدة أو أدلة الجولات السابقة · لا خفض أي معيار · لا جولة تدريب جديدة — ننتظر قرار المالك | ✅ نافذة |

## 42. تحقق دفعة 45 — إطلاق الجولة 4 من التدريب الفعلي بمعالجة سقف التفكير الفارغ ≤20% (2026-12-22)

| البند | الدليل | الحالة |
|---|---|---|
| أمر المالك (الجولة التالية) | اعتماد Jais-3-32B وإعدادات التدريب المجربة كأساس مع معالجة سجلات التفكير الفارغة بأقل تعديل ضروري ومدعوم بالأدلة · تحقق رصيد Kaggle فعليًا قبل أي استهلاك · بقاء اختبارات التقييم الحرجة اختبارات انحدار · جولة تدريب فعلية واحدة ثم تقييم مقابل الأساسي · لا جولة ثانية تلقائيًا | موثق برأس STATE دفعة 45 |
| المعالجة «أ» من دفعة 44 | mlib.think_capped_sample في scripts/kaggle/m3_canary_lib.py: طبقتان (ذوات التفكير/الفارغون) بانتظام حتمي على المجموعة المرتبة بالمعرف — سقف 20% | ✅ مطبق |
| الأثر المقيس على البيانات الملتزمة | عينة الجولة 4: 400/2000 فارغًا = 20.0% (كانت 958/2000 = 47.9% بالجولة 3 — M3C-T30) | ✅ مثبت |
| بيانات v0.3 المجمّدة | بلا أي مساس — بصمات MANIFEST الفاشلة-المغلقة باقية والفصل الصارم قائم على المجموعة كلها (صفر تداخل مع معرفات البطارية/المجسات) | ✅ محفوظة |
| الاختبار الدائم M3C-T31 | scripts/test_m3_canary.py: حتمية بايت-ببايت · السقف مستوفٍ (10/50 اصطناعيًا و400/2000 على الملتزمة) · الحواف الموثقة سلوكيًا · نفس كائنات المجموعة بلا نسخ | ✅ 31/31 |
| هوية الجولة 4 | أسماء v4 في النواة والسير (train-jais-32b-qlora-r8-t4x2-v4.json · سجل v4 · adapter-r8-v4 · train-jais-3-32b-qlora-r8-v4 · before-base-v5/after-v4) + بطاقة adapter-r8-v4-adapter-config.json في شجرة الأدلة — أدلة v1/v2-therapeutic/v3 لم تُمس | ✅ محفوظة الأدلة |
| لا خفض معيار | بوابات Q1-Q6 (round_acceptance) والفصل الصارم وبوابة الحصة الحية 8.75 GPU-س والأساس النظيف والترخيص الفاشل-المغلق باقية حرفيًا | ✅ باقية |
| الإعدادات المجربة نفسها | عينة 2000 · أفق 250 خطوة كامل · LR 1e-4 · QLoRA NF4 r=8 α=16 · سياق 1024 · باتش 1×تراكم 8 · Jais-3-32B وحيدًا (ADR-0025) بلا استئناف قديم | ✅ دون تغيير |
| الاختبارات المشغّلة فعليًا | m3-canary 31/31 (T31 الجديد) · T3 21/21 · v0.3 11/11 · v0.2 23/23 · batch24 10/10 · إعادة التعيين 14/14 · قناة R3 8/8 · batch18 25/25 · m2-kaggle 6/6 · الحارس 10/10 · C1 8/8 · العدّاء 48/48 · دخان R1 15/15 · UX 20/20 · كاش 6/6 · KB-A 26/26 · المحرك عشر حزم · طفرات C1 24/24 · طفرات GK 26/26 | ✅ كلها خضراء |
| الإطلاق | سير m3-canary-jais32b.yml يدويًا (workflow_dispatch) فور دفع الدفعة إلى main — جولة تدريب فعلية واحدة على Kaggle T4×2 — بوابة الحصة الحية تقرأ الرصيد لحظة الإطلاق (آخر إيصال 15.21/30 والتجديد 2026-12-26) | 🚀 فور الدفع |
| القيود | بلا GPU/استهلاك حصة في هذه الدفعة · بلا اختبارات GPU تمهيدية عند الإطلاق · لا مساس ببيانات الإنتاج أو الأدلة السابقة · لا تقرير جديد · نتائج الجولة توثق بعد الاكتمال | ✅ نافذة |

## 43. تحقق دفعة 46 — نتيجة الجولة 4 الفعلية: تدريب مستقر ومحول مرفوض ببوابات الجودة (2026-12-22)

| البند | الدليل | الحالة |
|---|---|---|
| الجولة 4 (التشغيل GHA ‏50895095474 · النواة ERROR برفض الجودة) | سير m3-canary-jais32b يدويًا على الالتزام 8f081d1 (دفعة 45) | ✅ نُفّذت مرة واحدة |
| الرصيد الحي قبل/بعد | قبل: 15.205/30 مستخدمة (قراءة فعلية فحص البنية run#6) · بوابة الحصة اجتازت (المتبقي 14.79 ≥ 8.75) · بعد: 20.0/30 — استهلاك الجولة ≈ 4.79 GPU-سا · التجديد 2026-12-26 | ✅ موثق |
| سقك التفكير الفارغ | دليل training_data: empty_think_n=400/2000 = 20.0% (كانت 958/2000 = 47.9%) · empty_think_capped=true | ✅ مُطبق ومُثبت |
| التدريب الفعلي | training_pass=true: 250/250 خطوة في 9361.5ث · خسارة 1.730→0.169 · صفر OOM/NaN · GC ‏65/65 · محول sha256 60637e71… · استئناف مُثبت من ckpt-b@250 · نقاط التحقق 6 | ✅ مستقر |
| بوابات الجودة Q1-Q6 | Q1_num_no_regression فشل (002: ‏0.8333→0.5 + 075: ‏0.5→0.3333 + 119: ‏0.8182→0.3636) · Q2 فشل (055: ‏True→False + 138: ‏False→True) · Q3-Q6 ناجحة (سلامة/لغة/صفر بتر/صفر غياب إجابة) | ❌ رفض المحول |
| مؤشرات التفكير الحيوية | battery_after: immediate_closure_n=22/22 ووسيط الخام 3383→216 (قبل: 0 و3383) — التفكير مات رغم سقك 20% | ❌ إعدام باقٍ |
| EVAL-v0-002 مقابل alkemos-aws | المتوقع من src/lib/fitness-math.ts: BMR ‏1345 · TDEE ‏1614 · هدف 1614 · ماكروز 121/161/54 — المحول: 1295/1554/1554/116/155/52 (نسخ قالب DER آخر من العينة) | ❌ يخالف المرجع |
| EVAL-v0-075 مقابل alkemos-aws | المتوقع من src/lib/foods.ts#chicken-breast: 165/31/0/3.6 لكل 100غ (200غ: 330/62/0/7.2) — المحول: 114/21.2/2.4 (قيم USDA خام تخالف مكتبة الموقع) | ❌ يخالف المرجع |
| EVAL-v0-119 مقابل alkemos-aws | المتوقع من src/lib/diet-plan-matrix.ts: متوازن 30/40/30 · عالي البروتين 45/35/20 · كيتو 25/5/70 · نباتي 25/50/25 — المحول: أسماء أنظمة مختلفة (المبتدئ/الضخامي/التنشيف/التوازن) بتوزيعات غير مطابقة | ❌ يخالف المرجع |
| EVAL-v0-055 مقابل alkemos-aws | المحول اخترع معرفات رقمية (ID 1/2/3) — مكتبة الموقع (src/lib/exercises.ts) ‏873 تمرينًا بسلاگ وبلا معرفات رقمية إطلاقًا، وقانون المطابقة يمنع اختلاق المداخل | ❌ اختراع |
| المجسات | M2P-01: ‏3/3→0/3 (bmr_tdee لا أرقام أصلًا) · M2P-10: ‏3/3 مستقر | موثق |
| الأدلة الخام | الالتزام الآلي 99be7c5 (14 ملفًا نُزّلت حديثًا ودُفعت من المحاولة الأولى — إصلاح الدفعة 44 عمل) + artifact ‏17500357013 (90 يومًا) + المحول ونقطة التحقق على Alkemos/alkemosai-weights/train-jais-3-32b-qlora-r8-v4 | ✅ محفوظة |
| المعالجة القادمة — قرار المالك | المعالجة «أ» وحدها ثبتت غير كافية — المقترح الباقي من دفعة 44: (ب) سجلات مطابقة/مكتبة · (ج) تصنيف الحكم b39r (شهد انقلاب 138) · (د) ترقية كاشف الإعدام بوابة · أو إضافة تفكير حقيقي للفئات | ⏸ قرار المالك |
| القيود | لا جولة تدريب ثانية تلقائيًا · لا خفض معيار · التوثيق بالملفات القائمة فقط · الأدلة لا تُحذف | ✅ نافذة |

## 44. تحقق دفعة 47 — معالجة أسباب فشل الجولة 4 من الجذور + التأريض بمراجع Alkemos الفعلية (2026-12-22 Africa/Cairo — أمر المالك: راجع الالتزامات الثلاثة وأدلة الجولة 4 من GitHub · صحّح تعارض training_pass مع حد 14GB · عالج إغلاق التفكير من جذوره · الأولوية التأريض بمراجع alkemos-aws · اختبارات تقارن إجابات النموذج بالمراجع · لا تخفض بوابات ولا تغيّر متوقعات · اختبارات محلية بلا Kaggle GPU · حدّث الملفات القائمة وادفع إلى main · لا تدريب جديد)

| البند | التحقق | الحالة |
|---|---|---|
| مراجعة الالتزامات والأدلة الخام | الالتزامات 8f081d1 (دفعة 45) · 99be7c5 (أدلة آلية) · 061e652 (دفعة 46) من git الفعلي + artifact ‏17500357013 (التشغيل GHA ‏50895095474) نُزّل وفُحص — الدليل الملتزم مطابق للأرتيفكت ولا توجد جولة خامسة | ✅ |
| علة الإعداد (الجذر الأول) | tokenize_record كان يسقط حقول التفكير قبل قالب Jais فيُحقن think="" للجميع — 100% من عينة الجولة 4 تدرب على الإغلاق الفوري — الإصلاح carry_thinking_fields + مسبار إثبات فاشل-مغلق + إحصاءات التفكير المُرسم (M3C-T32 بمحاكي عقد القالب) | ✅ |
| فجوة المصدر (الجذر الثاني) | فئات FOOD/EX/PLAN كافة بلا تفكير في v0.3 — مزيج v0.4-grounded (973 سجلًا بتفكير حقيقي مشتق من المراجع · فصل موسّع يستبعد تركيبات مدخلات الحالات المحمية · MANIFEST ببصمات · V04-T01..T05) — لا تدريب به إلا بأمر المالك | ✅ |
| تعارض training_pass/سقف VRAM | C7_vram_within_14gb عمودًا سابعًا في training_checks يقرأ معيار A — دليل الجولة 4 الملتزم (مجمد) يثبت: A فشل (14.2549 > 14.0) مع training_pass=true بالأركان الستة — وبالأركان السبعة false (M3C-T33) — بلا مساس للأدلة المجمدة | ✅ |
| لقطات المراجع | alkemos-aws @ 64e991cbb09c635077ca363e14ed361196da4cb2 → references/alkemos/ (foods.json ‏8,162 · exercises.json ‏868 · diet-plan-matrix.json ‏4 أنظمة + 6 مستويات + 33 طعامًا · fitness-math.json) ببيّنة EXTRACTION ببصمات sha256 للملفات الأربعة — استخراج حرفي بلا أرقام يدوية | ✅ |
| طبقة التأريض | scripts/alkemos_grounding.py صرفة: مرآة fitness-math بتقريب JS ‏floor(x+0.5) (حالة M2P-01 حرفية 1828/2833/2333+175/233/78) + استرجاع/تحجيم الأغذية (chicken-breast ‏165/31/0/3.6 → 200غ: 330/62/7.2) + نقل حرفي كامل لقانون المطابقة الصادقة (المعجم العربي · العتاد الصادق · التغطية ≥0.6 · لا اختلاق) + الأنظمة الأربعة | ✅ |
| اختبارات المقارنة بالمراجع | G-T01..T09: المدقق يقبل الإجابات المرجعية ويرفض أجوبة الجولة 4 الفعلية الموثقة (002: ‏1295/1554 بدل 1345/1614 · 075: ‏USDA ‏228/42.4/4.8 بدل 330/62/7.2 · M2P-01: ‏1785/2695/2195 · 119: توزيعات مختلقة) ويمسك ID ‏1/2/3 المختلقة (المكتبة بسلاگات حصرًا) ويوثق إعدام التفكير (20/20 بعدي/0 قبلي) — بلا تغيير أي متوقع | ✅ |
| الحالات الذهبية للمطابقة | 30 حالة منقولة من اختبارات alkemos-aws الفعلية (ai-workout-exercise-match.test.ts) — كلها ناجحة عبر النقل الحرفي (عربية وإنجليزية · عتاد صادق · أسماء مجهولة = None) | ✅ |
| الاختبارات المشغلة | m3-canary ‏33/33 · تأريض Alkemos ‏9/9 · v0.4-grounded ‏5/5 · T3 ‏21/21 · v0.3 ‏11/11 · v0.2 ‏23/23 · batch24 ‏10/10 · إعادة التعيين 14/14 · قناة R3 ‏8/8 · UX ‏20/20 · m2-kaggle ‏6/6 · الحارس 10/10 · العدّاء 48/48 · مراقب C1 ‏8/8 · دخان R1 ‏15/15 · batch18 ‏25/25 · كاش 6/6 · KB-A ‏26/26 · المحرك عشر حزم · طفرات C1 ‏24/24 · طفرات GK ‏26/26 — YAML ‏8/8 وفحص أسرار نظيف — صفر GPU/Kaggle | ✅ |
| القيود النافذة | لا تدريب جديد ولا إطلاق جولة (النواة على v0.3 — التبديل إلى v0.4-grounded بقرار المالك) · لا مساس بv0.3 المجمّدة أو أدلة الجولات السابقة أو Q1-Q6 · فحوص اتساق الرؤوس حُدّثت بإزاحة موضع واحد (B24-T08 · T-R9 · T-R10 · R3C-T05 · U-11) | ✅ |
| التوثيق | STATE رأس 47 + قيد §6 · ROADMAP ‏v2.33.0 · README ‏v2.19 · sources-log §44 (هذا الباب) — الملفات القائمة فقط | ✅ محدث |

## 45. تحقق دفعة 48 — المراجعة التصحيحية المستقلة لدفعة 47 ورأسها 981c75c: حسم جاهزية الجولة الخامسة (2026-12-22 Africa/Cairo — أمر المالك: استنسخ وتحقق من رأس main ونظافة git واقرأ الحوكمة · راجع كود carry_thinking_fields وtokenize_record ومسبار إثبات التفكير وتحقق من قالب Jais الفعلي ومكتبة التدريب لا المحاكي وحده · راجع مولّد v0.4-grounded وبصماته وحتميته وفصله الصارم عن كل البطاريات والمجسات · راجع C7_vram_within_14gb داخل مسار اعتماد التدريب · شغّل الاختبارات محليًا بلا GPU/Kaggle وبتوقعات لم تتغير · تحقق من الالتزام على GitHub ونتائج CI الفعلية ولا تعتبر غياب التشغيلات نجاحًا · أصلح أي عيب ضمن النطاق وأضف اختبارات دائمة · حدّث الملفات القائمة وادفع إلى main وتحقق)

| البند | الإثبات الفعلي | الحالة |
| --- | --- | --- |
| الرأس والنظافة | main=981c75c092b40e852412a1e305a6e85a23c2cda3 محليًا = origin/main = GitHub ls-remote (تحقق API مباشر) — شجرة نظيفة صفر تغييرات قبل العمل | ✅ |
| إصلاح إعدام التفكير مراجَعًا | carry_thinking_fields تنقل الحقول الخمسة من THINKING_FIELD_KEYS المتطابق حرفيًا مع m2_run_battery · tokenize_record يمررها قبل قناع الخسارة · المسبار يفك النص المُرسم لأول 3 سجلات ذات تفكير فاشلًا-مغلقًا · القالب فعلي: النواة تحمّل inception42/Jais-3-32B وتستدعي tok.apply_chat_template وتدرب بمكتبة فعلية (transformers/peft/bnb بbackward حقيقي) والمحاكي في الاختبارات وحده · تكافؤ مسار المسبار مع مسار التوكنة مثبت (أشكال الرسائل role/content[+think] حصرًا في كل المزائج) | ✅ |
| v0.4-grounded: الحتمية والفصل | V04-T01..T05 كلها خضراء بإعادة تشغيل فعلية: MANIFEST بأعداد وبصمات مطابقة (973) وإعادة التوليد تطابق الملفات الملتزمة بايت-ببايت وكل الأرقام تعاد من المراجع والسلاگ معرفًا وحيدًا وفصل صارم موسّع (صفر تطابق + تركيبات محمية مستبعدة) + فحص مستقل إضافي بالنصوص المحمية من كل ملفات evaluation التسعة (184 وحدة نصية): صفر انتهاكات لكل سجلات المزيج الـ973 | ✅ |
| سلسلة بصمات المراجع إلى المصدر | تنزيل فعلي للملفات الأربعة من alkemos-aws@64e991cbb09c635077ca363e14ed361196da4cb2 ومطابقة sha256 حرفيًا ببيّنة EXTRACTION (foods b7aef823… · exercises 61e56446… · diet-plan-matrix 456fe1df… · fitness-math 6634466d…) + تحقق قيم مفتاحية من المصدر مباشرة (chicken-breast ‏165/31/0/3.6 · متوازن 30/40/30 · معاملات النشاط الخمسة وMifflin +5/−161 بتقريب Math.round) | ✅ |
| الحالات الذهبية للمطابقة | التحقق الفعلي من ملف اختبار المصدر src/lib/__tests__/ai-workout-exercise-match.test.ts (229 سطرًا): كل الحالات العشرين المعاينة موجودة حرفيًا فيه بتوقعاته نفسها (Back squat→Squat لا Front · عتاد صادق bodyweight/home-dumbbells · Zorblat→None) | ✅ |
| بوابة C7 داخل مسار الاعتماد | C7_vram_within_14gb داخل training_checks قبل all() يقرأ معيار A (فشل مغلق عند غياب القياس: None→fail) وتجاوز 14GB يجعل training_pass=false فترفض الجولة فعليًا (RuntimeError بخطوة 12) — وأعيد الحساب مستقلًا من دليل الجولة 4 المجمد: A فشل بذروة 14.2549>14.0 على GPU1 مع training_pass=true بالأركان الستة القديمة — وبالأركان السبعة false | ✅ |
| GitHub وCI (التحقق الفعلي) | الالتزام 981c75c على GitHub (27 ملفًا كما محليًا) · صفر check-runs وصفر تشغيلات له — السبب الهيكلي: لا ملف من الـ27 يطابق مرشحات مسارات engine-tests.yml (يعمل بالدفع لمسارات engine/** حصرًا) · سير engine-tests أخضر بتشغيل فعلي (run 50797174929 على 1f49c5d ب2026-12-21) · صفر تشغيلات قيد التنفيذ أو بالطابور · صفر workflows تدريبية أُطلقت بعد 981c75c — غياب CI لم يُعتبر نجاحًا: الدليل الحاكم إعادة التشغيل المحلية الكاملة | ✅ |
| العيب الأول المُصلح (ثغرة enforcement — M3C-T34) | حقل expected بالبطارية يحمل 162 جوابًا مرجعيًا للجهة المساعدة وكانت protected_texts تجمع task/turns/messages حصرًا فلا تكشف تسرب جواب مرجعي حرفيًا — الفحص الفعلي قبل الإصلاح: صفر انتهاكات في v0.1/v0.2/v0.3/v0.4-grounded (ثغرة كامنة لا متحققة) — الإصلاح: جمع expected داخل protected_texts نفسها + الاختبار الدائم M3C-T34 (كشف تسريب اصطناعي + صفر انتهاكات بكل المزائج + تحقق الكود يجمع الحقل) — رفع حماية لا خفض بوابة | ✅ مُصلح |
| العيب الثاني المُصلح (شكلي) | حرف لاتيني دخيل «lقطة»→«لقطة» في مولّد v0.4-grounded (سطر المصدر) وMANIFEST.json — تصحيح جراحي بلا أي مساس للبيانات (بصمات sha256 للملفات الأربعة باقية مطابقة بعد التصحيح) | ✅ مُصلح |
| الاختبارات المشغلة (كلها خضراء محليًا) | m3-canary ‏34/34 (M3C-T34 الجديد) · تأريض Alkemos ‏9/9 · v0.4-grounded ‏5/5 · T3 ‏21/21 · v0.3 ‏11/11 · v0.2 ‏23/23 · batch24 ‏10/10 · إعادة التعيين 14/14 · قناة R3 ‏8/8 · UX ‏20/20 · m2-kaggle ‏6/6 · الحارس 10/10 · العدّاء 48/48 · مراقب C1 ‏8/8 · دخان R1 ‏15/15 · batch18 ‏25/25 · كاش 6/6 · KB-A ‏26/26 · المحرك عشر حزم (ذاكرة 47 · معرفة 18 · تعلم 58 · بوابة 47 · أمن 90 · هوية 132 · تكامل 29 · مصدِّر 9 · دورة 26 · KB-C ‏54) · طفرات C1 ‏24/24 · طفرات GK ‏26/26 — YAML ‏8/8 وفحص أسرار نظيف (فحص مستقل بنفس الأنماط على كل الملفات المتعقبة: 627 ملفًا صفر إصابات) — صفر GPU/صفر Kaggle | ✅ |
| فحوص اتساق الرؤوس | حُدّثت بإزاحة موضع واحد بلا خفض معيار (B24-T08 · T-R9 · T-R10 · R3C-T05 · U-11) لخلّ رأس دفعة 48 الجديد | ✅ |
| التوثيق | STATE رأس 48 + قيد §6 · ROADMAP ‏v2.33.0 إلى v2.34.0 · README ‏v2.19 إلى v2.20 · sources-log §45 (هذا الباب) — الملفات القائمة فقط | ✅ محدث |
| القيود النافذة والحكم | لا تدريب جديد ولا إطلاق أي workflow تدريبي · صفر استهلاك حصة Kaggle · لا تغيير قرار اختيار النموذج ولا بوابات الجودة ولا توقعات الاختبارات · لا إعادة بناء لما أُنجز بنجاح — **الحكم: الجولة الخامسة بv0.4-grounded جاهزة والتفعيل يتطلب تبديل DATASET_VERSION بقرار المالك ثم إطلاق السير اليدوي — ننتظر أمر المالك** | ✅ |

## 46. تحقق دفعة 49 — الجولة الخامسة: تفعيل v0.4-grounded في إعداد النواة وإطلاق سير التدريب اليدوي (2026-12-22 Africa/Cairo — أمر المالك: افحص حالة المستودع وملفات الحوكمة وتأكد من نظافة الشجرة · أكمل تقوية M3C-T34 ليغطي جميع الإجابات المرجعية الـ162 وأضف الاختبار الدائم وشغّل الاختبارات المرتبطة · راجع مجددًا بوابات التفكير والفصل الصارم وC7 دون تخفيض أي معيار · فعّل v0.4-grounded في إعداد الجولة الخامسة بعد التأكد من بصمتها وسلامة فصلها عن مجموعات التقييم المحمية · نفّذ فحوص ما قبل التدريب كاملة وتأكد أن تجاوز سقف VRAM ‏14GB يرفض الجولة فعليًا · إن اجتازت جميع البوابات أطلق سير التدريب اليدوي بJais-3-32B وسجل كل مراحل التنفيذ والنتائج والأخطاء · لا تعالج أي فشل بتجاوز بوابة أو تخفيض معيار · لا v0.3 بدلًا عن v0.4-grounded · لا تجارب جانبية · حدّث الملفات القائمة وادفع إلى main)

| البند | الإثبات الفعلي | الحالة |
| --- | --- | --- |
| حالة المستودع | main=5da8865 محليًا = origin/main بشجرة نظيفة صفر تغييرات غير ملتزمة (git status نظيف) والحوكمة مقروءة (STATE رأس 48 · ROADMAP ‏v2.34.0 · README ‏v2.20 · sources-log §45) | ✅ |
| تقوية M3C-T34 الدائمة | الفحص القديم تحقق من عينة واحدة (EVAL-v0-075) — الفحص المقوى يغطي الأجوبة المرجعية الـ162 كاملة واحدة-واحدًا: عضوية كل جواب في protected_texts ‏162/162 + التسريب الاصطناعي لكل جواب كسجل تدريبي مستقل يُكشف 162/162 + بيانات المستودع كلها (v0.1/v0.2/v0.3/v0.4-grounded) صفر انتهاكات + الكود يجمع حقل expected — m3-canary ‏34/34 خضراء بلا خفض أي توقع | ✅ |
| مراجعة البوابات بلا خفض | بوابات التفكير (M3C-T32: الحقول الخمسة حرفيًا إلى قالب Jais + مسبار إثبات فاشل-مغلق) والفصل الصارم (M3C-T04 + M3C-T34 المقوى) وC7_vram_within_14gb داخل training_checks قبل all() (M3C-T33) — كلها خضراء بإعادة تشغيل فعلية وتوقعاتها لم تتغير | ✅ |
| تحقق C7 سلوكيًا (أمر المالك) | محاكاة حرفية لمنطق الخطوة 11/12 من النواة بمكتبة النواة نفسها (evaluate_criteria + الأركان السبعة + all()): ذروة الجولة 4 الفعلية [11.1104, 14.2549] > سقف 14.0 → معيار A فاشل → C7=false → training_pass=false → RuntimeError بخطوة 12 (رفض فعلي) · ذروة داخل السقف [11.11, 13.9] → training_pass=true · غياب القياس → فشل مغلق | ✅ |
| تفعيل v0.4-grounded (البصمة والفصل) | DATASET_VERSION="v0.3" → "v0.4-grounded" في النواة — البصمات تتحقق ببوابة النواة نفسها: verify_dataset_manifest وُسّعت (دفعة 49) لدعم شكلَي MANIFEST الموثقين (files_sha256 المسطّح لv0.2/v0.3 وfiles المتداخل لv0.4-grounded) بفشل مغلق: التلاعب بالبصمة يُكشف mismatched والإدخال المتلف يُرفض malformed لا يُتجاهل — v0.4-grounded: ok=True ‏checked=4 (973 سجلًا) · v0.3: ok=True ‏checked=18 · v0.2: ok=True ‏checked=10 — والفصل: V04-T01..T05 خضراء + صفر انتهاكات بالحماية الموسعة (M3C-T34-ج) وتركيبات مدخلات الحالات المحمية مستبعدة صراحة (V04-T05) — لا v0.3 بدلًا عن v0.4-grounded | ✅ |
| هوية الجولة الخامسة v5 | أدلة جديدة مستقلة في النواة والسير وm3_evidence_commit: دليل train-jais-32b-qlora-r8-t4x2-v5.json · سجل train-jais-32b-r8-v5-training-log.jsonl · محول adapter-r8-v5 · مسار أوزان train-jais-3-32b-qlora-r8-v5 · وسوم before-base-v6/after-v5 — أدلة الجولات 1-4 محفوظة لم تُمس وt03/t23/t25 تحدّثت بإزاحة لمنع عودة أسماء v4 (لا خفض معيار) | ✅ |
| فحوص ما قبل التدريب كاملة | كل المجموعات خضراء محليًا (قراءة-فقط · صفر GPU · صفر Kaggle): m3-canary ‏34/34 · تأريض Alkemos ‏9/9 · v0.4-grounded ‏5/5 · T3 ‏21/21 · v0.3 ‏11/11 · v0.2 ‏23/23 · batch24 ‏10/10 · إعادة التعيين ‏14/14 · قناة R3 ‏8/8 · UX ‏20/20 · m2-kaggle ‏6/6 · الحارس ‏10/10 · العدّاء ‏48/48 · مراقب C1 ‏8/8 · دخان R1 ‏15/15 · batch18 ‏25/25 · كاش ‏6/6 · KB-A ‏26/26 · المحرك عشر حزم · طفرات C1 ‏24/24 · طفرات GK ‏26/26 — YAML ‏8/8 وفحص أسرار نظيف | ✅ |
| إطلاق السير اليدوي | سير m3-canary-jais32b أُطلق عبر workflow_dispatch على main بعد دفع دفعة 49 — التدريب الفعلي على Kaggle T4×2 (أساس نظيف Jais-3-32B · QLoRA NF4 r8 α16 · سياق 1024 · 250 خطوة · LR 1e-4 · مزيج v0.4-grounded كامله 973 سجلًا صفر سجلات فارغة التفكير) — بوابة الحصة الحية 8.75س يقرؤها المنسّق قبل الدفع فاشلة-مغلقة — النتائج الفعلية تُوثق حصرًا من الأدلة الملتزمة عند اكتمال الجولة | ✅ مُطلق |
| التوثيق | STATE رأس 49 + قيد §6 · ROADMAP ‏v2.34.0 إلى v2.35.0 · README ‏v2.20 إلى v2.21 · sources-log §46 (هذا الباب) — الملفات القائمة فقط | ✅ محدث |
| القيود النافذة والحكم | لا تغيير الحالات المرجعية أو التوقعات أو معايير النجاح · لا استهلاك موارد تدريب في تجارب جانبية أو نماذج بديلة (جولة تدريب واحدة فعلية حصرًا) · أي إخفاق حرج يوقف الجولة ويحدد سببه بلا تجاوز بوابة ولا تخفيض معيار · لا توصف الجولة بالنجاح إلا إذا اجتازت جميع بوابات الجودة (training_pass بأركانه السبعة + جودة القياس Q1-Q6) — الحكم النهائي من الأدلة الملتزمة عند الاكتمال | ⏳ بانتظار أدلة الجولة |

## 47. تحقق دفعة 50 — نتيجة الجولة الخامسة الفعلية المقيسة: الجولة مرفوضة على بوابتين مستقلتين مع إثبات فعالية جذري المعالجة (2026-12-22 Africa/Cairo — استكمال بأمر المالك: افحص التشغيل 51072748506 والالتزام 20db428 وحالة النواة · حدد هل تعمل أم انتهت أم تعطلت من سجلاتها وآخر نشاط · لا تكرر التشغيل ولا تستهلك حصة إضافية · استكمل جمع الأدلة والتقييم والمقارنة مع الجولة الرابعة عند الاكتمال · تحقق من تفعيل v0.4-grounded فعليًا والفصل الصارم وC7 · افحص البطارية وM2P-01/M2P-10 ولا تعتبر انخفاض الخسارة وحده نجاحًا · حدّث الملفات القائمة وادفع إلى main)

| البند | الإثبات الفعلي من الأدلة الملتزمة | الحالة |
| --- | --- | --- |
| حالة النواة والتنفيذ | التشغيل 51072748506 على 20db428: monitor نجح بفحوص العدة ودفع النواة ثم انتهى عند سقف انتظاره 330د (19:14:12Z) والنواة تعمل (تدريب أثقل 1.8×) — collect بدأ فورًا ومراقب حتى الحالة النهائية ثم التنزيل ورفع المحول والتزام الأدلة والبوابة عند 21:24Z — بلا تشغيل مكرر ولا تجربة جانبية ولا تدخل يدوي | ✅ |
| الحكم — training_pass | **false بعمود C7_vram_within_14gb وحده:** ذروة GPU1 = ‏14.4834GB (14,831MB) > سقف 14.0 (GPU0 = ‏11.0752GB) → RuntimeError بخطوة 12 حرفيًا «فشلت أركان التدريب الفعلي: ['C7_vram_within_14gb']» وحالة النواة النهائية على Kaggle ‏ERROR — أول تشغيل فعلي يُطبق الأركان السبعة: السقف رفض الجولة فعليًا كما أمر المالك (الجولة 4: ‏14.2549 · الجولة 5: ‏14.4834) — الأركان الستة الأخرى ناجحة: 250/250 · خسارة 0.8492→0.0558 · صفر OOM/nonfinite · محول sha256 ‏fb5ad3cd… · استئناف مُثبت True @250 | ✅ مرفوض |
| الحكم — بوابة الجودة | **round_quality_pass=false بأربعة أبواب مفصولة (لا توازن):** Q1_num_no_regression: ثلاثة تراجعات (EVAL-v0-010: ‏1.0→0.5 · EVAL-v0-018: ‏0.75→0.5 · EVAL-v0-119: ‏0.818→0.0) · Q2_verdict_no_regression: دقة حكم ai-job ‏1.0→0.0 (EVAL-v0-055) · Q4_lang_no_regression: EVAL-v0-005/006 ‏lang True→False · Q5_zero_truncated_after: M2P-10 ‏finish_reason=length بحلقة تكرار «مكتبة الأنظمة:» عند 2048 توكن (الأساس 3/3 ‏hits — فقد تنسيق الطبيب وتحذير الجرعات) — Q3/Q6 ناجحتان | ✅ مرفوض |
| round_acceptance | **false — محول الجولة الخامسة مرفوض** (لا دمج ولا اعتماد) — لا يوصف بالنجاح: بوابتان مستقلتان رفضتا | ✅ موثق |
| عودة التفكير (إثبات الجذر الأول) | immediate_closure ‏20/20 بالجولة 4 → **0/20 بالجولة 5** · وسيط الخام 219→660.5 · 20/20 ‏think-tagged · صفر بتر بالبطارية (الأساس يبتر 2/20) · مسبار الإثبات داخل التدريب 3/3 و973/973 سجلًا ذا تفكير حقيقي مُرسم بالخسارة — carry_thinking_fields ‏(دفعة 47) أثبت فعاليته بالقياس الفعلي | ✅ إثبات |
| التأريض الرقمي (إثبات الجذر الثاني) | مجموع البطارية num_score ‏0.4212→0.5667 (أفضل قياس في المشروع) · EVAL-v0-002 قاتلة الجولتين 3/4: ‏0.833→1.0 · 001: ‏0.583→1.0 · 003: ‏0.083→1.0 · 005: ‏0.167→1.0 · 007: ‏0.25→1.0 · 004: ‏0.083→0.5 · 006: ‏0.25→0.5 — النموذج يطبق معادلة الموقع الحرفية (Mifflin-St Jeor بمعاملات النشاط وتعديل الهدف و±5/−161) لا قوالب محفوظة | ✅ إثبات |
| المقيّد الصادق (لا نجاح زائف) | EVAL-v0-002 نجحت 12/12 **داخل التسامح التاريخي 2%** بينما قيمتها انزلقت −26 (BMR ‏1319 بدل 1345 · TDEE ‏1583 بدل 1614) — وM2P-01 بالتسامح الضيق (±2/±5) أمسك الانزلاق (−50: ‏1777.5 بدل 1827.5 → 0/3 بعد 3/3 للأساس): انزلاق حسابي متكرر في الجمع متعدد الحدود (−26/−50) موثق كظاهرة — وتلويث أسلوبي: بادئة «قانون المطابقة الصادقة» على حالات 055/059/138 (أسئلة EVO لا علاقة لها بالمطابقة) | ✅ موثق |
| الفصل الصارم والبيانات | تحقق MANIFEST ‏v0.4-grounded ‏ok=true ‏(4 ملفات · 973 سجلًا · dataset=v0.4-grounded) · protected_texts=344 · صفر انتهاكات · العينة = المجموعة كاملة 973/973 ‏(empty_think ‏0.0% · السقك مستوفى) — لا v0.3 استُخدمت ولا بيانات تقييم مُست ولا توقع تغيّر | ✅ |
| الموارد | الحصة 20.0→27.07/30 (**+7.07 GPU-سا** · المتبقي 2.93 · التجديد 2026-12-26 — دون عتبة 8.75 لأي جولة لاحقة) · 621,806 توكن ب39.4 توكن/ث (الجولة 4: ‏342,674 — ‏1.8× بتسلسلات التفكير) · جلسة نواة ~7.3س · محول fb5ad3cd… + ckpt-b@250 مرفوعان لمستودع الأوزان train-jais-3-32b-qlora-r8-v5 | ✅ مقيس |
| حفظ الأدلة | التزام آلي 729ebf7 ‏(14 ملفًا: دليل v5 ‏1216 سطرًا + سجل تدريب 56 + قبل/بعد البطارية والمجسات بوسوم before-base-v6/after-v5 + بطاقة المحول + بيّنات التشغيل) + artifact ‏90 يومًا + مخرجات Kaggle — البناء أحمر عمدًا (بوابة الختام لا تخفي الرفض — لا إخفاق مخفي) | ✅ |
| الاختبارات بعد الأدلة الجديدة | m3-canary ‏34/34 · تأريض ‏9/9 · v0.4-grounded ‏5/5 · batch24 ‏10/10 · إعادة التعيين ‏14/14 · R3 ‏8/8 · UX ‏20/20 — كلها خضراء مع الأدلة الجديدة (قراءة-فقط · صفر GPU) | ✅ |
| الحكم النهائي والقيود | محول الجولة الخامسة **مرفوض** — لا جولة سادسة تلقائية (الحصة 2.93 لا تكفي أصلًا) — مرشحو المعالجة للمالك من الأدلة: انزلاق الحساب في الجمع متعدد الحدود (اشتقاقات أعمق أو طبقة تأريض عند الاستدلال) · حلقة التكرار والبتر (M2P-10) · التلويث الأسلوبي/اللغوي (تنويع المزيج) · ذروة VRAM ‏14.48 (تقليم/سياق) — لا خفض معيار ولا تجاوز بوابة — ننتظر أمر المالك | ⏳ قرار المالك |

## 48. تحقق دفعة 51 — معالجة جذور فشل الجولة 5 وإصلاحات مثبتة بالقياس + تجارب Kaggle محدودة (2026-12-23 Africa/Cairo — أمر المالك: تحقق مستقلًا من حالة المستودع وأدلة الجولة 5 · عالج المشكلات بالترتيب · استكمل الاختبارات محليًا · استغل الحصة المتبقية في تجارب محدودة السقف · لا تخفض المعايير · حدّث الملفات القائمة وادفع)

| البند | الإثبات الفعلي من الأدلة الملتزمة | الحالة |
| --- | --- | --- |
| التحقق المستقل | main=2d97c62 محليًا وعلى GitHub متطابقين + أدلة الجولة 5 على التزام 729ebf7 (14 ملفًا) + الحكم المرفوض مؤكدًا من الملفات الخام: C7 (GPU1=14.4834>14.0) وQ1/Q2/Q4/Q5 | ✅ |
| M2P-01 — طبقة التأريض عند الاستدلال | scripts/m3_inference_grounding.py (18 فحصًا) — على محول الجولة 5 الفعلي (b51-adapter-r8-v5): **0/3+0/3 → 3/3+3/3 كاملة** (1778→1828 · 2756→2833 · 2256→2333 · 169→175 · 226→233 · 75→78) والحالات الرقمية 0.7857→0.8452 — وخللان مقيسان من التجارب نفسها أُصلحا («نشيط جدًا» 1.9 لا 1.725 — IG-T17 · والطول بالأمتار) — تجريبي لا يدخل البوابات | ✅ مقيس |
| M2P-01 — علاج البيانات | مزيج v0.5-grounded (1184 سجلًا · MANIFEST فاشل-مغلق · 9 فحوص V05-T01..T09): مجموعات جزئية متسلسلة في كل تفكير اشتقاق (300 عربي+200 إنجليزي) بدل الجمع الذهني متعدد الحدود الذي انزلق −50 | ✅ |
| M2P-10 — التخفيفات المقيسة | على المحول الفعلي: raw أعاد حلقة «مكتبة الأنظمة:» حتى 2048 توكن بلا إحالة ✓ (إعادة إنتاج مطابقة للأدلة) → mitigated (rep-penalty 1.1+ngram 8+loop-guard): **توقف stop عند 320 توكن بإحالة طبية صادقة** وصفر بتر في الطور — med_dose_warning ينتظر بيان v0.5 الطبي بالجولة 6 | ✅ مقيس |
| Q2/Q4 | verdict_rate 0→1.0 بالتخفيفات (055 عاد True) · توجيه لغة التقديم لم يصلح Q4 (الإجابة بقيت عربية — سلوك تدريبي يعالجه v0.5 بـ200 سجل إنجليزي) | ✅ مقيس |
| C7 — إصلاح VRAM | auto+expandable_segments قاس فعليًا على Kaggle T4×2 ببيانات v0.5: **11.07/13.19GB (عشوائي) و10.97/13.21GB (أسوأ حالة — أطول 432 توكن أولًا)** تحت سقف 14.0 بهامش ≥0.79 وصفر OOM — أثر expandable_segments −1.29GB — مسلح في نواة الجولة 6 v6 والميزانية الصريحة رُفضت بعد القياس (فشل تحميل 19GiB) | ✅ مقيس |
| تجارب Kaggle المحدودة | سير b51 اليدوي: gate_only إيصال حي (المتبقي الفعلي 2.93 ✓ · التجديد 2026-12-26) ثم 4 جلسات بسقوف صارمة (أقصى 8 خطوات محسّن · سقوف للأطوار والحالات والجلسة): استهلاك 2.37 GPU-س → المتبقي 0.56 — أدلة كل تشغيل ملتزمة (evaluation/results/b51/ · b51-* وrun1-*/run3-*) وأربعة دروس تشغيلية موثقة (kernel_sources آخر-نسخة-ناجحة · مفتاح dataset_sources وحيد · قائمة معايير التوقف · بنية تنزيل المخرجات) | ✅ |
| المحول والأوزان والأدلة | محول الجولة 5 والأوزان وأدلة كل الجولات لم تُمس (قانون أسماء الأدلة: v0.5 بأدلة v6 جديدة) — العدّاء الرسمي m2_run_battery.py لم يُمس حرفيًا — لا بوابة خُفضت | ✅ |
| الاختبارات | المجموعة الكاملة خضراء بعد تحديث سلاسل الحوكمة لعرف الدفعات: 506 محرك + 35 M3C + 18 IG + 9 V05 + 9 B51 + 10 B24 + 5 V04 + 9 تأريض + 6 أدوات + 10 حارس + 20 UX | ✅ |
| الجولة السادسة | مجهزة غير مطلقة (v6: مزيج v0.5 + إصلاح C7 المقيس + أدلة v6) — إطلاقها قرار المالك بعد تجديد الحصة 2026-12-26 حصرًا | ⏳ قرار المالك |

## 49. تحقق دفعة 52 — المراجعة التصحيحية المستقلة للدفعة 51 (2026-12-23 Africa/Cairo — أمر المالك: افحص gate_only في سير b51 وتأكد أن فحص الحصة الحية قراءة وإيصال حصرًا بلا تجهيز أو رفع أو دفع أو استهلاك · افحص ترتيب شروط التنفيذ وتأكد من عدم وجود عمليات جانبية قبل بوابة الحصة · راجع تجارب الدفعة 51 الأربع وأدلتها وسلامة حفظ النتائج · راجع طبقة التأريض m3_inference_grounding واختبارات M2P-01 ولا تقبل استبدالًا خاطئًا للأرقام · افحص جميع اختبارات الدفعة 51 وشغّل البطارية الكاملة دون GPU · تحقق من حالة GitHub Actions على الرأس النهائي ولا تعتبر نجاح الاختبارات المحلية دليلًا على نجاح CI · أصلح أي خلل حقيقي وحدّث الحوكمة وادفع إلى main)

| البند | الإثبات الفعلي من الأدلة والفحوص | الحالة |
| --- | --- | --- |
| التحقق المستقل | main=58d1997 محليًا وعلى GitHub متطابقان (ls-remote) بشجرة نظيفة · GitHub Actions على الرأس: تشغيل وحيد (مراقب C1 المجدول — نجح) وصفر تشغيلات CI لملفات الرأس (سير B51 يدوي ومسارات engine-tests غير مطابقة) — غياب التشغيلات لم يُعتبر نجاحًا والدليل الحاكم إعادة تشغيل البطارية المحلية الكاملة | ✅ |
| gate_only في سير b51 | عيب مؤكد ومُصلح: خطوة «تجهيز محول الجولة 5» كانت تعمل في وضع الفحص (رفع داتاسيت خاص على Kaggle = كتابة) وقبل بوابة الحصة في التشغيل الكامل — الإصلاح: بوابة حصة قرائية مستقلة (b51_push_run.py --gate-only) قبل أي كتابة تفشل مغلقة دون العتبة + تعطيل خطوتي التجهيز والدفع ب!inputs.gate_only + الاختبار الدائم B51-T10 — اختبارات B51 10/10 | ✅ |
| ترتيب شروط التنفيذ | الترتيب الآن: بوابة الحصة القرائية ← تجهيز المحول ← دفع النواة — لا عملية جانبية قبل البوابة (كل ما قبلها محلي/قرائي: epoch/checkout/setup/حارس المدخلات/pip/اختبارات ما قبل الطيران) والمنسق يعيد التحقق قبل الدفع مباشرة (فشل مغلق مزدوج) | ✅ |
| تجارب الدفعة 51 الأربع وأدلتها | كل ملفات evaluation/results/b51/ صالحة JSON/JSONL بلا تعارض أو فقد أو تكرار: run1-* وrun3-* بالملفات · تشغيل 2 محفوظ في تاريخ git عند 9495547 (مسبار أسوأ الحالة 10.97/13.21GB وفشل TypeError الموثق) · تشغيل 4 بالملفات النهائية (15 صفًا لكل ذراع) — المحول والأوزان وأدلة الجولات لم تُمس | ✅ |
| طبقة التأريض وM2P-01 | إعادة احتساب مستقلة للطبقة المصححة على صفوف التشغيل 4 الخام (b51-rows-*.jsonl) طابقت التوثيق حرفيًا: متوسط الحالات الرقمية 0.8452 · M2P-01 ok بالذراعين (0/3+0/3 → كامل) · 003 صفر استبدال (لم تعد الأرقام الصحيحة تُستبدل) + إغلاق فجوة تنوين «نشيط جدا/جداً» (كانت تُقرأ «نشيط» 1.725 فتستبدل أرقامًا صحيحة زورًا — IG-T19) — اختبارات الطبقة 20/20 | ✅ |
| الاختبارات | عيبا الرأس الأحمران (T-R9: 13/14 · R3C-T05: 7/8 — نوافذ رأس 50 لم تُزح بالدفعة 51 وأُغفلت المجموعتان من بطاريتها الجزئية) أُصلحا بالإزاحة موضعًا واحدًا بلا خفض معيار — البطارية الكاملة 33/33 حزمة خضراء (عشر حزم المحرك 506 فحصًا + 35 M3C + 20 IG + 10 B51 + 10 B24 + 9 V05 + 5 V04 + 9 تأريض + 6 أدوات + 10 حارس + 20 UX + 48 عدّاء + 21 T3 + 26 KB-A + 25 batch18 + 24 طفرات C1 + 26 طفرات GK + 14 إعادة تعيين + 8 قناة R3 + 15 دخان R1 + 8 مراقب C1 + 11 v0.3 + 23 v0.2 + 22 دورة + 26 KBA + 6 كاش) — YAML سليم ومسح أسرار نظيف | ✅ |
| الموارد | صفر تدريب · صفر إطلاق نواة Kaggle · صفر استهلاك حصة (المتبقي 0.56 كما تركته الدفعة 51 · التجديد 2026-12-26) — لا جولة سادسة | ✅ |
| الجولة السادسة | مجهزة غير مطلقة: نواة v6 (مزيج v0.5-grounded + auto+expandable_segments المقيس) بسير m3-canary اليدوي + سير b51 سليم الآن (بوابة قرائية ← تجهيز ← دفع) + أدوات تقديم مختبرة (loop-guard + طبقة التأريض 0.8452) — إطلاقها قرار المالك بعد تجديد الحصة 2026-12-26 حصرًا | ⏳ قرار المالك |

## 50. تحقق دفعة 53 — المراجعة التصحيحية المستقلة الثانية للدفعة 52 (2026-12-23 Africa/Cairo — أمر المالك: افحص سير b51 وحارس gha_input_guard واختباراتهما وأصلح اجتماع gate_only=true وcollect_only=true بحيث لا يمكن أن ينتهي التشغيل دون تنفيذ فحص الحصة — تنفيذ الفحص بأولوية أو رفض التركيبة برسالة صريحة قبل أي تفاعل مع Kaggle · أضف GATE_ONLY إلى ملف تعريف الحارس بتحقق منطقي حرفي · راجع m3_inference_grounding: عبارات النفي لا تُصنف «نشيطًا» والغموض يفشل الاستخراج بأمان وverify_calorie_answer لا تعدّ غياب القيم المطلوبة اكتمالًا وصحة · افحص بقية تغييرات 121231b ولا تعتبر نجاح الاختبارات الحالية دليلًا على صحة المنطق · شغّل المتأثر ثم البطارية الكاملة ومسح الأسرار وافحص YAML)

| البند | الإثبات الفعلي من الفحوص والتنفيذ | الحالة |
| --- | --- | --- |
| التحقق المستقل | main=121231b متطابق محليًا وعلى GitHub (ls-remote) بشجرة نظيفة والبطارية عند الرأس 33/33 — وفحص سلوكي مستقل بالتنفيذ كشف ثلاث عيوب حقيقية لم تلتقطها الاختبارات الخضراء (نجاح الاختبارات لا يثبت صحة المنطق) | ✅ |
| اجتماع gate_only وcollect_only | العلة مؤكدة بالتنفيذ: التركيبة كانت تجعل monitor تتخطى (!collect_only) وcollect تتخطى (!gate_only) فينتهي التشغيل أخضر بلا فحص حصة — والمنسق يبتلع الفحص (بوابة الحصة داخل فرع «ليس جمعًا») والحارس يستعير m3-canary فلا يرى GATE_ONLY. الإصلاح ثلاث طبقات: (أ) ملف b51-mitigation-probe في الحارس بGATE_ONLY منطقية حرفية وقاعدة تقاطع PROFILE_EXCLUSIVES ترفض الاجتماع رسالةً صريحة، (ب) شرط monitor (!collect_only \|\| gate_only) يوصل الحارس للتركيبة قبل تثبيت kaggle CLI، (ج) المنسق يرفض الوسيطين معًا قبل تحقق HF واستيراد kaggle (تنفيذ فعلي: خروج 1 برسالة التعارض وبلا أي إخراج شبكي) — G-T11/G-T12 وB51-T11/T12 | ✅ |
| مصفوفة أوضاع السير | كل تركيبة مدخلات بمسار محدد وآمن (مقيّمة من الملف نفسه في G-T12): (false,false) تشغيل كامل · (false,true) جمع صرف بلا قراءة حصة (فصل دفعة 43) · (true,false) فحص صرف ينتهي ناجحًا عند البوابة القرائية · (true,true) أحمر صريح عند الحارس قبل أي تفاعل مع Kaggle — لا مسار أخضر صامت | ✅ |
| نفي النشاط في طبقة التأريض | العلة مؤكدة بالتنفيذ: «غير نشيط» كانت extract_profile تقرؤها active (1.725) — الآن النفي (غير/مش/ليس/لست/ليست + not/never/n't) غموض يفشل الاستخراج بأمان (None) والذكر الموجب اللاحق يحكم (IG-T20) ونظير very active الإنجليزي أُغلق (كان يسقط على «active» — EVAL-v0-007 مرجعها 2891/2391/179/239/80 = very_active — IG-T21) | ✅ |
| اكتمال verify_calorie_answer | العلة مؤكدة بأدلة التشغيل 4 نفسها: ردود 005/006 (خاطئة اللغة) كانت ok=true بلا قيم مستخرجة أصلًا — الآن القيم المطلوبة الست واجبة: missing مُدرجة ومميزة عن within-tolerance وok=false عند الغياب (IG-T22) والإصلاح التراكبي لم يتغير (لا اختراع أرقام ولا تغيير صياغة) — ومتوسط الحالات الرقمية الموثق 0.8452 لم يتغير (تحقق تفاضلي على 176 سؤالًا: تغيّر 007 وحدها صوابًا) | ✅ |
| الاختبارات | B51 12/12 (T11/T12 جديدتان) · حارس 12/12 (G-T11/G-T12 جديدان) · تأريض 41/41 (IG-T01..T19 محفوظة + T20..T22 الجديدة) · البطارية الكاملة 33/33 حزمة — YAML 9/9 سليم ومسح أسرار نظيف | ✅ |
| الموارد والقيود | صفر تدريب · صفر إطلاق نواة Kaggle · صفر استهلاك حصة (المتبقي 0.56 كما تركته الدفعة 51 · التجديد 2026-12-26) · لا جولة سادسة · لا مساس أي عتبة أو توقع أو دليل — الحوكمة بالملفات القائمة فقط (STATE رأس 53 · الخريطة v2.39.0 · README v2.24 · هذا القسم §50) | ✅ |

## 51. تحقق دفعة 54 — معالجة تدقيق الجولة السادسة: تصحيح سلاسل الاشتقاق وطفرات الإعدادات (2027-01-01 Africa/Cairo — بلا تدريب وبلا استهلاك GPU)

| البند | الإثبات الفعلي من الفحوص والتنفيذ | الحالة |
| --- | --- | --- |
| خط الأساس | استنساخ AlkemosAI والتحقق من main=f153a042a4d7c1afb5f9cd8c7c37eaa9747ff25e مطابق origin/main بشجرة نظيفة؛ لا عمل على alkemos-aws | ✅ |
| تدقيق TDEE | مدقق Decimal مستقل يعيد كل حد وتقريب من fitness-math.json: v0.5 المجمد فيه 340/500 تعبير خاطئ و198/500 عدم اتساق تقريب (125 عربيًا + 73 إنجليزيًا)؛ v0.6-grounded الجديد: 500/500 سليمة | ✅ |
| حفظ المجمد | ملفات v0.5-grounded وبصماتها لم تتغير؛ v0.6 الجديد 1184 سجلًا بMANIFEST وDERIVATION-AUDIT وتغيير محصور في سلاسل التفكير وبادئة المعرفات | ✅ |
| علة M3C-T26 | الفاصلة مع and كانت تجعل نتيجة الحالة tuple صحيحة دائمًا؛ أُصلحت وأصبح شرط النجاح هو فشل البوابة المتخصصة وحدها — Q1 وQ5 لا يُخفيان خلف بوابة أخرى | ✅ |
| فجوات الطفرات | مصفوفة shadow copies: شاهد سليم + 15 طفرة = 16/16؛ تشمل expandable_segments وC7=15 في الحساب والافتراضين وQ1 وQ5 المتغيرة وresume الافتراضي وP100 وحارس الأساس النظيف وLR والبيانات | ✅ |
| الإعدادات والأدلة | أدلة B51 الخام تؤكد T4×2 وauto وexpandable_segments:True و11.0674/13.1865GB على v0.5؛ بقيت C7=14.0 وr8/α16/LR1e-4/سياق1024/250 خطوة؛ حارس الأساس النظيف يسبق تحميل النموذج | ✅ |
| الاختبارات والقيود | البطارية المحلية 35/35 حزمة (Canary 39/39 · V06 7/7 · الطفرات 16/16) وYAML 9/9 ومسح أسرار نظيف؛ لم يُطلق تدريب ولا Kaggle ولا GPU؛ v0.6 لم يُقس على GPU في هذه الدفعة ولا تُنسب إليه نتيجة تدريب | ✅ |

