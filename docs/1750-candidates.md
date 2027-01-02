# c. 1750: candidate texts

First pass 2026-12-29. Window 1735-1765 (R1 clause 4); first printed by 1750 (clause 12) and not before 1725 (clause 15). The texts are proposed here and settled by the merge of the setup pull request.

## How the counts were made

- **The BnF catalogue, the Swiss union catalogue (SLSP) and the Italian union catalogue (SBN)**, through their query interfaces: a title-word census in the BnF, and author searches in all three.
- **Europeana**, which carries the Munich (BSB) and Vienna (ÖNB) records: a title-word census. The place of printing of every Munich hit was then read from its own record.
- **The Internet Archive** for British printings, which are mostly microfilm of the *Eighteenth Century* collection.
- **Not reached:** K10plus with VD18, and the ESTC.

An edition is a year and place of printing. Every count is a lower bound.

## The counts

| Region | Leader | Others |
|---|---|---|
| France | **Nollet**, *Leçons*, by first volume: Paris 1743, 1745, 1749, 1754, 1759, 1764 = 5 or 6 | **Lemonnier** (Paris 1750, 1754) 2; Dagoumer (Lyon 1746, 1757) 2, first printed 1702, too old |
| Protestant German lands | Gottsched, *Erste Gründe der gesammten Weltweisheit*: Leipzig 1736, 1739, 1743, 1748-49, 1756, 1762 = 6 | **Krüger**, *Naturlehre*, part 1 (Halle 1740, 1744, 1750, 1763; in Latin 1753) 5; Hamberger (Jena 1735, 1741, 1750, 1761) 4; Segner (1746, 1754) 2 |
| Catholic German lands | **Zanchi**: Vienna 1748, 1750, 1753 = 3, or 2 | Schnell (Augsburg 1737, 1744) 2; Buecher (Salzburg 1742, Stadtamhof 1743) 2; Gufl (Regensburg 1750; Munich and Stadtamhof 1753) 2; Mayr (Ingolstadt 1739) 1; Erber (Vienna 1750-51) 1 |
| British Isles | **Rowning**: London 1735 to 1765 = 7 or 8 | **Martin**, *Philosophical Grammar* (1735, 1748, 1753, 1755, 1762) 5; Desaguliers (first volume 1745, 1763, and 1734 just outside) 2 or 3; Helsham (1739, 1743) at least 2; 's Gravesande in English (1737, 1747) 2, too old |

Failing clause 12, first printed after 1750: Khell, Scherffer, Dalham, Redlhamer, Hauser, Mangold, Winkler's *Anfangsgründe der Physik*. Many of the Catholic German courses found were first printed in the 1750s, just too late for this snapshot.

## Decisions the merge settles

1. **Nollet is read only in volumes 1-4.** Volume 5 (light) was printed in 1755 and volume 6 (the heavens, the magnet, electricity) in 1764. Clause 12 lets a later edition be read, but these lessons were in no edition by 1750. Electricity is read in his *Essai sur l'électricité des corps* of 1746, a companion work (clause 11).
2. **Lemonnier fills the rest of the French column.** He is the next French course that passes, and his contents cover every topic.
3. **Krüger over Gottsched.** 5 against 6 is 83 per cent, a tie. Prescribed use is not established for either, and both are Lutheran. The scan favours Krüger: part 1 in the edition of 1750 and part 2 in that of 1748, against 1743 or 1762 for Gottsched.
4. **Zanchi.** The volumes of 1753 have the same page counts as those of 1750. If they are a reissue he has 2 and ties with Schnell, Buecher and Gufl. He is still proposed: his edition is of the centre year.
5. **Martin fills Rowning's gaps,** as he did for Ferguson c. 1775.
6. **28 topics:** the 27 of c. 1725 without magic, on which no text has a section, and with body in general and electricity added. The c. 1725 list uses the id `body` for the human body and c. 1775 uses it for body in general, so body in general is `body-general` here.
7. **Overlap with c. 1775.** Nollet and Martin are texts of both snapshots, in different editions.

## Not checked

- The clause 3 test between Zanchi's *Scientia rerum naturalium* (1748) and the second edition of 1750, and between Krüger's German and Latin.
- Whether any of the texts was prescribed in statutes or reading lists.
- Rowning's printings part by part. The count takes each scan with part 1 or both volumes as one printing.

## Reading the scans

- **Munich (MDZ):** page image `https://api.digitale-sammlungen.de/iiif/image/v2/<bsb>_<5-digit canvas>/full/1200,/0/default.jpg`; machine-read text `https://api.digitale-sammlungen.de/ocr/<bsb>/<canvas>`. Nollet's plates push the canvas ahead of the page by up to 108.
- **Rowning and Martin (Internet Archive):** `https://archive.org/download/<id>/page/n<N>_w900.jpg`. Microfilm, clear.
- **Lemonnier (Austrian National Library).** The cloud workspace's shell cannot reach api.onb.ac.at. A session with a browser can: from a page on viewer.onb.ac.at, fetch the manifest `https://api.onb.ac.at/iiif/presentation/v3/manifest/<id>`; each canvas lists its image and an annotation page that holds the machine-read text. The PDFs are at `https://pdf-service.onb.ac.at/<id>`. Ids: 108A9AA9 (t. 3), 108A9AB2 (t. 4), 108A9ACB (t. 5), 108A9A91 (t. 2).
- Page offsets are in `data/texts.json`. They were checked on 2027-01-02 against the page numbers at regular intervals through every volume at Munich and the Internet Archive (not Lemonnier's), and where they change, on sample images. Krüger's part 1 was two canvases out before about p. 21. Read the number on every page cited.
- On 2027-01-02 the Vienna manifest opened in a cloud browser, and the connection from the workspace's shell was still refused. In the manifest each canvas also gives its machine-read text as plain text, under `seeAlso` (`...?format=text`).
- **Size.** The volumes come to about 9,400 scan images, against about 3,700 for c. 1700.

## Expected blanks

- The influence of the stars: Zanchi has a chapter; no section was found in the others.
- Causes: Zanchi and Lemonnier in their metaphysics; nothing found in Krüger, and a page or two in Martin.
- The elements, matter and form, and mixture in Krüger, who takes fire, air, water and earth in turn.
- The elements and the rational soul in the British column, unless Martin has passages.
