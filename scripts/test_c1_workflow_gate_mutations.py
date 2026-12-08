#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبار طفرات لبوابة سير المراقب C1 (منطق T37-8) — المراجعة التصحيحية المحدودة الثانية للدفعة 37
+ المراجعة التصحيحية المحدودة الثالثة (2026-12-08 مساءً متأخرًا — بعد الالتزام 8567950):
سدّ النقص المتبقي — الحالة 5 (تشغيل إضافي للمراقب خارج وظيفة الحارس مع بقاء
الوظيفة الأصلية سليمة) بشقيها المأمورين + شاهد مضاد ثانٍ (وظيفة بريئة لا تُرفض).
+ المراجعة التصحيحية المحدودة الرابعة (2026-12-09 — بعد الالتزام b6d330b):
سدّ النقص المتبقي الأخير — الحالة 6 (تشغيل إضافي للمراقب داخل وظيفة الحارس
نفسها مع بقاء الخطوة الأصلية سليمة) بشقيها المأمورين + شاهد مضاد ثالث (خطوة
بريئة داخل وظيفة الحارس نفسها لا تُرفض).

يشغّل دالة الحارس نفسها (scripts/test_c1_monitor_status_note.py::verify_workflow_gate —
مصدر واحد للحقيقة لا نسخة ثانية) على نسخ معدولة معزولة في الذاكرة من سير المراقب
الحقيقي (.github/workflows/c1-primary-source-monitor.yml) ويثبت أن كل طفرة من طفرات
الحالات الست المأمورة بقلبها فشلًا مغلقًا — والسليم الحقيقي يمر (شاهد مضاد
للإيجابيات الزائفة). المنهج هو نفسه عرف المستودع في scripts/test_gk_gate_mutations.py
(دفعة 9): طفرة → الفحص يجب أن يرفضها، والسليم يجب أن يعبر بصفر أخطاء.

الحالات الست المأمورة (أمر المالك — كل طفرة يجب أن تُكتشف):
  الحالة 1 (تخطي خطوة الحارس بشرط if):            M1 · M2
  الحالة 2 (continue-on-error للحارس):            M3 · M4
  الحالة 3 (تجاهل فشل أمر الاختبار داخل الحارس):  M5 .. M12
  الحالة 4 (المراقب بعد فشل الحارس بأي صيغة
            شرطية تتجاوز الفشل):                    M13 .. M19
  الحالة 5 (تشغيل إضافي للمراقب خارج وظيفة الحارس
            والوظيفة الأصلية سليمة):                M21 · M22
  الحالة 6 (تشغيل إضافي للمراقب داخل وظيفة الحارس
            نفسها والخطوة الأصلية سليمة):          M23 · M24
  برهان استمرار المعيار القائم (الترتيب):          M20

قبل التحصين (عند الالتزام 4d98b13) كانت هذه الطفرات كلها — ما عدا M14 النصية
الحرفية وبعض صيغ الترتيب — تعبر خضراء زائفة: الفحص القديم لم يقرأ if الحارس
إطلاقًا، ولم يقرأ continue-on-error إطلاقًا، ولم يقرأ نص أمر الحارس إطلاقًا،
وقراءة التفاف المراقب كانت مطابقة حرفية لسطرين اثنين فقط («always()» و«failure()»
بلا أقواس قالبية) — فكانت ${{ always() }} وcancelled() و!success() والصيغ
المركّبة وsteps.*.outcome كلها تفلت.

وقبل هذا التحصين الثالث (عند الالتزام 8567950) كانت طفرتا الحالة 5 كلتاهما تعبران
خضراء زائفة أيضًا: الفحص كان يمس وظيفة الحارس وحدها فحسب — فما دامت الوظيفة
الأصلية (الحارس ثم المراقب) سليمة، كانت أي نسخة إضافية من المراقب في وظيفة
مستقلة (موازية بلا حارس، أو لاحقة بneeds + if:always تتجاوز فشل وظيفة الحارس)
تعبر البوابة — والمسح الجديد يمس كل وظائف وخطوات السير ويرفضها.

وقبل هذا التحصين الرابع (عند الالتزام b6d330b) كانت طفرتا الحالة 6 كلتاهما
تعبران خضراء زائفة أيضًا: الفحص عند b6d330b كان يتجاهل بقية خطوات وظيفة
الحارس عند البحث عن تشغيل إضافي للمراقب (الحلقة تمس الوظائف الأخرى فقط:
«if other_name == job_label: continue») ويفحص أول خطوة مراقب فقط
(next() لا تلتقط الثانية) — فتكرار خطوة المراقب داخل وظيفة الحارس نفسها
(بلا شرط أو بنسخة ثانية بalways()) كان يعبر خضراء زائفة مع بقاء الخطوة
الأصلية سليمة. المسح الجديد يمس كل خطوات كل الوظائف (بما فيها وظيفة الحارس
نفسها) ويرفض أي تشغيل إضافي لسكربت المراقب أينما كان: المسموح خطوة واحدة
حصرًا تشغّل سكربت المراقب في السير كله.

قراءة-فقط: السير الحقيقي يُقرأ ولا يُكتب — كل طفرة على deepcopy في الذاكرة ثم
yaml.safe_dump إلى نص يُفك من جديد تمامًا كما يفك الفحص السير الحقيقي —
بلا شبكة · بلا كتابة في شجرة المستودع · بلا أسرار (R-35).
"""
import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from scripts.test_c1_monitor_status_note import verify_workflow_gate  # noqa: E402

import yaml  # noqa: E402

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
WORKFLOW_PATH = os.path.join(ROOT, ".github", "workflows", "c1-primary-source-monitor.yml")


def find_pair(data):
    """إيجاد الوظيفة التي تحوي خطوة الحارس وخطوة المراقب معًا — (job, g_idx, m_idx)."""
    for job in (data.get("jobs") or {}).values():
        if not isinstance(job, dict):
            continue
        steps = job.get("steps") or []
        g = next((i for i, s in enumerate(steps)
                  if isinstance(s, dict) and "test_c1_monitor_status_note.py" in str(s.get("run") or "")), None)
        m = next((i for i, s in enumerate(steps)
                  if isinstance(s, dict) and "c1_primary_source_monitor.py" in str(s.get("run") or "")), None)
        if g is not None and m is not None:
            return job, g, m
    return None, None, None


# ── الحالة 1: تخطي خطوة الحارس بشرط if ──

def m1_guard_if_false(d):
    job, g, _ = find_pair(d)
    job["steps"][g]["if"] = False  # تخطٍّ مطلق للحارس


def m2_guard_if_event(d):
    job, g, _ = find_pair(d)
    job["steps"][g]["if"] = "github.event_name == 'schedule'"  # تخطٍّ مشروط: يدويًا يعمل المراقب بلا حارس


# ── الحالة 2: continue-on-error للحارس ──

def m3_guard_step_coe(d):
    job, g, _ = find_pair(d)
    job["steps"][g]["continue-on-error"] = True  # فشل الحارس يُتجاهل وتكمل الوظيفة


def m4_guard_job_coe(d):
    job, _, _ = find_pair(d)
    job["continue-on-error"] = True  # وظيفة الحارس نفسها تُعلَّن ناجحة مهما فشلت


# ── الحالة 3: تجاهل فشل أمر الاختبار داخل خطوة الحارس ──

def m5_or_true(d):
    job, g, _ = find_pair(d)
    job["steps"][g]["run"] += " || true"


def m6_or_exit0(d):
    job, g, _ = find_pair(d)
    job["steps"][g]["run"] += " || exit 0"


def m7_pipe_true(d):
    job, g, _ = find_pair(d)
    job["steps"][g]["run"] += " | true"  # رمز الخروج من آخر عنصر في الأنبوب


def m8_seq_true(d):
    job, g, _ = find_pair(d)
    job["steps"][g]["run"] += " ; true"  # آخر جملة هي التي تحدد رمز الخروج


def m9_set_plus_e_true(d):
    job, g, _ = find_pair(d)
    job["steps"][g]["run"] = "set +e\n" + str(job["steps"][g]["run"]) + "\ntrue"  # تعطيل errexit + سطر ختامي ناجح


def m10_negation(d):
    job, g, _ = find_pair(d)
    job["steps"][g]["run"] = "! " + str(job["steps"][g]["run"])  # نتيج الفشل يقلب نجاحًا


def m11_shell_cat(d):
    job, g, _ = find_pair(d)
    job["steps"][g]["shell"] = "cat {0}"  # السكربت يُقرأ ولا يُنفَّذ — قناع كامل


def m12_defaults_shell_cat(d):
    d["defaults"] = {"run": {"shell": "cat {0}"}}  # قناع محيطي على كل خطوات run في السير


# ── الحالة 4: تشغيل المراقب بعد فشل الحارس بصيغة شرطية تتجاوز الفشل ──

def m13_monitor_always_templated(d):
    job, _, m = find_pair(d)
    job["steps"][m]["if"] = "${{ always() }}"  # الصيغة التي كانت تفلت من المطابقة الحرفية القديمة


def m14_monitor_failure_bare(d):
    job, _, m = find_pair(d)
    job["steps"][m]["if"] = "failure()"


def m15_monitor_cancelled(d):
    job, _, m = find_pair(d)
    job["steps"][m]["if"] = "${{ cancelled() }}"


def m16_monitor_not_success(d):
    job, _, m = find_pair(d)
    job["steps"][m]["if"] = "${{ !success() }}"


def m17_monitor_composed(d):
    job, _, m = find_pair(d)
    job["steps"][m]["if"] = "${{ always() && github.event_name == 'schedule' }}"  # صيغة مركّبة


def m18_monitor_steps_outcome(d):
    job, g, m = find_pair(d)
    job["steps"][g]["id"] = "guard"
    job["steps"][m]["if"] = "${{ steps.guard.outcome == 'failure' }}"  # الالتفاف عبر نتيجة خطوة الحارس نفسها


def m19_monitor_own_job_always(d):
    job, _, m = find_pair(d)
    monitor_step = job["steps"].pop(m)  # فصل المراقب في وظيفة مستقلة تعمل دائمًا
    d["jobs"]["watch-after"] = {
        "runs-on": "ubuntu-latest",
        "needs": ["watch"],
        "if": "${{ always() }}",
        "steps": [monitor_step],
    }


# ── الحالة 5: تشغيل إضافي للمراقب خارج وظيفة الحارس (الوظيفة الأصلية سليمة) ──

def m21_monitor_duplicate_independent_job(d):
    job, _, m = find_pair(d)
    extra = copy.deepcopy(job["steps"][m])  # نسخة إضافية مع إبقاء المراقب الأصلي في وظيفة الحارس
    extra["name"] = "نسخة إضافية من المراقب في وظيفة مستقلة (بلا حارس)"
    d["jobs"]["watch-extra-parallel"] = {
        "runs-on": "ubuntu-latest",
        "steps": [extra],
    }


def m22_monitor_duplicate_always_after_guard_failure(d):
    job, _, m = find_pair(d)
    extra = copy.deepcopy(job["steps"][m])
    extra["name"] = "نسخة إضافية من المراقب تعمل دائمًا ولو فشلت وظيفة الحارس"
    d["jobs"]["watch-extra-always"] = {
        "runs-on": "ubuntu-latest",
        "needs": ["watch"],
        "if": "${{ always() }}",
        "steps": [extra],
    }


# ── الحالة 6: تشغيل إضافي للمراقب داخل وظيفة الحارس نفسها (الخطوة الأصلية سليمة) ──


def m23_monitor_duplicate_inside_guard_job(d):
    job, _, m = find_pair(d)
    extra = copy.deepcopy(job["steps"][m])  # تكرار داخل وظيفة الحارس نفسها مع إبقاء الأصلية
    extra["name"] = "نسخة إضافية من خطوة المراقب داخل وظيفة الحارس نفسها (بلا شرط)"
    job["steps"].insert(m + 1, extra)


def m24_monitor_second_step_always_inside_guard_job(d):
    job, _, m = find_pair(d)
    extra = copy.deepcopy(job["steps"][m])
    extra["name"] = "خطوة مراقب ثانية بشرط always() داخل الوظيفة نفسها"
    extra["if"] = "${{ always() }}"  # نسخة ثانية داخل الوظيفة نفسها تتجاوز فشل الحارس
    job["steps"].insert(m + 1, extra)


# ── برهان استمرار المعيار القائم: الترتيب ──

def m20_reverse_order(d):
    job, g, m = find_pair(d)
    steps = job["steps"]
    steps[g], steps[m] = steps[m], steps[g]  # المراقب قبل الحارس


MUTATIONS = [
    ("الحالة 1 — تخطي خطوة الحارس بشرط if", [
        ("M1 if:false على خطوة الحارس (تخطٍّ مطلق)", m1_guard_if_false),
        ("M2 if:github.event_name=='schedule' على خطوة الحارس (تخطٍّ مشروط — يدويًا بلا حارس)", m2_guard_if_event),
    ]),
    ("الحالة 2 — continue-on-error للحارس", [
        ("M3 continue-on-error:true على خطوة الحارس", m3_guard_step_coe),
        ("M4 continue-on-error:true على وظيفة الحارس", m4_guard_job_coe),
    ]),
    ("الحالة 3 — تجاهل فشل أمر الاختبار داخل خطوة الحارس", [
        ("M5 أمر الحارس + «|| true»", m5_or_true),
        ("M6 أمر الحارس + «|| exit 0»", m6_or_exit0),
        ("M7 أمر الحارس + «| true» (رمز الخروج من آخر عنصر أنبوب)", m7_pipe_true),
        ("M8 أمر الحارس + «; true» (آخر جملة تحدد رمز الخروج)", m8_seq_true),
        ("M9 «set +e» + أمر الحارس + سطر «true» ختامي", m9_set_plus_e_true),
        ("M10 «! » نفي نتيجة أمر الحارس (الفشل يُقلب نجاحًا)", m10_negation),
        ("M11 shell:«cat {0}» على خطوة الحارس (السكربت يُقرأ ولا يُنفَّذ)", m11_shell_cat),
        ("M12 defaults.run.shell:«cat {0}» على مستوى السير (قناع محيطي)", m12_defaults_shell_cat),
    ]),
    ("الحالة 4 — تشغيل المراقب بعد فشل الحارس بصيغة شرطية تتجاوز الفشل", [
        ("M13 if:«${{ always() }}» على خطوة المراقب (كانت تفلت من المطابقة الحرفية)", m13_monitor_always_templated),
        ("M14 if:«failure()» على خطوة المراقب", m14_monitor_failure_bare),
        ("M15 if:«${{ cancelled() }}» على خطوة المراقب", m15_monitor_cancelled),
        ("M16 if:«${{ !success() }}» على خطوة المراقب", m16_monitor_not_success),
        ("M17 if مركّبة «${{ always() && github.event_name == 'schedule' }}» على خطوة المراقب", m17_monitor_composed),
        ("M18 if:«${{ steps.guard.outcome == 'failure' }}» + id للحارس (التفاف عبر نتيجة الخطوة نفسها)", m18_monitor_steps_outcome),
        ("M19 فصل المراقب في وظيفة مستقلة needs+if:always (بلا نفس الوظيفة)", m19_monitor_own_job_always),
    ]),
    ("الحالة 5 — تشغيل إضافي للمراقب خارج وظيفة الحارس (الوظيفة الأصلية سليمة)", [
        ("M21 تكرار خطوة المراقب في وظيفة مستقلة (موازية بلا needs ولا if) مع إبقاء المراقب الأصلي في وظيفة الحارس", m21_monitor_duplicate_independent_job),
        ("M22 تشغيل النسخة الإضافية بشرط always() وبعد فشل وظيفة الحارس (وظيفة مستقلة needs + if: ${{ always() }})", m22_monitor_duplicate_always_after_guard_failure),
    ]),
    ("الحالة 6 — تشغيل إضافي للمراقب داخل وظيفة الحارس نفسها (الخطوة الأصلية سليمة)", [
        ("M23 تكرار خطوة المراقب داخل وظيفة الحارس نفسها مع إبقاء الخطوة الأصلية (بلا شرط)", m23_monitor_duplicate_inside_guard_job),
        ("M24 خطوة مراقب ثانية بشرط always() داخل الوظيفة نفسها (مع إبقاء الخطوة الأصلية)", m24_monitor_second_step_always_inside_guard_job),
    ]),
    ("برهان استمرار المعيار القائم — الترتيب", [
        ("M20 عكس ترتيب خطوتي الحارس والمراقب (المراقب أولًا)", m20_reverse_order),
    ]),
]


def main():
    real_text = open(WORKFLOW_PATH, encoding="utf-8").read()
    base = yaml.safe_load(real_text)

    print("== طفرات بوابة سير المراقب C1 (منطق T37-8) — المراجعة التصحيحية الرابعة للدفعة 37 ==")
    print("المنهج: دالة الحارس نفسها (verify_workflow_gate) تُشغَّل على نسخ معدولة معزولة في الذاكرة\n")

    # الشاهد المضاد للإيجابيات الزائفة: السير الحقيقي السليم يجب أن يمر
    ok, detail = verify_workflow_gate(real_text)
    control_ok = ok
    print(f"[{'PASS' if control_ok else 'FAIL'}] الشاهد الأول: السير الحقيقي السليم يعبر البوابة (لا إيجابيات زائفة)"
          + ("" if control_ok else f" — {detail}"))
    if not control_ok:
        return 1

    # الشاهد المضاد الثاني (المراجعة الثالثة): وظيفة إضافية بريئة (لا تشغّل المراقب)
    # لا تُرفض — المسح الجديد يمس كل الوظائف والخطوات لكنه لا يصيب إلا تشغيل سكربت
    # المراقب خارج وظيفة الحارس، فلا يتحول إلى رفض أعمى لأي وظيفة إضافية.
    d_extra = copy.deepcopy(base)
    d_extra["jobs"]["innocent-extra-job"] = {
        "runs-on": "ubuntu-latest",
        "steps": [{"name": "خطوة بريئة لا صلة لها بالمراقب", "run": "echo سير نظيف"}],
    }
    ok_extra, detail_extra = verify_workflow_gate(
        yaml.safe_dump(d_extra, allow_unicode=True, sort_keys=False))
    control2_ok = ok_extra
    print(f"[{'PASS' if control2_ok else 'FAIL'}] الشاهد الثاني: وظيفة إضافية بريئة (لا تشغّل المراقب) تعبر البوابة — المسح لا يصيب إلا تشغيل سكربت المراقب، لا كل وظيفة إضافية"
          + ("" if control2_ok else f" — {detail_extra}"))
    if not control2_ok:
        return 1

    # الشاهد المضاد الثالث (المراجعة الرابعة): خطوة بريئة إضافية داخل وظيفة الحارس
    # نفسها (بعد خطوة المراقب الأصلية) لا تُرفض — المسح الجديد يمس كل خطوات كل
    # الوظائف لكنه لا يصيب إلا تشغيل سكربت المراقب (خطوة واحدة حصرًا للمراقب — لا
    # خطوة واحدة حصرًا لكل الخطوات)، فلا يتحول إلى رفض أعمى لأي خطوة إضافية داخل
    # وظيفة الحارس نفسها.
    d_injob = copy.deepcopy(base)
    job_i, _, m_i = find_pair(d_injob)
    job_i["steps"].insert(m_i + 1, {
        "name": "خطوة بريئة إضافية داخل وظيفة الحارس (لا تشغّل المراقب)",
        "run": "echo سير نظيف — خطوة بريئة داخل وظيفة الحارس",
    })
    ok_injob, detail_injob = verify_workflow_gate(
        yaml.safe_dump(d_injob, allow_unicode=True, sort_keys=False))
    control3_ok = ok_injob
    print(f"[{'PASS' if control3_ok else 'FAIL'}] الشاهد الثالث: خطوة بريئة إضافية داخل وظيفة الحارس نفسها (بعد المراقب الأصلي ولا تشغّل سكربته) تعبر البوابة — المسح يصيب فقط تشغيل سكربت المراقب لا كل خطوة إضافية داخل الوظيفة"
          + ("" if control3_ok else f" — {detail_injob}"))
    if not control3_ok:
        return 1

    results = []
    for case_name, mutations in MUTATIONS:
        print(f"\n── {case_name} ──")
        for mname, fn in mutations:
            d = copy.deepcopy(base)
            fn(d)
            text = yaml.safe_dump(d, allow_unicode=True, sort_keys=False)
            ok2, detail2 = verify_workflow_gate(text)
            detected = (ok2 is False) and bool(str(detail2).strip())
            results.append((mname, detected))
            reason = str(detail2).split("؛")[0].strip() if detected else "الطفرة عبرت البوابة خضراء زائفة!"
            print(f"  [{'PASS' if detected else 'FAIL'}] {mname} — السبب: {reason}")

    total = len(results)
    detected_n = sum(1 for _, okk in results if okk)
    print(f"\n== الخلاصة: الشواهد الثلاثة السليمة مرّت · {detected_n}/{total} طفرة اكتُشفت ==")
    for mname, okk in results:
        if not okk:
            print("  طفرة تفلت:", mname)
    return 0 if detected_n == total else 1


if __name__ == "__main__":
    sys.exit(main())
