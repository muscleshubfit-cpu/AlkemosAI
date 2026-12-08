#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص اتساق نص حالة لقطات المحتوى في المراقب C1 — دفعة 37 (تصحيح اتساق دائم)
+ مراجعة تصحيحية محدودة (2026-12-08 — بعد الالتزام e08a9f6): ترقية T37-1 وT37-6 وT37-8
من «بحث عن نصوص» إلى «إثبات سلوك فعلي» بلا خفض أي معيار — العدد ثمانية فحوص كما هو.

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
T37-8  سير المراقب يشغّل هذا الفحص قبل المراقب **فعليًا**: ترتيب الخطوات مقروء من
       YAML المفكوك (خطوة الحارس قبل خطوة المراقب في نفس الوظيفة، وبلا شرط تخطٍّ
       `if: always()`/`if: failure()` يلتف على فشل الحارس — ففشل الحارس يوقف الوظيفة
       قبل المراقب) + السير سليم YAML وتعليقه لا يقول «قبل قرار D-15» بعد صدوره.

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

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail and not cond else ""))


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

    # T37-8 — إثبات الترتيب فعليًا: فك YAML وقراءة خطوات الوظيفة بالترتيب،
    # فالحارس (هذا الفحص) يجب أن يسبق خطوة المراقب في نفس الوظيفة، وبلا شرط
    # تخطٍّ (if: always()/failure()) يلتف على فشله — فخروج هذا الفحص برمز 1
    # يوقف الوظيفة قبل وصولها إلى المراقب (سلوك GHA الافتراضي).
    try:
        wf_data = yaml.safe_load(wf)
        yaml_ok = isinstance(wf_data, dict)
    except Exception:
        wf_data, yaml_ok = None, False

    guard_idx = monitor_idx = None
    monitor_step = {}
    if yaml_ok:
        for job in wf_data.get("jobs", {}).values():
            steps = job.get("steps") or []
            g = next((i for i, s in enumerate(steps)
                      if "test_c1_monitor_status_note.py" in str(s.get("run") or "")), None)
            m = next((i for i, s in enumerate(steps)
                      if "c1_primary_source_monitor.py" in str(s.get("run") or "")), None)
            if g is not None and m is not None:
                guard_idx, monitor_idx, monitor_step = g, m, steps[m]
                break
    bypass = str(monitor_step.get("if") or "").strip().lower() in ("always()", "failure()")

    check("T37-8 سير المراقب يشغّل هذا الفحص قبل المراقب فعليًا: ترتيب الخطوات مقروء من YAML المفكوك (خطوة الحارس قبل خطوة المراقب في نفس الوظيفة وبلا شرط تخطٍّ if: always()/failure() — ففشل الحارس يوقف الوظيفة قبل المراقب) والسير YAML سليم وتعليقه لا يقول «قبل قرار D-15» بعد صدوره",
          yaml_ok and guard_idx is not None and monitor_idx is not None
          and guard_idx < monitor_idx and not bypass and "قبل قرار D-15" not in wf,
          f"خطوة الحارس قبل المراقب غير مثبتة (guard={guard_idx}, monitor={monitor_idx}, bypass={bypass}) أو سير غير سليم أو تعليق متقادم")

    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    if FAIL:
        for f in FAIL:
            print("  FAIL:", f)
        sys.exit(1)


if __name__ == "__main__":
    main()
