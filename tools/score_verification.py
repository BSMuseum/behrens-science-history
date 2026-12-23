#!/usr/bin/env python3
"""Score a verification run and, optionally, apply its corrections to the claims file.

    python3 -I tools/score_verification.py <entry> <run> --key <path>     # score; writes score.json
    python3 -I tools/score_verification.py <entry> <run> --apply <label>  # apply that verifier's corrections

Reads verification/<entry>/<run>/manifest.json, every log-<label>.json there, the key
(--key, or key.json in the run folder once it has been copied in after unblinding) and,
if present, adjudication.json. The format of each is in CONTRIBUTING.md, "The verification
pass". Exit status 1 on a format error or a key that does not match the manifest's hash.

What it reports, with Wilson 95% intervals:

- Planted errors (visible arm, per verifier): caught (a change logged on the planted field),
  touched (any change logged on the claim), restored (changed back to the original value).
  This is the verifier's recall against known errors. Planted errors are mechanical, so this
  is an upper bound on recall for real errors of the same kinds and says nothing about
  errors of sense in the statements.
- Real errors (visible arm, per verifier, planted claims excluded): share of checked claims
  with any correction and with a correction of sense, in two strata (claims with a quotation,
  a census; other claims, a random sample), corrections by type, and the number expected
  in the whole file.
- Blind arm: each blind coding (stance and answer) against the original claim, per verifier.
  On a question with exactly two answer codes, rejecting one code is the same position as
  holding the other ("rejects yes" = "holds no"), so the two codings agree; the claims that
  agree only by this rule are listed.
  Where a verifier of the writer's family (Claude) and one of another family both coded a
  claim, the three-way pattern: all agree; same family agrees and the other family disagrees
  (where Claude's errors may be shared, or the other model is wrong: to adjudicate); the
  blind Claude disagrees alone; the original stands alone (the original is probably wrong).
  With adjudication.json, how many of the adjudicated cases had the original wrong.
- Rulings (visible-adjudication.json, written by the reconcile session): how many of the
  verifier's corrections the page upholds, the rate of real errors after those rulings,
  whether each planted error of sense was recognised, and what the rereading of a seeded
  sample of confirmed claims found (errors the verifier passed). The scorer prints that
  sample. Planted errors of sense are reported apart from the mechanical ones; without a
  ruling, a correction logged on the planted field counts as caught.
- Two visible verifiers: the capture-recapture (Chapman) estimate of real errors in the
  claims both checked, which assumes the two find errors independently; and, for each
  verifier, errors found divided by its planted-error recall.
"""
import argparse, datetime, glob, hashlib, json, math, os, random, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = {"quote-transcription", "translation", "statement", "stance", "answer", "question", "confidence",
         "citation", "persons", "reasons", "rests-on", "part", "omission", "other"}
SEVERITY = {"form", "reference", "sense"}
VERDICTS = {"confirmed", "corrected", "cannot_check"}
BLIND_VERDICTS = {"coded", "cannot_check"}
ARMS = {"visible", "blind"}
NEEDS_ANSWER = {"holds", "rejects", "leans"}


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def wilson(k, n):
    if n == 0:
        return None
    z = 1.96
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(k / n, 3), round(max(0, c - h), 3), round(min(1, c + h), 3)]


def rate(k, n):
    w = wilson(k, n)
    return {"k": k, "n": n, "rate": w[0] if w else None, "ci95": w[1:] if w else None}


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


def question_codes():
    """Answer codes per question, from data/questions.json and any proposals not yet folded."""
    codes = {q["id"]: [a["code"] for a in q.get("answers", [])]
             for q in json.load(open(os.path.join(ROOT, "data", "questions.json")))["questions"]}
    for fn in sorted(glob.glob(os.path.join(ROOT, "proposals", "*.json"))):
        P = json.load(open(fn))
        for q in P.get("questions", []):
            codes.setdefault(q["id"], [a["code"] for a in q.get("answers", [])])
        for qid, ans in P.get("answers", {}).items():
            codes.setdefault(qid, []).extend(a["code"] for a in ans if a["code"] not in codes.get(qid, []))
    return codes


def same_coding(a, b, codes=None):
    """Stance and, where the stance needs one, answer; leans counts as holds. With codes (the
    question's answer codes): on a two-code question, rejects X counts as holds the other code."""
    def norm(c):
        st, ans = c.get("stance"), c.get("answer")
        if st == "leans":
            st = "holds"
        if st == "rejects" and codes and len(codes) == 2 and ans in codes:
            st, ans = "holds", codes[1 - codes.index(ans)]
        return st, ans
    (sa, aa), (sb, ab) = norm(a), norm(b)
    if sa != sb:
        return False
    if sa in NEEDS_ANSWER:
        return aa == ab
    return True


def check_log(L, M, errs):
    lab = L.get("verifier", {}).get("label", "?")
    v = L.get("verifier", {})
    for k in ("label", "model", "family", "date", "arms"):
        if not v.get(k):
            errs.append(f"log-{lab}: verifier.{k} missing")
    if L.get("run") != M["run"]:
        errs.append(f"log-{lab}: run {L.get('run')} is not {M['run']}")
    arms = set(v.get("arms", []))
    if not arms <= ARMS:
        errs.append(f"log-{lab}: unknown arm in {sorted(arms)}")
    seen = {}
    for r in L.get("checked", []):
        cid, mode = r.get("claim"), r.get("mode")
        seen[(cid, mode)] = r
        if mode == "visible":
            if cid not in M["sample"]["visible"]:
                errs.append(f"log-{lab} {cid}: not in the visible sample (log it under outside_sample)")
            if r.get("verdict") not in VERDICTS:
                errs.append(f"log-{lab} {cid}: bad verdict {r.get('verdict')}")
            if r.get("verdict") == "corrected" and not r.get("changes"):
                errs.append(f"log-{lab} {cid}: corrected but no changes")
            if r.get("verdict") == "confirmed" and r.get("changes"):
                errs.append(f"log-{lab} {cid}: confirmed but has changes")
        elif mode == "blind":
            if cid not in M["sample"]["blind"]:
                errs.append(f"log-{lab} {cid}: not in the blind sample")
            if r.get("verdict") not in BLIND_VERDICTS:
                errs.append(f"log-{lab} {cid}: bad blind verdict {r.get('verdict')}")
            if r.get("verdict") == "coded" and not (r.get("coding") or {}).get("stance"):
                errs.append(f"log-{lab} {cid}: blind coding without a stance")
        else:
            errs.append(f"log-{lab} {cid}: bad mode {mode}")
        if r.get("verdict") != "cannot_check" and not r.get("pages_viewed"):
            errs.append(f"log-{lab} {cid}: pages_viewed missing")
        for ch in r.get("changes", []):
            if ch.get("type") not in TYPES:
                errs.append(f"log-{lab} {cid}: bad change type {ch.get('type')}")
            if ch.get("severity") not in SEVERITY:
                errs.append(f"log-{lab} {cid}: bad severity {ch.get('severity')}")
            if not ch.get("field"):
                errs.append(f"log-{lab} {cid}: change without a field")
    for mode in arms:
        for cid in M["sample"][mode]:
            if (cid, mode) not in seen:
                errs.append(f"log-{lab}: {mode} sample claim {cid} not logged")
    for r in L.get("outside_sample", []):
        for ch in r.get("changes", []):
            if ch.get("type") not in TYPES or ch.get("severity") not in SEVERITY:
                errs.append(f"log-{lab} {r.get('claim')} (outside sample): bad type or severity")
    for m in L.get("missing", []):
        if not (m.get("question") and m.get("text")):
            errs.append(f"log-{lab}: missing claim needs question and text")


RULINGS = {"upheld", "upheld in part", "rejected"}


def rulings(rdir):
    p = os.path.join(rdir, "visible-adjudication.json")
    return json.load(open(p)) if os.path.exists(p) else None


def reread_sample(M, confirmed):
    """A seeded tenth (at least 5) of the claims a verifier confirmed, for the reconcile session to reread."""
    ids = sorted(confirmed)
    return sorted(random.Random(M["sample"]["seed"] + "-reread").sample(ids, min(len(ids), max(5, round(0.1 * len(ids))))))


def adjudicated(V, rows, plants, M):
    """The verifier's corrections after the reconcile session's rulings."""
    chk = {c: r for c, r in rows.items() if c not in plants and r["verdict"] != "cannot_check"}
    corrected = {c for c, r in chk.items() if r.get("changes")}
    rule = {r["claim"]: r["ruling"] for r in V.get("rulings", [])}
    up = {c for c in corrected if rule.get(c, "").startswith("upheld")}
    out = {"corrected": len(corrected), "upheld": sum(rule.get(c) == "upheld" for c in corrected),
           "upheld_in_part": sum(rule.get(c) == "upheld in part" for c in corrected),
           "rejected": sum(rule.get(c) == "rejected" for c in corrected),
           "no_ruling": sorted(corrected - set(rule)),
           "claims_with_real_error": rate(len(up), len(chk))}
    rr = V.get("rereads", [])
    want = reread_sample(M, set(chk) - corrected)
    out["rereads"] = {"sample": want, "done": len(rr), "errors_missed": rate(sum(bool(r["error"]) for r in rr), len(rr)),
                      "not_done": sorted(set(want) - {r["claim"] for r in rr})}
    return out


def load(entry, run, key_path):
    rdir = os.path.join(ROOT, "verification", entry, run)
    M = json.load(open(os.path.join(rdir, "manifest.json")))
    logs = {}
    for fn in sorted(glob.glob(os.path.join(rdir, "log-*.json"))):
        L = json.load(open(fn))
        logs[L.get("verifier", {}).get("label", os.path.basename(fn)[4:-5])] = L
    kp = key_path or os.path.join(rdir, "key.json")
    K = json.load(open(kp)) if os.path.exists(kp) else None
    ap = os.path.join(rdir, "adjudication.json")
    A = json.load(open(ap)) if os.path.exists(ap) else []
    return rdir, M, logs, K, A


def score(entry, run, key_path, writer_family):
    rdir, M, logs, K, A = load(entry, run, key_path)
    errs = []
    if K is None:
        errs.append("no key: pass --key, or copy key.json into the run folder after unblinding")
    elif hashlib.sha256(canon(K).encode("utf-8")).hexdigest() != M["plants"]["key_sha256"]:
        errs.append("key does not match the manifest's key_sha256")
    for L in logs.values():
        check_log(L, M, errs)
    if errs:
        for e in errs:
            print("ERROR", e)
        return 1
    cpath = os.path.join(ROOT, "claims", entry + ".json")
    C = json.load(open(cpath))
    if (C["entry"].get("verification") or {}).get("run") == run:
        print("ERROR the corrections of this run are already applied; score.json compares with the original claims and is not rewritten")
        return 1
    V = rulings(rdir)
    if V:
        bad = [r["claim"] for r in V.get("rulings", []) if r.get("ruling") not in RULINGS]
        if bad:
            print("ERROR visible-adjudication.json: bad ruling on", ", ".join(bad))
            return 1
    if hashlib.sha256(open(cpath, "rb").read()).hexdigest() != M["claims_sha256"]:
        print("NOTICE claims file has changed since setup; blind codings are compared with the current file")
    orig = {c["id"]: c for c in C["claims"]}
    qcodes = question_codes()
    sc = lambda x, y, cid: same_coding(x, y, qcodes.get(orig[cid]["question"]))
    quoted = {cid for cid in M["sample"]["visible"] if orig.get(cid, {}).get("quote")}
    plants = {p["claim"]: p for p in K["plants"]}
    out = {"run": run, "entry": entry, "scored": datetime.date.today().isoformat(),
           "caveat": "Planted errors are mechanical (codes, pages, word order, roles); recall on them is an upper bound for real errors of the same kinds and says nothing about errors of sense in statements. All checks here are by AI models; no human check is part of the design.",
           "verifiers": {}, "blind": {}, "cross_model": None, "capture_recapture": None}

    natural = {}
    for lab, L in logs.items():
        v = L["verifier"]
        res = {"model": v["model"], "family": v["family"], "arms": v["arms"]}
        if "visible" in v["arms"]:
            rows = {r["claim"]: r for r in L["checked"] if r["mode"] == "visible"}
            caught = touched = restored = 0
            sense_rule = {x["claim"]: x["caught"] for x in (V or {}).get("planted_sense", [])} if (V or {}).get("verifier", "b") == lab else {}
            def is_caught(cid, p):
                if p["kind"] == "sense" and cid in sense_rule:
                    return bool(sense_rule[cid])
                return any(ch["field"] == p["field"] for ch in rows.get(cid, {}).get("changes", []))
            mech = {c: p for c, p in plants.items() if p["kind"] != "sense"}
            for cid, p in plants.items():
                r = rows.get(cid, {})
                chs = r.get("changes", [])
                if chs:
                    touched += 1
                hit = [ch for ch in chs if ch["field"] == p["field"]]
                caught += is_caught(cid, p)
                if hit and p["kind"] != "sense":
                    if any(canon(ch.get("to")) == canon(p["original"]) for ch in hit):
                        restored += 1
            res["planted"] = {"caught": rate(caught, len(plants)), "touched": rate(touched, len(plants)),
                              "restored": rate(restored, len(mech)),
                              "by_kind": {}}
            for p in plants.values():
                d = res["planted"]["by_kind"].setdefault(p["kind"], {"planted": 0, "caught": 0})
                d["planted"] += 1
                d["caught"] += bool(is_caught(p["claim"], p))
            strata = {}
            found = set()
            by_type = {}
            for name, ids in (("quoted", quoted), ("other", set(M["sample"]["visible"]) - quoted)):
                chk = [rows[c] for c in ids if c in rows and c not in plants and rows[c]["verdict"] != "cannot_check"]
                anyc = [r for r in chk if r.get("changes")]
                sense = [r for r in chk if any(ch["severity"] == "sense" for ch in r.get("changes", []))]
                strata[name] = {"any": rate(len(anyc), len(chk)), "sense": rate(len(sense), len(chk))}
                for r in anyc:
                    for ch in r["changes"]:
                        by_type[ch["type"]] = by_type.get(ch["type"], 0) + 1
                        found.add((r["claim"], ch["field"].split(".")[0]))
            pop = M["sample"]["population"]
            est = 0.0
            for name, n in (("quoted", pop["quoted"]), ("other", pop["other_citing"])):
                if strata[name]["any"]["rate"] is not None:
                    est += strata[name]["any"]["rate"] * n
            res["real"] = {"strata": strata, "by_type": by_type,
                           "claims_with_error_expected_in_file": round(est, 1),
                           "cannot_check": sum(1 for r in rows.values() if r["verdict"] == "cannot_check"),
                           "outside_sample": len(L.get("outside_sample", [])),
                           "missing_claims": len(L.get("missing", []))}
            rc = res["planted"]["caught"]["rate"]
            res["real"]["errors_found"] = len(found)
            res["real"]["errors_estimated_from_recall"] = round(len(found) / rc, 1) if rc else None
            if V and V.get("verifier", "b") == lab:
                res["adjudicated"] = adjudicated(V, rows, plants, M)
            else:
                res["reread_sample"] = reread_sample(M, {c for c, r in rows.items() if c not in plants and r["verdict"] == "confirmed"})
            natural[lab] = (found, {c for c, r in rows.items() if c not in plants and r["verdict"] != "cannot_check"})
        out["verifiers"][lab] = res

    # blind arm
    coded = {}
    for lab, L in logs.items():
        for r in L["checked"]:
            if r["mode"] == "blind" and r["verdict"] == "coded":
                coded.setdefault(r["claim"], {})[lab] = r["coding"]
    for lab, L in logs.items():
        if "blind" not in L["verifier"]["arms"]:
            continue
        mine = [(cid, cs[lab]) for cid, cs in coded.items() if lab in cs]
        agree = sum(sc(cd, orig[cid], cid) for cid, cd in mine)
        out["blind"][lab] = {"family": L["verifier"]["family"], "agree_with_original": rate(agree, len(mine)),
                             "disagreements": [cid for cid, cd in mine if not sc(cd, orig[cid], cid)],
                             "agree_by_two_code_rule": [cid for cid, cd in mine
                                                        if sc(cd, orig[cid], cid) and not same_coding(cd, orig[cid])]}
    same = [l for l, L in logs.items() if "blind" in L["verifier"]["arms"] and L["verifier"]["family"] == writer_family]
    other = [l for l, L in logs.items() if "blind" in L["verifier"]["arms"] and L["verifier"]["family"] != writer_family]
    if same and other:
        pats = {"all_agree": [], "same_family_agree_other_disagrees": [], "blind_same_family_alone": [],
                "original_alone": [], "all_differ": []}
        for cid, cs in coded.items():
            s = next((cs[l] for l in same if l in cs), None)
            o = next((cs[l] for l in other if l in cs), None)
            if s is None or o is None:
                continue
            so, oo, sx = sc(s, orig[cid], cid), sc(o, orig[cid], cid), sc(s, o, cid)
            key = ("all_agree" if so and oo else "same_family_agree_other_disagrees" if so else
                   "blind_same_family_alone" if oo else "original_alone" if sx else "all_differ")
            pats[key].append(cid)
        n = sum(len(v) for v in pats.values())
        adj = {a["claim"]: a for a in A}
        cand = pats["same_family_agree_other_disagrees"]
        done = [c for c in cand if c in adj]
        wrong = [c for c in done if adj[c].get("right") != "original"]
        out["cross_model"] = {
            "writer_family": writer_family, "same_family": same, "other_family": other, "claims": n,
            "patterns": {k: {"count": len(v), "claims": v} for k, v in pats.items()},
            "correlated_errors": {"candidates": len(cand), "adjudicated": len(done), "original_wrong": len(wrong),
                                  "rate_among_three_way_claims": rate(len(wrong), n) if done and len(done) == len(cand) else None,
                                  "note": "Candidates are claims where the writer and a blind Claude agree and another family disagrees. Each is adjudicated against the page; an original found wrong there is an error two Claude readings shared."}}

    labs = list(natural)
    if len(labs) >= 2:
        a, b = labs[:2]
        both = natural[a][1] & natural[b][1]
        fa = {e for e in natural[a][0] if e[0] in both}
        fb = {e for e in natural[b][0] if e[0] in both}
        m = len(fa & fb)
        n_hat = (len(fa) + 1) * (len(fb) + 1) / (m + 1) - 1
        out["capture_recapture"] = {"verifiers": [a, b], "claims_checked_by_both": len(both),
                                    "found": {a: len(fa), b: len(fb)}, "found_by_both": m,
                                    "chapman_estimate": round(n_hat, 1),
                                    "note": "Assumes the two verifiers find errors independently; two verifiers of one model family make it an underestimate."}

    with open(os.path.join(rdir, "score.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1); f.write("\n")
    for lab, r in out["verifiers"].items():
        line = f"{lab} ({r['model']}, {r['family']}, {'+'.join(r['arms'])})"
        if "planted" in r:
            pc = r["planted"]["caught"]
            line += f": planted caught {pc['k']}/{pc['n']}"
            sp = r["planted"]["by_kind"].get("sense")
            if sp:
                line += f" (of sense {sp['caught']}/{sp['planted']})"
            for s in ("quoted", "other"):
                x = r["real"]["strata"][s]["any"]
                line += f"; {s} with errors {x['k']}/{x['n']}"
        print(line)
        if "adjudicated" in r:
            x = r["adjudicated"]; e = x["claims_with_real_error"]; m = x["rereads"]["errors_missed"]
            print(f"  after rulings: {x['upheld']} upheld, {x['upheld_in_part']} in part, {x['rejected']} rejected; "
                  f"claims with a real error {e['k']}/{e['n']}; rereads of confirmed claims with a missed error {m['k']}/{m['n']}")
            if x["no_ruling"]:
                print("  NO RULING yet:", ", ".join(x["no_ruling"]))
            if x["rereads"]["not_done"]:
                print("  REREAD still to do:", ", ".join(x["rereads"]["not_done"]))
        elif "reread_sample" in r:
            print("  confirmed claims to reread:", ", ".join(r["reread_sample"]))
    for lab, r in out["blind"].items():
        x = r["agree_with_original"]
        print(f"blind {lab} ({r['family']}): agrees with original {x['k']}/{x['n']}")
    if out["cross_model"]:
        print("cross-model:", {k: v["count"] for k, v in out["cross_model"]["patterns"].items()})
    if out["capture_recapture"]:
        print("capture-recapture:", out["capture_recapture"]["chapman_estimate"])
    print(f"wrote {os.path.relpath(rdir, ROOT)}/score.json")
    return 0


def apply(entry, run, label, by):
    rdir, M, logs, K, A = load(entry, run, None)
    if K is None:
        sys.exit("copy the key into the run folder as key.json first (it is needed to skip planted errors)")
    L = logs[label]
    plants = {(p["claim"], p["field"]) for p in K["plants"]}
    planted_claims = {p["claim"] for p in K["plants"]}
    cpath = os.path.join(ROOT, "claims", entry + ".json")
    C = json.load(open(cpath))
    byid = {c["id"]: c for c in C["claims"]}
    applied, skipped, by_hand = 0, [], []
    V = rulings(rdir)
    rule = {r["claim"]: r["ruling"] for r in V.get("rulings", [])} if V and V.get("verifier", "b") == label else None
    if rule is None and L["verifier"]["family"] != "anthropic":
        sys.exit("write visible-adjudication.json first: this verifier's corrections are applied only as ruled")
    rows = [r for r in L["checked"] if r["mode"] == "visible"] + L.get("outside_sample", [])
    for r in rows:
        for ch in r.get("changes", []):
            cid = r["claim"]
            if (cid, ch["field"]) in plants:
                continue
            if cid in planted_claims:
                by_hand.append(f"{cid} {ch['field']}: change on a planted claim, check by hand")
                continue
            if rule is not None and rule.get(cid) != "upheld":
                (skipped if rule.get(cid) == "rejected" else by_hand).append(f"{cid} {ch['field']}: {rule.get(cid, 'no ruling')}")
                continue
            if "to" not in ch:
                by_hand.append(f"{cid} {ch['field']}: no 'to' value")
                continue
            try:
                cur = get_path(byid[cid], ch["field"])
            except (KeyError, IndexError, ValueError):
                cur = None
            if "from" in ch and canon(cur) != canon(ch["from"]):
                skipped.append(f"{cid} {ch['field']}: current value {cur!r} is not the logged 'from'")
                continue
            set_path(byid[cid], ch["field"], ch["to"])
            applied += 1
    for a in A:
        if a.get("right") != "original":
            by_hand.append(f"{a['claim']}: adjudicated against the original ({a.get('right')}); correct it by hand")
    for m in L.get("missing", []):
        by_hand.append(f"missing claim: {m['question']} / {m['text']}: {m.get('note', '')}")
    C["entry"]["verification"] = {"status": "checked", "by": L["verifier"]["model"], "date": L["verifier"]["date"],
                                  "run": run, "record": f"verification/{entry}/{run}/score.json", "applied_by": by}
    with open(cpath, "w") as f:
        json.dump(C, f, ensure_ascii=False, indent=1); f.write("\n")
    print(f"applied {applied} changes from log-{label} to claims/{entry}.json")
    for s in skipped:
        print("SKIPPED", s)
    for s in by_hand:
        print("BY HAND", s)
    print("Correct the entry's HTML to match by hand.")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("entry")
    ap.add_argument("run")
    ap.add_argument("--key")
    ap.add_argument("--writer-family", default="anthropic")
    ap.add_argument("--apply", metavar="LABEL")
    ap.add_argument("--by", default=None, help="session applying the corrections (with --apply)")
    a = ap.parse_args()
    if a.apply:
        sys.exit(apply(a.entry, a.run, a.apply, a.by))
    sys.exit(score(a.entry, a.run, a.key, a.writer_family))
