"""Refresh and report the reception blocks of data/texts.json and data/authorities.json.

Usage:
  python3 -I tools/reception_counts.py            # print the gap table from the stored counts
  python3 -I tools/reception_counts.py --write    # re-run every stored OpenAlex query, update counts and date

Method openalex-author-title-v1: for each stored query (author name AND the work's title),
count OpenAlex works matching it with filter language:en ("en") and without a language
filter ("all"). See the "reception" convention in data/texts.json for what the counts
do and do not measure.
"""
import datetime, json, os, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = [(os.path.join(ROOT, "data", "texts.json"), "texts"),
         (os.path.join(ROOT, "data", "authorities.json"), "authorities")]
API = "https://api.openalex.org/works?per-page=1&search="


def count(query, english):
    url = API + urllib.parse.quote(query) + ("&filter=language:en" if english else "")
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)["meta"]["count"]


def refresh(D, key):
    today = datetime.date.today().isoformat()
    for t in D[key]:
        att = t.get("reception", {}).get("english_attention")
        if not att:
            continue
        for k, v in att.items():
            if isinstance(v, dict) and "query" in v:
                v["en"], v["all"] = count(v["query"], True), count(v["query"], False)
                time.sleep(0.3)
        att["date"] = today
        print(t["id"], "refreshed", file=sys.stderr)


def table(D, key):
    rows = []
    for t in D[key]:
        r = t.get("reception")
        if not r:
            continue
        st = r["english_translation"]["status"]
        att = r.get("english_attention", {})
        en = sum(v["en"] for v in att.values() if isinstance(v, dict) and "en" in v)
        orig = att.get("original_title", {})
        share = f"{orig['en'] / orig['all']:.0%}" if orig.get("all") else "-"
        cited = t.get("cited", {})
        where = t.get("snapshot") or "".join(cited.get("texts", []))
        rows.append((st != "english_text", st, en, share, t["id"], where, t["language"]))
    order = {"none_found": 0, "excerpts": 1, "partial": 2, "full": 3, "english_text": 4}
    rows.sort(key=lambda x: (order[x[1]], x[2]))
    print(f"\n{key}\n{'id':32} {'snap/cited':10} {'lang':4} {'translation':12} {'en works':>8} {'en share':>8}")
    for _, st, en, share, tid, snap, lang in rows:
        print(f"{tid:32} {snap:10} {lang:4} {st:12} {en:8} {share:>8}")


def main():
    for path, key in FILES:
        D = json.load(open(path))
        if "--write" in sys.argv:
            refresh(D, key)
            with open(path, "w") as f:
                f.write(json.dumps(D, indent=1, ensure_ascii=False))
        table(D, key)


if __name__ == "__main__":
    main()
