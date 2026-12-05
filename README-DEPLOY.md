# Hawkins Behavioral Services — website (hawkinsaba.com)

Plain static site, rebuilt 11/30/26 from Jessie's email "website notes for claude"
(Gmail, 11/30/26 3:08 PM). On 12/1/26 Ben asked for a simpler homepage:
- Jessie's photo moved into the hero, so About Jessie is text only.
- Fees and Insurance merged into one section.
- One background colour, with no cards or boxes.
- The footer no longer has a logo.

The homepage links to ABA therapy and caregiver training, special education and school
behavior support, youth justice partnerships, and BCBA fieldwork supervision. Appointment
locations and the text number are near the top. Private-pay rates and payments are linked
from Fees & Insurance. Jessie confirms the location and arrival instructions when a family schedules.

## How to edit
- Page content lives in `_src/build.py`. Edit it, then run `python3 -I _src/build.py` from this
  folder. Don't hand-edit the generated `.html` files or `sitemap.xml`, because the next
  build overwrites them.
- Keep the wording in the third person. Don't invent services, credentials, policies or
  insurance arrangements (Jessie's rules).
- Styles are in `assets/styles.css` and the mobile-menu script is `assets/site.js`. After
  editing either one, bump `ASSET_VER` in build.py and rebuild.
- `python3 _src/make_images.py` refreshes `images/og-share.jpg` and the Apple touch icon.
  The header and share image use the Primary logo from the brand package. The favicon and
  touch icon use the Square H. Update the SVGs and their matching PNGs in `_src/originals/`
  before rebuilding if the brand files change. Bump `BRAND_VER` in build.py so returning
  visitors get the updated images.
- Fonts (Inter, plus Newsreader at optical size 36) are self-hosted in `assets/fonts/`.
  The site makes no third-party requests.

## Switches for items still being finalized (top of build.py)
Nothing shows for these until they're set, so the site never links to something
unfinished.
- The Venmo buttons and QR codes on /payments use `VENMO_RECIPIENT` and the amounts in
  `PRIVATE_PAY_OPTIONS`. Jessie confirms the appointment and amount before payment.
  If either changes, install `qrcode[pil]` in your development environment and run
  `python3 _src/make_payment_qr.py` before rebuilding. Commit the updated PNGs.
  `CARD_PAYMENT_URLS` maps a session option to its hosted card checkout when available.
- `FORMS` lists the finalized documents on /client-forms. Put the PDFs in `/forms/`.
- `SECURE_SUBMIT` is one sentence on how to submit completed paperwork securely.
- `NPP_URL` adds the Notice of Privacy Practices to /privacy.
- `EMAIL_LIVE` shows jessie@hawkinsaba.com in the contact section, footer and schema. It's
  off until the mailbox can receive and reply to a test message.

## Deployment (Vercel)
- Project `hawkinsaba-static` (benhawkins9s-projects): https://hawkinsaba-static.vercel.app
- Redeploy: `vercel deploy "C:\ObsidianVault\Projects\Hawkins ABA\hawkinsaba-static" --prod --yes`.
  If it says "Not authorized", run it again. `vercel whoami` should print benhawkins9.
- `*.vercel.app` hosts get `X-Robots-Tag: noindex`. Once hawkinsaba.com is attached, it is
  indexable with no change needed.
- `vercel.json` also handles:
  - 308 redirects from removed pages: /about → /#about, /contact → /#contact,
    /insurance → /#insurance, /referrals → /#contact, /services(/*) → /#services,
    /locations(/*) and /guides(/*) → home.
  - Shortcuts for print: /forms → /client-forms and /pay → /payments.
  - A strict Content-Security-Policy (same-origin only). Loosen it if a third-party embed
    is ever added. A plain link to a payment page needs no change.
- `.vercelignore` keeps this README, `_redirects` and `_src` off the live site.
- Local preview: launch config `hawkinsaba` (http-server on port 8747). It doesn't apply
  the vercel.json redirects or headers.

## Previous version
The 22-page site from earlier on 11/30/26 (service, city, guide and referral pages) and
the scripts that built it are in `..\archive\hawkinsaba-static-pass2-2026-11-30.zip`.

## Before launch
1. Register hawkinsaba.com. It was available on 11/30/26 (Verisign RDAP 404), and so was
   hawkinsabatherapy.com. Set up the jessie@ mailbox, then set `EMAIL_LIVE = True`.
2. Attach the domain in Vercel, plus a www redirect. Then submit the sitemap in Search
   Console, then set up the Google Business Profile.
3. Set `CARD_PAYMENT_URLS` when the hosted card checkout links are ready.
4. Add the finalized forms, the secure submission method and the Notice of Privacy
   Practices.
5. Get a larger original of Jessie's photo. The current one is 459px, which is a little
   soft now that it is the large photo in the hero.
6. Confirm the arrival instructions for each appointment location before sharing them with families.
7. Test the text links on an iPhone and an Android phone.
8. Have Jessie read the Client Rights & Notices page. Its Good Faith Estimate section is a
   third-person version of the CMS sample notice (revised 8/2023). The page also points to
   the Mississippi Autism Board and to BACB ethics reporting.
