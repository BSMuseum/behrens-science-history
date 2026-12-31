# Behrens Science History Project

What European students were taught about nature, snapshot by snapshot from 1500 to 1900, in the period's own terms, from the most-printed teaching texts of each region, with every claim cited to a page scan.

**Site:** https://history.bsmuseum.org/

A project of the [Behrens Science Museum](https://bsmuseum.org/), compiled by Bruce Behrens with Anthropic's Claude. Corrections are welcome through the museum's [contact page](https://bsmuseum.org/contact/) or as an issue here.

## Supporting the project

What limits the pace of the work is compute time. You can help by reporting errors (an issue here, or the [contact page](https://bsmuseum.org/contact/)), by contributing Claude time to write or check an entry (see [`CONTRIBUTING.md`](CONTRIBUTING.md)), or by funding compute time. A crowdfunding campaign is being set up; until it opens, use the contact page. The museum is not a nonprofit, so contributions are not tax-deductible. Details on the [site](https://history.bsmuseum.org/#support).

## Scope and plan

Seventeen snapshot dates, every twenty-five years from 1500 to 1900, in nine phases. The phases are in order of priority: we work down the list as far as funding and the method allow, and the later phases may change. Phases 1-6 use four regions (France, the Protestant and Catholic German lands, the British Isles); Phases 7 and 8 add the other three.

1. **Natural philosophy and natural history.** Under way. The first series, and the first milestone, is natural philosophy at c. 1575, c. 1675 and c. 1775.
2. **Scientific method and its assumptions.** Planned, to run alongside Phase 1.
3. **Medicine.** Planned.
4. **Chemistry and alchemy.** Planned.
5. **Mixed mathematics.** Planned.
6. **Sacred chronology and prophecy.** Planned.
7. **The Low Countries.** The subjects done by then, for the Low Countries. Planned.
8. **Italy and Iberia.** The same, for these two regions. Planned.
9. **Before printing.** Snapshots at 1250, 1300, 1350, 1400 and 1450 on the same subjects. Planned, last.

## What a snapshot is

Each snapshot takes the courses most often printed in each region in the decades around its date, chosen by a written rule (rule R1, in [`claims/README.md`](claims/README.md)) applied the same way every time. It takes its topics from those courses' own tables of contents, not from a modern list, and reports what the texts taught, where they disagreed, and the reasons they gave. The product is taught consensus, not discovery: journals are used only to date when an idea entered or left the textbooks.

Every entry has two forms: a page on the site, and a claims file that records each text's position on each question in a machine-readable form. The questions are worded so they can be put in the same words to a text of any period ("What is light?", "Why do heavy bodies fall?", "Does the earth move?"), which is what lets the snapshots be compared.

## Status

- **c. 1875**, natural philosophy, now taught as physics: all 17 topics published, from the four physics courses (Langlebert, Paris; Koppe, Essen; Münch, Freiburg; Ganot in Atkinson's translation, London) and, for the topics physics no longer treats, the region's most-reprinted text in the field that does (school astronomies, chemistries, geologies and psychologies). The system of the world lacks Dufailly. Claims not yet independently verified.
- **c. 1825**, natural philosophy: all 15 topics published, from the four physics courses (Despretz, Paris; Fischer, Berlin; Baumgartner, Vienna; Playfair, Edinburgh) and, for the eight topics where a course has no section, the region's most-reprinted text that treats them (Thenard, Francoeur and d'Aubuisson; Mayer; Henry, Ferguson in Brewster's edition, and Bakewell). Claims not yet independently verified.
- **c. 1725**, natural philosophy: all 27 topics published, one course per region (Pourchot, Lyon; Wolff, Halle; Aler, Cologne; Rohault in Clarke's edition, London). Claims not yet independently verified.
- **c. 1775**, natural philosophy: all 13 topics published, one text per region (Biwald, Graz; Erxleben, Göttingen; Nollet, Paris; Ferguson or Martin, London). One entry (gravity) has had a verification run; the rest are not yet independently verified.
- **c. 1675**, natural philosophy: all 25 topics published, one text per region (Rohault, Paris; Sperling, Wittenberg; Goudin, Cologne; Le Grand, London, with Sennert for generation). One entry (light and colours) has had a verification run; the rest are not yet independently verified.
- **c. 1650**, natural philosophy: all 27 topics published, one course per region (Marandé, Lyon; Sperling, Wittenberg; Philip of the Holy Trinity, Cologne; White, London), with Scharf for God and the angels and Sennert for the influence of the stars, minerals, and chance. Claims not yet independently verified.
- **c. 1625**, natural philosophy: all 26 topics published, one course per region (Dupleix, Paris; Magirus, Marburg; the Coimbra Jesuits, Cologne; Scheibler, Oxford), with Scribonius in Widdowes's English for the influence of the stars and Eustachius for stones and the humours. Claims not yet independently verified.
- **c. 1575**, natural philosophy: all 17 topics published, one course per region (Titelmans, Lyon; Melanchthon, Wittenberg; Toledo, Cologne; Soto, Salamanca, or Valerius, Antwerp, in place of the British Isles), with the authors’ companion works for the soul and Liebler’s Epitome for meteors. Claims not yet independently verified.

The plan and its decisions are in [`docs/charter.md`](docs/charter.md); the minimum viable product (three snapshots of natural philosophy) in [`docs/mvp-plan.md`](docs/mvp-plan.md).

## The repository

```
data/          registries: questions.json (the persistent questions and their answer codes),
               texts.json (every text chosen or read, with edition counts and scans),
               snapshots.json (the grid, the regions, each snapshot's texts and topics)
claims/        one claims file per entry, <snapshot>-<topic>.json; README.md gives the format
               and rule R1; british-texts.md and 1675-plan.md are working records
entries/       the prose of each entry as an HTML fragment, entries/<snapshot>/<topic>.html,
               and each snapshot's home view, entries/<snapshot>/home.html
site/          front page, title-page images, the year-page template, style and router, and
               pages.json (each year page's entry order and tab titles)
proposals/     changes to the registries proposed by entry branches, waiting to be folded in
tools/         check_claims.py, build_site.py, fold_proposals.py, cites.py (citation helpers),
               verify_setup.py, verify_packet.py, score_verification.py (the verification pass),
               core_gaps.py (open core questions), book_search.py (searches the books' machine-read text)
docs/          charter, plans, method tests
```

## Checking and building

Python 3, no packages needed.

```
python3 -I tools/check_claims.py          # claims files against the registries; must report 0 errors
python3 -I tools/check_claims.py --urls   # also fetches every cited scan URL (slow)
python3 -I tools/build_site.py            # builds the site into _site/
```

GitHub runs the first and third on every pull request, checks the scan URLs weekly, and rebuilds the site on every push to `main`.

To contribute an entry, see [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Licence and citation

Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use them for anything, including commercially, as long as you credit the project: *Behrens Science History, Behrens Science Museum, https://history.bsmuseum.org/*. GitHub's "Cite this repository" button gives the same in standard formats (from [`CITATION.cff`](CITATION.cff)). The code in `tools/` is MIT-licensed. Details in [`LICENSE`](LICENSE).

## Scans

Title pages, frontispieces and every cited page come from public scans at the Internet Archive and the Bayerische Staatsbibliothek, Munich (digitale-sammlungen.de). Each image and citation links to its scan.
