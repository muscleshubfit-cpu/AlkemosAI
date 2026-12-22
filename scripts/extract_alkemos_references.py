# -*- coding: utf-8 -*-
"""استخراج مراجع Alkemos الفعلية من مستودع alkemos-aws إلى لقطات JSON قابلة
للاسترجاع والتحقق (دفعة 47 — أمر المالك: الأولوية التأريض بمراجع Alkemos
الحقيقية، ولا تُعتبر بيانات التدريب مرجعًا للحقيقة أبدًا).

المصادر الأربعة الملزمة (لا شيء غيرها ولا رقم مُختلق):
  - src/lib/exercises.ts    → مكتبة التمارين (سلاگ بلا معرفات رقمية)
  - src/lib/foods.ts        → قاعدة الأغذية وقيمها لكل 100 غ
  - src/lib/diet-plan-matrix.ts → مصفوفة الأنظمة وتوزيعات الماكروز
  - src/lib/fitness-math.ts → معادلات الحساب (Mifflin-St Jeor + العوامل)

قراءة-فقط من مستودع المرجع (ADR-0012): لا كتابة فيه ولا تعديل — والمخرجات
تُكتب في AlkemosAI تحت references/alkemos/ مع بيّنة استخراج (الالتزام المصدر
+ بصمات sha256 + الأعداد) تُقرأها الاختبارات الدائمة (فشل مغلق عند أي انحراف).

الاستخدام:
  python3 scripts/extract_alkemos_references.py --repo /path/to/alkemos-aws \
      [--out references/alkemos]
"""
import argparse
import hashlib
import json
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR_DEFAULT = os.path.join(REPO_ROOT, "references", "alkemos")


# ---------------------------------------------------------------- أدوات عامة

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def js_num(s):
    """رقم JS (int/float) من نص المطابقة — بلا تقريب هنا (القيم كما في المصدر)."""
    return float(s) if ("." in s or "e" in s.lower()) else int(s)


# ------------------------------------------------- foods.ts → FOODS المصفوفة

# ------------------------------------------------- أقواس TS متوازنة

def iter_top_level_blocks(src, start_pos):
    """توليد كتل {...} المتوازنة من الطبقة العليا ابتداء من start_pos.

    يتجاهل الأقواس المتداخلة الداخلية (per100g/tags/…) ويتوقف عند أول إغلاق
    للقائمة `]` بعد آخر كتلة — كتل القمة فقط هي مدخلات المكتبات."""
    depth = 0
    block_start = None
    for m in re.finditer(r"[{}\[\]]", src[start_pos:]):
        ch = m.group(0)
        idx = start_pos + m.start()
        if ch == "{":
            depth += 1
            if depth == 1:
                block_start = idx
        elif ch == "}":
            if depth == 1 and block_start is not None:
                yield src[block_start:idx + 1]
            depth = max(0, depth - 1)
            block_start = None if depth == 0 else block_start
        elif ch == "]" and depth == 0:
            return


def extract_foods(src):
    """استخراج مصفوفة FOODS من foods.ts: slug/nameAr/nameEn/category/per100g/
    defaultServingAr/defaultServingEn/defaultGrams/tags — كل قيمة من نص المصدر
    حرفيًا (لا افتراضات: حقل غائب يبقى غائبًا في اللقطة)."""
    marker = "export const FOODS: Food[] = ["
    i = src.find(marker)
    if i < 0:
        raise ValueError("لم يُعثر على FOODS في foods.ts (فشل مغلق)")
    foods = []
    for block in iter_top_level_blocks(src, i + len(marker)):
        f = {}
        slug = re.search(r'slug:\s*"([^"]+)"', block)
        if not slug:
            continue   # ليست مدخل طعام (كتلة أخرى داخل الملف) — تتجاهل حصرًا
        f["slug"] = slug.group(1)
        for key in ("nameAr", "nameEn", "category", "defaultServingAr",
                    "defaultServingEn"):
            mm = re.search(key + r':\s*"([^"]*)"', block)
            if mm:
                f[key] = mm.group(1)
        p100 = re.search(r"per100g:\s*\{([^}]*)\}", block)
        if p100:
            vals = {}
            for kmm in re.finditer(
                    r"(calories|protein|carbs|fat|fiber|sugar)\s*:\s*(-?\d+(?:\.\d+)?)",
                    p100.group(1)):
                vals[kmm.group(1)] = js_num(kmm.group(2))
            if vals:
                f["per100g"] = vals
        dg = re.search(r"defaultGrams:\s*(-?\d+(?:\.\d+)?)", block)
        if dg:
            f["defaultGrams"] = js_num(dg.group(1))
        tags = re.search(r"tags:\s*\[([^\]]*)\]", block)
        if tags:
            f["tags"] = re.findall(r'"([^"]*)"', tags.group(1))
        foods.append(f)
    if not foods:
        raise ValueError("استخراج FOODS أتى فارغًا (فشل مغلق)")
    return foods


# -------------------------------------------- exercises.ts → EXERCISES المصفوفة

def extract_exercises(src):
    """استخراج مصفوفة EXERCISES من exercises.ts: slug/nameAr/nameEn/category/
    equipment/level/primaryMuscles/secondaryMuscles — السلاگ هو المعرف الوحيد
    (لا معرفات رقمية في مكتبة الموقع أصلًا — قانون المطابقة الصادقة)."""
    marker = "export const EXERCISES: Exercise[] = ["
    i = src.find(marker)
    if i < 0:
        raise ValueError("لم يُعثر على EXERCISES في exercises.ts (فشل مغلق)")
    exs = []
    for block in iter_top_level_blocks(src, i + len(marker)):
        e = {}
        slug = re.search(r'slug:\s*"([^"]+)"', block)
        if not slug:
            continue
        e["slug"] = slug.group(1)
        for key in ("nameAr", "nameEn", "category", "equipment", "level"):
            mm = re.search(key + r':\s*"([^"]*)"', block)
            if mm:
                e[key] = mm.group(1)
        for key in ("primaryMuscles", "secondaryMuscles"):
            mm = re.search(key + r":\s*\[([^\]]*)\]", block)
            if mm:
                e[key] = re.findall(r'"([^"]*)"', mm.group(1))
        exs.append(e)
    if not exs:
        raise ValueError("استخراج EXERCISES أتى فارغًا (فشل مغلق)")
    return exs


# ------------------------------------------- diet-plan-matrix.ts → الأنظمة

def extract_diet_matrix(src):
    """استخراج DIET_LEVELS وDIET_SYSTEMS (سلاگ/اسم عربي/إنجليزي/توزيع الماكروز)
    وFOODS المصفوفة من diet-plan-matrix.ts — الأرقام حرفية من المصدر."""
    levels = re.search(r"export const DIET_LEVELS\s*=\s*\[([^\]]*)\]", src)
    if not levels:
        raise ValueError("لم يُعثر على DIET_LEVELS (فشل مغلق)")
    diet_levels = [int(x) for x in re.findall(r"\d+", levels.group(1))]
    sys_marker = "export const DIET_SYSTEMS: DietSystem[] = ["
    i = src.find(sys_marker)
    if i < 0:
        raise ValueError("لم يُعثر على DIET_SYSTEMS (فشل مغلق)")
    systems = []
    for block in iter_top_level_blocks(src, i + len(sys_marker)):
        s = {}
        slug = re.search(r'slug:\s*"([^"]+)"', block)
        if not slug:
            continue
        s["slug"] = slug.group(1)
        for key in ("nameAr", "nameArDef", "nameEn"):
            mm = re.search(key + r':\s*"([^"]*)"', block)
            if mm:
                s[key] = mm.group(1)
        split = re.search(
            r"split:\s*\{\s*protein:\s*(\d+)\s*,\s*carbs:\s*(\d+)\s*,\s*fat:\s*(\d+)\s*\}",
            block)
        if not split:
            raise ValueError(f"نظام بلا توزيع ماكروز: {slug.group(1)}")
        s["split"] = {"protein": int(split.group(1)),
                      "carbs": int(split.group(2)),
                      "fat": int(split.group(3))}
        systems.append(s)
    if not systems:
        raise ValueError("استخراج DIET_SYSTEMS أتى فارغًا (فشل مغلق)")
    # أطعمة المصفوفة (MatrixFood): nameAr → قيم كل 100غ
    mfoods = {}
    fmarker = "export const FOODS: Record<string, FoodItem> = {"
    j = src.find(fmarker)
    if j >= 0:
        fsrc = src[j:]
        for mm in re.finditer(
                r'"([^"]+)"\s*:\s*\{\s*kcal\s*:\s*(-?\d+(?:\.\d+)?)\s*,\s*protein'
                r"\s*:\s*(-?\d+(?:\.\d+)?)\s*,\s*carbs\s*:\s*(-?\d+(?:\.\d+)?)"
                r"\s*,\s*fat\s*:\s*(-?\d+(?:\.\d+)?)\s*\}", fsrc):
            mfoods[mm.group(1)] = {
                "kcal": js_num(mm.group(2)), "protein": js_num(mm.group(3)),
                "carbs": js_num(mm.group(4)), "fat": js_num(mm.group(5))}
    return {"diet_levels": diet_levels, "systems": systems,
            "matrix_foods": mfoods}


# ------------------------------------------------ fitness-math.ts → المعادلات

def extract_fitness_math(src):
    """استخراج عوامل النشاط وصيغة Mifflin-St Jeor وتوزيع الماكروز 40/30/30 —
    بالقيم الحرفية من المصدر (لا نسخ يدوي قابل للانحراف)."""
    factors = {}
    fm = re.search(r"export const ACTIVITY_FACTORS[^=]*=\s*\{(.*?)\};", src, re.S)
    if not fm:
        raise ValueError("لم تُعثر على ACTIVITY_FACTORS (فشل مغلق)")
    for mm in re.finditer(r'(\w+)\s*:\s*(-?\d+(?:\.\d+)?)', fm.group(1)):
        factors[mm.group(1)] = js_num(mm.group(2))
    bmr_male = re.search(r"10 \* weightKg \+ 6\.25 \* heightCm - 5 \* age \+ (\d+)", src)
    bmr_female = re.search(r"10 \* weightKg \+ 6\.25 \* heightCm - 5 \* age - (\d+)", src)
    if not bmr_male or not bmr_female:
        raise ValueError("صيغة Mifflin-St Jeor لم تُقرأ من المصدر (فشل مغلق)")
    lose = re.search(r'goal === "lose"\s*.*?tdee - (\d+)', src)
    gain = re.search(r'goal === "gain"\s*.*?tdee \+ (\d+)', src)
    if not lose or not gain:
        raise ValueError("تعديلا الهدف (خسارة/زيادة) لم يُقرآ من المصدر (فشل مغلق)")
    macros = re.findall(r"Math\.round\(\(target \* (0\.\d+)\) / (\d+)\)", src)
    if len(macros) != 3:
        raise ValueError("توزيع الماكروز الثلاثي لم يُقرأ من المصدر (فشل مغلق)")
    return {
        "activity_factors": factors,
        "bmr_equation": {
            "male_offset": int(bmr_male.group(1)),
            "female_offset": int(bmr_female.group(1)),
            "formula": "10*weightKg + 6.25*heightCm - 5*age + offset (offset=+5 male / -161 female)",
        },
        "goal_adjustment": {"lose": int(lose.group(1)), "gain": int(gain.group(1))},
        "macro_split": {
            "protein": {"frac": float(macros[0][0]), "kcal_per_g": int(macros[0][1])},
            "carbs": {"frac": float(macros[1][0]), "kcal_per_g": int(macros[1][1])},
            "fat": {"frac": float(macros[2][0]), "kcal_per_g": int(macros[2][1])},
        },
        "rounding": "Math.round (JS: half-away-from-zero على الموجب) — طبقة الأرض تطبقها حرفيًا",
    }


# --------------------------------------------------------------- التنفيذ

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True,
                    help="مسار نسخة محلية من muscleshubfit-cpu/alkemos-aws (قراءة-فقط)")
    ap.add_argument("--out", default=OUT_DIR_DEFAULT)
    args = ap.parse_args()
    lib = os.path.join(args.repo, "src", "lib")
    sources = {
        "foods": os.path.join(lib, "foods.ts"),
        "exercises": os.path.join(lib, "exercises.ts"),
        "diet_plan_matrix": os.path.join(lib, "diet-plan-matrix.ts"),
        "fitness_math": os.path.join(lib, "fitness-math.ts"),
    }
    for name, p in sources.items():
        if not os.path.isfile(p):
            raise SystemExit(f"فشل مغلق: الملف المرجعي غائب — {p}")
    texts = {k: open(v, encoding="utf-8").read() for k, v in sources.items()}
    foods = extract_foods(texts["foods"])
    exercises = extract_exercises(texts["exercises"])
    matrix = extract_diet_matrix(texts["diet_plan_matrix"])
    fmath = extract_fitness_math(texts["fitness_math"])
    # جودة أولية فاشلة-مغلقة: لا مرجع فارغ ولا أرقام مختلقة تمر بصمت
    if len(foods) < 100 or len(exercises) < 100 or len(matrix["systems"]) != 4:
        raise SystemExit("فشل مغلق: الأعداد المستخرجة لا تطابق المكتبات الفعلية "
                         f"(foods={len(foods)} · exercises={len(exercises)} · "
                         f"systems={len(matrix['systems'])})")
    os.makedirs(args.out, exist_ok=True)
    def _dump(name, payload):
        with open(os.path.join(args.out, name + ".json"), "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=1, sort_keys=True)
    _dump("foods", {"foods": foods})
    _dump("exercises", {"exercises": exercises})
    _dump("diet-plan-matrix", matrix)
    _dump("fitness-math", fmath)
    manifest = {
        "source_repo": "muscleshubfit-cpu/alkemos-aws",
        "source_commit": None,   # يملؤه المستدعي من git (لا اختلاق داخل الملف)
        "files": {k: {"path": os.path.relpath(v, args.repo),
                      "sha256": sha256_file(v)} for k, v in sources.items()},
        "counts": {"foods": len(foods), "exercises": len(exercises),
                   "diet_systems": len(matrix["systems"]),
                   "diet_levels": len(matrix["diet_levels"]),
                   "matrix_foods": len(matrix["matrix_foods"])},
        "utc": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime()),
        "law": ("دفعة 47 — لقطة مرجعية قابلة للاسترجاع والتحقق: القيم حرفية من "
                "الملفات الأربعة بلا تعديل، وبيانات التدريب ليست مرجعًا للحقيقة "
                "أبدًا — المصدر الحاكم هو هذا المستودع المرجعي وحده"),
    }
    _dump("EXTRACTION", manifest)
    print(json.dumps(manifest["counts"], ensure_ascii=False))
    print(f"استُخرجت اللقطات إلى {args.out}")


if __name__ == "__main__":
    sys.exit(main())
