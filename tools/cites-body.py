"""Citation helper added with the 1675 human body entry (2026-12-09). To be moved into tools/cites.py in the merge pass.

Offset read from the page images:
- Rohault, Traite de physique, Paris 1675, vol. 2 (MDZ bsb10131889), Part IV, 'Du corps anime': canvas = page + 8
  for pp. 345-422 (checked on the images at pp. 370-371, 373-374, 378-381, 386, 389-390, 398-399, 403, 406, 413-415
  and 421; p. 422 from the OCR running head). tools/cites.py RO2 gives + 4, which holds for pp. 140-282 only.
"""
MDZ = "https://www.digitale-sammlungen.de/en/view/"

def _first(page):
    return int(str(page).replace("–", "-").split("-")[0].split(",")[0])

def RO4(page, rf="unknown", section=None):  # Rohault vol. 2, Part IV: canvas = page + 8 (pp. 345-422)
    p = _first(page)
    if not 345 <= p <= 422:
        raise ValueError(f"RO4: p. {p} outside the checked range 345-422")
    c = {"vol": "2", "page": str(page), "url": f"{MDZ}bsb10131889?page={p + 8}", "read_from": rf}
    if section: c["section"] = section
    return c
