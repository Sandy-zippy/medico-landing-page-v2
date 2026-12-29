# Medico landing page, version 2 (book a call)

Copy of medico-clinic-lp (live at build.medicoconstruction.com) for the appointment-setting rebuild.
No CNAME: it can't take the live address. Off the live address it sends no leads and fires no Google, Meta or Clarity tags.
To go live: merge into medico-clinic-lp after sign-off, with the cal.com event swapped in (thank-you.html BOOKING_URL).

## Original notes

Static page for Google Search traffic (medical clinic construction, BC + Alberta).
Spec: `BRIEF.md` (Sandy's locked brief, 24 Sep 2026). Keyword map: `../ads/KEYWORD-PLAN-MEDICO-v3-2026-09-23.md`.

- `index.html`, `styles.css`, `app.js`: the whole page. No build step, no framework.
- `assets/img/`: real Medico project photos, resized from their portfolio originals.
- Form lead destination is connected LAST (after design sign-off). Until then `app.js` refuses to send.

Hosting: GitHub Pages only.

## Google Ads keyword versions (29 Dec 2026)

`landing/g/<slug>/` are copies of `landing/` with the tab title, description, headline and the line under it matched to one search theme.
Edit `landing/index.html` or the word list in `tools/google_pages.py`, then run `python3 tools/google_pages.py`. Never edit a copy by hand.
Check: `NODE_PATH=$(npm root -g) node qa/google_pages_test.js`.

## Landing page tracking (lp.themedicogroup.com/landing/)
`landing/tags.js` holds Google, Meta and Clarity for the landing page and its thank-you page, and runs only on the live address.
A lead counts after the backend accepts it: Google on submit with a backstop on the thank-you page, Meta once on the thank-you page.
Google clicks are never sent to Meta. Check: `NODE_PATH=$(npm root -g) node qa/landing_tracking_test.js`
