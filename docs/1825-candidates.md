# c. 1825: candidate texts

First pass 2026-12-18. Window 1810-1840 (R1 clause 4); first printed by 1825 (clause 12). Under clause 14 each topic takes the leading teaching text of whatever field treats it, so only the regions' physics courses are chosen here; texts in other fields (chemistry, mineralogy, geology, astronomy, psychology) are counted when their topics are written. The choice is proposed in `data/snapshots.json` and `data/texts.json`.

## How the counts were made

The union catalogues R1 clause 4 names were only partly reachable from the cloud workspace on 2026-12-18:

- **France:** the BnF catalogue (SRU), through the fetch service, which is rate-limited. As the legal deposit library it comes close to a census of Paris printings, though some editions are missing from it and are inferred from the numbering of the ones it holds.
- **German lands:** Europeana's records from the Bayerische Staatsbibliothek, the Austrian National Library, the TIB, the University of Miskolc and others, which carry dates and sometimes edition statements. K10plus and the VD 19 were not reachable.
- **British Isles:** the Internet Archive's holdings, with edition statements read from the title pages in the OCR, and Bodleian records through Europeana. Jisc Library Hub, the British Library and HathiTrust were not reachable.

Where edition numbers appear, the count is the run of numbered editions that falls in the window, and a missing number between two found ones is counted as an edition. Where the volumes of a course were reprinted separately, the first volume's printings are counted (clause 4). Every count is a lower bound.

## Physics: the regions' courses

| Region | Leader (count in window) | Runners-up | Edition to read | Scan |
|---|---|---|---|---|
| France | Despretz, *Traité élémentaire de physique* (Paris: Méquignon-Marvis): 1825; 2nd 1827; 3rd inferred; 4th 1836; so 4. The 1827 and 1836 title pages say it was adopted by the Conseil royal de l'instruction publique for the Université's schools | Biot, *Précis élémentaire de physique expérimentale* (Deterville 1817, 1821, 1824), 3; Fischer in Biot's translation, *Physique mécanique* (1813, 1819, 1830), 3; Péclet, *Cours de physique* (Marseille 1823-25) and *Traité élémentaire de physique* (1830, 1832, 1838), 3 or 4; Beudant, *Essai d'un cours élémentaire et général des sciences physiques* (1815, 1824), 2-3; Haüy, *Traité élémentaire de physique* (1821), 1 | 1825, first edition | ÖNB, BNE, Complutense (Google Books) and HathiTrust copies; 2nd ed. (1827) on the IA, traitlmentaired00despgoog |
| Protestant German lands | Fischer, *Lehrbuch der mechanischen Naturlehre* (Berlin): 1805; 2nd 1819; 3rd 1826-27; 4th 1837-40; so 3 | Mayer, *Anfangsgründe der Naturlehre* (Göttingen; 1812, 1820, 1827), 3, a tie; Biot in Fechner's translation (Leipzig 1824-25, 1828-29), 2; Kastner, *Grundriß der Experimentalphysik* (Heidelberg 1810, 1820-21), 2; Gren, Muncke, 1 each | 3rd edition (vol. 1 1827, vol. 2 1826; preface dated October 1825) | MDZ bsb10707521, bsb10707522 |
| Catholic German lands | Baumgartner, *Die Naturlehre nach ihrem gegenwärtigen Zustande mit Rücksicht auf mathematische Begründung* (Vienna): 1824, 1826, 1829, 1832, 1836, 1839; so 6 | Neumann, *Lehrbuch der Physik* (Vienna 1818-20, 1830-35), 2 | 1824, first edition | ÖNB (Austrian Books Online); 4th ed. (1832) at MDZ, bsb10130652 |
| British Isles | Playfair, *Outlines of Natural Philosophy, being Heads of Lectures delivered in the University of Edinburgh* (Edinburgh: Constable): vol. 1 1812, 2nd inferred, 3rd 1819; so 3 | Leslie, *Elements of Natural Philosophy* (Edinburgh 1823, 1829), 2; Ferguson, *Lectures on Select Subjects*, ed. Brewster (Edinburgh 1823; London 1839), 2 | vol. 1 3rd ed. 1819, vol. 2 2nd ed. 1816 | IA outlinesofnatura01playrich, outlinesofnatura02playrich |

### Points the counts needed

- **The Protestant German tie.** Fischer and Mayer have 3 editions each in the window. Neither adds a confession or order the other lacks, and both have Munich scans, so clause 5's later tie-breaks do not separate them. Fischer's preface to the second edition (reprinted in the third, MDZ bsb10707521, canvases 9-11) says that Biot's French translation of 1806 became the basis of teaching in most lycées of France and Poland, while in Germany the book had hardly been used. A footnote added later says the second edition's reception proved otherwise. Mayer's book was written for his own lectures at Göttingen. Fischer is proposed on the evidence of prescribed use of the work, with Mayer second on widening.
- **Péclet.** If his Marseille *Cours de physique* (1823-25) and his Paris *Traité élémentaire de physique* (2nd ed. 1830) are one work under clause 3, he has 3 or 4 editions (the two "2e éd." of 1830 and 1832 have different publishers and may be one printing reissued). At 4 he ties with Despretz, and the tie goes to prescribed use, where Despretz's title page names the Conseil royal. If the *Traité* is a new work, its first edition (1826) is after the centre year, and it fails clause 12. The test was not run.
- **The level reading.** In Britain the most-reprinted books on natural philosophy in the window are written for children and beginners: Marcet's *Conversations on Natural Philosophy* (London 1819 and at least three more London printings, many American ones) and Joyce's *Scientific Dialogues* (London 1815, 1818, 1828, 1838 and others). Under the 1875 level reading they are left out, and the slot goes to the Edinburgh university course.
- **Clause 12.** Two of the period's most-reprinted courses were first printed after 1825: Arnott, *Elements of Physics* (London 1827, 5th ed. 1833), and Pouillet, *Éléments de physique expérimentale et de météorologie* (Paris 1827, 3rd 1837). Both are out for 1825 and are candidates for c. 1850.
- **Seminary philosophy in France.** The Catholic seminary courses most reprinted in the window (Montaigne's *Institutionum philosophicarum cursus*, at least 9 French printings from 1813 to 1828, with further printings edited by Aynès; Bouvier; Doney) appear from their records to be three volumes of logic, metaphysics and ethics, without physics. Bouvier's was checked at Europeana; Montaigne's three volumes were not opened. The physics volumes of the Lyon philosophy were printed separately (Lyon 1807, 1820; Bassano 1817, 1831). If Montaigne's course has a physics part, it would lead France and should be checked first.

## The courses' divisions

- **Despretz** (2nd ed. 1827, preface, from the OCR): six divisions. I, general notions of matter, motion and the simple machines; II, heat, the theory of gases and vapours, hygrometry; III, the atmosphere, the barometer, densities, air and water pumps, steam engines; IV, electricity, galvanism, magnetism, electrodynamic phenomena; V, acoustics and optics; VI, meteorology, the temperatures of the globe, and the sources of heat, animal heat included. The book is "la rédaction du cours" given at the Collège royal de Henri IV, with the general notions of chemistry he gave there left out.
- **Fischer** (3rd ed.): eight sections. I, bodies in general; II, solid bodies; III, heat; IV, liquids; V, gases (nine chapters); VI, electricity; VII, the magnetic force, with electromagnetism and thermomagnetism added in this edition; VIII, light. His preface to the second edition argues that the earlier textbooks (Gren, Erxleben) carry whole chapters that belong to chemistry, physical earth-description or astronomy.
- **Baumgartner** (4th ed. 1832, canvases 15-18, from the OCR). Part I, the ponderable substances: bodies in general, with their chemical differences; the equilibrium of forces (gravity, machines, cohesion and crystallization, liquids, gases and vapours); motion (solids and impact, obstacles to motion, liquids and waves, gases, sound). Part II, the imponderable substances: light, heat, magnetism, electricity. Part III, phenomena on the large scale: physical astronomy, physical geography, meteorology.
- **Playfair** (vol. 1 1812 and 1819, vol. 2 1816): introduction with the properties of matter; dynamics; mechanics; hydrostatics; hydraulics; aerostatics, opening with heat; pneumatics (the air and motion, the steam engine, sound, heat and moisture, wind, rain); astronomy and physical astronomy, closing on the figure of the earth and the tides. No optics, electricity, magnetism or chemistry.

## Proposed topics

The thirteen 1775 topics, carried forward (clause 14b), and two new ones from the courses' divisions: sound (Despretz V, Baumgartner I, Playfair's pneumatics) and the chemical elements (Baumgartner's chemical differences of bodies; the other three send chemistry out of physics, so those cells go to chemistry texts). Both use the 1875 topic ids, so the thread runs through.

Not proposed: work and energy (no division in any of the four; vis viva and the nature of heat stay with motion and heat); mind, with animal magnetism (no physics course treats it; for 1875 it was Bruce's choice). Either can be added.

## Not reached

K10plus, VD 19, Jisc Library Hub, the British Library, HathiTrust, Gallica and the Austrian National Library's viewer, and the Internet Archive's download hosts for some items. Google Books refused requests. The first editions of Despretz (1825) and Baumgartner (1824) could not be opened, and the offsets of the four scans are not yet checked on the images.

## Substitute texts for the empty cells (accepted with #190, 2026-12-23)

The order of work is in [`1825-worklist.md`](1825-worklist.md).

Where a region's physics course has no section on a topic, the 1825 entries hold its passing statements. This is the proposal for those cells. The rule applied: the region's most-reprinted qualifying text of any field that treats the topic in a section of its own (R1 clauses 5, 13 and 14(d)), first printed by 1825 (clause 12), with companion volumes counted as one course (clause 11). A cell the physics course does treat is not reopened.

| Region | Topics | Text | Editions in window (lower bound) | Main rival | Scan to read |
|---|---|---|---|---|---|
| France | earth, elements | Thenard, *Traité de chimie élémentaire* | 6 (1813, 1817, 1821, 1824, 1827, 1834) | Orfila, 6 (a tie), written for medicine | IA b29325481_0001, 3rd ed. 1821 |
| France | world | Francoeur, *Uranographie* | 4 (1812, 1821, 1828, 1837) | Laplace, *Exposition du système du monde*, 4, not a course | TIB 826383785 (1821); MDZ bsb10060930 (1837) |
| France | globe | d'Aubuisson de Voisins, *Traité de géognosie* | 2 (1819, 1828) | none first printed by 1825 | IA b29332217_0001 (1819) |
| Protestant German lands | world, globe, meteors | Mayer, *Lehrbuch über die physische Astronomie, Theorie der Erde und Meteorologie*, companion to his *Anfangsgründe der Naturlehre* | 4, by the *Anfangsgründe* (1812, 1820, 5th c. 1823, 1827) | Kries, *Lehrbuch der mathematischen Geographie*, 2, for the world only | MDZ bsb10061042 (1805) |
| Protestant German lands | earth | Mayer, *Anfangsgründe der Naturlehre*, chemical chapters | 4 | Berzelius, *Lehrbuch der Chemie* (Dresden), about 4 | MDZ bsb11763629, 6th ed. 1827 |
| British Isles | earth, elements, electricity | Henry, *Elements of Experimental Chemistry* | 5 (1810, 1815, 1818, 1823, 1826), and an undated 11th | Brande, 4 | IA elementsofexperi01henruoft, 1826 |
| British Isles | light, magnet | Ferguson, *Lectures on Select Subjects*, ed. Brewster | 2 (1823, 1839) | Wood, *Elements of Optics* (Cambridge 1811, 1818), one subject only | IA b29329966_0001 and _0002, 1823 |
| British Isles | globe, beside Playfair | Bakewell, *Introduction to Geology* | 2 (1813, 1815) | none found with two editions by 1825 | IA b21299821, 2nd ed. 1815 |

Fischer keeps the elements, which he treats in a chapter of his own (vol. 1 ch. III).

Points behind the choices:

- **Mayer's companion volume** was printed once, in 1805, before the window opens. It comes in through clause 11: his prefaces of 1801 and 1804, reprinted in the 1827 edition, send physical astronomy, the theory of the earth and meteorology to a textbook of their own.
- **Henry and Ferguson.** Ferguson's page on electricity is the 1775 text, with nothing on the voltaic pile; Henry has a chapter on electricity with a section on electro-magnetism. Henry in turn says that optics belongs to natural philosophy (p. 153), and Brewster's second volume has chapters on double refraction and polarisation.
- **Bakewell's third edition** (1828) calls itself "entirely recomposed", so it is taken as a new work (clause 3) that fails clause 12. The five-passage test was not run.
- **Contents.** Checked from the OCR: Thenard, Mayer, Henry, Ferguson-Brewster. Title page only: Bakewell 1815, Francoeur 1837. Index only: d'Aubuisson. The TIB scan of Francoeur 1821 answers but was not opened. No page image was read.

### Fischer and Mayer: the count has changed

The setup of 2026-12-18 gave each 3 editions and settled the tie for Fischer on prescribed use. Mayer's prefaces show a 5th edition (August 1823) between the 4th (1820) and the 6th (1827), so he has 4. Fischer's 3 are 75% of that, below the 80% that makes a tie, and by clause 5 Mayer would lead the region. Fischer is read in all fifteen entries. **Decided (Bruce, 2026-12-23): Fischer stays, as a recorded exception to clause 5,** because he is already read throughout the snapshot. Mayer supplies only the cells Fischer leaves empty.
