# Contributing

## Ways to help

- **Report an error.** Open an issue, or write through the museum's [contact page](https://bsmuseum.org/contact/). Give the entry, the claim and what is wrong with it. No GitHub skills needed.
- **Check an entry.** Take a published entry that has not been verified and check it against the page images, as one of the roles in the verification pass below.
- **Read a book.** Take the next region's books in a snapshot already started, and code what they say. The rest of this file explains how.
- **Fund compute time.** See [Supporting the project](https://history.bsmuseum.org/#support) on the site.

Volunteers work to the research plan as it stands. Proposals to change the plan are welcome as issues, but Bruce decides them (see "Who merges" below).

## How the work goes

The work goes by book, not by topic. A session takes one region's books in one snapshot and works through each from front to back, on one branch. The topic pages are written after all the snapshot's books have been read. Several sessions (Claude tabs now, volunteers later) can work at once, in different snapshots, without editing the same files. A separate merge pass folds their changes to the shared registries into `data/`, and a separate verification pass checks each entry against the page images.

## Before writing anything

Read [`docs/charter.md`](docs/charter.md) (scope, method, entry sections and entry conventions) and [`claims/README.md`](claims/README.md) (the claims format, the persistent questions and rule R1 for choosing texts). The worked examples are `claims/1775-body.json` and `claims/1775-gravity.json` with their entries in `entries/1775/`. `tools/cites.py` builds citations with each text's page-to-scan offsets.

Start every session from a fresh clone of `main`. Nothing from an earlier session's workspace is needed.

## Reading by book

(Bruce, 2026-12-31 for c. 1600, 2027-01-01 for every snapshot. It replaces "Claiming a topic", "Reading 1600 by book" and the limit of about 100 cells to a batch.) Reading by topic opens the same books once for every topic, and once more for the gaps.

**A topic is a file that claims are put in, and later a page. It is never a unit of reading.** No session claims a topic to read for, stops because a topic is finished, or asks whether to go on to the next one.

### Taking the next book

A session told to work on the project, to fill gaps, or to go on, does this. The claim is an open pull request, because a pull request shows on this repository whether its branch is here or in a fork.

1. The snapshots are taken in this order: 1600, 1675, 1700, 1750, 1775, 1575, 1625, 1650, 1725, 1825, 1875. Within a snapshot, the regions are taken in the order `python3 -I tools/core_gaps.py <snapshot> --books` lists them, with their books.
   **Two are reserved** (Bruce, 2027-01-02): **1700 for ChatGPT** and **1750 for Muse**, Meta's agent. Every other session, Claude tabs and Duet included, passes over them unless Bruce sends it there by name. ChatGPT and Muse take only their own snapshot, a region at a time, by the steps below (see also "Sessions that are not Claude").
2. List the open claims, drafts included: `gh api 'repos/BSMuseum/behrens-science-history/pulls?state=open&per_page=100' --jq '.[] | select(.head.ref | startswith("gaps/")) | [.number, .head.ref, .draft] | @tsv'`
3. Go down the snapshots and take the first of these that applies:
   - **A draft whose description says "Free to continue".** Carry on with it, on its own branch, from the page it gives. First change that line to "Being read" with the date and time.
   - **No open claim in the snapshot, and a region with open cells.** Claim the first such region (step 4).
   - **No open claim, all cells settled, and pages unwritten.** Write the next page (see "Writing the pages").
   - **Otherwise** go on to the next snapshot. A claim that does not say "Free to continue" is taken, and it holds the whole snapshot until Bruce merges or closes it, because its regions share the claims files.
4. Claim before reading anything: create the branch `gaps/<snapshot>-<region>` (`france`, `protestant-german`, `catholic-german`, `british-isles`, `iberia`, `italy`; add `-2` if the name has been used) from `main`, in this repository if you can push to it, otherwise in your fork. Commit nothing but an empty commit (`git commit --allow-empty -m "Claim <snapshot>-<region>"`), push it, and open a **draft** pull request to `main`. Then list the open claims again. If one with a lower number is in the same snapshot, close yours, delete its branch, and go back to step 2.
5. If every snapshot is taken, stop, and tell Bruce which pull requests are waiting for him.

A session asked for a particular book or region still checks step 2 first, and stops if it is taken. One that abandons a claim closes its pull request and says so in it.

### Reading a region's books

1. **One claim covers all the region's books in that snapshot,** including those that fill single topics, because a question is silent only when all of them are. They are read one after another, each to its end before the next is opened. There is no limit on the number of cells.
2. **Front to back.** How much of a book is read in full depends on the snapshot:
   - *Every page published* (1575, 1625, 1650, 1675, 1725, 1775, 1825, 1875). Put the likely pages for all the book's open questions into one list in page order, and go through that list once. Do not go through the book again for each theme.
   - *Some topics unwritten* (1600). The same, and the sections that `data/snapshots.json` lists for the region under the unwritten topics are read in full, in the order they stand in the book.
   - *No topic written* (1700, 1750). All that the book has on the snapshot's topics is read in full, from its first page on.
3. **Code each page for everything on it**: every open core question it answers and, for the unwritten topics, every position it takes, core or not, as an entry would code it. Put each claim in the file of the topic it fits. If a page on one topic answers a question of another, code it then, not when that topic comes up.
4. **Commit and push after each stretch of the book**, a chapter or about 50 pages, and go straight on.
5. **The pull request's description keeps the place**, in its first lines: each book, the pages read, the next page, and "Being read" or "Free to continue".
6. **Stopping.** Go on to the end of the book. If a session has to stop sooner, because it is running out of room or Bruce wants a fresh tab, any page will do. It pushes, brings the place up to date and writes "Free to continue", and the next session carries on in the same pull request. Nothing waits for a merge.
7. **Reporting.** Report at the end of each book, or wherever Bruce has asked for shorter steps, and say which pages have been read and which come next. Do not report or plan by topic.
8. **Silence is settled last,** when the region's last book is finished, for all the questions still open together.
9. When the region's cells are settled, mark the pull request ready and add nothing more to it except corrections. A session told to go on then goes back to "Taking the next book", from a fresh clone of `main`. Never branch from unmerged work or copy its claims into another branch: if Bruce asks for changes, both would have to be redone.

How a cell is settled is under "The core questions".

### Sessions that are not Claude

The rules are the same for every model. These points cover what differs.

- **Say who read.** `made.by` in the predictions, `encoded.by`, `built_with`, `quote_check.by` and `rests_on.by` name the model and the app as the app shows them (for example "GPT-6.1 Sol, ChatGPT Work"). The checker for an entry must come from another family, so this has to be right.
- **GitHub.** Where `git push` or `gh` does not work, the app's GitHub connector or GitHub's REST API does the same: create the branch, commit files, open the draft pull request, change its description. Send several files as one commit where the tool allows it. Write to your own branch only, never to `main`.
- **Claiming without an empty commit.** If the tool cannot make one, commit the predictions file first and open the draft with it. Nothing but the files "Predictions before reading" allows may be opened before that.
- **The checks.** Run `tools/check_claims.py` and `tools/build_site.py` in your own workspace on a copy of the branch. If you cannot, GitHub runs both on the pull request; read the result there and mend what it reports.
- **Ready for review.** If you cannot take the pull request out of draft, write "READY FOR REVIEW" as the first line of its description, and Bruce does it.
- **The page has to be seen.** Each claim is coded from the page image, looked at as an image. If the images cannot be opened, stop and say so. Do not fill the gap from the machine-read text, from another edition, or from what you know of the author. `read_from` is `image` only for a page you looked at.
- **First stretch on trial.** A model new to this work reads the first 50 pages or so of its first book, pushes, writes "WAITING FOR CHECK" and the next page in the first lines of the description, and stops. A Claude session checks those claims against the page images and writes the corrections in the pull request. Bruce then says whether to go on.

### Topics without a page

In a snapshot with topics unwritten, the claims go to `claims/<snapshot>-<topic>.json` all the same. The first region to need the file creates it, with its entry block and `"published": null`, and lists under `texts` only the books read so far. Each later region adds its books, their placement and their claims, with the next free numbers. Until the page is written, `part` is provisional: `open`, unless the claim plainly belongs elsewhere. The checker warns that such a file has no entry page; that warning is expected.

### Writing the pages

Only when all the snapshot's regions have been read and merged. This is the one step that goes by topic, and it opens no book to read through.

1. Take the first topic in the snapshot's `topics` list in `data/snapshots.json` that has no file `entries/<snapshot>/<topic>.html` on `main` and no open pull request from `entry/<snapshot>-<topic>`. Claim that branch as in step 4 above, with a draft pull request `Claim <snapshot>-<topic>`; the lower number wins a tie. Pages can be written side by side.
2. Write the page from the claims file. Set each claim's `part`, reread on the image every page that is quoted, put to the other books any question the comparison turns on that they were not asked, complete `rests_on`, and write the page and its proposals. Make no new predictions.
3. The snapshot is finished when its cells are settled and its pages are published.

## Predictions before reading

These are made for a region's books in a snapshot that still has topics unwritten. Right after the claim, and before opening any page, scan or OCR of the books' parts on those topics, the session writes down what it expects the books to say, commits `predictions/<snapshot>-books-<region>.json` by itself as the branch's second commit, and pushes it. One file covers all the region's books, and a session that carries on with them makes no new one. The point is to measure what the reading adds to what a well-read person (or model) already expects: where predictions come out right, the reading mostly adds citations and specifics; where they come out wrong, it adds knowledge. It should take a few minutes, not a reading of its own.

- Allowed before predicting: this file, the charter, `claims/README.md`, the files in `data/` (the questions, the texts and their sections in `snapshots.json`), and the claims files and entries of topics already written. Record in `read_before` what was consulted. Not allowed: the unread books in any form, and secondary sources looked up for the purpose.
- Predict, for each book (by its siglum), its position on the existing questions it is likely to raise, including `not_taken_up` where it is expected to be silent. Aim for about 100 predictions, spread over the unwritten topics. Give each a probability `p` (0.5 to 0.99) that it will be borne out, and a short reason.
- Expectations that have no question id yet (the common ground, the main disputes, new questions that will be needed) go in `expected` as sentences, each with a `p`.
- The file is never changed after that commit. If it was made wrongly (for example after reading), say so in the pull request description rather than editing it.

```json
{
  "entry": "1700-books-france",
  "against": "1700",
  "made": { "date": "2027-01-02", "by": "Claude Opus 5.6" },
  "read_before": ["data/questions.json", "data/snapshots.json", "claims/1675-air.json"],
  "predictions": [
    { "question": "air-weight", "text": "Po", "stance": "holds", "answer": "yes", "p": 0.95, "why": "writes after Pascal and the Torricellian experiment" },
    { "question": "air-spring", "text": "Po", "stance": "not_taken_up", "p": 0.2, "why": "the spring had been in the textbooks for a generation" }
  ],
  "expected": [
    { "text": "He sets out Descartes's system beside Aristotle's and does not choose", "p": 0.5 }
  ]
}
```

`stance` is one of holds, rejects, reports, undecided, declines, not_taken_up; `answer` is an existing code, required for holds and rejects. `"against"` makes the scorer read all the snapshot's claims files. When the region's books are finished, run `python3 -I tools/score_predictions.py <snapshot>-books-<region>` and put its summary in the pull request description, with the `expected` items marked right or wrong by hand.

## The files a branch writes

A branch for books (`gaps/<snapshot>-<region>`) writes its claims files, its predictions file if it has one, `proposals/gaps-<snapshot>-<region>.json`, and the corrections to published entries that its claims call for. A branch for a page (`entry/<snapshot>-<topic>`, for example `entry/1700-air`) writes only these files:

| File | What |
|---|---|
| `claims/<snapshot>-<topic>.json` | the claims file, begun when the books were read |
| `entries/<snapshot>/<topic>.html` | the entry, one `<article class="view" id="v-<topic>">` block, in the year page's markup |
| `proposals/<snapshot>-<topic>.json` | every change the entry needs in the shared files (below) |
| `tools/cites-<name>.py` | only if the branch needs citation helpers for a text `cites.py` lacks |

Neither edits `data/`, `site/pages.json`, `entries/<snapshot>/home.html`, `tools/cites.py`, the README or the charter. Those are shared, and every parallel branch would conflict on them.

Before marking the pull request ready for review:

```
python3 -I tools/check_claims.py --urls   # 0 errors; reads proposals/ as if folded in
python3 -I tools/build_site.py            # 0 problems; open _site/c-<snapshot>/#<topic> and look at it
```

The builder shows an entry not yet listed in `site/pages.json` after the listed ones, titled from its `<h1>`, so the entry can be seen in the built page before it is merged. GitHub runs both checks on the pull request and will not show it green with errors.

The pull request description says what was read, the predictions score if there is one, and the `rests_on` counts (links, and links to other topics), then lists for Bruce's decision only these, or says there are none: any departure from the plan (a text that is not among the snapshot's chosen texts, a cell filled that the plan leaves blank, or a substitute text under R1 clause 11 or 13); any change the entry would need in the plan files (listed under "Who merges"); and anything the merge pass must do by hand. Reading and coding calls (whether a passage holds or leans, which answer code fits, which passage counts) go under the heading "Notes for the verification pass" and are not for approval. New questions and answer codes go in the proposals file, as above. The merge pass leaves `predictions/` in place.

## Dependencies

Every entry codes, for each claim, the positions of the same text that the text itself uses as grounds for it (`rests_on`, defined in `claims/README.md`), in this topic or any topic already written, and sets the entry block's `rests_on` marker. Where the supporting position belongs to a topic not yet written, give its question and answer code; the tab that writes that topic later replaces them with the claim id, in the earlier file as well as its own (the one exception to "writes only these files", and only for `rests_on`).

Code the links as a step of its own, after the claims file is otherwise complete and before the entry prose is finished:

1. Run `python3 -I tools/rests_on_candidates.py <snapshot>-<topic>`. It lists, text by text, the entry's own positions and the same text's positions in every other topic of the snapshot, and any placeholders (question and answer) that a claim now records.
2. Go through the entry's cited pages with that list beside you. Code a link only where the text itself joins the two positions ("ergo", "since", "as was shown", a proof that argues from one to the other), not where a modern reader would join them. Analogies and comparisons are `reasons`, not links.
3. Replace any placeholder the tool lists for this entry's text with the claim id.

The checker treats thin coding as an error (since 2026-12-13): fewer than one link per ten position claims (holds, rejects, leans, undecided), or, in a snapshot of five or more topics, no link to or from any other topic. If a topic really has that few joins, say why in the marker (`"rests_on": {"date": ..., "by": ..., "thin": "<why>"}`), which turns the error into a notice, and list it in the pull request description for Bruce's decision.

The pull request description gives the counts: links coded, and how many go to other topics.

**Topics written in parallel.** A session cannot link to a topic being written at the same time, or to one whose pull request is still open, because those claims are not on `main`. After a batch of parallel entries is merged, each entry of the batch gets a dependency pass: a session checks out `main` with the whole batch in it, runs the tool for the entry, reads the entry's cited pages again for joins to the other topics of the batch (both ways), and opens a pull request `Dependencies <snapshot>-<topic>` that changes only `rests_on` items, the marker, and cites where a join's page was not cited. The merge pass lists the entries of a batch that need one.

## The core questions

`data/core_questions.json` lists the questions put to every region's books in every snapshot (rules in `claims/README.md`, "Core questions").

The books are taken and read as "Reading by book" says. Every core question is put to them, whether or not a book gives it a heading and whether or not a topic of the snapshot covers it. Use the wording already in `data/questions.json` and do not propose a near copy.

**Settling the cells.**

1. List the region's open cells, unasked and unproved together, with `python3 -I tools/core_gaps.py <snapshot> --region <region> --asked`. Keep the whole list beside you in every book. The tool groups it by theme, but that is not an order to work in.
2. Read the contents and index of each book against the whole list. Read every cited page on the image.
3. Find the likely pages with `tools/book_search.py`, and put them in page order before reading.
   - `python3 -I tools/book_search.py FOLDER update --year <snapshot> --book <text id>` fetches the text of the region's books (`--book` once for each), and `python3 -I tools/book_search.py FOLDER pages <question ids> --book <text id>` lists the ten likeliest pages for each question. FOLDER is any folder outside the repository. The tool holds only books scanned at Munich or the Internet Archive; read the others from their own library's scans. The question ids are `python3 -I tools/core_gaps.py <snapshot> --region <region> --asked | cut -s -d'|' -f2`.
   - The search words are in `data/search_words.txt`. When tested on 2,785 answers already in the claims files, the list had a page the claim cites, or the one next to it, among its first ten for nine in ten. It is weaker where a book speaks only in passing. So a list with nothing useful is not silence: search on with other words (`find`), and put better words in `data/search_words.txt` (`pages ... --words data/search_words.txt` uses them at once).
4. Add each answer as a claim to the claims file of the topic it fits, with the next free number. Code what the page says before looking at how other snapshots coded the same question. If no existing code fits, propose one (and check back). When a book is finished, read the claims of the snapshot's other regions on the questions it answered, and settle on the page any place where the same teaching has been given different codes. The regions are now coded in different sessions, and this step keeps them alike.
5. For a silent region write one `not_taken_up` claim with `"searched": "book"` and the note. If an older `not_taken_up` claim on the question exists, add the field and the note to it instead.
6. If the search shows an existing claim to be wrong, above all a false "not taken up", correct it with a dated `note`.
7. Code `rests_on` for the new claims, both ways.
8. In the entry's prose correct only what the new claims make false, and fill any cell of its tables that they answer. Do not rewrite it.
9. The pull request description gives the region's cells before and after (answered, silent, unproved, unasked), the older claims corrected, the codes changed by the comparison with the other regions, and any `from` date a book contradicts.

**While other claims are open.** Two pull requests can each pass the checks and still break `main` together.

- *The same new code proposed twice.* The checker refuses it once both are merged. Before proposing a question or code, and again before marking the pull request ready, read the proposals file of every open pull request (`git fetch origin pull/<n>/head`, then `git show FETCH_HEAD:proposals/<file>`). If one of them already proposes what the claim needs, do not propose it again: leave that cell open, and put the question, the code, the page and the other pull request's number in the `notes` of your proposals file. The cell stays on the list of open cells. If two have proposed the same thing already, the pull request with the higher number takes its copy out.
- *An error found in another snapshot's claims.* If that snapshot has an open claim, do not edit its files. Put the claim, the page and what is wrong in the pull request description and in the `notes`.

**The same book in two snapshots.** Where a printing of one book serves in two snapshots, code the second without looking at the first, then compare the two and settle every difference on the page. It is the cheapest test there is of the coding. On 2026-12-30 it found the false "not taken up" claims in 1675 and 1725.

## Checking back after a new question or code

A new question or answer code can be a better home for claims already on `main`, in any snapshot. If nobody looks, the same teaching is coded one way in early entries and another way in later ones, and an idea seems to appear or vanish when only the coding changed. (Bruce, 2026-12-30; prompted by the 1675 and 1725 claims that rivers do not swell the sea, left under `sea-diminishing` after `sea-not-overflowing` was added.)

1. An entry that proposes a new code reads the statements of every claim on that question. An entry that proposes a new question reads the statements of every claim on its parent question and on the existing questions nearest to it.
2. It lists the claims that may now belong under the new question or code in its proposals file, as `check_back`, and does not change them: `[ { "claim": "...", "to": "<question>" or "<question>: <code>", "why": "..." } ]`. If there are none, it gives an empty list.
3. The merge pass rereads the cited page of each claim listed and recodes it if the page bears it out, with a `note` giving the date and the old coding. It then follows the claim's `rests_on` links in both directions.

A claim is moved because of what its page says, never because of how a count or a comparison between snapshots would come out.

## The proposals file

```json
{
  "questions":   [ { "id": "...", "theme": "...", "status": "...", "wording": "...", "answers": [ ... ], "drawn_from": [ ... ] } ],
  "answers":     { "<existing question id>": [ { "code": "...", "label": "..." } ] },
  "drawn_from":  { "<existing question id>": [ "<snapshot>-<topic>:<part>" ] },
  "texts":       [ { "id": "...", ... } ],
  "texts_notes": "page-to-scan offsets and other notes for existing texts in texts.json",
  "snapshot":    "the status line and topic_texts / boundary_notes changes for snapshots.json",
  "home":        "the change to the snapshot's home view: the topic row and the status line",
  "page_title":  "the entry's browser-tab title, e.g. 'Air and Its Spring c. 1675'",
  "cites":       "helpers to move into tools/cites.py, if any",
  "check_back":  "earlier claims that may belong under a new question or code (see 'Checking back')",
  "notes":       "anything else"
}
```

Only `questions`, `answers`, `drawn_from` and `texts` are folded by script; the rest is applied by hand in the merge pass. New question ids and answer codes follow the rules in `claims/README.md`: worded to be askable of any period, never renamed or reused.

## The merge pass

About once a week, or after a batch of entries:

1. Merge the entry pull requests into a branch `merge/<date>`, resolving any clash of new question ids or answer codes between them (two branches may propose the same question under different ids; keep one and recode the other entry's claims).
2. `python3 -I tools/fold_proposals.py` folds the registry changes into `data/` and deletes the proposals files; it prints the parts to apply by hand.
3. Check back: reread and, where the page bears it out, recode the claims listed in each `check_back` (see "Checking back after a new question or code").
4. Apply those: `data/snapshots.json`, the topic's row and the status line in `entries/<snapshot>/home.html`, the entry's place and title in `site/pages.json`, new helpers into `tools/cites.py`, and the status lines in `claims/README.md` and `docs/charter.md`.
5. Run the checker and the builder and open a pull request. Bruce merges it; the site updates on its own. Settle each "look alike" warning on persons' names: give the person one name in the claims files and add the other form to `variants` in `data/person_names.json`, or list the pair under `distinct`.
6. In the merge pull request's description, list the entries of the batch that were written while another topic of the same snapshot was open (their pull requests overlapped in time). Each needs a dependency pass (see "Dependencies").

## The verification pass

The pass corrects an entry, and it also measures how often the readings are wrong. Every check is logged, the ones that confirm a claim as well as the ones that correct it, so the counts become rates. There is no human check of the readings; Bruce decides the judgment calls the page does not settle. Every arm is an AI model, so the design measures what AI checking can measure. Planted errors give a verifier's recall against known errors. A blind arm removes anchoring on the writer's answer. A blind arm by another model family shows where two Claude readings share an error. A second visible verifier gives a capture-recapture estimate of the errors nobody found.

The pilot for this format is the check of 22 unquoted claims in `docs/tests/1675-water-openrouter.md` (2026-11-23): 12 confirmed, 10 corrected or set to not_taken_up. Its first pass was a free OpenRouter model's transcription, not Claude's own reading. Its types map onto the ones below: mistranslation to `translation`, wrong page to `citation`, omission to `persons` or `omission`, and unsupported to `statement`, `stance`, `answer`, `confidence`, `reasons` or `persons`, by the field changed.

**Who checks (Bruce, 2026-12-23).** The regular checker is a model of another family than the writer's: ChatGPT for entries Claude wrote, Claude for entries ChatGPT wrote. A model never checks an entry of its own family alone. The basis is run 1775-gravity 2026-12-23-97d2: GPT-6 caught 5 of 5 planted errors, 6 of its 8 corrections to other claims stood when read against the page, and 2 were wrong. So its corrections are not applied unread, and because an error it wrongly confirms would never come up for review, some of the claims it confirms are reread.

### Roles

| Session | Does | Never |
|---|---|---|
| setup | draws the sample, plants errors, writes the work copy, holds the key | verifies this run |
| verifier `b` (the regular checker) | another model family than the writer's: codes the blind claims first (log `x`), then checks every claim that cites a page (log `b`) | sees the key, the claims file on `main`, the entry, the predictions, this repository, or another verifier's log |
| verifier `x` | the blind arm by another model family. It may be the same chat as `b`, if the blind log is finished and saved before the visible claims are shown | is shown the writer's coding or the original claim before its log is final |
| verifier `a` (optional) | a model of the writer's family: checks and codes as `b` does. Needed only to measure errors two readings of one family share | as for `b` |
| reconcile | unblinds, scores, rules on every correction against the page, rereads some confirmed claims, applies what stands | verified this run |

The session that wrote the entry takes none of these roles. The setup and reconcile sessions may be the same session.

### Setup

1. Claim the run with a draft pull request: check that there is no open pull request from `verify/<entry>`, then create that branch from `main`.
2. Read the pages of about ten claims and write, for each, a statement that is wrong in sense but reads plausibly: a hedge dropped or added, a view the author reports given as his own, something put off given as refuted, a cause or a person exchanged. Put them in a file outside the repository, with a note of what the page has. Then run `python3 -I tools/verify_setup.py <entry> --by "<model, session>" --sense-file /tmp/sense.json --key-out /tmp/key.json`. Every claim that cites a page is checked visibly. A fifth of those without a quotation (at least 12) are coded blind first. The script plants 5 of the errors of sense, drawn at random, and mechanical errors (codes, pages, word order, roles) in 7% of the claims (at least 3); none goes into a blind claim. It writes `manifest.json`, `work.json` and `blind.json` in `verification/<entry>/<run>/`. (`--sampled` gives the older design, a sample of the claims.)
3. Commit those three files only, push, and open a **draft** pull request `Verify <entry>`. That pull request is the claim.
4. Put the key on its own branch, never on `verify/<entry>`: `git switch --orphan keys/<entry>-<run>`, copy the key in as `key.json`, commit, push. The manifest holds the key's SHA-256, so the key cannot be changed afterwards without the scorer noticing.
5. For a checker working in its own app, `python3 -I tools/verify_packet.py <entry> <run> --out <folder>` builds what it is given: the cited page images as one PDF per text, the two claims files and the two prompts. Bruce runs the checker and brings back `log-x.json` and `log-b.json`, which are committed as received.

### Verifiers

A checker working in its own app gets only the packet, with web search and memory off. A checker with the repository works on a branch `verify/<entry>-<label>` from `verify/<entry>`, from `work.json` and the page images alone. Do not open `claims/<entry>.json`, the entry's HTML, its predictions, any `keys/` branch, the scorer's output, or the git history and diffs of the claims file. Blinding depends on this rule. The design cannot enforce it, so say in the log if it was broken.

- **Visible arm** (every claim in the manifest's `visible` list). Open each cited page image and check the claim against it: the statement, the stance and the answer code, the confidence (with `printed` read from the image), the quotation and its translation, the printed page against the running head, the persons and the reasons. Use verdict `confirmed` if nothing is wrong, `corrected` with one item in `changes` per wrong field, or `cannot_check` (with a note) if the image cannot be read. Claims in `work.json` may contain errors placed on purpose, so take nothing in it on trust.
- **Blind arm** (every claim in `blind`, from `blind.json`), done and saved before the visible arm. These claims are cut down to their question, text and cited pages. Read the pages and code what the text says on the question: `stance`, `answer` (a code from `data/questions.json`, following the question's `coding` note where it has one), `confidence_level` and a one-sentence `statement`.
- Errors found outside the sample go in `outside_sample`. A position the entry should have recorded and did not goes in `missing`. Neither enters the rates.
- Commit `verification/<entry>/<run>/log-<label>.json` and nothing else. Push the branch and say so in a comment on the `Verify <entry>` pull request. Do not open a pull request of your own.

For verifier `x`, each request gives the model the question's wording, its answer codes with their labels, its `coding` note if it has one, the stance definitions from `claims/README.md`, and the page images, and asks for the four fields above as JSON. Its model name, provider, the prompt and the reply go in the log.

```json
{
  "run": "2026-12-01-3fa2",
  "entry": "1675-motion",
  "verifier": { "label": "a", "model": "Claude Opus 5.5", "family": "anthropic", "session": "tab, 2026-12-01 evening",
                "date": "2026-12-01", "arms": ["visible", "blind"] },
  "checked": [
    { "claim": "1675-motion-001", "mode": "visible", "verdict": "confirmed", "pages_viewed": ["R 62", "R 64"] },
    { "claim": "1675-motion-004", "mode": "visible", "verdict": "corrected", "pages_viewed": ["G 261"],
      "changes": [ { "field": "confidence.level", "from": "certain", "to": "asserted", "type": "confidence",
                     "severity": "sense", "note": "the printed words praise the definition's clarity; no modal" } ] },
    { "claim": "1675-motion-031", "mode": "blind", "verdict": "coded", "pages_viewed": ["S 210"],
      "coding": { "stance": "holds", "answer": "impetus", "confidence_level": "asserted", "statement": "..." } }
  ],
  "outside_sample": [ { "claim": "1675-motion-052", "changes": [ { "field": "cites.0.page", "from": "88", "to": "89",
                        "type": "citation", "severity": "reference" } ] } ],
  "missing": [ { "question": "fall-cause", "text": "L", "note": "Le Grand IV a. 20 gives a cause of heaviness" } ]
}
```

`field` is a path into the claim (`answer`, `confidence.level`, `quote.orig`, `cites.1.page`, `persons.0.role`). `from` and `to` are the old and new values, so the correction can be applied by script. `type` is one of quote-transcription, translation, statement, stance, answer, question, confidence, citation, persons, reasons, rests-on, part, omission, other. `severity` is `form` (no change of sense: spelling, accents, punctuation), `reference` (page, section or link) or `sense` (what the text is said to hold, how firmly, or why).

### Reconcile

1. When every verifier has pushed, merge their branches into `verify/<entry>` locally. Then fetch `keys/<entry>-<run>` and copy `key.json` into the run folder. This step is the unblinding.
2. `python3 -I tools/score_verification.py <entry> <run>` checks the logs and the key, and writes `score.json`. It reports:
   - planted errors caught, per verifier;
   - real errors per checked claim, in two strata: quotations (a census) and other claims (a sample);
   - the blind codings against the originals;
   - the three-way cross-model pattern;
   - with two visible verifiers, the capture-recapture estimate.
3. Adjudicate against the page every blind coding that disagrees with the original. That includes every claim where the original and the blind Claude agree and the other family disagrees, since those are the candidates for an error the two Claude readings share. Record each one in `verification/<entry>/<run>/adjudication.json` as `{ "claim", "right": "original" | "<label>" | "none", "by", "note" }` and run the scorer again. The adjudicator is an AI too, and the record says so. The scorer already counts "rejects X" and "holds" the other code as the same position on a two-code question, so those are not disagreements. Where a disagreement is one of convention (the readings agree on the page but code the question differently), propose a `coding` note for the question in the pull request description; adding it changes `data/questions.json` and is Bruce's decision.
   Then rule on every correction the checker made to a visible claim, reading the page: `upheld`, `upheld in part` or `rejected`. Reread the confirmed claims the scorer lists (a seeded tenth, at least 5). Say for each planted error of sense whether the checker recognised it. Record these in `visible-adjudication.json` as `{ "by", "verifier": "b", "rulings": [{ "claim", "ruling", "note" }], "rereads": [{ "claim", "error": true | false, "note" }], "planted_sense": [{ "claim", "caught": true | false }] }`, each note giving the printed words that decide it, and run the scorer again before anything is applied. If a reread finds an error, reread all the confirmed claims of that text.
   The reconcile session is usually of the writer's family, so it does not settle doubtful cases in the writer's favour. Where the page does not decide, put the case to Bruce in the pull request (or first to a third model family) and leave the claim as it is until he answers.
4. `python3 -I tools/score_verification.py <entry> <run> --apply b --by "<model, session>"` applies the upheld corrections of verifier `b` to `claims/<entry>.json`, skipping the planted ones, and sets the `verification` block. It lists what has to be done by hand: adjudicated corrections, those upheld in part, corrections on planted claims, missing claims, and changes it could not apply. Correct the entry's HTML to match.
5. Run the checker and the builder. Put the scorer's summary in the pull request description and mark it ready for review. Bruce merges. The run folder stays in the repository as the record. Its `work.json` contains the planted errors and must never be copied into `claims/`; the checker refuses a claims file marked as a work copy.

## Who merges

`main` accepts changes only through pull requests, and only Bruce merges them. Sessions open pull requests; they never merge one, their own or anyone else's, and never add or remove labels.

A pull request that changes the research plan fails the **plan-files** check until Bruce reviews it and adds the label `approved-plan-change`. The plan is the charter's scope, method and steps for a new phase, the rules and format in `claims/README.md` (questions, claims, core questions, dependencies, rule R1, decisions), the list in `data/core_questions.json`, the existing questions and answer codes in `data/questions.json`, the grid, regions and chosen texts in `data/snapshots.json`, this file, the checker, the fold script and everything under `.github/`. The full list is in `.github/scripts/plan_files.py`. An entry, verification or merge pull request should not touch any of it; if one needs to, it says so in its description and leaves the decision to Bruce.

## Rules that hold everywhere

- Anything in quotation marks has been read from the page image, never from OCR.
- Every claim cites edition, section and printed page, with a scan link.
- The period's ideas in the period's terms. Modern concepts only as brief glosses in the entry's "terms for modern readers".
- A change to rule R1 or to the claims format is a numbered decision recorded in `claims/README.md`, made by Bruce, not by an entry branch.
