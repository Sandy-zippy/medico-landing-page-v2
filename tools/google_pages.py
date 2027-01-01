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
# The headline answers what THAT searcher is asking (Sandy, 29 Dec 2026: "we need to map these people into different awareness stages").
# Someone typing "dental clinic construction" is choosing a builder: who are you, have you done mine, how is it priced? They are not asking about
# drains or leases, so those words fail below. Every fact is already further down the same page.
PROOF = "See {}, How We Price The Work And What Owners Say."
PAGES = {
 "medical-construction": ("Medical Construction", "Medical Construction", "By People Who Only Build Healthcare.", PROOF.format("Finished Clinics")),
 "medical-clinic-construction": ("Medical Clinic Construction", "Medical Clinic Construction", "At A Fixed Price.",
   "You Approve Every Change Before Work Moves Forward."),
 "build-a-medical-clinic": ("Build A Medical Clinic", "Ready To Build A Medical Clinic?", "Start With A Floor Plan.",
   "See What Could Change Your Cost And Opening Date, Before You Build."),
 "medical-office-construction": ("Medical Office Construction", "Medical Office Construction.", "We Handle Permits And The Build.",
   PROOF.format("Finished Clinics")),
 "clinic-design-build": ("Clinic Design Build", "With Clinic Design Build,", "The People Who Draw It Also Build It.",
   "We Price Your Clinic Or Medical Office While We Draw It."),
 "medical-clinic-design": ("Medical Clinic Design", "Medical Clinic Design", "By The People Who Will Build It.",
   "See Finished Rooms, Then Get A Floor Plan For Yours."),
 "dental-construction": ("Dental Construction", "Dental Construction", "By People Who Only Build Healthcare.", PROOF.format("Finished Dental Rooms")),
 "dental-clinic-construction": ("Dental Clinic Construction", "Dental Clinic Construction", "At A Fixed Price.",
   "You Approve Every Change Before Work Moves Forward."),
 "dental-office-build-out": ("Dental Office Build-Out", "Your Dental Office Build-Out,", "Priced From Your Plans.",
   "No Plans Yet? Our Architects Can Draw Them First."),
 "dental-office-design": ("Dental Office Design", "Dental Office Design", "By The People Who Will Build It.",
   "See Finished Rooms, Then Get A Floor Plan For Yours."),
 "pharmacy-construction": ("Pharmacy Construction", "Pharmacy Construction", "By People Who Know Your College\u2019s Rules.", "See Finished Pharmacies And How We Price The Work."),
 "veterinary-clinic-construction": ("Veterinary Clinic Construction", "Veterinary Clinic Construction", "By People Who Only Build Healthcare.", "See Finished Veterinary Clinics And What Owners Say."),
 "medico-construction": ("Medico Construction", "Medico Construction Is Now", "The Medico Group.",
   "We Still Only Build Healthcare. See The Clinics We Have Finished."),
}
# The button says what this searcher wants next. "Check My Unit" is the main page's button and stays there.
ASK = {"medical-clinic-design": "Start My Floor Plan", "dental-office-design": "Start My Floor Plan", "build-a-medical-clinic": "Start My Floor Plan"}
# These open on a finished room of the searcher's own kind. The film opens on a man under a bare ceiling, which does not tell a dentist "we build
# dental" or show a design searcher a room. The general medical pages and the Medico page keep the film.
_D = ("dental", "A finished dental treatment room at Smile Plus Dentistry, built by Medico")
ROOM = {"dental-construction": _D, "dental-clinic-construction": _D, "dental-office-build-out": _D, "dental-office-design": _D,
        "medical-clinic-design": ("medical", "A finished medical exam room built by Medico"),
        "pharmacy-construction": ("pharmacy", "The finished counter at Optima Pharmacy, built by Medico"),
        "veterinary-clinic-construction": ("veterinary", "A finished room at Woodland Veterinary Clinic, built by Medico")}
# The ad promises "See Dental Rooms We Built", so the finished work opens with four rooms of the searcher's own kind, then every other kind.
KIND = {k: "dental" if "dental" in k else "pharmacy" if "pharmacy" in k else "veterinary" if "veterinary" in k else "medical" for k in PAGES if k != "medico-construction"}
OWN = {"medical": ("Finished Medical Clinics", ["Exam Room", "Exam Room", "Exam Room", "Front Desk"]),
       "dental": ("Finished Dental Clinics", ["Treatment Room", "Treatment Room", "Treatment Room", "Treatment Room And Hall"]),
       "pharmacy": ("Finished Pharmacies", ["Pick-Up Counter", "Shelves And Dispensary", "Shelves And Drop-Off", "Counter And Shelves"]),
       "veterinary": ("Finished Veterinary Clinics", ["Treatment Area", "Front Desk", "Exam Room", "Front Desk And Hall"])}
STRIP = '<div class="x3-track">'
QUIZ = re.compile(r"\b(drains?|sinks?|plumbing|power|exits?|lease|under the floor|check (the|your|my) unit|does your|is your)\b", re.I)

TITLE = "<title>The Medico Group: Turnkey Clinics</title>"
DESC = '<meta name="description" content="Turnkey healthcare clinics. Design, permits and construction by one team. 100+ clinics built.">'
H1 = '<h1 id="x1-h" data-lines>Building, Moving Or Renovating A Clinic? <span class="w">Watch This First.</span></h1>'
SUB = "<p>See What Could Change Your Cost And Opening Date, Before You Build.</p>"
PAGE = "page:'one-page'"
THANKS = "THANKS:'thank-you.html'"
CONVERSION = "AW-716871487/0XCcCLGxyIsdEL-u6tUC"
ASSET = re.compile(r"""(["'(])(img/|vid/|film22/|tags\.js)""")

# Sandy, 1 Jan 2027: the first four lines had no proof; the rest were technically wrong (a clinic needs a building
# permit, rough-in carries no load, BC's pharmacy college approves a layout rather than visiting to inspect it).
UNPROVEN = re.compile(r"no surprise costs|actually saves money|most owners find|construction while you keep seeing|development permit|rough-in|(?:layout )?inspected by the college|college inspects", re.I)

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
    ask = ASK.get(slug, "Ask For A Price")
    assert p.count("Check My Unit") >= 7, "the page changed: the buttons are gone"
    p = p.replace("Check My Unit", ask)
    p = swap(p, 'id="x7-h" data-lines>Check Your Unit<', f'id="x7-h" data-lines>{ask}<')
    if slug in ROOM:
        room, alt = ROOM[slug]
        a, z = p.index('<div class="s1-film">'), p.index('<h1 id="x1-h"')
        p = p[:a] + (f'<div class="s1-film"><picture><source media="(max-width:599.98px)" srcset="img/rooms/{room}-square.webp"><img class="s1-v" src="img/rooms/{room}-wide.webp" alt="{e(alt)}" width="1200" height="628" fetchpriority="high"></picture>'
                     f'<style>body .x1 .s1-film::before{{background-image:url(img/rooms/{room}-wide.webp)!important}}body .x1 .s1-film picture{{display:contents}}body .x1 .s1-film .s1-v{{position:absolute;inset:0;width:100%;height:100%!important;object-fit:cover!important}}</style></div>\n  ') + p[z:]
        a = p.index("<script>", p.index('class="x1-proof"')); z = p.index("</script>", a) + 9
        assert "s1-film" in p[a:z]; p = p[:a] + p[z:]
        p = p.replace("srcset=\"img/", "srcset=\"../../img/")
    if slug in KIND:
        k = KIND[slug]; title, rooms = OWN[k]
        figs = "".join(f'<figure><img src="img/rooms/{k}-{i}.webp" alt="{k.capitalize()} {r.lower()} built by Medico" width="520" height="390" loading="lazy" draggable="false"><figcaption><b>{k.capitalize()}</b> · {r}</figcaption></figure>' for i, r in enumerate(rooms, 1))
        p = swap(p, STRIP, STRIP + figs)
        p = swap(p, 'id="x3-h" data-lines>Finished Clinics<', f'id="x3-h" data-lines>{title}<')
        p = swap(p, "Real Rooms We Built, For Every Kind Of Care.", "Real Rooms We Built. Swipe For Every Other Kind Of Care.")
    # Medico serves the Lower Mainland and Vancouver Island only (Sandy, 31 Dec 2026), so Alberta's two associations come off the logo strip.
    p, n = re.subn(r'<li><img src="img/clients/(?:abvma|alberta-college-of-pharmacy)\.svg"[^>]*></li>', "", p)
    assert n in (0, 4), f"the page changed: expected 4 Alberta logos, or none once the main page drops them, found {n}"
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
    if re.search(r"smile ?plus|optima|woodland|axis|mishe", hero, re.I): bad.append("a client's name in the hero: the searcher has not heard of them")
    if slug in KIND and STRIP + f'<figure><img src="../../img/rooms/{KIND[slug]}-1.webp"' not in p: bad.append("the finished work does not open with the searcher's own kind of clinic")
    if re.search(r"alberta|calgary|edmonton|kelowna|okanagan|kamloops", p, re.I): bad.append("names a place Medico does not serve")
    if re.search(r"\b100 (clinics|healthcare|projects)", re.sub(r"<(script|style)\b.*?</\1>", "", p, flags=re.S), re.I): bad.append('the count is "100+", never "100"')
    for x in UNPROVEN.findall(p): bad.append(f'promises what Medico cannot back up: "{x}"')
    if QUIZ.search(hero): bad.append("quizzes the searcher about their building instead of answering them")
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
