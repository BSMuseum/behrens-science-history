"""Citation helpers shared by the claims builders. Offsets as used by the published site."""
MDZ = "https://www.digitale-sammlungen.de/en/view/"
IA = "https://archive.org/details/"

def _first(page):
    return int(str(page).replace("–", "-").split("-")[0].split(",")[0])

def B(page, rf="unknown", section=None):  # Biwald, Physica generalis 1769
    c = {"page": str(page), "url": f"{MDZ}bsb10130800?page={_first(page) + 22}", "read_from": rf}
    if section: c["section"] = section
    return c

def BP(page, rf="unknown", section=None):  # Biwald, Physica particularis 1768
    c = {"page": str(page), "url": f"{MDZ}bsb10130796?page={_first(page) + 10}", "read_from": rf}
    if section: c["section"] = section
    return c

def E(page, leaf, rf="unknown", section=None):  # Erxleben 1772; leaf given explicitly (offsets drift)
    c = {"page": str(page), "url": f"{IA}anfangsgrndeder00lautgoog/page/n{leaf}/mode/1up", "read_from": rf}
    if section: c["section"] = section
    return c

def EN(page, rf="unknown", section=None, canvas=None):  # Erxleben, Anfangsgruende der Naturgeschichte, 2nd ed. 1773 (MDZ bsb10075646); canvas = page + 44
    c = {"page": str(page), "url": f"{MDZ}bsb10075646?page={canvas if canvas else _first(page) + 44}", "read_from": rf,
         "work": "Anfangsgründe der Naturgeschichte (1773)"}
    if section: c["section"] = section
    return c

def PA(vol, page, rf="unknown", section=None):  # Para du Phanjas, Theorie des etres sensibles, Paris 1772; IA /page/n = page + 85 (t. 1), page + 9 (t. 2)
    off = {1: 85, 2: 9}[vol]
    c = {"vol": str(vol), "page": str(page), "url": f"{IA}b30539584_000{vol}/page/n{_first(page) + off}/mode/1up", "read_from": rf}
    if section: c["section"] = section
    return c

def N(vol, page, leaf, rf="unknown"):  # Nollet, Lecons; leaf given explicitly
    c = {"page": str(page), "url": f"{IA}CHEPFL_LIPR_AXA5_0{vol}/page/n{leaf}/mode/1up", "read_from": rf}
    if vol != 1: c["vol"] = str(vol)
    return c

def S(page, leaf, rf="unknown"):  # Sigaud de la Fond, Traite de l'electricite 1776; leaf = page + 35, preliminaries roman + 5
    return {"page": str(page), "url": f"{IA}b33001674/page/n{leaf}/mode/1up", "read_from": rf}

EBFILES = {"i": "Volume 1, A-B", "ii": "Volume 2, C-L", "iii": "Volume 3, M-Z"}
def EB(vol, page, leaf=None, rf="unknown", entry=None):
    c = {"vol": vol, "page": str(page), "url": f"{IA}1771EncyclopediaBritannicaNLS", "read_from": rf}
    if leaf: c["scan"] = {"file": EBFILES[vol], "leaf": leaf}
    if entry: c["entry"] = entry
    return c

def P(name, dates, role, note=None):
    p = {"name": name, "dates": dates, "role": role}
    if note: p["note"] = note
    return p

def R(kind, detail=None):
    r = {"kind": kind}
    if detail: r["detail"] = detail
    return r

def conf(level, printed=None, translation=None, note=None):
    c = {"level": level}
    if printed is not None: c["printed"] = printed
    if translation: c["translation"] = translation
    if note: c["note"] = note
    return c

def quote(lang, orig, tr=None, note=None):
    q = {"lang": lang, "orig": orig, "from_image": True}
    if tr: q["tr"] = tr
    if note: q["note"] = note
    return q

class Claims:
    def __init__(self, entry):
        self.entry, self.items, self.n = entry, [], 0
    def add(self, question, text, stance, part, statement, answer=None, between=None, confidence=None,
            reasons=None, persons=None, cites=None, quote=None):
        self.n += 1
        c = {"id": f"{self.entry}-{self.n:03d}", "question": question, "text": text}
        if answer: c["answer"] = answer
        c["stance"] = stance
        if between: c["between"] = between
        c["part"] = part
        c["statement"] = statement
        if confidence: c["confidence"] = confidence
        elif stance not in ("not_found", "not_taken_up", "declines"): c["confidence"] = {"level": "asserted"}
        if reasons: c["reasons"] = reasons
        if persons: c["persons"] = persons
        if cites: c["cites"] = cites
        if quote: c["quote"] = quote
        self.items.append(c)

def M(page, leaf, rf="unknown", section=None):  # Martin, The Philosophical Grammar, London 1778 (IA bim_..._martin-benjamin_1778); /page/n = leaf; leaf = page + 11 at pp. 35-58, + 25 at pp. 103-116, + 47 at pp. 197-202, + 57 at pp. 238-257, + 65 at p. 291
    c = {"page": str(page), "url": f"{IA}bim_eighteenth-century_the-philosophical-gramma_martin-benjamin_1778/page/n{leaf}/mode/1up", "read_from": rf}
    if section: c["section"] = section
    return c

# c. 1675 texts. Offsets read from the page images by the 1675 entries (2026-11-22 to 2026-12-10; the merge pass of
# 2026-12-10 gathered the ranges the entries reported). Each helper raises outside its checked ranges rather than guess:
# for a page outside them, read the page image and add the range here. Details are in data/texts.json, scans[].offset.

def _ranged(name, p, ranges):
    off = next((o for lo, hi, o in ranges if lo <= p <= hi), None)
    if off is None:
        raise ValueError(f"{name}: no offset recorded for p. {p}; read the image and add the range to tools/cites.py")
    return p + off

def _cite(page, url, rf, section, vol=None):
    c = {"page": str(page), "url": url, "read_from": rf}
    if vol: c = {"vol": vol, **c}
    if section: c["section"] = section
    return c

# Rohault, Traite de physique, Paris 1675, vol. 1 (MDZ bsb10131888): canvas = page + 40 (pp. 29-397); two plates at
# canvases 438-439, then + 42 (pp. 398-418).
ROHAULT1 = [(29, 397, 40), (398, 418, 42)]
def RO(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10131888?page={_ranged('RO', _first(page), ROHAULT1)}", rf, section)

# Rohault vol. 2 (MDZ bsb10131889): canvas = page + 4 (pp. 3-295); canvases 300-301 inserted (a plate and a fragment
# of p. 297), so + 6 (pp. 296-343); Part IV, on the animate body, + 8 (pp. 345-422).
ROHAULT2 = [(3, 295, 4), (296, 343, 6), (345, 422, 8)]
def RO2(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10131889?page={_ranged('RO2', _first(page), ROHAULT2)}", rf, section, vol="2")
RO4 = RO2  # added with the human body entry (tools/cites-body.py, folded in 2026-12-10)

# Sperling, Institutiones physicae, Wittenberg 1664 (MDZ bsb11273836): canvas = page + 18 (pp. 27-1162). The scan
# repeats the last leaves: pp. 1155-1162 appear again 24 canvases on (e.g. p. 1158 at canvases 1176 and 1200, p. 1162
# at 1180 and 1204), so links at + 42 there (the world entry's) are also right.
SPERLING = [(27, 1162, 18)]
def SP(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb11273836?page={_ranged('SP', _first(page), SPERLING)}", rf, section)

# Goudin, Philosophia, Cologne 1681, t. 3 (MDZ bsb11110404): canvas = page + 12 (pp. 1-45); pp. 46-92 drift (running
# heads repeat and plates intervene: see texts.json), so give the canvas by hand there; + 20 (pp. 93-104); four plates
# at canvases 125-128, then + 24 (pp. 105-256); a folding plate of the winds at canvases 281-282, then + 26
# (pp. 257-602). GO2 and GO3 (tools/cites-generation.py, folded in 2026-12-10) are the same helper; GO2's old
# + 26 above p. 134 was wrong for pp. 135-256.
GOUDIN3 = [(1, 45, 12), (93, 104, 20), (105, 256, 24), (257, 602, 26)]
def GO(page, rf="unknown", section=None, canvas=None):
    n = canvas if canvas else _ranged("GO", _first(page), GOUDIN3)
    return _cite(page, f"{MDZ}bsb11110404?page={n}", rf, section)
GO2 = GO3 = GO

# Le Grand, Institutio philosophiae, London 1675 (IA bub_gb_hXF3IYaUJc4C): /page/n = page + 55 (Part II, pp. 90-92),
# + 59 (pp. 138-288), + 60 (pp. 289-586). The step lies between pp. 287 and 292 (taken at 289, as the system entry
# did); the IA page_numbers.json and the hOCR index give + 59 throughout, which is wrong from there on. p. 211 is
# missing from the scan (n270 repeats p. 203). LG2 is the same helper.
LEGRAND = [(90, 92, 55), (138, 288, 59), (289, 586, 60)]
def LG(page, rf="unknown", section=None):
    n = _ranged("LG", _first(page), LEGRAND)
    return _cite(page, f"{IA}bub_gb_hXF3IYaUJc4C/page/n{n}/mode/1up", rf, section)
LG2 = LG

# Sennert, Epitome naturalis scientiae, Oxford 1664 (IA, Early English Books scan): /page/n = page + 11 (to p. 200),
# + 12 (pp. 201-236; a folding plate of the winds bound in at n212). British text for generation c. 1675.
SENNERT_IA = "bim_early-english-books-1641-1700_danielis-sennerti-ultras_sennert-daniel_1664"
SENNERT = [(198, 200, 11), (201, 236, 12)]
def SE(page, rf="unknown", section=None):
    n = _ranged("SE", _first(page), SENNERT)
    return _cite(page, f"{IA}{SENNERT_IA}/page/n{n}/mode/1up", rf, section)

# Goudin t. 2 (physics part 1), Bologna 1686 (Longi), IA bub_gb_D2e2JGtx1rwC, read under R1 clause 6 in place of
# the Cologne 1681 t. 2 (not found). Added with the 1675 matter-form, causes, place-void-time and motion entries
# (2026-11-27; merged 2026-11-28). The /page/n index drifts and some leaves repeat (n29-n38 repeat pp. 20-29;
# others between pp. 275 and 282), so pages outside the checked ranges raise rather than guess.
# Checked on the images: n = page - 1 (pp. 21-29), + 9 (pp. 30-63), + 13 (pp. 85-103), + 17 (pp. 133-277),
# + 26 (pp. 282-290), + 25 (pp. 311-378).
GOUDIN2_LEAF = {9: 8, 21: 20, 22: 21, 23: 22, 24: 23, 25: 24, 26: 25, 27: 26, 28: 27, 29: 28, 78: 89}
GOUDIN2_RANGES = [(30, 63, 9), (85, 103, 13), (133, 277, 17), (282, 290, 26), (311, 378, 25)]

def GT(page, rf="unknown", section=None):  # Goudin t. 2, Bologna 1686
    p = _first(page)
    n = GOUDIN2_LEAF.get(p)
    if n is None:
        n = next((p + off for lo, hi, off in GOUDIN2_RANGES if lo <= p <= hi), None)
    if n is None:
        raise ValueError(f"Goudin t. 2: no leaf recorded for p. {p}")
    c = {"vol": "2", "page": str(page), "url": f"{IA}bub_gb_D2e2JGtx1rwC/page/n{n}/mode/1up", "read_from": rf}
    if section: c["section"] = section
    return c

# c. 1725 texts. Offsets read from the printed running heads on the page images, 2026-12-20 (every leaf in the
# ranges below was fetched and its page number read). The first 1725 entries (place-void-time, motion) had used
# + 26 and + 42, one leaf late throughout. Pages outside the checked ranges raise rather than guess.

# Pourchot, Institutiones philosophicae, 4th ed., Lyon 1733 (IA b30408064): /page/n = page + 25 throughout (ranges
# gathered from the 1725 entries, merge passes of 2026-12-23 and 2026-12-24).
POURCHOT = [(87, 186, 25), (208, 334, 25), (338, 372, 25), (393, 489, 25), (497, 501, 25), (771, 773, 25)]
def PO(page, rf="unknown", section=None):
    n = _ranged("PO", _first(page), POURCHOT)
    return _cite(page, f"{IA}b30408064/page/n{n}/mode/1up", rf, section)

# Rohault, System of Natural Philosophy, trans. John Clarke, with Samuel Clarke's notes, London 1723, vol. 1
# (IA b30535529_0001): /page/n = page + 41 (pp. 17-131, 151-168, 183-285).
ROHAULT_CLARKE1 = [(17, 131, 41), (151, 168, 41), (183, 285, 41)]
def RC(page, rf="unknown", section=None):
    n = _ranged("RC", _first(page), ROHAULT_CLARKE1)
    return _cite(page, f"{IA}b30535529_0001/page/n{n}/mode/1up", rf, section)

# The same, vol. 2, Parts II-IV (IA rohaultssystemn02clargoog): /page/n = page + 5 (pp. 3-17, 23, 40-242, 248-292). R2 is the
# same helper under the name some 1725 entries used.
ROHAULT_CLARKE2 = [(3, 17, 5), (23, 23, 5), (40, 242, 5), (248, 292, 5)]
def RC2(page, rf="unknown", section=None):
    n = _ranged("RC2", _first(page), ROHAULT_CLARKE2)
    return _cite(page, f"{IA}rohaultssystemn02clargoog/page/n{n}/mode/1up", rf, section, vol="2")
R2 = RC2

# Wolff, Vernuenfftige Gedancken von den Wuerckungen der Natur (Physik), 2nd ed., Halle 1725 (MDZ bsb11109183):
# canvas = page + 36, the same at every page checked from p. 1 to p. 748.
WOLFF_PHYSIK = [(1, 748, 36)]
def WP(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb11109183?page={_ranged('WP', _first(page), WOLFF_PHYSIK)}", rf, section)

def _work(c, work):
    c["work"] = work
    return c

# Wolff, Vernuenfftige Gedancken von Gott, der Welt und der Seele des Menschen (Metaphysik), 2nd ed., Halle 1722
# (MDZ bsb11274142): canvas = page + 36, checked at pages from p. 14 to p. 653.
WOLFF_METAPHYSIK = [(14, 653, 36)]
def WM(page, rf="unknown", section=None):
    return _work(_cite(page, f"{MDZ}bsb11274142?page={_ranged('WM', _first(page), WOLFF_METAPHYSIK)}", rf, section),
                 "Metaphysik (1722)")

# Wolff, Vernuenfftige Gedancken von den Absichten der natuerlichen Dinge, Halle 1724 (MDZ bsb00074477):
# canvas = page + 36, checked at pages from p. 2 to p. 496.
WOLFF_ABSICHTEN = [(2, 496, 36)]
def WT(page, rf="unknown", section=None):
    return _work(_cite(page, f"{MDZ}bsb00074477?page={_ranged('WT', _first(page), WOLFF_ABSICHTEN)}", rf, section),
                 "wolff-teleologie-1724")

# Aler, Philosophia tripartita, vol. 2, Physica, Cologne 1715 (MDZ bsb10008320): canvas = page + 12, the same at
# every page checked from p. 16 to p. 886.
ALER_PHYSICA = [(16, 886, 12)]
def AL(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10008320?page={_ranged('AL', _first(page), ALER_PHYSICA)}", rf, section)

# Aler, vol. 3, De anima, Cologne 1724 (MDZ bsb10008321): canvas = page + 14 (pp. 6-256).
ALER_ANIMA = [(6, 256, 14)]
def AA(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10008321?page={_ranged('AA', _first(page), ALER_ANIMA)}", rf, section)

# Wolff, Vernuenfftige Gedancken von dem Gebrauche der Theile (Physiologie), Frankfurt and Leipzig 1725 (MDZ
# bsb10044803): canvas = page + 40 (part I, pp. 1-16), + 42 (pp. 292-746, parts I and II). The step between was not located.
WOLFF_PHYSIOLOGIE = [(1, 16, 40), (292, 746, 42)]
def WG(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10044803?page={_ranged('WG', _first(page), WOLFF_PHYSIOLOGIE)}", rf, section)

# c. 1625 texts, folded in from tools/cites-place-1625.py and the proposals of all 26 entries (merge pass of 2026-12-24).
# Every 1625 link in claims/ fits these ranges. The Coimbra helpers take a column number; two columns share a canvas,
# and each helper adds the companion volume to the citation's "work", as the entries do.

# Dupleix, La Physique, Paris 1626 (Gallica bpt6k8703723n): view = page + 72, inferred (PDF page = page + 74, read).
DUPLEIX = [(8, 525, 72)]
def DX(page, rf="unknown", section=None):
    return _cite(page, f"https://gallica.bnf.fr/ark:/12148/bpt6k8703723n/f{_ranged('DX', _first(page), DUPLEIX)}.item", rf, section)

# Dupleix, Les causes de la veille et du sommeil, Paris 1626 (IA): /page/n = page + 39.
DUPLEIX_CAUSES = [(1, 188, 39)]
def DC(page, rf="unknown", section=None):
    return _work(_cite(page, f"{IA}hin-wel-all-00000484-002/page/n{_ranged('DC', _first(page), DUPLEIX_CAUSES)}/mode/1up", rf, section),
                 "dupleix-causes-1626")

# Magirus, Physiologiae peripateticae libri sex, Frankfurt 1624 (SLUB 469504943). A gathering is bound out of order.
MAGIRUS = [(4, 190, 4), (191, 206, 36), (207, 238, -12), (239, 846, 4)]
def MG(page, rf="unknown", section=None):
    return _cite(page, f"https://digital.slub-dresden.de/id469504943/{_ranged('MG', _first(page), MAGIRUS)}", rf, section)

# Coimbra commentaries, numbered by columns: canvas = (odd column of the pair + k) / 2.
def _column(name, scan, ranges, col, rf, section, work=None):
    odd = _first(col) - 1 + _first(col) % 2
    c = _cite(col, f"{MDZ}{scan}?page={_ranged(name, odd, ranges) // 2}", rf, section)
    return _work(c, work) if work else c
COIMBRA_PHYS1 = [(131, 529, 17)]  # Physics I-III, Cologne 1625
COIMBRA_PHYS2 = [(29, 141, 33), (161, 257, 37), (293, 457, 41), (479, 483, 45), (511, 523, 49)]  # Physics IV-VIII; the numbering slips
COIMBRA_COELO, COIMBRA_METEOR, COIMBRA_PARVA = [(5, 543, 17)], [(1, 141, 617)], [(1, 101, 781)]  # Cologne 1618, each from col. 1
COIMBRA_ANIMA = [(57, 669, 21)]  # Cologne 1629
def COA(col, rf="unknown", section=None): return _column("COA", "bsb10215611", COIMBRA_PHYS1, col, rf, section)
def COB(col, rf="unknown", section=None): return _column("COB", "bsb10482395", COIMBRA_PHYS2, col, rf, section)
def COC(col, rf="unknown", section=None): return _column("COC", "bsb10215631", COIMBRA_COELO, col, rf, section, "conimbricenses-coelo-1618")
def COM(col, rf="unknown", section=None): return _column("COM", "bsb10215631", COIMBRA_METEOR, col, rf, section, "conimbricenses-coelo-1618")
def COP(col, rf="unknown", section=None): return _column("COP", "bsb10215631", COIMBRA_PARVA, col, rf, section, "conimbricenses-coelo-1618")
def COD(col, rf="unknown", section=None): return _column("COD", "bsb10215654", COIMBRA_ANIMA, col, rf, section, "conimbricenses-anima-1629")

# Coimbra, De generatione et corruptione, Mainz 1600 (MDZ bsb11060650), numbered by pages: canvas = page + 20.
COIMBRA_GEN = [(42, 512, 20)]
def COG(page, rf="unknown", section=None):
    return _work(_cite(page, f"{MDZ}bsb11060650?page={_ranged('COG', _first(page), COIMBRA_GEN)}", rf, section),
                 "conimbricenses-generatione-1600")

# Eustachius a Sancto Paulo, Summa, part 3, Cologne 1620 (MDZ bsb10045710): the numbering skips pp. 190-191.
EUSTACHIUS = [(1, 5, 18), (153, 189, 24), (192, 216, 22)]
def EU(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10045710?page={_ranged('EU', _first(page), EUSTACHIUS)}", rf, section)

# Scheibler, Philosophia compendiosa, 4th ed., Oxford 1628 (IA). Pages 47 and 48 are printed twice: write the second as "47 bis".
SCHEIBLER = [(6, 48, -1), (49, 75, 1)]
def SB(page, rf="unknown", section=None):
    n = _first(str(page).split()[0]) + 1 if "bis" in str(page) else _ranged("SB", _first(page), SCHEIBLER)
    return _cite(page, f"{IA}bim_early-english-books-1475-1640_philosophia-compendiosa-_scheibler-christoph_1628/page/n{n}/mode/1up", rf, section)

# Scribonius, Naturall Philosophy, Englished by Widdowes, London 1621 (IA b30337483): /page/n = page + 11.
WIDDOWES = [(1, 48, 11)]
def SW(page, rf="unknown", section=None):
    return _cite(page, f"{IA}b30337483/page/n{_ranged('SW', _first(page), WIDDOWES)}/mode/1up", rf, section)

# c. 1650 texts, gathered from the links of all 27 entries (merge pass of 2026-12-27). Every 1650 link in claims/ fits
# these ranges, apart from Marandé's table (canvas 528), the second p. 48 of Philip's particular physics (canvas 52), White's
# p. 199, printed 201 (n216), and a page of Philip read in the Lyon printing of 1669. Pages missing from a scan are left out, so the helper raises there.

# Marandé, Abrégé curieux et familier, Lyon 1659 (MDZ bsb10046406). Missing: pp. 306-307, 310-311, 358-359, 414-415,
# 428-431, 454-455. Many page numbers are misprinted.
MARANDE = [(122, 229, -2), (230, 285, 0), (288, 305, -2), (308, 309, -4), (312, 357, -6), (360, 413, -8), (416, 427, -10),
           (432, 453, -14), (456, 519, -16)]
def MA(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10046406?page={_ranged('MA', _first(page), MARANDE)}", rf, section)

# Sperling, Synopsis physica, Wittenberg 1649 (MDZ bsb10132032): canvas = page + 16.
SPERLING_SYN = [(9, 274, 16)]
def SY(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10132032?page={_ranged('SY', _first(page), SPERLING_SYN)}", rf, section)

# Sperling, Institutiones physicae, Wittenberg 1649 (MDZ bsb10132030). The numbering jumps; pages 1119-1120 come twice,
# and the second pair is meant from p. 1120 on.
SPERLING_INST = [(28, 336, 24), (353, 495, 8), (497, 961, 10), (964, 980, 8), (1003, 1003, 6), (1076, 1119, 24), (1120, 1331, 26)]
def SI(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10132030?page={_ranged('SI', _first(page), SPERLING_INST)}", rf, section)

# Philip of the Holy Trinity, Summa philosophica, Cologne 1654-1655: Physics in common, vol. 1 (MDZ bsb10046589; siglum P)
# and Physics in particular, vol. 2 (bsb10046590; siglum P2), which are one text, and Metaphysics (bsb10046591).
# In vol. 2, pp. 47-48 come twice (write the second as "48 bis"),
# pp. 63-64, 253-254 and 573-574 are skipped in the numbering, and pp. 334-335 are missing.
PHILIP_COMMUNI, PHILIP_METAPHYSICA = [(394, 797, -370)], [(398, 471, 0)]
PHILIP_PARTICULARI = [(16, 48, 2), (49, 62, 4), (65, 252, 2), (255, 333, 0), (336, 336, -2), (337, 572, 0), (575, 660, -2)]
def PC(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10046589?page={_ranged('PC', _first(page), PHILIP_COMMUNI)}", rf, section, vol="1")
def PP(page, rf="unknown", section=None):
    n = _first(str(page).split()[0]) + 4 if "bis" in str(page) else _ranged("PP", _first(page), PHILIP_PARTICULARI)
    return _cite(page, f"{MDZ}bsb10046590?page={n}", rf, section, vol="2")
def PM(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb10046591?page={_ranged('PM', _first(page), PHILIP_METAPHYSICA)}", rf, section)

# Scharf, Pneumatica, 2nd ed., Wittenberg 1644 (MDZ bsb11273729): canvas = page + 20.
SCHARF_PNEUMATICA = [(3, 204, 20)]
def SF(page, rf="unknown", section=None):
    return _cite(page, f"{MDZ}bsb11273729?page={_ranged('SF', _first(page), SCHARF_PNEUMATICA)}", rf, section)

# White, Institutiones peripateticae, London 1647 (IA). Pages after 174 are misnumbered, so the later leaves are listed
# one by one. The appendix has its own page numbers: use WAP.
WHITE = [(10, 175, 17), (178, 179, 17), (180, 181, 13), (182, 183, 17), (184, 185, 13), (186, 187, 17), (188, 189, 13),
         (190, 191, 17), (192, 193, 13), (194, 195, 17), (196, 197, 13), (198, 198, 17), (200, 201, 13), (202, 215, 15)]
WHITE_APPENDIX = [(1, 55, 237)]
_WHITE_IA = f"{IA}bim_early-english-books-1641-1700_institutionum-peripateti_white-thomas-catholic_1647"
def WH(page, rf="unknown", section=None):
    return _cite(page, f"{_WHITE_IA}/page/n{_ranged('WH', _first(page), WHITE)}/mode/1up", rf, section)
def WAP(page, rf="unknown", section=None):
    return _work(_cite(page, f"{_WHITE_IA}/page/n{_ranged('WAP', _first(page), WHITE_APPENDIX)}/mode/1up", rf, section),
                 "Appendix theologica de origine mundi")

# Sennert, Epitome naturalis scientiae, Oxford 1653 (IA). Pages 207-208 are skipped in the numbering; the leaves between
# pp. 168 and 329 were not read for these entries.
SENNERT = [(1, 8, 11), (28, 167, 11), (187, 187, 13), (330, 396, 13)]
def SN(page, rf="unknown", section=None):
    return _cite(page, f"{IA}bim_early-english-books-1641-1700_danielis-sennerti-ultras_sennert-daniel_1653/page/n{_ranged('SN', _first(page), SENNERT)}/mode/1up", rf, section)

# Scheibler, Philosophia compendiosa, 7th ed., Oxford 1647 (IA): /page/n = page + 1.
SCHEIBLER_1647 = [(37, 52, 1)]
def SCO(page, rf="unknown", section=None):
    return _cite(page, f"{IA}bim_early-english-books-1641-1700_philosophia-compendiosa-_scheibler-christoph_1647/page/n{_ranged('SCO', _first(page), SCHEIBLER_1647)}/mode/1up", rf, section)
