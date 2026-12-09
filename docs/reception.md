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

## The authorities the textbooks cite (added 2026-12-08)

`data/authorities.json` applies the same two checks to the authors the 1775 textbooks cite, not just to the textbooks themselves. Rule for the first list: continental authors writing in French, German or Latin, alive after 1720, cited in the 1775 claims by at least two texts or in at least five claims, with an identifiable published work. `tools/authorities.py 1775 --write` regenerates the citation counts from the claims files; `tools/reception_counts.py` prints both tables.

| Work | Cited by (claims) | English translation | English works | English share |
|---|---|---|---:|---:|
| Bilfinger, De causa gravitatis (1728) | B E N (3) | none found | 1 | 12% |
| Bertier, Physique des corps animés (1755) | B (6) | none found | 1 | 20% |
| Justi, prize essay on monads (1748) | B E (3) | none found | 8 | 22% |
| Musschenbroek, Introductio ad philosophiam naturalem (1762) | B N S (28) | none found (French 1769) | 17 | 47% |
| Euler, Nova theoria lucis et colorum (1746) | B E (12) | none found | 19 | 50% |
| Mairan, Traité de l'aurore boréale (1733) | B E N (6) | none found | 23 | 42% |
| Bouguer, La figure de la terre (1749) | B E (4) | none found | 55 | 21% |
| Du Fay, memoirs on electricity (1733-37) | E N (2) | one letter (Phil. Trans. 1734) | 9 | 23% |
| Linnaeus, Oratio de telluris habitabilis incremento (1744) | B E (5) | full (1781) | 41 | 67% |
| Musschenbroek, Elementa physicae (1734) | N, inferred (28) | full (Colson 1744) | 55 | 46% |
| Maupertuis, La figure de la terre (1738) | B E P (3) | full (1738) | 168 | 20% |
| Boscovich, Theoria philosophiae naturalis (1758) | B (18) | full (Child 1922) | 174 | 55% |
| Euler, Lettres à une princesse d'Allemagne (1768) | B E (12) | full (Hunter 1795) | 189 | 49% |
| Boerhaave, Elementa chemiae (1732) | B M N (12) | full (Shaw 1741) | 208 | 60% |
| Buffon, Théorie de la terre (1749) | E P (7) | full (Smellie 1780) | 425 | 16% |

Sigla: B Biwald (Graz), E Erxleben (Göttingen), N Nollet and P Para (Paris), S Sigaud (Paris, electricity), M Martin (London). The claim count is per person, so Musschenbroek's and Euler's two works carry the same number.

What it shows:

- **The most-cited continental authority in the 1775 claims is a book never put into English.** Musschenbroek is named in 28 claims across nine topics and three regions. Biwald cites him by section of the *Introductio* (1762) throughout the Physica particularis (OCR, not yet read from the images); I found no English translation, only Sigaud's French one of 1769. His earlier *Elementa*, which Colson translated in 1744, is the one English readers know.
- **The anti-Newtonian side is the blindest.** Bilfinger's vortex prize essay is answered by three of the four regional texts and draws one English-language work in OpenAlex; Bertier, whom Biwald answers in six claims, draws one. Justi's attack on monads, answered by Biwald at length, has no English translation.
- **Euler splits by genre.** His popular *Lettres* were translated in 1795 and are well known; the *Nova theoria* (1746), the full technical statement of the aether optics Erxleben follows, has no English translation, though Hakfoort's 1995 book discusses it at length.
- **Measurement of the earth splits by nation.** Maupertuis's Lapland book was translated the year it appeared; Bouguer's Peru book, cited for the same result, was not.
- Low English shares for well-studied French works (Buffon 16%, Maupertuis 20%) mostly reflect a large French literature, not English neglect. The share means most where English counts are also small.

Not yet in the list: Gersten (dew; work not identified), Richmann (memoirs), Cunaeus (no published work), and the Italian authors Maffei and Beccaria, both cited by three texts (Beccaria's Elettricismo was translated in 1776).

## Limits

- The counts measure mentions, not serious discussion; a footnote counts as much as a monograph.
- OpenAlex covers books and full text unevenly, and its language tags have errors (some Spanish and Latin titles carry `en`).
- "Most used in its own time" here means R1's edition counts, not citations by contemporaries. The entries record whom each text names; collected across entries, that would give a citation measure for the authorities the textbooks draw on (Musschenbroek, Boscovich, Beccaria, Wolff), most of whom are not in the registry as texts.
- Natural philosophy only, three snapshots. The question's 18th century is so far one snapshot (1775); 1700, 1725 and 1750 are not yet started.

## Next steps, if adopted

1. Confirm the `none_found` cases by hand in the ESTC and WorldCat.
2. Add the same block for each new text as it is chosen (an entry branch proposes it in `proposals/`).
3. Read the Musschenbroek references from the Biwald page images, and check which Musschenbroek work Sigaud cites.
4. Extend the authorities list to 1675 and to the Italian authors.
