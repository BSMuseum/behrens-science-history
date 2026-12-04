"""Citation helpers added with the 1675 generation entry (2026-12-04). To be moved into tools/cites.py in the merge pass.

Offsets read from the page images:
- Sennert, Epitome naturalis scientiae, Oxford 1664 (IA, Early English Books scan): /page/n = page + 11 up to p. 200,
  + 12 from p. 201 (a folding plate of the winds, "pag. 261", is bound in at n212). Checked at pp. 200, 201, 203, 208,
  213, 215, 219, 223 and 224.
- Goudin t. 3, Cologne 1681 (MDZ bsb11110404), physics part 3: canvas = page + 24 for pp. 156-246 (checked at pp. 157,
  158, 171, 177, 190, 201, 204, 208, 212, 215 and 222). tools/cites.py GO2 gives + 26 above p. 134, which is wrong here.
"""
IA = "https://archive.org/details/"
MDZ = "https://www.digitale-sammlungen.de/en/view/"
SENNERT_IA = "bim_early-english-books-1641-1700_danielis-sennerti-ultras_sennert-daniel_1664"

def _first(page):
    return int(str(page).replace("–", "-").split("-")[0].split(",")[0])

def SE(page, rf="unknown", section=None):  # Sennert, Epitome naturalis scientiae, Oxford 1664; /page/n = page + 11 (to p. 200), + 12 (pp. 201-236)
    p = _first(page)
    if not 198 <= p <= 236:
        raise ValueError(f"SE: p. {p} outside the checked range 198-236")
    c = {"page": str(page), "url": f"{IA}{SENNERT_IA}/page/n{p + (11 if p <= 200 else 12)}/mode/1up", "read_from": rf}
    if section: c["section"] = section
    return c

def GO3(page, rf="unknown", section=None):  # Goudin t. 3, physics part 3: canvas = page + 24 (pp. 156-246)
    p = _first(page)
    if not 156 <= p <= 246:
        raise ValueError(f"GO3: p. {p} outside the checked range 156-246")
    c = {"page": str(page), "url": f"{MDZ}bsb11110404?page={p + 24}", "read_from": rf}
    if section: c["section"] = section
    return c
