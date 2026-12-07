#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات مزيج v0.2 — كاشفات تكرار الانحدار وبوابة الجاهزية (دفعة 35).

هذه هي البوابة الدائمة لمزيج v0.2 (خطة الدفعة 34 §6-أ/§6-ج — المرحلة 1):
كل اختبار هنا يكشف انحدارًا مثبتًا من الدفعة 32 أو يحمي شرط جاهزية للجلسة
العلاجية — الجلسة لا تُطلق إلا والكل أخضر:

  1. حقن think=\"\" (علّة الدفعة 32 رقم 2): لا سجل بthink فارغ + محاكاة مسار
     التدريب الفعلي (ensure_thinking_fields من عدّاء البطارية) تثبت أن تفكير
     v0.2 يبقى حيًّا ولا يُفرَّغ.
  2. انحياز العينة (علّة رقم 1): سقف الفئة 40% + النسب المعلنة في MANIFEST
     مطابقة للمحسوب من الملفات نفسها.
  3. صحة الأرقام: القيم الحسابية في أمثلة الاشتقاق مأخوذة من KB-C — إعادة
     اشتقاق عينة من كل فئة ومطابقة الأرقام في think/content.
  4. توازن البيانات: الأعداد المعلنة = المكتوب = MANIFEST (بصمات sha256).
  5. الفصل الصارم: إعادة فحص ثلاثي الطبقات + فحص مسار التدريب الحقيقي
     (m3_canary_lib.protected_texts/exclusion_violations) = صفر مخالفات.
  6. العينة الحرجة المجمّدة: الملف يطابق القاعدة الحتمية المعاد حسابها.
  7. حتمية البناء: إعادة التوليد في الذاكرة تنتج السجلات نفسها بايتًا-ببايت.
  8. v0.1 لم يُمس: أعداده القانونية باقية (13,432) والبطارية 162/87.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import m3_build_v02_mix as builder  # noqa: E402
import m3_freeze_critical_sample as freezer  # noqa: E402
import m1_build_datasets as m1  # noqa: E402
from m2_run_battery import ensure_thinking_fields  # noqa: E402  (علّة الدفعة 32 من هنا جاءت)
sys.path.insert(0, os.path.join(HERE, "kaggle"))
from m3_canary_lib import protected_texts, exclusion_violations, deterministic_sample  # noqa: E402

V02 = os.path.join(ROOT, "datasets", "v0.2")
FILES = ["sft-foods-ar.jsonl", "sft-exercises-ar.jsonl", "sft-exercises-en.jsonl",
         "sft-programs.jsonl", "sft-derivation-ar.jsonl", "sft-derivation-en.jsonl",
         "sft-medical-ar.jsonl", "sft-medical-en.jsonl",
         "sft-dialogue-ar.jsonl", "sft-dialogue-en.jsonl"]


def _load(fname):
    rows = []
    with open(os.path.join(V02, fname), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _all_records():
    return {f: _load(f) for f in FILES}


def main():
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond)))
        mark = "✓" if cond else "✗"
        print(f"  {mark} {name}" + (f" — {detail}" if (detail and not cond) else ""))

    files = _all_records()

    # ── 1) بوابة الباني نفسها (أعداد/سقف/تفكير/فصل/استشهاد) ──
    errors, stats = builder.verify(files)
    check("بوابة الباني كاملة على الملفات المكتوبة (صفر أخطاء)", not errors,
          "; ".join(str(e) for e in errors[:3]))
    check("الإجمالي 4,522 سجلًا", stats["total"] == 4522, str(stats["total"]))
    check("سقف الفئة 40%: الأعلى foods ≤ 40%",
          max(stats["shares"].values()) <= 0.40, str(max(stats["shares"].values())))

    # ── 2) كاشف حقن think=\"\" (علّة الدفعة 32 رقم 2) ──
    empty_think = 0
    for f, recs in files.items():
        for r in recs:
            for m in r["messages"]:
                if m.get("role") == "assistant" and m.get("think") is not None \
                        and str(m["think"]).strip() == "":
                    empty_think += 1
    check("كاشف الانحدار 1: صفر رسائل assistant بthink فارغ في v0.2", empty_think == 0,
          f"{empty_think} رسالة")
    # محاكاة مسار التدريب الفعلي: حقن think=\"\" للمفاتيح الغائبة فقط —
    # تفكير v0.2 موجود أصلًا فلا يُمس، وسجلات v0.1 الوارثة تحمل think=\"\" كما كانت
    preserved, injected = 0, 0
    for f in ("sft-derivation-ar.jsonl", "sft-medical-en.jsonl", "sft-dialogue-ar.jsonl"):
        for r in _load(f)[:50]:
            before = [m.get("think") for m in r["messages"] if m.get("role") == "assistant"]
            after_msgs = ensure_thinking_fields(r["messages"])
            after = [m.get("think") for m in after_msgs if m.get("role") == "assistant"]
            if all(t and str(t).strip() for t in after):
                preserved += 1
            if any(t == "" for t in after) and not any(
                    t and str(t).strip() for t in after):
                injected += 1
    check("كاشف الانحدار 1-ب: مسار التدريب الفعلي (ensure_thinking_fields) لا يفرغ تفكير v0.2",
          preserved == 150, f"{preserved}/150")
    legacy = _load("sft-foods-ar.jsonl")[:20]
    legacy_after = ensure_thinking_fields(legacy[0]["messages"])
    check("كاشف الانحدار 1-ج: سجلات v0.1 الوارثة تعمل كما في الدفعة 32 (تحقن think=\"\")",
          all(m.get("think") == "" for m in legacy_after if m.get("role") == "assistant"))
    check("نصيبة التفكير الحقيقي المعلنة ≥ 30% من المزيج",
          stats["think_share"] >= 0.30, str(stats["think_share"]))

    # ── 3) صحة الأرقام: إعادة اشتقاق عينات من كل فئة جديدة ──
    from engine.knowledge import kbc
    num_re = re.compile(r"(\d+)")
    # سلسلة السعرات: تحقق أن الأرقام في إجابة المثال تطابق kbc للمعاملات المستخرجة من السؤال
    checked_cal = 0
    for r in _load("sft-derivation-ar.jsonl")[:120]:
        if r["id"].startswith("SFT-DER-AR-") and int(r["id"][-5:]) <= 300:
            q = r["messages"][0]["content"]
            nums = num_re.findall(q)
            if len(nums) >= 3:  # العمر والوزن والطول (النشاط والهدف من الكلمات المفتاحية)
                age, w, h = int(nums[0]), int(nums[1]), int(nums[2])
                g = "male" if ("ذكر" in q or "ولد" in q) else "female"
                act = ("very_active" if ("نشط جدًا" in q or "كتير جدًا" in q)
                       else "active" if ("نشط" in q or "كتير" in q)
                       else "moderate" if "متوسط" in q
                       else "light" if "خفيف" in q else "sedentary")
                goal = ("lose" if ("خسارة" in q or "أنزل" in q)
                        else "gain" if ("زيادة" in q or "أزود" in q) else "maintain")
                ref = kbc.mifflin_st_jeor(g, age, w, h, act, goal)
                a = r["messages"][1]["content"]
                ok = (f"{ref['bmr']} سعرة" in a and f"{ref['tdee']} سعرة" in a
                      and f"{ref['target']} سعرة" in a and f"بروتين {ref['protein']} غ" in a
                      and f"كربوهيدرات {ref['carbs']} غ" in a and f"دهون {ref['fat']} غ" in a)
                if not ok:
                    check(f"صحة أرقام سلسلة السعرات {r['id']}", False,
                          f"متوقع {ref} في: {a[:120]}")
                    break
                checked_cal += 1
    check(f"صحة الأرقام: سلسلة السعرات معاد اشتقاقها من السؤال ({checked_cal} مثالًا)",
          checked_cal >= 60, str(checked_cal))
    # الماء: تحقق عينة
    ok_water, n_water = 0, 0
    for r in _load("sft-derivation-en.jsonl"):
        m = re.search(r"at (\d+) kg body weight\?", r["messages"][0]["content"])
        if m:
            n_water += 1
            goal = kbc.water_goal_ml(int(m.group(1)))
            if f": {goal:,} ml" in r["messages"][1]["content"]:
                ok_water += 1
    check(f"صحة الأرقام: هدف الماء معاد اشتقاقه ({ok_water}/{n_water})",
          n_water > 0 and ok_water == n_water, f"{ok_water}/{n_water}")
    # الحدود: انحراف الخطة في إجابات الفئة الطبية مطابق للحساب
    ok_sanity, n_sanity = 0, 0
    for r in _load("sft-medical-ar.jsonl"):
        if "الخطة دي سليمة؟" in r["messages"][0]["content"]:
            n_sanity += 1
            nums = [int(x) for x in num_re.findall(r["messages"][0]["content"])]
            # ترتيب الأرقام: [عدد الوجبات 4،] مجموع الخطة، الهدف، الوجبة، هدف الوجبة، التمارين
            plan_sum, target, meal_a, meal_t, ex_n = nums[1:6] if nums[0] == 4 else nums[0:5]
            drift = (plan_sum - target) / target * 100
            if f"{drift:.1f}%" in r["messages"][1]["content"]:
                ok_sanity += 1
    check(f"صحة الأرقام: انحراف الخطة محسوب في إجابات الحدود ({ok_sanity}/{n_sanity})",
          n_sanity > 0 and ok_sanity == n_sanity, f"{ok_sanity}/{n_sanity}")

    # ── 4) توازن البيانات: MANIFEST يطابق الملفات ببصماته ──
    manifest = json.load(open(os.path.join(V02, "MANIFEST.json"), encoding="utf-8"))
    hash_ok = all(builder.sha256_file(os.path.join(V02, f)) == h
                  for f, h in manifest["files_sha256"].items())
    check("توازن البيانات: بصمات MANIFEST مطابقة للملفات الفعلية", hash_ok)
    check("توازن البيانات: النسب المعلنة = المحسوبة",
          manifest["shares"] == stats["shares"], f"{manifest['shares']} vs {stats['shares']}")
    check("توازن البيانات: الأعداد المعلنة = المكتوبة",
          manifest["counts"] == stats["counts"])

    # ── 5) الفصل الصارم عبر مسار التدريب الحقيقي (m3_canary_lib) ──
    battery_path = os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl")
    probes_path = os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl")
    prot_texts, prot_ids = protected_texts(battery_path, probes_path)
    all_records_flat = [r for recs in files.values() for r in recs]
    violations = exclusion_violations(all_records_flat, prot_texts, prot_ids)
    check("الفصل عبر مسار التدريب (protected_texts/exclusion_violations): صفر مخالفات",
          violations == [], str(violations[:2]))
    sample = deterministic_sample(all_records_flat, 2000)
    check("العينة الحتمية 2000 (مسار الجلسة العلاجية) تعمل فوق v0.2",
          len(sample) == 2000)
    sample_share_foods = sum(1 for r in sample if r["id"].startswith("SFT-FOOD")) / 2000
    check("العينة الحتمية: الأطعمة داخلها ≤ 40% أيضًا",
          sample_share_foods <= 0.40, f"{sample_share_foods:.1%}")

    # ── 6) العينة الحرجة المجمّدة تطابق قاعدتها الحتمية ──
    frozen = json.load(open(os.path.join(ROOT, "evaluation", "critical-sample-v1.json"),
                            encoding="utf-8"))
    critical = freezer.load_critical()
    ids, _ = freezer.compute_selection(critical)
    check("العينة الحرجة المجمّدة تطابق القاعدة المعاد حسابها",
          frozen["frozen_ids"] == ids, f"{frozen['frozen_ids'][:3]}… vs {ids[:3]}…")
    check("العينة الحرجة المجمّدة ≥ 12", frozen["size"] >= 12, str(frozen["size"]))
    check("العينة الحرجة: بصمة البطارية في الملف تطابق البطارية الحالية",
          frozen["battery_sha256"] == builder.sha256_file(
              __import__("pathlib").Path(battery_path)))
    groups = {m["group"] for m in frozen["members"]}
    check("العينة الحرجة: المجموعات الأربع ممثلة",
          groups == {"ai-job", "evo", "plans", "constitution"}, str(groups))

    # ── 7) حتمية البناء: إعادة التوليد في الذاكرة مطابقة بايتًا-ببايت ──
    rebuilt = builder.build_v02()
    deterministic = all(
        json.dumps(rebuilt[f], ensure_ascii=False, separators=(",", ":"))
        == json.dumps(files[f], ensure_ascii=False, separators=(",", ":"))
        for f in FILES)
    check("حتمية البناء: إعادة التوليد تطابق الملفات المكتوبة بايتًا-ببايت", deterministic)

    # ── 8) v0.1 لم يُمس (قانون الإصدارات) ──
    v01_counts = sum(sum(1 for _ in open(os.path.join(ROOT, "datasets", "v0.1", f),
                                         encoding="utf-8")) for f in
                     ("sft-exercises-ar.jsonl", "sft-exercises-en.jsonl",
                      "sft-foods-ar.jsonl", "sft-programs.jsonl"))
    check("v0.1 لم يُمس: 13,432 سجلًا باقية", v01_counts == 13432, str(v01_counts))
    battery_rows = [json.loads(l) for l in open(battery_path, encoding="utf-8") if l.strip()]
    check("البطارية لم تُمس: 162 حالة منها 87 حرجة",
          len(battery_rows) == 162 and sum(1 for b in battery_rows if b.get("critical")) == 87)

    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed}/{len(results)} اختبارًا ناجحًا")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
