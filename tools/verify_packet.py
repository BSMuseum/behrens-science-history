#!/usr/bin/env python3
"""Build what a checker outside the repository is given for a verification run.

    python3 -I tools/verify_packet.py <entry> <run> --out <folder> [--family openai]

Writes, into a folder outside the repository (CONTRIBUTING.md, "The verification pass"):

  <siglum>-pages.pdf      the cited pages of each text as images, two pages of margin on each
                          side, each captioned with its scan number
  claims-x-blind.json     the blind claims, with their questions and answer codes
  claims-b-visible.json   the claims to check, with their questions and answer codes
  prompt-x-blind.md, prompt-b-visible.md

The page ranges come from the scan links, which are never altered by planted errors, and
every range has the same margin, so the packet does not show where the errors are.
Page images are fetched from the Internet Archive and the Munich Digitization Center. Needs
Pillow and img2pdf. Pages it cannot fetch are listed, and the exit status is then 1.
"""
import argparse, io, json, os, re, subprocess, sys, tempfile, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARGIN = 2
NOT_READ = {"not_found", "not_taken_up"}
_meta = {}


def span(page):
    m = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", str(page))
    if m:
        a, b = int(m[1]), int(m[2])
        if b < a:                                   # 303-5
            b = int(str(a)[:len(str(a)) - len(str(b))] + str(b))
        return b - a
    m = re.fullmatch(r"([ivxlc]+)\s*[-–]\s*([ivxlc]+)", str(page))
    return 1 if m else 0


def scan_of(cite):
    """(kind, item, first image number) from a citation's link."""
    u = cite["url"]
    m = re.search(r"digitale-sammlungen\.de/\w+/view/(\w+)\?page=(\d+)", u)
    if m:
        return ("mdz", m[1], int(m[2]))
    m = re.search(r"archive\.org/details/([^/?#]+)/page/n(\d+)", u)
    if m:
        return ("ia", m[1], int(m[2]))
    m = re.search(r"archive\.org/details/([^/?#]+)", u)
    if m and cite.get("scan"):
        return ("ialeaf", m[1] + "|" + cite["scan"]["file"], int(cite["scan"]["leaf"]))
    return None


def curl(url, path=None):
    for k in range(4):
        r = subprocess.run(["curl", "-sLf", "-m", "120", "-o", path or "-", url], capture_output=True)
        if r.returncode == 0 and (path is None or os.path.getsize(path) > 8000):
            return r.stdout if path is None else True
        time.sleep(3)
    return None


def leaf_url(item, part, n):
    if item not in _meta:
        _meta[item] = json.loads(curl(f"https://archive.org/metadata/{item}") or b"{}")
    m = _meta[item]
    base = [f["name"][:-len("_jp2.zip")] for f in m.get("files", []) if f["name"].endswith("_jp2.zip") and part in f["name"]]
    if not base:
        return None
    b = max(base, key=len)                          # the 1771 Britannica has each volume twice; the full title is the full scan
    q = urllib.parse.urlencode({"zip": f"{m['dir']}/{b}_jp2.zip", "file": f"{b}_jp2/{b}_{n:04d}.jp2", "id": item, "scale": 1, "rotate": 0})
    return f"https://{m['server']}/BookReader/BookReaderImages.php?{q}"


def image_url(kind, item, n):
    if kind == "mdz":
        return f"https://api.digitale-sammlungen.de/iiif/image/v2/{item}_{n:05d}/full/1400,/0/default.jpg"
    if kind == "ia":
        return f"https://archive.org/download/{item}/page/n{n}_w1400.jpg"
    return leaf_url(*item.split("|", 1), n)


RULES = '''Rules for this job
- Work only from the attached files. Do not browse the web, and do not look up this project, its website or its GitHub repository. They contain the answers.
- Look at the page IMAGES in the PDFs. Do not rely on extracted text or OCR, on your memory of these books, or on what an author of this kind would normally say.
- Each PDF page has a caption with its scan number. A claim's link ends in the same scan number (where the link has none, see its "scan" field). The scan number is not the printed page number: read that from the page's own heading. A page range starts at the linked scan and runs on to the following images. Read the page before and the page after when a passage runs over.
- If you cannot read a page, say so with "cannot_check" and a note. Never guess.
- Work in batches of about six, showing me what you found, and continue until every one is done. Then give me the complete log as one downloadable JSON file.
- If you broke any of these rules, or saw the answers some other way, say so in "relay_note".'''
DEFS = '''Definitions
- stance: holds; rejects; leans (inclines to an answer without settling on it); undecided; reports (gives a view without a verdict); declines (mentions the question and refuses to treat it); not_taken_up (the pages do not raise it).
- answer: one of the codes listed for that question. Required for holds, rejects and leans. "rejects" plus a code means the text denies that answer.
- confidence level, coded from the printed wording: certain, probable, possible, doubtful, asserted (stated flatly, with no modal word), none.'''


def log_form(run, entry, family, label, arm, rows):
    return json.dumps({"run": run, "entry": entry,
                       "verifier": {"label": label, "model": "<your exact model name>", "family": family,
                                    "session": "<app and date>", "date": "<YYYY-MM-DD>", "arms": [arm]},
                       "relay_note": "<how you worked; any rule broken; any page you could not see>",
                       "checked": rows, "outside_sample": [], "missing": []}, ensure_ascii=False, indent=1)


def prompts(run, entry, title, family, nb, nv):
    ex = f"{entry}-000", f"{entry}-999"
    blind = f'''You are coding what several printed textbooks say on the topic "{title}", for a history-of-science project.

The file claims-x-blind.json has {nb} items. Each gives a question, a text, and the pages to read. The PDFs have the page scans, one PDF per text, named by the text's siglum. For each item, read the cited pages and record what that text says on that question.

{RULES}

{DEFS}

If the cited pages do not address the question, code not_taken_up. If a page takes several positions on one question (its own view, and views it rejects), code the text's own view and name the others in the statement. If no code fits, use the nearest stance and explain in the statement. Write statements in English.

Log format (one "checked" item for each of the {nb} items, no other keys; use null for "answer" when the stance needs none):

{log_form(run, entry, family, "x", "blind", [{"claim": ex[0], "mode": "blind", "verdict": "coded", "pages_viewed": ["B 300"], "coding": {"stance": "holds", "answer": "<code>", "confidence_level": "asserted", "statement": "<one sentence>"}}, {"claim": ex[1], "mode": "blind", "verdict": "cannot_check", "note": "<why>"}])}

(The two example items are invented.) Name the file log-x.json. Start with the first six items.
'''
    visible = f'''You are an independent checker for a history-of-science project. Another AI model read several printed textbooks and recorded what each says on the topic "{title}". Your job is to find its mistakes.

The file claims-b-visible.json has {nv} claims. The PDFs have the page scans, one PDF per text, named by the text's siglum. Some claims contain errors placed there on purpose, some of them subtle changes of meaning, and there may be real errors too. Take nothing on trust. Do not try to guess which errors were planted: report everything that is wrong, and nothing that is only a matter of taste.

{RULES}

For every claim, open each cited page and check:
1. the printed page number (cites);
2. the statement, clause by clause: does the page say this, neither more nor less? Is it the author's own view or one he reports? Is anything settled that he leaves open, or put off that he decides?
3. the stance and the answer code, against the codes listed for the question;
4. the confidence level, and its printed words if given;
5. the quotation, word by word and in order, and its translation (if "orig" is null, check the translation against the page);
6. the persons and their roles (followed, opposed, reported, credited), and the reasons.

Before you mark something unsupported, read the page before and the page after the cited one.

{DEFS}

Verdicts
- "confirmed": nothing is wrong. No "changes". Add a "note" with the few printed words that best support the claim.
- "corrected": something is wrong. Give one item in "changes" for each wrong field.
- "cannot_check": you could not read the page. Add a "note".

In "changes":
- field: the path in the claim, such as answer, stance, statement, confidence.level, quote.orig, quote.tr, cites.0.page, persons.0.role (counting from 0)
- from / to: the full old value, copied exactly, and the full corrected value
- type: quote-transcription, translation, statement, stance, answer, question, confidence, citation, persons, reasons, rests-on, part, omission, other
- severity: form (spelling, accents, punctuation), reference (page or link), sense (what the text is said to hold, how firmly, or why)
- note: the printed words that show it, with their page

You need not check a claim's rests_on field. If a page takes a position on one of the listed questions and no claim for that text covers it, list it under "missing" as {{"question", "text", "note"}}.

Log format (one "checked" item for each of the {nv} claims, no other keys):

{log_form(run, entry, family, "b", "visible", [{"claim": ex[0], "mode": "visible", "verdict": "confirmed", "pages_viewed": ["B 300"], "note": "<printed words>"}, {"claim": ex[1], "mode": "visible", "verdict": "corrected", "pages_viewed": ["B 301"], "changes": [{"field": "confidence.level", "from": "certain", "to": "asserted", "type": "confidence", "severity": "sense", "note": "..."}]}])}

(The two example claims are invented.) Name the file log-b.json. Start with the first six claims.
'''
    return blind, visible


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entry"); ap.add_argument("run")
    ap.add_argument("--out", required=True)
    ap.add_argument("--family", default="openai", help="the checker's model family, for the log form")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if out.startswith(ROOT + os.sep):
        sys.exit("--out must be outside the repository")
    from PIL import Image, ImageDraw, ImageFont
    import img2pdf
    rdir = os.path.join(ROOT, "verification", a.entry, a.run)
    load = lambda *p: json.load(open(os.path.join(*p)))
    M, W, B = load(rdir, "manifest.json"), load(rdir, "work.json"), load(rdir, "blind.json")
    Q = {q["id"]: q for q in load(ROOT, "data", "questions.json")["questions"]}
    reg = load(ROOT, "data", "texts.json")["texts"]
    T = {t["id"]: t for t in reg}
    visible = [c for c in W["claims"] if c["id"] in set(M["sample"]["visible"])]
    os.makedirs(out, exist_ok=True)

    want, bad = {}, []
    for c in visible + B["claims"]:
        for x in c.get("cites", []):
            s = scan_of(x)
            if s is None:
                bad.append(f"{c['id']}: no image source for {x['url']}")
                continue
            for n in range(max(1, s[2] - MARGIN), s[2] + span(x["page"]) + MARGIN + 1):
                want.setdefault(c["text"], set()).add((s[0], s[1], n))
    tmp = tempfile.mkdtemp()

    def get(k):
        p = os.path.join(tmp, f"{abs(hash(k))}.jpg")
        u = image_url(*k)
        return k, p if u and curl(u, p) else None
    for k in {k for v in want.values() for k in v if k[0] == "ialeaf"}:
        image_url(*k)                               # fill the metadata cache first
        break
    allk = sorted({k for v in want.values() for k in v})
    with ThreadPoolExecutor(4) as ex:
        got = dict(ex.map(get, allk))
    bad += [f"image not fetched: {k}" for k in allk if not got[k]]

    font = ImageFont.load_default(26)
    texts = {}
    for t, keys in sorted(want.items()):
        ks = [k for k in sorted(keys) if got[k]]
        pages = []
        for i, k in enumerate(ks):
            im = Image.open(got[k]).convert("RGB")
            w = 1900 if k[0] == "ialeaf" else 1400
            if im.width > w:
                im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            s = Image.new("RGB", (im.width, im.height + 44), "white")
            s.paste(im, (0, 44))
            name = {"mdz": f"scan {k[2]}", "ia": f"scan n{k[2]}", "ialeaf": f"{k[1].split('|')[-1]}, leaf {k[2]}"}[k[0]]
            item = f" of {k[1]}" if len({x[1] for x in ks}) > 1 and k[0] != "ialeaf" else ""
            ImageDraw.Draw(s).text((12, 6), f"{t}  {name}{item}   (image {i + 1} of {len(ks)}; read the printed page number from the page itself)", fill="black", font=font)
            b = io.BytesIO(); s.save(b, "JPEG", quality=78); pages.append(b.getvalue())
        with open(os.path.join(out, f"{t}-pages.pdf"), "wb") as f:
            f.write(img2pdf.convert(pages))
        w = W["texts"][t]
        ids = [w["text"]] + ([w["also"]["text"]] if isinstance(w.get("also"), dict) else [])
        texts[t] = {"file": f"{t}-pages.pdf",
                    "book": "; also ".join(", ".join(str(v) for v in (T[i]["author"]["name"] if T[i].get("author") else None, T[i]["title"], T[i].get("place"), T[i].get("year")) if v) for i in ids if i in T)}
        print(f"{t}-pages.pdf: {len(pages)} pages")

    def pack(cs, arm):
        q = [{k: v for k, v in (("id", i), ("wording", Q[i]["wording"]), ("answers", Q[i]["answers"]), ("coding_note", Q[i].get("coding"))) if v}
             for i in sorted({c["question"] for c in cs})]
        return {"run": a.run, "entry": a.entry, "arm": arm, "texts": texts, "questions": q,
                "claims": [{k: v for k, v in c.items() if k != "blind"} for c in cs]}
    for fn, d in (("claims-x-blind.json", pack(B["claims"], "blind")), ("claims-b-visible.json", pack(visible, "visible"))):
        with open(os.path.join(out, fn), "w") as f:
            json.dump(d, f, ensure_ascii=False, indent=1); f.write("\n")
    pb, pv = prompts(a.run, a.entry, W["entry"]["title"], a.family, len(B["claims"]), len(visible))
    open(os.path.join(out, "prompt-x-blind.md"), "w").write(pb)
    open(os.path.join(out, "prompt-b-visible.md"), "w").write(pv)
    print(f"{len(B['claims'])} blind, {len(visible)} visible claims; written to {out}")
    for b in bad:
        print("MISSING", b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
