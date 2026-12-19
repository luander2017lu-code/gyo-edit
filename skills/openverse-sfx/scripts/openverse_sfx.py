#!/usr/bin/env python3
"""Openverse SFX: search, download and credit real sound recordings from the official Openverse API.

  python openverse_sfx.py search "whoosh" [--license cc0,pdm] [--with-attribution] [--max-s 3] [--min-s 0.1] [-n 10]
  python openverse_sfx.py download ID [ID ...] --category whoosh [--with-attribution] [--allow-sa]
  python openverse_sfx.py info ID
  python openverse_sfx.py credits            # show CREDITS.csv

Only the official API is used: https://api.openverse.org/v1/audio/
Library:  ~/Sounds/SFX/openverse/<category>/   (override with OPENVERSE_SFX_LIBRARY)
Credits:  ~/Sounds/SFX/CREDITS.csv              (one row per downloaded file)

Licence policy (commercial use):
  cc0, pdm            -> allowed, no attribution required (still recorded in CREDITS.csv)
  by                  -> allowed ONLY with --with-attribution; credit line must go in the video description
  by-sa               -> blocked unless --allow-sa (share-alike can bind the finished work)
  by-nc*, by-nd, nc-sampling+, sampling+ and anything unknown -> always blocked
The licence is re-read from the API at download time; cached search results are never trusted.
"""
import argparse, csv, datetime, json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path

API = "https://api.openverse.org/v1/audio/"
UA = {"User-Agent": "openverse-sfx-skill/1.0 (Claude Code skill)"}
LIB = Path(os.environ.get("OPENVERSE_SFX_LIBRARY", Path.home() / "Sounds" / "SFX"))
CREDITS = LIB / "CREDITS.csv"
CACHE = Path(__file__).resolve().parent.parent / "last_search.json"
FREE = {"cc0", "pdm"}
ATTRIB = {"by"}
SHARE_ALIKE = {"by-sa"}
FIELDS = ["file", "openverse_id", "title", "creator", "creator_url", "license", "license_version", "license_url",
          "source", "provider", "landing_url", "download_url", "attribution", "category", "duration_s",
          "downloaded_at"]


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def allowed(lic, with_attr, allow_sa):
    lic = (lic or "").lower()
    if lic in FREE:
        return True, "commercial OK, no attribution needed"
    if lic in ATTRIB:
        return (with_attr, "commercial OK only WITH attribution" + ("" if with_attr else " (pass --with-attribution)"))
    if lic in SHARE_ALIKE:
        return (allow_sa, "share-alike: may bind the finished work" + ("" if allow_sa else " (blocked; --allow-sa)"))
    return False, f"licence '{lic}' is not compatible with commercial use: blocked"


def fmt_s(ms):
    return f"{(ms or 0) / 1000:.2f}s" if ms else "?"


def search(a):
    lic = "cc0,pdm" + (",by" if a.with_attribution else "")
    if a.license:
        lic = a.license
    params = {"q": a.query, "license": lic, "page_size": min(max(a.n * 3, 20), 50), "page": 1}
    if a.source:
        params["source"] = a.source
    data = get(API + "?" + urllib.parse.urlencode(params))
    rows = []
    for r in data.get("results", []):
        d = r.get("duration") or 0
        if a.max_s and d and d / 1000 > a.max_s:
            continue
        if a.min_s and d and d / 1000 < a.min_s:
            continue
        ok, why = allowed(r.get("license"), a.with_attribution, False)
        rows.append({"id": r["id"], "title": r.get("title"), "duration_ms": d, "creator": r.get("creator"),
                     "license": f"{r.get('license')} {r.get('license_version') or ''}".strip(), "ok": ok, "why": why,
                     "source": r.get("source"), "url": r.get("url"), "landing": r.get("foreign_landing_url"),
                     "filetype": r.get("filetype"), "tags": [t.get("name") for t in (r.get("tags") or [])][:8]})
        if len(rows) >= a.n:
            break
    CACHE.write_text(json.dumps({"query": a.query, "at": datetime.datetime.now().isoformat(), "results": rows},
                                ensure_ascii=False, indent=1), encoding="utf-8")
    print(f'Openverse: "{a.query}"  licence filter={lic}  total matches reported={data.get("result_count")}  shown={len(rows)}')
    if not rows:
        print("no results: try other words (e.g. swoosh, swish, air pass) or a looser duration filter")
    for i, r in enumerate(rows, 1):
        flag = "OK " if r["ok"] else "NO "
        print(f"{i:2d}. [{flag}] {r['title']}  |  {fmt_s(r['duration_ms'])}  |  {r['creator']}  |  {r['license']}  |  "
              f"{r['source']}  |  {r['filetype']}\n     id={r['id']}\n     audio: {r['url']}\n     page:  {r['landing']}")


def slug(s, n=40):
    s = re.sub(r"[^\w\s-]", "", (s or "sound"), flags=re.UNICODE).strip().lower()
    return re.sub(r"[\s_-]+", "-", s)[:n].strip("-") or "sound"


def download(a):
    LIB.mkdir(parents=True, exist_ok=True)
    new = not CREDITS.exists()
    with open(CREDITS, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for oid in a.ids:
            r = get(API + urllib.parse.quote(oid) + "/")      # fresh details: licence checked now, not from cache
            ok, why = allowed(r.get("license"), a.with_attribution, a.allow_sa)
            title = r.get("title")
            if not ok:
                print(f"SKIPPED {oid} '{title}': {why}")
                continue
            ext = (r.get("filetype") or Path(urllib.parse.urlparse(r["url"]).path).suffix.lstrip(".") or "mp3").lower()
            dest_dir = LIB / "openverse" / slug(a.category, 30)
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / f"{slug(title)}_{oid[:8]}.{ext}"
            if dest.exists():
                print(f"already in library: {dest}")
                continue
            req = urllib.request.Request(r["url"], headers=UA)
            with urllib.request.urlopen(req, timeout=60) as src:
                dest.write_bytes(src.read())
            w.writerow({"file": str(dest), "openverse_id": oid, "title": title, "creator": r.get("creator"),
                        "creator_url": r.get("creator_url"), "license": r.get("license"),
                        "license_version": r.get("license_version"), "license_url": r.get("license_url"),
                        "source": r.get("source"), "provider": r.get("provider"),
                        "landing_url": r.get("foreign_landing_url"), "download_url": r.get("url"),
                        "attribution": r.get("attribution"), "category": a.category,
                        "duration_s": round((r.get("duration") or 0) / 1000, 3),
                        "downloaded_at": datetime.datetime.now().isoformat(timespec="seconds")})
            print(f"downloaded {dest}  ({dest.stat().st_size // 1024} KB, {r.get('license')} {r.get('license_version')}: {why})")
    print(f"credits: {CREDITS}")
    print("next: re-index Real SFX so it can use the new sounds:  python ~/.claude/skills/real-sfx/scripts/build_index.py")


def info(a):
    r = get(API + urllib.parse.quote(a.id) + "/")
    ok, why = allowed(r.get("license"), True, False)
    for k in ("title", "creator", "creator_url", "license", "license_version", "license_url", "source",
              "foreign_landing_url", "url", "filetype", "duration", "sample_rate", "attribution"):
        print(f"{k:20s} {r.get(k)}")
    print(f"{'commercial use':20s} {why}")


def credits(_):
    if not CREDITS.exists():
        print("no CREDITS.csv yet")
        return
    print(CREDITS.read_text(encoding="utf-8"))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--license", help="comma list sent to the API, e.g. cc0 or cc0,pdm")
    s.add_argument("--with-attribution", action="store_true", help="also show CC BY (credit required)")
    s.add_argument("--source", help="e.g. freesound, wikimedia_audio, jamendo")
    s.add_argument("--max-s", type=float, default=0)
    s.add_argument("--min-s", type=float, default=0)
    s.add_argument("-n", type=int, default=10)
    d = sub.add_parser("download")
    d.add_argument("ids", nargs="+")
    d.add_argument("--category", required=True, help="folder name: whoosh, click, impact, ambience ...")
    d.add_argument("--with-attribution", action="store_true")
    d.add_argument("--allow-sa", action="store_true")
    i = sub.add_parser("info")
    i.add_argument("id")
    sub.add_parser("credits")
    a = ap.parse_args()
    {"search": search, "download": download, "info": info, "credits": credits}[a.cmd](a)


if __name__ == "__main__":
    main()
