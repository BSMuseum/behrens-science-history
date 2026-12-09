# Reception: which chosen texts English-language scholarship has not seen

Proposed 2026-12-08. A question Bruce put to the project: which continental works, much used in their own time, were never translated into English or seriously discussed in it? Rule R1 already picks the most-reprinted course in each region, so the registry holds the "much used" half. The `reception` block in `data/texts.json` adds the other half for every text.

## What is recorded

- `english_translation`: whether the work exists in English (full, partial, excerpts, none_found, or english_text when the registered edition is itself English), with translator, year, scope and a catalogue reference. `none_found` is a lower bound: the check named in the note was a web search of catalogue records, not the ESTC, WorldCat or the NUC.
- `english_attention`: OpenAlex counts of works matching the author's name AND the work's title, in English (`en`) and in any language (`all`). Where an English translation exists, its title is counted separately.

Refresh the counts with `python3 -I tools/reception_counts.py --write`; without `--write` it prints the table below from the stored counts.

## First results (2026-12-08)

| Text | Snapshot | Lang. | English translation | English works | English share |
|---|---|---|---|---:|---:|
| Sigaud, Traité de l'électricité | 1775 | fr | none found | 1 | 25% |
| Biwald, Physica generalis | 1775 | la | none found | 3 | 18% |
| Biwald, Physica particularis | 1775 | la | none found | 3 | 21% |
| Erxleben, Anfangsgründe der Naturgeschichte | 1775 | de | none found | 3 | 38% |
| Para du Phanjas, Théorie des êtres sensibles | 1775 | fr | none found | 3 | 33% |
| Sperling, Institutiones physicae | 1675 | la | none found | 6 | 46% |
| Goudin, Philosophia | 1675 | la | none found | 14 | 11% |
| Toledo, on the Physics | 1575 | la | none found | 15 | 31% |
| Erxleben, Anfangsgründe der Naturlehre | 1775 | de | none found | 26 | 28% |
| Titelmans, Compendium | 1575 | la | none found | 41 | 37% |
| Melanchthon, Initia doctrinae physicae | 1575 | la | one chapter | 33 | 50% |
| Soto, on the Physics | 1575 | la | excerpts (Wallace 1968) | 37 | 20% |
| Nollet, Leçons | 1775 | fr | t. 1 only (Colson 1748) | 73 | 31% |
| Le Grand, Institutio | 1675 | la | full (Blome 1694) | 46 | 63% |
| Rohault, Traité | 1675 | fr | full (J. Clarke 1723) | 118 | 39% |
| Ferguson, Lectures | 1775 | en | English | 17 | 85% |
| Martin, Philosophical Grammar | 1775 | en | English | 21 | 68% |
| Daneau, Wonderfull Woorkmanship | 1575 | en | English (Twyne 1578) | 20 | 57% |

"English works" adds the original-title and translation-title counts; "English share" is `en / all` for the original title. The Britannica has no count: its title cannot be separated from later editions by a title query.

## Reading it

Of the fifteen continental texts, ten have no English translation found, and five of the 1775 texts (both Biwald volumes, Erxleben's natural history, Para, Sigaud) each draw three English-language works or fewer. Translation tracks attention: the two 1675 courses with full English translations, both Cartesian, have the most English scholarship and Le Grand the highest English share. Goudin's Thomist course is the starkest gap, with most of what OpenAlex indexes on it in other languages.

## Limits

- The counts measure mentions, not serious discussion; a footnote counts as much as a monograph.
- OpenAlex covers books and full text unevenly, and its language tags have errors (some Spanish and Latin titles carry `en`).
- "Most used in its own time" here means R1's edition counts, not citations by contemporaries. The entries record whom each text names; collected across entries, that would give a citation measure for the authorities the textbooks draw on (Musschenbroek, Boscovich, Beccaria, Wolff), most of whom are not in the registry as texts.
- Natural philosophy only, three snapshots. The question's 18th century is so far one snapshot (1775); 1700, 1725 and 1750 are not yet started.

## Next steps, if adopted

1. Confirm the `none_found` cases by hand in the ESTC and WorldCat.
2. Add the same block for each new text as it is chosen (an entry branch proposes it in `proposals/`).
3. Build the cited-authorities list from the claims files' `persons` and run the same two checks on it, which reaches the research works the textbooks relied on.
