#!/usr/bin/env python3
"""Build the Hawkins ABA Therapy website (plain static HTML).

This file holds the page content. Edit it, then run from the site folder:

    py -I _src/build.py

It rewrites index.html, client-forms.html, payments.html, privacy.html,
client-rights.html, 404.html and sitemap.xml. Edit assets/styles.css,
assets/site.js, images and vercel.json directly. The wording follows
Jessie's revision notes ("website notes for claude", 11/30/26). On 12/1/26 Ben
asked for a simpler homepage with Jessie's photo in the hero. Keep it in the
third person, and invent no services, credentials, policies or insurance
arrangements.
"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://hawkinsaba.com"
LASTMOD = "2026-12-01"
ASSET_VER = "20261201a"  # bump after editing assets/styles.css or assets/site.js

# ---- Practice facts. Name, address and phone must match everywhere. --------
NAME = "Hawkins ABA Therapy"
LEGAL_NAME = "Hawkins ABA Therapy, LLC"
CREDS = "M.Ed., BCBA, LBA"
CREDS_FULL = "BBA, M.Ed., BCBA, LBA"
LOCATED_AT = "Nested Therapy"
STREET = "1508 Government Street"
CITY, REGION, ZIP = "Ocean Springs", "MS", "39564"
PHONE = "228-218-2629"
SMS = "sms:+12282182629"
EMAIL = "jessie@hawkinsaba.com"
# hawkinsaba.com was not registered on 11/30/26, so this address cannot receive
# mail yet. Set to True once a test message to it arrives.
EMAIL_LIVE = False
MAPS = "https://www.google.com/maps/search/?api=1&query=1508+Government+Street+Ocean+Springs+MS+39564"

BACB = "https://www.bacb.com/"
BACB_VERIFY = "https://www.bacb.com/verify-certification/"
BACB_ETHICS = "https://www.bacb.com/ethics-information/reporting-to-ethics-department/"
LICENSE_NO = "261047"
LICENSE_VERIFY = "https://www.msautismboard.ms.gov/secure/licenseverificationdetails.asp?ID=531"
MSAB = "https://www.msautismboard.ms.gov/"
CMS_GFE = "https://www.cms.gov/nosurprises/consumers"

# ---- Items still being finalized (Jessie's notes, section 10) ---------------
# Nothing shows for these until they are filled in, so the site never links to
# an unfinished document or a payment page that doesn't exist.
PAYMENT_URL = None       # the provider's hosted payment page
PAYMENT_PROVIDER = None  # e.g. "Square"; named under the button
SECURE_SUBMIT = None     # one sentence on how to submit completed paperwork securely
NPP_URL = None           # Notice of Privacy Practices PDF, once final
FORMS = [
    # Finalized documents only; put the PDFs in /forms/. Each entry is
    # (title, link, one-line description), for example:
    # ("Client Intake Paperwork", "/forms/client-intake.pdf",
    #  "Background information needed before the first visit."),
]
# Photos of Nested Therapy for the Contact section (up to two). Use only photos
# Jessie or Ben took, or that Nested has said the practice may use. Don't copy
# them from Google Maps or Nested's Google profile; those belong to whoever
# uploaded them. Each entry is (image path, alt text, width, height), e.g.
# ("/images/nested-entrance.webp", "Entrance to Nested Therapy on Government Street", 1200, 900),
NESTED_PHOTOS = []

FEES = [  # (service, duration, fee in dollars), exactly as in Jessie's notes
    ("First Visit", "60 minutes", 125),
    ("Individual ABA Therapy", "45 minutes", 125),
    ("Three Individual ABA Therapy Sessions", "45 minutes each", 360),
    ("Individual ABA Therapy + Caregiver Training", "60 minutes", 150),
]
FEE_NOTES = [
    ("First Visit", "Includes a 15-minute caregiver consultation and a 45-minute "
     "individual appointment with Ms. Jessie."),
    ("Three-Session Package", "Three individual ABA therapy sessions at a discounted "
     "total of $360."),
    ("Individual ABA Therapy + Caregiver Training", "Includes 45 minutes of individual "
     "therapy and 15 minutes of caregiver training."),
]

NAV = [
    ("Home", "/"),
    ("About", "/#about"),
    ("Services & Fees", "/#services"),
    ("Client Forms", "/client-forms"),
    ("Payments", "/payments"),
    ("Contact", "/#contact"),
]


def e(text):
    return escape(text, quote=True)


def ext(href, html_text):
    """Outside link that opens in a new tab and says so to screen readers."""
    return (f'<a href="{e(href)}" target="_blank" rel="noopener">{html_text}'
            '<span class="sr-only"> (opens in a new tab)</span></a>')


def text_link():
    return f'<a href="{SMS}">{PHONE}</a>'


def contact_ways():
    """'by text at 228-218-2629' (+ email once the mailbox works)."""
    out = f"by text at {text_link()}"
    if EMAIL_LIVE:
        out += f' or by email at <a href="mailto:{EMAIL}">{EMAIL}</a>'
    return out


# ---- Shared page parts -------------------------------------------------------
def nav_links(current):
    links = []
    for label, href in NAV:
        cur = ' aria-current="page"' if label == current else ""
        links.append(f'<a href="{href}"{cur}>{e(label)}</a>')
    return "\n        ".join(links)


def header(current):
    links = nav_links(current)
    return f"""<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/"><img src="/images/logo-mauve.webp" width="520" height="205" alt="Hawkins ABA Therapy home"></a>
    <nav class="nav" aria-label="Main">
        {links}
    </nav>
    <details class="menu">
      <summary>Menu</summary>
      <nav class="menu-panel" aria-label="Main">
        {links}
      </nav>
    </details>
  </div>
</header>"""


def footer():
    email = f'<br>\n      <a href="mailto:{EMAIL}">{EMAIL}</a>' if EMAIL_LIVE else ""
    return f"""<footer class="site-footer">
  <div class="wrap footer-inner">
    <address class="footer-nap">
      <strong>{e(LEGAL_NAME)}</strong><br>
      {e(STREET)}<br>
      {e(CITY)}, {REGION} {ZIP}<br>
      <a href="{SMS}" aria-label="Text {PHONE}">{PHONE}</a>{email}
    </address>
    <nav class="footer-links" aria-label="Notices">
      <a href="/privacy">Privacy notices</a>
      <a href="/client-rights">Client rights</a>
      <a href="/client-rights#credentials">Credential verification</a>
      <a href="/client-rights#good-faith-estimate">Good Faith Estimate</a>
    </nav>
  </div>
  <div class="wrap footer-base">
    <p>&copy; 2026 {e(LEGAL_NAME)}</p>
    <p>Individualized ABA therapy and caregiver training in Ocean Springs, on the Mississippi Gulf Coast.</p>
  </div>
</footer>"""


# ---- Structured data -----------------------------------------------------------
def organization():
    offers = []
    for (svc, dur, fee), detail in zip(FEES, [
            "A 15-minute caregiver consultation and a 45-minute individual appointment",
            "One-on-one session",
            "Three individual sessions of 45 minutes each",
            "45 minutes of individual therapy and 15 minutes of caregiver training"]):
        offers.append({
            "@type": "Offer",
            "name": f"{svc} ({dur})",
            "description": detail,
            "price": f"{fee}.00",
            "priceCurrency": "USD",
            "itemOffered": {"@type": "Service", "name": "Caregiver Training" if "Caregiver" in svc
                            else "Individual ABA Therapy"},
        })
    org = {
        "@type": "MedicalBusiness",
        "@id": f"{SITE}/#organization",
        "name": NAME,
        "legalName": LEGAL_NAME,
        "url": f"{SITE}/",
        "logo": {"@type": "ImageObject", "url": f"{SITE}/images/logo-mauve.webp",
                 "width": 520, "height": 205},
        "image": [f"{SITE}/images/og-share.jpg", f"{SITE}/images/jessie-hawkins.webp"],
        "description": ("Individualized ABA therapy and caregiver training for children and "
                        "adolescents in Ocean Springs, Mississippi, provided directly by "
                        "Jessie Hawkins, BCBA, LBA."),
        "telephone": "+1-228-218-2629",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": STREET,
            "addressLocality": CITY,
            "addressRegion": REGION,
            "postalCode": ZIP,
            "addressCountry": "US",
        },
        "hasMap": MAPS,
        "areaServed": [
            {"@type": "City", "name": "Ocean Springs",
             "containedInPlace": {"@type": "State", "name": "Mississippi"}},
            {"@type": "Place", "name": "Mississippi Gulf Coast"},
        ],
        "founder": {"@id": f"{SITE}/#jessie"},
        "employee": {"@id": f"{SITE}/#jessie"},
        "knowsAbout": ["Applied behavior analysis", "ABA therapy", "Behavioral intervention",
                       "Caregiver training", "Social-emotional development",
                       "Emotional regulation", "Social skills"],
        "priceRange": "$125–$150",
        "currenciesAccepted": "USD",
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Session fees",
                            "itemListElement": offers},
    }
    if EMAIL_LIVE:
        org["email"] = EMAIL
    return org


def person():
    return {
        "@type": "Person",
        "@id": f"{SITE}/#jessie",
        "name": "Jessie Hawkins",
        "alternateName": "Jessica Pinkerton Hawkins",
        "honorificSuffix": CREDS_FULL,
        "jobTitle": "Board Certified Behavior Analyst",
        "description": ("Board Certified Behavior Analyst and Mississippi Licensed Behavior "
                        "Analyst providing individualized ABA therapy and caregiver training "
                        "in Ocean Springs, Mississippi."),
        "image": f"{SITE}/images/jessie-hawkins.webp",
        "url": f"{SITE}/#about",
        "worksFor": {"@id": f"{SITE}/#organization"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "University of Mississippi"},
        "knowsAbout": ["Applied behavior analysis", "Functional behavior assessment",
                       "Special education", "Social-emotional development"],
        "hasCredential": [
            {"@type": "EducationalOccupationalCredential",
             "name": "Board Certified Behavior Analyst (BCBA)",
             "credentialCategory": "certification",
             "url": BACB_VERIFY,
             "recognizedBy": {"@type": "Organization",
                              "name": "Behavior Analyst Certification Board", "url": BACB}},
            {"@type": "EducationalOccupationalCredential",
             "name": "Mississippi Licensed Behavior Analyst (LBA)",
             "credentialCategory": "license",
             "identifier": LICENSE_NO,
             "url": LICENSE_VERIFY,
             "recognizedBy": {"@type": "GovernmentOrganization",
                              "name": "Mississippi Autism Board", "url": MSAB}},
            {"@type": "EducationalOccupationalCredential",
             "name": ("Master's degree in Curriculum and Instruction with an emphasis in "
                      "Special Education"),
             "credentialCategory": "degree",
             "recognizedBy": {"@type": "CollegeOrUniversity",
                              "name": "University of Mississippi"}},
        ],
    }


def json_ld(url, title, desc):
    graph = [
        organization(),
        person(),
        {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": NAME,
         "publisher": {"@id": f"{SITE}/#organization"}, "inLanguage": "en-US"},
        {"@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": title,
         "description": desc, "isPartOf": {"@id": f"{SITE}/#website"},
         "about": {"@id": f"{SITE}/#organization"}, "inLanguage": "en-US"},
    ]
    data = json.dumps({"@context": "https://schema.org", "@graph": graph},
                      indent=2, ensure_ascii=False)
    return data.replace("</", "<\\/")


# ---- Page shell ----------------------------------------------------------------
def write_page(slug, title, desc, body, current=None, index=True):
    url = f"{SITE}/" if slug == "index" else f"{SITE}/{slug}"
    if index:
        meta = f"""<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/images/og-share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Hawkins ABA Therapy: individualized ABA therapy with Jessie Hawkins, M.Ed., BCBA, LBA, in Ocean Springs, Mississippi">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{json_ld(url, title, desc)}
</script>"""
    else:
        meta = '<meta name="robots" content="noindex">'
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#FAF6F0">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/newsreader-36-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/styles.css?v={ASSET_VER}">
<script src="/assets/site.js?v={ASSET_VER}" defer></script>
{meta}
</head>
<body>
{header(current)}
<main id="main">
{body.strip()}
</main>
{footer()}
</body>
</html>
"""
    (ROOT / f"{slug}.html").write_text(html, encoding="utf-8", newline="\n")
    return url


# ---- Reusable content blocks ---------------------------------------------------
def fee_table():
    rows = "\n".join(f"""    <tr>
      <th scope="row"><span class="svc">{e(svc)}</span><span class="dur-inline">{e(dur)}</span></th>
      <td class="col-dur">{e(dur)}</td>
      <td class="col-fee"><span class="price">${fee}</span></td>
    </tr>""" for svc, dur, fee in FEES)
    return f"""<table class="fees">
  <caption class="sr-only">Session fees</caption>
  <thead>
    <tr><th scope="col">Service</th><th scope="col" class="col-dur">Duration</th><th scope="col" class="col-fee">Fee</th></tr>
  </thead>
  <tbody>
{rows}
  </tbody>
</table>"""


def fee_notes():
    items = "\n".join(f"  <div><dt>{e(t)}</dt><dd>{e(d)}</dd></div>" for t, d in FEE_NOTES)
    return f'<dl class="fee-notes">\n{items}\n</dl>'


GFE_SUMMARY = """<p class="fine"><strong>Good Faith Estimate:</strong> clients who are uninsured or not using insurance have the right to receive a Good Faith Estimate of expected charges. <a href="/client-rights#good-faith-estimate">Read the notice</a></p>"""


def nested_photos():
    """Photo row for the Contact section; empty until NESTED_PHOTOS is filled in."""
    if not NESTED_PHOTOS:
        return ""
    imgs = "\n".join(
        f'        <img src="{e(src)}" width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async">'
        for src, alt, w, h in NESTED_PHOTOS[:2])
    return f"""
      <figure class="place-photos">
{imgs}
        <figcaption>{LOCATED_AT}, {STREET}, {CITY}</figcaption>
      </figure>"""


def split(section_id, title, inner):
    return f"""<section class="section" id="{section_id}" aria-labelledby="{section_id}-title">
  <div class="wrap split">
    <div class="split-head"><h2 id="{section_id}-title">{title}</h2></div>
    <div class="split-body">
{inner.strip()}
    </div>
  </div>
</section>"""


# ---- Pages -----------------------------------------------------------------------
def home():
    areas = [
        "Emotional and behavioral regulation",
        "Social skills and interpersonal relationships",
        "Self-management and impulse control",
        "Coping skills and frustration tolerance",
        "Behavioral flexibility and adaptability",
        "Functional communication and self-advocacy",
        "Problem-solving and decision-making",
        "Behaviors that interfere with daily functioning",
        "Independence and adaptive skill development",
    ]
    area_items = "\n".join(f"          <li>{e(a)}</li>" for a in areas)
    email_row = (f'\n        <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>'
                 if EMAIL_LIVE else "")
    body = f"""
<section class="hero" aria-labelledby="hero-title">
  <div class="wrap hero-grid">
    <figure class="hero-photo">
      <img src="/images/jessie-hawkins.webp" width="459" height="459" alt="Jessie Hawkins, Board Certified Behavior Analyst" fetchpriority="high">
    </figure>
    <div class="hero-text">
      <h1 id="hero-title">Individualized ABA Therapy</h1>
      <p class="hero-lead">Evidence-based behavioral therapy and caregiver training for children and adolescents, with an emphasis on social-emotional development, behavioral regulation and skill acquisition.</p>
      <p class="hero-who"><strong>Jessie Hawkins, {CREDS}</strong> <span>Ocean Springs, Mississippi</span></p>
      <a class="btn" href="#contact">Contact Jessie</a>
    </div>
  </div>
</section>

{split("approach", "Clinical Approach", '''
      <p>Hawkins ABA Therapy provides individualized intervention grounded in the science of applied behavior analysis.</p>
      <p>Behavioral assessment, evidence-based intervention, individualized treatment goals and ongoing evaluation of progress guide the therapeutic process.</p>
      <p>By examining the factors that influence behavior, Jessie develops individualized strategies to address behavioral concerns and promote meaningful skill development.</p>
      <p>Intervention is tailored to each client’s strengths, developmental level, behavioral needs and individual circumstances.</p>
      <p>Particular emphasis is placed on developing practical skills that support emotional and behavioral regulation, social functioning, independence and everyday life.</p>
      <p>A positive therapeutic relationship, respect for individuality and collaboration with caregivers are integral to the therapeutic process.</p>
''')}

{split("about", "About Jessie", f'''
      <p class="creds">Jessie Hawkins, {CREDS_FULL}</p>
      <p>Jessie Hawkins is a Board Certified Behavior Analyst and Mississippi Licensed Behavior Analyst with a master’s degree in Curriculum and Instruction with an emphasis in Special Education from the University of Mississippi.</p>
      <p>Her professional background includes extensive experience in special education, behavior intervention and social-emotional development. She currently serves as an elementary school behavior specialist and previously worked as a special education teacher.</p>
      <p>Her experience includes functional behavior assessment, individualized intervention planning, direct behavioral intervention, skill acquisition, caregiver and educator collaboration, and data-based evaluation of progress.</p>
      <p>Through Hawkins ABA Therapy, Jessie provides individualized behavioral services designed to address the specific needs of each client.</p>
      <p>All therapy sessions are conducted directly by Jessie.</p>
''')}

{split("services", "Services", f'''
      <div class="sub" id="individual-aba-therapy">
        <h3>Individual ABA Therapy</h3>
        <p>One-on-one behavioral therapy provided directly by Jessie Hawkins, BCBA, LBA.</p>
        <p>Services are individualized and informed by behavioral assessment, identified areas of need and clinically appropriate treatment goals.</p>
        <p class="areas-label">Areas of intervention may include:</p>
        <ul class="areas">
{area_items}
        </ul>
        <p>Treatment goals, intervention strategies and service recommendations are determined on a case-by-case basis.</p>
      </div>
      <div class="sub" id="caregiver-training">
        <h3>Caregiver Training</h3>
        <p>Individualized caregiver training is available to help families better understand behavior, address behavioral concerns and support skill development across everyday environments.</p>
        <p>Caregiver collaboration promotes the application and maintenance of skills beyond individual therapy sessions.</p>
      </div>
      <div class="sub" id="who-can-receive-services">
        <h3>Who Can Receive Services?</h3>
        <p>Services are available for children and adolescents from preschool through age 19.</p>
        <p>An autism diagnosis is not required for private-pay services.</p>
        <p>The appropriateness of services, treatment goals and recommended frequency are determined individually based on each client’s needs.</p>
      </div>
''')}

{split("fees", "Fees &amp; Insurance", f'''
{fee_table()}
{fee_notes()}
<p class="key-line">Advance payment is required to secure confirmed private-pay appointments.</p>
{GFE_SUMMARY}
      <div class="sub" id="insurance">
        <h3>Insurance</h3>
        <p>Insurance-funded ABA services for individuals with an autism diagnosis are being arranged on a case-by-case basis.</p>
        <p>Please contact Jessie directly regarding specific insurance plans, eligibility and coverage.</p>
      </div>
''')}

{split("resources", "Client Resources", '''
      <ul class="link-list">
        <li><a href="/client-forms"><span class="link-title">Client Forms</span><span class="link-desc">Access paperwork needed to begin services.</span></a></li>
        <li><a href="/payments"><span class="link-title">Make a Payment</span><span class="link-desc">Submit payment for confirmed appointments.</span></a></li>
      </ul>
''')}

{split("contact", "Contact &amp; Scheduling", f'''
      <p class="contact-org"><strong>{e(LEGAL_NAME)}</strong> Jessie Hawkins, {CREDS}</p>
      <dl class="details">
        <div><dt>Location</dt><dd>Located at {LOCATED_AT}<br>{STREET}<br>{CITY}, {REGION} {ZIP}<br>{ext(MAPS, "Directions in Google Maps")}</dd></div>
        <div><dt>Availability</dt><dd>By appointment</dd></div>
        <div><dt>Text</dt><dd>{text_link()}</dd></div>{email_row}
      </dl>{nested_photos()}
      <p>Contact Jessie directly for inquiries regarding services, availability, scheduling or insurance coverage.</p>
      <p class="caution">Please do not send confidential clinical information via ordinary text or email.</p>
''')}
"""
    return write_page(
        "index",
        "Hawkins ABA Therapy | ABA & Behavioral Therapy in Ocean Springs, MS",
        ("Individualized ABA therapy and caregiver training for children and adolescents in "
         "Ocean Springs, Mississippi. Direct services provided by Jessie Hawkins, BCBA, LBA, "
         "with an emphasis on social-emotional development and behavioral regulation."),
        body, current="Home")


def page_head(title, lede, extra=""):
    return f"""<section class="page-head">
  <div class="wrap">
    <h1>{title}</h1>
    <p class="lede">{lede}</p>{extra}
  </div>
</section>"""


def client_forms():
    if FORMS:
        items = "\n".join(
            f'      <li><a href="{e(href)}">{e(title)}</a> <span class="muted">(PDF)</span>'
            f"<p>{e(desc)}</p></li>" for title, href, desc in FORMS)
        docs = f"""<p>Blank forms may be downloaded below.</p>
    <ul class="doc-list">
{items}
    </ul>"""
    else:
        docs = f"<p>To request client paperwork, contact Jessie {contact_ways()}.</p>"
    secure = f"\n    <p>{SECURE_SUBMIT}</p>" if SECURE_SUBMIT else ""
    body = page_head("Client Forms", "Paperwork needed to begin services with Hawkins ABA Therapy.") + f"""
<div class="page-body">
  <div class="wrap">
  <section class="block" aria-labelledby="paperwork-title">
    <h2 id="paperwork-title">Paperwork</h2>
    {docs}
  </section>
  <section class="block" aria-labelledby="submitting-title">
    <h2 id="submitting-title">Submitting completed forms</h2>
    <p>Completed documents containing confidential information must be submitted securely or provided in person.</p>{secure}
    <p>Please do not send completed forms or other confidential clinical information via ordinary text or email.</p>
  </section>
  </div>
</div>"""
    return write_page(
        "client-forms", "Client Forms | Hawkins ABA Therapy",
        ("Client paperwork for Hawkins ABA Therapy in Ocean Springs, Mississippi, and how to "
         "submit completed forms securely."),
        body, current="Client Forms")


def payments():
    if PAYMENT_URL:
        who = f"{e(PAYMENT_PROVIDER)}’s" if PAYMENT_PROVIDER else "the payment provider’s"
        pay = f"""
    <p><a class="btn" href="{e(PAYMENT_URL)}" target="_blank" rel="noopener">Make a Payment<span class="sr-only"> (opens the payment page in a new tab)</span></a></p>
    <p class="muted">Payments are completed on {who} secure page. Card details are never entered on this website.</p>"""
    else:
        pay = f"\n    <p>To arrange payment for a confirmed appointment, contact Jessie {contact_ways()}.</p>"
    body = page_head(
        "Payments",
        "Please confirm your appointment with Jessie before submitting payment. Advance "
        "payment is required to secure private-pay appointments.", pay) + f"""
<div class="page-body">
  <div class="wrap">
  <section class="block" aria-labelledby="fees-title">
    <h2 id="fees-title">Session Fees</h2>
{fee_table()}
{fee_notes()}
{GFE_SUMMARY}
  </section>
  </div>
</div>"""
    return write_page(
        "payments", "Payments | Hawkins ABA Therapy",
        ("Session fees and payment information for Hawkins ABA Therapy in Ocean Springs, "
         "Mississippi. Advance payment is required to secure private-pay appointments."),
        body, current="Payments")


def privacy():
    npp = ""
    if NPP_URL:
        npp = f"""
  <section class="block" aria-labelledby="npp-title">
    <h2 id="npp-title">Client health information</h2>
    <p>The Notice of Privacy Practices describes how client health information may be used and disclosed, and how to get access to it.</p>
    <p><a href="{e(NPP_URL)}">Notice of Privacy Practices (PDF)</a></p>
  </section>"""
    others = "Google Maps, the payment provider and credential registries" if PAYMENT_URL \
        else "Google Maps and credential registries"
    body = page_head(
        "Privacy Notices",
        "How this website handles information, and how to share information with the "
        "practice safely.") + f"""
<div class="page-body">
  <div class="wrap">
  <section class="block" aria-labelledby="website-title">
    <h2 id="website-title">This website</h2>
    <ul class="plain-list">
      <li>This website does not use analytics, advertising pixels or tracking cookies.</li>
      <li>It does not collect information through online forms.</li>
      <li>The website host may process standard technical information, such as IP addresses, to deliver and protect the site.</li>
      <li>Links to other websites, such as {others}, are covered by those websites’ own privacy policies.</li>
    </ul>
  </section>
  <section class="block" aria-labelledby="messages-title">
    <h2 id="messages-title">Text messages and email</h2>
    <p>Ordinary text messages and email are not secure. Please do not send confidential clinical information via ordinary text or email.</p>
    <p>Completed forms containing confidential information must be submitted securely or provided in person. See <a href="/client-forms">Client Forms</a>.</p>
  </section>{npp}
  <section class="block" aria-labelledby="privacy-questions-title">
    <h2 id="privacy-questions-title">Questions</h2>
    <p>Questions about privacy can be directed to Jessie Hawkins {contact_ways()}.</p>
  </section>
  </div>
</div>"""
    return write_page(
        "privacy", "Privacy Notices | Hawkins ABA Therapy",
        ("How the Hawkins ABA Therapy website handles information, and how to share "
         "confidential information with the practice safely."),
        body)


def client_rights():
    body = page_head(
        "Client Rights &amp; Notices",
        "Information for clients and caregivers about Good Faith Estimates, credentials, "
        "privacy and concerns.") + f"""
<div class="page-body">
  <div class="wrap">
  <section class="block" id="good-faith-estimate" aria-labelledby="gfe-title">
    <h2 id="gfe-title">Right to receive a Good Faith Estimate</h2>
    <p>Under federal law, health care providers need to give patients who don’t have certain types of health care coverage, or who are not using it, an estimate of their bill for health care items and services before those items or services are provided.</p>
    <ul class="plain-list">
      <li>Clients who are uninsured or self-pay have the right to receive a Good Faith Estimate for the total expected cost of services, upon request or when scheduling services.</li>
      <li>When services are scheduled at least 3 business days in advance, a written Good Faith Estimate is provided within 1 business day after scheduling. When services are scheduled at least 10 business days in advance, it is provided within 3 business days after scheduling. A Good Faith Estimate can also be requested before scheduling, and is then provided in writing within 3 business days of the request.</li>
      <li>If a bill is at least $400 more than the Good Faith Estimate, the bill can be disputed.</li>
      <li>Clients should keep a copy of the Good Faith Estimate to compare with any bills.</li>
    </ul>
    <p>For questions or more information about the right to a Good Faith Estimate, visit {ext(CMS_GFE, "cms.gov/nosurprises/consumers")}, email <a href="mailto:FederalPPDRQuestions@cms.hhs.gov">FederalPPDRQuestions@cms.hhs.gov</a>, or call <a href="tel:+18009853059">1-800-985-3059</a>.</p>
  </section>
  <section class="block" id="credentials" aria-labelledby="credentials-title">
    <h2 id="credentials-title">Credential verification</h2>
    <p>Jessie Hawkins’s credentials can be verified directly with the organizations that issue them.</p>
    <dl class="cred-list">
      <div><dt>Board Certified Behavior Analyst (BCBA)</dt><dd>Issued by the Behavior Analyst Certification Board. {ext(BACB_VERIFY, "Search the BACB certificant registry")}</dd></div>
      <div><dt>Mississippi Licensed Behavior Analyst (LBA)</dt><dd>License #{LICENSE_NO}, issued by the Mississippi Autism Board and listed under Jessica Pinkerton Hawkins. {ext(LICENSE_VERIFY, "View the license record")}</dd></div>
    </dl>
  </section>
  <section class="block" id="privacy-rights" aria-labelledby="privacy-rights-title">
    <h2 id="privacy-rights-title">Privacy</h2>
    <p>Information about privacy and safe communication is in the <a href="/privacy">Privacy Notices</a>.</p>
  </section>
  <section class="block" id="concerns" aria-labelledby="concerns-title">
    <h2 id="concerns-title">Questions or concerns</h2>
    <p>Questions or concerns about services can be directed to Jessie {contact_ways()}.</p>
    <p>Behavior analysts in Mississippi are licensed by the {ext(MSAB, "Mississippi Autism Board")}. The BCBA credential is issued by the Behavior Analyst Certification Board, which accepts {ext(BACB_ETHICS, "reports about professional conduct")}.</p>
  </section>
  </div>
</div>"""
    return write_page(
        "client-rights", "Client Rights & Notices | Hawkins ABA Therapy",
        ("Good Faith Estimate rights, credential verification and other notices for clients "
         "of Hawkins ABA Therapy in Ocean Springs, Mississippi."),
        body)


def not_found():
    body = page_head(
        "Page not found",
        "This page may have moved. Services, fees and contact details are on the homepage.",
        '\n    <p><a class="btn" href="/">Go to the homepage</a></p>')
    write_page("404", "Page not found | Hawkins ABA Therapy",
               "This page could not be found.", body, index=False)


def sitemap(urls):
    rows = "\n".join(f"  <url><loc>{u}</loc><lastmod>{LASTMOD}</lastmod></url>" for u in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{rows}\n</urlset>\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    urls = [home(), client_forms(), payments(), privacy(), client_rights()]
    not_found()
    sitemap(urls)
    print("built", len(urls) + 1, "pages:", ", ".join(urls))
