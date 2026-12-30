#!/usr/bin/env python3
"""Set up a verification run on one entry: draw the sample, plant errors, write the work copy.

    python3 -I tools/verify_setup.py <entry> --by "<model and session>" [--fraction 0.2]
            [--min-blind 12] [--plants N] [--key-out <path>]
            --sense-file <path> [--sense N]        (or --no-sense)
            [--sampled [--min-other 20] [--blind-share 0.5] [--min-visible-other 3]]

Run by a setup session that will not verify this run (CONTRIBUTING.md, "The verification
pass"). Writes, under verification/<entry>/<run>/:

  manifest.json  the run: the sample (seed and claim ids, public), the number of planted
                 errors and the SHA-256 of the key (the key itself is not here)
  work.json      the claims file the visible arm checks, with the planted errors applied
  blind.json     the blind claims, cut down to question, text, part and citations

and writes the key (which claims were planted, with the original and planted values) to
--key-out, default /tmp/<entry>-<run>-key.json, outside the repository. The setup session
commits the key on its own branch keys/<entry>-<run> (see CONTRIBUTING.md); the reconcile
session fetches it only after every verifier has pushed its log.

Since 2026-12-23 every claim that cites a page is checked visibly. A seeded share of the
claims without a quotation (--fraction, at least --min-blind) is coded blind first and then
checked visibly like the rest, so the blind log must be finished before the visible arm
starts. No error is planted in a blind claim. Besides the errors a script can make, the run
plants errors of sense: false statements the setup session writes after reading the page.
--sense-file is a JSON list of {"claim", "field", "planted", "note"} (field is statement or
reasons.N.detail; note says what the page has); the script draws --sense of them at random,
so write more than it needs.

With --sampled, the design used before that date: every claim with a quotation (a census), and a seeded random fraction (at least
--min-other) of the other claims that cite a page. A seeded share of that sample (at least
--min-blind, while leaving at least --min-visible-other of them for the visible arm) is
checked blind; those claims are not checked visibly, and work.json holds them cut down.
Defaults since 2026-12-03: at least 20
sampled and 12 blind (was 10 and 6), since six blind claims could not bound the rate of
errors two Claude readings share (run 1675-light 2026-12-02-fbf5). Planted
errors go only into visible sampled claims, at most one per claim, and only of kinds a
script can make (answer code, stance, confidence, printed page, a word of a quotation, a
person's role). They are easier to see than most real errors; score_verification.py says so.

claims/<entry>.json is never changed here, so a planted error a verifier misses cannot reach
main.
"""
import argparse, copy, datetime, glob, hashlib, json, os, random, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF_ORDER = ["doubtful", "possible", "probable", "certain"]
NO_CITE = {"not_taken_up", "not_found"}
BLIND_KEEP = ("id", "question", "text", "part")


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(obj):
    return hashlib.sha256(canon(obj).encode("utf-8")).hexdigest()


def file_sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def answer_codes():
    codes = {}
    for q in json.load(open(os.path.join(ROOT, "data", "questions.json")))["questions"]:
        codes[q["id"]] = [a["code"] for a in q.get("answers", [])]
    for fn in glob.glob(os.path.join(ROOT, "proposals", "*.json")):
        P = json.load(open(fn))
        for q in P.get("questions", []):
            codes[q["id"]] = [a["code"] for a in q.get("answers", [])]
        for qid, ans in P.get("answers", {}).items():
            codes.setdefault(qid, []).extend(a["code"] for a in ans)
    return codes


def plant_options(c, codes, rng):
    """Every error a script can plant in claim c: (kind, field path, original, planted)."""
    out = []
    st, ans = c.get("stance"), c.get("answer")
    if st in ("holds", "rejects", "leans") and ans:
        others = [x for x in codes.get(c["question"], []) if x != ans]
        if others:
            out.append(("answer", "answer", ans, rng.choice(others)))
    if st in ("holds", "rejects"):
        out.append(("stance", "stance", st, "rejects" if st == "holds" else "holds"))
    lv = (c.get("confidence") or {}).get("level")
    if lv in CONF_ORDER:
        i = CONF_ORDER.index(lv)
        out.append(("confidence", "confidence.level", lv, CONF_ORDER[i + 1] if i + 1 < len(CONF_ORDER) else CONF_ORDER[i - 1]))
    elif lv == "asserted":
        out.append(("confidence", "confidence.level", lv, "probable"))
    for k, ci in enumerate(c.get("cites", [])):
        p = str(ci.get("page", ""))
        if p.isdigit() and int(p) > 4:
            out.append(("citation", f"cites.{k}.page", p, str(int(p) + rng.choice([-2, -1, 1, 2]))))
            break
    orig = (c.get("quote") or {}).get("orig")
    if orig and len(orig.split()) >= 5:
        w = orig.split()
        j = rng.randrange(len(w) - 1)
        if w[j] != w[j + 1]:
            w[j], w[j + 1] = w[j + 1], w[j]
            out.append(("quote-transcription", "quote.orig", orig, " ".join(w)))
    for k, p in enumerate(c.get("persons", [])):
        if isinstance(p, dict) and p.get("role") in ("followed", "opposed"):
            out.append(("persons", f"persons.{k}.role", p["role"], "opposed" if p["role"] == "followed" else "followed"))
            break
    return out


def get_path(obj, path):
    for p in path.split("."):
        obj = obj[int(p)] if p.isdigit() else obj[p]
    return obj


def set_path(obj, path, value):
    parts = path.split(".")
    for p in parts[:-1]:
        obj = obj[int(p)] if p.isdigit() else obj[p]
    last = parts[-1]
    if last.isdigit():
        obj[int(last)] = value
    else:
        obj[last] = value


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entry")
    ap.add_argument("--by", required=True, help="model and session of the setup session")
    ap.add_argument("--fraction", type=float, default=0.2, help="share of the non-quotation claims sampled")
    ap.add_argument("--min-other", type=int, default=20, help="at least this many non-quotation claims sampled")
    ap.add_argument("--blind-share", type=float, default=0.5, help="share of the non-quotation sample checked blind")
    ap.add_argument("--min-blind", type=int, default=12, help="at least this many claims checked blind")
    ap.add_argument("--min-visible-other", type=int, default=3,
                    help="at least this many sampled non-quotation claims left for the visible arm")
    ap.add_argument("--plants", type=int, default=None, help="planted errors (default: 15%% of the visible sample, at least 3)")
    ap.add_argument("--key-out", default=None)
    ap.add_argument("--sampled", action="store_true", help="the design before 2026-12-23: check a sample, not every citing claim")
    ap.add_argument("--sense-file", default=None, help="JSON list of candidate errors of sense")
    ap.add_argument("--sense", type=int, default=5, help="errors of sense to plant (default 5)")
    ap.add_argument("--no-sense", action="store_true", help="plant only errors a script can make")
    a = ap.parse_args()
    if bool(a.sense_file) == a.no_sense:
        sys.exit("give --sense-file, or --no-sense to plant only mechanical errors")

    cpath = os.path.join(ROOT, "claims", a.entry + ".json")
    C = json.load(open(cpath))
    claims = C["claims"]
    today = datetime.date.today().isoformat()
    run = f"{today}-{os.urandom(2).hex()}"
    rdir = os.path.join(ROOT, "verification", a.entry, run)
    if os.path.exists(rdir):
        sys.exit(f"{rdir} exists")

    sample_seed = os.urandom(8).hex()
    plant_seed = os.urandom(8).hex()
    rs = random.Random(sample_seed)
    quoted = [c["id"] for c in claims if c.get("quote")]
    others = sorted(c["id"] for c in claims if not c.get("quote") and c.get("stance") not in NO_CITE and c.get("cites"))
    n_other = len(others) if not a.sampled else min(len(others), max(a.min_other, round(a.fraction * len(others))))
    other_sample = sorted(rs.sample(others, n_other))
    n_blind = min(max(0, len(other_sample) - a.min_visible_other),
                  max(a.min_blind, round(a.blind_share * len(other_sample))))
    if not a.sampled:
        n_blind = min(len(others), max(a.min_blind, round(a.fraction * len(others))))
    blind = sorted(rs.sample(other_sample, n_blind))
    visible = sorted(set(quoted) | (set(other_sample) - (set(blind) if a.sampled else set())))

    rp = random.Random(plant_seed)
    codes = answer_codes()
    byid = {c["id"]: c for c in claims}
    plants = []
    if a.sense_file:
        cand = json.load(open(a.sense_file))
        for s in cand:
            c = byid.get(s["claim"])
            if c is None or s["claim"] not in visible:
                sys.exit(f"sense candidate {s['claim']}: not a claim checked in this run")
            if not (s["field"] == "statement" or (s["field"].startswith("reasons.") and s["field"].endswith(".detail"))):
                sys.exit(f"sense candidate {s['claim']}: field must be statement or reasons.N.detail")
            if get_path(c, s["field"]) == s["planted"] or not s.get("note"):
                sys.exit(f"sense candidate {s['claim']}: unchanged text, or no note")
        usable = [s for s in cand if s["claim"] not in blind]
        if len({s["claim"] for s in usable}) != len(usable):
            sys.exit("sense candidates: one per claim")
        if len(usable) < a.sense:
            sys.exit(f"only {len(usable)} sense candidates outside the blind sample; {a.sense} needed, write more")
        for s in rp.sample(usable, a.sense):
            plants.append({"claim": s["claim"], "kind": "sense", "field": s["field"],
                           "original": get_path(byid[s["claim"]], s["field"]), "planted": s["planted"], "note": s["note"]})
    n_plants = a.plants if a.plants is not None else max(3, round((0.15 if a.no_sense else 0.07) * len(visible)))
    taken = {p["claim"] for p in plants} | set(blind)
    candidates = [cid for cid in visible if cid not in taken and plant_options(byid[cid], codes, random.Random(0))]
    n_plants = min(n_plants, len(candidates))
    for cid in sorted(rp.sample(candidates, n_plants)):
        kind, field, orig, planted = rp.choice(plant_options(byid[cid], codes, rp))
        plants.append({"claim": cid, "kind": kind, "field": field, "original": orig, "planted": planted})

    work = copy.deepcopy(C)
    wby = {c["id"]: c for c in work["claims"]}
    for p in plants:
        set_path(wby[p["claim"]], p["field"], p["planted"])
    plants.sort(key=lambda p: p["claim"])
    stubs = []
    for cid in blind:
        c = wby[cid]
        stub = {k: c[k] for k in BLIND_KEEP if k in c}
        stub["cites"] = [{k: v for k, v in ci.items() if k in ("vol", "page", "section", "url", "work", "scan")} for ci in c.get("cites", [])]
        stub["blind"] = True
        stubs.append(stub)
        if a.sampled:
            wby[cid].clear()
            wby[cid].update(stub)
    work["entry"]["verification_work"] = {
        "run": run,
        "note": "Work copy for a verification run. Some claims here contain planted errors (and in a sampled run some are cut down for blind coding). Never copy this file into claims/.",
    }

    key = {"run": run, "entry": a.entry, "plant_seed": plant_seed, "plants": plants}
    manifest = {
        "run": run,
        "entry": a.entry,
        "created": {"date": today, "by": a.by},
        "claims_sha256": file_sha(cpath),
        "writer": C["entry"].get("encoded", {}).get("by"),
        "sample": {
            "seed": sample_seed,
            "rule": ("every claim with a quotation, plus a seeded random fraction of the other claims that cite a page; a seeded share of that fraction checked blind"
                     if a.sampled else
                     "every claim that cites a page; a seeded share of those without a quotation coded blind first, then checked visibly too"),
            "fraction": a.fraction,
            "min_other": a.min_other,
            "blind_share": a.blind_share,
            "min_blind": a.min_blind,
            "min_visible_other": a.min_visible_other,
            "population": {"claims": len(claims), "quoted": len(quoted), "other_citing": len(others)},
            "visible": visible,
            "blind": blind,
        },
        "plants": {"count": len(plants), "sense": sum(p["kind"] == "sense" for p in plants), "key_sha256": sha(key), "key_branch": f"keys/{a.entry}-{run}"},
    }
    os.makedirs(rdir)
    with open(os.path.join(rdir, "manifest.json"), "w") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1); f.write("\n")
    with open(os.path.join(rdir, "work.json"), "w") as f:
        json.dump(work, f, ensure_ascii=False, indent=1); f.write("\n")
    with open(os.path.join(rdir, "blind.json"), "w") as f:
        json.dump({"run": run, "entry": a.entry, "claims": stubs}, f, ensure_ascii=False, indent=1); f.write("\n")
    kout = a.key_out or f"/tmp/{a.entry}-{run}-key.json"
    with open(kout, "w") as f:
        json.dump(key, f, ensure_ascii=False, indent=1); f.write("\n")
    print(f"run {run}: {len(visible)} visible ({len(quoted)} quoted), {len(blind)} blind, {len(plants)} planted ({manifest['plants']['sense']} of sense)")
    print(f"wrote {os.path.relpath(rdir, ROOT)}/manifest.json, work.json and blind.json; key at {kout} (do not commit it to the run branch)")


if __name__ == "__main__":
    main()
