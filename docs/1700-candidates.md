# c. 1700: candidate texts

First pass 2026-12-29. Window 1685-1715 (R1 clause 4); first printed by 1700 (clause 12) and not before 1675 (clause 15). The texts are proposed here and settled by the merge of the setup pull request.

## How the counts were made

- **The USTC** (it ends at 1700), through its website, by author for the leading courses.
- **The BnF catalogue, the Swiss union catalogue (SLSP) and the Italian union catalogue (SBN)**, through their query interfaces: a title-word census in the BnF, and author searches in all three.
- **Europeana**, which carries the Munich (BSB) and Vienna (ÖNB) records: a title-word census. The place of printing of every Munich hit was then read from its own record.
- **Not reached:** K10plus with VD17 and VD18 (used for c. 1725), and the ESTC. The counts for the German lands and for Britain after 1700 are the weakest.

An edition is a year and place of printing. Every count is a lower bound.

## The counts

| Region | Leader | Others |
|---|---|---|
| France | **Pourchot**, *Institutio philosophica*: Paris 1695, 1700; Lyon 1711 = 3 | Barbay on Aristotle (Paris 1690; Lyon 1692; Paris 1700) 3; Rohault (Lyon 1696; Paris 1705, 1708) 3 and Goudin (Paris 1685, 1692) 2, both too old; Régis (Paris 1690, Lyon 1691) 1 or 2; Du Hamel, *Philosophia vetus et nova* (Paris 1687) 1; Bayle (Toulouse 1700) 1, with a printing of 1703 whose place was not read |
| Protestant German lands | **Suicer**, *Compendium*: Basel 1685, 1691; Frankfurt 1709 = 3 | Sturm, *Physica conciliatrix* (Nuremberg 1687, 1713) 2; Sperlette, *Physica nova* (Berlin 1694, 1703) 2; Bartholin, *Specimen* (Copenhagen 1692, 1701) 2 |
| Catholic German lands | **Gervasius of Breisach**: Cologne 1699, 1711 = 2 | Goudin (Cologne 1685, 1694, 1704) 3, too old; Semery, Piny, Tolomei, Babenstuber, Mailhat, 1 each; Aler (1710) fails clause 12 |
| British Isles | **Le Clerc**, *Physica*: London 1696; Cambridge 1700, 1705, 1708 = 4 | Rohault in Latin (London 1692, 1696, 1697, 1702, 1710) 5, of which 3 with Clarke's notes; Bartholin (Oxford 1698, 1703, 1713) 3; Suicer (London 1687, 1694) 2; Du Hamel (London 1685) 1 |

## Decisions the merge settles

1. **France: Pourchot over Barbay**, a tie at 3. The scan decides: Pourchot's second edition is of 1700 and complete at Munich. Barbay died in 1664, so his commentaries, first printed in 1675, are older in substance than the date. Pourchot is also the c. 1725 text, there in the edition of 1733.
2. **Britain: Le Clerc over Rohault with Clarke's notes.** Rohault's book dates from 1671 and passes clause 15 only in Clarke's version, which has 3 printings against Le Clerc's 4. Counting all five Latin Rohaults makes it a tie at 80 per cent, and Le Clerc, a Remonstrant, then adds a confession not yet read. Rohault is already read c. 1675 and c. 1725.
3. **Le Clerc's region.** He has 4 printings in Britain and 4 in Amsterdam. He is placed in Britain, one of the four regions read, as Pereira was in France c. 1600.
4. **Gervasius and Solothurn.** He was printed twice at Solothurn, a Catholic town, but clause 1 puts Switzerland with the Protestant German lands. He leads on the Cologne printings alone.
5. **27 topics, the list of c. 1725:** the 25 of c. 1675, with gravity and sound, on which Pourchot and Le Clerc have chapters.

## Not checked

- The clause 3 test between Zwinger's *Specimen physicae* (Basel 1707) and Suicer, from whom it is drawn, and between the Latin Rohaults.
- Whether Pourchot, Suicer or Le Clerc was prescribed in statutes or reading lists.
- Life dates, which are from library records or general knowledge.

## Reading the scans

- **Munich (MDZ):** page image `https://api.digitale-sammlungen.de/iiif/image/v2/<bsb>_<5-digit canvas>/full/1200,/0/default.jpg`; machine-read text `https://api.digitale-sammlungen.de/ocr/<bsb>/<canvas>`.
- **Le Clerc (Internet Archive):** `https://archive.org/download/<id>/page/n<N>_w900.jpg`. Microfilm, clear. The machine-read text is usable.
- **Suicer** has no table of contents. The subjects are printed in the margins, and the questions are numbered through the book (about 450 of them).
- Page offsets are in `data/texts.json`. They were checked on 2027-01-02 against the page numbers at regular intervals through every volume, and where they change, on sample images. Gervasius t. 3 was wrong before p. 67 and t. 1 had none. Read the number on every page cited all the same.
- **Le Clerc p. 15** (/page/n44) is half hidden by a stain on the microfilm. Use the London 1696 or Cambridge 1708 copy there, and say so.
- All four books open without a login, from a script or a browser.

## Expected blanks

- Pourchot on magic.
- Suicer on the influence of the stars, magic, and the magnet. Sturm and Sperlette are next in the count for the magnet (clause 13).
- Le Clerc on the influence of the stars, the elements, generation and magic. His *Ontologia* and *Pneumatologia* may supply causes and the soul (clause 11).
