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

# slug: (search term the page answers, headline first line, headline second line, line under it)
# Each headline answers what that searcher is thinking. Every fact in it is already further down the same page.
PAGES = {
 "medical-construction": ("Medical Construction", "You Know Medicine.", "We Know Medical Construction.",
   "See What Could Change Your Cost And Opening Date, Before You Build."),
 "medical-clinic-construction": ("Medical Clinic Construction", "Medical Clinic Construction Starts", "Before The Lease.",
   "Exits, Sinks And Power Can Change Your Cost. See What To Check."),
 "build-a-medical-clinic": ("Build A Medical Clinic", "Before You Build A Medical Clinic,", "Check The Unit.",
   "See What Could Change Your Cost And Opening Date, While Your Plan Is Still On Paper."),
 "medical-office-construction": ("Medical Office Construction", "Planning Medical Office Construction?", "Start With The Unit.",
   "What Is Already There Can Change Your Cost And Opening Date."),
 "clinic-design-build": ("Clinic Design Build", "With Clinic Design Build,", "The People Who Draw It Also Build It.",
   "We Price Your Design While We Draw It, So Fewer Changes Come Later."),
 "dental-construction": ("Dental Construction", "You Know Dentistry.", "We Know Dental Construction.",
   "See What Could Change Your Cost And Opening Date, Before You Build."),
 "dental-clinic-construction": ("Dental Clinic Construction", "Dental Clinic Construction Starts", "Under The Floor.",
   "Dental Chairs Need Water, Drains And Power. See What To Check In Your Unit."),
 "dental-office-build-out": ("Dental Office Build-Out", "Before Your Dental Office Build-Out,", "Check The Unit.",
   "The Plumbing And Power Already There Can Change Your Cost."),
 "pharmacy-construction": ("Pharmacy Construction", "You Know Pharmacy.", "We Know Pharmacy Construction.",
   "Your College Inspects The Layout Before You Open. See What Else To Plan For."),
 "veterinary-clinic-construction": ("Veterinary Clinic Construction", "You Know Animals.", "We Know Veterinary Clinic Construction.",
   "See What Could Change Your Cost And Opening Date, Before You Build."),
 "medico-construction": ("Medico Construction", "Medico Construction Is Now", "The Medico Group.",
   "We Still Only Build Healthcare. See What Could Change Your Cost And Opening Date."),
}

TITLE = "<title>The Medico Group: Turnkey Clinics</title>"
DESC = '<meta name="description" content="Turnkey healthcare clinics. Design, permits and construction by one team. 100+ clinics built.">'
H1 = '<h1 id="x1-h" data-lines>Building, Moving Or Renovating A Clinic? <span class="w">Watch This First.</span></h1>'
SUB = "<p>See What Could Change Your Cost And Opening Date, Before You Build.</p>"
PAGE = "page:'one-page'"
THANKS = "THANKS:'thank-you.html'"
CONVERSION = "AW-716871487/0XCcCLGxyIsdEL-u6tUC"
ASSET = re.compile(r"""(["'(])(img/|vid/|film22/|tags\.js)""")


def swap(text, old, new):
    assert text.count(old) == 1, f"the page changed: expected exactly one {old[:70]!r}, found {text.count(old)}"
    return text.replace(old, new)


def build(base, slug):
    term, lead, turn, sub = PAGES[slug]
    e = html.escape
    p = swap(base, TITLE, f"<title>{e(term)} | The Medico Group</title>")
    who = "Medico Construction is now The Medico Group, a" if slug == "medico-construction" else f"{term} by a"
    p = swap(p, DESC, f'<meta name="description" content="{e(who)} healthcare-only team. Design, permits and construction together. 100+ clinics built.">')
    p = swap(p, H1, f'<h1 id="x1-h" data-lines>{e(lead)} <span class="w">{e(turn)}</span></h1>')
    p = swap(p, SUB, f"<p>{e(sub)}</p>")
    p = swap(p, PAGE, f"page:'g/{slug}'")
    p = swap(p, THANKS, "THANKS:'../../thank-you.html'")
    return ASSET.sub(r"\1../../\2", p)


def problems(slug, p):
    term, lead, turn, sub = PAGES[slug]
    bad = []
    hero = f"{lead} {turn}"
    if term.lower() not in hero.lower() : bad.append("search term missing from the headline")
    hero += " " + sub
    if re.search(r"\b(vet|vets|BC|British Columbia|Vancouver|Alberta|renovation|tenant|free|\$0)\b", hero, re.I): bad.append("banned word in the hero")
    if re.search(r"(?:^|\s)[a-z]", hero): bad.append("a word without a capital in the hero")
    if ASSET.search(p): bad.append("an asset path was not moved")
    for f in set(re.findall(r"""["'(]\.\./\.\./((?:(?:img|vid|film22)/[\w./-]+|tags)\.\w+)""", p)):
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
