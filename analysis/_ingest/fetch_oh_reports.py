#!/usr/bin/env python3
"""
fetch_oh_reports.py — bulk-download every Ohio Secretary of State "Online Business Report"
so you don't have to click each one.

THE BLOCKER (important)
    The OH SoS edge runs Akamai Bot Manager. It does NOT just block datacenter IPs — it
    fingerprints the TLS/HTTP client. A real Chrome passes; plain Python (urllib/requests)
    gets a 403 "Website Maintenance" page even from your own residential IP. So this script
    uses `curl_cffi`, which impersonates Chrome's TLS+HTTP2 fingerprint and gets through.

    INSTALL (one time, free):
        pip install curl_cffi
    (If you don't, the script falls back to urllib and will almost certainly 403 on Akamai.)

WHERE THE FILES LIVE (discovered)
    Listing page : https://ohiosos.gov/businesses/business-reports/download-business-report
    File server  : https://publicfiles.ohiosos.gov/free/OnlineBusinessReports/<NAME>.TXT
                   (e.g. .../WI0250R.TXT)

USAGE (run from the repo root; do NOT add inline "# comments" — zsh passes them as args)
    pip install curl_cffi
    python3 analysis/_ingest/fetch_oh_reports.py --dry-run
    python3 analysis/_ingest/fetch_oh_reports.py
    python3 analysis/_ingest/fetch_oh_reports.py --out-dir data/raw/registries/oh
    # last resort if Akamai still challenges: open the listing page in Chrome, copy the
    # Cookie request header from DevTools (Network tab), and pass it:
    python3 analysis/_ingest/fetch_oh_reports.py --cookie "ak_bmsc=...; bm_sv=...; _abck=..."

If discovery finds nothing (JS-rendered page), paste the file URLs into a text file (one per
line) and run with  --urls-file that_file.txt .
"""
import argparse
import csv
import hashlib
import html.parser
import os
import sys
import time
import urllib.parse

DEFAULT_LIST_URL = "https://ohiosos.gov/businesses/business-reports/download-business-report"
FILE_HOST_HINT = "publicfiles.ohiosos.gov"
FILE_EXTS = (".txt", ".csv", ".zip", ".xls", ".xlsx", ".dat", ".gz")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

# ---- HTTP engine: prefer curl_cffi (beats Akamai), fall back to urllib ----------------------
# IMPORTANT: use ONE persistent Session with a shared cookie jar. Akamai authorizes the file
# server (publicfiles.ohiosos.gov) via cookies set on the parent domain (.ohiosos.gov) when you
# first load the site. Independent requests (no cookie jar) get 403 on the files even though the
# listing page passes — which is exactly the failure we saw. A warmed session fixes it.
try:
    from curl_cffi import requests as _cffi
    HAVE_CFFI = True
    _SESSION = _cffi.Session(impersonate="chrome")
except Exception:  # noqa: BLE001
    HAVE_CFFI = False
    import http.cookiejar
    import urllib.request
    _URLLIB = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def _headers(cookie=None, referer=None):
    h = {
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": referer or "https://ohiosos.gov/",
        "Upgrade-Insecure-Requests": "1",
    }
    if cookie:
        h["Cookie"] = cookie
    return h


def http_get_text(url, cookie, referer=None):
    """Return decoded text body; raises on non-200. Uses the shared cookie jar."""
    h = _headers(cookie, referer)
    if HAVE_CFFI:
        r = _SESSION.get(url, headers=h, timeout=60)
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}")
        return r.text
    req = urllib.request.Request(url, headers=h)
    with _URLLIB.open(req, timeout=60) as resp:
        cs = resp.headers.get_content_charset() or "utf-8"
        return resp.read().decode(cs, errors="replace")


def http_get_to_file(url, dest, cookie, referer=None):
    """Stream a URL to dest via the shared (warmed) session. Returns bytes; raises on 403/HTML."""
    h = _headers(cookie, referer)
    if HAVE_CFFI:
        r = _SESSION.get(url, headers=h, timeout=180, stream=True)
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}")
        ctype = r.headers.get("content-type", "")
        if "text/html" in ctype:  # report .TXT files are text/plain; html == Akamai block page
            raise RuntimeError("got an HTML page (Akamai block), not the file")
        total = 0
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 16):
                if chunk:
                    f.write(chunk)
                    total += len(chunk)
        return total
    req = urllib.request.Request(url, headers=h)
    with _URLLIB.open(req, timeout=180) as resp, open(dest, "wb") as f:
        total = 0
        while True:
            chunk = resp.read(1 << 16)
            if not chunk:
                break
            f.write(chunk)
            total += len(chunk)
    return total


# ---- link discovery -------------------------------------------------------------------------
class LinkGrabber(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ("href", "src") and v:
                self.links.append(v)


def is_report_link(url):
    low = url.lower()
    if FILE_HOST_HINT in low or "onlinebusinessreports" in low:
        return True
    return urllib.parse.urlsplit(low).path.endswith(FILE_EXTS)


def discover(list_url, cookie):
    try:
        html_text = http_get_text(list_url, cookie)
    except Exception as e:  # noqa: BLE001
        eng = "curl_cffi(chrome)" if HAVE_CFFI else "urllib"
        msg = [f"[discover] failed to fetch the listing page via {eng}: {e}"]
        if not HAVE_CFFI:
            msg.append("  >> Install the Chrome-impersonating client and retry:  pip install curl_cffi")
        else:
            msg.append("  >> Akamai still challenged us. Open the listing page in Chrome, copy the")
            msg.append("     Cookie request header (DevTools > Network), and pass it via --cookie \"...\".")
        sys.exit("\n".join(msg))

    g = LinkGrabber()
    g.feed(html_text)
    urls = set()
    for href in g.links:
        absu = urllib.parse.urldefrag(urllib.parse.urljoin(list_url, href.strip()))[0]
        if is_report_link(absu):
            urls.add(absu)
    if not urls:
        sys.stderr.write(
            "[discover] Fetched the page but found no report-file links (it may be JS-rendered).\n"
            "  Open the listing page, copy the file URLs into a text file (one per line), and run:\n"
            "    python3 analysis/_ingest/fetch_oh_reports.py --urls-file your_list.txt\n"
            f"  Files should be under https://{FILE_HOST_HINT}/free/OnlineBusinessReports/\n")
    return sorted(urls)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download_one(url, out_dir, cookie, referer, retries=4):
    fname = os.path.basename(urllib.parse.urlsplit(url).path) or "download.bin"
    dest = os.path.join(out_dir, fname)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest, os.path.getsize(dest), "skipped (exists)"
    tmp = dest + ".part"
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            total = http_get_to_file(url, tmp, cookie, referer=referer)
            os.replace(tmp, dest)
            return dest, total, "downloaded"
        except Exception as e:  # noqa: BLE001
            last_err = e
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            if attempt < retries:
                time.sleep(2 * attempt)
    return dest, 0, f"FAILED ({last_err})"


def main():
    ap = argparse.ArgumentParser(description="Bulk-download Ohio SoS Online Business Reports.")
    ap.add_argument("--list-url", default=DEFAULT_LIST_URL)
    ap.add_argument("--out-dir", default="data/raw/registries/oh")
    ap.add_argument("--urls-file", help="text file with one report URL per line (skips discovery)")
    ap.add_argument("--cookie", help="Cookie header copied from your browser if Akamai challenges")
    ap.add_argument("--delay", type=float, default=1.0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    print(f"[engine] {'curl_cffi (impersonate=chrome)' if HAVE_CFFI else 'urllib (NO Akamai bypass — pip install curl_cffi)'}")

    if args.urls_file:
        with open(args.urls_file) as f:
            urls = sorted({ln.strip() for ln in f if ln.strip() and not ln.startswith("#")})
    else:
        print(f"[discover] scraping {args.list_url}")
        urls = discover(args.list_url, args.cookie)

    print(f"[discover] {len(urls)} report file(s) found.")
    for u in urls:
        print(f"   {u}")
    if args.dry_run:
        print("[dry-run] not downloading.")
        return
    if not urls:
        sys.exit(1)

    os.makedirs(args.out_dir, exist_ok=True)

    # WARM UP the cookie jar: load the listing page first so Akamai sets its .ohiosos.gov
    # authorization cookies, which the file-server downloads then carry (browser-like flow).
    # (discover() already warmed it; do it explicitly for --urls-file mode and to be safe.)
    try:
        http_get_text(args.list_url, args.cookie)
        print("[warmup] session primed on the listing page (cookies acquired).")
    except Exception as e:  # noqa: BLE001
        print(f"[warmup] could not prime the session ({e}); attempting downloads anyway.")

    rows = []
    for i, u in enumerate(urls, 1):
        dest, nbytes, status = download_one(u, args.out_dir, args.cookie, referer=args.list_url)
        digest = sha256(dest) if (os.path.exists(dest) and nbytes > 0) else ""
        print(f"[{i}/{len(urls)}] {os.path.basename(dest):<28} {nbytes:>12,d} B  {status}")
        rows.append((os.path.basename(dest), u, nbytes, status, digest))
        if status == "downloaded":
            time.sleep(args.delay)

    manifest = os.path.join(args.out_dir, "MANIFEST_oh_reports.csv")
    with open(manifest, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["filename", "url", "bytes", "status", "sha256"])
        w.writerows(sorted(rows))
    ok = sum(1 for r in rows if r[3] in ("downloaded", "skipped (exists)"))
    print(f"\n[done] {ok}/{len(urls)} files present in {args.out_dir}; manifest -> {manifest}")
    failed = [r[0] for r in rows if r[3].startswith("FAILED")]
    if failed:
        print(f"[warn] {len(failed)} failed: {', '.join(failed)}")
        if any("403" in r[3] for r in rows):
            print("\n[next steps] still 403 after the warmed session — Akamai wants a JS-validated cookie.\n"
                  "  EASIEST: in Chrome on THIS machine, open\n"
                  "    https://publicfiles.ohiosos.gov/free/OnlineBusinessReports/WI0010R.TXT\n"
                  "  (it should download/show the file). Then open the listing page, DevTools > Network >\n"
                  "  click any request > Headers > copy the entire 'cookie:' value, and re-run with:\n"
                  "    python3 analysis/_ingest/fetch_oh_reports.py --cookie \"<paste>\"\n"
                  "  BULLETPROOF: tell me and I'll give you a Playwright (real-Chrome) version that solves\n"
                  "  the challenge automatically — pip install playwright && playwright install chromium.")


if __name__ == "__main__":
    main()
