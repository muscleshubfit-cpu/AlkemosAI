# -*- coding: utf-8 -*-
"""إثبات اكتشاف طفرات الجولة السادسة في نسخ ظل — CPU فقط وبلا شبكة.

كل طفرة تُطبق على نسخة مؤقتة من scripts، مع روابط للبيانات القراءة-فقط، ثم
يُشغّل test_m3_canary.py نفسه. النجاح المطلوب هو فشل الاختبار المسؤول وظهور
[FAIL]، لا مجرد خرج غير صفري. النسخة السليمة تُشغّل أولًا كشاهد مضاد.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KERNEL = "scripts/kaggle/m3_canary_jais32b.py"
LIB = "scripts/kaggle/m3_canary_lib.py"
COORD = "scripts/kaggle/m3_canary_push_run.py"
SELECTED = ("t26_quality_acceptance_gate", "t36_allocator_behavior",
            "t37_c7_cap_behavior", "t38_submission_defaults_behavior",
            "t39_clean_base_and_training_contract")
PASS, FAIL = [], []


def check(name, ok, detail=""):
    (PASS if ok else FAIL).append(name)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}", flush=True)
    if detail:
        print(detail, flush=True)


def mutate(path, old, new):
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise ValueError(f"الطفرة لا تطابق موضعًا واحدًا في {path}: {old!r} "
                         f"count={text.count(old)}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def run_shadow(work, changes):
    shadow = Path(work) / "repo"
    shutil.copytree(ROOT / "scripts", shadow / "scripts")
    for name in ("datasets", "evaluation", "references", "memory", "decisions",
                 "docs", "registry", "research", "skills", "training",
                 "adapters", "engine", ".github"):
        if (ROOT / name).exists():
            os.symlink(ROOT / name, shadow / name)
    for relative, old, new in changes:
        mutate(shadow / relative, old, new)
    env = dict(os.environ, ALKEMOS_M3C_TESTS=",".join(SELECTED),
               PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run(
        [sys.executable, str(shadow / "scripts" / "test_m3_canary.py")],
        cwd=shadow, env=env, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, timeout=90, check=False)
    return result.returncode, result.stdout


def main():
    mutations = [
        ("allocator_false", "M3C-T36",
         [(KERNEL, '"expandable_segments:True")', '"expandable_segments:False")')]),
        ("allocator_empty", "M3C-T36",
         [(KERNEL, '"expandable_segments:True")', '"" )')]),
        ("allocator_after_torch", "M3C-T36",
         [(KERNEL, "    configure_training_allocator()\n    import torch", "    import torch"),
          (KERNEL, "    import torch.utils.checkpoint  # noqa: E402",
           "    configure_training_allocator()\n    import torch.utils.checkpoint  # noqa: E402")]),
        ("c7_kernel_15", "M3C-T37",
         [(KERNEL, "C7_VRAM_CAP_GB = 14.0", "C7_VRAM_CAP_GB = 15.0")]),
        ("c7_evaluate_default_15", "M3C-T37",
         [(LIB, "def evaluate_criteria(vram_peak_per_gpu_gb=None, vram_cap_gb=14.0,",
           "def evaluate_criteria(vram_peak_per_gpu_gb=None, vram_cap_gb=15.0,")]),
        ("c7_assessment_default_15", "M3C-T37",
         [(LIB, "def vram_cap_assessment(vram_peak_per_gpu_gb, cap_gb=14.0):",
           "def vram_cap_assessment(vram_peak_per_gpu_gb, cap_gb=15.0):")]),
        ("q1_disabled", "M3C-T26",
         [(LIB, '    return {\n        "gates": gates,',
           '    gates["Q1_num_no_regression"] = True\n    return {\n        "gates": gates,')]),
        ("q5_disabled", "M3C-T26",
         [(LIB, '    return {\n        "gates": gates,',
           '    gates["Q5_zero_truncated_after"] = True\n    return {\n        "gates": gates,')]),
        ("q5_truncation_allowed_when_scored", "M3C-T26",
         [(LIB, 'r.get("truncated_after") is not True for r in rows',
           '(r.get("truncated_after") is not True or r.get("num_score_after") is not None) for r in rows')]),
        ("resume_kernel_default", "M3C-T38",
         [(COORD, 'ap.add_argument("--resume-kernel", default=None,',
           'ap.add_argument("--resume-kernel", default="owner/previous",')]),
        ("resume_kernel_sources_fallback", "M3C-T38",
         [(COORD, '"kernel_sources": [args.resume_kernel] if args.resume_kernel else [],',
           '"kernel_sources": [args.resume_kernel] if args.resume_kernel else ["owner/previous"],')]),
        ("machine_p100", "M3C-T38",
         [(COORD, '"machine_shape": "NvidiaTeslaT4"',
           '"machine_shape": "NvidiaTeslaP100"')]),
        ("clean_base_guard_neutralised", "M3C-T39",
         [(KERNEL, "    if THERAPEUTIC_CLEAN_BASE:", "    if False and THERAPEUTIC_CLEAN_BASE:")]),
        ("learning_rate_changed", "M3C-T39",
         [(KERNEL, "LR, WARMUP_STEPS = 1e-4, 20", "LR, WARMUP_STEPS = 2e-4, 20")]),
        ("dataset_reverted_to_defective_v05", "M3C-T39",
         [(KERNEL, 'DATASET_VERSION = "v0.6-grounded"',
           'DATASET_VERSION = "v0.5-grounded"')]),
    ]
    with tempfile.TemporaryDirectory(prefix="m3c-r6-mutations-") as work:
        code, output = run_shadow(Path(work), [])
        clean_ok = code == 0 and f"== الخلاصة: {len(SELECTED)} PASS · 0 FAIL ==" in output
        check("شاهد مضاد: النسخة السليمة تنجز الفحوص الخمسة المختارة", clean_ok,
              output[-1800:] if not clean_ok else "")
        for name, expected_test, changes in mutations:
            folder = Path(work) / name
            folder.mkdir()
            try:
                code, output = run_shadow(folder, changes)
                detected = code != 0 and f"[FAIL] {expected_test}" in output
                check(f"طفرة {name}: اكتُشفت وفشل {expected_test}", detected,
                      output[-2200:] if not detected else "")
            except Exception as exc:
                check(f"طفرة {name}: اكتُشفت وفشل {expected_test}", False,
                      f"{type(exc).__name__}: {exc}")
    print(f"\n== الخلاصة: {len(PASS)} PASS · {len(FAIL)} FAIL ==")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
