# The scan archive

Every claim is linked to a scan on a library's server. If the library moves or withdraws the scan, the citation can no longer be checked. The project therefore keeps its own copy of each cited page.

Status, 2026-12-25: a pilot on one entry, `1775-electricity`. No host for the images has been chosen, so the public site still links to the libraries.

## How it works

- `scans/<snapshot>-<topic>.json` lists every page the entry cites: the library's page, the image it was copied from, the printed page number, size, SHA-256 and the rights the library states.
- The images are not in the repository. `tools/scans.py` saves them in `_scans/`, which git ignores, and they are published from separate storage.
- `site/scans.json` holds the address of that storage. When it is set, `tools/build_site.py` writes a page for each image at `scan/<item>/<n>/` and points the entries' links there. Each of those pages links back to the library.
- **Citations do not change.** Claims files and entries keep the library's link, which records where the page was read. Moving the images to another host means changing one line.
- A cited page with no saved copy keeps its library link.

Cited ranges are saved whole, including unnumbered plates between the pages.

## Commands

```
python3 -I tools/scans.py fetch 1775-electricity    # save the pages, write the manifest
python3 -I tools/scans.py check --files             # every cited page saved, every checksum right
python3 -I tools/scans.py check --live              # the same for the hosted copies
```

To see the result before there is a host, serve the images locally:

```
python3 -I tools/build_site.py _site --scans=/_scans
ln -s ../_scans _site/_scans && python3 -m http.server -d _site
```

## Links that name no page

Some citations open a whole volume or set (all of those to the 1771 *Britannica*, for example). `fetch` reports them as errors. Find the page, then add it by hand to the manifest's `manual` list, as in `scans/1775-electricity.json`: `links` maps the citation's page, or the link's text in the entry without its siglum, to a saved page. `fetch` keeps the list when it is run again.

## Libraries

`tools/scans.py` can copy from the Munich Digitization Center and the Internet Archive. Dresden, Gallica, Vienna and Hannover are not handled yet. Gallica refuses automated requests from the cloud workspace, so its pages have to be downloaded by hand.

## Rights

The scans are not covered by the project's CC BY licence. Each scan page shows the terms its source states; most Munich volumes are marked "No copyright, non-commercial use only".

## Not done yet

- Storage for the images, and its address in `site/scans.json`.
- The other entries and libraries.
- Full copies of the volumes, for context around a cited page.
- A checker rule that a new entry must have a saved copy of every page it cites. This changes the research plan's files and is Bruce's decision.
