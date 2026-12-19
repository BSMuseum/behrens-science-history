# c. 1725: candidate texts

First pass 2026-12-19. Window 1710-1740 (R1 clause 4); first printed by 1725 (clause 12). The chosen texts are in `data/snapshots.json` and `data/texts.json` with status "candidate" until Bruce approves the plan.

## How the counts were made

- **German lands: K10plus**, the union catalogue that carries VD18, through its SRU interface with MARC records. These records, unlike the Dublin Core ones tried for 1875, give the year, place and edition statement.
  - First a census: every record from 1710 to 1740 whose title holds *physica, physicae, physices, physik, naturlehre, natur-wissenschaft, philosophia naturalis, cursus philosophicus* or *philosophia*, grouped by author. Disputations, theses, orations and programmes were dropped by title.
  - Then a query by author for each leading course.
  - Duplicate records of one printing (several copies, digitizations) were counted once by year and place.
- **France and Britain: the BnF catalogue (SRU)**, by author. The BnF holds many London and Oxford printings, but it is not a census of them. K10plus records of British printings were added where it had them.
- **Not reached:** the ESTC (its site loads but has no query interface the workspace can use), Jisc Library Hub (refused), Gallica, HathiTrust, the USTC (which ends at 1700).

Every count is a lower bound. Where volumes were printed in different years (Aler, Pourchot 1716-17), the set counts once. Two imprints of one edition (Pourchot 1733, Lyon and Paris) count once (clause 4, issues).

## The regions' courses

| Region | Leader (count in window) | Runners-up | Edition to read | Scan |
|---|---|---|---|---|
| France | Pourchot, *Institutiones philosophicae* (Lyon 1711, 1716-17, 1733): 3 | **Polinière**, *Expériences de physique* (Paris 1718, 1728, 1734): 3, **a tie**; Rohault, *Traité* (Paris 1723, 1730): 2, who takes Britain | Lyon: Bruyset, 1733 | IA b30408064 |
| Protestant German lands | Wolff, *Vernünfftige Gedancken von den Würckungen der Natur* (Halle 1723, 1725, 1734, 1739; a 1737 record without an edition statement): 4-5 | **Thümmig**, *Institutiones philosophiae Wolfianae* (1725-26, 1729-30, 1736, 1740): 4, **a tie** on the topics he treats; Teichmeyer 3; Verdries 3; Hamberger, Scheuchzer, Sturm, Löscher 2 each | Halle 1725 (2nd); with the *Physiologie*, Frankfurt and Leipzig 1725 | MDZ bsb11109183, bsb10044803 |
| Catholic German lands | Aler SJ, *Philosophia tripartita* (Cologne 1710, 1715, 1724, 1731): at least 4 | Babenstuber OSB, *Philosophia Thomistica Salisburgensis* (Augsburg 1724, 1738): 2; Goudin OP (Cologne 1726): 1 | Cologne: vol. 2, *Physica*, 1715; vol. 3, *De anima*, 1724 | MDZ bsb10008320, bsb10008321 |
| British Isles | Rohault with Samuel Clarke's notes (Latin, London 1710, 1718; English, trans. John Clarke, 1723, 1728-29, 1735): 5 | **Keill**, *Introductio ad veram physicam* (Oxford 1715, London 1719) and its English translation (1720, 1726, 1733): 5; **'s Gravesande**, *Mathematical Elements*, trans. Desaguliers (London 1720, 1721, 1726, 1731, 1737): 5. **A three-way tie** | London: Knapton, 1723 | IA rohaultssystemn00clargoog (vol. 1), rohaultssystemn02clargoog (vol. 2) |

### Points the counts needed

- **Rohault's region.** Rohault is the same work in French, Latin and English (clause 3: translations count). By place of printing he has 5 printings in Britain, 2 in France and 2 in the Low Countries (Leiden 1729, 1739), so clause 5 puts him in Britain. He filled France c. 1675; clause 13 (one text, one slot) is per snapshot, so this is allowed.
- **'s Gravesande's region.** His English translation has 5 London printings against 2 at Leiden in the window, so he too counts for Britain, as Ganot did c. 1875.
- **Thümmig.** His *Institutiones* are a Latin course of Wolff's philosophy. The 1740 OCR (IA institutionesphi00th) shows a *Philosophia experimentalis* with sections on hydrostatics, aerometry, meteorology, sensible qualities, optics and the magnet. On those topics he comes within 80% of Wolff; on the rest Wolff leads alone. Whether his experimental part is cut from Wolff's *Allerhand nützliche Versuche* (and so, under clause 3, part of another of Wolff's works) is not tested.
- **Polinière** is an experimental course from his lectures in the University of Paris. Like Thümmig's experimental part, it treats only what its experiments reach. Pourchot treats every topic.
- **Failing clause 12:** Regnault, *Entretiens physiques* (1729; 3 Paris printings in the window), Desaguliers, *Course of Experimental Philosophy* (1734), Rowning (1735), Musschenbroek, *Elementa physicae* (Leiden 1734; Low Countries in any case).
- **Excluded under clause 2:** Scheuchzer's *Physica sacra* (a commentary on Scripture), Morasch's Ingolstadt *Philosophia atomistica* (a disputation series), Hübner's *Natur-Lexicon* (a dictionary), Newton's *Principia* (not written for teaching).
- **A Jesuit leader.** Aler, of the Cologne Jesuit college, leads the Catholic German count. That fills the tradition missing c. 1675 (clause 9) without a widening.

### Tie-breaks proposed (for Bruce's decision)

Clause 5's tie-breaks are, in order: period evidence of prescribed use, then a confession or order not yet represented, then scan quality.

- **France:** Pourchot. His *Institutiones* were the University of Paris course, and Polinière covers only part of the topics. The period evidence of prescribed use has not been checked.
- **Protestant German lands:** Wolff. The *Physik* is the text of his own lectures, and Thümmig is a digest of the same doctrine. Not checked.
- **British Isles:** Rohault-Clarke. The Latin Rohault with Clarke's notes was the Cambridge physics text; tutors' reading lists of the 1720s and 1730s are the evidence to check. No confession or order separates the three. Keill and 's Gravesande become the region's next texts, and clause 13 passes Rohault's blank topics to them in the order the count gives.

## The courses' divisions

Read from the tables of contents in the OCR, not yet from the images.

**Pourchot (Lyon 1733).** Logic, metaphysics, physics and ethics in one quarto volume.
- Physics part I, the natural body in general:
  - sect. I, the physical body;
  - sect. II, the principles (the Pythagoreans and Plato; Aristotle's matter; substantial form; Democritus and Epicurus; Descartes);
  - sect. III, the sensible principles (fire, air, water and earth; salt, sulphur and mercury; mixture and resolution);
  - sect. IV, the simple affections (magnitude and divisibility, figure, motion and rest, time, place, the cause of motion, reflected and transmitted motion, heavy and light bodies with gravity, the acceleration of falling bodies, machines, the equilibrium of liquids, the motions ascribed to the fear of the void);
  - sect. V, the secondary qualities (light, reflection and refraction, colours, sound, tastes and smells, heat, cold, fluidity and firmness, occult qualities).
- Part II, bodies without life:
  - sect. I, the world and its systems (Ptolemaic, Copernican, Tychonic);
  - sect. II, the heavenly bodies (fixed stars, comets, the sun, moon and planets, their distances, the influence of the stars, the calendar);
  - sect. III, the elementary region and meteors;
  - sect. IV, the terraqueous globe (the tides, the saltness of the sea, springs and rivers, subterranean fire and earthquakes);
  - sect. V, fossils (salts, oily juices, stones and gems, the magnet, metals).
- Part III, living bodies: plants; animals; the human body (brain and nerves, muscles, the passions, the external senses and vision, breathing, the heart and blood, digestion).

**Wolff (Halle 1725; Physiologie, Frankfurt and Leipzig 1725).** The *Physik* has four parts:
- bodies and their properties in general (3 chapters);
- the structure of the world: the bodies of the world, the sun, the planets, the fixed stars and comets, the system of the world (6 chapters);
- the state of the earth: the earth, air, wind, the seasons, vapours and mists, dew, rain, snow and hail, the rainbow and parhelia, lightning and thunder, the waters, the things in the earth (10 chapters);
- plants, animals and man, with generation, life and death.

The *Physiologie* covers the parts of men and animals (nutrition, the preservation of life, sensation, generation, motion), then plants (root, stem, leaves, flowers and seed). The OCR is of Fraktur and poor, so chapter numbers within part I are not settled.

**Aler (Cologne, vol. 2 1715, vol. 3 1724).**
- Physica universalis:
  - tract. I, the natural body (prime matter, substantial form, union and composite, the natural; with nature and art, whether art can make true gold, illicit and natural magic);
  - tract. II, the causes (five disputations);
  - tract. III, properties and effects (motion, the infinite, place, the void and time).
- Physica particularis:
  - tract. I, the world (one or many, eternal or not) and the heavens (orbs, solid or fluid, movers);
  - tract. II, the terrestrial world (the system of the universe, the first qualities and the elements, fire and fiery meteors, thunder; the earth and earthquakes; watery meteors; the air, winds and the rainbow; stones, the magnet and metals; generation and corruption).
- De anima: the soul in general, the vegetative, sensitive and rational souls.

**Rohault (London 1723).** The parts and chapters of the *Traité*, read for France c. 1675, so the 1675 sections are reused. John Clarke's translation adds Samuel Clarke's notes, which correct the Cartesian text from Newton. Entries code the notes as positions of the same text where they differ from it, marked as Clarke's.

## The proposed topic list (27)

The 25 topics of c. 1675 are carried forward (clause 14b), and two new ones come from the courses' divisions:
- **gravity**, with a chapter of its own in Pourchot and a passage in Wolff (the 1775 and 1875 id);
- **sound**, with a chapter of its own in Pourchot and Rohault (the 1875 id).

These narrow the 1675 motion and senses topics, which held them c. 1675. Magic stays: Aler has headed passages on it, and the other cells are to be checked. A blank there would be a finding.
