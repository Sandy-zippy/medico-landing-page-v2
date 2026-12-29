"""Keyword versions of the landing page, for Google Ads.

Same page, same design. Per search theme only four things change, all in the page's own HTML (Google reads it
without running scripts): the tab title, the description, the headline and the line under it.
Source is landing/index.html, so a change to the page reaches every version when this is re-run.

  python3 tools/google_pages.py          writes landing/g/<slug>/index.html
  python3 tools/google_pages.py --check  fails if any version is out of date or breaks a rule

Words: Title Case, category always a capital, no city or province, "Veterinary" never shortened.
No renovation or tenant improvement page: work Medico does not do (Sandy, 30 Nov 2026).
"""
import html, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "landing/index.html", ROOT / "landing/g"

# slug: (search term the page answers, headline question, line under it)
PAGES = {
 "medical-construction": ("Medical Construction", "Planning Medical Construction?",
   "See What Could Change The Cost And Opening Date Of Your Medical Construction Project."),
 "medical-clinic-construction": ("Medical Clinic Construction", "Planning Medical Clinic Construction?",
   "See What Could Change The Cost And Opening Date Of Your Medical Clinic."),
 "build-a-medical-clinic": ("Build A Medical Clinic", "Ready To Build A Medical Clinic?",
   "See What Could Change Your Cost And Opening Date, Before You Build A Medical Clinic."),
 "medical-office-construction": ("Medical Office Construction", "Planning Medical Office Construction?",
   "See What Could Change The Cost And Opening Date Of Your Medical Office."),
 "clinic-design-build": ("Clinic Design Build", "Planning A Clinic Design Build?",
   "One Team Designs And Builds Your Clinic. See What Could Change Your Cost And Opening Date."),
 "dental-construction": ("Dental Construction", "Planning Dental Construction?",
   "See What Could Change The Cost And Opening Date Of Your Dental Construction Project."),
 "dental-clinic-construction": ("Dental Clinic Construction", "Planning Dental Clinic Construction?",
   "See What Could Change The Cost And Opening Date Of Your Dental Clinic."),
 "dental-office-build-out": ("Dental Office Build-Out", "Planning A Dental Office Build-Out?",
   "See What Could Change The Cost And Opening Date Of Your Dental Office."),
 "pharmacy-construction": ("Pharmacy Construction", "Planning Pharmacy Construction?",
   "See What Could Change The Cost And Opening Date Of Your Pharmacy."),
 "veterinary-clinic-construction": ("Veterinary Clinic Construction", "Planning Veterinary Clinic Construction?",
   "See What Could Change The Cost And Opening Date Of Your Veterinary Clinic."),
 "medico-construction": ("Medico Construction", "Building, Moving Or Renovating A Clinic?",
   "Medico Construction Is Now The Medico Group. See What Could Change Your Cost And Opening Date."),
}

TITLE = "<title>The Medico Group: Turnkey Clinics</title>"
DESC = '<meta name="description" content="Turnkey healthcare clinics. Design, permits and construction by one team. 100+ clinics built.">'
H1 = '<h1 id="x1-h" data-lines>Building, Moving Or Renovating A Clinic? <span class="w">Watch This First.</span></h1>'
SUB = "<p>See What Could Change Your Cost And Opening Date, Before You Build.</p>"
PAGE = "page:'one-page'"
THANKS = "THANKS:'thank-you.html'"
CONVERSION = "AW-716871487/0XCcCLGxyIsdEL-u6tUC"
ASSET = re.compile(r"""(["'(])(img/|vid/|film22/)""")


def swap(text, old, new):
    assert text.count(old) == 1, f"the page changed: expected exactly one {old[:70]!r}, found {text.count(old)}"
    return text.replace(old, new)


def build(base, slug):
    term, question, sub = PAGES[slug]
    e = html.escape
    p = swap(base, TITLE, f"<title>{e(term)} | The Medico Group</title>")
    who = "Medico Construction is now The Medico Group, a" if slug == "medico-construction" else f"{term} by a"
    p = swap(p, DESC, f'<meta name="description" content="{e(who)} healthcare-only team. Design, permits and construction together. 100+ clinics built.">')
    p = swap(p, H1, f'<h1 id="x1-h" data-lines>{e(question)} <span class="w">Watch This First.</span></h1>')
    p = swap(p, SUB, f"<p>{e(sub)}</p>")
    p = swap(p, PAGE, f"page:'g/{slug}'")
    p = swap(p, THANKS, "THANKS:'../../thank-you.html'")
    return ASSET.sub(r"\1../../\2", p)


def problems(slug, p):
    term, question, sub = PAGES[slug]
    bad = []
    hero = f"{question} {sub}"
    if term.lower() not in hero.lower() : bad.append("search term missing from the headline and the line under it")
    if re.search(r"\b(vet|vets|BC|British Columbia|Vancouver|Alberta|renovation|tenant|free|\$0)\b", hero, re.I): bad.append("banned word in the hero")
    if re.search(r"\b[a-z]", hero): bad.append("a word without a capital in the hero")
    if ASSET.search(p): bad.append("an asset path was not moved")
    for f in set(re.findall(r"""["'(]\.\./\.\./((?:img|vid|film22)/[\w./-]+\.\w+)""", p)):
        if not (ROOT / "landing" / f).exists(): bad.append(f"missing file {f}")
    if p.count(CONVERSION) != 1: bad.append("the Google lead conversion must be on the page exactly once")
    if 'content="noindex"' not in p: bad.append("must stay noindex, it is a copy of the main page")
    return bad


def main():
    base, fail = SRC.read_text(), 0
    for slug in PAGES:
        p, f = build(base, slug), OUT / slug / "index.html"
        for b in problems(slug, p):
            fail += 1; print(f"FAIL {slug}: {b}")
        if "--check" in sys.argv:
            if not f.exists() or f.read_text() != p:
                fail += 1; print(f"FAIL {slug}: out of date, run python3 tools/google_pages.py")
        else:
            f.parent.mkdir(parents=True, exist_ok=True); f.write_text(p)
    print(f"{len(PAGES)} pages, {fail} problems")
    sys.exit(bool(fail))


if __name__ == "__main__":
    main()
