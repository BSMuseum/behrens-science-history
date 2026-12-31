"""Mechanical checks for the Behrens Science History claims files.

Usage: python3 -I tools/check_claims.py [<dir>] [--urls]
<dir> is the repository root (default: the parent of tools/), with the registries
(questions.json, texts.json) in data/ and the <snapshot>-<topic>.json files in claims/.
A flat folder holding all of them together also works, as in the old project layout.
Proposals in proposals/*.json (new questions, answers and texts from entry branches,
see CONTRIBUTING.md) are added to the registries for the check.
Exit status 1 if any error is found.
Dependency coverage: a coded claims file with too few rests_on links, or joined to no other topic
of its snapshot, is an error (see THIN_DENSITY, ISOLATED_MIN_FILES and LEGACY_THIN below).
Warnings (printed, not counted as errors): an entry page linking a page of one of its texts
that no claim or placement of the snapshot cites, outside the front matter and more than two
leaves from any cited page (see entry_link_warnings); a person's name that looks like another
name already in use (see person_names).
Person names: data/person_names.json lists the forms not to use and the bare names that fit
several people; either is an error. A person without a role, or with a role
outside PERSON_ROLES, is an error too.

A siglum whose entry in a claims file's "texts" has "role": "supplementary" (a text read
alongside the regional texts but filling no slot, R1 clause 2) may have claims, but is not
required to cover the common-ground questions.
"""
import difflib, importlib.util, json, os, re, sys, subprocess, unicodedata

STANCES = {"holds", "rejects", "leans", "undecided", "reports", "declines", "not_taken_up", "not_found"}
NEEDS_ANSWER = {"holds", "rejects", "leans"}
NO_CITE = {"not_taken_up", "not_found"}
REASONS = {"experiment", "observation", "mathematics", "authority", "consensus", "scripture", "design",
           "analogy", "metaphysics", "sufficient-reason", "simplicity", "explanatory-scope", "refutation", "other"}
LEVELS = {"certain", "probable", "possible", "doubtful", "asserted", "none"}
READ_FROM = {"image", "ocr", "unknown"}
PARTS = {"common", "dispute", "open", "why", "place"}
ROLES = {None, "supplementary"}
DEP_KINDS = {"premise", "same-agent", "instance"}
DEP_BASIS = {"page", "entry"}
# Set to True once the rests_on backfill of the existing files is finished (claims/README.md).
REQUIRE_RESTS_ON = False
# Dependency coverage (CONTRIBUTING.md "Dependencies", Bruce 2026-12-13). A coded claims file is an
# error if it has fewer rests_on links than THIN_DENSITY per position claim (holds, rejects, leans,
# undecided), or if, in a snapshot of at least ISOLATED_MIN_FILES claims files, no link joins it to
# another topic in either direction (out: its claims rest on another topic's, or on a question and
# answer not yet written; in: another topic's claims rest on its). The entry block's rests_on
# marker may carry "thin": "<why>", which turns both into notices; the pull request must say so.
THIN_DENSITY = 0.10
ISOLATED_MIN_FILES = 5
# Files coded before these checks that fail them, exempt until their dependency pass is done.
# Remove each one as its pass is merged; the checker says when a listed file passes.
LEGACY_THIN = set()   # empty: every coded file has had its dependency pass

PAGE_URL = re.compile(r"^(.*?(?:/page/n|[?&]page=))(\d+)")
FRONT_MATTER_LEAVES = 25   # links to the first leaves of a scan (title page, preface) need no claim
NEAR_PAGES = 2             # a link within this many leaves of a cited page counts as backed

def dependency_coverage(files):
    """(message, "error" | "notice") for coded claims files with too few rests_on links, or
    joined to no other topic of their snapshot; see THIN_DENSITY and ISOLATED_MIN_FILES."""
    ids = {fn[:-5]: C for fn, C in files.items()}
    per_snap = {}
    for k, C in ids.items():
        per_snap.setdefault(C["entry"].get("snapshot"), set()).add(k)
    inbound = {k: 0 for k in ids}
    for k, C in ids.items():
        for c in C["claims"]:
            for r in c.get("rests_on", []):
                tgt = r.get("claim", "").rsplit("-", 1)[0]
                if tgt and tgt != k and tgt in inbound: inbound[tgt] += 1
    out = []
    for k, C in sorted(ids.items()):
        marker = C["entry"].get("rests_on")
        if not isinstance(marker, dict): continue
        pos = sum(1 for c in C["claims"] if c.get("stance") in ("holds", "rejects", "leans", "undecided"))
        links = [r for c in C["claims"] for r in c.get("rests_on", [])]
        outbound = sum(1 for r in links if "claim" not in r or not r["claim"].startswith(k + "-"))
        problems = []
        if pos and len(links) < THIN_DENSITY * pos:
            problems.append(f"{len(links)} rests_on links for {pos} positions (fewer than {THIN_DENSITY:g} per position)")
        if len(per_snap.get(C["entry"].get("snapshot"), ())) >= ISOLATED_MIN_FILES and not outbound and not inbound[k]:
            problems.append("no rests_on link to or from any other topic of the snapshot")
        if not problems:
            if k in LEGACY_THIN: out.append((f"{k} now passes the dependency checks; remove it from LEGACY_THIN", "notice"))
            continue
        msg = f"claims/{k}.json: " + "; ".join(problems) + " (CONTRIBUTING.md, Dependencies)"
        if marker.get("thin"): out.append((msg + f"; marked thin: {marker['thin']}", "notice"))
        elif k in LEGACY_THIN: out.append((msg + "; coded before these checks, awaiting its dependency pass", "notice"))
        else: out.append((msg, "error"))
    return out

def entry_link_warnings(d, files):
    """Page links (scan URLs with a page number) in entries/<snapshot>/<topic>.html into a text
    the topic's claims file cites, where no claim or placement in any claims file of the same
    snapshot cites that page or one within NEAR_PAGES leaves of it (an entry may point to a
    passage coded under another topic). Such prose either rests on a page never coded as a
    claim, or links the wrong page. Links into other books (a text passed over, an edition
    compared) are context and are not checked."""
    def pages(C):
        out = set()
        placement = C.get("placement", C["entry"].get("placement", []))
        for c in list(C["claims"]) + list(placement or []):
            for ci in c.get("cites", []):
                m = PAGE_URL.match(ci.get("url", ""))
                if m: out.add((m.group(1), int(m.group(2))))
        return out
    by_snap = {}
    for C in files.values():
        by_snap.setdefault(C["entry"].get("snapshot"), set()).update(pages(C))
    out = []
    for fn, C in files.items():
        snap, topic = C["entry"]["id"].split("-", 1)
        ef = os.path.join(d, "entries", snap, topic + ".html")
        if not os.path.exists(ef):
            out.append(f"{fn}: no entry page {os.path.relpath(ef, d)}")
            continue
        bases = {b for b, _ in pages(C)}
        cited = by_snap.get(C["entry"].get("snapshot"), set())
        html = open(ef, encoding="utf-8").read()
        for u in sorted({h.replace("&amp;", "&") for h in re.findall(r'href="([^"]+)"', html)}):
            m = PAGE_URL.match(u)
            if not m or m.group(1) not in bases: continue
            b, p = m.group(1), int(m.group(2))
            if p <= FRONT_MATTER_LEAVES: continue
            if any((b, p + i) in cited for i in range(-NEAR_PAGES, NEAR_PAGES + 1)): continue
            out.append(f"{os.path.relpath(ef, d)}: links {u}, which no claim or placement in the {snap} claims files cites")
    return out

PERSON_ROLES = {"followed", "opposed", "reported", "credited"}
NAME_SKIP = {"the", "of", "de", "von", "van", "du", "le", "la", "and", "da", "der", "del", "ibn", "al", "st", "saint",
             "sj", "osb", "pope", "sir", "count", "lord", "comte", "some", "followers"}
LOOKALIKE = 0.88           # similarity of two spellings above which a warning is printed

def name_words(name):
    """The words of a name in lower case, without accents, particles and titles."""
    s = "".join(ch for ch in unicodedata.normalize("NFD", name) if not unicodedata.combining(ch)).lower()
    s = s.replace("ø", "o").replace("ß", "ss")
    return [w for w in re.findall(r"[a-z]+", s) if w not in NAME_SKIP]

def person_roles(files, reg):
    """(message, "error" | "notice") for the roles in the persons lists. A missing role is an error,
    except for the mentions under "roles_pending" in data/person_names.json; so is a role outside
    PERSON_ROLES."""
    pending = {(p["claim"], p["name"]): p["why"] for p in reg.get("roles_pending", [])}
    out, hit = [], set()
    for fn, C in files.items():
        for c in C["claims"]:
            for p in c.get("persons", []):
                p = p if isinstance(p, dict) else {"name": p}
                key, role = (c.get("id"), p.get("name")), p.get("role")
                if not role:
                    if key in pending:
                        hit.add(key); out.append((f"{fn} {key[0]}: person {key[1]} has no role yet: {pending[key]}", "notice"))
                    else: out.append((f"{fn} {key[0]}: person {key[1]} has no role ({', '.join(sorted(PERSON_ROLES))})", "error"))
                elif role not in PERSON_ROLES:
                    out.append((f"{fn} {key[0]}: person {key[1]} has role {role}: use {', '.join(sorted(PERSON_ROLES))}", "error"))
    for cid, n in sorted(set(pending) - hit):
        out.append((f"person_names.json: {n} in {cid} is no longer without a role; remove it from roles_pending", "notice"))
    return out

def person_names(files, reg):
    """(message, "error" | "warning" | "notice") for the names in the persons lists, against
    data/person_names.json. A variant is an error, as is a bare name that fits several people,
    unless the person carries a note. Two names in use are a lookalike (warning) if the words of
    one are all in the other, or their spellings are nearly the same, or they share a word and
    have the same dates; pairs under "distinct" are passed over."""
    accepted = {v: k for k, vs in reg.get("variants", {}).items() for v in vs}
    ambiguous = reg.get("ambiguous", {})
    distinct = {frozenset(p) for p in reg.get("distinct", [])}
    pending = {(p["file"], p["name"]) for p in reg.get("pending", [])}
    out, where, dates, hit = [], {}, {}, set()
    for v, k in accepted.items():
        if k in accepted: out.append((f"person_names.json: {k} is both an accepted name and a variant of {accepted[k]}", "error"))
        if v in ambiguous: out.append((f"person_names.json: {v} is both a variant and ambiguous", "error"))
    for fn, C in files.items():
        for c in C["claims"]:
            for p in c.get("persons", []):
                p = p if isinstance(p, dict) else {"name": p}
                n = p.get("name")
                if not n: out.append((f"{fn} {c.get('id')}: person without a name", "error")); continue
                if n in accepted:
                    if (fn[:-5], n) in pending: hit.add((fn[:-5], n)); kind = "notice"
                    else: kind = "error"
                    out.append((f"{fn} {c.get('id')}: person {n}: use the accepted name {accepted[n]} (data/person_names.json)", kind))
                    continue
                if n in ambiguous:
                    if not p.get("note"):
                        out.append((f"{fn} {c.get('id')}: person {n} fits several people ({'; '.join(ambiguous[n])}): say which, or add a note why it cannot be settled", "error"))
                    continue
                where.setdefault(n, c.get("id"))
                if p.get("dates"): dates.setdefault(n, set()).add(re.sub(r"[^0-9a-z]+", "-", p["dates"].lower()))
    for f, n in sorted(pending - hit):
        out.append((f"person_names.json: {n} is no longer in {f}; remove it from pending", "notice"))
    words = {n: name_words(n) for n in where}
    bucket = {}   # compare only names that share the first three letters of some word
    for n, ws in words.items():
        for w in {w[:3] for w in ws}: bucket.setdefault(w, set()).add(n)
    pairs = {frozenset((a, b)) for ns in bucket.values() for a in ns for b in ns if a < b}
    for pr in sorted(pairs - distinct, key=sorted):
        a, b = sorted(pr)
        A, B = set(words[a]), set(words[b])
        if (A <= B or B <= A
                or difflib.SequenceMatcher(None, " ".join(words[a]), " ".join(words[b])).ratio() >= LOOKALIKE
                or (A & B and {x for x in dates.get(a, ()) if re.search(r"\d{3}", x)} & dates.get(b, set()))):
            out.append((f"persons {a} ({where[a]}) and {b} ({where[b]}) look alike: use one name, or list the pair under distinct in data/person_names.json", "warning"))
    return out

def core_questions(dd, qs):
    """Errors in data/core_questions.json, and open cells in snapshots marked core_complete."""
    p = os.path.join(dd, "core_questions.json")
    if not os.path.exists(p): return []
    core = json.load(open(p, encoding="utf-8"))["questions"]
    snaps = json.load(open(os.path.join(dd, "snapshots.json"), encoding="utf-8"))
    out, seen = [], set()
    for q in core:
        if q["id"] in seen: out.append(f"core_questions.json: {q['id']} repeated")
        seen.add(q["id"])
        if q["id"] not in qs: out.append(f"core_questions.json: unknown question {q['id']}")
        if q.get("by") not in {"main", "later", "judgment", "sample"}: out.append(f"core_questions.json: {q['id']} has bad by {q.get('by')}")
        if "from" in q and q["from"] not in snaps["grid"]: out.append(f"core_questions.json: {q['id']} from {q['from']} is not a snapshot of the grid")
    done = [s["id"] for s in snaps["snapshots"] if s.get("core_complete")]
    if done and not out:
        spec = importlib.util.spec_from_file_location("core_gaps", os.path.join(os.path.dirname(os.path.abspath(__file__)), "core_gaps.py"))
        g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
        cells = g.cells()[0]
        for y in done:
            for (r, q), st in cells[y].items():
                if st in ("unasked", "unproved"): out.append(f"snapshot {y} is marked core_complete but {q} is {st} for {r}")
    return out

def main(d, check_urls):
    errs = []
    E = lambda m: errs.append(m)
    dd = os.path.join(d, "data") if os.path.isdir(os.path.join(d, "data")) else d
    cd = os.path.join(d, "claims") if os.path.isdir(os.path.join(d, "claims")) else d
    Q = json.load(open(os.path.join(dd, "questions.json")))["questions"]
    T = json.load(open(os.path.join(dd, "texts.json")))["texts"]
    # Proposals from entry branches not yet folded into the registries (CONTRIBUTING.md)
    pd = os.path.join(d, "proposals")
    if os.path.isdir(pd):
        known_q = {q["id"]: q for q in Q}
        known_t = {t["id"] for t in T}
        for fn in sorted(f for f in os.listdir(pd) if f.endswith(".json")):
            P = json.load(open(os.path.join(pd, fn)))
            for q in P.get("questions", []):
                if q["id"] in known_q: E(f"proposals/{fn}: new question {q['id']} already exists")
                else: known_q[q["id"]] = q; Q.append(q)
            for qid, ans in P.get("answers", {}).items():
                if qid not in known_q: E(f"proposals/{fn}: answers for unknown question {qid}"); continue
                have = {a["code"] for a in known_q[qid].get("answers", [])}
                for a in ans:
                    if a["code"] in have: E(f"proposals/{fn}: answer {qid}/{a['code']} already exists")
                known_q[qid] = dict(known_q[qid], answers=known_q[qid].get("answers", []) + ans)
            Q = list(known_q.values())
            for t in P.get("texts", []):
                if t["id"] in known_t: E(f"proposals/{fn}: new text {t['id']} already exists")
                else: known_t.add(t["id"]); T.append(t)
    qs = {}
    for q in Q:
        if q["id"] in qs: E(f"question id repeated: {q['id']}")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", q["id"]): E(f"bad question id: {q['id']}")
        codes = [a["code"] for a in q.get("answers", [])]
        if len(codes) != len(set(codes)): E(f"{q['id']}: answer code repeated")
        qs[q["id"]] = set(codes)
    for q in Q:
        if q.get("parent") and q["parent"] not in qs: E(f"{q['id']}: parent {q['parent']} missing")
    ts = {t["id"]: t for t in T}
    if len(ts) != len(T): E("text id repeated")
    urls = set()
    files = {}
    for fn in sorted(os.listdir(cd)):
        if re.fullmatch(r"\d{4}-[a-z0-9-]+\.json", fn):
            files[fn] = json.load(open(os.path.join(cd, fn)))
    # every claim by id, with its snapshot and the texts.json id of its text, for rests_on
    allc = {}
    for fn, C in files.items():
        for c in C["claims"]:
            tid = C["texts"].get(c.get("text"), {}).get("text")
            allc[c.get("id")] = (C["entry"].get("snapshot"), tid)
    uncoded = []
    for fn, C in files.items():
        ent = C["entry"]
        if "verification_work" in ent: E(f"{fn}: is a verification work copy (planted errors); restore the claims file from main")
        if fn != ent["id"] + ".json": E(f"{fn}: entry id {ent['id']} does not match file name")
        ro = ent.get("rests_on")
        if ro is None: uncoded.append(fn)
        elif not (isinstance(ro, dict) and ro.get("date") and ro.get("by")): E(f"{fn}: entry rests_on needs date and by")
        sig = C["texts"]
        for s, v in sig.items():
            if v["text"] not in ts: E(f"{fn}: siglum {s} -> unknown text {v['text']}")
            if v.get("role") not in ROLES: E(f"{fn}: siglum {s} has unknown role {v.get('role')}")
        required = {s for s, v in sig.items() if v.get("role") != "supplementary"}
        seen, cover = set(), {}
        for c in C["claims"]:
            cid = c.get("id", "?")
            where = f"{fn} {cid}"
            if cid in seen: E(f"{where}: id repeated")
            seen.add(cid)
            if not cid.startswith(ent["id"] + "-"): E(f"{where}: id should start with {ent['id']}-")
            if c["question"] not in qs: E(f"{where}: unknown question {c['question']}"); continue
            if c["text"] not in sig: E(f"{where}: unknown siglum {c['text']}")
            st = c.get("stance")
            if st not in STANCES: E(f"{where}: bad stance {st}")
            if c.get("part") not in PARTS: E(f"{where}: bad part {c.get('part')}")
            if st in NEEDS_ANSWER and c.get("answer") not in qs[c["question"]]:
                E(f"{where}: answer {c.get('answer')} not among {c['question']}'s answers")
            for b in c.get("between", []):
                if b not in qs[c["question"]]: E(f"{where}: between-code {b} unknown")
            if st not in NO_CITE and not c.get("cites"): E(f"{where}: no citation")
            for ci in c.get("cites", []):
                if not ci.get("url"): E(f"{where}: citation without url")
                else: urls.add(ci["url"])
                if ci.get("read_from", "unknown") not in READ_FROM: E(f"{where}: bad read_from")
            for r in c.get("reasons", []):
                if r.get("kind") not in REASONS: E(f"{where}: bad reason kind {r.get('kind')}")
            lv = c.get("confidence", {}).get("level")
            if st not in NO_CITE and st != "declines" and lv not in LEVELS: E(f"{where}: bad or missing confidence level")
            qu = c.get("quote")
            if qu:
                if qu.get("from_image") is not True: E(f"{where}: quotation not marked as read from the image")
                if not any(ci.get("read_from") == "image" for ci in c.get("cites", [])): E(f"{where}: quotation but no citation read from the image")
                if qu.get("orig") is None and qu.get("lang") != "en" and not qu.get("note"): E(f"{where}: original missing without a note")
            if not c.get("statement"): E(f"{where}: no statement")
            if "searched" in c:
                if c["searched"] != "book" or st != "not_taken_up": E(f"{where}: searched can only be \"book\", on a not_taken_up claim")
                if not c.get("note"): E(f"{where}: searched needs a note naming the books, parts and words searched")
            mine = allc.get(cid)
            for k, dep in enumerate(c.get("rests_on", [])):
                w = f"{where} rests_on[{k}]"
                if dep.get("kind") not in DEP_KINDS: E(f"{w}: bad kind {dep.get('kind')}")
                if dep.get("basis") not in DEP_BASIS: E(f"{w}: bad basis {dep.get('basis')}")
                if "claim" in dep:
                    if "question" in dep or "answer" in dep: E(f"{w}: give claim, or question and answer, not both")
                    if dep["claim"] == cid: E(f"{w}: a claim cannot rest on itself")
                    elif dep["claim"] not in allc: E(f"{w}: unknown claim {dep['claim']}")
                    elif allc[dep["claim"]] != mine: E(f"{w}: {dep['claim']} is not by the same text in the same snapshot")
                else:
                    if dep.get("question") not in qs: E(f"{w}: unknown question {dep.get('question')}")
                    elif dep.get("answer") not in qs[dep["question"]]: E(f"{w}: answer {dep.get('answer')} not among {dep['question']}'s answers")
            cover.setdefault((c["question"], c.get("part")), set()).add(c["text"])
        # every common-ground question must say something for every regional (non-supplementary) text
        for (q, part), have in cover.items():
            if part in ("common",) and not required <= have:
                E(f"{fn}: common-ground question {q} lacks a claim (or not_found) for {sorted(required - have)}")
    for m in core_questions(dd, qs): E(m)
    # entry prose should link only pages that claims cite (warning, not error)
    warns = entry_link_warnings(d, files)
    pn = os.path.join(dd, "person_names.json")
    if os.path.exists(pn):
        reg = json.load(open(pn, encoding="utf-8"))
        for msg, kind in person_names(files, reg) + person_roles(files, reg):
            if kind == "error": E(msg)
            elif kind == "warning": warns.append(msg)
            else: print("NOTICE", msg)
    for w in warns: print("WARNING", w)
    for msg, kind in dependency_coverage(files):
        if kind == "error": E(msg)
        else: print("NOTICE", msg)
    if uncoded:
        msg = f"{len(uncoded)} claims files without the entry block's rests_on (dependencies not yet coded): " + ", ".join(uncoded)
        if REQUIRE_RESTS_ON: E(msg)
        else: print("NOTICE", msg)
    if check_urls:
        for u in sorted(urls):
            code = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-L", "-m", "40", u],
                                  capture_output=True, text=True).stdout
            if code != "200": E(f"url {code}: {u}")
    for e in errs: print("ERROR", e)
    print(f"{len(errs)} errors, {len(warns)} warnings; {len(qs)} questions, {len(ts)} texts, {len(urls)} distinct citation urls")
    return 1 if errs else 0

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = args[0] if args else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.exit(main(root, "--urls" in sys.argv))
