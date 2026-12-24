"""Citation helpers for the c. 1625 texts, first used by 1625-place-void-time. To be folded into tools/cites.py.
Offsets were read from the page images (ranges in proposals/1625-place-void-time.json)."""
GAL = "https://gallica.bnf.fr/ark:/12148/"
MDZ = "https://www.digitale-sammlungen.de/en/view/"
IA = "https://archive.org/details/"

def _first(page):
    return int(str(page).replace("–", "-").split("-")[0].split(",")[0])

def _cite(page, url, rf, section):
    c = {"page": str(page), "url": url, "read_from": rf}
    if section: c["section"] = section
    return c

# Dupleix, La Physique, Paris 1626 (Gallica bpt6k8703723n): view = page + 72 (PDF page = page + 74, checked pp. 157-215)
def DX(page, rf="unknown", section=None):
    return _cite(page, f"{GAL}bpt6k8703723n/f{_first(page) + 72}.item", rf, section)

# Magirus, Physiologiae peripateticae libri sex, Frankfurt 1624 (SLUB 469504943): image = page + 4 (pp. 91-156)
def MG(page, rf="unknown", section=None):
    return _cite(page, f"https://digital.slub-dresden.de/id469504943/{_first(page) + 4}", rf, section)

# Coimbra, Physics, Cologne 1625, numbered by columns, two to a canvas. Part 1 (Books I-III), MDZ bsb10215611:
# cols. 507-530 at canvases 262-273. Part 2 (Books IV-VIII), MDZ bsb10482395: cols. 23-142 at canvases 28-87;
# cols. 223-234 at 130-135; cols. 511-520 at 280-284. Canvas 42 is misnumbered 52-53 (for 51-52).
CO1 = [(507, 530, 262, 507)]
CO2 = [(23, 50, 28, 23), (52, 52, 42, 52), (55, 142, 44, 55), (223, 234, 130, 223), (511, 520, 280, 511)]
def _col(name, col, ranges):
    for lo, hi, canvas, base in ranges:
        if lo <= col <= hi: return canvas + (col - base) // 2
    raise ValueError(f"{name}: no canvas recorded for col. {col}; read the image and add the range")
def COA(col, rf="unknown", section=None):  # part 1
    return _cite(col, f"{MDZ}bsb10215611?page={_col('COA', _first(col), CO1)}", rf, section)
def COB(col, rf="unknown", section=None):  # part 2
    return _cite(col, f"{MDZ}bsb10482395?page={_col('COB', _first(col), CO2)}", rf, section)

# Scheibler, Philosophia compendiosa, 4th ed., Oxford 1628 (IA): /page/n = page - 1 (pp. 25-39)
def SB(page, rf="unknown", section=None):
    return _cite(page, f"{IA}bim_early-english-books-1475-1640_philosophia-compendiosa-_scheibler-christoph_1628/page/n{_first(page) - 1}/mode/1up", rf, section)

# Scribonius, Englished by Widdowes, London 1621 (IA b30337483): /page/n = page + 11 (pp. 1-3)
def SW(page, rf="unknown", section=None):
    return _cite(page, f"{IA}b30337483/page/n{_first(page) + 11}/mode/1up", rf, section)
