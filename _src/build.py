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
SITE = "https://hawkinsbehavioral.com"
LASTMOD = "2026-12-04"
ASSET_VER = "20261204m"  # bump after editing assets/styles.css or assets/site.js
BRAND_VER = "20261204c"  # bump after updating the logo, icons or share image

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
CMS_GFE = "https://www.cms.gov/initiatives/your-patient-rights/medical-bill-rights/get-help/guides-resources/what-good-faith-estimate"
VENMO_RECIPIENT = "hawkinsbehavioralservices"
ABA_SERVICE = "ABA Therapy & Caregiver Training"
SCHOOL_SERVICE = "Special Education & School Behavior Support"
YOUTH_SERVICE = "Youth Justice Partnerships"
SUPERVISION_SERVICE = "BCBA Fieldwork Supervision"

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
        (ABA_SERVICE, "/aba-therapy"),
        ("School-Based ABA Therapy", "/aba-therapy#school-aba"),
        (SCHOOL_SERVICE, "/professional"),
        (YOUTH_SERVICE, "/professional#youth-title"),
        (SUPERVISION_SERVICE, "/supervision"),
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
      <a href="{SMS}">{TEXT_JESSIE}</a><br>
      Based in {CITY}, {REGION}{email}
    </div>
    <nav class="footer-links" aria-label="Client notices">
      <a href="/privacy">Privacy Notices</a>
      <a href="/client-rights">Client Rights</a>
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
        "description": ("ABA therapy and caregiver training in Ocean Springs, Mississippi. "
                        "Jessie Pinkerton Hawkins also offers school behavior consultation and "
                        "BCBA fieldwork supervision, and welcomes youth justice partnership inquiries."),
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
<meta property="og:image:alt" content="{e(NAME)} and {e(JESSIE)}. ABA therapy, school behavior support, youth justice, and BCBA fieldwork supervision.">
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
def venmo_payment_url(price):
    query = urlencode({
        "txn": "pay",
        "recipients": VENMO_RECIPIENT,
        "amount": f"{price:.2f}",
        "audience": "private",
        "note": "Payment",
    })
    return f"https://account.venmo.com/payment-link?{query}"


def venmo_qr_image(key):
    return f"images/venmo-pay-{key}.png"


def private_pay_rates():
    entries = []
    for key, label, duration, price in PRIVATE_PAY_OPTIONS:
        venmo_url = venmo_payment_url(price)
        venmo_button = (f'<a class="btn" href="{e(venmo_url)}">Pay ${price} with Venmo'
                        f'<span class="sr-only"> for {e(label)}</span></a>')
        checkout = CARD_PAYMENT_URLS.get(key)
        card_button = ""
        if checkout:
            card_button = (f' <a href="{e(checkout)}" target="_blank" rel="noopener noreferrer">'
                           f'Pay ${price} by card<span class="sr-only"> for {e(label)} (opens in a new tab)</span></a>')
        qr_src = e(f"/{venmo_qr_image(key)}?v={VENMO_RECIPIENT}-{price}")
        entries.append(f"""      <li>
        <strong>{e(label)}</strong><p>{e(duration)}</p>
        <p class="hero-actions">{venmo_button}{card_button}</p>
        <details class="payment-qr">
          <summary>Scan to pay ${price}</summary>
          <img src="{qr_src}" width="228" height="228" loading="lazy" alt="Venmo QR code for {e(label)}, ${price}">
          <p>Scan with your phone’s camera.</p>
        </details>
      </li>""")
    return '<ul class="doc-list">' + "\n".join(entries) + '</ul>'


GFE_SUMMARY = """<p class="fine">Paying without insurance? You can request a <a href="/client-rights#good-faith-estimate">Good Faith Estimate</a>.</p>"""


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
      <h1 id="hero-title">Behavior Support &amp; ABA Therapy</h1>
      <p class="hero-lead">Jessie provides one-on-one applied behavior analysis (ABA) for children and teens from Pre&#8209;K through age 19.</p>
      <div class="hero-actions">
        {texting}
        <a href="#services">See services</a>
      </div>
      <p class="visit-details" id="therapy-visits">ABA visits may take place at Nested Therapy in Ocean Springs, MS, or <a href="/aba-therapy#school-aba">at school</a>.</p>
    </div>
    <figure class="hero-photo">
      <img src="/images/{PORTRAIT}" width="459" height="459" alt="{JESSIE}, Board Certified Behavior Analyst" fetchpriority="high">
      <figcaption><a href="#about"><strong>{JESSIE}</strong></a><span>{CREDS}</span></figcaption>
    </figure>
  </div>
</section>
""" + split("services", "Services", f"""
      <ul class="service-links" role="list">
        <li><a href="/aba-therapy">{e(ABA_SERVICE)}</a></li>
        <li id="professional"><a href="/professional">{e(SCHOOL_SERVICE)}</a></li>
        <li><a href="/professional#youth-title">{e(YOUTH_SERVICE)}</a></li>
        <li><a href="/supervision">{e(SUPERVISION_SERVICE)}</a></li>
      </ul>
""") + split("about", "Meet Jessie", f"""
      <p>Jessie is a Board Certified Behavior Analyst and Mississippi Licensed Behavior Analyst. Her background includes work as a special education teacher and behavior specialist.</p>
      <p>She earned a B.B.A. from the University of Houston, an M.Ed. in Curriculum and Instruction with an emphasis in special education from the University of Mississippi (Ole Miss), and a graduate certificate in applied behavior analysis from Mississippi State University.</p>
      <p><a href="/client-rights#credentials">Verify Jessie’s credentials</a></p>
""") + split("insurance", "Fees &amp; Insurance", f"""
      <p><strong>${PRIVATE_PAY_FEE} for a 45-minute private-pay ABA session.</strong> Families can ask about private pay with or without an autism diagnosis.</p>
      <p>For ABA insurance coverage with an autism diagnosis, text Jessie your plan name. She checks benefits and authorization requirements before scheduling an insurance-funded visit.</p>
      <p><a href="/payments">Session prices and payments</a> · <a href="/client-rights#good-faith-estimate">Good Faith Estimates</a></p>
""") + split("contact", "Contact", f"""
      <p>{texting}</p>{email}
      <p>Use the <a href="/client-forms">client intake instructions</a> to share forms, medical information, and insurance documents securely.</p>
""")
    return write_page(
        "index", f"ABA Therapy in Ocean Springs, MS | {NAME}",
        ("ABA therapy in Ocean Springs, MS, special education and school behavior support, "
         "youth justice partnerships, and BCBA fieldwork supervision with Jessie Pinkerton Hawkins."),
        body)


def family_aba():
    body = page_head(e(ABA_SERVICE)) + f"""
<div class="page-body">
  <div class="wrap service-layout">
    {service_contact()}
    <div class="service-main">
    <section class="block" id="individual-aba" aria-labelledby="individual-title">
      <h2 id="individual-title">Individual ABA Therapy</h2>
      <p>Jessie assesses each child’s strengths and looks at what happens before and after behaviors that get in the way of learning or daily life. She sets measurable goals with the family and uses session data to adjust the treatment plan.</p>
      <p>Sessions might focus on asking for help or a break, coping with a change in routine, or completing daily tasks more independently.</p>
    </section>
    <section class="block" id="caregiver-training" aria-labelledby="caregiver-title">
      <h2 id="caregiver-title">Caregiver Training</h2>
      <p>Jessie coaches caregivers on prompting and reinforcing new skills and responding to challenging behavior during routines such as getting ready for school or doing homework.</p>
    </section>
    <section class="block" id="school-aba" aria-labelledby="school-aba-title">
      <h2 id="school-aba-title">School-Based ABA Therapy</h2>
      <p>With school approval, campus sessions may take place during the school day or aftercare. <a href="{SMS}">Text Jessie to ask about a visit at your school</a>.</p>
    </section>
    <section class="block" aria-labelledby="first-visit-title">
      <h2 id="first-visit-title">Your First Visit</h2>
      <p>Jessie confirms the <a href="/#therapy-visits">location</a> and arrival instructions when you schedule. At the first visit, she meets you and your child, asks about your priorities, and discusses next steps.</p>
      <p><a href="/#insurance">See fees and insurance</a></p>
    </section>
    </div>
  </div>
</div>"""
    return write_page(
        "aba-therapy", f"ABA Therapy & Caregiver Training in Ocean Springs, MS | {NAME}",
        "Learn about one-on-one ABA therapy, caregiver training and school-based ABA for children and teens with Jessie Pinkerton Hawkins.",
        body, current=ABA_SERVICE)


def professional():
    body = page_head("School Behavior Support &amp; Youth Justice") + f"""
<div class="page-body">
  <div class="wrap service-layout">
    {service_contact()}
    <div class="service-main">
    <section class="block" aria-labelledby="school-title">
      <h2 id="school-title">{e(SCHOOL_SERVICE)}</h2>
      <p>Jessie consults with special education staff and school teams on behavior that interferes with learning. She helps staff identify when difficulties occur, plan classroom supports, and use those strategies consistently. On-site consultation is available by arrangement.</p>
    </section>
    <section class="block" aria-labelledby="youth-title">
      <h2 id="youth-title">{e(YOUTH_SERVICE)}</h2>
      <p>Jessie welcomes inquiries from juvenile justice and youth programs interested in developing a partnership to support young people during daily routines and transitions.</p>
    </section>
    </div>
  </div>
</div>"""
    return write_page(
        "professional", f"School Behavior Support & Youth Justice | {NAME}",
        "School behavior consultation and special education support, plus partnership inquiries from juvenile justice and youth programs.",
        body, current=SCHOOL_SERVICE)


def supervision():
    body = page_head(
        e(SUPERVISION_SERVICE),
        extra=f"\n    <p>{ext(SUPERVISIONSPOT, 'Inquire through SupervisionSpot')}</p>",
    ) + f"""
<div class="page-body">
  <div class="wrap service-layout">
    {service_contact()}
    <div class="service-main">
    <section class="block" aria-labelledby="trainees-title">
      <h2 id="trainees-title">For BCBA trainees</h2>
      <p>When asking about supervision, include your program, fieldwork setting, and planned start date.</p>
      <p>{ext(f"{BACB}fieldwork/", "BACB monthly and final fieldwork verification forms")}</p>
    </section>
    <section class="block" aria-labelledby="universities-title">
      <h2 id="universities-title">For colleges and universities</h2>
      <p>Program directors and practicum coordinators can ask about supervision for a BCBA trainee cohort. Share the expected cohort size and start date.</p>
    </section>
    </div>
  </div>
</div>"""
    return write_page(
        "supervision", f"{SUPERVISION_SERVICE} | {NAME}",
        "Ask Jessie Pinkerton Hawkins about BCBA fieldwork supervision through SupervisionSpot for individual trainees and university cohorts.",
        body, current=SUPERVISION_SERVICE)


def page_head(title, lede="", extra=""):
    intro = f'\n    <p class="lede">{lede}</p>' if lede else ""
    return f"""<section class="page-head">
  <div class="wrap">
    <h1>{title}</h1>{intro}{extra}
  </div>
</section>"""


def service_contact():
    return f"""<aside class="service-aside" id="service-contact" aria-labelledby="service-contact-title">
      <h2 id="service-contact-title">Contact Jessie</h2>
      <form class="contact-form" method="dialog" data-text-contact="{SMS}" aria-describedby="contact-form-note" hidden>
        <p>Enter your details to prepare a text you can review and send.</p>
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
    </aside>"""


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
    body = page_head(
        "Client Forms",
        "Text Jessie for instructions on completing and returning your intake paperwork securely.",
        f'\n    <p><a class="btn" href="{SMS}">{TEXT_JESSIE}</a></p>',
    ) + f"""
<div class="page-body">
  <div class="wrap">
  <section class="block" aria-labelledby="paperwork-title">
    <h2 id="paperwork-title">Intake paperwork</h2>
    <p>Intake covers registration, emergency contact information, consent to services, and service and financial agreements. Jessie will send any insurance forms or releases you need.</p>{secure}{docs}
  </section>
  </div>
</div>"""
    return write_page(
        "client-forms", f"Client Forms | {NAME}",
        (f"Client paperwork for {NAME} in Ocean Springs, Mississippi, and how to "
         "submit completed forms securely."),
        body, current="Client Forms")


def payments():
    lede = "Once Jessie confirms your private-pay appointment, pay to reserve your visit."
    terms = "\n      ".join(f"<li><strong>{e(label)}.</strong> {e(detail)}</li>"
                            for label, detail in PRIVATE_PAY_TERMS)
    body = page_head(
        "Payments", lede, '<p><a href="#payment-terms">Review cancellation and refund terms</a></p>') + f"""
<div class="page-body">
  <div class="wrap">
  <section class="block" id="fees" aria-labelledby="fees-title">
    <h2 id="fees-title">Pay for your session</h2>
    <p>In Venmo, confirm the recipient is <strong>{e(NAME)} (@{e(VENMO_RECIPIENT)})</strong>.</p>
{private_pay_rates()}
    <p class="fine">Keep the payment private in Venmo. Use your invoice number or “Payment” as the note. Save medical and insurance details for secure intake.</p>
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
        "Private-pay rates, Venmo payments, and cancellation terms for ABA visits with Jessie Hawkins.",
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
    body = page_head("Privacy Notices") + f"""
<div class="page-body">
  <div class="wrap">
  <section class="block" aria-labelledby="website-title">
    <h2 id="website-title">Website and contact forms</h2>
    <ul class="plain-list">
      <li>This website does not use analytics, advertising pixels or tracking cookies.</li>
      <li>Contact forms prepare a draft in your text app. The website does not store the details you enter.</li>
      <li>The website host may process technical information such as IP addresses to deliver and protect the site.</li>
      <li>External services, including Venmo and SupervisionSpot, have their own privacy policies.</li>
    </ul>
  </section>
  <section class="block" aria-labelledby="messages-title">
    <h2 id="messages-title">Sharing sensitive information</h2>
    <p>Use text or email for general questions. Follow the <a href="/client-forms">intake instructions</a> for completed forms, health information, and insurance documents.</p>
  </section>{npp}
  <section class="block" aria-labelledby="privacy-questions-title">
    <h2 id="privacy-questions-title">Privacy questions</h2>
    <p>Contact Jessie Hawkins {contact_ways()}.</p>
  </section>
  </div>
</div>"""
    return write_page(
        "privacy", f"Privacy Notices | {NAME}",
        (f"How the {NAME} website handles information, and how to share "
         "confidential information with the practice safely."),
        body)


def client_rights():
    body = page_head("Client Rights &amp; Notices") + f"""
<div class="page-body">
  <div class="wrap">
  <section class="block" id="good-faith-estimate" aria-labelledby="gfe-title">
    <h2 id="gfe-title">Right to receive a Good Faith Estimate</h2>
    <p>If you’re uninsured or paying without insurance, you have the right to a written estimate of expected charges when you request one or schedule care at least three business days in advance.</p>
    <ul class="plain-list">
      <li>Schedule 3 to 9 business days ahead and you’ll receive the estimate within 1 business day of scheduling.</li>
      <li>Schedule at least 10 business days ahead or request an estimate before scheduling and you’ll receive it within 3 business days.</li>
      <li>Keep a copy of the estimate. If a provider bills at least $400 more than their estimate, you may be able to dispute the bill.</li>
    </ul>
    <p><a href="{SMS}">Text Jessie to request an estimate</a>.</p>
    <p>For help from CMS, {ext(CMS_GFE, "read the Good Faith Estimate guide")}, email <a href="mailto:FederalPPDRQuestions@cms.hhs.gov">FederalPPDRQuestions@cms.hhs.gov</a>, or call <a href="tel:+18009853059">1-800-985-3059</a>.</p>
  </section>
  <section class="block" id="credentials" aria-labelledby="credentials-title">
    <h2 id="credentials-title">Credential verification</h2>
    <dl class="cred-list">
      <div><dt>Board Certified Behavior Analyst (BCBA)</dt><dd>Certification #{BCBA_NO}, issued by the Behavior Analyst Certification Board. {ext(BACB_VERIFY, "Search the BACB certificant registry")}</dd></div>
      <div><dt>Mississippi Licensed Behavior Analyst (LBA)</dt><dd>License #{LICENSE_NO}, issued by the Mississippi Autism Board and listed under Jessica Pinkerton Hawkins. {ext(LICENSE_VERIFY, "View the license record")}</dd></div>
    </dl>
  </section>
  <section class="block" id="concerns" aria-labelledby="concerns-title">
    <h2 id="concerns-title">Questions or concerns</h2>
    <p>Contact Jessie {contact_ways()} with questions about services.</p>
    <p>Direct licensing concerns to the {ext(MSAB, "Mississippi Autism Board")} or learn how to {ext(BACB_ETHICS, "report a professional conduct concern to the BACB")}.</p>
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
        extra='\n    <p><a class="btn" href="/">Go to the homepage</a></p>')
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
