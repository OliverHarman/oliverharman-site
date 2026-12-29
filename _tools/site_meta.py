"""Post-render step for search engines and AI tools (run by Quarto after every render).

1. Adds schema.org structured data (JSON-LD) to the pages that describe a person,
   a book, a report or an event: the home page (Person and WebSite), the two book
   pages (Book), the conference page (EventSeries) and each paper archive page
   (Report, built from the page's own citation_* tags).
2. Writes llms.txt at the site root, a plain-text guide to the site for AI tools
   (https://llmstxt.org), built from the rendered pages' titles and descriptions.
3. Gives every page a canonical address and makes the sitemap list the same addresses.

The facts below repeat what the pages say. When a page changes (a new edition, a
new ISBN, a new job title), change it here too. Pages held back from the live site
(the working papers page) are never listed.
"""
import html
import json
import os
import pathlib
import re

SITE = "https://www.oliverharman.me/"
OUT = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
PERSON_ID = SITE + "#person"
HELD_BACK = {"papers.html"}

PERSON_REF = {"@type": "Person", "@id": PERSON_ID, "name": "Oliver Harman", "url": SITE}
LSE = {"@type": "CollegeOrUniversity", "name": "London School of Economics and Political Science",
       "url": "https://www.lse.ac.uk/"}
WORLD_BANK = {"@type": "Organization", "name": "World Bank", "url": "https://www.worldbank.org/"}
GWU = {"@type": "CollegeOrUniversity", "name": "George Washington University", "url": "https://www.gwu.edu/"}
IGC = {"@type": "Organization", "name": "International Growth Centre", "url": "https://www.theigc.org/"}
CRESCENZI = {"@type": "Person", "name": "Riccardo Crescenzi",
             "url": "https://www.lse.ac.uk/geography-and-environment/people/academic-staff/riccardo-crescenzi"}

HOME = [
    {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": "Oliver Harman",
        "givenName": "Oliver",
        "familyName": "Harman",
        "url": SITE,
        "image": SITE + "assets/photos/research-portrait.jpg",
        "email": "mailto:o.harman@lse.ac.uk",
        "jobTitle": "Research Officer in Economic Geography and Spatial Economics",
        "description": ("Economic geographer and spatial economist working on decentralisation, "
                        "urbanisation and local public goods in Africa, and on global value chains "
                        "and regional development."),
        "worksFor": [
            LSE,
            {"@type": "Organization", "name": "Africa Urban Lab, African School of Economics",
             "url": "https://www.asezanzibar.com/africa-urban-lab"},
        ],
        "affiliation": [
            {"@type": "Organization", "name": "Centre for the Study of African Economies, University of Oxford",
             "url": "https://www.csae.ox.ac.uk/"},
            {"@type": "Organization", "name": "Blavatnik School of Government, University of Oxford",
             "url": "https://www.bsg.ox.ac.uk/"},
        ],
        "knowsAbout": [
            "Urban economics", "Regional economics", "Economic geography",
            "Political economy of development", "Decentralisation", "Urbanisation",
            "Local public goods", "Global value chains", "Foreign direct investment",
            "Sub-Saharan Africa", "South Asia",
        ],
        "sameAs": [
            "https://orcid.org/0000-0001-7459-1470",
            "https://scholar.google.com/citations?user=SLb3QHIAAAAJ",
            "https://www.linkedin.com/in/oharman/",
            "https://www.lse.ac.uk/people/oliver-harman",
            "https://www.theigc.org/people/oliver-harman",
        ],
    },
    {
        "@type": "WebSite",
        "@id": SITE + "#website",
        "url": SITE,
        "name": "Oliver Harman",
        "inLanguage": "en-GB",
        "author": {"@id": PERSON_ID},
    },
]

GGVC_URL = SITE + "green-global-value-chains.html"
GGVC = {
    "@type": "Book",
    "@id": GGVC_URL + "#book",
    "name": "Green Global Value Chains for Sustainable Development: Environmental Upgrading in a Fragmented Spatial Economy",
    "author": [CRESCENZI, PERSON_REF],
    "publisher": {"@type": "Organization", "name": "Cambridge University Press", "url": "https://www.cambridge.org/"},
    "isPartOf": {"@type": "BookSeries", "name": "Elements on Globalization and Global Supply Chains"},
    "datePublished": "2026-11-18",
    "numberOfPages": 127,
    "inLanguage": "en",
    "url": GGVC_URL,
    "image": SITE + "assets/book-ggvc-cover.jpg",
    "sameAs": "https://doi.org/10.1017/9781009623766",
    "identifier": {"@type": "PropertyValue", "propertyID": "DOI", "value": "10.1017/9781009623766"},
    "license": "https://creativecommons.org/licenses/by/4.0/",
    "isAccessibleForFree": True,
    "workExample": [
        {"@type": "Book", "bookFormat": "https://schema.org/EBook", "isbn": "9781009623766",
         "url": "https://doi.org/10.1017/9781009623766"},
        {"@type": "Book", "bookFormat": "https://schema.org/Hardcover", "isbn": "9781009623773"},
        {"@type": "Book", "bookFormat": "https://schema.org/Paperback", "isbn": "9781009623759"},
    ],
}

HARNESSING_URL = SITE + "harnessing-global-value-chains.html"
HARNESSING = {
    "@type": "Book",
    "@id": HARNESSING_URL + "#book",
    "name": "Harnessing Global Value Chains for Regional Development: How to Upgrade through Regional Policy, FDI and Trade",
    "author": [CRESCENZI, PERSON_REF],
    "publisher": {"@type": "Organization", "name": "Routledge", "url": "https://www.routledge.com/"},
    "isPartOf": {"@type": "BookSeries", "name": "Regional Studies Policy Impact Books"},
    "datePublished": "2023",
    "inLanguage": "en",
    "url": HARNESSING_URL,
    "image": SITE + "assets/book-harnessing-cover.jpg",
    "sameAs": "https://doi.org/10.4324/9781003356141",
    "identifier": {"@type": "PropertyValue", "propertyID": "DOI", "value": "10.4324/9781003356141"},
    "workExample": [
        {"@type": "Book", "bookFormat": "https://schema.org/EBook", "isbn": "9781003356141",
         "url": "https://doi.org/10.4324/9781003356141"},
    ],
}


def place(name, locality, country, street=None):
    address = {"@type": "PostalAddress", "addressLocality": locality, "addressCountry": country}
    if street:
        address["streetAddress"] = street
    return {"@type": "Place", "name": name, "address": address}


WB_HQ = "1818 H Street NW"
CONFERENCE_URL = SITE + "urbanisation-development-conference.html"
CONFERENCE = {
    "@type": "EventSeries",
    "@id": CONFERENCE_URL + "#series",
    "name": "Urbanisation and Development Conference",
    "alternateName": ["Urbanization and Development Conference",
                      "Urbanization and Poverty Reduction Research Conference"],
    "url": CONFERENCE_URL,
    "organizer": [WORLD_BANK, GWU, IGC],
    "subEvent": [
        {
            "@type": "Event",
            "name": "9th Urbanization and Development Conference: Urban Economics in Action: Addressing African Cities' Challenges",
            "startDate": "2025-06-11", "endDate": "2025-06-12",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "location": place("Cape Town Civic Centre", "Cape Town", "ZA"),
            "organizer": [WORLD_BANK, GWU, IGC,
                          {"@type": "GovernmentOrganization", "name": "City of Cape Town"}, PERSON_REF],
            "url": "https://www.theigc.org/events/9th-urbanization-and-development-conference",
            "sameAs": "https://www.worldbank.org/en/events/2025/06/11/9th-urbanization-and-development-conference",
        },
        {
            "@type": "Event",
            "name": "8th Urbanization and Poverty Reduction Research Conference: Urban Expansion and the Future Spatial Organisation of Cities",
            "startDate": "2024-03-07", "endDate": "2024-03-08",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "location": place("World Bank", "Washington, DC", "US", WB_HQ),
            "organizer": [WORLD_BANK, GWU, IGC,
                          {"@type": "GovernmentOrganization", "name": "Millennium Challenge Corporation"}, PERSON_REF],
            "url": "https://www.theigc.org/events/8th-urbanisation-and-poverty-reduction-conference",
            "sameAs": "https://www.worldbank.org/en/events/2024/03/07/8th-urbanization-and-poverty-reduction-research-conference",
        },
        {
            "@type": "Event",
            "name": "7th Urbanization and Poverty Reduction Research Conference: Climate Change and Sustainable Cities",
            "startDate": "2023-01-30", "endDate": "2023-01-31",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "location": place("Washington, DC", "Washington, DC", "US"),
            "organizer": [WORLD_BANK, GWU, IGC, PERSON_REF],
            "url": "https://www.theigc.org/events/7th-urbanisation-and-poverty-reduction-research-conference",
            "sameAs": "https://www.worldbank.org/en/events/2023/01/30/7th-urbanization-and-poverty-reduction-research-conference",
        },
        {
            "@type": "Event",
            "name": "6th Urbanization and Poverty Reduction Research Conference: People, Markets and Cities",
            "startDate": "2019-09-09", "endDate": "2019-09-10",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "location": place("Preston Auditorium, World Bank", "Washington, DC", "US", WB_HQ),
            "organizer": [WORLD_BANK, GWU,
                          {"@type": "Organization", "name": "Inter-American Development Bank"}, IGC],
            "url": "https://www.theigc.org/events/6th-urbanization-and-poverty-reduction-research-conference",
            "sameAs": "http://worldbank.org/en/events/2019/05/02/6th-urbanization-and-poverty-reduction-research-conference",
        },
    ],
}

META_RE = re.compile(r'<meta name="([a-z_]+)" content="([^"]*)"\s*/?>')
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S)
OLD_BLOCK_RE = re.compile(r'\n?<script type="application/ld\+json" data-site-meta="">.*?</script>', re.S)


def read(path):
    return path.read_text(encoding="utf-8")


def metas(page_html):
    found = {}
    for name, value in META_RE.findall(page_html):
        found.setdefault(name, []).append(html.unescape(value))
    return found


def page_title(page_html):
    match = TITLE_RE.search(page_html)
    title = html.unescape(match.group(1)).strip() if match else ""
    return re.sub(r"\s+–\s+Oliver Harman$", "", title)


def add_jsonld(path, nodes, description=None):
    """Insert (or replace) one JSON-LD block before </head>."""
    if not path.exists():
        return
    page_html = OLD_BLOCK_RE.sub("", read(path))
    if description is None:
        description = metas(page_html).get("description", [None])[0]
    if description and len(nodes) == 1 and "description" not in nodes[0]:
        nodes = [dict(nodes[0], description=description)]
    data = {"@context": "https://schema.org", "@graph": nodes} if len(nodes) > 1 else \
        dict({"@context": "https://schema.org"}, **nodes[0])
    text = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    block = '\n<script type="application/ld+json" data-site-meta="">\n' + text + "\n</script>"
    page_html = page_html.replace("</head>", block + "\n</head>", 1)
    path.write_text(page_html, encoding="utf-8")


def report_node(page_html):
    m = metas(page_html)
    first = lambda key: (m.get(key) or [None])[0]
    url = first("citation_abstract_html_url") or first("citation_fulltext_html_url")
    authors = [PERSON_REF if name == "Oliver Harman" else {"@type": "Person", "name": name}
               for name in m.get("citation_author", [])]
    node = {
        "@type": "Report",
        "name": first("citation_title"),
        "author": authors,
        "datePublished": first("citation_publication_date"),
        "inLanguage": first("citation_language") or "en",
        "url": url,
        "isAccessibleForFree": True,
    }
    if first("citation_technical_report_institution"):
        node["publisher"] = {"@type": "Organization", "name": first("citation_technical_report_institution")}
    if first("citation_series_title"):
        node["isPartOf"] = {"@type": "CreativeWorkSeries", "name": first("citation_series_title")}
    if first("citation_keywords"):
        node["keywords"] = first("citation_keywords")
    if first("citation_doi"):
        node["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": first("citation_doi")}
        node["sameAs"] = "https://doi.org/" + first("citation_doi")
    if first("citation_pdf_url"):
        node["encoding"] = {"@type": "MediaObject", "contentUrl": first("citation_pdf_url"),
                            "encodingFormat": "application/pdf"}
    return {k: v for k, v in node.items() if v}


def archive_pages():
    """Archive paper pages in the order the archive index lists them."""
    index = OUT / "archive" / "index.html"
    order = re.findall(r'href="(?:\.\./archive/)?([a-z0-9-]+)/index\.html"', read(index)) if index.exists() else []
    seen, pages = set(), []
    for slug in order + sorted(p.parent.name for p in (OUT / "archive").glob("*/index.html")):
        page = OUT / "archive" / slug / "index.html"
        if slug not in seen and page.exists():
            seen.add(slug)
            pages.append(page)
    return pages


# The home page title leads with the name; Quarto would append the site name again.
home = OUT / "index.html"
if home.exists():
    home_html = read(home)
    fixed = re.sub(r"<title>(Oliver Harman – [^<]*?) – Oliver Harman</title>", r"<title>\1</title>", home_html)
    if fixed != home_html:
        home.write_text(fixed, encoding="utf-8")

# Canonical addresses. GitHub Pages serves each page at more than one address
# (/research and /research.html; /archive/x/ and /archive/x/index.html). Each page
# names one of them, and the sitemap lists the same one, so search engines do not
# split a page's ranking between copies. A folder's index page is named by the folder.
def canonical_url(rel):
    if rel == "index.html":
        return SITE
    if rel.endswith("/index.html"):
        return SITE + rel[: -len("index.html")]
    return SITE + rel


for page in sorted(OUT.rglob("*.html")):
    rel = page.relative_to(OUT).as_posix()
    if rel.startswith("site_libs/") or rel in HELD_BACK:
        continue
    page_html = read(page)
    if 'rel="canonical"' in page_html:
        continue
    tag = '<link rel="canonical" href="' + canonical_url(rel) + '">'
    page.write_text(page_html.replace("</head>", tag + "\n</head>", 1), encoding="utf-8")

sitemap = OUT / "sitemap.xml"
if sitemap.exists():
    xml = read(sitemap)
    fixed = re.sub(r"<url>\s*<loc>" + re.escape(SITE) + r"(?:" + "|".join(map(re.escape, HELD_BACK)) +
                   r")</loc>.*?</url>\s*", "", xml, flags=re.S)
    fixed = re.sub(r"(<loc>" + re.escape(SITE) + r"(?:[^<]*/)?)index\.html</loc>", r"\1</loc>", fixed)
    if fixed != xml:
        sitemap.write_text(fixed, encoding="utf-8")

# 1. Structured data
add_jsonld(OUT / "index.html", HOME)
add_jsonld(OUT / "green-global-value-chains.html", [GGVC])
add_jsonld(OUT / "harnessing-global-value-chains.html", [HARNESSING])
add_jsonld(OUT / "urbanisation-development-conference.html", [CONFERENCE])
for page in archive_pages():
    add_jsonld(page, [report_node(read(page))])

# 2. llms.txt
MAIN_PAGES = [
    ("index.html", "Home"),
    ("research.html", None),
    ("archive/index.html", None),
    ("urbanisation-development-conference.html", None),
    ("policy.html", None),
    ("teaching.html", None),
    ("commentary.html", None),
]
BOOK_PAGES = ["green-global-value-chains.html", "harnessing-global-value-chains.html"]


def entry(rel, label=None, extra=""):
    path = OUT / rel
    if rel in HELD_BACK or not path.exists():
        return None
    page_html = read(path)
    url = canonical_url(rel)
    desc = metas(page_html).get("description", [""])[0]
    line = "- [" + (label or page_title(page_html)) + "](" + url + ")"
    if desc:
        line += ": " + desc
    return line + extra


lines = [
    "# Oliver Harman",
    "",
    "> Oliver Harman is an economic geographer and spatial economist. He is Research Officer in "
    "Economic Geography and Spatial Economics at the London School of Economics and Political "
    "Science (LSE), and Lecturer in Urban Economics at the African School of Economics' Africa "
    "Urban Lab in Zanzibar. He works on decentralisation, urbanisation and local public goods in "
    "Africa, and on global value chains and regional development.",
    "",
    "He passed the viva for his DPhil in Sustainable Urban Development at the University of Oxford "
    "in November 2026. Before research he spent a decade in policy, most recently as Senior Policy "
    "Economist on the International Growth Centre's Cities that Work initiative. The paper archive "
    "on this site holds free copies of his publicly funded policy reports, each with a summary, a "
    "citation and the full text as a PDF.",
    "",
    "## Main pages",
    "",
]
lines += [e for e in (entry(rel, label) for rel, label in MAIN_PAGES) if e]
lines += ["", "## Books", ""]
lines += [e for e in (entry(rel) for rel in BOOK_PAGES) if e]
papers = []
for page in archive_pages():
    m = metas(read(page))
    pdf = (m.get("citation_pdf_url") or [None])[0]
    rel = page.relative_to(OUT).as_posix()
    line = entry(rel, extra=(" Full text (PDF): " + pdf) if pdf else "")
    if line:
        papers.append(line)
if papers:
    lines += ["", "## Paper archive", ""] + papers
lines += [
    "",
    "## CV and profiles",
    "",
    "- [Abridged CV (PDF)](" + SITE + "cv/harman-cv-abridged.pdf)",
    "- [Full CV (PDF)](" + SITE + "cv/harman-cv-full.pdf)",
    "- [ORCID](https://orcid.org/0000-0001-7459-1470)",
    "- [Google Scholar](https://scholar.google.com/citations?user=SLb3QHIAAAAJ)",
    "- [LSE profile](https://www.lse.ac.uk/people/oliver-harman)",
    "- [LinkedIn](https://www.linkedin.com/in/oharman/)",
    "",
]
(OUT / "llms.txt").write_text("\n".join(lines), encoding="utf-8", newline="\n")
