#!/usr/bin/env python3
"""Check that the book's cited sources still resolve.

    tools/check-sources.py                    # every external link in the book
    tools/check-sources.py <file>...          # only these Markdown files
    tools/check-sources.py --archive          # also look up a Wayback copy for broken links
    tools/check-sources.py --report out.md    # write a Markdown report as well
    tools/check-sources.py --strict           # fail on blocked/timeout too, not just broken

check-footnotes.py checks that citations are *numbered* correctly; this checks that the
URLs behind them still answer. It scans chapters/*/*.md, templates/*.md, curriculum/*.md,
and README.md (code blocks and inline code are skipped), requests each unique external
URL once, and sorts the results:

  ok       2xx, possibly after a temporary redirect (DOI and archive.org redirects
           are their normal behavior and count as ok)
  moved    a permanent redirect (301/308) to a different page: update the link
  broken   404/410, DNS failure, refused connection, or a redirect that dumps you on
           the site's home page: fix or replace the source
  tls      certificate problem; often a server missing an intermediate certificate,
           which browsers paper over, so open it by hand before calling it dead
  blocked  401/403/429 and friends: usually bot protection; open it in a browser
  timeout  no answer in time; rerun before you conclude anything
  error    5xx or anything else unexpected

It cannot tell whether a page still *says* what the book quotes or attributes to it;
that still takes a reader. Exit status: 0 when nothing is broken (or, with --strict,
nothing is anything but ok/moved), 1 otherwise.
"""
import argparse
import concurrent.futures as cf
import json
import pathlib
import re
import socket
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
GLOBS = ["chapters/*/*.md", "templates/*.md", "curriculum/*.md", "README.md"]
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36 swebook-source-check")
SKIP_HOSTS = re.compile(r"(^|\.)(example\.(com|org|net)|localhost)$|^127\.|^203\.0\.113\.")
URL = re.compile(r"https?://[^\s<>()\[\]`\"']+")
MD_LINK = re.compile(r"\]\((https?://[^\s)]+(?:\([^\s)]*\)[^\s)]*)*)\)")
BLOCKED = {401, 403, 405, 406, 429, 451, 999}
PER_HOST = 2
RESOLVERS = re.compile(r"^(dx\.)?doi\.org$|^web\.archive\.org$|^hdl\.handle\.net$")


def mask_code(text):
    """Blank fenced blocks and inline code spans, keeping line numbers."""
    out, fence = [], None
    for line in text.split("\n"):
        m = re.match(r"\s*(```+|~~~+)", line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            out.append("")
            continue
        if m:
            fence = m.group(1)
            out.append("")
            continue
        out.append(re.sub(r"(`+).+?\1", lambda c: " " * len(c.group(0)), line))
    return out


def extract(path):
    """Yield (url, line_no) for every external link in one Markdown file."""
    for n, line in enumerate(mask_code(path.read_text(encoding="utf-8")), 1):
        found = MD_LINK.findall(line)
        rest = MD_LINK.sub("", line)
        found += [u.rstrip(".,;:!?*_") for u in URL.findall(rest)]
        for u in found:
            host = urllib.parse.urlsplit(u).hostname or ""
            if not SKIP_HOSTS.search(host):
                yield u, n


_hops = threading.local()


class Recorder(urllib.request.HTTPRedirectHandler):
    """Follow redirects, remembering (per thread) whether any hop was permanent."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _hops.permanent = getattr(_hops, "permanent", False) or code in (301, 308)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(Recorder)
_host_locks = {}
_host_guard = threading.Lock()


def host_slot(url):
    host = urllib.parse.urlsplit(url).hostname or ""
    with _host_guard:
        slots = 1 if host == "web.archive.org" else PER_HOST   # archive.org throttles hard
        return _host_locks.setdefault(host, threading.Semaphore(slots))


def same_page(a, b):
    """Ignore scheme, trailing slash, and www. when deciding whether a redirect moved."""
    def key(u):
        p = urllib.parse.urlsplit(u)
        return ((p.hostname or "").removeprefix("www."), p.path.rstrip("/").lower(), p.query)
    return key(a) == key(b)


def fetch(url, timeout):
    for attempt in range(3):              # back off politely when rate-limited
        r = fetch_once(url, timeout)
        if r.get("status") != 429:
            return r
        time.sleep(min(float(r.get("retry_after") or 0) or 5 * (attempt + 1), 30))
    return r


def fetch_once(url, timeout):
    last = None
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={
            "User-Agent": UA, "Accept": "text/html,application/pdf,*/*;q=0.8"})
        _hops.permanent = False
        try:
            with OPENER.open(req, timeout=timeout) as resp:
                return {"status": resp.status, "final": resp.geturl(),
                        "permanent": _hops.permanent}
        except urllib.error.HTTPError as e:
            last = {"status": e.code, "final": e.geturl(),
                    "retry_after": (e.headers.get("Retry-After") or "").strip()
                    if (e.headers.get("Retry-After") or "").strip().isdigit() else None}
            if method == "HEAD" and e.code in BLOCKED | {404, 501}:
                continue          # many servers mishandle HEAD; ask again with GET
            return last
        except (TimeoutError, socket.timeout):
            return {"status": "timeout"}
        except urllib.error.URLError as e:
            reason = e.reason
            if isinstance(reason, (TimeoutError, socket.timeout)):
                return {"status": "timeout"}
            if isinstance(reason, ssl.SSLError):
                return {"status": "tls", "detail": str(reason)}
            return {"status": "unreachable", "detail": str(reason)}
        except Exception as e:  # noqa: BLE001 — report, don't crash the whole run
            return {"status": "exception", "detail": f"{type(e).__name__}: {e}"}
    return last


def classify(url, r):
    s = r.get("status")
    if s == "timeout":
        return "timeout"
    if s == "tls":
        return "tls"
    if s == "unreachable":
        # archive.org refuses connections while rate-limiting; that is not a dead link
        return "timeout" if RESOLVERS.search(urllib.parse.urlsplit(url).hostname or "") else "broken"
    if not isinstance(s, int):
        return "error"
    if 200 <= s < 300:
        final = r.get("final", url)
        if RESOLVERS.search(urllib.parse.urlsplit(url).hostname or "") or same_page(url, final):
            return "ok"
        start, end = urllib.parse.urlsplit(url), urllib.parse.urlsplit(final)
        same_host = (start.hostname or "").removeprefix("www.") == (end.hostname or "").removeprefix("www.")
        if same_host and end.path.strip("/") == "" and start.path.strip("/") != "":
            r["detail"] = "redirected to the site's home page"
            return "broken"
        return "moved" if r.get("permanent") else "ok"
    if s in (404, 410):
        return "broken"
    if s in BLOCKED:
        return "blocked"
    return "error"


def check(url, timeout):
    with host_slot(url):
        r = fetch(url, timeout)
        if classify(url, r) in ("timeout", "error"):
            time.sleep(2)
            r = fetch(url, timeout * 2)
    r["verdict"] = classify(url, r)
    return url, r


def wayback(url):
    api = "https://archive.org/wayback/available?url=" + urllib.parse.quote(url, safe="")
    try:
        with urllib.request.urlopen(urllib.request.Request(api, headers={"User-Agent": UA}),
                                    timeout=20) as resp:
            snap = json.load(resp).get("archived_snapshots", {}).get("closest", {})
            return snap.get("url") if snap.get("available") else None
    except Exception:  # noqa: BLE001
        return None


ORDER = ["broken", "moved", "tls", "error", "timeout", "blocked", "ok"]
ADVICE = {
    "broken": "fix or replace the source (an archived copy is listed when --archive found one)",
    "moved": "update the link to the final address",
    "tls": "certificate problem; open by hand (browsers often still load these)",
    "error": "server error; rerun later, then check by hand",
    "timeout": "rerun before concluding anything (archive.org links land here when it rate-limits)",
    "blocked": "probably bot protection; open these in a browser",
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="*", help="Markdown files (default: the whole book)")
    ap.add_argument("--archive", action="store_true", help="look up Wayback copies of broken links")
    ap.add_argument("--report", help="also write a Markdown report to this path")
    ap.add_argument("--strict", action="store_true", help="fail on blocked/timeout/error too")
    ap.add_argument("--timeout", type=float, default=15)
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()

    files = ([pathlib.Path(f).resolve() for f in args.files] if args.files else
             sorted(p for g in GLOBS for p in ROOT.glob(g)))
    where = {}
    for f in files:
        for url, line in extract(f):
            where.setdefault(url, []).append(f"{f.relative_to(ROOT)}:{line}")
    print(f"checking {len(where)} unique URLs from {len(files)} files…", file=sys.stderr)

    results = {}
    with cf.ThreadPoolExecutor(args.workers) as pool:
        for url, r in pool.map(lambda u: check(u, args.timeout), where):
            results[url] = r
    if args.archive:
        for url, r in results.items():
            if r["verdict"] == "broken" and "web.archive.org" not in url:
                r["archive"] = wayback(url)

    lines = []
    counts = {v: 0 for v in ORDER}
    for v in ORDER:
        group = sorted((u for u, r in results.items() if r["verdict"] == v),
                       key=lambda u: where[u][0])
        counts[v] = len(group)
        if not group or v == "ok":
            continue
        lines.append(f"\n## {v} ({len(group)}) — {ADVICE[v]}\n")
        for u in group:
            r = results[u]
            status = r.get("status")
            extra = f" → {r['final']}" if r.get("final") not in (None, u) and v in ("moved", "broken") else ""
            extra += f" ({r['detail']})" if r.get("detail") else ""
            lines.append(f"- [{status}] {u}{extra}")
            lines.append(f"  - cited at: {', '.join(where[u])}")
            if r.get("archive"):
                lines.append(f"  - archived copy: {r['archive']}")
    summary = "  ".join(f"{v}={counts[v]}" for v in ORDER)
    body = "\n".join(lines).lstrip("\n")
    print(body + ("\n\n" if body else "") + summary)
    if args.report:
        pathlib.Path(args.report).write_text(
            f"# Source check — {time.strftime('%Y-%m-%d')}\n\n{summary}\n\n{body}\n",
            encoding="utf-8")

    bad = counts["broken"] + (counts["blocked"] + counts["timeout"] + counts["error"]
                              if args.strict else 0)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
