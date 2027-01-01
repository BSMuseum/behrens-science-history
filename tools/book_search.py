#!/usr/bin/env python3
"""Search the full text of the books read for Behrens Science History, offline.

    python3 -I tools/book_search.py FOLDER update            fetch the text of every cited book (online)
    python3 -I tools/book_search.py FOLDER update --year 1675      only the books of one year (and --book, as below)
    python3 -I tools/book_search.py FOLDER list              the books held
    python3 -I tools/book_search.py FOLDER find WORD ...     pages where all the words occur (offline)
    python3 -I tools/book_search.py FOLDER pages             the likely pages for every core question in every book (offline)
    python3 -I tools/book_search.py FOLDER pages QUESTION-ID ... --book TEXT     only these questions, only these books

    FOLDER is where the text is kept. Use one outside the repository: the text is not committed.

    find options:  --year 1675      only that year's books
                   --book TEXT      only books whose author, title or id contains TEXT (may be given again)
                   --any            pages with any of the words, best first
                   --exact          no allowance for misread letters
                   --max 20         pages shown for each book
    End a word with * to match its beginning:  find "vacu*" "horr*"

    pages options: --year, --book and --max as above (--max is 10 if not given)
                   --snippets       the words around each hit, not only the page numbers
                   --words FILE     use this list of search words, not the one update saved
                                    (--words data/search_words.txt for the list on your own branch)
    The list is saved as pages.txt in the folder, and shown on the screen if questions or books were named. Best pages come
    first. A page marked * has a word from every group in the question's search words (data/search_words.txt in the repository).

The text is what the libraries' machines read from the scans. It is for finding pages, never for
quoting. Searching ignores accents, capitals and old spellings (long s, u/v, i/j) and forgives a
misread letter. "Nothing found" is not proof that a book is silent: try the book's other words.
It holds only books scanned at Munich or the Internet Archive, not those at Gallica, Vienna,
Hannover or Dresden.

Books come from the project's claims files on GitHub (main), and from the scans listed for a year's
chosen books that no claim cites yet. Run update again to pick up new ones. Safe to stop (Ctrl-C) and rerun. Needs Python 3.8 or later and nothing else.
"""
import argparse, collections, concurrent.futures, gzip, html, io, json, os, re, sqlite3, sys, time
import unicodedata, urllib.error, urllib.request, zipfile

REPO = "https://codeload.github.com/BSMuseum/behrens-science-history/zip/refs/heads/main"
MDZ = "https://api.digitale-sammlungen.de"
AT_ONCE = 3        # pages asked of Munich at the same time

def get(url, tries=4):
    for i in range(tries):
        try:
            q = urllib.request.Request(url, headers={"User-Agent": "BehrensScienceHistory/1.0 (history.bsmuseum.org)"})
            with urllib.request.urlopen(q, timeout=90) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return None
            err = e
        except OSError as e:
            err = e
        time.sleep(3 * (i + 1))
    raise RuntimeError(f"{url}: {err}")

# ---------- spelling ----------
def plain(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))
    for a, b in (("æ", "ae"), ("œ", "oe"), ("ß", "ss"), ("ſ", "s"), ("ƒ", "f")): s = s.replace(a, b)
    return s
def fold(w):   # letters old type and scanners confuse
    return w.replace("f", "s").replace("v", "u").replace("j", "i").replace("y", "i")
def tokens(s):
    s = re.sub(r"(\w)[-¬⸗=]\s*\n\s*(\w)", r"\1\2", plain(s))      # rejoin words split at a line end
    return [fold(w) for w in re.findall(r"[a-z]+", s)]

def near(a, b, k):   # are a and b within k changes of a letter?
    if abs(len(a) - len(b)) > k: return False
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1): new.append(min(row[j] + 1, new[-1] + 1, row[j - 1] + (x != y)))
        if min(new) > k: return False
        row = new
    return row[-1] <= k

# ---------- which books ----------
def volumes():
    z = zipfile.ZipFile(io.BytesIO(get(REPO)))
    names = {n.split("/", 1)[1]: n for n in z.namelist() if "/" in n}
    texts = {t["id"]: t for t in json.loads(z.read(names["data/texts.json"]))["texts"]}
    out = {}
    for n in names:
        if not re.fullmatch(r"claims/\d{4}-[a-z0-9-]+\.json", n): continue
        d = json.loads(z.read(names[n]))
        for c in d["claims"]:
            t = (d["texts"].get(c["text"]) or {}).get("text")
            for cite in c.get("cites") or []:
                u = cite.get("url") or ""
                m = re.search(r"digitale-sammlungen\.de.*?(bsb\d+)", u) or re.search(r"archive\.org/(?:details|download)/([\w.-]+)", u)
                if not m: continue
                v = out.setdefault(m[1], {"years": set(), "texts": collections.Counter()})
                v["years"].add(n[7:11]); v["texts"][t] += 1
    # the chosen books no claim cites yet, from the scans listed for them
    cited = {(y, t) for v in out.values() for y in v["years"] for t in v["texts"]}
    for s in json.loads(z.read(names["data/snapshots.json"]))["snapshots"]:
        for ids in (s.get("texts") or {}).values():
            for t in [ids] if isinstance(ids, str) else ids or []:
                if (s["id"], t) in cited: continue
                for scan in (texts.get(t) or {}).get("scans") or []:
                    if scan.get("repo") not in ("MDZ", "IA"): continue
                    v = out.setdefault(scan["id"], {"years": set(), "texts": collections.Counter()})
                    v["years"].add(s["id"]); v["texts"][t] += 1
    for v in out.values():
        t = texts.get(v["texts"].most_common(1)[0][0]) or {}
        v["years"] = sorted(v["years"]); del v["texts"]
        v["name"] = f"{(t.get('author') or {}).get('name', '?')}, {t.get('title', '?')} ({t.get('place', '?')} {t.get('year', '?')})"
        v["region"] = t.get("region", "?"); v["text"] = t.get("id", "?"); v["language"] = t.get("language", "?")
    return out, words_from(z, names)

def words_from(z, names):
    """the project's search words and the wording of its questions, as {file name: text}"""
    out = {}
    if "data/search_words.txt" in names: out["search_words.txt"] = z.read(names["data/search_words.txt"]).decode("utf-8")
    if "data/questions.json" in names:
        q = json.loads(z.read(names["data/questions.json"]))["questions"]
        out["questions.json"] = json.dumps({x["id"]: x["wording"] for x in q}, ensure_ascii=False, indent=1)
    return out

# ---------- fetching ----------
def hocr_text(raw):
    lines = []
    for part in re.split(r"<span class=['\"]ocr_line['\"]", raw.decode("utf-8", "replace"))[1:]:
        lines.append(html.unescape(re.sub(r"<[^>]+>", "", "<" + part)).strip())
    return "\n".join(re.sub(r"\s*\n\s*", " ", x) for x in lines)

def munich(vid, part):
    m = get(f"{MDZ}/iiif/presentation/v2/{vid}/manifest")
    if m is None: raise RuntimeError("the library has no manifest for it")
    total = len(json.loads(m)["sequences"][0]["canvases"])
    done = {}
    if os.path.exists(part):
        for line in open(part, encoding="utf-8"):
            try: n, t = json.loads(line); done[n] = t
            except ValueError: pass           # a line cut off by stopping
    todo = [n for n in range(1, total + 1) if n not in done]
    with open(part, "a", encoding="utf-8") as f, concurrent.futures.ThreadPoolExecutor(AT_ONCE) as ex:
        f.write("\n")
        for a in range(0, len(todo), 30):
            block = todo[a:a + 30]
            for n, raw in zip(block, ex.map(lambda n: get(f"{MDZ}/ocr/{vid}/{n}"), block)):
                done[n] = hocr_text(raw) if raw else ""
                f.write(json.dumps([n, done[n]], ensure_ascii=False) + "\n")
            f.flush()
            print(f"\r    page {block[-1]} of {total}   ", end="", flush=True)
    print("\r" + " " * 40 + "\r", end="")
    return [["", n, done[n]] for n in sorted(done)]

def archive(vid):
    files = [f["name"] for f in json.loads(get(f"https://archive.org/metadata/{vid}/files")).get("result", [])]
    pages = []
    for s in sorted(f for f in files if f.endswith("_hocr_searchtext.txt.gz")):
        stem = s[:-len("_hocr_searchtext.txt.gz")]
        base = f"https://archive.org/download/{vid}/" + urllib.request.quote(stem)
        a, b = get(base + "_hocr_searchtext.txt.gz"), get(base + "_hocr_pageindex.json.gz")
        if not a or not b: continue
        text = gzip.decompress(a).decode("utf-8", "replace")
        many = sum(f.endswith("_hocr_searchtext.txt.gz") for f in files) > 1
        for n, p in enumerate(json.loads(gzip.decompress(b))): pages.append([stem if many else "", n, text[p[0]:p[1]]])
    if pages: return pages
    xml = sorted(f for f in files if f.endswith("_djvu.xml"))      # older items have only this
    for s in xml:
        raw = get(f"https://archive.org/download/{vid}/" + urllib.request.quote(s))
        if not raw: continue
        for n, obj in enumerate(raw.decode("utf-8", "replace").split("<OBJECT ")[1:]):
            lines = [" ".join(re.findall(r"<WORD[^>]*>([^<]*)</WORD>", x)) for x in obj.split("<LINE")[1:]]
            pages.append([s[:-len("_djvu.xml")] if len(xml) > 1 else "", n, html.unescape("\n".join(lines))])
    if not pages: raise RuntimeError("the Internet Archive has no page text for it")
    return pages

def left_out(vid):
    """{file: scanned leaves (covers, colour cards) that the Internet Archive's viewer leaves out and does not number}"""
    raw = get(f"https://archive.org/metadata/{vid}/files")
    if raw is None: raise RuntimeError("no list of its files")
    files = [f["name"] for f in json.loads(raw).get("result", [])]
    scan = sorted(f for f in files if f.endswith("scandata.xml"))
    out = {}
    for s in scan:
        raw = get(f"https://archive.org/download/{vid}/" + urllib.request.quote(s))
        if raw is None: raise RuntimeError("no scan data")
        pages = re.findall(r"<page .*?</page>", raw.decode("utf-8", "replace"), re.S)
        out[s[:-len("_scandata.xml")] if len(scan) > 1 else ""] = \
            [n for n, p in enumerate(pages) if re.search(r"<addToAccessFormats>\s*false", p)]
    return out

def leaves(folder, vols):
    """Fetch what is needed to number the pages as the Internet Archive's viewer does, for books held without it."""
    path = os.path.join(folder, "leaves.json"); known = left_out_known(folder)
    todo = [v for v in sorted(vols) if not v.startswith("bsb") and v not in known
            and os.path.exists(os.path.join(folder, "text", v + ".json.gz"))]
    if todo: print(f"Checking the page numbering of {len(todo)} Internet Archive books ...")
    for v in todo:
        try: known[v] = left_out(v)
        except (RuntimeError, ValueError) as e: print(f"    not checked, so its links may be a page or more too high: {v} ({e})"); continue
        with open(path + ".tmp", "w", encoding="utf-8") as f: json.dump(known, f, ensure_ascii=False)
        os.replace(path + ".tmp", path)

def left_out_known(folder):
    path = os.path.join(folder, "leaves.json")
    if not os.path.exists(path): return {}
    with open(path, encoding="utf-8") as f: return json.load(f)

def update(folder, year, only):
    os.makedirs(os.path.join(folder, "text"), exist_ok=True)
    print("Reading the project's list of books from GitHub ...")
    vols, extra = volumes()
    for name, text in extra.items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f: f.write(text)
    with open(os.path.join(folder, "books.json"), "w", encoding="utf-8") as f: json.dump(vols, f, ensure_ascii=False, indent=1)
    want = sorted(chosen(vols, year, only))
    failed = []
    for i, vid in enumerate(want, 1):
        path = os.path.join(folder, "text", vid + ".json.gz")
        if os.path.exists(path): continue
        print(f"[{i}/{len(want)}] {vols[vid]['name'][:90]}")
        part = os.path.join(folder, "text", vid + ".part")
        try: pages = munich(vid, part) if vid.startswith("bsb") else archive(vid)
        except (RuntimeError, ValueError, KeyError) as e:
            print("    not saved:", e); failed.append(vid); continue
        with gzip.open(path + ".tmp", "wt", encoding="utf-8") as f: json.dump(pages, f, ensure_ascii=False)
        os.replace(path + ".tmp", path)
        if os.path.exists(part): os.remove(part)
    leaves(folder, vols)
    build(folder, vols)
    if failed: print("Not saved (run update again to retry):", ", ".join(failed))

def build(folder, vols):
    print("Building the search file ...")
    tmp = os.path.join(folder, "books.db.tmp")
    if os.path.exists(tmp): os.remove(tmp)
    db = sqlite3.connect(tmp); count = collections.Counter(); n = 0
    db.executescript("CREATE TABLE page(id INTEGER PRIMARY KEY, vol TEXT, file TEXT, n INTEGER, raw TEXT);"
                     "CREATE VIRTUAL TABLE ix USING fts5(words, content='');CREATE TABLE word(w TEXT PRIMARY KEY, c INTEGER) WITHOUT ROWID;")
    for vid in sorted(vols):
        path = os.path.join(folder, "text", vid + ".json.gz")
        if not os.path.exists(path): continue
        with gzip.open(path, "rt", encoding="utf-8") as f: pages = json.load(f)
        for file, p, raw in pages:
            n += 1; w = tokens(raw); count.update(w)
            db.execute("INSERT INTO page VALUES(?,?,?,?,?)", (n, vid, file, p, raw))
            db.execute("INSERT INTO ix(rowid, words) VALUES(?,?)", (n, " ".join(w)))
    db.executemany("INSERT INTO word VALUES(?,?)", ((w, c) for w, c in count.items() if len(w) > 2))
    db.commit(); db.close(); os.replace(tmp, os.path.join(folder, "books.db"))
    print(f"Done: {n:,} pages can be searched.")

# ---------- searching ----------
def spellings(db, word, exact):
    star = word.endswith("*"); w = "".join(tokens(word.rstrip("*")))
    if not w: return None, set()
    if star:
        return f'"{w}"*', {r[0] for r in db.execute("SELECT w FROM word WHERE w >= ? AND w < ?", (w, w + "{"))}
    alt = {w}
    k = 0 if exact or len(w) < 5 else 1 if len(w) < 9 else 2
    if k:
        for (x,) in db.execute("SELECT w FROM word WHERE length(w) BETWEEN ? AND ? AND (substr(w,1,2)=? OR substr(w,-3)=?)",
                               (len(w) - k, len(w) + k, w[:2], w[-3:])):
            if near(w, x, k): alt.add(x)
    return "(" + " OR ".join(f'"{x}"' for x in sorted(alt)) + ")", alt

def link(vid, file, n, skipped):
    if vid.startswith("bsb"): return f"https://www.digitale-sammlungen.de/en/view/{vid}?page={n}"
    n -= sum(x < n for x in skipped.get(vid, {}).get(file, []))
    return f"https://archive.org/details/{vid}/" + (urllib.request.quote(file) + "/" if file else "") + f"page/n{n}/mode/1up"

def snippet(raw, alts):
    text = " ".join(re.sub(r"[-¬⸗=]\s*\n\s*", "", raw).split()); ws = text.split(" ")
    at = [i for i, x in enumerate(ws) if set(tokens(x)) & alts]
    if not at: return text[:160]
    best = max(at, key=lambda i: len({t for x in ws[i:i + 25] for t in tokens(x)} & alts))
    return " ".join(ws[max(0, best - 8):best + 22])

def chosen(vols, year, book):
    """the books of that year whose id, author or title has one of the texts in book"""
    return [v for v in vols if (not year or year in vols[v]["years"]) and
            (not book or any(plain(b) in plain(f"{v} {vols[v].get('text', '')} {vols[v]['name']}") for b in book))]

def search(folder, words, year=None, book=None, any_=False, exact=False):
    """[(volume, file, page number, snippet)], best first in each book"""
    with open(os.path.join(folder, "books.json"), encoding="utf-8") as f: vols = json.load(f)
    db = sqlite3.connect(os.path.join(folder, "books.db"))
    parts, alts = [], set()
    for w in words:
        q, a = spellings(db, w, exact)
        if q: parts.append(q); alts |= a
    if not parts: return vols, {}
    ok = chosen(vols, year, book)
    rows = db.execute("SELECT p.vol, p.file, p.n, p.raw FROM ix JOIN page p ON p.id = ix.rowid WHERE ix.words MATCH ? "
                      f"AND p.vol IN ({','.join('?' * len(ok))}) ORDER BY bm25(ix)", [(" OR " if any_ else " AND ").join(parts)] + ok)
    out = collections.defaultdict(list)
    for v, f, n, raw in rows: out[v].append((f, n, raw))
    return vols, {v: [(f, n, snippet(raw, alts)) for f, n, raw in r] for v, r in out.items()}

# ---------- likely pages for the questions ----------
def groups(line):
    """a question's search words in one language: a list of groups, each ready for the search file"""
    out = []
    for g in line.split():
        alt = {(w.endswith("*"), "".join(tokens(w.rstrip("*")))) for w in g.split("/")}
        out.append(sorted(f'"{w}"' + ("*" if star else "") for star, w in alt if w))
    return [g for g in out if g]

def pages(folder, ids, year, book, most, snippets, words):
    path = words or os.path.join(folder, "search_words.txt")
    if not os.path.exists(path): sys.exit("No search words here yet. Run update once, or give a list with --words FILE.")
    with open(path, encoding="utf-8") as f:
        W = {c[0]: dict(zip(("la", "fr", "de", "en"), c[1:])) for c in ([x.strip() for x in l.split("|")] for l in f if l.strip() and l[0] != "#")}
    for q in [q for q in ids if q not in W]: print(f"No search words for {q}")
    ids = [q for q in ids if q in W] or ([] if ids else list(W))
    with open(os.path.join(folder, "books.json"), encoding="utf-8") as f: vols = json.load(f)
    asks = os.path.join(folder, "questions.json"); ask = {}
    if os.path.exists(asks):
        with open(asks, encoding="utf-8") as f: ask = json.load(f)
    db = sqlite3.connect(os.path.join(folder, "books.db")); skipped = left_out_known(folder)
    span = {v: (a, b) for v, a, b in db.execute("SELECT vol, min(id), max(id) FROM page GROUP BY vol")}
    todo = sorted((v for v in chosen(vols, year, book) if v in span), key=lambda v: (vols[v]["years"], vols[v]["name"], v))
    if not todo or not ids: sys.exit("No such book held, or no such question.")
    if any(vols[v].get("language") not in ("la", "fr", "de", "en") for v in todo): sys.exit("The list of books is an old one. Run update once.")
    if any(v not in skipped and not v.startswith("bsb") for v in todo): print("Some page numbers may be a page or more too high. Run update once to correct them.")
    show = bool(ids and (book or len(ids) < len(W))); lines = []
    for k, v in enumerate(todo, 1):
        if not show: print(f"\r    book {k} of {len(todo)}   ", end="", flush=True)
        where = {i: (f, n) for i, f, n in db.execute("SELECT id, file, n FROM page WHERE id BETWEEN ? AND ?", span[v])}
        lines += ["", f"=== {','.join(vols[v]['years'])}  {vols[v]['name']}  [{v}]"]
        for file in sorted({f for f, n in where.values()}):      # the link once for each file, with N for the page number
            lines.append("    " + (f"{file}: " if file else "") + link(v, file, 0, {}).replace("page=0", "page=N").replace("/n0/", "/nN/"))
        for q in ids:
            gs = groups(W[q][vols[v]["language"]]); score, has = collections.Counter(), collections.Counter()
            for i, g in enumerate(gs):
                for p, b in db.execute("SELECT rowid, bm25(ix) FROM ix WHERE ix.words MATCH ? AND rowid BETWEEN ? AND ?", (" OR ".join(g), *span[v])):
                    score[p] += (2 if i == 0 else 1) * (1 + 2 * min(-b, 15) / 15); has[p] += 1
            best = sorted(score, key=lambda p: (-score[p], p))[:most]
            def number(p):
                f, n = where[p]
                n = n if v.startswith("bsb") else n - sum(x < n for x in skipped.get(v, {}).get(f, []))
                return (f"{f}: " if f else "") + f"{n}" + ("*" if has[p] == len(gs) else "")
            if not snippets: lines.append(f"{q}: " + (", ".join(map(number, best)) or "none")); continue
            lines += ["", f"{q}: {ask.get(q, '')}"]
            stems = [w.strip('"*') if w.endswith("*") else w.strip('"') + " " for g in gs for w in g]
            for p in best:
                raw = db.execute("SELECT raw FROM page WHERE id = ?", (p,)).fetchone()[0]
                hit = {t for t in tokens(raw) if any((t + " ").startswith(w) for w in stems)}
                lines.append(f"  {number(p)}  {snippet(raw, hit)}")
    out = os.path.join(folder, "pages.txt")
    with open(out, "w", encoding="utf-8") as f: f.write("\n".join(lines).lstrip() + "\n")
    if show: print("\n".join(lines))
    print(f"\rSaved in {out}: {len(ids)} questions, {len(todo)} volumes. These are leads: read the page before using it.")

def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder"); p.add_argument("command", choices=["update", "list", "find", "pages"]); p.add_argument("words", nargs="*")
    p.add_argument("--year"); p.add_argument("--book", action="append"); p.add_argument("--max", type=int)
    p.add_argument("--any", action="store_true"); p.add_argument("--exact", action="store_true")
    p.add_argument("--snippets", action="store_true"); p.add_argument("--words", dest="wordlist")
    a = p.parse_args(); a.folder = os.path.expanduser(a.folder)
    if a.command == "update": return update(a.folder, a.year, a.book)
    if not os.path.exists(os.path.join(a.folder, "books.db")): sys.exit("No books here yet. Run update first.")
    if a.command == "list":
        with open(os.path.join(a.folder, "books.json"), encoding="utf-8") as f: vols = json.load(f)
        for v in sorted(vols, key=lambda v: (vols[v]["years"], vols[v]["region"])):
            held = os.path.exists(os.path.join(a.folder, "text", v + ".json.gz"))
            print(("  " if held else "- ") + f"{','.join(vols[v]['years'])}  {vols[v]['name'][:100]}  [{v}]")
        return print("\n- marks a book whose text is not saved yet")
    if a.command == "pages": return pages(a.folder, a.words, a.year, a.book, a.max or 10, a.snippets, a.wordlist)
    if not a.words: sys.exit("Give at least one word to find.")
    vols, hits = search(a.folder, a.words, a.year, a.book, a.any, a.exact)
    if not hits: return print("Nothing found. Try the book's other words for it, or * endings.")
    skipped = left_out_known(a.folder)
    if any(v not in skipped and not v.startswith("bsb") for v in hits):
        print("Some links below may be a page or more too high. Run update once to correct them.")
    for v in sorted(hits, key=lambda v: vols[v]["years"]):
        print(f"\n{','.join(vols[v]['years'])}  {vols[v]['name']}: {len(hits[v])} page(s)")
        for f, n, s in hits[v][:a.max or 20]: print(f"  {link(v, f, n, skipped)}\n      {s}")

if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: sys.exit("\nStopped. Run the same command to carry on.")
