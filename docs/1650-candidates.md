# c. 1650: candidate texts

First pass 2026-12-25. Window 1635-1665 (R1 clause 4); first printed by 1650 (clause 12). The texts are proposed here and chosen by the merge of the setup pull request.

## How the counts were made

- **The USTC**, read through its website. A census of every record from 1635 to 1665 matching the title words used for c. 1625, with *philosophia universa, cours de philosophie, corps de philosophie* and *natural philosophy* added. Disputations, theses, orations and programmes were dropped by title.
- Then searches by author for the leading courses, about sixty names. The USTC matches whole words only, so a name in another spelling can be missed.
- **The BnF catalogue** (SRU) for the French courses.
- **Not reached:** K10plus, VD17 and the ESTC from the workspace; Gallica, which asks for a human check.

An edition is a year and place of printing. Every count is a lower bound.

## The counts

| Region | Leader | Others |
|---|---|---|
| France | **Marandé**, *Abrégé curieux et familier de toute la philosophie*: Paris 1642, 1645, 1648, 1656, 1658; Lyon 1648, 1649, 1659; Rouen 1649, 1653, 1659; Toulouse 1649 = 12 | Ceriziers, *Le philosophe françois*, 8; Raconis about 5; Du Moulin 4; Dupleix 3; Gautruche fails clause 12 |
| Protestant German lands | **Sperling**, *Synopsis physica*: Wittenberg 1640, 1645, 1649, 1652, 1656, 1658, 1661, 1664; Stockholm 1651 = 9 | his *Institutiones physicae* 6; Stier 6; Dupleix (Geneva) 4; Scharf 4; Jacchaeus about 4 |
| Catholic German lands | **Philip of the Holy Trinity**, *Summa philosophica*: Cologne 1654-1655, 1665 = 2 | John of St Thomas (Cologne 1638, 1653-1654) 2; Lalemandet (Munich 1644-1645) 1; Coimbra (Cologne 1639) 1; Mailhat 2, but fails clause 12 |
| British Isles | **Sennert**, *Epitome*: Oxford 1653, 1664; London 1659-1661 in English = 3 | Scheibler (Oxford 1639, 1647, 1657) 3; Eustachius (Cambridge 1640, 1648-1649) 2, the printings of 1648 and 1649 being one setting; Burgersdijk (Oxford 1637, 1641, 1654) 3; Magirus (Cambridge 1642) 1 |

## The British text changed (2026-12-25)

R1 clause 15 requires a course first printed in 1625-1650. Sennert (1618), Scheibler (1618), Eustachius (1609) and Burgersdijk's Idea (1622) all fail. The first pass had seen only one printing of Thomas White, *Institutiones peripateticae* (Lyon 1646; London 1647, 2nd ed.; London 1656 in English), so it missed him. He has two in London and passes. Notes below on Sennert record the first choice.

**Entries already written from Sennert** (pull requests #235-#241: God and providence, matter and form, causes, place and time, motion, the world, the heavens) need the British column replaced from White. The other three columns stand.

## Points the counts needed

- **Marandé's edition.** Paris 1642 is one year nearer the centre than Lyon 1659, but its scan is on Gallica (bpt6k9625861t), which sessions cannot read. Lyon 1659 is at Munich with machine-read text. The preface says the book was enlarged after its first printing. If Bruce downloads the 1642 volume, clause 6 prefers it.
- **What Marandé is.** A French handbook in five parts (logic, morals, physics, metaphysics, theology) that explains terms in short headed articles. The physics is pp. 186-462. He has no section on plants, magic or the magnet, so expect blanks. God and the angels are in Part V, the theology (pp. 505-519), which the first pass missed.
- **Sperling's two books.** A rough comparison of twelve passages of the *Synopsis* with the *Institutiones* found 16-63% of the words in order, below clause 3's two-thirds, so they count apart. Added together they would lead by more.
- **Sperling again in 1675.** The c. 1675 column is the 1664 printing of the *Institutiones*. The two snapshots will agree closely there, because the same course was still being reprinted.
- **Stier.** His 1662 title says ninth edition and only six printings in the window were found. Nine would make a tie, which Sperling should still win, as professor of physics at Wittenberg teaching from his own book.
- **Philip's second printing** is an inference. The 1665 *Logic* has 376 pages and the 1654 *Physics* begins at p. 377, so 1665 looks like a page-for-page reprint of a *Logic* from the first set. If it is not, he has 1 and John of St Thomas leads with 2.
- **Philip or John of St Thomas.** Both follow Thomas Aquinas. Philip treats the world, the heavens and the earth's motion (he argues against Copernicus); John's index has no questions on the world or the heavens. John is the better known.
- **The London Sennerts.** Peter Cole's 1659, 1660 and 1661 title pages have the same pagination, and 1660 and 1661 the same signatures, so they are taken as one printing. The c. 1675 note counts 1660 and 1661 as two; on this reading Sennert has 2 there, still enough for clause 7.
- **The British tie.** Prescribed use was looked for and not established. Clause 5's next test, an order not yet represented, favours Eustachius, a Cistercian. Sennert is proposed instead because his is a whole course on nature, with a scan three years from the centre against ten for Eustachius. Scheibler was read for c. 1625, and his printings of 1639 to 1657 all have the same page count.
- **Burgersdijk** has more printings in the Low Countries, so clause 5 gives him to that region.
- **Failing clause 12:** Heereboord, *Philosophia naturalis* (no printing before 1650 found); Zeisold (1656); Bechmann (1663); Mailhat (Toulouse 1652).
- **Descartes and Gassendi** are not courses under clause 2 and lead nowhere in the count.

## Reading the scans

All four texts can be read by a session with web access, without files from Bruce's computer.

- **Munich (MDZ):** page image `https://api.digitale-sammlungen.de/iiif/image/v2/<bsb>_<5-digit canvas>/full/1200,/0/default.jpg`; machine-read text `https://api.digitale-sammlungen.de/ocr/<bsb>/<canvas>`.
- **Sennert (Internet Archive):** `https://archive.org/download/<id>/page/n<N>_w900.jpg`. The machine-read text is too poor to search, so find the chapter from the running heads.
- Page offsets are in `data/texts.json`. Marandé's and the *Institutiones*' printed numbers jump, so read the number on every page cited.

## The proposed topic list (27)

The 26 topics of c. 1625 under the same ids, plus magic, which Sperling gives a chapter (II.4). It was a topic c. 1675 and is left out c. 1625. The elements take in the chemists' principles, as c. 1675, because Sperling has two chapters on them (V.4-5).
