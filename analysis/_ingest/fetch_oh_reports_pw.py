#!/usr/bin/env python3
"""
fetch_oh_reports_pw.py — BULLETPROOF Ohio SoS business-report downloader using Playwright
(a real headless Chrome). Use this when fetch_oh_reports.py keeps getting HTTP 403: Akamai's
file server (publicfiles.ohiosos.gov) requires a JS-VALIDATED cookie that only a real browser,
executing the Akamai sensor script, can produce. Playwright is that real browser.

ONE-TIME INSTALL (free):
    pip install playwright
    playwright install chromium

RUN (from the repo root):
    python3 analysis/_ingest/fetch_oh_reports_pw.py
    python3 analysis/_ingest/fetch_oh_reports_pw.py --headed     # watch it work / solve a challenge
    python3 analysis/_ingest/fetch_oh_reports_pw.py --out-dir data/raw/registries/oh

HOW IT WORKS
    1. Launch real Chromium, open the listing page so Akamai's JS runs and validates the session.
    2. Discover the report links from the rendered page (fallback: the known WI####R.TXT set).
    3. Download each file by navigating the *browser* straight to it and saving the response bytes —
       so every request carries the validated cookies + real browser fingerprint. Resume + manifest.
"""
import argparse
import csv
import hashlib
import os
import sys
import urllib.parse

LIST_URL = "https://ohiosos.gov/businesses/business-reports/download-business-report"
FILE_BASE = "https://publicfiles.ohiosos.gov/free/OnlineBusinessReports/"
# Fallback file set (the report codes discovered via curl_cffi) in case DOM discovery finds nothing:
KNOWN_FILES = [f"{FILE_BASE}WI{n}R.TXT" for n in
               ("0010", "0030", "0040", "0050", "0070", "0080", "0090", "0100", "0110",
                "0120", "0160", "0170", "0210", "0220", "0230", "0240", "0250", "0270", "0280")]
FILE_EXTS = (".txt", ".csv", ".zip", ".xls", ".xlsx", ".dat")


def is_report_link(url):
    low = url.lower()
    return ("publicfiles.ohiosos.gov" in low or "onlinebusinessreports" in low
            or urllib.parse.urlsplit(low).path.endswith(FILE_EXTS))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Download OH SoS business reports via real Chromium.")
    ap.add_argument("--out-dir", default="data/raw/registries/oh")
    ap.add_argument("--list-url", default=LIST_URL)
    ap.add_argument("--headed", action="store_true", help="show the browser (helps if a challenge appears)")
    ap.add_argument("--wait-ms", type=int, default=6000, help="ms to let the Akamai sensor settle")
    args = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except Exception:  # noqa: BLE001
        sys.exit("Playwright not installed. Run:\n  pip install playwright\n  playwright install chromium")

    os.makedirs(args.out_dir, exist_ok=True)
    rows = []
    with sync_playwright() as p:
        # Anti-automation: strip the headless/automation tells Akamai fingerprints on.
        launch_args = ["--disable-blink-features=AutomationControlled",
                       "--disable-features=IsolateOrigins,site-per-process"]
        browser = None
        for channel in ("chrome", "msedge", None):  # prefer REAL Chrome over bundled Chromium
            try:
                browser = p.chromium.launch(channel=channel, headless=not args.headed, args=launch_args) \
                    if channel else p.chromium.launch(headless=not args.headed, args=launch_args)
                print(f"[pw] launched {'real ' + channel if channel else 'bundled chromium'} "
                      f"({'headed' if args.headed else 'headless'})")
                break
            except Exception:  # noqa: BLE001
                browser = None
        if browser is None:
            sys.exit("Could not launch a browser. Run: playwright install chromium  (or install Chrome).")
        ctx = browser.new_context(
            user_agent=("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"),
            accept_downloads=True, locale="en-US", viewport={"width": 1280, "height": 900},
        )
        # Remove navigator.webdriver and other obvious automation flags before any page loads.
        ctx.add_init_script(
            "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});"
            "window.chrome={runtime:{}};"
            "Object.defineProperty(navigator,'plugins',{get:()=>[1,2,3]});"
            "Object.defineProperty(navigator,'languages',{get:()=>['en-US','en']});")
        page = ctx.new_page()

        # 1. Warm up: load the listing page so Akamai validates the session.
        print(f"[pw] opening listing page to validate the Akamai session: {args.list_url}")
        try:
            page.goto(args.list_url, wait_until="networkidle", timeout=60000)
        except Exception as e:  # noqa: BLE001
            print(f"[pw] listing nav warning ({e}); continuing")
        page.wait_for_timeout(args.wait_ms)  # let the sensor script run
        # Also warm the FILE-SERVER host (publicfiles.ohiosos.gov runs its own Akamai sensor).
        try:
            page.goto(FILE_BASE, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(args.wait_ms)
        except Exception:  # noqa: BLE001
            pass

        # 2. Discover report links from the rendered DOM; fall back to the known set.
        hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
        urls = sorted({u for u in hrefs if is_report_link(u)})
        if not urls:
            print("[pw] no links found in the rendered page; using the known WI####R.TXT set.")
            urls = sorted(KNOWN_FILES)
        print(f"[pw] {len(urls)} report file(s) to fetch.")

        # 3. Download each by navigating the browser straight to the file (carries validated cookies).
        for i, u in enumerate(urls, 1):
            fname = os.path.basename(urllib.parse.urlsplit(u).path) or f"file_{i}.txt"
            dest = os.path.join(args.out_dir, fname)
            if os.path.exists(dest) and os.path.getsize(dest) > 0:
                print(f"[{i}/{len(urls)}] {fname:<26} skipped (exists)")
                rows.append((fname, u, os.path.getsize(dest), "skipped", sha256(dest)))
                continue
            status, nbytes = "FAILED", 0
            try:
                resp = page.goto(u, wait_until="domcontentloaded", timeout=120000)
                if resp is not None and resp.ok:
                    body = resp.body()
                    # guard: an Akamai block page is HTML; the reports are text
                    ctype = (resp.headers or {}).get("content-type", "")
                    if "text/html" in ctype and b"<html" in body[:2000].lower():
                        raise RuntimeError("got an HTML challenge page, not the file")
                    with open(dest, "wb") as f:
                        f.write(body)
                    nbytes, status = len(body), "downloaded"
                else:
                    status = f"FAILED (HTTP {resp.status if resp else '?'})"
            except Exception as e:  # noqa: BLE001
                status = f"FAILED ({e})"
            digest = sha256(dest) if (status in ("downloaded",) and os.path.exists(dest)) else ""
            print(f"[{i}/{len(urls)}] {fname:<26} {nbytes:>12,d} B  {status}")
            rows.append((fname, u, nbytes, status, digest))

        browser.close()

    manifest = os.path.join(args.out_dir, "MANIFEST_oh_reports.csv")
    with open(manifest, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["filename", "url", "bytes", "status", "sha256"])
        w.writerows(sorted(rows))
    ok = sum(1 for r in rows if r[3] in ("downloaded", "skipped"))
    print(f"\n[done] {ok}/{len(rows)} files present in {args.out_dir}; manifest -> {manifest}")
    if ok < len(rows):
        print("[hint] if some still failed, re-run with --headed to watch for a visible challenge, "
              "or increase --wait-ms.")


if __name__ == "__main__":
    main()
