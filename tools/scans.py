"""The project's own copies of the scan pages its entries cite. See docs/scan-archive.md.

Usage:
  python3 -I tools/scans.py fetch <snapshot>-<topic> [...]   save every cited page to _scans/ and
                                                            write scans/<snapshot>-<topic>.json
  python3 -I tools/scans.py check [--files] [--live]         check the manifests; with --files, the
                                                            saved images against their checksums;
                                                            with --live, the hosted copies too
A page is named by a key, "<item>/<number>": the library's identifier for the volume and the page
number in the library's own link (MDZ canvas, Internet Archive /page/n number). Each manifest
gives the key's library page, the image it was copied from, its size and its SHA-256. The images
themselves are never committed: _scans/ is ignored by git.

Citations are not changed. tools/build_site.py swaps the links when site/scans.json names a host.
"""
import datetime, glob, hashlib, html, json, os, re, struct, subprocess, sys, time
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(ROOT, "_scans")
WIDTH = 1200
MAX_SPAN = 40      # a cited range longer than this is taken for a mistake
SLACK = 10         # unnumbered plates allowed inside a cited range

LINK = re.compile(r'<a\b[^>]*?\bhref="(https?://[^"]+)"[^>]*>(.*?)</a>', re.S)
MDZ = re.compile(r"^https://www\.digitale-sammlungen\.de/en/view/(bsb\d+)\?page=(\d+)$")
IA = re.compile(r"^https://archive\.org/details/([\w.-]+)/page/n(\d+)(?:/mode/\w+)?$")
SCAN_HOSTS = re.compile(r"^https://(www\.digitale-sammlungen\.de|archive\.org|gallica\.bnf\.fr|digital\.slub-dresden\.de|viewer\.onb\.ac\.at|goobi\.tib\.eu)/")

def key_of(url):
    """The key of a page link, or None for a link this tool does not know or that names no page."""
    m = MDZ.match(url) or IA.match(url)
    return f"{m.group(1)}/{int(m.group(2))}" if m else None

def split(key):
    item, n = key.rsplit("/", 1)
    return item, int(n)

def source_of(key):
    item, n = split(key)
    if re.fullmatch(r"bsb\d+", item):
        return f"https://www.digitale-sammlungen.de/en/view/{item}?page={n}"
    return f"https://archive.org/details/{item}/page/n{n}/mode/1up"

def image_of(key):
    item, n = split(key)
    if re.fullmatch(r"bsb\d+", item):
        return f"https://api.digitale-sammlungen.de/iiif/image/v2/{item}_{n:05d}/full/{WIDTH},/0/default.jpg"
    return f"https://archive.org/download/{item}/page/n{n}_w{WIDTH}.jpg"

def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()

def label_of(inner):
    """The page part of a link's text: "318-319" for "B 318-319"; other texts are kept whole."""
    t = plain(inner)
    m = re.match(r"^[A-Z]\w* ((?:\d+|[ivxlc]+)\b.*)$", t)
    return m.group(1) if m else t

ROMAN = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100, "d": 500, "m": 1000}

def number(s):
    """(is_roman, value) of a printed page number, or None."""
    s = s.strip().lower()
    if s.isdigit():
        return (False, int(s))
    if s and all(c in ROMAN for c in s):
        v = [ROMAN[c] for c in s]
        return (True, sum(-a if a < b else a for a, b in zip(v, v[1:] + [0])))
    return None

def span(page):
    """First and last printed page of '318-319', 'xx-xxi' or '320, 322' (the first item only)."""
    a, _, b = str(page).replace("\u2013", "-").split(",")[0].partition("-")
    a, b = number(a), number(b) if b else None
    return (a, b if b and a and b[0] == a[0] and b[1] >= a[1] else a)

def cites(o):
    if isinstance(o, dict):
        if "url" in o and "page" in o:
            yield o["url"], str(o["page"])
        for v in o.values():
            yield from cites(v)
    elif isinstance(o, list):
        for v in o:
            yield from cites(v)

def cited(entry):
    """[(url, printed page or label)] from the entry's claims file and its page."""
    snap, topic = entry.split("-", 1)
    with open(os.path.join(ROOT, "claims", f"{entry}.json"), encoding="utf-8") as f:
        out = list(cites(json.load(f)))
    with open(os.path.join(ROOT, "entries", snap, f"{topic}.html"), encoding="utf-8") as f:
        for u, t in LINK.findall(f.read()):
            out.append((html.unescape(u), label_of(t)))
    return out

def wanted(entry, manual):
    """{key: printed page or None} for every page the entry cites, and the links not resolved."""
    at, ranges, pages, unresolved = {}, [], {}, []
    for url, page in cited(entry):
        k = key_of(url)
        if not k:
            if not SCAN_HOSTS.search(url):
                continue
            if not any(m["url"] == url for m in manual):
                unresolved.append((url, page))
            continue
        a, b = span(page)
        pages.setdefault(k, None)
        if a:
            at[(split(k)[0], a)] = split(k)[1]
            pages[k] = page.replace("\u2013", "-").split(",")[0].split("-")[0].strip()
            ranges.append((k, a, b))
    for k, a, b in ranges:
        item, n = split(k)
        length = b[1] - a[1]
        end = at.get((item, b))
        if end is None or not n + length <= end <= n + length + SLACK:
            end = n + length
        if length > MAX_SPAN:
            raise SystemExit(f"{entry}: {k} cites {length + 1} pages; check the citation")
        for i in range(n, end + 1):
            inside = None if end != n + length or a[0] else str(a[1] + i - n)
            if pages.get(f"{item}/{i}") is None:
                pages[f"{item}/{i}"] = inside
    for m in manual:
        for k, printed in m["pages"].items():
            pages[k] = printed
    return pages, sorted(set(unresolved))

def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def jpeg_size(path):
    with open(path, "rb") as f:
        b = f.read()
    if b[:2] != b"\xff\xd8" or b[-2:] != b"\xff\xd9":
        return None                                   # not a JPEG, or cut off
    i = 2
    while i + 9 < len(b):
        if b[i] != 0xFF:
            return None
        if 0xC0 <= b[i + 1] <= 0xCF and b[i + 1] not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return None

def curl(url, path):
    for wait in (0, 5, 20):
        time.sleep(wait)
        r = subprocess.run(["curl", "-sSL", "-m", "120", "-o", path, "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        if r.stdout == "200" and jpeg_size(path):
            return True
    if os.path.exists(path):
        os.remove(path)
    return False

def file_of(key):
    return os.path.join(STORE, key + ".jpg")

def manifests():
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "scans", "*.json"))):
        with open(p, encoding="utf-8") as f:
            out[os.path.basename(p)[:-5]] = json.load(f)
    return out

def rights_of(item, manual=()):
    item = next((m["item"] for m in manual if m.get("item") and any(split(k)[0] == item for k in m["pages"])), item)
    if re.fullmatch(r"bsb\d+", item):
        u, get = f"https://api.digitale-sammlungen.de/iiif/presentation/v2/{item}/manifest", lambda d: d.get("license")
    else:
        u, get = f"https://archive.org/metadata/{item}/metadata", lambda d: (
            d["result"].get("licenseurl") or d["result"].get("rights") or d["result"].get("possible-copyright-status"))
    r = subprocess.run(["curl", "-sSL", "-m", "60", u], capture_output=True, text=True)
    try:
        v = get(json.loads(r.stdout)) or "not stated"
        u = re.search(r'https?://[^"\s<]+', v)              # some Archive records hold an HTML link
        return u.group(0) if u else plain(v)
    except (ValueError, KeyError):
        return "not found"

def fetch(entry):
    path = os.path.join(ROOT, "scans", f"{entry}.json")
    known = {k: p for m in manifests().values() for k, p in m["pages"].items()}
    old = manifests().get(entry, {})
    manual = old.get("manual", [])
    pages, unresolved = wanted(entry, manual)
    out, failed = {}, []
    for k in sorted(pages, key=split):
        src = next((m["image"].replace("{n}", f"{split(k)[1]:04d}") for m in manual if k in m["pages"] and m.get("image")), None) or image_of(k)
        f, have = file_of(k), known.get(k)
        os.makedirs(os.path.dirname(f), exist_ok=True)
        if not (os.path.exists(f) and have and sha(f) == have["sha256"]):
            if not curl(src, f):
                failed.append(k)
                continue
            time.sleep(0.5)
        w, h = jpeg_size(f)
        page = next((m["source"].replace("{n}", str(split(k)[1])) for m in manual if k in m["pages"] and m.get("source")), None) or source_of(k)
        got = {"printed": pages[k], "source": page, "image": src, "bytes": os.path.getsize(f), "width": w, "height": h, "sha256": sha(f)}
        if have and have["sha256"] != got["sha256"]:
            print(f"note: {k} differs from the copy recorded before; the library sent a different file")
        out[k] = got
    items = {i: old.get("items", {}).get(i) or {"rights": rights_of(i, manual)} for i in sorted({split(k)[0] for k in out})}
    m = {"schema": 1, "entry": entry, "saved": datetime.date.today().isoformat(), "items": items, "manual": manual, "pages": out}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{entry}: {len(out)} pages, {sum(p['bytes'] for p in out.values()) / 1e6:.1f} MB")
    for k in failed:
        print("ERROR not saved:", k)
    for u, p in unresolved:
        print(f"ERROR no page in the link, add it under \"manual\": {u} | {p}")
    return len(failed) + len(unresolved)

def problems(ms):
    """Cited pages with no saved copy, and pages two manifests record differently."""
    out, seen = [], {}
    for entry, m in ms.items():
        pages, unresolved = wanted(entry, m["manual"])
        out += [f"scans/{entry}.json: cited page {k} has no saved copy" for k in pages if k not in m["pages"]]
        out += [f"scans/{entry}.json: link names no page: {u} | {p}" for u, p in unresolved]
        for k, p in m["pages"].items():
            if seen.setdefault(k, p["sha256"]) != p["sha256"]:
                out.append(f"scans/{entry}.json: {k} has another checksum in another manifest")
    return out

def check(files, live):
    ms = manifests()
    errs = problems(ms)
    pages = {k: p for m in ms.values() for k, p in m["pages"].items()}
    if files:
        for k, p in pages.items():
            f = file_of(k)
            if not os.path.exists(f): errs.append(f"{k}: image missing from _scans/")
            elif sha(f) != p["sha256"]: errs.append(f"{k}: image does not match its checksum")
    if live:
        with open(os.path.join(ROOT, "site", "scans.json"), encoding="utf-8") as f:
            host = json.load(f)["host"]
        if not host:
            errs.append("site/scans.json names no host")
        else:
            for k, p in pages.items():
                r = subprocess.run(["curl", "-sSL", "-m", "60", f"{host}/{quote(k)}.jpg"], capture_output=True)
                if hashlib.sha256(r.stdout).hexdigest() != p["sha256"]:
                    errs.append(f"{k}: hosted copy missing or changed")
    for e in errs:
        print("ERROR", e)
    print(f"{len(ms)} manifests, {len(pages)} pages, {len(errs)} errors")
    return 1 if errs else 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["fetch"] and len(a) > 1:
        sys.exit(1 if sum(fetch(e) for e in a[1:]) else 0)
    if a[:1] == ["check"]:
        sys.exit(check("--files" in a, "--live" in a))
    sys.exit(__doc__)
