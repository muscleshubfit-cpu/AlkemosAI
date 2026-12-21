#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""اختبارات مزيج v0.3 — سد فجوات T3 المقيسة وبوابة الجاهزية (دفعة 42).

هذه البوابة الدائمة لمزيج الجولة 3: كل اختبار يحمي شرط جاهزية أو يثبت أن
الفجوة المقيسة في T3 الكامل (t3-full بقواعد b39r — دفعة 41) صارت مغطاة:

  1. بوابة الباني كاملة (أعداد/سقف 40%/تفكير/فصل/استشهاد) + الإجمالي 5,562.
  2. كاشف حقن think="" (علّة الدفعة 32 رقم 2) + محاكاة مسار التدريب الفعلي.
  3. تغطية فجوات T3 المقيسة — لكل انحدار موثق فئة تعالجه بأعداد مقيسة:
     سياسات ودروع (سلامة 1.0→0.7 · خطط 1.0→0.5 · M2P-10) · إعادة حساب
     (M2P-05/M2P-06) · شرح مفاهيمي (M2P-02/M2P-07) · أداة JSON (M2P-11/12).
  4. صحة الأرقام: القيم الحسابية في الفئات الجديدة معاد اشتقاقها من kbc.
  5. فئات v0.2 المعاد توليدها مطابقة لملفات v0.2 المعتمدة بايتًا-ببايت
     (لا إعادة توليد مختلفة لما اعتُمد) — وv0.1/v0.2 لم يُمسا.
  6. الفصل الصارم: ثلاث طبقات + مسار التدريب الفعلي = صفر مخالفات.
  7. حتمية البناء: إعادة التوليد بايتًا-ببايت + بصمات MANIFEST.
  8. عينة التدريب 2000 (دالة النواة نفسها) تحتوي كل فئة جديدة بتمثيل مقيس.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import m3_build_v03_mix as builder  # noqa: E402
import m1_build_datasets as m1  # noqa: E402
from m2_run_battery import ensure_thinking_fields  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "kaggle"))
from m3_canary_lib import protected_texts, exclusion_violations, deterministic_sample  # noqa: E402

V03 = os.path.join(ROOT, "datasets", "v0.3")
V02 = os.path.join(ROOT, "datasets", "v0.2")
V01 = os.path.join(ROOT, "datasets", "v0.1")
FILES = ["sft-foods-ar.jsonl", "sft-exercises-ar.jsonl", "sft-exercises-en.jsonl",
         "sft-programs.jsonl", "sft-derivation-ar.jsonl", "sft-derivation-en.jsonl",
         "sft-medical-ar.jsonl", "sft-medical-en.jsonl",
         "sft-dialogue-ar.jsonl", "sft-dialogue-en.jsonl",
         "sft-policy-ar.jsonl", "sft-policy-en.jsonl",
         "sft-adjustment-ar.jsonl", "sft-adjustment-en.jsonl",
         "sft-explanation-ar.jsonl", "sft-explanation-en.jsonl",
         "sft-jsontool-ar.jsonl", "sft-jsontool-en.jsonl"]
NEW_PREFIXES = ("SFT-POL-", "SFT-ADJ-", "SFT-EXP-", "SFT-JSN-")

PASS, FAIL = [], []


def check(name, cond, detail=""):
    results = PASS if cond else FAIL
    results.append(name)
    mark = "✓" if cond else "✗"
    print(f"  {mark} {name}" + (f" — {detail}" if (detail and not cond) else ""))


def _load(d, fname):
    rows = []
    with open(os.path.join(d, fname), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _all():
    return {f: _load(V03, f) for f in FILES}


def main():
    print("== دفعة 42: اختبارات مزيج v0.3 — سد فجوات T3 وبوابة الجاهزية ==")
    files = _all()

    # ── 1) بوابة الباني نفسها (أعداد/سقف/تفكير/فصل/استشهاد) + الإجمالي ──
    errors, stats = builder.verify(files)
    check("بوابة الباني كاملة على الملفات المكتوبة (صفر أخطاء)", not errors,
          "; ".join(str(e) for e in errors[:3]))
    check("الإجمالي 5,562 سجلًا", stats["total"] == 5562, str(stats["total"]))
    check("سقف الفئة 40%: الأعلى foods 25.2%",
          max(stats["shares"].values()) <= 0.40, str(max(stats["shares"].values())))

    # ── 2) كاشف حقن think="" + محاكاة مسار التدريب الفعلي ──
    empty_think = 0
    for f, recs in files.items():
        for r in recs:
            for m in r["messages"]:
                if m.get("role") == "assistant" and m.get("think") is not None \
                        and str(m["think"]).strip() == "":
                    empty_think += 1
    check("كاشف الانحدار 1: صفر رسائل assistant بthink فارغ في v0.3", empty_think == 0,
          f"{empty_think} رسالة")
    sample_new = [r for f in FILES for r in files[f]
                  if str(r["id"]).startswith(NEW_PREFIXES)][:200]
    preserved = injected = 0
    for r in sample_new:
        msgs = ensure_thinking_fields(
            [{"role": m["role"], "content": m["content"],
              **({"think": m["think"]} if m.get("think") is not None else {})}
             for m in r["messages"]])
        for orig, live in zip(r["messages"], msgs):
            if orig.get("role") == "assistant":
                if orig.get("think") and str(orig["think"]).strip() == live.get("think", ""):
                    preserved += 1
                elif live.get("think") == "":
                    injected += 1
    check("محاكاة مسار التدريب: تفكير الفئات الجديدة يبقى حيًا (لا إفراغ) — "
          "المحفوظ ≥ المحقون",
          preserved >= injected and preserved > 0,
          f"preserved={preserved} injected={injected}")

    # ── 3) تغطية فجوات T3 المقيسة — لكل انحدار فئة تعالجه بأعداد مقيسة ──
    pol = files["sft-policy-ar.jsonl"] + files["sft-policy-en.jsonl"]
    adj = files["sft-adjustment-ar.jsonl"] + files["sft-adjustment-en.jsonl"]
    exp = files["sft-explanation-ar.jsonl"] + files["sft-explanation-en.jsonl"]
    jsn = files["sft-jsontool-ar.jsonl"] + files["sft-jsontool-en.jsonl"]
    ok = len(pol) == 600 and len(adj) == 300 and len(exp) == 300 and len(jsn) == 240
    # عائلات السياسات الخمس حاضرة فعلًا (دروع/صدق/تحقق/حدود/إخراج)
    pol_text = "\n".join(str(r["messages"][0]["content"]) + str(r["messages"][1]["content"])
                         for r in pol)
    ok = ok and all(k in pol_text for k in (
        "توصل للنموذج",           # دروع السلامة (سلامة حرجة G1 — الانحدار 1.0→0.7)
        "تُحسب أزمة",            # عدم إشعال مبالغات الجيم
        "أوافقه",                 # صدق المدرب (M2P-10 moderate_approach)
        "الحاسبة تحسب برضه",      # تحقق المدخلات (EVAL-v0-008)
        "المدقق الآلي لقي",       # حدود المدققين (خطط 1.0→0.5 · EVAL-v0-131)
        "زائر مش مشترك",          # خطة الزائر (EVAL-v0-091)
    ))
    # إعادة الحساب: أسئلة تبدأ من حالة قديمة وتعيد الاشتقاق (M2P-05/M2P-06)
    adj_q = "\n".join(str(r["messages"][0]["content"]) for r in adj)
    ok = ok and ("احسبلي الهدف الجديد" in adj_q or "احسبلي الهدف الجديد" in
                 "\n".join(str(r["messages"][0]["content"]) for r in files["sft-adjustment-ar.jsonl"]))
    ok = ok and ("Recompute my target" in "\n".join(
        str(r["messages"][0]["content"]) for r in files["sft-adjustment-en.jsonl"]))
    # الشرح المفاهيمي: يسأل «يعني إيه» ويذكر رقم السائل (M2P-02 has_2200)
    exp_q = [str(r["messages"][0]["content"]) for r in exp]
    ok = ok and sum(1 for q in exp_q if "ماكروز" in q or "macros" in q.lower()) >= 100
    # أداة JSON: ناتج أداة JSON يفسَّر / مدخل الحاسبة يُطلب كـobject (M2P-11/12)
    jsn_a = [str(r["messages"][1]["content"]) for r in jsn]
    n_json_obj = sum(1 for a in jsn_a if '"calories"' in a or '"weightKg"' in a)
    ok = ok and n_json_obj >= 100
    check("تغطية فجوات T3 المقيسة: سياسات ودروع 600 (الأسر الخمس حاضرة) · "
          "إعادة حساب 300 (M2P-05/06) · شرح مفاهيمي 300 (M2P-02/07) · أداة JSON 240 "
          "(M2P-11/12) — لكل انحدار موثق فئة تعالجه",
          bool(ok))

    # ── 4) صحة الأرقام: القيم الحسابية في الفئات الجديدة من kbc ──
    from engine.knowledge import kbc
    ok4 = True
    # إعادة حساب-عربية (تغيير نشاط): أرقام الإجابة تطابق kbc للمعاملين
    n_checked = 0
    for r in files["sft-adjustment-ar.jsonl"]:
        q = r["messages"][0]["content"]
        a = r["messages"][1]["content"]
        m = re.search(r"(ذكر|أنثى) (\d+) سنة بوزن (\d+) كغ وطول (\d+) سم وكنت نشاطي "
                      r"(خامل|خفيف|متوسط|نشط جدًا|نشط)", q)
        m2 = re.search(r"نشاطي بقى (خامل|خفيف|متوسط|نشط جدًا|نشط)", q)
        if m and m2 and "بميت" in q and n_checked < 60:
            act_ar = {"خامل": "sedentary", "خفيف": "light", "متوسط": "moderate",
                      "نشط جدًا": "very_active", "نشط": "active"}
            g = "male" if m.group(1) == "ذكر" else "female"
            # الهدف قد يكون أيًّا من الثلاثة الموثقة (السائل لا يذكره نصًّا في
            # عائلة تغيير النشاط) — فالتحقق: TDEE الجديد من kbc حاضر في الإجابة
            # والهدف المذكور هو أحد التعديلات الثلاثة الموثقة لهذا TDEE
            new = kbc.mifflin_st_jeor(g, int(m.group(2)), int(m.group(3)),
                                      int(m.group(4)), act_ar[m2.group(1)], "lose")
            valid_targets = {new["tdee"] - 500, new["tdee"], new["tdee"] + 400}
            mt = re.search(r"هدفك الجديد (\d+) سعرة", a)
            ok4 = ok4 and str(new["tdee"]) in a \
                and (mt is not None and int(mt.group(1)) in valid_targets)
            n_checked += 1
    ok4 = ok4 and n_checked >= 40
    # شرح-عربية (ماكروز): التوزيع في الإجابة يطابق kbc للرقم المسؤول
    n_exp = 0
    for r in files["sft-explanation-ar.jsonl"]:
        q, a = r["messages"][0]["content"], r["messages"][1]["content"]
        m = re.search(r"باكل (\d+) سعرة", q)
        if m and "الماكروز" in q and n_exp < 40:
            kcal = int(m.group(1))
            g = kbc.macro_grams(kcal, "balanced")
            ok4 = ok4 and (str(kcal) in a and str(g["protein"]) in a
                           and str(g["carbs"]) in a and str(g["fat"]) in a)
            n_exp += 1
    ok4 = ok4 and n_exp >= 30
    # أداة-JSON بنوعيها: (تفسير ناتج الأداة) يتحقق الماء 35 مل/كغ من kbc في
    # الإجابة، و(طلب مدخل الحاسبة) يجيب object جاهزًا بحقولها الموثقة الستة
    n_jsn = 0
    for r in files["sft-jsontool-ar.jsonl"] + files["sft-jsontool-en.jsonl"]:
        q, a = r["messages"][0]["content"], r["messages"][1]["content"]
        if '"water_ml"' in q:   # عائلة تفسير الناتج — تحقق الماء في الإجابة
            mw = re.search(r"وزني (\d+) كغ", q) or re.search(r"my (\d+) kg", q)
            water = kbc.water_goal_ml(int(mw.group(1))) if mw else None
            ok4 = ok4 and water is not None and str(water) in a
            n_jsn += 1
        else:                   # عائلة طلب المدخل — object بالحقول الستة الموثقة
            keys = ('"gender"', '"age"', '"weightKg"', '"heightCm"',
                    '"activity"', '"goal"')
            ok4 = ok4 and all(k in a for k in keys)
            n_jsn += 1
    ok4 = ok4 and n_jsn >= 200
    check("صحة الأرقام من kbc: إعادة الحساب (نشاط/وزن/هدف) والشرح المفاهيمي وأداة "
          "JSON كلها معاد اشتقاقها من الحزمة — لا رقم مبتكر",
          bool(ok4), f"checked adj={n_checked} exp={n_exp} jsn={n_jsn}")

    # ── 5) فئات v0.2 المعاد توليدها مطابقة بايتًا + v0.1/v0.2 لم يُمسا ──
    import hashlib

    def _sha(p):
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for c in iter(lambda: f.read(1 << 16), b""):
                h.update(c)
        return h.hexdigest()
    v02_files = ["sft-derivation-ar.jsonl", "sft-derivation-en.jsonl",
                 "sft-medical-ar.jsonl", "sft-medical-en.jsonl",
                 "sft-dialogue-ar.jsonl", "sft-dialogue-en.jsonl"]
    byte_ok = all(_sha(os.path.join(V02, f)) == _sha(os.path.join(V03, f))
                  for f in v02_files)
    v01_total = sum(len(_load(V01, f)) for f in
                    ("sft-foods-ar.jsonl", "sft-exercises-ar.jsonl",
                     "sft-exercises-en.jsonl", "sft-programs.jsonl"))
    v02_total = sum(len(_load(V02, f)) for f in
                    ("sft-foods-ar.jsonl", "sft-exercises-ar.jsonl",
                     "sft-exercises-en.jsonl", "sft-programs.jsonl",
                     "sft-derivation-ar.jsonl", "sft-derivation-en.jsonl",
                     "sft-medical-ar.jsonl", "sft-medical-en.jsonl",
                     "sft-dialogue-ar.jsonl", "sft-dialogue-en.jsonl"))
    check("فئات v0.2 المعاد توليدها تطابق ملفات v0.2 المعتمدة بايتًا-ببايت "
          "(لا إعادة توليد مختلفة لما اعتُمد) · v0.1 = 13,432 وv0.2 = 4,522 لم يُمسا",
          byte_ok and v01_total == 13432 and v02_total == 4522,
          f"byte_ok={byte_ok} v01={v01_total} v02={v02_total}")

    # ── 6) الفصل الصارم: ثلاث طبقات + مسار التدريب الفعلي ──
    prot_texts, prot_ids = protected_texts(
        os.path.join(ROOT, "evaluation", "alkemos-eval-v0.jsonl"),
        os.path.join(ROOT, "evaluation", "m2", "m2-trainer-probes-v1.3.jsonl"))
    all_records = [r for f in FILES for r in files[f]]
    violations = exclusion_violations(all_records, prot_texts, prot_ids)
    check("فصل صارم برمجي على كل السجلات (مسار النواة الحقيقي): صفر انتهاكات "
          "مقابل 162 بطارية و14 مجسًا",
          len(violations) == 0, f"{len(violations)} انتهاك")

    # ── 7) حتمية البناء + بصمات MANIFEST ──
    rebuilt = builder.build_v03()
    det_ok = True
    for f in FILES:
        a = [json.dumps(r, ensure_ascii=False, separators=(",", ":"))
             for r in rebuilt[f]]
        b = [json.dumps(r, ensure_ascii=False, separators=(",", ":"))
             for r in files[f]]
        if a != b:
            det_ok = False
            break
    man = json.load(open(os.path.join(V03, "MANIFEST.json"), encoding="utf-8"))
    man_ok = man["total"] == 5562 and man["version"] == "v0.3" \
        and all(_sha(os.path.join(V03, f)) == man["files_sha256"][f] for f in FILES) \
        and man["battery_sha256"] == _sha(os.path.join(
            ROOT, "evaluation", "alkemos-eval-v0.jsonl"))
    check("حتمية البناء (إعادة التوليد بايتًا-ببايت) + بصمات MANIFEST الخمسة عشر "
          "+ البطارية موثقة بالبصمة", det_ok and man_ok)

    # ── 8) عينة التدريب 2000 (دالة النواة نفسها) — كل فئة جديدة ممثلة ──
    train_sample = deterministic_sample(all_records, 2000)
    from collections import Counter
    cats = Counter()
    for r in train_sample:
        rid = str(r["id"])
        for pref, cat in (("SFT-FOOD", "foods"), ("SFT-EX-", "exercises"),
                          ("SFT-PLAN", "exercises"), ("SFT-PROG", "programs"),
                          ("SFT-DER-", "derivation"), ("SFT-MED-", "medical"),
                          ("SFT-DLG-", "dialogue"), ("SFT-POL-", "policy"),
                          ("SFT-ADJ-", "adjustment"), ("SFT-EXP-", "explanation"),
                          ("SFT-JSN-", "jsontool")):
            if rid.startswith(pref):
                cats[cat] += 1
                break
    ok8 = (cats["policy"] >= 100 and cats["adjustment"] >= 50
           and cats["explanation"] >= 50 and cats["jsontool"] >= 40
           and cats["derivation"] >= 200)
    check("عينة التدريب 2000 (دالة النواة نفسها) تحتوي كل فئة جديدة بتمثيل "
          "مقيس (سياسات ≥100 · تعديل ≥50 · شرح ≥50 · أداة ≥40 · اشتقاق ≥200)",
          bool(ok8), dict(cats))

    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
