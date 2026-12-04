#!/usr/bin/env python3
"""Build the Hawkins Behavioral Services website (plain static HTML).

This file holds the page content. Edit it, then run from the site folder:

    python3 -I _src/build.py

It rewrites index.html, client-forms.html, payments.html, privacy.html,
client-rights.html, aba-therapy.html, professional.html, supervision.html,
404.html and sitemap.xml. Edit assets/styles.css,
assets/site.js, images and vercel.json directly. The wording follows
Jessie's revision notes ("website notes for claude", 11/30/26). On 12/1/26 Ben
asked for a simpler homepage with Jessie's photo in the hero. Keep it in the
third person, and invent no services, credentials, policies or insurance
arrangements.
"""
import json
from html import escape
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://hawkinsaba.com"
LASTMOD = "2026-12-04"
ASSET_VER = "20261204h"  # bump after editing assets/styles.css or assets/site.js
BRAND_VER = "20261204b"  # bump after updating the logo, icons or share image

# ---- Public brand and practice base -----------------------------------------
NAME = "Hawkins Behavioral Services"
CREDS = "M.Ed., BCBA, LBA"
JESSIE = "Jessie Pinkerton Hawkins"
PORTRAIT = "jessie-hawkins-rainwater.webp"
PRIVATE_PAY_FEE = 125
PRIVATE_PAY_OPTIONS = (
    ("individual-aba", "Individual ABA therapy", "45 minutes of ABA", PRIVATE_PAY_FEE),
    ("aba-and-caregiver-training", "ABA therapy plus caregiver training",
     "45 minutes of ABA and 15 minutes of caregiver training", 150),
)
PRIVATE_PAY_TERMS = (
    ("24 hours or more", "Text Jessie at least 24 hours before your visit to cancel or reschedule. You can apply your payment to a new visit or receive a full refund."),
    ("Late cancellations and missed visits", "A $50 fee applies if you cancel with less than 24 hours’ notice or miss the visit. Jessie refunds the rest of any prepayment. Text Jessie if illness or an emergency comes up."),
    ("If Jessie cancels", "You can apply your payment to a new visit or receive a full refund."),
)
TEXT_JESSIE = "Text Jessie at (228) 218-2629"
CITY, REGION = "Ocean Springs", "MS"
APPOINTMENT_LOCATIONS = (
    f"Sessions may be held at Nested Therapy in {CITY} or on campus with school approval. "
    "Jessie will confirm the location and arrival instructions when you schedule."
)
PHONE = "228-218-2629"
SMS = "sms:+12282182629"
EMAIL = "jessie@hawkinsaba.com"
# Enable only after the mailbox receives and replies to a test message.
EMAIL_LIVE = False

BACB = "https://www.bacb.com/"
BACB_VERIFY = "https://www.bacb.com/verify-certification/"
BACB_ETHICS = "https://www.bacb.com/ethics-information/reporting-to-ethics-department/"
BCBA_NO = "1-26-2850591"
SUPERVISIONSPOT = "https://www.supervisionspot.com/"
LICENSE_NO = "261047"
LICENSE_VERIFY = "https://www.msautismboard.ms.gov/secure/licenseverificationdetails.asp?ID=531"
MSAB = "https://www.msautismboard.ms.gov/"
CMS_GFE = "https://www.cms.gov/nosurprises/consumers"
VENMO_RECIPIENT = "hawkinsbehavioralservices"

# ---- Items still being finalized (Jessie's notes, section 10) ---------------
# Nothing shows for these until they are filled in, so the site never links to
# an unfinished document or a payment page that doesn't exist.
CARD_PAYMENT_URLS = {}   # Map a PRIVATE_PAY_OPTIONS identifier to its verified hosted checkout URL.
SECURE_SUBMIT = None     # one sentence on how to submit completed paperwork securely
NPP_URL = None           # Notice of Privacy Practices PDF, once final
FORMS = [
    # Finalized documents only; put the PDFs in /forms/. Each entry is
    # (title, link, one-line description), for example:
    # ("Client Intake Paperwork", "/forms/client-intake.pdf",
    #  "Background information needed before the first visit."),
]
NAV = [
    ("Services", [
        ("All Services", "/#services"),
        ("Individual ABA Therapy", "/aba-therapy"),
        ("Caregiver Training", "/aba-therapy#caregiver-training"),
        ("School-Based ABA Therapy", "/aba-therapy#school-aba"),
        ("Professional Inquiries", "/professional"),
        ("School-Based Behavior Consultation", "/professional#school-title"),
        ("Behavior Consultation for Organizations", "/professional#organizations-title"),
        ("BCBA Fieldwork Supervision", "/supervision"),
        ("Juvenile Justice & Youth Program Partnerships", "/professional#youth-title"),
    ]),
    ("Meet Jessie", "/#about"),
    ("Fees & Insurance", [
        ("Fees & Insurance Overview", "/#insurance"),
        ("Payments", "/payments"),
        ("Good Faith Estimates", "/client-rights#good-faith-estimate"),
    ]),
    ("Contact", [
        ("Contact Details", "/#contact"),
        ("Client Forms", "/client-forms"),
        ("Privacy Notices", "/privacy"),
        ("Client Rights & Notices", "/client-rights"),
    ]),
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
    def link(label, href):
        cur = ' aria-current="page"' if label == current else ""
        return f'<a href="{href}"{cur}>{e(label)}</a>'

    links = []
    for label, destination in NAV:
        if isinstance(destination, str):
            links.append(link(label, destination))
        else:
            submenu = "\n          ".join(link(name, href) for name, href in destination)
            links.append(f'''<details class="nav-group" data-menu>
          <summary>{e(label)}</summary>
          <div class="nav-submenu">
          {submenu}
          </div>
        </details>''')
    links.append(f'<a class="nav-text" href="{SMS}">{TEXT_JESSIE}</a>')
    return "\n        ".join(links)


def header(current):
    links = nav_links(current)
    return f"""<a class="skip-link" href="#main">Skip to main content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/"><img src="/images/hawkins-wordmark.svg?v={BRAND_VER}" width="637" height="226" alt="{e(NAME)} home"></a>
    <nav class="nav" aria-label="Main">
        {links}
    </nav>
    <details class="menu" data-menu>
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
    <div class="footer-contact">
      <strong>{e(NAME)}</strong><br>
      Based in {CITY}, {REGION}<br>
      <a href="{SMS}" aria-label="Text {PHONE}">{PHONE}</a>{email}
    </div>
    <nav class="footer-links" aria-label="Client resources and notices">
      <a href="/client-forms">Client Forms</a>
      <a href="/payments">Payments</a>
      <a id="professional" href="/professional">Professional inquiries</a>
      <a href="/supervision">BCBA Fieldwork Supervision</a>
      <a href="/privacy">Privacy notices</a>
      <a href="/client-rights">Client rights</a>
      <a href="/client-rights#credentials">Credential verification</a>
      <a href="/client-rights#good-faith-estimate">Good Faith Estimate</a>
    </nav>
  </div>
  <div class="wrap footer-base">
    <p>&copy; 2026 {e(NAME)}</p>
  </div>
</footer>"""


# ---- Structured data -----------------------------------------------------------
def organization():
    org = {
        "@type": "Organization",
        "@id": f"{SITE}/#organization",
        "name": NAME,
        "url": f"{SITE}/",
        "logo": {"@type": "ImageObject", "url": f"{SITE}/images/hawkins-wordmark.svg",
                 "width": 637, "height": 226},
        "image": [f"{SITE}/images/og-share.jpg", f"{SITE}/images/{PORTRAIT}"],
        "description": ("Individualized ABA therapy and caregiver training for children and "
                        "adolescents in Ocean Springs, Mississippi, provided directly by "
                        "Jessie Hawkins, BCBA, LBA. Professional inquiries include school-based "
                        "consultation and BCBA fieldwork supervision through SupervisionSpot."),
        "telephone": "+1-228-218-2629",
        "founder": {"@id": f"{SITE}/#jessie"},
        "employee": {"@id": f"{SITE}/#jessie"},
        "knowsAbout": ["Applied behavior analysis", "ABA therapy", "Behavioral intervention",
                       "Caregiver training", "Social-emotional development",
                       "Emotional regulation", "Social skills"],
        "makesOffer": {"@type": "Offer", "price": PRIVATE_PAY_FEE, "priceCurrency": "USD",
                       "itemOffered": {"@type": "Service", "name": "Individual private-pay ABA session"}},
    }
    if EMAIL_LIVE:
        org["email"] = EMAIL
    return org


def person():
    return {
        "@type": "Person",
        "@id": f"{SITE}/#jessie",
        "name": JESSIE,
        "alternateName": "Jessica Pinkerton Hawkins",
        "honorificSuffix": CREDS,
        "jobTitle": "Board Certified Behavior Analyst",
        "description": ("Board Certified Behavior Analyst and Mississippi Licensed Behavior "
                        "Analyst providing individualized ABA therapy and caregiver training "
                        "in Ocean Springs, Mississippi."),
        "image": f"{SITE}/images/{PORTRAIT}",
        "url": f"{SITE}/#about",
        "worksFor": {"@id": f"{SITE}/#organization"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "University of Mississippi"},
        "knowsAbout": ["Applied behavior analysis", "Functional behavior assessment",
                       "Special education", "Social-emotional development"],
        "hasCredential": [
            {"@type": "EducationalOccupationalCredential",
             "name": "Board Certified Behavior Analyst (BCBA)",
             "credentialCategory": "certification",
             "identifier": BCBA_NO,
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
<meta property="og:image" content="{SITE}/images/og-share.jpg?v={BRAND_VER}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(NAME)}: ABA therapy, behavior consultation, and BCBA fieldwork supervision with {e(JESSIE)}">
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
<meta name="theme-color" content="#f7f4ed">
<link rel="icon" href="/favicon.svg?v={BRAND_VER}" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v={BRAND_VER}">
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
    with (ROOT / f"{slug}.html").open("w", encoding="utf-8", newline="\n") as page:
        page.write(html)
    return url


# ---- Reusable content blocks ---------------------------------------------------
def private_pay_rates():
    entries = []
    for key, label, duration, price in PRIVATE_PAY_OPTIONS:
        venmo_query = urlencode({
            "txn": "pay",
            "recipients": VENMO_RECIPIENT,
            "amount": f"{price:.2f}",
            "audience": "private",
            "note": "Payment",
        })
        venmo_url = f"https://account.venmo.com/payment-link?{venmo_query}"
        venmo_button = (f'<a class="btn" href="{e(venmo_url)}">Pay ${price} with Venmo'
                        f'<span class="sr-only"> for {e(label)}</span></a>')
        checkout = CARD_PAYMENT_URLS.get(key)
        card_button = ""
        if checkout:
            card_button = (f' <a href="{e(checkout)}" target="_blank" rel="noopener noreferrer">'
                           f'Pay ${price} by card<span class="sr-only"> for {e(label)} (opens in a new tab)</span></a>')
        entries.append(f"<li><strong>{e(label)}</strong><p>{e(duration)}</p>"
                       f'<p class="hero-actions">{venmo_button}{card_button}</p></li>')
    return '<ul class="doc-list">' + "\n".join(entries) + '</ul>'


GFE_SUMMARY = """<p class="fine"><strong>Good Faith Estimate:</strong> clients who are uninsured or not using insurance have the right to receive a Good Faith Estimate of expected charges. <a href="/client-rights#good-faith-estimate">Read the notice</a></p>"""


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
    email = (f'<p>For general questions, email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>') if EMAIL_LIVE else ""
    texting = f'<a class="btn" href="{SMS}">{TEXT_JESSIE}</a>'
    body = f"""
<section class="hero" aria-labelledby="hero-title">
  <div class="wrap hero-grid">
    <div>
      <h1 id="hero-title">Behavioral Services &amp; Supervision</h1>
      <p class="hero-lead">Jessie provides behavioral support and one-on-one applied behavior analysis (ABA) for children and teens from Pre&#8209;K through age 19. She also offers caregiver training and behavior consultation for schools and organizations.</p>
      <div class="hero-actions">
        {texting}
        <a href="#services">See services</a>
      </div>
      <section class="visit-details" id="therapy-visits" aria-labelledby="therapy-visits-title">
        <h2 id="therapy-visits-title">Appointment Locations</h2>
        <p>{APPOINTMENT_LOCATIONS}</p>
        <p><strong>${PRIVATE_PAY_FEE}</strong> per individual private-pay ABA session.</p>
      </section>
      <p class="hero-professional">Connect with Jessie through SupervisionSpot for BCBA fieldwork supervision. She also welcomes partnership inquiries as she develops her work in juvenile justice and youth programs.</p>
    </div>
    <figure class="hero-photo">
      <img src="/images/{PORTRAIT}" width="459" height="459" alt="{JESSIE}, Board Certified Behavior Analyst" fetchpriority="high">
      <figcaption><strong>{JESSIE}</strong><span>{CREDS}</span></figcaption>
    </figure>
  </div>
</section>
""" + split("services", "Services", """
      <div class="service-groups">
        <div>
          <h3>For families</h3>
          <ul class="service-links" role="list">
            <li><a href="/aba-therapy#individual-aba">Individual ABA Therapy</a></li>
            <li><a href="/aba-therapy#caregiver-training">Caregiver Training</a></li>
            <li><a href="/aba-therapy#school-aba">School-Based ABA Therapy</a></li>
          </ul>
        </div>
        <div>
          <h3>For schools, organizations &amp; trainees</h3>
          <ul class="service-links" role="list">
            <li><a href="/professional#school-title">School-Based Behavior Consultation</a></li>
            <li><a href="/professional#organizations-title">Behavior Consultation for Organizations</a></li>
            <li><a href="/supervision">BCBA Fieldwork Supervision</a></li>
            <li><a href="/professional#youth-title">Juvenile Justice &amp; Youth Program Partnerships</a></li>
          </ul>
        </div>
      </div>
""") + split("about", "Meet Jessie", f"""
      <p class="creds">{JESSIE}, {CREDS}</p>
      <p>Jessie is a Board Certified Behavior Analyst and Mississippi Licensed Behavior Analyst. She previously worked as a special education teacher and a behavior specialist. She also welcomes BCBA fieldwork supervision inquiries through {ext(SUPERVISIONSPOT, "SupervisionSpot")}.</p>
      <p>She earned a B.B.A. from the University of Houston, an M.Ed. in Curriculum and Instruction with an emphasis in special education from the University of Mississippi (Ole Miss), and a graduate certificate in applied behavior analysis from Mississippi State University.</p>
""") + split("insurance", "Fees &amp; Insurance", f"""
      <p><strong>${PRIVATE_PAY_FEE} per individual private-pay ABA session.</strong> Ask about private pay with or without an autism diagnosis.</p>
      <p>For insurance questions about ABA related to an autism diagnosis, text Jessie with your plan name. Jessie checks coverage and any prior authorization requirements before scheduling an insurance-funded visit.</p>
      <p><a href="/payments">Pay for a visit</a> · <a href="/client-rights#good-faith-estimate">Good Faith Estimates</a></p>
""") + split("contact", "Contact", f"""
      <p>Text Jessie to ask about appointments, school services, or supervision. Save medical information and insurance documents for secure intake.</p>
      <p>{texting}</p>{email}
      <p><a href="/client-forms">How to complete client forms</a></p>
""")
    return write_page(
        "index", f"ABA Therapy in Ocean Springs, MS | {NAME}",
        ("ABA therapy and caregiver training in Ocean Springs, MS, plus school-based behavior "
         "consultation and BCBA fieldwork supervision with Jessie Pinkerton Hawkins."),
        body)


def family_aba():
    body = page_head(
        "ABA Therapy &amp; Caregiver Training",
        "Individualized support for children and teens from Pre-K through age 19 and the people who care for them.",
    ) + f"""
<div class="page-body">
  <div class="wrap">
    <section class="block" id="individual-aba" aria-labelledby="individual-title">
      <h2 id="individual-title">Individual ABA Therapy</h2>
      <p>Jessie provides one-on-one applied behavior analysis (ABA) for children and teens. She assesses each child’s strengths and support needs. When behavior gets in the way of learning or participation, she looks at what happens before and after it to understand what may be contributing.</p>
      <p>Jessie uses what she learns and the family’s priorities to develop an individualized treatment plan. Goals are measurable and may focus on communication, social skills, emotional regulation, or independence in daily routines. She tracks progress during sessions and uses the data to adjust the plan.</p>
      <p>Depending on your child’s goals, sessions might include practicing how to ask for help or a break, adjust to a change in routine, or use a coping strategy when something feels overwhelming.</p>
      <p>{APPOINTMENT_LOCATIONS}</p>
    </section>
    <section class="block" id="caregiver-training" aria-labelledby="caregiver-title">
      <h2 id="caregiver-title">Caregiver Training</h2>
      <p>Jessie coaches caregivers on strategies they can use at home to support treatment goals and help their child use new skills in everyday routines.</p>
    </section>
    <section class="block" id="school-aba" aria-labelledby="school-aba-title">
      <h2 id="school-aba-title">School-Based ABA Therapy</h2>
      <p>With school approval, individual sessions may be available on campus during the school day or aftercare. <a href="{SMS}">Text Jessie to ask about your school</a>.</p>
    </section>
    <section class="block" aria-labelledby="first-visit-title">
      <h2 id="first-visit-title">Your First Visit</h2>
      <p>Jessie meets with you and your child to learn what’s going well, hear your concerns, and get to know your child. You’ll discuss your priorities and what to expect if you decide to move forward.</p>
      <p>Individual private-pay ABA sessions are ${PRIVATE_PAY_FEE}. See <a href="/#insurance">fees and insurance</a> or <a href="/#therapy-visits">appointment locations</a>.</p>
    </section>
    {service_contact()}
  </div>
</div>"""
    return write_page(
        "aba-therapy", f"ABA Therapy & Caregiver Training in Ocean Springs, MS | {NAME}",
        "Learn about one-on-one ABA therapy, caregiver training and school-based ABA for children and teens with Jessie Pinkerton Hawkins.",
        body, current="Individual ABA Therapy")


def professional():
    body = page_head(
        "Behavior Consultation &amp; Partnerships",
        f"{JESSIE}, {CREDS}, is based in {CITY}, {REGION}, and provides on-site consultation by arrangement.",
    ) + f"""
<div class="page-body">
  <div class="wrap">
    <section class="block" aria-labelledby="school-title">
      <h2 id="school-title">School-Based Behavior Consultation</h2>
      <p>Jessie consults with school teams about behavior support, classroom routines, and strategies staff can use consistently.</p>
    </section>
    <section class="block" aria-labelledby="organizations-title">
      <h2 id="organizations-title">Behavior Consultation for Organizations</h2>
      <p>Jessie works with organizations to identify behavior support needs and discuss strategies staff can use in their program routines.</p>
    </section>
    <section class="block" aria-labelledby="fieldwork-title">
      <h2 id="fieldwork-title">BCBA Fieldwork Supervision</h2>
      <p>Trainees and university programs can inquire about supervision through {ext(SUPERVISIONSPOT, "SupervisionSpot")}. <a href="/supervision">See supervision and cohort inquiries.</a></p>
    </section>
    <section class="block" aria-labelledby="youth-title">
      <h2 id="youth-title">Juvenile justice and youth programs</h2>
      <p>Jessie is developing work in this area and welcomes partnership inquiries.</p>
    </section>
    {service_contact()}
  </div>
</div>"""
    return write_page(
        "professional", f"Behavior Consultation & Partnerships | {NAME}",
        "Behavior consultation for schools and organizations, BCBA fieldwork supervision, and youth-program partnership inquiries.",
        body, current="Professional Inquiries")


def supervision():
    body = page_head(
        "BCBA Fieldwork Supervision",
        f"{JESSIE}, {CREDS}, welcomes inquiries from individual trainees and university cohorts "
        f"through {ext(SUPERVISIONSPOT, 'SupervisionSpot')}.",
    ) + f"""
<div class="page-body">
  <div class="wrap">
    <section class="block" aria-labelledby="trainees-title">
      <h2 id="trainees-title">For BCBA trainees</h2>
      <p>Ask about availability, remote supervision, and whether your fieldwork setting is a fit. Include your program and when you hope to start.</p>
      <p>{ext(f"{BACB}fieldwork/", "BACB monthly and final fieldwork forms")}</p>
    </section>
    <section class="block" aria-labelledby="universities-title">
      <h2 id="universities-title">For colleges and universities</h2>
      <p>Program directors and practicum coordinators can contact Jessie about supervision for an upcoming BCBA trainee cohort. Include the expected cohort size and start date.</p>
    </section>
    {service_contact()}
  </div>
</div>"""
    return write_page(
        "supervision", f"BCBA Fieldwork Supervision | {NAME}",
        "Ask Jessie Pinkerton Hawkins about BCBA fieldwork supervision through SupervisionSpot for individual trainees and university cohorts.",
        body, current="BCBA Fieldwork Supervision")


def page_head(title, lede, extra=""):
    return f"""<section class="page-head">
  <div class="wrap">
    <h1>{title}</h1>
    <p class="lede">{lede}</p>{extra}
  </div>
</section>"""


def service_contact():
    return f"""<section class="block" id="service-contact" aria-labelledby="service-contact-title">
      <h2 id="service-contact-title">Contact Jessie</h2>
      <form class="contact-form" method="dialog" data-text-contact="{SMS}" aria-describedby="contact-form-note" hidden>
        <p>Enter your contact details to open a text you can review and send to Jessie.</p>
        <div class="contact-fields">
          <label>Name <input name="name" type="text" autocomplete="name" maxlength="100" required></label>
          <label>Email <input name="email" type="email" autocomplete="email" maxlength="160" required></label>
          <label>Phone <input name="phone" type="tel" autocomplete="tel" maxlength="32" required></label>
        </div>
        <p class="fine" id="contact-form-note">Save medical and insurance information for secure intake.</p>
        <button class="btn" type="submit">Continue by text</button>
        <p class="fine contact-fallback" aria-live="polite" hidden>If your text app opens without the message, you can copy it below.</p>
        <label class="contact-draft" hidden>Message to copy <textarea readonly rows="4"></textarea></label>
      </form>
      <p class="fine"><a href="{SMS}">{TEXT_JESSIE}</a></p>
    </section>"""


def client_forms():
    if FORMS:
        items = "\n".join(
            f'      <li><a href="{e(href)}">{e(title)}</a> <span class="muted">(PDF)</span>'
            f"<p>{e(desc)}</p></li>" for title, href, desc in FORMS)
        docs = f"""
    <p>Blank forms may be downloaded below.</p>
    <ul class="doc-list">
{items}
    </ul>"""
    else:
        docs = ""
    secure = f"\n    <p>{SECURE_SUBMIT}</p>" if SECURE_SUBMIT else ""
    lede = "Text Jessie to get started and ask how to complete your intake paperwork securely."
    if SECURE_SUBMIT:
        lede = "Text Jessie to get started. After you talk, she’ll send instructions for completing your intake paperwork securely."
    body = page_head(
        "Client Forms",
        lede,
        f'\n    <p><a class="btn" href="{SMS}">{TEXT_JESSIE}</a></p>',
    ) + f"""
<div class="page-body">
  <div class="wrap">
  <section class="block" aria-labelledby="paperwork-title">
    <h2 id="paperwork-title">What you’ll complete</h2>
    <p>Intake includes registration, emergency contacts, consent to services, and service and financial agreements. Jessie will send any insurance forms or information releases that apply to you.</p>
    <p>Ask Jessie for secure instructions for sharing completed forms and medical or insurance details.</p>{secure}{docs}
  </section>
  </div>
</div>"""
    return write_page(
        "client-forms", f"Client Forms | {NAME}",
        (f"Client paperwork for {NAME} in Ocean Springs, Mississippi, and how to "
         "submit completed forms securely."),
        body, current="Client Forms")


def payments():
    lede = "Confirm your appointment and amount with Jessie before paying. Advance payment reserves your private-pay visit."
    terms = "\n      ".join(f"<li><strong>{e(label)}.</strong> {e(detail)}</li>"
                            for label, detail in PRIVATE_PAY_TERMS)
    body = page_head(
        "Payments", lede, '<p><a href="#payment-terms">Review cancellation and refund terms</a></p>') + f"""
<div class="page-body">
  <div class="wrap">
  <section class="block" id="fees" aria-labelledby="fees-title">
    <h2 id="fees-title">Pay for your session</h2>
{private_pay_rates()}
    <p class="fine">In Venmo, check the amount and keep the payment Private. Use your invoice number or “Payment” in the note. Save medical and insurance details for secure intake.</p>
    <p><a href="{SMS}">Text Jessie with payment questions</a></p>
{GFE_SUMMARY}
  </section>
  <section class="block" id="payment-terms" aria-labelledby="payment-terms-title">
    <h2 id="payment-terms-title">Private-pay cancellation and refund terms</h2>
    <ul class="plain-list">
      {terms}
    </ul>
  </section>
  </div>
</div>"""
    return write_page(
        "payments", f"Payments | {NAME}",
        (f"Session fees and payment information for {NAME} in Ocean Springs, "
         "Mississippi. Confirm your appointment and amount with Jessie before paying."),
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
    others = "Venmo, the card payment provider, and credential registries" if CARD_PAYMENT_URLS else "Venmo and credential registries"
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
      <li>The service-page contact form uses the details you enter to prepare a draft in your text app. The website does not store your entries.</li>
      <li>The website host may process standard technical information, such as IP addresses, to deliver and protect the site.</li>
      <li>Links to other websites, such as {others}, are covered by those websites’ own privacy policies.</li>
    </ul>
  </section>
  <section class="block" aria-labelledby="messages-title">
    <h2 id="messages-title">Text messages and email</h2>
    <p>Ordinary text messages and email are not secure. Please do not send confidential clinical information via ordinary text or email.</p>
    <p>Ask Jessie for secure instructions for sharing completed forms and confidential information. See <a href="/client-forms">Client Forms</a>.</p>
  </section>{npp}
  <section class="block" aria-labelledby="privacy-questions-title">
    <h2 id="privacy-questions-title">Questions</h2>
    <p>Questions about privacy can be directed to Jessie Hawkins {contact_ways()}.</p>
  </section>
  </div>
</div>"""
    return write_page(
        "privacy", f"Privacy Notices | {NAME}",
        (f"How the {NAME} website handles information, and how to share "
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
      <li>Eligible uninsured or self-pay clients can receive a written estimate of expected charges on request or when scheduling at least 3 business days in advance.</li>
      <li>When you schedule 3 to 9 business days in advance, you’ll receive a written estimate within 1 business day after scheduling. When you schedule at least 10 business days in advance, you’ll receive it within 3 business days after scheduling. If you request an estimate before scheduling, you’ll receive it within 3 business days of your request.</li>
      <li>If a bill is at least $400 more than the Good Faith Estimate, the bill can be disputed.</li>
      <li>Clients should keep a copy of the Good Faith Estimate to compare with any bills.</li>
    </ul>
    <p>For questions or more information about the right to a Good Faith Estimate, visit {ext(CMS_GFE, "cms.gov/nosurprises/consumers")}, email <a href="mailto:FederalPPDRQuestions@cms.hhs.gov">FederalPPDRQuestions@cms.hhs.gov</a>, or call <a href="tel:+18009853059">1-800-985-3059</a>.</p>
  </section>
  <section class="block" id="credentials" aria-labelledby="credentials-title">
    <h2 id="credentials-title">Credential verification</h2>
    <p>Jessie Hawkins’s credentials can be verified directly with the organizations that issue them.</p>
    <dl class="cred-list">
      <div><dt>Board Certified Behavior Analyst (BCBA)</dt><dd>Certification #{BCBA_NO}, issued by the Behavior Analyst Certification Board. {ext(BACB_VERIFY, "Search the BACB certificant registry")}</dd></div>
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
        "client-rights", f"Client Rights & Notices | {NAME}",
        ("Good Faith Estimate rights, credential verification and other notices for clients "
         f"of {NAME} in Ocean Springs, Mississippi."),
        body)


def not_found():
    body = page_head(
        "Page not found",
        "This page may have moved. Services, fees and contact details are on the homepage.",
        '\n    <p><a class="btn" href="/">Go to the homepage</a></p>')
    write_page("404", f"Page not found | {NAME}",
               "This page could not be found.", body, index=False)


def sitemap(urls):
    rows = "\n".join(f"  <url><loc>{u}</loc><lastmod>{LASTMOD}</lastmod></url>" for u in urls)
    with (ROOT / "sitemap.xml").open("w", encoding="utf-8", newline="\n") as index:
        index.write(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{rows}\n</urlset>\n")


if __name__ == "__main__":
    urls = [home(), family_aba(), professional(), supervision(), client_forms(), payments(), privacy(), client_rights()]
    not_found()
    sitemap(urls)
    print("built", len(urls) + 1, "pages:", ", ".join(urls))
