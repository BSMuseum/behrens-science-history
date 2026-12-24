# c. 1825: reading the substitute texts

**Finished 2026-12-24.** All eight topics are read (#192, #193, #195-#199, #201), and the merge pass described at the end is done. Kept as the record of how it was done; there is nothing left here to take.

Work list for finishing c. 1825, written 2026-12-24. The substitute texts were accepted with #190 (Bruce, 2026-12-23); the reasons are in `1825-candidates.md` and the assignments in `data/snapshots.json`, `topic_texts`. A tab told to work on 1825 takes the next topic here.

## The topics, in order

Claim ids stay as they are, so "says" counts the claims kept and "silent" the ones to replace.

| # | Topic (branch) | Questions | Text to read | Column now held by |
|---|---|---|---|---|
| 1 | `elements` | 22 | Thenard (`thenard-chimie-1821`) | Despretz: says 4, silent 18 |
| | | | Henry (`henry-chemistry-1826`) | Playfair: says 5, silent 17 |
| 2 | `earth` | 19 | Thenard | Despretz: says 7, silent 12 |
| | | | Mayer (`mayer-naturlehre-1827`) | Fischer: says 12, silent 7 |
| | | | Henry | Playfair: says 4, silent 15 |
| 3 | `electricity` | 18 | Henry | Playfair: says 2, silent 16 |
| 4 | `light` | 18 | Ferguson, ed. Brewster (`ferguson-brewster-1823`) | Playfair: says 3, silent 15 |
| 5 | `magnet` | 17 | Ferguson, ed. Brewster | Playfair: says 4, silent 14 |
| 6 | `world` | 29 | Francoeur (`francoeur-uranographie-1821`) | Despretz: says 4, silent 25 |
| | | | Mayer's companion (`mayer-physische-astronomie-1805`) | Fischer: says 7, silent 22 |
| 7 | `globe` | 18 | d'Aubuisson (`aubuisson-geognosie-1819`) | Despretz: says 2, silent 16 |
| | | | Mayer's companion | Fischer: says 4, silent 14 |
| | | | Bakewell (`bakewell-geology-1815`), beside Playfair | Playfair: says 7, silent 11 |
| 8 | `meteors` | 27 | Mayer's companion | Fischer: says 16, silent 12 |

Fischer stays the Protestant German text everywhere else, and keeps the elements.

## Taking a topic

1. Go down the table. Take the first topic with no open or merged pull request from a branch `widen/1825-<topic>` (`gh api 'repos/BSMuseum/behrens-science-history/pulls?state=all&per_page=100' --jq '.[]|[.number,.state,.head.ref]|@tsv'`). One closed without merging was abandoned, so its topic is free.
2. Claim it as `CONTRIBUTING.md`, "Claiming a topic", says: an empty commit on `widen/1825-<topic>`, pushed, and a draft pull request, before reading anything. The lower number wins a tie.
3. One topic to a pull request, one topic at a time. Stop after it and report.

No predictions file is needed, since the entries exist already.

## Doing it

1. **Open the scan** given in `data/texts.json` and check the page offset on the images. The offsets there are unchecked. If Francoeur 1821 cannot be read, use the 1837 edition and say so.
2. **Read** the text's section on the topic and answer every question of the entry that the column's regional text must answer. Add a question only if the text raises one the entry lacks.
3. **Claims file.** Add the new text to `texts` under its siglum. Give its claims new ids at the end of the file.
   - Mark the text it replaces `"role": "supplementary"`. Keep that text's claims that say something, under their ids, because other claims link to them.
   - Delete its `not_taken_up` and `not_found` claims, after checking that no `rests_on` points to them.
   - Globe, Britain: Playfair stays a regional text for the figure of the earth, the tides and the springs. Bakewell answers the rest. If the checker cannot take two texts in one column, put it to Bruce in the pull request; do not change the checker.
   - Ferguson: say in each statement whether Ferguson or Brewster is speaking.
4. **Links.** Code `rests_on` within the topic and to the same text's claims in topics already done here (`tools/rests_on_candidates.py`).
5. **Entry page.** Rewrite the column in the table, the sources list, and any common-ground item or dispute the new text changes. Common ground must hold for the new text too.
6. **Proposals file** `proposals/1825-<topic>.json`: new codes and questions, checked offsets, the home-view row, and the topic's status line.
7. **Check:** `python3 -I tools/check_claims.py` and `python3 -I tools/build_site.py`, both clean. Then mark the pull request ready. Only Bruce merges.

Quotations are read from the page image, never the OCR.

## After the eighth

A merge pass folds the proposals, updates `entries/1825/home.html` (its paragraphs still say the texts are to be chosen) and `data/snapshots.json`, and codes the links between these topics.
