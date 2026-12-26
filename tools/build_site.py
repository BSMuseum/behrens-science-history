"""Build the static site into _site/ (or the folder given as the first argument).

Usage: python3 -I tools/build_site.py [<out>] [--scans=<host>]

  _site/index.html                  site/front.html
  _site/img/                        site/img/
  _site/c-<year>/index.html         one page per snapshot: site/templates/year.html filled with
                                    site/templates/style.css, entries/<year>/home.html, then the
                                    entries in the order site/pages.json gives, and the router
  _site/c-<year>/claims/<id>.json   each entry's claims file, for download
  _site/data/*.json                 the registries
  _site/scan/<item>/<n>/index.html  one page per saved scan page, when site/scans.json names the
                                    host of the images (or --scans=<host> is given, for a preview);
                                    links in the entries then open these pages instead of the
                                    library's. With no host the links are left as they are.
                                    See docs/scan-archive.md

site/pages.json lists, per snapshot, the page title, the order of the entries and each entry's
browser-tab title. An entry fragment is an <article class="view" id="v-<topic>"> block.
A fragment not yet listed in pages.json is built after the listed ones, titled from its <h1>.
"""
import html as H, importlib.util, json, os, re, shutil, sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()

def js_obj(d):
    # a JSON object literal, which is valid JavaScript: titles may hold apostrophes
    # ("The Elements and the Chemists' Principles"), which broke the single-quoted literal
    # this used to write and with it the whole router; "</" is escaped so that no title can
    # close the <script> element
    return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")

def load_scans():
    spec = importlib.util.spec_from_file_location("scans", os.path.join(ROOT, "tools", "scans.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

RIGHTS = {
    "https://rightsstatements.org/vocab/NoC-NC/1.0/": "No copyright, non-commercial use only",
    "http://creativecommons.org/publicdomain/mark/1.0/": "Public domain",
    "https://creativecommons.org/publicdomain/mark/1.0/": "Public domain",
    "https://creativecommons.org/licenses/by/4.0/": "CC BY 4.0",
    "NOT_IN_COPYRIGHT": "Not in copyright",
}

class Scans:
    """The saved scan pages: swaps the links in the entries and writes a page for each image."""
    def __init__(self, host):
        self.host, self.lib, self.ms, self.pages, self.items = host.rstrip("/"), load_scans(), {}, {}, {}
        self.ms = self.lib.manifests()
        for m in self.ms.values():
            self.pages.update(m["pages"])
            for i, v in m["items"].items():
                base = next((x["item"] for x in m["manual"] if x.get("item") and any(k.rsplit("/", 1)[0] == i for k in x["pages"])), i)
                self.items[i] = {**v, "base": base}
        self.texts = {s["id"]: t for t in json.loads(read("data", "texts.json"))["texts"] for s in t.get("scans", []) if s.get("id")}
        self.swapped = 0

    def swap(self, frag, entry):
        manual = self.ms.get(entry, {}).get("manual", [])
        def one(m):
            url, label = H.unescape(m.group(1)), self.lib.label_of(m.group(2))
            k = self.lib.key_of(url) or next((x["links"][label] for x in manual if x["url"] == url and label in x["links"]), None)
            if k not in self.pages:
                return m.group(0)
            self.swapped += 1
            a, b = m.span(1)
            return m.group(0)[:a - m.start()] + f"../scan/{quote(k)}/" + m.group(0)[b - m.start():]
        return self.lib.LINK.sub(one, frag)

    def write(self, out, style):
        shell = read("site", "templates", "scan.html")
        by_item = {}
        for k in self.pages:
            item, n = self.lib.split(k)
            by_item.setdefault(item, []).append(n)
        for item, ns in by_item.items():
            ns.sort()
            it = self.items[item]
            t = self.texts.get(it["base"])
            book = (f'{t["author"]["name"]}, {t["title"]} ({t["place"]}, {t["year"]})' if t else item)
            for j, n in enumerate(ns):
                p = self.pages[f"{item}/{n}"]
                where = f'p. {p["printed"]}' if p["printed"] else f"image {n}"
                nav = []
                for step, word in ((-1, "Previous saved page"), (1, "Next saved page")):
                    if 0 <= j + step < len(ns):
                        q = self.pages[f"{item}/{ns[j + step]}"]["printed"]
                        nav.append(f'<a href="../{ns[j + step]}/">{word}{f" (p. {q})" if q else ""}</a>')
                r = RIGHTS.get(it["rights"], it["rights"])
                r = f'<a href="{H.escape(it["rights"])}">{H.escape(r)}</a>' if it["rights"].startswith("http") else H.escape(r)
                fill = {
                    "title": H.escape(f"{where}, {book}"), "heading": H.escape(f"{book}, {where}"), "alt": H.escape(f"{where}, {book}", quote=True),
                    "source": f'Copy kept by Behrens Science History. <a href="{H.escape(p["source"])}">Open this page at the library that scanned it</a>.',
                    "nav": "".join(nav), "image": H.escape(f"{self.host}/{quote(item)}/{n}.jpg"),
                    "width": str(p["width"]), "height": str(p["height"]), "sha256": p["sha256"], "style": style,
                    "rights": f"Rights stated by the source: {r}. The project’s CC BY licence covers its text and data, not this image.",
                }
                d = os.path.join(out, "scan", item, str(n))
                os.makedirs(d)
                with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
                    f.write(re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m.group(1)], shell))
        print(f"scans: {len(self.pages)} pages written, {self.swapped} links swapped")

def build(out, host=None):
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    open(os.path.join(out, ".nojekyll"), "w").close()
    shutil.copy(os.path.join(ROOT, "site", "front.html"), os.path.join(out, "index.html"))
    shutil.copytree(os.path.join(ROOT, "site", "img"), os.path.join(out, "img"))
    os.makedirs(os.path.join(out, "data"))
    for f in ("questions.json", "texts.json", "snapshots.json"):
        shutil.copy(os.path.join(ROOT, "data", f), os.path.join(out, "data", f))

    pages = json.loads(read("site", "pages.json"))
    shell = read("site", "templates", "year.html")
    style = read("site", "templates", "style.css")
    router = read("site", "templates", "router.js")
    problems = []
    host = host or json.loads(read("site", "scans.json"))["host"]
    scans = Scans(host) if host else None
    for snap, P in pages.items():
        parts = [read("entries", snap, "home.html")]
        for t in P["order"]:
            frag = read("entries", snap, f"{t}.html")
            if not frag.startswith(f'<article class="view" id="v-{t}">'):
                problems.append(f"entries/{snap}/{t}.html does not open with its article tag")
            parts.append(frag)
            if t not in P["titles"]:
                problems.append(f"site/pages.json: no title for {snap} {t}")
        on_disk = {f[:-5] for f in os.listdir(os.path.join(ROOT, "entries", snap)) if f.endswith(".html")} - {"home"}
        for t in sorted(on_disk - set(P["order"])):
            # a new entry from an entry branch: shown after the listed ones until the merge
            # tab adds it to site/pages.json and to the home view
            frag = read("entries", snap, f"{t}.html")
            if not frag.startswith(f'<article class="view" id="v-{t}">'):
                problems.append(f"entries/{snap}/{t}.html does not open with its article tag")
            h1 = re.search(r"<h1>(.*?)</h1>", frag, re.S)
            P["titles"][t] = (re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else t) + f" c. {snap}"
            parts.append(frag)
            print(f"note: entries/{snap}/{t}.html is not in site/pages.json; built with the tab title '{P['titles'][t]}'")
        if scans:
            topics = ["home"] + P["order"] + sorted(on_disk - set(P["order"]))
            parts = [scans.swap(p, f"{snap}-{t}") for t, p in zip(topics, parts)]
        views = {"home": "v-home", **{t: f"v-{t}" for t in P["titles"]}}
        titles = {"home": P["page_title"], **P["titles"]}
        script = router.replace("__VIEWS__", js_obj(views)).replace("__TITLES__", js_obj(titles))
        html = (shell.replace("{{title}}", P["page_title"]).replace("{{style}}", style)
                     .replace("{{script}}", script).replace("{{body}}", "\n".join(parts)))
        # every id once per page: the router finds an id's entry with getElementById, so an id
        # used in two entries (two topics with the same section prefix) opens the wrong one
        seen = {}
        for m in re.finditer(r'\bid="([^"]+)"', html):
            seen[m.group(1)] = seen.get(m.group(1), 0) + 1
        dups = sorted(k for k, v in seen.items() if v > 1)
        if dups:
            problems.append(f"c-{snap}: ids used more than once: {', '.join(dups[:12])}")
        for k, v in views.items():
            if seen.get(v) != 1:
                problems.append(f"c-{snap}: view {v} for #{k} not found once")
        d = os.path.join(out, f"c-{snap}")
        os.makedirs(os.path.join(d, "claims"))
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)
        for t in P["order"]:
            src = os.path.join(ROOT, "claims", f"{snap}-{t}.json")
            if os.path.exists(src):
                shutil.copy(src, os.path.join(d, "claims", f"{snap}-{t}.json"))
            else:
                problems.append(f"claims/{snap}-{t}.json missing")
    if scans:
        scans.write(out, style)
    for p in problems:
        print("ERROR", p)
    print(f"built {out}: {len(pages)} snapshot pages; {len(problems)} problems")
    return 1 if problems else 0

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--scans=")]
    host = next((a[8:] for a in sys.argv[1:] if a.startswith("--scans=")), None)
    sys.exit(build(args[0] if args else os.path.join(ROOT, "_site"), host))
