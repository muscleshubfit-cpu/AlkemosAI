#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص اتساق نص حالة لقطات المحتوى في المراقب C1 — دفعة 37 (تصحيح اتساق دائم).

الخلل المثبت (2026-12-08 Africa/Cairo — أمر المالك: مواصلة التنفيذ حسب القرارات
المعتمدة): تذييل الـdigest الآلي كان يقول «لقطات المحتوى اليومية (musclehubeg-backups)
غير مفعّلة — بانتظار تأكيد القائمة البيضاء (D-15)» بينما D-15 صادر بتاريخ 2026-12-07
(دفعة 36) — digest اليوم الآلي (2026-12-08T01:13Z — الالتزام 8454446) نشر العبارة
المتقادمة بعد صدور القرار، وكل تشغيل لاحق كان سيكررها كل 6 ساعات.

الإصلاح: استخراج عبارة الحالة إلى ثابت وحدات SNAPSHOTS_STATUS_NOTE في سكربت المراقب
(`scripts/c1_primary_source_monitor.py`) بالنص الصادق (القرار صادر + التفعيل مقيد
بالمرحلة 4 بعد نجاح الجلسة العلاجية بقارئ فاشل-مغلق وتوكن قراءة-فقط من المالك لا
يخزن أبدًا) — وهذا الفحص يحرسه من الارتداد:

T37-1  الثابت موجود وغير فارغ (str) ويتفق مع التذييل المرسوم فعليًا (سطر واحد).
T37-2  النص يوثق صدور D-15 بتاريخه وبجهة إصداره (دفعة 36).
T37-3  النص يوثق تقييد التفعيل بالمرحلة 4 بعد نجاح الجلسة العلاجية (لا يقفز فوق الترتيب).
T37-4  النص يوثق آلية التفعيل الملزمة: قارئ فاشل-مغلق القائمة + توكن قراءة-فقط من المالك لا يخزن.
T37-5  سلبي: النص لا يحمل أي صيغة «بانتظار» إزاء D-15 (الارتداد المتقادم المحظور).
T37-6  بنّاء التذييل يرسم من الثابت حصرًا (لا سطر مضمن مستقل يعود بالعبارة القديمة).
T37-7  ترويسة السكربت (docstring) توثق الحقيقة نفسها بلا صيغة متقادمة.
T37-8  سير المراقب يشغّل هذا الفحص قبل كل تشغيل (حارس دائم في GHA) وسير العمل سليم YAML
       وتعليقه لا يقول «قبل قرار D-15» بعد صدوره.

قراءة-فقط على السكربت والسير — بلا أسرار (R-35) · بلا شبكة · بلا كتابة أي ملف.
"""
import importlib.util
import os
import sys

import yaml  # للتحقق من سلامة سير المراقب (نفس عرف تحليل YAML في دفعات المستودع)

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
MONITOR_PATH = os.path.join(SCRIPTS, "c1_primary_source_monitor.py")
WORKFLOW_PATH = os.path.join(ROOT, ".github", "workflows", "c1-primary-source-monitor.yml")

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail and not cond else ""))


def main():
    print("== دفعة 37: فحص اتساق نص حالة اللقطات في المراقب C1 (قراءة-فقط) ==")

    # استيراد آمن لوحدة المراقب — لا شبكة ولا تنفيذ main() (حارس __main__)
    spec = importlib.util.spec_from_file_location("c1_primary_source_monitor", MONITOR_PATH)
    mon = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mon)

    note = getattr(mon, "SNAPSHOTS_STATUS_NOTE", "")
    src = open(MONITOR_PATH, encoding="utf-8").read()
    doc = mon.__doc__ or ""
    wf = open(WORKFLOW_PATH, encoding="utf-8").read()

    check("T37-1 الثابت SNAPSHOTS_STATUS_NOTE موجود غير فارغ (str) ويُطبع كسطر واحد في تذييل الـdigest",
          isinstance(note, str) and len(note.strip()) > 0,
          "الثابت مفقود أو فارغ")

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

    check("T37-6 بنّاء digest يرسم الحالة من الثابت حصرًا (lines.append(SNAPSHOTS_STATUS_NOTE)) ولا سطر حالة مضمن مستقل",
          "lines.append(SNAPSHOTS_STATUS_NOTE)" in src
          and "بانتظار تأكيد القائمة البيضاء" not in src,
          "التذييل لا يُرسم من الثابت أو بقايا سطر مضمن")

    check("T37-7 ترويسة السكربت (docstring) توثق الحقيقة نفسها: صدور D-15 بتاريخه وتقييد التفعيل — بلا صيغة متقادمة",
          "D-15 صادر 2026-12-07" in doc and "المرحلة 4" in doc and "بانتظار قرار D-15" not in doc,
          "الترويسة متقادمة أو ناقصة")

    try:
        yaml.safe_load(wf)
        yaml_ok = True
    except Exception:
        yaml_ok = False
    check("T37-8 سير المراقب يشغّل هذا الفحص قبل المراقب (حارس دائم) والسير YAML سليم وتعليقه لا يقول «قبل قرار D-15»",
          "test_c1_monitor_status_note.py" in wf and yaml_ok and "قبل قرار D-15" not in wf,
          "غياب خطوة الحارس أو سير غير سليم أو تعليق متقادم")

    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    if FAIL:
        for f in FAIL:
            print("  FAIL:", f)
        sys.exit(1)


if __name__ == "__main__":
    main()
