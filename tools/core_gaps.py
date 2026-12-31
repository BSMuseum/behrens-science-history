"""Which core questions each region's books have still to be asked, snapshot by snapshot.

Usage: python3 -I tools/core_gaps.py                    a table of counts for the snapshots begun
       python3 -I tools/core_gaps.py <snapshot>         the unasked cells of one snapshot, by theme (works before any entry is written)
       python3 -I tools/core_gaps.py <snapshot> --asked also the unproved cells
       python3 -I tools/core_gaps.py <snapshot> --books         each region's books and its open cells (a gap batch is one region)
       python3 -I tools/core_gaps.py <snapshot> --region france [--asked]   one region's cells only

A cell is one core question (data/core_questions.json) for one region in one snapshot. It is
  answered   a regional book has a claim that holds, leans, rejects, is undecided, reports or declines
  silent     a claim not_taken_up with "searched": "book" (claims/README.md, "Core questions")
  unproved   only not_taken_up or not_found claims without that field: true of the parts read, no more
  unasked    no claim at all
Answered and silent cells are settled. Supplementary books are left out.
"""
import collections, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEAKS = {"holds", "leans", "rejects", "undecided", "reports", "declines"}

def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f: return json.load(f)

def cells():
    """{snapshot: {(region, question): state}} for every snapshot with chosen texts, and the snapshots with claims files."""
    core = load("data/core_questions.json")["questions"]
    region = {t["id"]: t.get("region") for t in load("data/texts.json")["texts"]}
    pd = os.path.join(ROOT, "proposals")
    for fn in sorted(os.listdir(pd)) if os.path.isdir(pd) else []:
        if fn.endswith(".json"):
            for t in load("proposals/" + fn).get("texts", []): region.setdefault(t["id"], t.get("region"))
    ids = lambda v: v if isinstance(v, list) else [v]
    slots, slot_of = {}, {}
    for s in load("data/snapshots.json")["snapshots"]:
        y = s["id"]
        # "Italy (fallback, clause 8)" is the slot of the region named before the bracket
        slots[y] = [r.split(" (")[0] for r, v in s["texts"].items() if v]
        # the slot a book fills is the one the plan gives it, which may not be where it was printed
        for topic, m in [(None, s["texts"])] + list((s.get("topic_texts") or {}).items()):
            for r, v in m.items():
                if r.split(" (")[0] in slots[y] and v:
                    for t in ids(v): slot_of[(y, topic, t)] = r.split(" (")[0]
    seen, written = collections.defaultdict(set), set()
    for fn in sorted(os.listdir(os.path.join(ROOT, "claims"))):
        if not re.fullmatch(r"\d{4}-[a-z0-9-]+\.json", fn): continue
        d = load("claims/" + fn); y, topic = fn[:4], fn[5:-5]
        written.add(y)
        for c in d["claims"]:
            t = d["texts"].get(c["text"], {})
            if t.get("role") == "supplementary": continue
            tid = t.get("text")
            r = slot_of.get((y, topic, tid)) or slot_of.get((y, None, tid)) or region.get(tid)
            st = "answered" if c["stance"] in SPEAKS else "silent" if c.get("searched") == "book" else "unproved"
            seen[(y, r, c["question"])].add(st)
    out = {}
    for y in sorted(slots):
        out[y] = {}
        for q in core:
            if "from" in q and y < q["from"]: continue
            for r in slots[y]:
                s = seen.get((y, r, q["id"]), set())
                out[y][(r, q["id"])] = next((x for x in ("answered", "silent", "unproved") if x in s), "unasked")
    stray = {k[:2] for k in seen if k[1] not in slots.get(k[0], [])}
    return out, written, stray

def slug(region):
    """The region as branch names give it: "Catholic German lands" is catholic-german."""
    return region.lower().removesuffix(" lands").replace(" ", "-")

def books(y):
    """{region: its books in snapshot y, main course first, then those that fill single topics}"""
    s = next(s for s in load("data/snapshots.json")["snapshots"] if s["id"] == y)
    out = {r.split(" (")[0]: [] for r, v in s["texts"].items() if v}
    for m in [s["texts"]] + list((s.get("topic_texts") or {}).values()):
        for r, v in m.items():
            b = out.get(r.split(" (")[0])
            if b is not None and v: b += [t for t in (v if isinstance(v, list) else [v]) if t not in b]
    return out

def main(args):
    out, written, stray = cells()
    for y, r in sorted(stray, key=str): print(f"NOTE {y}: a regional book of {r} fills no slot; its claims are not counted")
    if not args:
        print("snapshot  cells  answered  silent  unproved  unasked  settled")
        tot = collections.Counter()
        for y, C in out.items():
            if y not in written: continue
            n = collections.Counter(C.values()); tot += n; k = len(C)
            print(f"{y:>8} {k:>6} {n['answered']:>9} {n['silent']:>7} {n['unproved']:>9} {n['unasked']:>8} {100 * (n['answered'] + n['silent']) // k:>7}%")
        k = sum(tot.values())
        print(f"{'all':>8} {k:>6} {tot['answered']:>9} {tot['silent']:>7} {tot['unproved']:>9} {tot['unasked']:>8} {100 * (tot['answered'] + tot['silent']) // k:>7}%")
        return 0
    y = args[0]
    if y not in out: print(f"no chosen texts for {y}"); return 1
    if "--books" in args:
        n = {r: collections.Counter(s for (x, _), s in out[y].items() if x == r) for r in books(y)}
        for r, b in books(y).items():
            print(f"{slug(r)} | unasked {n[r]['unasked']} | unproved {n[r]['unproved']} | {'; '.join(b)}")
        return 0
    only = None
    if "--region" in args:
        i = args.index("--region") + 1
        only = {slug(r): r for r in books(y)}.get(args[i] if i < len(args) else "")
        if not only: print("--region needs one of: " + ", ".join(map(slug, books(y)))); return 1
    Q = {q["id"]: q for q in load("data/questions.json")["questions"]}
    want = {"unasked"} | ({"unproved"} if "--asked" in args else set())
    rows = collections.defaultdict(list)
    for (r, q), s in out[y].items():
        if s in want and only in (None, r): rows[(Q.get(q, {}).get("theme", "?"), q)].append(r + ("" if s == "unasked" else " (unproved)"))
    for (th, q), rs in sorted(rows.items()):
        print(f"{th} | {q} | {Q.get(q, {}).get('wording', '')} | {'; '.join(rs)}")
    print(f"{sum(map(len, rows.values()))} cells, {len(rows)} questions")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
