#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سجل التحقق الحي لأدلة دفعة 24 — إعادة تقييم استراتيجية اختيار النموذج (ADR-0024).

قراءة-فقط من المصادر العامة (HF API/رؤوس HTTP/صفحات مرجعية) — بلا أسرار (R-35)
وبلا أي تنزيل أوزان وبلا أي تدريب. الهدف: تثبيت التراخيص/الأحجام/الفروع/الحقائق
المرجعية التي يقوم عليها تقرير إعادة التقييم، بتاريخ تحقق صريح.

الاستخدام: python3 scripts/verify_batch24_evidence.py
المخرج: docs/11-training-first-reselection/verification-evidence-2026-12-05.json
"""
import datetime
import json
import os
import re
import sys
import urllib.request

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(SCRIPTS, "..")
OUT = os.path.join(ROOT, "docs", "11-training-first-reselection",
                   "verification-evidence-2026-12-05.json")

UA = {"User-Agent": "AlkemosAI-evidence-check/1.0 (read-only; batch 24)"}


def fetch_json(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def head(url, timeout=25):
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return dict(r.headers)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """لا تتبع تحويل CDN — رأس x-linked-size يظهر في استجابة HF الأولى (302/307)
    ويضيع بعد التحويل (دفعة 25: urllib كان يتبع التحويل فيقرأ رؤوس CDN النهائية
    حيث لا x-linked-size — فشل الفحص الصامت الذي كشفه الإصلاح الفاشل-المغلق)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def head_nofollow(url, timeout=25):
    """HEAD بلا تتبع التحويل: يعيد (رؤوس HTTPMessage، رمز الحالة) — 302/307 هي
    استجابة HF الأصلية وعليها x-linked-size، و200 تعني وصولًا مباشرًا.
    (البقاء على HTTPMessage نفسه — دالة get() فيه غير حساسة لحالة الأحرف، خلاف
    dict() الذي ضيّع X-Linked-Size بأحرف مختلفة عن x-linked-size — دفعة 25)."""
    opener = urllib.request.build_opener(_NoRedirect)
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    try:
        with opener.open(req, timeout=timeout) as r:
            return r.headers, r.status
    except urllib.error.HTTPError as e:
        return (e.headers or {}), e.code


def fetch_text(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="ignore")


def summarize_checks(api_results, gguf_results,
                     expected_models_n, expected_ggufs_n):
    """حسم فاشل-مغلق (إصلاح دفعة 25): كل فحص متوقع يجب أن يكون موجودًا وأن يطابق.

    العيب المُصلَح: كان الحسم القديم
        ``all(v.get("match") for v in api_results.values() if "match" in v)``
    يستثني بنود الأخطاء من التعميم، فإذا فشلت **كل** الفحوص (شبكة مقطوعة مثلًا)
    صارت المجموعة فارغة و``all()`` على الفارغ = True — أي **نجاح زائف بنتائج
    فارغة**. القاعدة بعد الإصلاح: العدد المستقبَل يجب أن يساوي العدد المتوقع،
    وأي بند خطأ أو عدم تطابق = فشل صريح يُعدّ ويُسرّد بالاسم (لا نجاح صامت)."""
    license_failures = sorted(k for k, v in api_results.items()
                              if v.get("match") is not True)
    licenses_ok = (len(api_results) == expected_models_n) and not license_failures
    gguf_failures = sorted(k for k, v in gguf_results.items()
                           if v.get("match") is not True)
    sizes_ok = (len(gguf_results) == expected_ggufs_n) and not gguf_failures
    return {
        "all_candidate_licenses_verified_live": licenses_ok,
        "license_checks_expected": expected_models_n,
        "license_checks_received": len(api_results),
        "license_check_failures": license_failures,
        "gguf_checks_expected": expected_ggufs_n,
        "gguf_checks_received": len(gguf_results),
        "gguf_check_failures": gguf_failures,
        "all_gguf_sizes_match_and_publicly_downloadable": sizes_ok,
        "kaggle_gpu_today": "T4x2 only (P100 retired 2026-09-15 — official announcement)",
        "fail_closed_note": "عدم استلام أي فحص = فشل صريح (لا نجاح زائف بنتائج فارغة — إصلاح دفعة 25)",
    }


def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    evidence = {
        "batch": 24,
        "purpose": "تحقق حي قراءة-فقط من تراخيص/أحجام/فروع مرشحي إعادة التقييم + الحقائق المرجعية للموارد المجانية (تقرير إعادة التقييم §8.2)",
        "checked_at_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "read_only": True,
        "secrets_used": False,
    }

    # (1) تراخيص وبارامترات النماذج المرشحة من HF API
    models = {
        "inception42/Jais-3-32B": "apache-2.0",
        "inception42/Jais-3-7B": "apache-2.0",
        "Qwen/Qwen3.8-27B": "apache-2.0",
        "Qwen/Qwen3.6-35B-A3B": "apache-2.0",
        "Qwen/Qwen3.5-9B": "apache-2.0",
        "google/gemma-4-12B-it": "apache-2.0",
        "openai/gpt-oss-20b": "apache-2.0",
        "ornith-ai/Ornith-1.5-9B": "mit",
        "QCRI/Fanar-1-9B": "apache-2.0",
    }
    api_results = {}
    for repo, expected in models.items():
        try:
            d = fetch_json(f"https://huggingface.co/api/models/{repo}")
            lic = [t.split(":", 1)[1] for t in d.get("tags", []) if t.startswith("license:")]
            api_results[repo] = {
                "license_tags": lic,
                "expected": expected,
                "match": expected in lic,
                "total_params": (d.get("safetensors") or {}).get("total"),
                "last_modified": d.get("lastModified"),
            }
        except Exception as e:  # noqa: BLE001
            api_results[repo] = {"error": repr(e)}
    evidence["hf_api_license_and_params"] = api_results

    # Fanar-2: غير متاح للتنزيل العام (خلف مصادقة) — تحقق السلوك
    try:
        fetch_json("https://huggingface.co/api/models/QCRI/Fanar-2-27B")
        evidence["fanar_2_publicly_downloadable"] = True
    except Exception as e:  # noqa: BLE001
        evidence["fanar_2_publicly_downloadable"] = False
        evidence["fanar_2_note"] = f"غير متاح للتنزيل العام (استجابة: {type(e).__name__}) — خارج الترشح"

    # (2) أحجام ملفات GGUF (x-linked-size من رؤوس HTTP) — قابلية التنزيل العلني
    ggufs = {
        "IFM/Jais-3-32B-GGUF/Jais-3-32B-Q4_K_M.gguf": 21_075_786_688,
        "unsloth/Qwen3.8-27B-GGUF/Qwen3.8-27B-UD-Q4_K_M.gguf": 16_564_259_744,
        "unsloth/Qwen3.6-35B-A3B-GGUF/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf": 22_134_528_992,
        "unsloth/gemma-4-26B-A4B-it-GGUF/gemma-4-26B-A4B-it-UD-Q4_K_M.gguf": 16_947_541_728,
        "unsloth/Qwen3.5-9B-GGUF/Qwen3.5-9B-Q4_K_M.gguf": 5_680_522_464,
        "IFM/Jais-3-7B-GGUF/Jais-3-7B-Q4_K_M.gguf": 5_592_226_016,
    }
    gguf_results = {}
    for path, expected in ggufs.items():
        try:
            # المسار في الجدول أعلاه بصيغة <repo>/<file> — يُبنى رابط resolve منه هنا
            url = f"https://huggingface.co/{path.rsplit('/', 1)[0]}/resolve/main/{path.rsplit('/', 1)[1]}"
            h, code = head_nofollow(url)
            # الحجم الموثوق: x-linked-size من استجابة HF الأولى (302/307) —
            # وcontent-length حصرًا عند وصول مباشر 200 (طول جسم التحويل ليس حجم الملف)
            size = h.get("x-linked-size")
            if size is None and code == 200:
                size = h.get("content-length")
            gguf_results[path] = {
                "http_status": code,
                "publicly_downloadable": code in (200, 302, 307),
                "x_linked_size": int(size) if size else None,
                "expected_bytes": expected,
                "match": (int(size) == expected) if size else False,
            }
        except Exception as e:  # noqa: BLE001
            gguf_results[path] = {"error": repr(e)}
    evidence["gguf_public_download_sizes"] = gguf_results

    # (3) فروع نقاط تحقق تدريب الناشر لJais-3-32B (CPT/Cooldown/FTPO/SFT)
    refs = fetch_json("https://huggingface.co/api/models/inception42/Jais-3-32B/refs")
    branches = [b["name"] for b in refs.get("branches", [])]
    evidence["jais_3_32b_official_checkpoints"] = {
        "branches": branches,
        "training_checkpoints_present": all(b in branches for b in ("CPT", "Cooldown", "FTPO", "SFT")),
        "note": "البطاقة الحالية لا تذكر «Adapters» أو «HF Jobs» — التصحيح الموثق في التقرير §2.3-2",
    }

    # (4) فهرس نماذج Unsloth: هل يدرج Jais؟ (نتيجة متوقعة: لا)
    unsloth_index = fetch_text("https://docs.unsloth.ai/models")
    evidence["unsloth_models_directory_lists_jais"] = "jais" in unsloth_index.lower()

    # (5) الحقائق المرجعية للموارد المجانية (استجابة الصفحات + مقتطفات موثقة)
    refs_pages = {}
    for name, url, needle in (
        ("kaggle_p100_retirement_announcement", "https://www.kaggle.com/discussions/product-announcements/735239", "P100"),
        ("huggingface_pricing_page", "https://huggingface.co/pricing", "Pro"),
        ("lightning_pricing_page", "https://lightning.ai/pricing", "free"),
    ):
        try:
            txt = fetch_text(url)
            refs_pages[name] = {
                "url": url,
                "reachable": True,
                "contains_expected_text": needle.lower() in txt.lower(),
            }
        except Exception as e:  # noqa: BLE001
            refs_pages[name] = {"url": url, "reachable": False, "error": repr(e)}
    evidence["reference_pages"] = refs_pages

    # (6) مقتطفات أقوال Unsloth الموثقة في التقرير (تحقق نصي مباشر — بمسافات متسامحة
    #     لأن الصفحة HTML قد تستخدم كيانات ومحارف غير قياسية في الفراغات والشرطات)
    def _normalize(s):
        s = re.sub(r"<[^>]+>", " ", s.replace("&gt;", ">").replace("\u2011", "-"))
        return re.sub(r"\s+", " ", s)

    unsloth_claims = {}
    for name, url, needles in (
        ("gemma4_31b_qlora_22gb_26b_lora_over_40gb",
         "https://unsloth.ai/docs/models/gemma-4/train",
         ["31B QLoRA works with 22GB", "26B-A4B LoRA needs >40GB", "Kaggle"]),
        ("qwen35_qlora_not_recommended",
         "https://unsloth.ai/docs/models/qwen3.5/fine-tune",
         ["It is not recommended to do QLoRA (4-bit) training on the Qwen3.5 models",
          "LoRA works on 74GB"]),
    ):
        try:
            plain = _normalize(fetch_text(url))
            unsloth_claims[name] = {
                "url": url,
                "claims_present": {n: (n in plain) for n in needles},
            }
        except Exception as e:  # noqa: BLE001
            unsloth_claims[name] = {"url": url, "error": repr(e)}
    evidence["unsloth_documented_claims"] = unsloth_claims

    # خلاصة الحسم الآلية (إصلاح دفعة 25: فاشل-مغلق — لا نجاح بنتائج فارغة)
    evidence["summary"] = summarize_checks(api_results, gguf_results,
                                          len(models), len(ggufs))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(evidence, f, ensure_ascii=False, indent=2)
    print(f"OK — سجل التحقق مكتوب: {os.path.relpath(OUT, ROOT)}")
    print(json.dumps(evidence["summary"], ensure_ascii=False, indent=2))
    ok = (evidence["summary"]["all_candidate_licenses_verified_live"]
          and evidence["summary"]["all_gguf_sizes_match_and_publicly_downloadable"])
    if not ok:
        print("تحذير: فحوص ناقصة/فاشلة (انظر الفشل المسرد بالاسم أعلاه) — "
              "راجع السجل قبل الاستشهاد", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
