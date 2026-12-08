#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص اتساق نص حالة لقطات المحتوى في المراقب C1 — دفعة 37 (تصحيح اتساق دائم)
+ مراجعة تصحيحية محدودة (2026-12-08 — بعد الالتزام e08a9f6): ترقية T37-1 وT37-6 وT37-8
من «بحث عن نصوص» إلى «إثبات سلوك فعلي» بلا خفض أي معيار — العدد ثمانية فحوص كما هو.
+ مراجعة تصحيحية محدودة ثانية (2026-12-08 مساءً — بعد الالتزام 4d98b13): تحصين T37-8
لبضعته الأربع — منطق التحقق صار دالة قابلة للاستدعاء verify_workflow_gate (نص سير ←
نجاح/أسباب فشل) تُستخدم من الفحص نفسه ومن سكربت الطفرات الدائم
scripts/test_c1_workflow_gate_mutations.py.
+ مراجعة تصحيحية محدودة ثالثة (2026-12-08 مساءً متأخرًا — بعد الالتزام 8567950): سدّ
النقص المتبقي في T37-8 — الفحص كان يمس وظيفة الحارس وحدها فكانت أي نسخة إضافية
من المراقب في وظيفة مستقلة تعبر خضراء زائفة مع بقاء الوظيفة الأصلية سليمة —
الآن يمس كل وظائف وخطوات السير ويرفض أي تشغيل إضافي للمراقب خارج وظيفة الحارس.
+ مراجعة تصحيحية محدودة رابعة (2026-12-09 — بعد الالتزام b6d330b): سدّ النقص
المتبقي الأخير في T37-8 — الفحص السابق كان يتجاهل بقية خطوات وظيفة الحارس عند
البحث عن تشغيل إضافي للمراقب (الحلقة تمس الوظائف الأخرى فقط) ويفحص أول خطوة
مراقب فقط (next() لا تلتقط الثانية) — فتكرار خطوة المراقب داخل وظيفة الحارس
نفسها كان يعبر خضراء زائفة. الآن يمس كل خطوات كل الوظائف (بما فيها وظيفة
الحارس نفسها) ويرفض أي تشغيل إضافي لسكربت المراقب أينما كان: خطوة واحدة
حصرًا تشغّل سكربت المراقب في السير كله.

الخلل المثبت (2026-12-08 Africa/Cairo — أمر المالك: مواصلة التنفيذ حسب القرارات
المعتمدة): تذييل الـdigest الآلي كان يقول «لقطات المحتوى اليومية (musclehubeg-backups)
غير مفعّلة — بانتظار تأكيد القائمة البيضاء (D-15)» بينما D-15 صادر بتاريخ 2026-12-07
(دفعة 36) — digest اليوم الآلي (2026-12-08T01:13Z — الالتزام 8454446) نشر العبارة
المتقادمة بعد صدور القرار، وكل تشغيل لاحق كان سيكررها كل 6 ساعات.

الإصلاح: استخرال عبارة الحالة إلى ثابت وحدات SNAPSHOTS_STATUS_NOTE في سكربت المراقب
(`scripts/c1_primary_source_monitor.py`) بالنص الصادق (القرار صادر + التفعيل مقيد
بالمرحلة 4 بعد نجاح الجلسة العلاجية بقارئ فاشل-مغلق وتوكن قراءة-فقط من المالك لا
يخزن أبدًا) — وهذا الفحص يحرسه من الارتداد:

T37-1  الثابت موجود وغير فارغ (str) وهو خالٍ من فواصل الأسطر (سطر واحد)، ويظهر
       **فعليًا** في التذييل المولَّد كسطر واحد مطابق حرفيًا — إثبات سلوكي بتشغيل
       بنّاء الـdigest نفسه (main) ببيانات اصطناعية داخل صندوق مؤقت (لا شبكة).
T37-2  النص يوثق صدور D-15 بتاريخه وبجهة إصداره (دفعة 36).
T37-3  النص يوثق تقييد التفعيل بالمرحلة 4 بعد نجاح الجلسة العلاجية (لا يقفز فوق الترتيب).
T37-4  النص يوثق آلية التفعيل الملزمة: قارئ فاشل-مغلق القائمة + توكن قراءة-فقط من المالك لا يخزن.
T37-5  سلبي: النص لا يحمل أي صيغة «بانتظار» إزاء D-15 (الارتداد المتقادم المحظور).
T37-6  بنّاء التذييل يرسم من الثابت حصرًا: استدعاء حقيقي `lines.append(SNAPSHOTS_STATUS_NOTE)`
       مُثبت بشجرة AST (كود منفذ لا تعليقًا)، والتذييل المولَّد فعليًا يحمل الثابت داخل
       قسم «حدود هذا التشغيل» ولا يحمل العبارة المتقادمة في أي سطر.
T37-7  ترويسة السكربت (docstring) توثق الحقيقة نفسها بلا صيغة متقادمة.
T37-8  سير المراقب يشغّل هذا الفحص قبل المراقب **فعليًا** ويفشل مغلقًا عند أي صيغة
       التفاف — الترتيب والحصانة مقروءان من YAML المفكوك حصرًا (نفس الوظيفة:
       خطوة الحارس قبل خطوة المراقب)، والحارس **لا يُخطى ولا يُلغى فشله** في أي صيغة:
       (أ) خطوة الحارس بلا أي مفتاح if إطلاقًا (لا شرط يستطيع تخطيها)،
       (ب) لا continue-on-error على خطوة الحارس ولا على وظيفتها (فشلها فشلٌ للوظيفة)،
       (ج) أمر الحارس هو الأمر القانوني الواحد حرفيًا `python scripts/test_c1_monitor_status_note.py`
           بلا أي بنية شل تلتف على رمز خروجه (لا `||` ولا `|` ولا `&` ولا `;` ولا `!`
           ولا سطر ثانٍ ولا shell مخصص ولا defaults.shell — فرمز خروج أمر الاختبار
           هو رمز خطوة الحارس نفسها فلا يمكن تجاهله)،
       (د) خطوة المراقب بلا أي مفتاح if إطلاقًا — فبغياب أي صيغة شرطية لا يمكن
           للمراقب أن يعمل بعد فشل الحارس بأي صيغة كانت (${{ always() }} · failure()
           · cancelled() · !success() · الصيغ المركّبة · steps.*.outcome · إلخ) —
           سلوك GHA الافتراضي (success() الضمني) هو المسار الوحيد.
       (هـ) لا أي تشغيل إضافي لسكربت المراقب في أي خطوة من أي وظيفة من السير —
           الفحص يمس **كل خطوات كل الوظائف** بما فيها بقية خطوات وظيفة الحارس
           نفسها (النقص المتبقي الذي سُدّ بالمراجعة الرابعة: الفحص السابق كان
           يتجاهل بقية خطوات وظيفة الحارس عند البحث عن تشغيل إضافي للمراقب
           ويفحص أول خطوة مراقب فقط) — المسموح خطوة واحدة حصرًا تشغّل سكربت
           المراقب في السير كله: الخطوة الأصلية في وظيفة الحارس بعد الحارس؛
           وأي تشغيل إضافي — في وظيفة أخرى (بneeds أو بدونه · بif بأي صيغة أو
           بلا شرط) أو داخل وظيفة الحارس نفسها (تكرارًا بلا شرط أو نسخة ثانية
           بalways()) — يُرفض حتى مع بقاء الخطوة الأصلية سليمة (النقصان اللذان
           سُدّا بالمراجعتين الثالثة والرابعة).
       ويبقى شرطا السير السليم YAML وتعليقه لا يقول «قبل قرار D-15» بعد صدوره.

قراءة-فقط على السكربت والسير — والتشغيل السلوكي للبنّاء داخل صندوق مؤقت (tempfile)
ببيانات اصطناعية: بلا شبكة · بلا كتابة أي ملف داخل شجرة المستودع · بلا أسرار (R-35).
"""
import ast
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

import yaml  # للتحقق من سلامة وترتيب خطوات سير المراقب (نفس عرف تحليل YAML في دفعات المستودع)

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
MONITOR_PATH = os.path.join(SCRIPTS, "c1_primary_source_monitor.py")
WORKFLOW_PATH = os.path.join(ROOT, ".github", "workflows", "c1-primary-source-monitor.yml")

# الأمر القانوني الواحد لخطوة الحارس — حرفيًا (لا بنية شل إضافية تسوغ الالتفاف على رمز الخروج)
GUARD_RUN_CANONICAL = "python scripts/test_c1_monitor_status_note.py"

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail and not cond else ""))


def verify_workflow_gate(wf_text):
    """التحقق الكامل من سير المراقب — منطق T37-8 قابل لإعادة الاستدعاء على نص معدول.

    نفس المنطق الذي يشغّله T37-8 على السير الحقيقي، ويستدعيه سكربت الطفرات الدائم
    (scripts/test_c1_workflow_gate_mutations.py) على نسخ معدولة معزولة في الذاكرة —
    مصدر واحد للحقيقة لا نسختان. يثبت من YAML المفكوك حصرًا:
    (1) خطوة الحارس (التي تشغّل هذا الفحص) قبل خطوة المراقب في نفس الوظيفة؛
    (2) الحارس بلا أي مفتاح if — لا شرط يستطيع تخطيه؛
    (3) لا continue-on-error على خطوة الحارس ولا على وظيفتها؛
    (4) أمر الحارس هو الأمر القانوني الواحد حرفيًا (GUARD_RUN_CANONICAL) بلا أي
        بنية شل تلتف على رمز خروج أمر الاختبار — لا || ولا | ولا & ولا ; ولا !
        ولا سطر ثانٍ ولا shell مخصص على الخطوة ولا defaults.run.shell — فرمز خروج
        أمر الاختبار هو رمز خطوة الحارس نفسها؛
    (5) خطوة المراقب بلا أي مفتاح if — بغياب أي صيغة شرطية لا يمكن للمراقب أن
        يعمل بعد فشل الحارس بأي صيغة كانت (${{ always() }} · failure() · cancelled()
        · !success() · الصيغ المركّبة · steps.*.outcome · إلخ)؛
    (6) لا أي تشغيل إضافي لسكربت المراقب في أي خطوة من أي وظيفة من السير — يمس
        الفحص **كل خطوات كل الوظائف** بما فيها بقية خطوات وظيفة الحارس نفسها:
        المسموح خطوة واحدة حصرًا تشغّل سكربت المراقب في السير كله (الخطوة الأصلية
        المعروفة في وظيفة الحارس بعد الحارس) — وأي تشغيل إضافي آخر (في وظيفة
        أخرى بneeds أو بدونه · بif بأي صيغة أو بلا شرط · أو داخل وظيفة الحارس
        نفسها تكرارًا بلا شرط أو نسخة ثانية بalways) يُرفض حتى مع بقاء الخطوة
        الأصلية سليمة؛
    (7) السير سليم YAML وتعليقه لا يقول «قبل قرار D-15» بعد صدوره.

    يعيد (ok, detail): ok=True للسليم؛ ok=False مع أسباب مفصولة بـ«؛» عند أي إخفاق.
    قراءة-فقط — لا كتابة ولا شبكة (R-35).
    """
    reasons = []
    try:
        data = yaml.safe_load(wf_text)
    except Exception as e:  # YAML غير قابل للفك = فشل مغلق
        return False, f"سير المراقب غير قابل للفك كYAML ({e!r})"
    if not isinstance(data, dict):
        return False, "سير المراقب ليس خريطة YAML سليمة (الجذر ليس dict)"

    job_label = guard_idx = monitor_idx = None
    guard_step = monitor_step = {}
    for job_name, job in (data.get("jobs") or {}).items():
        if not isinstance(job, dict):
            continue
        steps = job.get("steps") or []
        g = next((i for i, s in enumerate(steps)
                  if isinstance(s, dict) and "test_c1_monitor_status_note.py" in str(s.get("run") or "")), None)
        m = next((i for i, s in enumerate(steps)
                  if isinstance(s, dict) and "c1_primary_source_monitor.py" in str(s.get("run") or "")), None)
        if g is not None and m is not None:
            job_label, guard_idx, monitor_idx = job_name, g, m
            guard_step, monitor_step = steps[g], steps[m]
            break
    if job_label is None:
        return False, "خطوة الحارس وخطوة المراقب غير موجودتين معًا في نفس الوظيفة من سير المراقب"

    if not guard_idx < monitor_idx:
        reasons.append(f"خطوة الحارس ليست قبل خطوة المراقب في الوظيفة «{job_label}» (guard={guard_idx}, monitor={monitor_idx})")

    # (أ) الحارس بلا أي if — وجود أي شرط = مسار تخطٍّ ممكن للحارس
    guard_if = guard_step.get("if")
    if guard_if is not None and guard_if != "":
        reasons.append(f"خطوة الحارس تحمل شرط تخطّ if: {guard_if!r} — يمكن تخطي الحارس بشرط")

    # (ب) لا continue-on-error للحارس (خطوة أو وظيفة) — فشل الحارس فشلٌ للوظيفة
    for holder, where in ((guard_step.get("continue-on-error"), "خطوة الحارس"),
                          (job.get("continue-on-error"), "وظيفة الحارس")):
        if holder is not None and holder not in (False, "false", "", 0):
            reasons.append(f"continue-on-error على {where} ({holder!r}) — فشل الحارس يمكن أن يُتجاهل")

    # (ج) أمر الحارس هو الأمر القانوني الواحد حرفيًا — أي انحراف = بنية شل محتملة تلتف على رمز الخروج
    guard_run_norm = " ".join(str(guard_step.get("run") or "").split())
    if guard_run_norm != GUARD_RUN_CANONICAL:
        reasons.append(f"أمر الحارس ليس الأمر القانوني الواحد («{GUARD_RUN_CANONICAL}») — وجد: «{guard_run_norm[:120]}»")
    guard_shell = guard_step.get("shell")
    if guard_shell is not None and guard_shell != "":
        reasons.append(f"خطوة الحارس تتجاوز الـshell الافتراضي (shell: {guard_shell!r}) — غطاء محتمل لالتقاط الفشل")
    wf_defaults = data.get("defaults") if isinstance(data.get("defaults"), dict) else {}
    job_defaults = job.get("defaults") if isinstance(job.get("defaults"), dict) else {}
    for scope, val in (("السير كله (defaults)", (wf_defaults or {}).get("run", {}).get("shell")),
                       (f"الوظيفة «{job_label}» (defaults)", (job_defaults or {}).get("run", {}).get("shell"))):
        if val is not None and val != "":
            reasons.append(f"defaults.run.shell على {scope} ({val!r}) يغيّر الـshell الافتراضي — غطاء محتمل لالتقاط فشل الحارس")

    # (د) المراقب بلا أي if — أي صيغة شرطية عليه يمكن أن تتجاوز فشل الحارس
    monitor_if = monitor_step.get("if")
    if monitor_if is not None and monitor_if != "":
        reasons.append(f"خطوة المراقب تحمل صيغة شرطية if: {monitor_if!r} — يمكن بها تجاوز فشل الحارس (المطلوب: لا شرط إطلاقًا)")

    # (هـ) لا أي تشغيل إضافي لسكربت المراقب في أي خطوة من أي وظيفة من السير —
    # يمس الفحص **كل خطوات كل الوظائف** بما فيها بقية خطوات وظيفة الحارس نفسها
    # (سدّ النقص المتبقي بالمراجعة الرابعة: الفحص السابق كان يتجاهل بقية خطوات
    # وظيفة الحارس عند البحث عن تشغيل إضافي للمراقب — الحلقة كانت تمس الوظائف
    # الأخرى فقط — ويفحص أول خطوة مراقب فقط فnext() لا تلتقط الثانية): المسموح
    # خطوة واحدة حصرًا تشغّل سكربت المراقب في السير كله — الخطوة الأصلية المعروفة
    # في وظيفة الحارس بعد الحارس. أي تشغيل إضافي آخر — في وظيفة أخرى (بneeds أو
    # بدونه · بif بأي صيغة أو بلا شرط) أو داخل وظيفة الحارس نفسها (تكرارًا بلا
    # شرط أو نسخة ثانية بalways()) — يُرفض حتى مع بقاء الخطوة الأصلية سليمة.
    for jn, jb in (data.get("jobs") or {}).items():
        if not isinstance(jb, dict):
            continue
        for si, st in enumerate(jb.get("steps") or []):
            if not (isinstance(st, dict) and "c1_primary_source_monitor.py" in str(st.get("run") or "")):
                continue
            if jn == job_label and si == monitor_idx:
                continue  # الخطوة الأصلية المعروفة — المسموح بها حصرًا
            if jn == job_label:
                reasons.append(
                    f"تشغيل إضافي لسكربت المراقب داخل وظيفة الحارس «{job_label}» نفسها: الخطوة رقم {si + 1} تشغّل سكربت المراقب مع إبقاء الخطوة الأصلية — المسموح خطوة واحدة حصرًا في وظيفة الحارس بعد الحارس"
                )
            else:
                reasons.append(
                    f"تشغيل إضافي للمراقب خارج وظيفة الحارس «{job_label}»: الخطوة رقم {si + 1} في الوظيفة «{jn}» تشغّل سكربت المراقب — يهرب من الحارس حتى مع بقاء الوظيفة الأصلية سليمة"
                )

    # شرطان قائمان من النسخة السابقة (بلا خفض): سلامة YAML مفروضة أعلاه + التعليق غير المتقادم
    if "قبل قرار D-15" in wf_text:
        reasons.append("تعليق سير المراقب ما زال يقول «قبل قرار D-15» بعد صدوره")

    return (not reasons), "؛ ".join(reasons)


def load_monitor():
    """استيراد آمن لوحدة المراقب — لا شبكة ولا تنفيذ main() (حارس __main__)."""
    spec = importlib.util.spec_from_file_location("c1_primary_source_monitor", MONITOR_PATH)
    mon = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mon)
    return mon


def render_digest_footer():
    """إثبات سلوكي: تشغيل main() نفسه ببيانات اصطناعية داخل صندوق مؤقت ثم قراءة الـdigest المولَّد.

    api_get مزيفة بالكامل (لا شبكة إطلاقًا) وكل المسارات موجهة إلى صندوق مؤقت
    (لا كتابة داخل شجرة المستودع) — خط الأساس (لا مؤشر سابق) مع التزام اصطناعي
    واحد يحمل ملفًا معرفيًا فيولّد digest كاملًا بتذييله. أي استثناء داخل البنّاء
    نفسه يُعاد كفشل مغلَق (يفشل هذا الفحص لا ينجح زائفًا) — يعيد (rc, digest_text, run_error).
    """
    fake_sha = "f" * 40

    def fake_api_get(url):
        if "/commits?" in url:  # نقطة جرد الالتزامات (الأحدث أولًا)
            return [{
                "sha": fake_sha,
                "commit": {
                    "committer": {"date": "2026-12-08T00:00:00Z"},
                    "message": "إثبات سلوكي — بيانات اصطناعية بلا شبكة",
                },
            }]
        return {"files": [{"filename": "docs/behavioural-proof.md", "status": "modified"}]}

    mon = load_monitor()  # نسخة نظيفة للتشغيل السلوكي فقط
    with tempfile.TemporaryDirectory() as tmp:
        box = Path(tmp)
        mon.ROOT = box
        mon.STATE_PATH = box / "state.json"
        mon.DIGESTS_DIR = box / "digests"
        mon.INBOX_DIR = box / "inbox"
        mon.STATE_PATH.write_text('{"last_seen_sha": null}\n', encoding="utf-8")
        mon.api_get = fake_api_get
        try:
            rc = mon.main()
            digests = sorted(mon.DIGESTS_DIR.glob("*.md"))
            text = digests[0].read_text(encoding="utf-8") if digests else None
            return rc, text, None
        except Exception as e:  # خلل في البنّاء نفسه = فشل مغلق لهذا الفحص
            return None, None, e


def main():
    print("== دفعة 37: فحص اتساق نص حالة اللقطات في المراقب C1 (قراءة-فقط + إثبات سلوكي) ==")

    mon = load_monitor()
    note = getattr(mon, "SNAPSHOTS_STATUS_NOTE", "")
    src = open(MONITOR_PATH, encoding="utf-8").read()
    doc = mon.__doc__ or ""
    wf = open(WORKFLOW_PATH, encoding="utf-8").read()

    # الإثبات السلوكي: البنّاء نفسه (main) يعمل بيانات اصطناعية داخل صندوق مؤقت —
    # التذييل المولَّد فعليًا هو مصدر الحقيقة للتطابق حرفيًا وكسطر واحد.
    rc, digest_text, run_error = render_digest_footer()
    rendered_ok = rc == 0 and digest_text is not None and run_error is None
    digest_lines = digest_text.split("\n") if digest_text else []
    footer_idx = digest_lines.index("## حدود هذا التشغيل") if "## حدود هذا التشغيل" in digest_lines else -1
    note_idx = digest_lines.index(note) if note in digest_lines else -1

    t37_1_detail = ("الثابت مفقود/فارغ أو يحمل فاصل أسطر أو التذييل المولَّد لا يحمله سطرًا واحدًا "
                    "مطابقًا حرفيًا (تشغيل البنّاء: "
                    + (f"فشل مغلَق — {run_error!r}" if run_error is not None else "انتهى rc=0")
                    + ")")

    check("T37-1 الثابت SNAPSHOTS_STATUS_NOTE موجود غير فارغ (str) وخالٍ من فواصل الأسطر (سطر واحد) ويُطبع فعليًا في تذييل الـdigest المولَّد كسطر واحد مطابق حرفيًا (تشغيل سلوكي للبنّاء)",
          isinstance(note, str) and len(note.strip()) > 0
          and "\n" not in note and "\r" not in note and len(note.splitlines()) == 1
          and rendered_ok and digest_lines.count(note) == 1,
          t37_1_detail)

    check("T37-2 النص يوثق صدور D-15 بتاريخه 2026-12-07 وبجهة إصداره (دفعة 36) — قرار صادر لا «بانتظار»",
          "D-15 صادر" in note and "2026-12-07" in note and "دفعة 36" in note,
          "التوثيق الناقص للصدور")

    check("T37-3 النص يوثق تقييد التفعيل بالمرحلة 4 بعد نجاح الجلسة العلاجية (الترتيب المعتمد محفوظ)",
          "المرحلة 4" in note and "الجلسة العلاجية" in note and "نجاح" in note,
          "غياب تقييد التفعيل بالمرحلة 4")

    check("T37-4 النص يوثق آلية التفعيل الملزمة: قارئ فاشل-مغلق القائمة + توكن قراءة-فقط من المالك لا يخزن أبدًا",
          "فاشل-مغلق" in note and "توكن قراءة-فقط" in note and "لا يخزن" in note,
          "غياب آلية القارئ/التوكن")

    check("T37-5 (سلبي) النص لا يحمل أي صيغة «بانتظار» إزاء D-15 — الارتداد المتقادم محظور",
          "بانتظار" not in note,
          "عودة صيغة «بانتظار» المتقادمة")

    # إثبات AST: الاستدعاء كود منفَّذ فعليًا (ast.Call) لا سطر نص/تعليق يطابق البحث الحرفي
    ast_ok = False
    try:
        for node in ast.walk(ast.parse(src)):
            if (isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute) and node.func.attr == "append"
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "lines"
                    and len(node.args) == 1 and isinstance(node.args[0], ast.Name)
                    and node.args[0].id == "SNAPSHOTS_STATUS_NOTE"):
                ast_ok = True
    except SyntaxError:
        ast_ok = False
    check("T37-6 بنّاء digest يرسم الحالة من الثابت حصرًا: استدعاء حقيقي lines.append(SNAPSHOTS_STATUS_NOTE) مُثبت بشجرة AST (كود منفذ لا تعليق) والتذييل المولَّد فعليًا يحمل الثابت داخل قسم «حدود هذا التشغيل» بلا العبارة المتقادمة في أي سطر",
          ast_ok
          and "lines.append(SNAPSHOTS_STATUS_NOTE)" in src
          and "بانتظار تأكيد القائمة البيضاء" not in src
          and rendered_ok and footer_idx != -1 and note_idx > footer_idx
          and "بانتظار تأكيد القائمة البيضاء" not in digest_text,
          "التذييل لا يُرسم من الثابت (لا استدعاء AST) أو التذييل المولَّد لا يحمله في القسم الصحيح أو بقايا العبارة المتقادمة"
          + (f" أو تشغيل البنّاء فشل مغلَقًا — {run_error!r}" if run_error is not None else ""))

    check("T37-7 ترويسة السكربت (docstring) توثق الحقيقة نفسها: صدور D-15 بتاريخه وتقييد التفعيل — بلا صيغة متقادمة",
          "D-15 صادر 2026-12-07" in doc and "المرحلة 4" in doc and "بانتظار قرار D-15" not in doc,
          "الترويسة متقادمة أو ناقصة")

    # T37-8 — إثبات الترتيب والحصانة فعليًا من YAML المفكوك حصرًا — نفس الدالة
    # التي تُختبر بالطفرات في scripts/test_c1_workflow_gate_mutations.py (مصدر واحد
    # للحقيقة): فالحارس (هذا الفحص) يسبق المراقب في نفس الوظيفة، ولا يمكن تخطيه
    # (لا أي if) ولا تجاهل فشله (لا continue-on-error ولا بنية شل تلتف على أمر
    # الاختبار القانوني الواحد)، ولا صيغة شرطية على المراقب يمكن أن تتجاوز فشل
    # الحارس، ولا أي تشغيل إضافي لسكربت المراقب في أي خطوة من أي وظيفة من السير
    # (يمس كل خطوات كل الوظائف بما فيها وظيفة الحارس نفسها — خطوة واحدة حصرًا) —
    # فخروج هذا الفحص برمز 1 يوقف الوظيفة قبل وصولها إلى المراقب ولا هروب بنسخة
    # موازية أو لاحقة في وظيفة مستقلة ولا تكرار داخل وظيفة الحارس نفسها.
    wf_ok, wf_detail = verify_workflow_gate(wf)

    check("T37-8 سير المراقب يشغّل هذا الفحص قبل المراقب فعليًا وبلا أي صيغة التفاف على فشله ولا أي هروب بنسخة إضافية في أي وظيفة أو بتكرار داخل وظيفة الحارس نفسها: خطوة الحارس قبل خطوة المراقب في نفس الوظيفة (YAML مفكوك) + الحارس بلا أي if (لا يمكن تخطيه بشرط) + لا continue-on-error على الحارس ولا على وظيفته + أمر الحارس هو الأمر القانوني الواحد حرفيًا بلا بنية شل تلتف على رمز خروج أمر الاختبار (لا || ولا | ولا & ولا ; ولا ! ولا سطر ثانٍ ولا shell مخصص) + خطوة المراقب بلا أي if (لا صيغة شرطية تتجاوز فشل الحارس) + لا أي تشغيل إضافي لسكربت المراقب في أي خطوة من أي وظيفة (الفحص يمس كل خطوات كل الوظائف بما فيها وظيفة الحارس نفسها — المسموح خطوة واحدة حصرًا تشغّل سكربت المراقب في السير كله: وظيفة مستقلة بneeds أو بدونه وبif بأي صيغة أو بلا شرط تُرفض، وتكرار داخل وظيفة الحارس نفسها — بلا شرط أو نسخة ثانية بalways() — يُرفض أيضًا، حتى مع بقاء الخطوة الأصلية سليمة) + السير YAML سليم وتعليقه لا يقول «قبل قرار D-15» بعد صدوره",
          wf_ok, wf_detail)

    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    if FAIL:
        for f in FAIL:
            print("  FAIL:", f)
        sys.exit(1)


if __name__ == "__main__":
    main()
