"""List what a claims file's rests_on links could point to, for the dependency step.

Usage: python3 -I tools/rests_on_candidates.py <snapshot>-<topic> [--text SIGLUM] [--topics a,b,...]

For each regional text of the entry (or only SIGLUM), prints the entry's own position claims,
then the same text's position claims (same texts.json id) in every other claims file of the
snapshot in claims/, one line each: id, question=answer/stance, the start of the statement and
the pages cited. Read the cited pages of the entry's claims with this list beside them: a link is
coded only where the text itself joins the two positions (claims/README.md, "Dependencies
between claims"). --topics limits the other files listed.

Claims of topics still on open branches are not in claims/ on main. To see them, check out or
merge their claims files into the working tree first (the dependency pass after a parallel batch,
CONTRIBUTING.md "Dependencies").

Also lists, for the whole snapshot, rests_on items still given as question and answer where a
claim of the same text now records that position, so they can be replaced by the claim id.
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSITIONS = {"holds", "rejects", "leans", "undecided"}

def pages(c):
    out = []
    for ci in c.get("cites", []):
        out.append(str(ci.get("page", "?")))
    return ",".join(out)

def line(c, width=110):
    s = c.get("statement", "").replace("\n", " ")
    if len(s) > width: s = s[:width - 1] + "…"
    ans = c.get("answer") or ""
    ro = f"  [rests_on {len(c['rests_on'])}]" if c.get("rests_on") else ""
    return f"{c['id']}  {c['question']}={ans}/{c['stance']}  p.{pages(c)}  {s}{ro}"

def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    opts = {a.split("=")[0]: (a.split("=", 1)[1] if "=" in a else None) for a in argv if a.startswith("--")}
    # also accept "--text X" and "--topics X" as two words
    for k in ("--text", "--topics"):
        if k in argv and opts.get(k) is None:
            i = argv.index(k)
            opts[k] = argv[i + 1] if i + 1 < len(argv) else None
            if opts[k] in args: args.remove(opts[k])
    if not args:
        print(__doc__); return 2
    entry = args[0]
    snap = entry.split("-", 1)[0]
    files = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "claims", f"{snap}-*.json"))):
        files[os.path.basename(f)[:-5]] = json.load(open(f, encoding="utf-8"))
    if entry not in files:
        print(f"claims/{entry}.json not found"); return 2
    C = files[entry]
    only = opts.get("--text")
    topics = set(opts["--topics"].split(",")) if opts.get("--topics") else None

    def tid(F, sig):
        return F["texts"].get(sig, {}).get("text")

    for sig, t in C["texts"].items():
        if t.get("role") == "supplementary" or (only and sig != only):
            continue
        me = tid(C, sig)
        print(f"\n=== {sig}  {me}")
        print("--- this entry")
        for c in C["claims"]:
            if c["text"] == sig and c["stance"] in POSITIONS:
                print(line(c))
        print("--- the same text in other topics")
        for k, F in files.items():
            if k == entry or (topics and k.split("-", 1)[1] not in topics):
                continue
            for s2 in F["texts"]:
                if tid(F, s2) != me:
                    continue
                for c in F["claims"]:
                    if c["text"] == s2 and c["stance"] in POSITIONS:
                        print(line(c))

    # placeholders that a claim now records
    have = {}
    for k, F in files.items():
        for c in F["claims"]:
            if c["stance"] in POSITIONS and c.get("answer"):
                have.setdefault((tid(F, c["text"]), c["question"], c["answer"]), []).append(c["id"])
    todo = []
    for k, F in files.items():
        for c in F["claims"]:
            for r in c.get("rests_on", []):
                if "claim" not in r:
                    hit = have.get((tid(F, c["text"]), r.get("question"), r.get("answer")))
                    if hit:
                        todo.append(f"{c['id']}: {r.get('question')}={r.get('answer')} -> {', '.join(hit)}")
    if todo:
        print(f"\n=== rests_on given as question and answer that a claim now records ({snap})")
        for t in todo: print(t)
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
