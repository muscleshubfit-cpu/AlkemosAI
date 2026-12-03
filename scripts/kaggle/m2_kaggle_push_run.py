#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# m2_kaggle_push_run.py — منسّق دفع/مراقبة/جمع بطارية M2 على Kaggle (دفعة 18)
# =============================================================================
# الغرض: تشغيل دفتر scripts/kaggle/m2_kaggle_battery.py على جلسة Kaggle GPU
# (فئة 20B+) آليًا من داخل GitHub Actions — بلا أي أسرار في الكود أو الدفتر
# (R-35): الاعتماد الوحيد متغير البيئة KAGGLE_API_TOKEN (قيمة سر KAGGLE_KEY
# في المستودع — مفتاح KGAT) الذي يستخدمه عميل kaggle الرسمي داخل بيئة السير.
#
# القنوات الثلاث لهذا السكربت (كلها قراءة-فقط تجاه كل شيء عدا دفعة الدفتر نفسه):
#   1) تحقق حي من الترخيص/الحجم لكل مرشح عبر HF API العام قبل الدفع (ADR-0022).
#   2) دفع الدفتر كنواة Kaggle خاصة (GPU T4×2 = machine_shape NvidiaTeslaT4 ·
#      الإنترنت مفعّل) ومراقبة حالتها حتى الاكتمال/الخطأ.
#   3) تنزيل مخرجات النواة (نتائج البطارية/المجسات + kaggle-session-meta.json)
#      إلى مجلد محلي — الالتزام بها يتم في خطوات السير اللاحقة (نفس نمط
#      m2-battery-gguf: التزام فوري بنتائج البطارية ثم المجسات if:always).
#
# لا يبدأ هذا السكربت تدريب أوزان ولا يعدل البطارية القانونية ولا يمس إنتاج
# Alkemos ولا ينشئ أي التزام مالي (D-11 · ADR-0022 · R-35 · R-41).
#
# الاستخدام (داخل سير m2-kaggle-battery):
#   KAGGLE_API_TOKEN=... python3 scripts/kaggle/m2_kaggle_push_run.py \
#     --model-key jais-3-32b --kaggle-user alkemosai \
#     --download-dir /tmp/kernel-out [--full-162] [--collect-only] \
#     [--max-wait-minutes 300] [--battery-max-tokens 2048] \
#     [--probes-max-tokens 2560] [--n-ctx 4096]
# =============================================================================

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BATTERY_SCRIPT = os.path.join(HERE, "m2_kaggle_battery.py")

ALLOWED_LICENSES = ("apache-2.0", "mit")  # ADR-0011/ADR-0022
TERMINAL_OK = {"COMPLETE"}
TERMINAL_FAIL = {"ERROR", "CANCEL_REQUESTED", "CANCEL_ACKNOWLEDGED"}

# حقول الإعدادات في رأس الدفتر التي يستبدلها المنسّق حسب المدخلات (لا اجتهاد
# داخل الدفتر — كل قيمة تأتي من سطر الأوامر الموثق في السير)
# نمط موحد لمجموعتين حصرًا: (البادئة بما فيها '=') (الذيل: فراغات/تعليق) —
# درس التشغيل 47149303912: نمط ثلاثي المجموعات لـFULL_162 جعل الاستبدال يطابق
# مجموعة القيمة (True/False) بدل الذيل فنشأ 'FULL_162 = FalseFalse' وأفشل النواة
SUBSTITUTIONS = [
    ("MODEL_KEY", re.compile(r'^(\s*MODEL_KEY\s*=\s*)"[^"]*"(\s*(?:#.*)?)$', re.M)),
    ("FULL_162", re.compile(r"^(\s*FULL_162\s*=\s*)(?:True|False)(\s*(?:#.*)?)$", re.M)),
    ("N_CTX", re.compile(r"^(\s*N_CTX\s*=\s*)\d+(\s*(?:#.*)?)$", re.M)),
    ("BATTERY_MAX_TOKENS", re.compile(r"^(\s*BATTERY_MAX_TOKENS\s*=\s*)\d+(\s*(?:#.*)?)$", re.M)),
    ("PROBES_MAX_TOKENS", re.compile(r"^(\s*PROBES_MAX_TOKENS\s*=\s*)\d+(\s*(?:#.*)?)$", re.M)),
]


def sh(cmd, **kw):
    print(f"$ {' '.join(cmd)}", flush=True)
    return subprocess.run(cmd, check=False, **kw)


def hf_verify(repo_path, expected_size, retries=5, pause=15):
    """إعادة تحقق حية للمرشح قبل الدفع (قراءة-فقط — HF API العام بلا توكن)
    مع إعادة محاولة عند 429/5xx (حد المعدل للطلبات المجهولة عابر)."""
    out = {"repo": repo_path}
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(f"https://huggingface.co/api/models/{repo_path}", method="GET")
            req.add_header("User-Agent", "AlkemosAI-M2-push")
            with urllib.request.urlopen(req, timeout=60) as r:
                meta = json.loads(r.read().decode())
            tags = [t[len("license:"):] for t in meta.get("tags", []) if t.startswith("license:")]
            out["license_tags"] = tags
            out["gated"] = bool(meta.get("gated", False))
            out["license_ok"] = any(t.lower() in ALLOWED_LICENSES for t in tags)
            out["size_ok"] = True  # الحجم يقاس في الدفتر نفسه عند التنزيل (خطوة 4)
            out["recorded_size"] = expected_size
            out["attempts"] = attempt
            return out
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503) and attempt < retries:
                time.sleep(pause * attempt)
                continue
            break
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(pause)
    out["license_ok"] = False
    out["error"] = last_err
    return out


def build_kernel_source(args):
    src = open(BATTERY_SCRIPT, encoding="utf-8").read()
    values = {
        "MODEL_KEY": f'"{args.model_key}"',
        "FULL_162": "True" if args.full_162 else "False",
        "N_CTX": str(args.n_ctx),
        "BATTERY_MAX_TOKENS": str(args.battery_max_tokens),
        "PROBES_MAX_TOKENS": str(args.probes_max_tokens),
    }
    for name, pat in SUBSTITUTIONS:
        val = values[name]
        new_src, n = pat.subn(lambda m: f"{m.group(1)}{val}{m.group(2) or ''}", src, count=1)
        if n != 1:
            raise RuntimeError(f"تعذر ضبط حقل {name} في رأس الدفتر — تحقق من المصدر")
        src = new_src
    return src


def main():
    ap = argparse.ArgumentParser(description="دفع/مراقبة/جمع بطارية M2 على Kaggle")
    ap.add_argument("--model-key", required=True, help="مفتاح النموذج من MODELS في الدفتر")
    ap.add_argument("--kaggle-user", required=True, help="اسم مستخدم Kaggle (مالك النواة)")
    ap.add_argument("--download-dir", required=True, help="مجلد تنزيل مخرجات النواة")
    ap.add_argument("--full-162", action="store_true", help="البطارية الكاملة 162 (افتراضيًا عينة 36)")
    ap.add_argument("--collect-only", action="store_true",
                    help="بلا دفع — مراقبة آخر نسخة قائمة وجمع مخرجاتها (لفشل التجميع بعد مهلة)")
    ap.add_argument("--max-wait-minutes", type=int, default=300, help="سقف الانتظار (دقائق)")
    ap.add_argument("--battery-max-tokens", type=int, default=2048)
    ap.add_argument("--probes-max-tokens", type=int, default=2560)
    ap.add_argument("--n-ctx", type=int, default=4096)
    ap.add_argument("--poll-seconds", type=int, default=60)
    args = ap.parse_args()

    # 1) قراءة تعريف النموذج من رأس الدفتر نفسه (مصدر واحد للحقيقة — لا تكرار):
    #    قسم الإعدادات فقط (تعريفات صرفة — بلا كود تنفيذي)
    battery_src = open(BATTERY_SCRIPT, encoding="utf-8").read()
    config_block = battery_src.split("# ----------------------------- الإعدادات (عدّل هنا) --------------------------")[1] \
                          .split("# -----------------------------------------------------------------------------")[0]
    ns = {}
    exec(compile(config_block, "battery-config", "exec"), ns)
    MODELS, PRIORITY = ns["MODELS"], ns["PRIORITY"]
    if args.model_key not in MODELS:
        raise SystemExit(f"مفتاح نموذج غير معروف: {args.model_key} (المعروف: {list(MODELS)})")
    cfg = MODELS[args.model_key]
    slug = "m2-battery-" + re.sub(r"[^a-z0-9]+", "-", args.model_key.lower()).strip("-")
    kernel_ref = f"{args.kaggle_user}/{slug}"
    repo_path = cfg["url"].split("huggingface.co/")[1].split("/resolve/")[0]

    print(f"المرشح: {cfg['alias']} ({cfg['params']}) · الترخيص المسجل: {cfg['license']}")
    print(f"النواة: {kernel_ref}")

    # 2) تحقق حي من الترخيص (ADR-0022) — قبل أي دفع أو استهلاك
    v = hf_verify(repo_path, cfg["size_bytes"])
    print("تحقق HF الحي:", json.dumps(v, ensure_ascii=False))
    if not v.get("license_ok"):
        raise SystemExit(f"فشل تحقق الترخيص الحي لـ{repo_path} — المسموح {ALLOWED_LICENSES} حصرًا (ADR-0011/0022)")

    # 3) عميل Kaggle (المصادقة بمتغير البيئة KAGGLE_API_TOKEN — لا يطبع أي سر)
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except Exception as e:
        raise SystemExit(f"تعذر استيراد عميل kaggle (هل ثُبت؟): {e}")
    api = KaggleApi()
    api.authenticate()

    # قراءة الحصة قبل التشغيل (قراءة-فقط — R-41: توثيق الاستهلاك)
    # حقول ApiAcceleratorQuota الفعلية: time_used / total_time_allowed (timedelta)
    def _quota_hrs(qobj):
        if qobj is None or qobj.total_time_allowed is None:
            return None
        return {
            "used_hrs": round(qobj.time_used.total_seconds() / 3600, 2) if qobj.time_used else 0.0,
            "reserved_hrs": round(qobj.time_reserved.total_seconds() / 3600, 2) if qobj.time_reserved else 0.0,
            "total_hrs": round(qobj.total_time_allowed.total_seconds() / 3600, 2),
        }

    try:
        q = api.quota_view()
        print("حصة GPU قبل التشغيل:", json.dumps(_quota_hrs(q.gpu_quota), ensure_ascii=False),
              "· التجديد:", q.quota_refresh_time)
        quota_before = {"gpu": _quota_hrs(q.gpu_quota), "tpu": _quota_hrs(q.tpu_quota),
                        "refresh": str(q.quota_refresh_time)}
    except Exception as e:
        print(f"تحذير: تعذر قراءة الحصة قبل التشغيل ({e})")
        quota_before = None

    os.makedirs(args.download_dir, exist_ok=True)

    if not args.collect_only:
        # 4) بناء مجلد النواة (ميتاداتا + مصدر الدفتر بالقيم المعوضة) ثم الدفع
        kdir = os.path.join(args.download_dir, "_kernel")
        os.makedirs(kdir, exist_ok=True)
        source = build_kernel_source(args)
        with open(os.path.join(kdir, "kernel.py"), "w", encoding="utf-8") as f:
            f.write(source)
        meta = {
            "id": kernel_ref,
            "title": slug,
            "code_file": "kernel.py",
            "language": "python",
            "kernel_type": "script",
            "is_private": True,
            "enable_gpu": True,           # GPU T4 x2 — دليل التشغيل §2
            "enable_tpu": False,
            "enable_internet": True,      # استنساخ المستودع + تنزيل GGUF (كله عام)
            "machine_shape": "NvidiaTeslaT4",  # T4×2 حسب عميل kaggle الرسمي
            "dataset_sources": [],
            "competition_sources": [],
            "kernel_sources": [],
            "model_sources": [],
        }
        with open(os.path.join(kdir, "kernel-metadata.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
        print("ميتاداتا النواة:", json.dumps(meta, ensure_ascii=False))
        resp = api.kernels_push(kdir)
        if resp is None or getattr(resp, "error", None):
            raise SystemExit(f"فشل دفع النواة: {getattr(resp, 'error', 'لا استجابة')}")
        print(f"دُفعت النواة — النسخة {resp.version_number} · {resp.url}")

    # 5) المراقبة حتى حالة نهائية أو سقف الوقت
    deadline = time.time() + args.max_wait_minutes * 60
    status, failure = None, ""
    while True:
        r = api.kernels_status(kernel_ref)
        status = r.status.name if hasattr(r.status, "name") else str(r.status)
        failure = r.failure_message or ""
        print(f"[{time.strftime('%H:%M:%S')}] حالة النواة: {status}" + (f" — {failure}" if failure else ""),
              flush=True)
        if status in TERMINAL_OK or status in TERMINAL_FAIL:
            break
        if time.time() > deadline:
            print(f"::warning::انتهى سقف الانتظار ({args.max_wait_minutes} دقيقة) والنواة {status} — "
                  "النواة تكمل على Kaggle؛ أعِد تشغيل السير بـcollect-only لجمع النتائج عند اكتمالها")
            raise SystemExit(2)
        time.sleep(args.poll_seconds)

    # 6) جلب المخرجات (حتى عند الخطأ — الأدلة الجزئية أدلة) وقراءة الحصة بعده
    files, _ = api.kernels_output(kernel_ref, path=args.download_dir, force=True)
    print("ملفات المخرجات المنزّلة:", files)
    try:
        q = api.quota_view()
        quota_after = {"gpu": _quota_hrs(q.gpu_quota), "tpu": _quota_hrs(q.tpu_quota),
                       "refresh": str(q.quota_refresh_time)}
        print("حصة GPU بعد التشغيل:", json.dumps(quota_after, ensure_ascii=False))
    except Exception as e:
        quota_after = None
        print(f"تحذير: تعذر قراءة الحصة بعد التشغيل ({e})")

    evidence = {
        "kernel_ref": kernel_ref, "kernel_url": f"https://www.kaggle.com/code/{kernel_ref}",
        "model_key": args.model_key, "alias": cfg["alias"], "status": status,
        "failure_message": failure or None, "hf_verify": v,
        "quota_before": quota_before, "quota_after": quota_after,
        "battery_max_tokens": args.battery_max_tokens,
        "probes_max_tokens": args.probes_max_tokens, "n_ctx": args.n_ctx,
        "full_162": args.full_162, "collect_only": args.collect_only,
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(os.path.join(args.download_dir, "kaggle-run-evidence.json"), "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=1)

    if status in TERMINAL_FAIL:
        print(f"::error::النواة انتهت بحالة {status} — {failure}")
        raise SystemExit(1)
    print(f"اكتملت النواة ({status}) — المخرجات في {args.download_dir}")


if __name__ == "__main__":
    main()
