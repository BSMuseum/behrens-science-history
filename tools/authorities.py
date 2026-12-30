"""Count how the textbooks of a snapshot cite each person, and refresh data/authorities.json.

Usage:
  python3 -I tools/authorities.py 1775            # list persons cited in the 1775 claims, most-cited first
  python3 -I tools/authorities.py 1775 --write    # update the "cited" block of every entry in data/authorities.json

A person's citations are the claims whose persons list names them (claims/<snapshot>-*.json),
counted as distinct citing texts (by the claims file's siglum), claims, and roles.
"""
import collections, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def citations(snapshot):
    by = collections.defaultdict(lambda: {"texts": set(), "claims": 0, "roles": collections.Counter(),
                                          "topics": set(), "dates": None})
    for fn in sorted(glob.glob(os.path.join(ROOT, "claims", f"{snapshot}-*.json"))):
        F = json.load(open(fn))
        topic = os.path.basename(fn)[len(snapshot) + 1:-5]
        for c in F["claims"]:
            for p in c.get("persons", []):
                if isinstance(p, str):  # a bare name, as in ten 1875 files
                    p = {"name": p, "role": "role not recorded"}
                d = by[p["name"]]
                d["texts"].add(c["text"]); d["claims"] += 1; d["roles"][p.get("role")] += 1
                d["topics"].add(topic); d["dates"] = p.get("dates") or d["dates"]
    return by


def main():
    snap = sys.argv[1]
    by = citations(snap)
    if "--write" in sys.argv:
        path = os.path.join(ROOT, "data", "authorities.json")
        A = json.load(open(path))
        for a in A["authorities"]:
            d = by.get(a["person"]["name"])
            if d is None:
                sys.exit(f"{a['id']}: {a['person']['name']} not found in the {snap} claims")
            a["cited"] = {"snapshot": snap, "texts": sorted(d["texts"]), "claims": d["claims"],
                          "roles": dict(sorted(d["roles"].items())), "topics": sorted(d["topics"])}
        with open(path, "w") as f:
            f.write(json.dumps(A, indent=1, ensure_ascii=False))
    rows = sorted(by.items(), key=lambda kv: (-len(kv[1]["texts"]), -kv[1]["claims"], kv[0]))
    for name, d in rows:
        print(f"{name:45} {d['dates'] or '':14} texts={''.join(sorted(d['texts'])):8} claims={d['claims']}")


if __name__ == "__main__":
    main()
