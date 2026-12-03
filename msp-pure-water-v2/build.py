#!/usr/bin/env python3
"""MSP Pure Water — static site generator.

Components are Python functions (Header, Hero, SystemCard, GHLCalendar, ...).
Content lives in src/data/*.json, business facts in src/config/site.json and
every GoHighLevel setting in src/config/ghl.config.js. Run:  python3 build.py
Output: dist/ (clean URLs: dist/<slug>/index.html).
"""
import json, os, re, shutil, html, datetime, argparse
ROOT = os.path.dirname(os.path.abspath(__file__))
ARGS = argparse.ArgumentParser(description="Build the MSP Pure Water site")
ARGS.add_argument("--out", default="dist", help="output directory (default dist)")
ARGS.add_argument("--base", default="", help="URL prefix when hosting under a subpath, e.g. /preview")
ARGS.add_argument("--staging", action="store_true", help="noindex every page and disallow crawling (staging copies)")
ARGS.add_argument("--production", action="store_true", help="GitHub Pages production build: CNAME + HTML redirect pages for legacy URLs")
OPT = ARGS.parse_args()
BASEPATH = OPT.base.rstrip("/")
SRC, DIST = os.path.join(ROOT, "src"), os.path.join(ROOT, OPT.out)
def J(p): return json.load(open(os.path.join(SRC, p), encoding="utf-8"))
BUILD_DATE = datetime.date.today().isoformat()
BUILD_MONTH = datetime.date.today().strftime("%B %Y")
SITE = J("config/site.json"); SYS = J("data/systems.json"); PROBLEMS = J("data/problems.json")
FAQ = J("data/faq.json"); CITIES = J("data/cities.json"); REVIEWS = J("data/reviews.json"); REGIONS = J("data/regions.json"); COMPONENTS = J("data/components.json")
FOOTER_CITIES = CITIES[:20]
LEGAL = J("data/legal-source.json") if os.path.exists(os.path.join(SRC, "data/legal-source.json")) else {}
SYSTEMS = {s["id"]: s for s in SYS["systems"]}
BY_CAT = {c["id"]: [s for s in SYS["systems"] if s["category"] == c["id"]] for c in SYS["categories"]}
PHONE, TEL = SITE["phone_display"], SITE["phone_tel"]
BASE = SITE["domain"]
HAS_VIDEO = os.path.exists(os.path.join(SRC, "video/hero-1080.mp4"))
HAS_POSTER = os.path.exists(os.path.join(SRC, "img/hero-poster-v2.jpg"))
def has_img(n): return os.path.exists(os.path.join(SRC, "img", n))
def e(s): return html.escape(str(s), quote=True)
def money(n): return "${:,}".format(n)
def sys_href(s):
    return "/systems/%s/" % s["id"]
def cat_href(s):
    return {"city": "/city-water-filtration/", "well": "/well-water-filtration/", "ro": "/reverse-osmosis/", "addon": "/well-water-filtration/"}[s["category"]] + "#" + s["id"]

# ---------------------------------------------------------------- icons
ICON = {
 "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.9 2z"/></svg>',
 "cal": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
 "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>',
 "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 "down": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14M6 13l6 6 6-6"/></svg>',
 "chev": '<svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>',
 "plus": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
 "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
 "x": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>',
 "star": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/></svg>',
 "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M12 2 4 5.5v6C4 16.5 7.4 20.6 12 22c4.6-1.4 8-5.5 8-10.5v-6z"/><path d="m9 12 2 2 4-4"/></svg>',
 "tag": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L2 12V2h10l8.6 8.6a2 2 0 0 1 0 2.8z"/><circle cx="7" cy="7" r="1.5"/></svg>',
 "wrench": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a4 4 0 0 0 5 5L22 9l-2-2-2 2-2-2 2-2-2-2-2.3 2.3zM3 21l8.5-8.5"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/></svg>',
 "drop": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M12 2.5S5 10 5 14.5a7 7 0 0 0 14 0C19 10 12 2.5 12 2.5z"/></svg>',
 "layers": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5M3 17.5l9 5 9-5"/></svg>',
 "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
 "eye": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
 "well": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 21h16M6 21V9l6-5 6 5v12M9 21v-6h6v6"/></svg>',
 "city": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 21h18M5 21V7l5-3v17M10 21V11l5-3v13M15 21V9l4 2v10"/></svg>',
 "glass": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12l-1.5 17a2 2 0 0 1-2 1.8h-5a2 2 0 0 1-2-1.8zM7 10h10"/></svg>',
 "snow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M12 2v20M2 12h20M5 5l14 14M19 5 5 19"/></svg>',
}

# ---------------------------------------------------------------- shell
NAV = [
 ("Systems", None, [("City Water Systems", "/city-water-filtration/"), ("Well Water Systems", "/well-water-filtration/"), ("Reverse Osmosis", "/reverse-osmosis/"), ("Compare Systems", "/compare-systems/")]),
 ("Pricing", "/pricing/", None),
 ("Water Problems", None, [(p["nav"], "/water-problems/%s/" % p["id"]) for p in PROBLEMS if p.get("page")]),
 ("Service Areas", "/service-areas/", None),
 ("Why MSP", "/about/", None),
 ("FAQ", "/faq/", None),
 ("Contact", "/contact/", None),
]
def brand(cls=""):
    return ('<a class="brand %s" href="/" aria-label="MSP Pure Water home"><img src="/assets/img/logo.png" width="161" height="214" alt="MSP Pure Water shield logo">'
            '<span class="brand-word">MSP Pure Water<small>Twin Cities &middot; Greater Minnesota</small></span></a>') % cls
def announce():
    return ('<div class="announce" role="region" aria-label="Announcement"><a href="/best-price-guarantee/" data-bpg><strong>Best Price Guarantee</strong><span class="dash"> &nbsp;&mdash;&nbsp; </span><span class="long">comparable system, lower installed quote? We\'ll beat it.</span><span class="short-only"> &middot; We\'ll beat any comparable quote</span></a>'
            '<button class="x" aria-label="Dismiss announcement">&times;</button></div>')
def header(over_hero=False):
    items = []
    for label, href, sub in NAV:
        if sub:
            items.append('<li><button type="button" aria-haspopup="true" aria-expanded="false">%s %s</button><div class="sub" data-open="false"><div class="sub-inner">%s</div></div></li>' % (
                label, ICON["chev"], "".join('<a href="%s">%s</a>' % (h, e(l)) for l, h in sub)))
        else:
            items.append('<li><a href="%s">%s</a></li>' % (href, label))
    m = []
    for label, href, sub in NAV:
        if sub:
            m.append('<div class="mgroup">%s</div><div class="sublist">%s</div>' % (label, "".join('<a href="%s">%s</a>' % (h, e(l)) for l, h in sub)))
        else:
            m.append('<a href="%s">%s</a>' % (href, label))
    return ('<a class="skip" href="#main">Skip to content</a>' + announce() +
      '<header class="header %s"><div class="container header-inner">%s<ul class="nav" aria-label="Primary">%s</ul>'
      '<div class="header-cta"><a class="header-phone" href="tel:%s">%s %s</a><a class="btn btn-gold" href="/schedule/">Schedule Now</a>'
      '<button class="burger" aria-label="Open menu" aria-expanded="false" aria-controls="mnav">%s</button></div></div></header>'
      '<nav class="mnav" id="mnav" data-open="false" aria-label="Mobile"><div class="mnav-top">%s<button class="x" aria-label="Close menu">%s</button></div>%s'
      '<div class="mnav-actions"><a class="btn btn-gold btn-lg" href="/schedule/">Schedule Now</a><a class="btn btn-outline btn-lg" href="/find-my-system/">Find My System</a><a class="btn btn-outline btn-lg" href="tel:%s">%s Call %s</a></div></nav>'
      '<div class="mbar" aria-label="Quick actions"><a class="call" href="tel:%s">%s Call</a><a class="sched" href="/schedule/">%s Schedule</a></div>') % (
        "over-hero" if over_hero else "", brand(), "".join(items), TEL, ICON["phone"], PHONE, ICON["menu"], brand(), ICON["x"], "".join(m), TEL, ICON["phone"], PHONE, TEL, ICON["phone"], ICON["cal"])
def footer():
    cities = " ".join('<a href="/service-areas/%s/">Water Softeners %s</a>' % (c["slug"], e(c["city"])) for c in FOOTER_CITIES) + ' <a href="/service-areas/">+ %d more cities</a>' % (len(CITIES) - len(FOOTER_CITIES))
    return ('<footer class="footer"><div class="container"><div class="footer-grid"><div>%s<p style="margin-top:1rem;max-width:36ch">Water softeners, whole-home water filtration, well-water treatment and reverse osmosis for the Twin Cities and Greater Minnesota.</p>'
      '<a class="fphone" href="tel:%s" style="text-decoration:none;display:block">%s</a><div class="frating"><span class="stars" aria-hidden="true">★★★★★</span> <a href="' + SITE["google_reviews_url"] + '" target="_blank" rel="noopener">' + SITE["rating_line"] + '</a></div><p>%s &middot; Call or text<br>%s</p><p><a href="mailto:%s">%s</a></p>' + ('<p class="fsocial">' + " &middot; ".join('<a href="%s" target="_blank" rel="noopener me">%s</a>' % (u, "Facebook" if "facebook" in u else "Instagram" if "instagram" in u else "TikTok" if "tiktok" in u else "Social") for u in SITE.get("social_profiles", [])) + "</p>" if SITE.get("social_profiles") else "") + '</div>'
      '<div><h4>Systems</h4><ul><li><a href="/city-water-filtration/">City Water Systems</a></li><li><a href="/well-water-filtration/">Well Water Systems</a></li><li><a href="/reverse-osmosis/">Reverse Osmosis</a></li><li><a href="/compare-systems/">Compare Systems</a></li><li><a href="/pricing/">Pricing</a></li></ul></div>'
      '<div><h4>Learn</h4><ul>%s<li><a href="/faq/">FAQ</a></li></ul></div>'
      '<div><h4>Company</h4><ul><li><a href="/about/">About &amp; Why MSP</a></li><li><a href="/best-price-guarantee/">Best Price Guarantee</a></li><li><a href="/service-areas/">Service Areas</a></li><li><a href="/schedule/">Schedule Now</a></li><li><a href="/find-my-system/">Find My System</a></li><li><a href="/contact/">Contact</a></li></ul></div></div>'
      '<div class="footer-cities">Serving %s</div>'
      '<div class="footer-bottom"><span>&copy; <span data-year></span> MSP Pure Water. All rights reserved. Serving Minneapolis, St. Paul &amp; Greater Minnesota.</span><ul><li><a href="/privacy/">Privacy</a></li><li><a href="/terms/">Terms</a></li><li><a href="/accessibility/">Accessibility</a></li></ul></div></div></footer>') % (
        brand(), TEL, PHONE, SITE["hours"], SITE["service_area"], SITE["email"], SITE["email"],
        "".join('<li><a href="/water-problems/%s/">%s</a></li>' % (p["id"], e(p["nav"])) for p in PROBLEMS if p.get("page")), cities)

KNOWS_ABOUT = ["Whole-home water filtration", "Water softening", "Well water treatment", "Iron removal", "Manganese removal", "Hydrogen sulfide (sulfur odor) treatment",
               "Chlorine and chloramine removal", "Reverse osmosis drinking water", "Salt-free scale conditioning", "UV water disinfection", "Hard water in Minnesota"]
_QA = []  # question/answer pairs visibly rendered on the page currently being built (feeds FAQPage schema)
def _qa(q, a):
    if not any(x[0] == q for x in _QA): _QA.append((q, a))

def answer_box(q, a, kicker="Quick answer"):
    """Visible, self-contained answer near the top of a page. Answer engines quote blocks like this."""
    _qa(q, a)
    return '<section class="section-tight answer"><div class="container"><div class="answer-box"><p class="kicker">%s</p><h2>%s</h2><p>%s</p></div></div></section>' % (kicker, e(q), e(a))

def offer_catalog():
    return {"@type": "OfferCatalog", "name": "MSP Pure Water systems, installed prices", "itemListElement": [
        {"@type": "Offer", "name": s["name"], "price": s["price"], "priceCurrency": "USD", "url": BASE + sys_href(s), "category": {"city": "City water", "well": "Well water", "ro": "Reverse osmosis drinking water", "addon": "Well water add-on"}[s["category"]]} for s in SYS["systems"]]}

def breadcrumbs(slug, title):
    if not slug: return None
    names = {"service-areas": "Service Areas", "systems": "Systems", "water-problems": "Water Problems"}
    parts = slug.split("/"); items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"}]
    if len(parts) > 1: items.append({"@type": "ListItem", "position": 2, "name": names.get(parts[0], parts[0].replace("-", " ").title()), "item": BASE + ("/pricing/" if parts[0] == "systems" else "/%s/" % parts[0])})
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": title.split(" | ")[0], "item": BASE + "/%s/" % slug})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}

def local_business(full=False):
    extra = {"hasOfferCatalog": offer_catalog()} if full else {}
    return dict({"@context": "https://schema.org", "@type": ["LocalBusiness", "HomeAndConstructionBusiness"], "@id": BASE + "/#business", "name": SITE["name"], "url": BASE + "/", "telephone": TEL, "email": SITE["email"],
            "slogan": SITE["tagline"], "founder": {"@type": "Person", "name": SITE["founder"], "jobTitle": "Founder & CEO"}, "knowsAbout": KNOWS_ABOUT,
            "address": {"@type": "PostalAddress", "addressRegion": "MN", "addressCountry": "US"},
            "contactPoint": {"@type": "ContactPoint", "telephone": TEL, "contactType": "sales", "areaServed": "US-MN", "availableLanguage": "English"},
            "image": BASE + SITE["og_image"], "logo": BASE + "/assets/img/logo.png", "description": SITE["description"], "priceRange": "$799 - $5,999",
            "areaServed": [{"@type": "City", "name": c["city"] + ", MN"} for c in CITIES] + [{"@type": "State", "name": "Minnesota"}],
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}],
            "sameAs": [u for u in [SITE.get("google_profile_url"), SITE["google_reviews_url"]] + SITE.get("social_profiles", []) if u]}, **extra)

def page(slug, title, desc, body, over_hero=False, schema=None, noindex=False, canonical=None):
    path = "/" if slug == "" else "/%s/" % slug
    can = canonical or (BASE + path)
    schema = list(schema or [])
    qa = list(_QA); del _QA[:]
    if qa and not noindex and not any(s.get("@type") == "FAQPage" for s in schema):
        schema.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]})
    bc = breadcrumbs(slug, title)
    if bc and not noindex: schema.append(bc)
    if slug == "":
        schema.append({"@context": "https://schema.org", "@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": SITE["name"], "description": SITE["description"], "publisher": {"@id": BASE + "/#business"}, "inLanguage": "en-US"})
    schema.append({"@context": "https://schema.org", "@type": "WebPage", "@id": can + "#webpage", "url": can, "name": title, "description": desc, "isPartOf": {"@id": BASE + "/#website"}, "about": {"@id": BASE + "/#business"}, "dateModified": BUILD_DATE, "inLanguage": "en-US"})
    ld = [local_business(full=(slug in ("", "pricing", "about")))] + schema
    jsonld = "".join('<script type="application/ld+json">%s</script>' % json.dumps(s, ensure_ascii=False) for s in ld)
    head = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
      '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">%s'
      '<meta property="og:type" content="website"><meta property="og:site_name" content="MSP Pure Water"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="%s"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="MSP Pure Water">'
      '<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#0B1426">'
      '<noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id=1791077468735241&ev=PageView&noscript=1"></noscript>'
      '<link rel="icon" href="/assets/img/favicon.png" type="image/png"><link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">'
      '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
      '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=DM+Sans:wght@400;500;600;700&display=swap">'
      '<link rel="stylesheet" href="' + asset_v("css/site.css") + '">%s'
      '<script src="' + asset_v("js/ghl.config.js") + '"></script><script defer src="' + asset_v("js/tracking.js") + '"></script><script defer src="' + asset_v("js/ghl-adapter.js") + '"></script><script defer src="' + asset_v("js/find-my-system.js") + '"></script><script defer src="' + asset_v("js/ui.js") + '"></script>'
      '</head><body>') % (e(title), e(desc), can, '<meta name="robots" content="noindex,nofollow">' if (noindex or OPT.staging) else '<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large,max-video-preview:-1">', e(title), e(desc), can, BASE + SITE["og_image"],
      ('<link rel="preload" as="image" href="/assets/img/hero-poster-v2.jpg" media="(min-width: 769px)"><link rel="preload" as="image" href="/assets/img/hero-poster-portrait.jpg" media="(max-width: 768px)">' if (slug == "" and HAS_POSTER) else "") + jsonld)
    out = head + header(over_hero) + '<main id="main">' + headings_title_case(body) + "</main>" + footer() + "</body></html>"
    return rebase(out)

SMALL = {"a", "an", "the", "and", "or", "of", "to", "in", "on", "at", "by", "for", "with", "per", "vs", "nor", "but", "into", "from", "as"}
KEEP = {"MSP", "RO", "GPM", "GPD", "UV", "TDS", "HW800", "AlkaPro", "FAQ", "MN", "St.", "AIO", "ProValve", "USA", "NSF"}
def title_case(text):
    words = text.split(" "); out = []
    for i, w in enumerate(words):
        if not w: out.append(w); continue
        core = w.strip(".,:;!?()\"'“”‘’")
        if w.startswith("&") or core in KEEP or (core.isupper() and len(core) > 1) or any(ch.isdigit() for ch in core): out.append(w); continue
        lw = w.lower()
        prev_end = i > 0 and words[i - 1] and words[i - 1][-1] in ".:!?"
        if i > 0 and lw.strip(".,:;!?") in SMALL and not prev_end: out.append(lw); continue
        # capitalize first alpha char, keep the rest (handles “quotes”, hyphens: capitalize after hyphen too)
        chars = list(w); done = False
        for j, ch in enumerate(chars):
            if ch.isalpha() and not done: chars[j] = ch.upper(); done = True
            elif ch == "-" and j + 1 < len(chars) and chars[j + 1].isalpha(): chars[j + 1] = chars[j + 1].upper()
        out.append("".join(chars))
    return " ".join(out)
def headings_title_case(html_):
    def fix(m):
        inner = re.sub(r'>([^<]+)<', lambda n: ">" + title_case(n.group(1)) + "<", ">" + m.group(2) + "<")[1:-1]
        return m.group(1) + inner + m.group(3)
    return re.sub(r'(<h[1-3]\b[^>]*>)(.*?)(</h[1-3]>)', fix, html_, flags=re.S)

import hashlib
def asset_v(rel):
    """/assets/css/site.css -> /assets/css/site.css?v=<8-char content hash> (cache busting)."""
    cands = [os.path.join(SRC, rel), os.path.join(SRC, "config", os.path.basename(rel))]
    h = "0"
    for p in cands:
        if os.path.exists(p):
            with open(p, "rb") as fh: h = hashlib.md5(fh.read()).hexdigest()[:8]
            break
    return "/assets/%s?v=%s" % (rel, h)

def fit_title(base, limit=65):
    """Append the brand only as far as it fits, so Google does not truncate the keyword part."""
    for suffix in (" | MSP Pure Water", " | MSP", ""):
        if len(base + suffix) <= limit: return base + suffix
    return base

def trunc(s, n):
    """Cut at a word boundary and add an ellipsis."""
    if len(s) <= n: return s
    cut = s[:n].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"

def rebase(s):
    """Prefix root-relative URLs when the site is hosted under a subpath (staging)."""
    if not BASEPATH: return s
    s = re.sub(r'((?:href|src|poster|action)=")/(?!/)', r'\1' + BASEPATH + '/', s)
    s = re.sub(r'(srcset=")([^"]+)', lambda m: m.group(1) + re.sub(r'(^|,\s*)/(?!/)', lambda n: n.group(1) + BASEPATH + '/', m.group(2)), s)
    s = s.replace('<meta name="robots" content="noindex,nofollow">', '')
    return s.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">')

# ---------------------------------------------------------------- components
def price_html(s, small="installed", cls="price"):
    """Promo price with the regular price struck through and the saving."""
    pre = s.get("price_prefix", "")
    was = s.get("list_price")
    inner = ('<s class="was">%s%s</s>' % (pre, money(was)) if was else "") + pre + money(s["price"]) + ('<small>%s</small>' % small if small else "")
    save = '<span class="save">Save %s</span>' % money(was - s["price"]) if was else ""
    return '<div class="%s">%s</div>%s' % (cls, inner, save)

def review_bar(i=0):
    r = REVIEWS["testimonials"][i % len(REVIEWS["testimonials"])]
    return ('<div class="review-bar"><a class="rb-rating" href="%s" target="_blank" rel="noopener"><span class="g">G</span><span class="stars" aria-hidden="true">★★★★★</span><b>%s</b></a>'
            '<q>%s</q><span class="rb-name">%s, %s</span><a class="link rb-more" href="/#reviews">More reviews</a></div>') % (SITE["google_reviews_url"], SITE["rating_line"], e(r["quote"]), e(r["name"]), e(r["meta"]))

def review_mini(i=0):
    r = REVIEWS["testimonials"][i % len(REVIEWS["testimonials"])]
    return '<div class="review-mini"><span class="stars" aria-hidden="true">★★★★★</span><q>%s</q><span>%s</span></div>' % (e(r["quote"]), e(r["name"]))

def rating_badge(dark=True):
    return ('<a class="rating" href="%s" target="_blank" rel="noopener" style="text-decoration:none"><span class="g">G</span><span class="stars" aria-hidden="true">★★★★★</span><span>%s</span></a>') % (SITE["google_reviews_url"], SITE["rating_line"])

def phero(kicker, h1, lead, crumbs=None, subnav=None, extra=""):
    c = '<div class="crumbs"><a href="/">Home</a> / %s</div>' % crumbs if crumbs else ""
    sn = ('<div class="subnav">' + "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if cur else "", l) for l, h, cur in subnav) + "</div>") if subnav else ""
    if extra: sn += '<div class="pill-row">%s</div>' % extra; extra = ""
    media = ('<div class="phero-media" aria-hidden="true"><video autoplay muted loop playsinline preload="metadata" poster="/assets/img/hero-poster-v2.jpg" tabindex="-1"><source src="/assets/video/hero-portrait.mp4" type="video/mp4" media="(max-width: 768px)"><source src="/assets/video/hero-1080.webm" type="video/webm"><source src="/assets/video/hero-1080.mp4" type="video/mp4"></video></div>' if HAS_VIDEO else '<div class="phero-media" aria-hidden="true"><img src="/assets/img/hero-poster-v2.jpg" alt=""></div>')
    return ('<section class="phero">%s<div class="container"><div class="grid-hero"><div>%s<p class="kicker">%s</p><h1>%s</h1><p class="lead">%s</p>%s</div><div>%s</div></div></div></section>' % (media, c, kicker, h1, lead, sn, extra)
            + '<div class="review-bar-wrap"><div class="container">%s</div></div>' % review_bar(sum(ord(ch) for ch in h1)))

def hero():
    video = ""
    if HAS_VIDEO:
        mobile = '<source src="/assets/video/hero-portrait.mp4" type="video/mp4" media="(max-width: 768px)">' if os.path.exists(os.path.join(SRC, "video/hero-portrait.mp4")) else ""
        webm = '<source src="/assets/video/hero-1080.webm" type="video/webm">' if os.path.exists(os.path.join(SRC, "video/hero-1080.webm")) else ""
        video = ('<video autoplay muted loop playsinline preload="metadata" poster="/assets/img/hero-poster-v2.jpg" aria-hidden="true" tabindex="-1">%s%s<source src="/assets/video/hero-1080.mp4" type="video/mp4"></video>' % (mobile, webm))
    else:
        video = '<img src="/assets/img/%s" alt="" fetchpriority="high">' % ("hero-poster-v2.jpg" if HAS_POSTER else "system-whole-home.v5.webp")
    return ('<section class="hero" id="top"><div class="hero-media" data-parallax="30">%s</div>%s'
      '<div class="container hero-inner"><div class="hero-promo reveal"><b>Included</b><span class="long">Reverse osmosis drinking-water system with every whole-home system</span><span class="short-only">RO drinking system included</span></div>'
      '<h1 class="reveal">Better water.<br><em>Throughout your entire home.</em></h1>'
      '<p class="lead reveal reveal-d1">Water softeners, whole-home water filtration, well-water treatment and reverse osmosis for the Twin Cities. Published prices, professional installation, and a free phone consultation that is one call or text away.</p>'
      '<div class="hero-actions reveal reveal-d2"><a class="btn btn-gold btn-lg" href="/find-my-system/">Find My System %s</a><a class="btn btn-outline btn-lg" href="/schedule/">Schedule Now</a></div>'
      '<div class="hero-meta reveal reveal-d3">%s<a href="tel:%s">%s %s</a><span>Open 24 hours</span></div></div>'
      '<div class="hero-side reveal reveal-d2"><div class="stat"><b>%s</b><span>Whole-home systems from</span></div><div class="stat"><b>25.5 GPM</b><span>Whole-home valve flow</span></div><div class="stat"><b>48,000</b><span>Grain softening capacity</span></div></div></section>'
      '<div class="trust"><div class="container trust-inner"><span>%s Five-star rated on Google</span><span>%s Free phone consultation</span><span>%s Best Price Guarantee</span><span>%s Professional installation</span><span>%s Twin Cities &amp; Greater Minnesota</span></div></div>') % (
        video, '<button class="video-toggle" type="button">Pause video</button>' if HAS_VIDEO else "", ICON["arrow"], rating_badge(), TEL, ICON["phone"], PHONE, '<s style="opacity:.6;font-size:.7em;margin-right:.3em">%s</s>%s' % (money(4999), money(2999)),
        ICON["star"], ICON["phone"], ICON["tag"], ICON["wrench"], ICON["pin"])

def source_cards():
    cards = [
      ("01", "city", "City Water", ["Hardness", "Chlorine / chloramine", "Scale", "Taste & odor"], "/city-water-filtration/", {"water_source": "City Water"}, "Explore city water systems"),
      ("02", "well", "Well Water", ["Hardness", "Iron", "Sulfur odor", "Staining", "Sediment"], "/well-water-filtration/", {"water_source": "Well Water", "system_interest": "Well Water Treatment"}, "Explore well water systems"),
      ("03", "glass", "Drinking Water", ["Taste", "Dissolved solids", "Bottled-water replacement", "Reverse osmosis"], "/reverse-osmosis/", {"system_interest": "Reverse Osmosis"}, "Explore drinking water systems"),
    ]
    out = ""
    for n, ic, t, items, href, intake, go in cards:
        out += ('<a class="source reveal" href="%s" data-intake=\'%s\' data-intake-via="water_source_selector"><span class="source-icon">%s</span><span class="num">%s</span><h3>%s</h3><ul>%s</ul><span class="go">%s %s</span></a>') % (
            href, json.dumps(intake), ICON[ic], n, t, "".join("<li>%s</li>" % i for i in items), go, ICON["arrow"])
    return ('<section class="section" id="start"><div class="container"><div class="grid grid-2" style="align-items:end;margin-bottom:2.5rem"><div><p class="kicker">Step one</p><h2>Start with your water.</h2></div><p class="lead">Every home is different. Pick your water source to see the systems built for it, with prices and specs on every page. Your choice carries into Find My System so you never repeat yourself.</p></div>'
            '<div class="source-cards">%s</div><p class="center" style="margin-top:2rem">Want the numbers first? <a class="link" href="/pricing/">See transparent pricing for every system.</a></p></div></section>') % out

def explorer():
    data = {}
    for p in PROBLEMS:
        data[p["id"]] = {"label": p["label"], "tag": p["tag"], "cause": p["cause"], "approach": p["approach"], "interest": p["interest"],
                         "href": "/water-problems/%s/" % p["id"] if p.get("page") else "",
                         "systems": [{"name": SYSTEMS[s]["short"], "price": "{:,}".format(SYSTEMS[s]["price"]), "href": sys_href(SYSTEMS[s])} for s in p["systems"]]}
    chips = "".join('<li id="problem-%s"><button type="button" class="chip" role="tab" data-id="%s" aria-selected="false">%s</button></li>' % (p["id"], p["id"], e(p["label"])) for p in PROBLEMS)
    return ('<section class="section cream" id="problems"><div class="container"><p class="kicker">What\'s wrong with my water?</p><div class="grid grid-2" style="align-items:end;margin-bottom:2rem"><h2>Pick the symptom. We\'ll show the cause and the fix.</h2><p class="lead">Water problems have specific causes and specific treatments. Nothing here is a one-size-fits-all box.</p></div>'
            '<div class="explorer" data-explorer><ul class="chips" role="tablist" aria-label="Water problems">%s</ul><div class="explorer-panel" role="tabpanel" aria-live="polite"></div></div>'
            '<script type="application/json" id="explorer-data">%s</script></div></section>') % (chips, json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))

def system_card(s, compact=False):
    img = s["image"]; img640 = img.replace(".webp", "-640.webp")
    badge = '<span class="badge">%s</span>' % e(s["badge"]) if s.get("badge") else ""
    pre = '<span class="pre">%s</span>' % s["price_prefix"] if s.get("price_prefix") else ""
    incl = "".join("<li>%s<span>%s</span></li>" % (ICON["check"], e(i)) for i in s["included"][:3])
    promo = ('<div class="promo-line">%s RO drinking system included</div>' % ICON["drop"] if s["category"] in ("city", "well") else "") + ('<div class="promo-line nsf-line">%s Every component NSF certified</div>' % ICON["shield"] if s.get("nsf") else "")
    return ('<article class="syscard reveal" id="%s"><div class="syscard-media"><img src="/assets/img/%s" srcset="/assets/img/%s 640w, /assets/img/%s 1024w" sizes="(max-width:640px) 90vw, 400px" width="1024" height="1280" loading="lazy" alt="%s"></div>'
            '<div class="syscard-body">%s<h3>%s</h3>%s%s<p class="for">%s</p><ul class="tags">%s</ul><ul class="incl">%s</ul>'
            '<div class="syscard-actions"><a class="btn btn-gold" href="/schedule/?system=%s" data-intake=\'%s\' data-intake-via="system_card">Schedule</a><a class="btn btn-outline on-light" href="%s">%s</a></div></div></article>') % (
        s["id"] + ("-card" if compact else ""), img, img640, img, e(s["image_alt"]), badge, e(s["name"]), price_html(s), promo, e(s["for"]),
        "".join("<li>%s</li>" % e(p) for p in s["problems"]), incl, s["id"], json.dumps({"system_interest": {"city": "Whole Home Filtration", "well": "Well Water Treatment", "ro": "Reverse Osmosis", "addon": "Well Water Treatment"}[s["category"]], "water_source": {"city": "City Water", "well": "Well Water"}.get(s["category"], "")}),
        sys_href(s), "Configure")

def systems_home():
    blocks = ""
    for c in SYS["categories"]:
        if c["id"] == "addon": continue
        blocks += '<div style="margin-bottom:3rem"><div class="grid grid-2" style="align-items:end;margin-bottom:1.25rem"><h3 style="margin:0">%s</h3><p class="muted" style="margin:0">%s</p></div><div class="grid grid-3">%s</div></div>' % (
            e(c["label"]), e(c["intro"]), "".join(system_card(s, compact=True) for s in BY_CAT[c["id"]]))
    addons = "".join('<div class="pricing-row has-thumb">%s<div><b>%s</b><small>%s</small></div>%s<a class="btn btn-sm btn-outline on-light" href="%s">Details</a></div>' % (thumb(s), e(s["name"]), e(s["for"]), price_html(s, small="", cls="price price-sm"), sys_href(s)) for s in BY_CAT["addon"])
    return ('<section class="section" id="pricing" data-view-event="pricing_viewed"><div class="container"><div class="grid grid-2" style="align-items:end;margin-bottom:2.5rem"><div><p class="kicker">Systems &amp; transparent pricing</p><h2>Know what you\'re buying before anyone enters your home.</h2></div><p class="lead">Every price is published. No quote games, no three-hour presentation. %s</p></div>%s'
            '<div style="max-width:820px"><h3>Optional add-ons</h3>%s</div><p style="margin-top:1.5rem" class="muted">%s %s</p><div style="display:flex;gap:.75rem;flex-wrap:wrap;margin-top:1.5rem"><a class="btn btn-navy" href="/pricing/">Full pricing</a><a class="btn btn-outline on-light" href="/compare-systems/">Compare systems side by side</a></div></div></section>') % (
        e(SYS["promo"]["ro_included"]), blocks, addons, e(SYS["promo"]["financing"]), e(SYS["promo"]["travel"]))

def best_price(section=True):
    inner = ('<div class="bpg-grid"><div><p class="kicker">Best Price Guarantee</p><h2>Find a Lower Quote on a Comparable System. We\'ll Beat It.</h2><p class="lead">%s</p><div style="display:flex;gap:.9rem;flex-wrap:wrap;margin-top:1.5rem"><a class="btn btn-gold btn-lg" href="/find-my-system/?inquiry=best-price" data-bpg data-intake=\'{"inquiry_type":"Best Price Guarantee Inquiry"}\' data-intake-via="bpg">Claim Your Best Price</a><a class="btn btn-outline btn-lg" href="/pricing/">See our prices</a></div></div>'
             '<div class="bpg-terms"><p><b>How it works</b></p><p>Send us the competing written quote. We compare equipment, capacity and installation scope. If it\'s comparable and lower, we beat it, and you get priority booking on the schedule.</p></div></div>') % e(SITE["best_price_guarantee"])
    return '<section class="section dark bpg" id="best-price"><span class="big" aria-hidden="true">BEAT IT</span><div class="container">%s</div></section>' % inner if section else inner

def approach():
    rows = [("Hard Water", "Scale, spots, buildup on fixtures and appliances.", "10% Crosslinked Resin", "Ion exchange removes the calcium and magnesium responsible for hardness."),
            ("Chlorine / Chloramine", "Taste, odor and municipal disinfectant.", "Jacobi Catalytic Carbon Tank", "Selected specifically because it treats chloramine as well as free chlorine."),
            ("Well Iron & Sulfur", "Staining, metallic taste, rotten-egg odor.", "Oxidation + Filtration", "Air oxidation for iron and manganese; hydrogen peroxide injection for sulfur odor and heavy iron."),
            ("Drinking Water", "Dissolved solids and unwanted taste.", "Reverse Osmosis", "A dedicated under-sink membrane system for the water you drink and cook with.")]
    cells = "".join('<div class="reveal"><span class="step">Problem</span><div class="prob">%s</div><p>%s</p><span class="arrow">%s</span><span class="step">Correct treatment</span><div class="sol">%s</div><p>%s</p></div>' % (a, b, ICON["down"], c, d) for a, b, c, d in rows)
    return '<section class="section"><div class="container"><p class="kicker">The MSP approach</p><div class="grid grid-2" style="align-items:end;margin-bottom:2rem"><h2>Problem. Cause. Correct treatment.</h2><p class="lead">We match equipment to the water problem you actually have. Not a generic box for every house on the street.</p></div><div class="approach">%s</div></div></section>' % cells

INSTALLS = {
    "softener-single-tank-1": ("Whole-home softener and brine tank", "Whole-home water softener with brine tank installed by MSP Pure Water in a Minnesota mechanical room"),
    "softener-single-tank-2": ("Softener beside the main line", "Whole-home water softener and brine tank installed by MSP Pure Water next to the home's main water line"),
    "softener-single-tank-3": ("Single tank in a utility room", "Whole-home filtration tank installed by MSP Pure Water on a level pad beside the plumbing manifold"),
    "dual-tank-1": ("Dual tank system with brine tank", "Dual tank whole-home filtration and softening system with brine tank installed by MSP Pure Water"),
    "dual-tank-2": ("Dual tanks beside the water heater", "Dual tank whole-home system installed by MSP Pure Water beside a water heater"),
    "ro-tankless-1": ("Tankless RO under the sink", "MSP Pure Water tankless reverse osmosis unit installed under a kitchen sink"),
    "ro-faucet-1": ("Dedicated RO drinking faucet", "Dedicated reverse osmosis drinking-water faucet installed beside the kitchen faucet"),
    "ro-tank-1": ("Tank RO under the sink", "Tank reverse osmosis system with storage tank installed under a kitchen sink by MSP Pure Water"),
    "ro-tank-3": ("Tank RO filter bank", "Tank reverse osmosis filter bank and storage tank installed under a kitchen sink by MSP Pure Water"),
}
INSTALL_SETS = {"home": ["softener-single-tank-1", "dual-tank-1", "ro-tankless-1", "ro-faucet-1", "softener-single-tank-2", "dual-tank-2", "softener-single-tank-3", "ro-tank-1"],
                "city": ["softener-single-tank-1", "dual-tank-1", "softener-single-tank-2", "dual-tank-2"], "well": ["dual-tank-1", "dual-tank-2", "softener-single-tank-1", "softener-single-tank-3"],
                "ro": ["ro-tankless-1", "ro-faucet-1", "ro-tank-1", "ro-tank-3"], "addon": ["dual-tank-1", "softener-single-tank-1", "dual-tank-2", "softener-single-tank-3"]}
PRODUCT_INSTALLS = {"whole-home-softener": ["softener-single-tank-1", "softener-single-tank-2", "softener-single-tank-3", "ro-faucet-1"], "dual-tank-city": ["dual-tank-1", "dual-tank-2", "ro-tankless-1", "ro-faucet-1"],
                    "ro-tankless": ["ro-tankless-1", "ro-faucet-1"], "ro-tank": ["ro-tank-1", "ro-tank-3", "ro-faucet-1"]}

def installs(ids, heading="Real installs in Minnesota homes", lead="No stock photos. These are MSP Pure Water systems in customers' homes, installed and running.", kicker="Our work", cream=False):
    ids = [i for i in ids if has_img("installs/%s.webp" % i)]
    if not ids: return ""
    figs = "".join('<figure class="install reveal"><img src="/assets/img/installs/%s.webp" srcset="/assets/img/installs/%s-480.webp 480w, /assets/img/installs/%s.webp 960w" sizes="(max-width:640px) 46vw, (max-width:980px) 30vw, 280px" width="960" height="1200" loading="lazy" alt="%s"><figcaption>%s</figcaption></figure>' % (i, i, i, e(INSTALLS[i][1]), e(INSTALLS[i][0])) for i in ids)
    return '<section class="section%s"><div class="container"><div class="grid grid-2" style="align-items:end;margin-bottom:1.75rem"><div><p class="kicker">%s</p><h2>%s</h2></div><p class="lead">%s</p></div><div class="installs">%s</div></div></section>' % (" cream" if cream else "", kicker, heading, lead, figs)

def thumb(s, size=72):
    """Small product image linking to the system page, so every price line shows what it is."""
    return '<a class="rthumb" href="%s" aria-label="%s"><img src="/assets/img/%s" width="%d" height="%d" loading="lazy" alt="%s"></a>' % (sys_href(s), e(s["name"]), s["image"].replace(".webp", "-640.webp") if has_img(s["image"].replace(".webp", "-640.webp")) else s["image"], size, size, e(s["image_alt"]))

OPTION_IMG = {"sediment": "sediment-filter", "uv": "uv-purifier"}
FX_ICON = {
 "faucet": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v3"/><path d="M9 3h6"/><path d="M12 6c-4 0-7 2-7 5h4c0-1.2 1.3-2 3-2s3 .8 3 2h4c0-3-3-5-7-5Z"/><path d="M5 11v3h4v-3"/><path d="M15 11v3h4v-3"/><path d="M17 14v3"/><path d="M17 21c-1 0-1.7-.7-1.7-1.6 0-.9 1.7-2.4 1.7-2.4s1.7 1.5 1.7 2.4c0 .9-.7 1.6-1.7 1.6Z"/></svg>',
 "fridge": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="2.5" width="12" height="19" rx="1.5"/><path d="M6 10h12"/><path d="M9 6v2"/><path d="M9 13v3"/></svg>',
}
def fixture_group(g, req):
    """Fixture installation: kitchen faucet included with the tank RO; basement one fixture / both fixtures."""
    cards = ""
    for i, c in enumerate(g["choices"]):
        icon = (FX_ICON["faucet"] + FX_ICON["fridge"]) if c.get("icon") == "both" else FX_ICON.get(c.get("icon", "faucet"), "")
        price = '<em class="inc">Included</em>' if c.get("inc") else '<em>+%s</em>' % money(c["add"])
        cards += ('<label class="fxopt"><input type="radio" name="cfg-%s" value="%d"%s%s data-name="%s"><span><i>%s</i><span class="fx-text"><b>%s</b><small>%s</small></span>%s</span></label>'
                  % (g["key"], i, " checked" if i == 0 else "", req if i else "", e(c.get("title", c["label"])), icon, e(c.get("title", c["label"])), e(c.get("sub", "")), price))
    return ('<div class="cfg-group fixture" data-group><span>%s <em data-choice>— %s</em></span><div class="fx-grid">%s</div>%s</div>'
            % (e(g["label"]), e(g["choices"][0].get("title", g["choices"][0]["label"])), cards, '<p class="cfg-help">%s</p>' % e(g["note"]) if g.get("note") else ""))

def option_thumb(key, label=""):
    sid = OPTION_IMG.get(key) or ("ro-tankless" if "tankless" in label.lower() else "ro-tank" if key == "ro" else None)
    if not sid or sid not in SYSTEMS: return ""
    s = SYSTEMS[sid]; img = s["image"].replace(".webp", "-640.webp") if has_img(s["image"].replace(".webp", "-640.webp")) else s["image"]
    return '<img src="/assets/img/%s" width="40" height="40" loading="lazy" alt="">' % img

def before_after():
    items = [("scale", "Scale-covered faucet", "Clean fixture", "Hard Water & Scale", "Softened water stops new scale from forming. Fixtures stay clean between cleanings."),
             ("dishes", "Spotty glassware", "Clear glassware", "Spots on Dishes", "No hardness minerals left behind when the water dries."),
             ("iron", "Iron-stained sink", "Stain-free sink", "Iron Staining", "Oxidation and filtration remove iron before it ever reaches your fixtures."),
             ("bottles", "Bottled-water clutter", "Dedicated RO faucet", "Drinking Water", "Purified water at its own kitchen faucet. No cases to carry, no bottles to recycle.")]
    cards = ""
    for key, b, a, t, p in items:
        bi = '<img src="/assets/img/ba-%s-before.webp" alt="%s" loading="lazy">' % (key, e(b)) if has_img("ba-%s-before.webp" % key) else ""
        ai = '<img src="/assets/img/ba-%s-after.webp" alt="%s" loading="lazy">' % (key, e(a)) if has_img("ba-%s-after.webp" % key) else ""
        cards += '<div class="ba-card reveal"><div class="pair"><div class="before">%s<span>Before</span></div><div class="after">%s<span>After</span></div></div><p><b>%s</b>%s</p></div>' % (bi, ai, t, p)
    return '<section class="section cream"><div class="container"><p class="kicker">The difference you notice</p><div class="grid grid-2" style="align-items:end;margin-bottom:2rem"><h2>Real changes around the house. No lab coats required.</h2><p class="lead">We don\'t sell test-tube theatrics. These are the everyday results homeowners describe after installation.</p></div><div class="ba">%s</div></div></section>' % cards

def why():
    rows = [("tag", "Transparent pricing", "Every system price is published. You can budget before you book."), ("layers", "Water-specific systems", "City and well water get different equipment because they have different problems."),
            ("cal", "Phone consultations", "Call or text and we set a time for your phone consultation. In-home presentations available on request. No deposit."), ("wrench", "Professional installation", "Connected to your main line, configured for your water, walked through before we leave."),
            ("pin", "Local Minnesota service", "Based in the Twin Cities and serving Greater Minnesota. You reach the person who does the work."), ("shield", "Warranty & Best Price Guarantee", "Lifetime warranty on the tank and valve, 10-year media warranty, 1-year labor warranty, and we beat any comparable installed quote.")]
    return '<section class="section dark"><div class="container"><p class="kicker">Why MSP Pure Water</p><h2 style="max-width:20ch">The modern alternative to the in-home sales pitch.</h2><div class="why" style="margin-top:2.5rem">%s</div></div></section>' % "".join(
        '<div class="reveal"><span class="ico">%s</span><h3>%s</h3><p>%s</p></div>' % (ICON[i], t, p) for i, t, p in rows)

def process():
    steps = [("01", "Identify your water source", "City or well. If you pay a water bill, it's city water.", ""), ("02", "Find your system", "Match your symptoms to the right equipment, with prices shown.", ""),
             ("03", "Schedule a phone consultation", "Call or text us. We set a time, call you, confirm the system and price, and set your install date.", "Instant confirmation"), ("04", "Professional installation", "We connect, configure and walk you through the system.", ""), ("05", "Enjoy better water", "Every faucet, shower and appliance runs on treated water.", "")]
    return '<section class="section"><div class="container"><p class="kicker">The process</p><h2 style="max-width:20ch">Better water without the runaround.</h2><div class="process" style="margin-top:2.5rem">%s</div></div></section>' % "".join(
        '<div class="reveal"><div class="n">%s</div><h3>%s</h3><p>%s</p>%s</div>' % (n, t, p, '<span class="ghl">%s</span>' % g if g else "") for n, t, p, g in steps)

def reviews():
    cards = "".join('<article class="review reveal"><blockquote>%s</blockquote><footer><b>%s</b> &middot; %s</footer></article>' % (e(r["quote"]), e(r["name"]), e(r["meta"])) for r in REVIEWS["testimonials"])
    return ('<section id="reviews" class="section cream"><div class="container"><p class="kicker">What homeowners say</p><div class="grid grid-2" style="align-items:end;margin-bottom:2rem"><h2>Twin Cities homeowners agree.</h2><div class="rating-card"><div class="big">%s</div><div class="stars" aria-hidden="true">★★★★★</div><small>Five stars on Google &middot; <a href="%s" target="_blank" rel="noopener" style="color:#fff">Read our reviews</a></small></div></div><div class="reviews">%s</div></div></section>') % (
        SITE["google_rating"], SITE["google_reviews_url"], cards)

def minnesota():
    items = [("snow", "Hard groundwater is the default here", "Minnesota groundwater is generally hard. That's why softening is the foundation of most Twin Cities systems."),
             ("city", "City water is disinfected", "Municipal utilities in the Twin Cities use chlorine or chloramine. Catalytic carbon is chosen because it treats both."),
             ("well", "Wells bring iron and manganese", "Both occur naturally in Minnesota groundwater. They need oxidation and filtration, not just a softener."),
             ("clock", "Installed by a local team", "Twin Cities-based, open 24 hours, serving Greater Minnesota. Travel fees may apply beyond 35 miles from Minneapolis.")]
    media = ('<img src="/assets/img/mn-home.webp" alt="A Minnesota home in winter at dusk" loading="lazy" width="1024" height="1280">' if has_img("mn-home.webp") else "")
    return ('<section class="section mn"><div class="container mn-grid"><div><p class="kicker">Built for Minnesota water</p><h2>Systems sized for the water under your feet, not a national average.</h2><p class="lead">Water in Minnesota has a personality: hard, often iron-rich, and disinfected on the way to city taps. Our two system lines exist because of it.</p><ul class="mn-list" style="margin-top:2rem">%s</ul>'
            '<p style="margin-top:1.5rem"><a class="link" href="https://www.health.state.mn.us/communities/environment/water/index.html" target="_blank" rel="noopener">Minnesota Department of Health: water and health resources</a></p></div><div class="mn-media reveal" data-parallax="24">%s</div></div></section>') % (
        "".join('<li>%s<div><b>%s</b><p>%s</p></div></li>' % (ICON[i], t, p) for i, t, p in items), media)

def service_area_block():
    lis = "".join('<li><a class="%s" href="/service-areas/%s/">%s</a></li>' % ("core" if c.get("core") else "", c["slug"], e(c["city"])) for c in FOOTER_CITIES)
    return '<section class="section"><div class="container"><p class="kicker">Service area</p><div class="grid grid-2" style="align-items:end;margin-bottom:2rem"><h2>Minneapolis, St. Paul and the whole metro.</h2><p class="lead">Twenty of the %d Twin Cities communities we serve, plus Greater Minnesota. <a class="link" href="/service-areas/">See every city and region</a></p></div><ul class="areas">%s</ul></div></section>' % (len(CITIES), lis)

def faq_block(items, heading="Questions homeowners ask", kicker="FAQ", more=True):
    for q in items: _qa(q["q"], q["a"])
    d = "".join('<details><summary>%s %s</summary><div class="a">%s</div></details>' % (e(q["q"]), ICON["plus"], e(q["a"])) for q in items)
    return '<section class="section cream"><div class="container"><div class="center"><p class="kicker">%s</p><h2>%s</h2></div><div class="faq" style="margin-top:2rem">%s</div>%s</div></section>' % (kicker, heading, d, '<p class="center" style="margin-top:2rem"><a class="btn btn-outline on-light" href="/faq/">All questions</a></p>' if more else "")

def final_cta():
    return ('<section class="section dark final"><div class="container"><h2><span>Your water.</span><span>Your system.</span><span class="g">Your schedule.</span></h2><div class="final-actions"><a class="btn btn-gold btn-lg" href="/find-my-system/">Find My System</a><a class="btn btn-outline btn-lg" href="/schedule/">Schedule Now</a><a class="phone" href="tel:%s">%s</a></div></div></section>') % (TEL, PHONE)

def ghl_calendar(title="Choose your appointment time"):
    return ('<div class="dev-banner"></div><div class="ghl-wrap" data-ghl-calendar data-phone="%s" data-tel="%s" aria-label="%s"></div>') % (PHONE, TEL, title)

def marquee():
    items = ["Best Price Guarantee", "Reverse osmosis included", "Transparent pricing", "Call or text to schedule", "Iron & sulfur treatment", "Professional installation", "Twin Cities & Greater Minnesota"]
    track = "".join("<span>%s</span>" % i for i in items)
    return '<div class="marquee" aria-hidden="true"><div class="marquee-track">%s%s</div></div>' % (track, track)

# ---------------------------------------------------------------- pages
def home():
    body = hero() + reviews() + source_cards() + explorer() + systems_home() + installs(INSTALL_SETS["home"], cream=True) + best_price() + approach() + before_after() + why() + process() + minnesota() + service_area_block() + faq_block(FAQ[:6]) + final_cta()
    return page("", "Water Softeners & Water Filtration | Twin Cities | MSP Pure Water", SITE["description"], body, over_hero=True)

def sysdetail(s):
    img = s["image"]
    intake = json.dumps({"system_interest": {"city": "Whole Home Filtration", "well": "Well Water Treatment", "ro": "Reverse Osmosis", "addon": "Well Water Treatment"}[s["category"]], "water_source": {"city": "City Water", "well": "Well Water"}.get(s["category"], "")})
    badge = '<span class="badge" style="position:static;display:inline-block;margin-bottom:.75rem">%s</span>' % e(s["badge"]) if s.get("badge") else ""
    note = '<p class="note">%s</p>' % e(s["note"]) if s.get("note") else ""
    stages = ('<div class="detail-block"><h4>Treatment stages</h4><ol class="stages">%s</ol></div>' % "".join('<li><span class="n">%s</span><div><b>%s</b><p>%s</p></div></li>' % (st["n"], e(st["title"]), e(st["text"])) for st in s["stages"])) if s["stages"] else ""
    specs = ('<table class="specs"><tbody>%s</tbody></table>' % "".join("<tr><th>%s</th><td>%s</td></tr>" % (e(k), e(v)) for k, v in s["specs"])) if s["specs"] else '<p class="note">%s</p>' % e(s.get("specs_note", ""))
    incl = "".join("<li>%s<span>%s</span></li>" % (ICON["check"], e(i)) for i in s["included"])
    warranty = '<p class="muted" style="font-size:.9rem;margin-top:.75rem">Warranty: %s. Exact terms reviewed at your consultation.</p>' % e(s["warranty"]) if s.get("warranty") else ""
    return ('<article class="sysdetail section-tight" id="%s"><div class="sysdetail-media reveal"><img src="/assets/img/%s" width="1024" height="1024" loading="lazy" alt="%s"></div><div>'
            '%s<h2 style="font-size:clamp(1.9rem,3.4vw,2.8rem)">%s</h2><div class="price" style="margin-bottom:1rem">%s%s<small>installed</small></div><p class="lead">%s</p><ul class="tags" style="margin-bottom:1.5rem">%s</ul>%s%s'
            '<div class="detail-block"><h4>Verified specifications</h4>%s</div><div class="detail-block"><h4>What\'s included</h4><ul class="incl">%s</ul>%s</div>'
            '<div class="detail-block" style="display:flex;gap:.75rem;flex-wrap:wrap"><a class="btn btn-gold btn-lg" href="%s" data-intake=\'%s\'>Configure &amp; schedule</a><a class="btn btn-outline on-light btn-lg" href="/compare-systems/">Compare</a><a class="btn btn-outline on-light btn-lg" href="/find-my-system/">Not sure? Find my system</a></div></div></article>') % (
        s["id"], img, e(s["image_alt"]), badge, e(s["name"]), price_html(s), e(s["for"]), "".join("<li>%s</li>" % e(p) for p in s["problems"]), note, stages, specs, incl, warranty, sys_href(s), intake)

SYS_SUBNAV = lambda cur: [("City Water", "/city-water-filtration/", cur == "city"), ("Well Water", "/well-water-filtration/", cur == "well"), ("Drinking Water / RO", "/reverse-osmosis/", cur == "ro"), ("Compare", "/compare-systems/", cur == "compare"), ("Pricing", "/pricing/", cur == "pricing")]

def service_schema(name, desc, systems):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "description": desc, "provider": {"@id": BASE + "/#business"}, "areaServed": {"@type": "State", "name": "Minnesota"},
            "hasOfferCatalog": {"@type": "OfferCatalog", "name": name, "itemListElement": [{"@type": "Offer", "name": s["name"], "price": s["price"], "priceCurrency": "USD", "url": BASE + sys_href(s)} for s in systems]}}

def system_page(cat, slug, title, desc, h1, lead, concerns, extra_sections=""):
    systems = BY_CAT[cat]
    body = phero({"city": "City water solutions", "well": "Well water solutions", "ro": "Drinking water"}[cat], h1, lead, crumbs="Systems", subnav=SYS_SUBNAV(cat),
                 extra='<div class="hero-promo"><b>Included</b> RO drinking system<span class="long"> with every whole-home system</span></div>' if cat != "ro" else "")
    body += marquee()
    lo, hi = min(s["price"] for s in systems), max(s["price"] for s in systems)
    body += answer_box(*{
        "city": ("What does Twin Cities city water need, and what does a system cost?", "Municipal water in the Twin Cities is treated and safe, but it typically arrives hard and disinfected with chlorine or chloramine. A whole-home system that pairs catalytic carbon filtration with ion-exchange softening treats both at every tap. MSP Pure Water installs city-water systems for %s to %s, with a reverse osmosis drinking-water system, professional installation, a lifetime tank and valve warranty and a 10-year media warranty included." % (money(lo), money(hi))),
        "well": ("How is iron, manganese and sulfur treated in Minnesota well water?", "Iron and manganese are treated with chemical-free air oxidation and Katalox Light filtration (Dual Tank Well Water Filtration, %s installed). Rotten-egg sulfur odor and heavy iron need hydrogen peroxide injection followed by catalytic carbon (Iron & Sulfur Treatment, %s installed). Both include a softening tank and a reverse osmosis drinking-water system, and the final configuration is set from your water test." % (money(SYSTEMS["dual-tank-well"]["price"]), money(SYSTEMS["iron-sulfur"]["price"]))),
        "ro": ("How much does a reverse osmosis system cost installed?", "MSP Pure Water installs under-sink reverse osmosis drinking-water systems in the Twin Cities for %s (tank) or %s (tankless HW800 AlkaPro), including a dedicated faucet and professional installation. A tank RO is included free with any whole-home filtration system, and the tankless is a $200 upgrade." % (money(SYSTEMS["ro-tank"]["price"]), money(SYSTEMS["ro-tankless"]["price"])))}[cat])
    body += '<section class="section-tight"><div class="container">' + carousel(systems, {"city": "City water systems", "well": "Well water systems", "ro": "Drinking water systems"}[cat]) + "</div></section>"
    if cat == "well":
        body += '<section class="section-tight cream" id="add-ons"><div class="container"><p class="kicker">Recommended for well water</p><h2>Protection add-ons</h2><div class="grid grid-2" style="margin-top:1.5rem">' + "".join(system_card(s) for s in BY_CAT["addon"]) + "</div></div></section>"
    body += extra_sections
    body += installs(INSTALL_SETS[cat], heading="Installed in Minnesota homes", lead="Real MSP Pure Water installations, not renderings.", cream=True)
    body += '<section class="section"><div class="container"><p class="kicker">Common concerns</p><h2 style="max-width:22ch">%s</h2><div class="grid grid-3" style="margin-top:2rem">%s</div></div></section>' % (concerns[0], "".join('<div class="reveal"><h3 style="font-size:1.35rem">%s</h3><p class="muted">%s</p></div>' % (t, p) for t, p in concerns[1]))
    body += best_price() + faq_block([q for q in FAQ if any(k in q["q"].lower() for k in {"city": ["cost", "filtration and softening", "every faucet", "salt", "pressure"], "well": ["well", "cost", "maintenance", "tested", "warranty"], "ro": ["reverse osmosis", "tank", "every faucet", "cost"]}[cat])][:5]) + final_cta()
    return page(slug, title, desc, body, schema=[service_schema(h1, desc, systems)])

def city_page():
    return system_page("city", "city-water-filtration", "Water Softener Systems | Minneapolis & St. Paul | MSP Pure Water",
        "Whole-home water filtration and softening for Minneapolis, St. Paul and Twin Cities homes on municipal water. Published prices from $2,999, RO included.",
        "Water softener and filtration systems for Twin Cities homes", "Municipal water is treated and safe, but it typically arrives hard and disinfected with chlorine or chloramine. These systems soften and filter every tap in the house.",
        ("What's in Twin Cities city water", [("Hardness", "Minnesota groundwater is generally hard. Calcium and magnesium cause scale on fixtures, water heaters and appliances."), ("Chlorine and chloramine", "Twin Cities utilities use disinfectants including chloramine. They affect taste and odor and call for catalytic carbon."), ("Dissolved solids", "Minerals that affect drinking-water taste. Point-of-use reverse osmosis handles them at the kitchen sink.")]))

def well_page():
    return system_page("well", "well-water-filtration", "Well Water Filtration & Iron Treatment | MN | MSP Pure Water",
        "Chemical-free well water treatment for iron, sulfur odor, manganese and hardness in Minnesota. Dual tank systems from $4,499 with RO included.",
        "Well water filtration systems for Minnesota homes", "Private wells in Minnesota commonly carry iron, manganese and hardness, and in some areas hydrogen sulfide. Final configuration is confirmed from your water test.",
        ("What's in Minnesota well water", [("Iron and manganese", "Both occur naturally in Minnesota groundwater. They stain fixtures and laundry and need oxidation plus filtration."), ("Hydrogen sulfide", "The rotten-egg smell. Oxidation converts it into a filterable form."), ("Sediment and microorganisms", "A pre-system sediment filter protects your equipment; a UV purifier adds a disinfection barrier after filtration.")]))

def ro_page():
    extra = ('<section class="section cream"><div class="container two-col"><div><p class="kicker">What reverse osmosis does</p><h2>A finer barrier for the water you drink.</h2><p>Reverse osmosis pushes water through a semipermeable membrane under pressure. Water molecules pass; a broad range of dissolved solids is rejected and sent to drain. The treated water goes to its own faucet at the kitchen sink.</p><p>RO is a point-of-use method. It treats one location for drinking and cooking, not the whole house, which is why we pair it with whole-home filtration or softening and include it free with every whole-home system.</p></div>'
             '<div class="founder"><blockquote>Tank or tankless, the RO faucet is the one your family will use fifty times a day.</blockquote><p class="muted" style="color:rgba(255,255,255,.7)">Tank RO is $799 and the tankless HW800 AlkaPro is $999 on their own. With any whole-home system, the tank RO is included free and the tankless is a $200 upgrade.</p></div></div></section>')
    return system_page("ro", "reverse-osmosis", "Reverse Osmosis Systems | Twin Cities | MSP Pure Water",
        "Tank or tankless reverse osmosis installed at your kitchen sink in the Twin Cities. $799 tank, $999 tankless. Tank RO is free with any whole-home system.",
        "Reverse osmosis systems for Twin Cities homes", "Point-of-use reverse osmosis produces a treated drinking-water stream at a dedicated kitchen faucet. Tank or tankless, professionally installed. A tank RO is included free with any whole-home system, and the tankless is a $200 upgrade.",
        ("Drinking-water questions we hear most", [("Taste", "Residual chlorine, hardness and dissolved solids all affect taste. RO plus remineralization is the fix most homeowners notice first."), ("Bottled water", "A dedicated faucet replaces the cases, the clutter and the recycling."), ("Well water", "On a well, RO adds a second barrier for drinking water after whole-home treatment handles iron and hardness.")]), extra)

def compare_page():
    cols = [SYSTEMS[i] for i in ["whole-home-softener", "dual-tank-city", "salt-free-conditioner", "salt-free", "dual-tank-well", "iron-sulfur"]]
    def row(label, fn): return "<tr><th>%s</th>%s</tr>" % (label, "".join("<td>%s</td>" % fn(s) for s in cols))
    yes = '<span class="yes">%s Yes</span>' % ICON["check"]; no = '<span class="no">—</span>'
    tbl = ('<table class="compare"><thead><tr><th>Compare</th>%s</tr></thead><tbody>' % "".join('<th><img src="/assets/img/%s" width="56" height="56" loading="lazy" alt="%s" class="cthumb"><br>%s</th>' % (s["image"].replace(".webp", "-640.webp") if has_img(s["image"].replace(".webp", "-640.webp")) else s["image"], e(s["image_alt"]), e(s["short"])) for s in cols) +
        row("Water source", lambda s: "City water" if s["category"] == "city" else "Well water") +
        row("Installed price", lambda s: '<span class="cprice"><s class="was">%s</s> %s</span>' % (money(s["list_price"]), money(s["price"]))) +
        row("Softens (ion exchange)", lambda s: yes if s["id"] not in ("salt-free", "salt-free-conditioner") else '<span class="no">Salt-free conditioning only</span>') +
        row("Chlorine / chloramine", lambda s: '<span class="no">Not included</span>' if s["id"] == "salt-free-conditioner" else yes if s["category"] == "city" else '<span class="no">Not typical on wells</span>') +
        row("Iron, sulfur, manganese", lambda s: yes if s["category"] == "well" else no) +
        row("Treatment", lambda s: "Air oxidation (chemical-free)" if s["id"] == "dual-tank-well" else "Peroxide injection + carbon" if s["id"] == "iron-sulfur" else "Salt-free conditioner only" if s["id"] == "salt-free-conditioner" else "Carbon + salt-free conditioner" if s["id"] == "salt-free" else "Carbon + softening, two tanks" if s["id"] == "dual-tank-city" else "Carbon + softening, one tank") +
        row("Softening capacity", lambda s: dict(s["specs"]).get("Softening capacity", "Sized at consultation")) +
        row("Valve flow", lambda s: dict(s["specs"]).get("Valve flow rate", "Sized at consultation")) +
        row("RO drinking system", lambda s: '<span class="yes">Included free</span>') +
        row("Warranty", lambda s: s.get("warranty", "—")) +
        row("Best for", lambda s: e(s["for"])) +
        '</tbody><tfoot><tr><td></td>%s</tr></tfoot></table>' % "".join('<td><a class="btn btn-sm btn-gold" href="%s">Configure</a> <a class="btn btn-sm btn-outline on-light" href="/schedule/?system=%s">Schedule</a></td>' % (sys_href(s), s["id"]) for s in cols))
    body = phero("Compare systems", "Every whole-home system, side by side.", "Same facts we use in the consultation. Add-ons and reverse osmosis options are listed below the table.", crumbs="Systems", subnav=SYS_SUBNAV("compare"))
    body += '<section class="section" data-view-event="system_comparison_used"><div class="container"><div class="tablewrap">%s</div><p class="muted" style="margin-top:1rem;font-size:.9rem">Well-water configuration is confirmed from your water test during the phone consultation. %s</p></div></section>' % (tbl, e(SYS["promo"]["travel"]))
    body += '<section class="section cream"><div class="container"><h2>Drinking water &amp; add-ons</h2><div class="grid grid-4" style="margin-top:1.5rem">%s</div></div></section>' % "".join(system_card(s) for s in BY_CAT["ro"] + BY_CAT["addon"])
    body += best_price() + final_cta()
    return page("compare-systems", "Compare Water Softeners & Filtration Systems | MSP Pure Water", "Side-by-side comparison of MSP Pure Water whole-home city and well systems: treatment, capacity, flow, price and what's included.", body)

def pricing_page():
    body = phero("No mystery pricing", "See every price before you schedule.", "No in-home presentation required to find out what the equipment costs. " + SYS["promo"]["ro_included"], crumbs="Pricing", subnav=SYS_SUBNAV("pricing"))
    cp = [s["price"] for s in BY_CAT["city"]]; wp = [s["price"] for s in BY_CAT["well"]]
    body += answer_box("How much does a whole-home water filtration system cost in Minnesota?", "At MSP Pure Water, whole-home filtration and softening systems for city water cost %s to %s installed, and well-water systems cost %s to %s installed. Every whole-home system includes a reverse osmosis drinking-water system, professional installation, a lifetime tank and valve warranty and a 10-year media warranty. Reverse osmosis on its own is %s (tank) or %s (tankless). Prices are published and the same for every customer." % (
        money(min(cp)), money(max(cp)), money(min(wp)), money(max(wp)), money(SYSTEMS["ro-tank"]["price"]), money(SYSTEMS["ro-tankless"]["price"])))
    body += '<section class="section" data-view-event="pricing_viewed"><div class="container"><p class="muted" style="font-size:.85rem;margin-bottom:1.5rem">Prices last updated %s.</p>' % BUILD_MONTH
    for c in SYS["categories"]:
        rows = "".join('<div class="pricing-row has-thumb">' + thumb(s) + '<div><b>%s</b>%s<small>%s</small></div>%s<a class="btn btn-sm btn-navy" href="/schedule/?system=%s">Schedule</a></div>' % (
            e(s["name"]), ' <span class="badge" style="position:static;display:inline-block;margin-left:.5rem">%s</span>' % e(s["badge"]) if s.get("badge") and c["id"] != "ro" else "", e(s["for"]), price_html(s, small=""), s["id"]) for s in BY_CAT[c["id"]]).replace('href="/schedule/?system=', 'href="/systems/').replace('">Schedule</a>', '/">Configure</a>')
        body += '<div class="pricing-cat"><header><h2 style="margin:0">%s</h2><p>%s</p></header>%s<p style="margin-top:1rem"><a class="link" href="%s">Explore %s</a></p></div>' % (e(c["label"]), e(c["intro"]), rows, {"city": "/city-water-filtration/", "well": "/well-water-filtration/", "ro": "/reverse-osmosis/", "addon": "/well-water-filtration/#add-ons"}[c["id"]], e(c["label"].lower()))
    body += '<p class="note">%s %s %s</p></div></section>' % (e(SYS["promo"]["basement_ro"]), e(SYS["promo"]["financing"]), e(SYS["promo"]["travel"]))
    body += best_price() + faq_block([q for q in FAQ if "cost" in q["q"].lower() or "guarantee" in q["q"].lower() or "warranty" in q["q"].lower() or "basement" in q["q"].lower()]) + final_cta()
    return page("pricing", "Water Softener & Filtration System Cost in MN | MSP Pure Water", "Every MSP Pure Water system price published: whole-home from $2,999, well systems from $4,499, reverse osmosis from $799. RO included with every whole-home system.", body)

def problems_hub():
    cards = "".join('<a class="source reveal" href="%s" data-intake=\'%s\' data-intake-via="problems_hub"><span class="num">%s</span><h3 style="font-size:1.5rem">%s</h3><p class="muted" style="margin:0">%s</p><span class="go">%s %s</span></a>' % (
        "/water-problems/%s/" % p["id"] if p.get("page") else "/#problem-%s" % p["id"], json.dumps({"water_problems": [p["label"]], "system_interest": p["interest"]}), e(p["tag"]), e(p["label"]), e(trunc(p["cause"], 140)), "Read more" if p.get("page") else "Explore", ICON["arrow"]) for p in PROBLEMS)
    body = phero("Water problems", "What's wrong with my water?", "Every symptom has a cause and a correct treatment. Pick yours.", crumbs="Water Problems") + '<section class="section"><div class="container"><div class="grid grid-3">%s</div></div></section>' % cards + final_cta()
    return page("water-problems", "Common Water Problems in Minnesota Homes | MSP Pure Water", "Hard water, chlorine, iron, sulfur odor, manganese and drinking-water concerns: causes and the correct treatment for each.", body)

def problem_page(p):
    systems = [SYSTEMS[s] for s in p["systems"]]
    others = [q for q in PROBLEMS if q.get("page") and q["id"] != p["id"]]
    body = phero(p["tag"] + " water", p["label"] if p["id"] != "chlorine-chloramine" else "Chlorine & Chloramine", p["cause"], crumbs='<a href="/water-problems/">Water Problems</a>')
    PQ = {"hard-water": "How do you fix hard water in Minnesota?", "chlorine-chloramine": "How do you remove chlorine and chloramine from city water?", "iron": "How do you remove iron from well water?",
          "sulfur-odor": "Why does my well water smell like rotten eggs, and how is it fixed?", "manganese": "How do you remove manganese from well water?", "drinking-water": "How do I get purified drinking water at my kitchen sink?"}
    s0 = systems[0]
    body += answer_box(PQ.get(p["id"], "How is %s treated?" % p["label"].lower()), "%s MSP Pure Water installs the %s for %s in the Twin Cities and Greater Minnesota%s." % (
        p["approach"], s0["name"], money(s0["price"]), ", with a reverse osmosis drinking-water system included" if s0["category"] in ("city", "well") else ""))
    body += ('<section class="section"><div class="container two-col"><div><p class="kicker">How MSP approaches it</p><h2>The correct treatment, not a generic box.</h2><p class="lead">%s</p><div style="display:flex;gap:.75rem;flex-wrap:wrap;margin-top:1.5rem"><a class="btn btn-gold btn-lg" href="/find-my-system/" data-intake=\'%s\' data-intake-via="problem_page">Find my system</a><a class="btn btn-outline on-light btn-lg" href="/schedule/">Schedule Now</a></div></div>'
             '<div class="founder"><p class="kicker">Which system category may apply</p>%s</div></div></section>') % (e(p["approach"]), json.dumps({"water_problems": [p["label"]], "system_interest": p["interest"]}), "".join('<a href="%s" style="color:#fff;text-decoration:none;display:flex;justify-content:space-between;gap:1rem;padding:.8rem 0;border-bottom:1px solid var(--line-dark)"><b>%s</b><span class="serif" style="font-size:1.3rem;color:var(--gold-300)"><s style="opacity:.55;font-size:.9rem;margin-right:.4rem">%s</s>%s%s</span></a>' % (sys_href(s), e(s["name"]), money(s["list_price"]), s.get("price_prefix", ""), money(s["price"])) for s in systems))
    body += '<section class="section cream"><div class="container"><p class="kicker">Systems for this problem</p><div class="grid grid-3">%s</div></div></section>' % "".join(system_card(s) for s in systems[:3])
    body += '<section class="section"><div class="container"><p class="kicker">Other problems</p><ul class="chips">%s</ul></div></section>' % "".join('<li><a class="chip" href="/water-problems/%s/" style="text-decoration:none;display:inline-block">%s</a></li>' % (q["id"], e(q["nav"])) for q in others)
    body += final_cta()
    return page("water-problems/" + p["id"], p["seo_title"], p["seo_desc"], body)

def configurator(s):
    """SystemConfigurator: options -> live total -> Schedule CTA. Presentation only; JS in ui.js."""
    groups = ""
    for g in s.get("options", []):
        if g["type"] == "single":
            groups += '<div class="cfg-group"><span>%s</span>%s</div>' % (e(g["label"]), "".join(
                '<label class="opt"><span class="lab"><input type="radio" name="cfg-%s" value="%d"%s> %s</span><span class="add%s">%s</span></label>' % (
                    g["key"], i, " checked" if i == 0 else "", e(c["label"]), " inc" if c.get("inc") else "", "Included" if c.get("inc") else "+" + money(c["add"])) for i, c in enumerate(g["choices"])))
        else:
            groups += '<div class="cfg-group"><label class="opt"><span class="lab"><input type="checkbox" name="cfg-%s"%s> %s%s</span><span class="add">+%s</span></label></div>' % (
                g["key"], " checked" if g.get("rec") else "", e(g["label"]), ' <span class="rec">Recommended</span>' if g.get("rec") else "", money(g["add"]))
    cfg = {"id": s["id"], "name": s["short"], "price": s["price"], "list": s.get("list_price", 0), "options": s.get("options", []), "interest": {"city": "Whole Home Filtration", "well": "Well Water Treatment", "ro": "Reverse Osmosis", "addon": "Well Water Treatment"}[s["category"]], "water_source": {"city": "City Water", "well": "Well Water"}.get(s["category"], "")}
    incl = "".join("<li>%s<span>%s</span></li>" % (ICON["check"], e(i)) for i in s["included"])
    return ('<div class="buybox" data-configurator><script type="application/json">%s</script>%s<h1>%s</h1>%s%s<p class="fine">%s</p>%s'
            '<ul class="incl">%s</ul><div class="total"><div><b data-total>%s</b><div style="font-size:.8rem;color:var(--muted)" data-config-line></div></div><span>installed price</span></div>'
            '<div class="cta"><a class="btn btn-gold btn-lg btn-block" href="/schedule/?system=%s" data-cta>Schedule installation</a><a class="btn btn-outline on-light btn-block" href="/find-my-system/">Not sure? Find my system</a></div>'
            '<div class="trust-mini"><span>%s No deposit</span><span>%s Best Price Guarantee</span><span>%s Phone consultation first</span></div>'
            '<p class="fine">%s</p></div>') % (
        json.dumps(cfg).replace("</", "<\\/"), '<span class="badge" style="position:static;display:inline-block">%s</span>' % e(s["badge"]) if s.get("badge") else "", e(s["name"]), price_html(s), nsf_badge(True) if s.get("nsf") else "", e(s["for"]), groups, incl, money(s["price"]), s["id"],
        ICON["check"], ICON["tag"], ICON["phone"], e(SYS["promo"]["financing"] + " " + SYS["promo"]["travel"]))

def slide(s, i, n):
    stages = ('<ol class="stages steps-row">%s</ol>' % "".join('<li><span class="n">%s</span><div><b>%s</b><p>%s</p></div></li>' % (st["n"], e(st["title"]), e(st["text"])) for st in s["stages"])) if s["stages"] else ""
    specs = ('<table class="specs compact"><tbody>%s</tbody></table>' % "".join("<tr><th>%s</th><td>%s</td></tr>" % (e(k), e(v)) for k, v in s["specs"][:5])) if s["specs"] else '<p class="note">%s</p>' % e(s.get("specs_note", ""))
    badge = '<span class="badge">%s</span>' % e(s["badge"]) if s.get("badge") else ""
    intake = json.dumps({"system_interest": {"city": "Whole Home Filtration", "well": "Well Water Treatment", "ro": "Reverse Osmosis", "addon": "Well Water Treatment"}[s["category"]], "water_source": {"city": "City Water", "well": "Well Water"}.get(s["category"], "")})
    return ('<article class="slide" id="%s" data-active="%s" role="tabpanel" aria-label="%s"><div class="slide-media"><img src="/assets/img/%s" srcset="/assets/img/%s 640w, /assets/img/%s 1024w" sizes="(max-width:860px) 90vw, 560px" width="1024" height="1280" loading="%s" alt="%s"></div>'
            '<div class="slide-body"><div>%s<h3>%s</h3>%s<div class="pills">%s</div></div><p style="margin:0;color:var(--muted)">%s</p><ul class="tags">%s</ul>'
            '<div class="slide-cols"><div><h4>Why it leads the industry</h4>%s</div><div><h4>Verified specifications</h4>%s</div></div>'
            '<div class="slide-actions"><a class="btn btn-gold" href="%s" data-intake=\'%s\'>Configure &amp; schedule</a><a class="btn btn-outline on-light" href="%s">Full details</a>%s</div></div>'
            '<div class="slide-steps"><h4>How it works</h4>%s</div></article>') % (
        s["id"], "true" if i == 0 else "false", e(s["name"]), s["image"], s["image"].replace(".webp", "-640.webp"), s["image"], "eager" if i == 0 else "lazy", e(s["image_alt"]),
        badge, e(s["name"]), price_html(s), nsf_badge(True) if s.get("nsf") else "", e(s.get("what_it_does") or s["for"]), "".join("<li>%s</li>" % e(p) for p in s["problems"]), leads_list(s), specs, sys_href(s), intake, sys_href(s),
        '<span class="promo-line">%s RO drinking system included</span>' % ICON["drop"] if s["category"] in ("city", "well") else "", stages)

def carousel(systems, label):
    n = len(systems)
    dots = "".join('<button type="button" role="tab" aria-selected="%s" data-slide="%d">%s</button>' % ("true" if i == 0 else "false", i, e(s["short"])) for i, s in enumerate(systems))
    return ('<div class="carousel" data-carousel><div class="carousel-head"><div class="carousel-dots" role="tablist" aria-label="%s">%s</div><div class="carousel-nav"><button type="button" data-prev aria-label="Previous system">%s</button><span class="count"><span data-current>1</span> / %d</span><button type="button" data-next aria-label="Next system">%s</button></div></div>%s</div>') % (
        e(label), dots, ICON["arrow"].replace('<svg', '<svg style="transform:rotate(180deg)"'), n, ICON["arrow"], "".join(slide(s, i, n) for i, s in enumerate(systems)))

NSF_ICON = '<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="30" fill="#0A5AA8"/><circle cx="32" cy="32" r="23" fill="none" stroke="#fff" stroke-width="2.5"/><text x="32" y="38" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-weight="700" font-size="18" fill="#fff">NSF</text></svg>'
def nsf_badge(small=False):
    return '<span class="pill pill-nsf">%s Every component NSF certified</span>' % NSF_ICON

def leads_list(s):
    if not s.get("leads"): return ""
    return '<ul class="leads">%s</ul>' % "".join("<li>%s<span>%s</span></li>" % (ICON["check"], e(l)) for l in s["leads"])

def components_section(s):
    ids = s.get("components") or []
    if not ids: return ""
    cards = ""
    for cid in ids:
        c = COMPONENTS[cid]
        cards += ('<article class="comp reveal"><span class="kicker">%s</span><h3>%s</h3><dl><div><dt>What it is</dt><dd>%s</dd></div><div><dt>What it does</dt><dd>%s</dd></div><div><dt>Why it matters</dt><dd>%s</dd></div></dl><ul class="comp-stats">%s</ul></article>') % (
            e(c["kicker"]), e(c["name"]), e(c["what"]), e(c["does"]), e(c["value"]), "".join("<li><b>%s</b><span>%s</span></li>" % (e(v), e(k)) for k, v in c["stats"]))
    return ('<section class="section" id="inside"><div class="container"><div class="grid grid-2" style="align-items:end;margin-bottom:2rem"><div><p class="kicker">Inside the system</p><h2>Every component, and why we chose it.</h2></div><p class="lead">No mystery boxes. These are the exact parts in the %s, what each one does to your water, and the value it adds over what most companies install.</p></div><div class="comp-grid">%s</div></div></section>') % (e(s["short"]), cards)

def product_page(s):
    cat = {"city": "City water", "well": "Well water", "ro": "Drinking water", "addon": "Well water add-on"}[s["category"]]
    cat_link = {"city": "/city-water-filtration/", "well": "/well-water-filtration/", "ro": "/reverse-osmosis/", "addon": "/well-water-filtration/#add-ons"}[s["category"]]
    pills = ('<span class="pill">%s Reverse osmosis drinking-water system included</span>' % ICON["check"] if s["category"] in ("city", "well") else "") + (nsf_badge() if s.get("nsf") else "")
    # option chips (configurator)
    groups = ""
    for g in s.get("options", []):
        if g["type"] == "single":
            req = (' data-requires=\'%s\'' % json.dumps(g["requires"])) if g.get("requires") else ""
            if g["key"] == "basement":
                groups += fixture_group(g, req); continue
            groups += '<div class="cfg-group" data-group><span>%s <em data-choice>— %s</em></span><div class="chips">%s</div>%s</div>' % (e(g["label"]), e(g["choices"][0]["label"]), "".join(
                '<label class="chipopt has-img"><input type="radio" name="cfg-%s" value="%d"%s%s><span>%s%s</span></label>' % (g["key"], i, " checked" if i == 0 else "", req if i else "", option_thumb(g["key"], c["label"]), e(c["label"]) + ("" if c.get("inc") else " +" + money(c["add"]))) for i, c in enumerate(g["choices"])),
                '<p class="cfg-help">%s</p>' % e(g["note"]) if g.get("note") else "")
            if g["key"] == "ro": groups += '<p class="cfg-help">See the <a href="/systems/ro-tank/">tank RO</a> and <a href="/systems/ro-tankless/">tankless RO</a>.</p>'
        else:
            groups += '<div class="cfg-group" data-group><span>%s <em data-choice>— %s</em></span><div class="chips"><label class="chipopt has-img"><input type="checkbox" name="cfg-%s"%s%s><span>%s%s +%s</span></label></div>%s</div>' % (
                e(g["label"]), "Yes" if g.get("rec") else "No", g["key"], " checked" if g.get("rec") else "", (' data-requires=\'%s\'' % json.dumps(g["requires"])) if g.get("requires") else "", option_thumb(g["key"]), "Add" if not g.get("rec") else "Included in quote", money(g["add"]),
                '<p class="cfg-help">%s <a href="%s">See the %s</a></p>' % (e(g.get("note", "")), sys_href(SYSTEMS[OPTION_IMG[g["key"]]]), e(SYSTEMS[OPTION_IMG[g["key"]]]["short"])) if g["key"] in OPTION_IMG else ('<p class="cfg-help">%s</p>' % e(g["note"]) if g.get("note") else ""))
    cfg = {"id": s["id"], "name": s["short"], "price": s["price"], "list": s.get("list_price", 0), "options": s.get("options", []), "interest": {"city": "Whole Home Filtration", "well": "Well Water Treatment", "ro": "Reverse Osmosis", "addon": "Well Water Treatment"}[s["category"]], "water_source": {"city": "City Water", "well": "Well Water"}.get(s["category"], "")}
    trust = '<ul class="trust-row"><li>%s<span>Best Price Guarantee</span></li><li>%s<span>Professional install</span></li><li>%s<span>NSF certified components</span></li><li>%s<span>Lifetime tank &amp; valve warranty</span></li></ul>' % (ICON["tag"], ICON["wrench"], NSF_ICON, ICON["shield"])
    desc_lines = "".join("<p><b>%s:</b> %s</p>" % (e(a), e(b)) for a, b in s.get("description_lines", []))
    spec_line = " | ".join("%s %s" % (v, " ".join(w if w.isupper() else w.lower() for w in k.split())) for k, v in s["specs"][:5]) if s["specs"] else ""
    accordions = ('<div class="acc"><details open><summary>Description %s</summary><div class="acc-body"><p>%s</p>%s%s</div></details>'
                  '<details><summary>Installation &amp; Scheduling %s</summary><div class="acc-body"><p>Call or text and we set a time for your free phone consultation. We confirm your selections, your water and every detail, then set an installation date. Most whole-home systems are installed in a single visit, connected to your main water line, configured for your water and walked through with you before we leave. In-home presentations are available on request. %s</p></div></details>'
                  '<details><summary>Warranty &amp; Guarantee %s</summary><div class="acc-body"><p>%s We go through the exact terms with you on the phone before anything is installed. Best Price Guarantee: find a lower quote on comparable equipment and installation and we\'ll beat it, with priority booking.</p></div></details></div>') % (
        ICON["chev"], e(s.get("what_it_does") or s["for"]), desc_lines, ('<p class="spec-line"><b>Specs:</b> %s</p>' % e(spec_line)) if spec_line else "", ICON["chev"], e(SYS["promo"]["travel"]), ICON["chev"], (("Lifetime warranty on the tank and valve, 10-year warranty on the media, 1-year warranty on labor." if s["category"] in ("city", "well") else "1-year warranty on the reverse osmosis system and labor.") if s.get("warranty") else "Warranty details reviewed at your consultation."))
    buy = ('<div class="buy" data-configurator><script type="application/json">%s</script><h1>%s</h1><div class="pills">%s</div>%s<div class="price-note">Professional installation included</div>%s'
           '<a class="btn btn-gold btn-lg btn-block" href="/schedule/?system=%s" data-cta>Schedule Now</a><p class="or">or call or text <a href="tel:%s">%s</a></p><p class="fine center">We\'ll confirm your selections and every detail before your install date.</p>' + review_mini(2) + '%s%s</div>') % (
        json.dumps(cfg).replace("</", "<\\/"), e(s["name"]), pills, price_html(s, small="installed", cls="price price-cfg"), groups, s["id"], TEL, PHONE, trust, accordions)
    hero = ('<section class="section-tight"><div class="container"><div class="crumbs" style="font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-bottom:1.25rem"><a href="/">Home</a> / <a href="%s">%s systems</a> / %s</div>'
            '<div class="pdp"><div class="pdp-media"><img src="/assets/img/%s" width="1024" height="1024" alt="%s" fetchpriority="high"></div>%s</div></div></section>') % (cat_link, cat, e(s["short"]), s["image"], e(s["image_alt"]), buy)
    # Inside the system stepper
    inside = ""
    if s.get("aspects"):
        steps = ""
        for i, a in enumerate(s["aspects"]):
            steps += ('<div class="aspect" data-active="%s"><span class="kicker">%s</span><div class="crossed">%s</div><h3>%s</h3><p>%s</p><div class="stat-boxes">%s</div></div>') % (
                "true" if i == 0 else "false", e(a["kicker"]), e(a["crossed"]), e(a["headline"]), e(a["body"]), "".join('<div><span>%s</span><b>%s</b></div>' % (e(k), e(v)) for k, v in a["stats"]))
        callouts = "".join('<span class="callout" style="left:%d%%;top:%d%%">%s</span>' % (c["x"], c["y"], e(c["label"])) for c in s.get("callouts", []))
        n = len(s["aspects"])
        inside = ('<section class="section dark inside" id="inside"><div class="container"><div class="center"><p class="kicker">What we use &amp; why it matters</p><h2>Inside the System</h2>%s</div>'
                  '<div class="stepper" data-stepper><div class="aspects">%s<div class="step-nav"><button type="button" data-prev aria-label="Previous">%s</button><span class="count"><span data-current>1</span> of %d</span><button type="button" data-next aria-label="Next">%s</button></div>'
                  '<div class="step-cta"><a class="btn btn-gold" href="/schedule/?system=%s">Schedule this system</a><a class="btn btn-outline" href="tel:%s">Call %s</a></div></div>'
                  '<div class="callout-media"><img src="/assets/img/%s" width="1024" height="1024" loading="lazy" alt="%s">%s%s</div></div></div></section>') % (
            nsf_badge() if s.get("nsf") else "", steps, ICON["arrow"].replace('<svg', '<svg style="transform:rotate(180deg)"'), n, ICON["arrow"], s["id"], TEL, PHONE, s["image"], e(s["image_alt"]), callouts, ('<span class="callout-nsf">%s</span>' % NSF_ICON) if s.get("nsf") else "")
    related = [x for x in SYS["systems"] if x["category"] == s["category"] and x["id"] != s["id"]][:3] or [SYSTEMS["ro-tankless"]]
    body = hero + inside
    if s["category"] == "addon":
        body += answer_box("How much does the %s cost?" % s["name"], "The %s adds %s to an MSP Pure Water whole-home system, installed. %s" % (s["name"], money(s["price"]), s["for"]))
    else:
        body += answer_box("How much does the %s cost installed?" % s["name"], "The %s is %s installed by MSP Pure Water in the Twin Cities and Greater Minnesota. %s The price includes: %s." % (
            s["name"], money(s["price"]), s.get("what_it_does") or s["for"], ", ".join(i[0].lower() + i[1:] for i in s["included"])))
    body += installs(PRODUCT_INSTALLS.get(s["id"], INSTALL_SETS[s["category"]]), heading="What it looks like installed", lead="Real MSP Pure Water installations in Minnesota homes.")
    body += '<section class="section cream"><div class="container"><p class="kicker">Compare</p><h2>Other %s options</h2><div class="grid grid-3" style="margin-top:1.5rem">%s</div><p style="margin-top:1.5rem"><a class="link" href="/compare-systems/">Full side-by-side comparison</a></p></div></section>' % (cat.lower(), "".join(system_card(x) for x in related))
    body += faq_block([q for q in FAQ if any(k in q["q"].lower() for k in {"city": ["come to my home", "cost", "filtration and softening", "salt", "pressure"], "well": ["come to my home", "well", "tested", "maintenance", "warranty"], "ro": ["come to my home", "reverse osmosis", "basement", "tank", "every faucet"], "addon": ["come to my home", "sediment", "uv", "well"]}[s["category"]])][:4]) + final_cta()
    schema = {"@context": "https://schema.org", "@type": "Product", "name": s["name"], "description": s.get("what_it_does") or s["for"], "image": BASE + "/assets/img/" + s["image"], "brand": {"@type": "Brand", "name": "MSP Pure Water"},
              "offers": {"@type": "Offer", "price": s["price"], "priceCurrency": "USD", "availability": "https://schema.org/InStock", "url": BASE + sys_href(s), "seller": {"@id": BASE + "/#business"}}}
    if s.get("specs"): schema["additionalProperty"] = [{"@type": "PropertyValue", "name": k, "value": v} for k, v in s["specs"]]
    schema["sku"] = s["id"]; schema["category"] = cat + " treatment"
    desc = "%s, %s%s installed in the Twin Cities. %s" % (s["short"], s.get("price_prefix", ""), money(s["price"]), s["for"])
    if len(desc) > 158: desc = desc[:155].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return page("systems/" + s["id"], fit_title("%s | %s%s Installed" % (s.get("seo_short") or s["short"], s.get("price_prefix", ""), money(s["price"]))), desc, body, schema=[schema])

def areas_hub():
    counties = []
    for c in CITIES:
        if c["county"] not in counties: counties.append(c["county"])
    groups = ""
    for co in counties:
        cs = [c for c in CITIES if c["county"] == co]
        groups += '<div class="county reveal"><h3>%s <small>%d communities</small></h3><ul class="areas">%s</ul></div>' % (e(co), len(cs), "".join('<li><a class="%s" href="/service-areas/%s/">%s</a></li>' % ("core" if c.get("core") else "", c["slug"], e(c["city"])) for c in cs))
    regions = "".join('<div><b>%s</b><p>%s</p></div>' % (e(r["region"]), e(", ".join(r["cities"]))) for r in REGIONS["greater"])
    body = phero("Coverage", "Serving Minneapolis, St. Paul &amp; Greater Minnesota", "Whole-home filtration, softening, well-water treatment and reverse osmosis across the entire Twin Cities metro, with installs throughout Greater Minnesota. Consultations happen by phone, so distance never delays a recommendation.", crumbs="Service Areas",
                 extra='<div class="hero-promo"><b>%d</b> metro communities &middot; %d counties</div>' % (len(CITIES), len(counties)))
    body += ('<section class="section"><div class="container"><div class="grid grid-2" style="align-items:end"><div><p class="kicker">How coverage works</p><h2>Phone first. Then one visit to install.</h2></div><p class="lead">Every consultation starts as a scheduled phone call, wherever you live, with in-home presentations available on request. Travel fees apply only beyond 35 miles from Minneapolis.</p></div>'
             '<div class="coverage"><div><b>Twin Cities metro</b><p>Hennepin, Ramsey, Dakota, Anoka, Washington, Scott and Carver counties, plus the growing suburbs in Wright, Sherburne, Isanti and Chisago.</p></div><div><b>Greater Minnesota</b><p>Regular installs from St. Cloud to Rochester to Duluth. Travel fees may apply beyond 35 miles from Minneapolis; we quote them on the call.</p></div><div><b>City or well, anywhere</b><p>Metro homes are mostly on municipal water; outer suburbs and Greater Minnesota lean on private wells. We carry both system lines.</p></div></div></div></section>')
    body += '<section class="section cream"><div class="container"><p class="kicker">Twin Cities metro</p><h2 style="margin-bottom:2rem">Communities we serve, by county</h2>%s</div></section>' % groups
    body += ('<section class="section mn"><div class="container mn-grid"><div><p class="kicker">Greater Minnesota</p><h2>Outside the metro? We still come to you.</h2><p class="lead">These are the regions we install in most often. Not listed? Call or text and we\'ll tell you right away.</p><div class="region-list" style="margin-top:2rem">%s</div><div style="display:flex;gap:.75rem;flex-wrap:wrap;margin-top:2rem"><a class="btn btn-gold btn-lg" href="/schedule/">Schedule a phone consultation</a><a class="btn btn-outline btn-lg" href="tel:%s">%s Call or text %s</a></div></div><div class="mn-media reveal" data-parallax="24">%s</div></div></section>') % (
        regions, TEL, ICON["phone"], PHONE, '<img src="/assets/img/mn-home.webp" alt="A Minnesota home in winter at dusk" loading="lazy" width="1024" height="1280">' if has_img("mn-home.webp") else "")
    body += process() + final_cta()
    return page("service-areas", "Water Softener & Water Treatment Service Areas | MSP Pure Water", "MSP Pure Water serves %d Twin Cities communities across %d counties plus Greater Minnesota with water filtration, softening, well treatment and RO installation." % (len(CITIES), len(counties)), body)

def city_page_for(c):
    name = c["city"]
    nearby = [x for x in CITIES if x["county"] == c["county"] and x["slug"] != c["slug"]][:6]
    body = phero(c["county"] + " &middot; Minnesota", "Water softeners and water treatment in %s" % e(name), "Water softener installation, whole-home filtration, well-water treatment and reverse osmosis for %s homeowners, with published prices and no-pressure phone consultations." % e(name), crumbs='<a href="/service-areas/">Service Areas</a>')
    body += ('<section class="section"><div class="container two-col"><div><p class="kicker">Local, transparent, professional</p><h2>Systems for %s homes, priced up front.</h2><p>Whether your %s home is on municipal water or a private well, we start with the water problem and match the equipment to it. Every system price is published, the reverse osmosis drinking-water system is included, and you can call or text to schedule.</p>'
             '<p>Want to know exactly what\'s in your water? City customers can request the annual Consumer Confidence Report from their water utility; well owners should have a current water test. We go over either one with you on the phone.</p>'
             '<div style="display:flex;gap:.75rem;flex-wrap:wrap;margin-top:1.5rem"><a class="btn btn-gold btn-lg" href="/find-my-system/">Find My System</a><a class="btn btn-outline on-light btn-lg" href="/schedule/">Schedule Now</a></div></div>'
             '<div class="founder"><p class="kicker">Popular in %s</p>%s</div></div></section>') % (e(name), e(name), e(name), "".join('<a href="%s" style="color:#fff;text-decoration:none;display:flex;justify-content:space-between;gap:1rem;padding:.8rem 0;border-bottom:1px solid var(--line-dark)"><b>%s</b><span class="serif" style="font-size:1.3rem;color:var(--gold-300)"><s style="opacity:.55;font-size:.9rem;margin-right:.4rem">%s</s>%s</span></a>' % (sys_href(s), e(s["short"]), money(s["list_price"]), money(s["price"])) for s in [SYSTEMS["whole-home-softener"], SYSTEMS["dual-tank-well"], SYSTEMS["ro-tankless"]]))
    body += '<section class="section cream"><div class="container"><div class="grid grid-3">%s</div></div></section>' % "".join(system_card(SYSTEMS[i]) for i in ["whole-home-softener", "dual-tank-well", "ro-tankless"])
    body += faq_block([
        {"q": "Who installs water softeners and whole-home water filtration in %s, MN?" % name, "a": "MSP Pure Water installs whole-home water filtration, water softeners, well-water treatment and reverse osmosis systems in %s and throughout %s. Prices are published, consultations happen by phone with in-home presentations on request, and you can call or text %s any time." % (name, c["county"], PHONE)},
        {"q": "How much does a whole-home water filtration system cost in %s?" % name, "a": "In %s, MSP Pure Water's whole-home filtration and softening system is %s installed, including a reverse osmosis drinking-water system, professional installation, a lifetime tank and valve warranty and a 10-year media warranty. Well-water systems start at %s installed." % (name, money(SYSTEMS["whole-home-softener"]["price"]), money(SYSTEMS["dual-tank-well"]["price"]))},
        {"q": "Do you come to my home in %s for a consultation?" % name, "a": FAQ[0]["a"]}],
        heading="Water treatment in %s: quick answers" % name, kicker="Quick answers", more=False)
    if nearby: body += '<section class="section"><div class="container"><p class="kicker">Nearby</p><ul class="chips">%s</ul></div></section>' % "".join('<li><a class="chip" style="text-decoration:none;display:inline-block" href="/service-areas/%s/">%s</a></li>' % (x["slug"], e(x["city"])) for x in nearby)
    body += final_cta()
    schema = {"@context": "https://schema.org", "@type": "Service", "name": "Water softener installation and water treatment in %s, MN" % name, "provider": {"@id": BASE + "/#business"}, "areaServed": {"@type": "City", "name": name + ", MN"}, "serviceType": "Water filtration, water softening, well water treatment, reverse osmosis installation"}
    return page("service-areas/" + c["slug"], fit_title("Water Softener & Water Treatment in %s, MN" % name), "Water softener installation, whole-home filtration, well water treatment and reverse osmosis in %s, MN. Prices from $2,999, RO included." % name, body, schema=[schema])

def about_page():
    body = phero("Minneapolis, St. Paul & Greater Minnesota", "Why MSP Pure Water", "Better water for Minnesota homes: honestly assessed, fairly priced, installed cleanly, and backed personally.", crumbs="Why MSP")
    body += ('<section class="section"><div class="container founder-grid"><div class="portrait reveal"><img src="/assets/img/founder-prince.webp" srcset="/assets/img/founder-prince-480.webp 480w, /assets/img/founder-prince.webp 960w" sizes="(max-width:860px) 90vw, 420px" width="960" height="1200" alt="Prince, founder and CEO of MSP Pure Water"><div class="cap">Founder &amp; CEO<b>Prince</b></div></div><div><p class="kicker">Meet the founder</p><h2>Prince</h2><p>Being from Minnesota himself, Prince understands how important water quality is here. From hard-water buildup to the long-term wear it puts on plumbing, fixtures and appliances, homeowners deserve solutions that prevent problems before they become expensive repairs.</p>'
             '<p>He started MSP Pure Water because he was tired of seeing overpriced water solutions, with homeowners quoted thousands more than the work was worth for the same equipment. The company exists to make water treatment affordable without cutting a corner on quality.</p>'
             '<p>When you work with MSP Pure Water, you work with Prince directly. Every recommendation and every install runs through him personally. That accountability is not a selling point. It is just how the business operates.</p></div>'
             '<div class="founder" style="margin-top:1.5rem"><blockquote>We run the same systems we install. We\'re not selling you something we wouldn\'t put in our own house.</blockquote><div class="stat-row"><div><b>%s</b><span>Stars on Google</span></div><div><b>Phone</b><span>Consultations, in-home on request</span></div><div><b>24 h</b><span>Open every day</span></div><div><b>$2,999</b><span>Whole-home from</span></div></div></div></div></div></section>') % (SITE["google_rating"])
    facts = [("Business", "MSP Pure Water"), ("What we do", "Whole-home water filtration, water softening, well-water treatment and reverse osmosis drinking-water systems, professionally installed"),
             ("Service area", "Minneapolis, St. Paul, the Twin Cities metro (%d communities) and Greater Minnesota" % len(CITIES)), ("Founder", "Prince, Founder & CEO"),
             ("Phone", PHONE + " (call or text)"), ("Hours", "Open 24 hours, every day"), ("Consultations", "By phone, with in-home presentations on request"),
             ("Pricing", "Published. Whole-home systems from %s installed; well-water systems from %s; reverse osmosis from %s" % (money(SYSTEMS["whole-home-softener"]["price"]), money(SYSTEMS["dual-tank-well"]["price"]), money(SYSTEMS["ro-tank"]["price"]))),
             ("Included", "Reverse osmosis drinking-water system with every whole-home system, professional installation"), ("Warranty", "Lifetime on tank and valve, 10 years on media, 1 year on labor; 1 year on reverse osmosis systems"), ("Guarantee", "Best Price Guarantee: we beat any comparable installed quote"), ("Google rating", SITE["rating_line"])]
    body += '<section class="section"><div class="container"><p class="kicker">At a glance</p><h2>MSP Pure Water facts</h2><dl class="facts">%s</dl></div></section>' % "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (e(k), e(v)) for k, v in facts)
    body += installs(INSTALL_SETS["home"], cream=True)
    body += why()
    std = [("Free phone assessment first", "We go over your water and your home on the phone before we recommend anything. In-home presentations are available on request."), ("Honest recommendation", "The right system for your home and budget, not the most expensive option on the list."), ("Clean installation", "Professional work and a full walkthrough of how your system works before we leave."), ("Fast, real answers", "Call or text and we get back to you within 24 hours with real answers, not a runaround."), ("No oversell, ever", "We recommend only what makes sense for your home and your water profile."), ("Local and personally accountable", "When you call, you reach someone who knows the job. Not a dispatcher, not a call center.")]
    body += '<section class="section cream"><div class="container"><p class="kicker">Our standards</p><h2 style="max-width:20ch">You can rely on the quality and professionalism of our work.</h2><div class="grid grid-3" style="margin-top:2rem">%s</div></div></section>' % "".join('<div class="reveal"><h3 style="font-size:1.35rem">%s</h3><p class="muted">%s</p></div>' % (t, p) for t, p in std)
    body += reviews() + process() + final_cta()
    return page("about", "About MSP Pure Water | Why Twin Cities Homeowners Choose Us", "Meet Prince, founder of MSP Pure Water, and see why Twin Cities homeowners choose transparent pricing, water-specific systems and professional installation.", body)

def faq_page():
    schema = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in FAQ]}
    body = phero("Questions", "Frequently asked questions", "Straight answers about softening, filtration, reverse osmosis and well-water treatment.", crumbs="FAQ")
    body += faq_block(FAQ, heading="Everything homeowners ask us", more=False).replace('class="section cream"', 'class="section"')
    body += '<section class="section cream"><div class="container center"><h2>Still have a question?</h2><p class="lead">Call or text any time. We answer 24 hours a day.</p><div style="display:flex;gap:.75rem;justify-content:center;flex-wrap:wrap"><a class="btn btn-navy btn-lg" href="tel:%s">%s %s</a><a class="btn btn-gold btn-lg" href="/schedule/">Schedule Now</a></div></div></section>' % (TEL, ICON["phone"], PHONE)
    return page("faq", "FAQ | Water Filtration, Softening & RO Questions | MSP Pure Water", "Answers to the questions Twin Cities homeowners ask about water softening, filtration, reverse osmosis, well water, maintenance, warranty and scheduling.", body, schema=[schema])

def schedule_page():
    steps = [("01", "Call or text us", "%s, any time. We answer within 24 hours and set a time that works for you. No deposit." % PHONE), ("02", "We call you", "At the time we set, on the number you give us. You get a confirmation and a reminder before the call."), ("03", "The phone consultation", "We go over your water and your home, recommend the right system at its published price, and answer every question. Prefer to meet in person? In-home presentations are available on request."), ("04", "Installation day", "We set the date on the call. Most systems are installed in a single visit, then walked through with you.")]
    body = phero("Schedule", "Call or Text Us to Schedule.", "Call or text %s and we'll set a time for your free phone consultation. Everything before installation happens over the phone: your water, the right system, the price, and your install date." % PHONE, crumbs="Schedule",
                 extra='<div class="hero-promo"><b>Free</b><span class="long">Phone consultation &middot; in-home presentations on request</span><span class="short-only">Phone consultation</span></div>')
    body += ('<section class="section"><div class="container"><div class="grid sched-grid"><div><div class="config-summary" data-config-summary><b>You\'re scheduling</b><div class="cs-line"></div><button type="button" class="link" data-clear-config style="font-size:.8rem;background:none;border:0;border-bottom:1px solid currentColor;padding:0;cursor:pointer;font:inherit;font-size:.8rem;color:var(--gold-600)">Not this system? Clear it</button></div>%s<div data-lead-summary class="summary-box" hidden></div></div>'
             '<aside><p class="kicker">What happens</p><div class="process" style="grid-template-columns:1fr;gap:1.25rem">%s</div><div class="note" style="margin-top:1.5rem">Prefer to talk? Call or text <a href="tel:%s"><b>%s</b></a>. Open 24 hours.</div></aside></div></div></section>') % (
        ghl_calendar(), "".join('<div><div class="n" style="font-size:2rem">%s</div><h3 style="font-size:1.2rem">%s</h3><p>%s</p></div>' % (n, t, p) for n, t, p in steps), TEL, PHONE)
    body += '<div data-booked-inline hidden class="container"><div class="confirm section-tight"><div class="check">%s</div><h2>You\'re scheduled.</h2><p class="lead">Check your email or phone for the confirmation. We\'ll call you at your chosen time.</p></div></div>' % ICON["check"]
    body += faq_block([q for q in FAQ if any(k in q["q"].lower() for k in ["schedule", "long does", "tested", "cost"])][:4]) + final_cta()
    return page("schedule", "Schedule a Free Phone Consultation | MSP Pure Water", "Call or text (952) 952-6206 to schedule your free MSP Pure Water phone consultation. In-home presentations on request. Twin Cities and Greater Minnesota.", body)

def fms_page():
    body = phero("Find my system", "Tell us about your water. We'll match the system.", "Five quick steps. Your answers go straight to our team, then we call you to set a time.", crumbs="Find My System")
    body += '<section class="section-tight"><div class="container"><div class="dev-banner"></div><div data-fms aria-live="polite"></div><p class="center muted" style="margin-top:1.5rem;font-size:.9rem">Rather talk? Call or text <a href="tel:%s"><b>%s</b></a>.</p></div></section>' % (TEL, PHONE)
    body += process()
    return page("find-my-system", "Find My System | Water Treatment Quiz | MSP Pure Water", "Answer five quick questions about your water and MSP Pure Water will recommend the right whole-home, well or reverse osmosis system.", body)

def thank_you_page():
    body = ('<section class="phero"><div class="container confirm"><div class="check">%s</div><h1>We received your information.</h1><p class="lead">Thanks, <span data-lead-name>there</span>. Our team has your details. Call or text now to set your time and skip the wait.</p></div></section>'
            '<section class="section"><div class="container"><div class="center"><p class="kicker">Next step</p><h2>Next step: set a time for your call</h2></div><div data-lead-summary class="summary-box" style="max-width:720px;margin:1rem auto 1.5rem" hidden></div>%s'
            '<p class="center muted" style="margin-top:1.5rem">Or call or text <a href="tel:%s"><b>%s</b></a>. Open 24 hours.</p></div></section>') % (ICON["check"], ghl_calendar(), TEL, PHONE)
    return page("thank-you", "We Received Your Information | MSP Pure Water", "Your Find My System request has been received. We'll call you to set a time.", body, noindex=True)

def booked_page():
    body = ('<section class="phero"><div class="container confirm" data-booked><div class="check">%s</div><h1 data-booked-name>You\'re scheduled.</h1><p class="lead">Your phone consultation is on the calendar. We\'ll call you at that time. A confirmation is on its way to your phone and email.</p>'
            '<dl><div><dt>Date</dt><dd data-booked-date>See your confirmation</dd></div><div><dt>Time</dt><dd data-booked-time>See your confirmation</dd></div><div><dt>Questions</dt><dd><a href="tel:%s" style="text-decoration:none">%s</a></dd></div></dl></div></section>'
            '<section class="section"><div class="container confirm"><h2>What happens next</h2><ol class="steps-list"><li>You\'ll get a reminder before the call. Need to change it? Use the link in your confirmation or call us.</li><li>On the call we go over your water, recommend the right system at its published price, and answer your questions.</li><li>If you decide to go ahead, we set the installation date right then. Most installs happen in a single visit.</li></ol>'
            '<div style="display:flex;gap:.75rem;justify-content:center;flex-wrap:wrap;margin-top:1.5rem"><a class="btn btn-navy" href="/pricing/">Review pricing</a><a class="btn btn-outline on-light" href="/compare-systems/">Compare systems</a></div></div></section>') % (ICON["check"], TEL, PHONE)
    return page("booked", "You're Scheduled | MSP Pure Water", "Your MSP Pure Water consultation is booked.", body, noindex=True)

def bpg_page():
    body = phero("Best Price Guarantee", "Comparable system. Lower installed quote. We'll beat it.", SITE["best_price_guarantee"], crumbs="Best Price Guarantee")
    body += ('<section class="section"><div class="container two-col"><div><p class="kicker">How it works</p><h2>Three steps, no haggling.</h2><ol class="steps-list" style="margin:0"><li><b>Get your quote.</b> Any written quote from another company for comparable equipment and installation.</li><li><b>Send it to us.</b> Use the form below or text a photo of it to %s.</li><li><b>We beat it.</b> If it\'s comparable, we beat the price and move you to priority booking.</li></ol></div>'
             '<div class="founder"><p class="kicker">What counts as comparable</p><p>Same water source (city or well), similar softening capacity and flow rating, similar treatment stages, professional installation included. We\'ll tell you plainly if a quote isn\'t comparable and why.</p></div></div></section>') % PHONE
    body += '<section class="section cream" id="claim"><div class="container"><div class="center"><p class="kicker">Claim your best price</p><h2>Start with your water and we\'ll take it from there.</h2></div><div class="dev-banner"></div><div data-fms data-start="0" style="margin-top:2rem"></div><script>try{sessionStorage.setItem("msp_intake",JSON.stringify(Object.assign(JSON.parse(sessionStorage.getItem("msp_intake")||"{}"),{inquiry_type:"Best Price Guarantee Inquiry"})))}catch(e){}</script></div></section>'
    body += final_cta()
    return page("best-price-guarantee", "Best Price Guarantee | MSP Pure Water", "Find a lower quote on a comparable water treatment system and installation and MSP Pure Water will beat it, with priority booking.", body)

def contact_page():
    body = phero("Contact", "Call, text, email or send a note.", "Tell us what's going on with your water and we'll get back to you within 24 hours. Prefer to talk now? Call or text any time.", crumbs="Contact",
                 extra='<div class="hero-promo"><b>24 h</b> Reply within 24 hours</div>')
    body += ('<section class="section-tight" style="padding-top:clamp(20px,3vw,36px)"><div class="container"><div class="contact-grid">'
             '<div><div class="dev-banner"></div><div class="form-card"><div class="ghl-wrap ghl-contact" data-ghl-form="contact" data-phone="%s" data-tel="%s" aria-label="Contact form"></div></div>'
             '<p class="consent" style="margin-top:.9rem">By submitting, you agree MSP Pure Water may call, text or email you about your request. Message and data rates may apply; reply STOP to opt out. <a href="/privacy/">Privacy Policy</a>.</p></div>'
             '<aside class="contact-side">'
             '<div class="review"><p class="kicker">Call or text</p><a class="fphone" style="font-family:var(--font-display);font-size:1.9rem;text-decoration:none;color:var(--navy-900)" href="tel:%s">%s</a><p class="muted" style="margin:0">Open 24 hours, every day.</p></div>'
             '<div class="review"><p class="kicker">Email</p><a class="link" href="mailto:%s">%s</a><p class="muted" style="margin:.5rem 0 0">We reply within 24 hours.</p></div>'
             '<div class="review"><p class="kicker">Schedule</p><p class="muted" style="margin:0 0 .75rem">Call or text and we set a time for your phone consultation. In-home presentations on request.</p><a class="btn btn-gold btn-block" href="/schedule/">Schedule Now</a></div>'
             '<div class="review"><p class="kicker">Service area</p><p class="muted" style="margin:0">Minneapolis, St. Paul, the Twin Cities metro and Greater Minnesota. <a class="link" href="/service-areas/">See every city</a></p></div>'
             '</aside></div></div></section>') % (PHONE, TEL, TEL, PHONE, SITE["email"], SITE["email"])
    body += faq_block(FAQ[:4]) + final_cta()
    return page("contact", "Contact MSP Pure Water | (952) 952-6206", "Contact MSP Pure Water: call or text (952) 952-6206, email, or send a message. Whole-home water filtration, softening and reverse osmosis for the Twin Cities.", body)

def message_received_page():
    body = ('<section class="section"><div class="container confirm"><div class="check">%s</div><p class="kicker">Message received</p><h1>Thank You.</h1>'
            '<p class="lead">We got your message and will reach out within the next 24 hours. Prefer to talk sooner? Call or text any time to set a time now.</p>'
            '<p><a class="phone" style="font-family:var(--font-display);font-size:2rem;text-decoration:none;color:var(--navy-900);font-weight:600" href="tel:%s">%s</a></p>'
            '<div style="display:flex;gap:.75rem;justify-content:center;flex-wrap:wrap;margin-top:1.25rem"><a class="btn btn-gold btn-lg" href="/schedule/">Schedule a Phone Consultation</a><a class="btn btn-outline on-light btn-lg" href="/">Back to Home</a></div>'
            '<script>try{window.dataLayer=window.dataLayer||[];window.dataLayer.push({event:"contact_form_submitted",form:"contact",via:"redirect"});}catch(e){}</script></div></section>') % (ICON["check"], TEL, PHONE)
    body += process()
    return page("message-received", "Thank You | MSP Pure Water", "We received your message and will reach out within 24 hours.", body, noindex=True)

def legal_page(slug, title, key, fallback):
    txt = LEGAL.get(key, "")
    paras = []
    if txt:
        for line in txt.split("\n"):
            line = line.strip()
            if not line or line.lower().startswith("privacy policy") and slug == "privacy" and not paras: continue
            if line.startswith("[H"): paras.append("<h2>%s</h2>" % e(line.split("] ", 1)[1]))
            elif line.startswith("- "): paras.append("<li>%s</li>" % e(line[2:]))
            else: paras.append("<p>%s</p>" % e(line))
    body = phero("Legal", title, "", crumbs=title) + '<section class="section"><div class="container prose">%s</div></section>' % ("".join(paras) if paras else fallback)
    return page(slug, "%s | MSP Pure Water" % title, "%s for msppurewaterco.com." % title, body)

def accessibility_page():
    body = phero("Accessibility", "Accessibility statement", "MSP Pure Water is committed to a website every homeowner can use.", crumbs="Accessibility")
    body += ('<section class="section"><div class="container prose"><p>We built this site to the WCAG 2.1 AA guidelines: semantic headings, keyboard-navigable menus and forms, visible focus states, descriptive alt text, strong color contrast and respect for your reduced-motion preference (the hero video does not autoplay when reduced motion is on).</p>'
             '<p>The contact form is provided by our CRM partner inside a labeled, keyboard-reachable frame. If any part of the site is difficult to use, call or text <a href="tel:%s">%s</a> or email <a href="mailto:%s">%s</a> and we will help you directly and fix the issue.</p></div></section>') % (TEL, PHONE, SITE["email"], SITE["email"])
    return page("accessibility", "Accessibility | MSP Pure Water", "MSP Pure Water accessibility statement and how to get help using this website.", body)

def notfound_page():
    body = '<section class="section notfound"><div class="container"><p class="kicker">404</p><h1>That page isn\'t here.</h1><p class="lead">Try one of these instead.</p><div style="display:flex;gap:.75rem;justify-content:center;flex-wrap:wrap;margin-top:1rem"><a class="btn btn-gold" href="/find-my-system/">Find My System</a><a class="btn btn-navy" href="/pricing/">Pricing</a><a class="btn btn-outline on-light" href="/schedule/">Schedule Now</a></div></div></section>'
    return page("404", "Page Not Found | MSP Pure Water", "Page not found.", body, noindex=True)

# ---------------------------------------------------------------- build
def llms_txt(full):
    L = ["# MSP Pure Water", "", "> %s Serving Minneapolis, St. Paul, the Twin Cities metro and Greater Minnesota. Phone %s (call or text), open 24 hours." % (SITE["description"], PHONE), "",
         "MSP Pure Water publishes every price, recommends equipment for the actual water problem, and handles consultations by phone (in-home presentations on request). Founder: %s." % SITE["founder"], "",
         "## Key facts", "", "- Business: MSP Pure Water (service-area business, Minnesota)", "- Website: %s/" % BASE, "- Phone: %s" % PHONE, "- Email: %s" % SITE["email"], "- Hours: open 24 hours, every day",
         "- Service area: %d Twin Cities communities plus Greater Minnesota" % len(CITIES), "- Included with every whole-home system: reverse osmosis drinking-water system, professional installation, lifetime tank and valve warranty, 10-year media warranty, 1-year labor warranty",
         "- Best Price Guarantee: a lower comparable installed quote will be beaten", "- Google rating: %s" % SITE["rating_line"], "", "## Systems and installed prices (as of %s)" % BUILD_MONTH, ""]
    for c in SYS["categories"]:
        L.append("### " + c["label"])
        for s in BY_CAT[c["id"]]:
            L.append("- [%s](%s%s): %s%s installed. %s" % (s["name"], BASE, sys_href(s), s.get("price_prefix", ""), money(s["price"]), s.get("what_it_does") or s["for"]))
            if full and s.get("specs"): L.append("  - Specs: " + "; ".join("%s %s" % (k, v) for k, v in s["specs"]))
        L.append("")
    L += ["## Main pages", "", "- [Pricing](%s/pricing/): every system price" % BASE, "- [City water systems](%s/city-water-filtration/)" % BASE, "- [Well water systems](%s/well-water-filtration/)" % BASE,
          "- [Reverse osmosis](%s/reverse-osmosis/)" % BASE, "- [Compare systems](%s/compare-systems/)" % BASE, "- [Water problems](%s/water-problems/): hard water, chlorine, iron, sulfur, manganese" % BASE,
          "- [Service areas](%s/service-areas/)" % BASE, "- [About](%s/about/)" % BASE, "- [FAQ](%s/faq/)" % BASE, "- [Schedule](%s/schedule/): call or text to schedule a free phone consultation" % BASE, ""]
    if full:
        L += ["## Water problems and how they are treated", ""]
        for p in PROBLEMS: L += ["### " + p["label"], "Cause: " + p["cause"], "Treatment: " + p["approach"], ""]
        L += ["## Frequently asked questions", ""]
        for q in FAQ: L += ["### " + q["q"], q["a"], ""]
        L += ["## Communities served", "", ", ".join(c["city"] for c in CITIES) + ", and Greater Minnesota.", ""]
    else:
        L += ["## Optional", "", "- [Full detail for language models](%s/llms-full.txt)" % BASE, ""]
    return "\n".join(L)

def write(path, content):
    # Prince 2026-11-25: you cannot schedule online. EVERY schedule button/link (any label) is a call link:
    # phones get the native call sheet from tel:, desktops get the call popup (ui.js, [data-call-pop]).
    if path.endswith(".html"):
        content = re.sub(r'(<a\b[^>]*?)href="[^"]*/schedule/(?:\?system=([^"]*))?"',
                         lambda m: '%shref="tel:%s" data-call-pop="%s"%s' % (m.group(1), TEL, PHONE, ' data-system="%s"' % m.group(2) if m.group(2) else ""), content)
    full = os.path.join(DIST, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f: f.write(content)

def main():
    if os.path.exists(DIST): shutil.rmtree(DIST)
    os.makedirs(DIST)
    shutil.copytree(os.path.join(SRC, "img"), os.path.join(DIST, "assets/img"))
    shutil.copytree(os.path.join(SRC, "css"), os.path.join(DIST, "assets/css"))
    shutil.copytree(os.path.join(SRC, "js"), os.path.join(DIST, "assets/js"))
    shutil.copy(os.path.join(SRC, "config/ghl.config.js"), os.path.join(DIST, "assets/js/ghl.config.js"))
    if BASEPATH:  # scripts navigate/link with root-relative paths; rewrite them for subpath hosting
        for jsn in os.listdir(os.path.join(DIST, "assets/js")):
            jp = os.path.join(DIST, "assets/js", jsn); js = open(jp, encoding="utf-8").read()
            js = re.sub(r'(["\'])/(thank-you|schedule|privacy|find-my-system|assets)/', lambda m: m.group(1) + BASEPATH + "/" + m.group(2) + "/", js)
            js = js.replace('href=\\"/schedule/\\"', 'href=\\"' + BASEPATH + '/schedule/\\"').replace('href="/schedule/"', 'href="' + BASEPATH + '/schedule/"').replace('href=\\"/privacy/\\"', 'href=\\"' + BASEPATH + '/privacy/\\"')
            open(jp, "w", encoding="utf-8").write(js)
    if os.path.isdir(os.path.join(SRC, "video")): shutil.copytree(os.path.join(SRC, "video"), os.path.join(DIST, "assets/video"))
    pages = {"": home(), "city-water-filtration": city_page(), "well-water-filtration": well_page(), "reverse-osmosis": ro_page(), "compare-systems": compare_page(), "pricing": pricing_page(),
             "water-problems": problems_hub(), "service-areas": areas_hub(), "about": about_page(), "faq": faq_page(), "schedule": schedule_page(), "find-my-system": fms_page(),
             "thank-you": thank_you_page(), "booked": booked_page(), "best-price-guarantee": bpg_page(), "contact": contact_page(),
             "privacy": legal_page("privacy", "Privacy Policy", "privacy", "<p>Privacy policy content pending.</p>"), "terms": legal_page("terms", "Terms of Service", "terms", "<p>Terms content pending.</p>"),
             "accessibility": accessibility_page()}
    for p in PROBLEMS:
        if p.get("page"): pages["water-problems/" + p["id"]] = problem_page(p)
    for c in CITIES: pages["service-areas/" + c["slug"]] = city_page_for(c)
    for s in SYS["systems"]: pages["systems/" + s["id"]] = product_page(s)
    pages["message-received"] = message_received_page()
    noindex = {"thank-you", "booked"}
    for slug, html_ in pages.items():
        write(("index.html" if slug == "" else slug + "/index.html"), html_)
    write("404.html", notfound_page())
    today = datetime.date.today().isoformat()
    urls = "".join("<url><loc>%s/%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>" % (BASE, (slug + "/") if slug else "", today, "weekly" if slug in ("", "pricing") else "monthly", "1.0" if slug == "" else "0.8" if "/" not in slug else "0.6") for slug in pages if slug not in noindex)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % urls)
    AI_AGENTS = ["Googlebot", "Google-Extended", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "GPTBot", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User",
                 "Applebot", "Applebot-Extended", "Amazonbot", "DuckAssistBot", "meta-externalagent", "CCBot"]
    rules = "Allow: /\nDisallow: /thank-you/\nDisallow: /booked/\nDisallow: /message-received/\n"
    write("robots.txt", ("User-agent: *\nDisallow: /\n" if OPT.staging else
        "# MSP Pure Water welcomes search and AI answer engines.\n" + "".join("User-agent: %s\n%s\n" % (a, rules) for a in AI_AGENTS) + "User-agent: *\n" + rules + "\nSitemap: %s/sitemap.xml\n" % BASE))
    if not OPT.staging:
        write("llms.txt", llms_txt(False)); write("llms-full.txt", llms_txt(True))
        if SITE.get("indexnow_key"): write(SITE["indexnow_key"] + ".txt", SITE["indexnow_key"])
        if SITE.get("google_verification_file"): write(SITE["google_verification_file"], "google-site-verification: " + SITE["google_verification_file"])
        if SITE.get("bing_verification"): write("BingSiteAuth.xml", '<?xml version="1.0"?><users><user>%s</user></users>' % SITE["bing_verification"])
    # Redirects for legacy Amboras routes (Netlify/Cloudflare _redirects syntax; mirror in host config if different)
    write("_redirects", "\n".join([
        "/iron-sulfur-removal  /well-water-filtration/  301", "/iron-sulfur-removal/  /well-water-filtration/  301",
        "/uv-water-purification  /well-water-filtration/#uv-purifier  301", "/uv-water-purification/  /well-water-filtration/#uv-purifier  301",
        "/products  /pricing/  301", "/products/  /pricing/  301",
        "/products/complete-home-softener-filtration-system  /systems/whole-home-softener/  301",
        "/products/dual-tank-system-for-well-water  /systems/dual-tank-well/  301",
        "/products/reverse-osmosis-system  /systems/ro-tankless/  301",
        "/systems/pfas-three-tank  /city-water-filtration/  301", "/systems/pfas-three-tank/  /city-water-filtration/  301",
        "/water-problems/pfas  /water-problems/  301", "/water-problems/pfas/  /water-problems/  301",
        "/home  /  301", "/services  /pricing/  301", "/privacy-policy  /privacy/  301", "/tos  /terms/  301",
        "/*  /404.html  404"]) + "\n")
    if OPT.production:
        write("CNAME", "msppurewaterco.com\n")
        write(".nojekyll", "")
        # GitHub Pages cannot process _redirects: emit HTML redirect pages for each legacy URL
        for line in open(os.path.join(DIST, "_redirects"), encoding="utf-8").read().splitlines():
            parts = line.split()
            if len(parts) < 3 or parts[2] != "301" or parts[0].endswith("*"): continue
            src, dst = parts[0].strip("/"), parts[1]
            target = BASE + dst
            html_ = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Redirecting…</title><meta name="robots" content="noindex"><link rel="canonical" href="%s">'
                     '<meta http-equiv="refresh" content="0; url=%s"><script>location.replace(%s)</script></head><body><p>This page has moved to <a href="%s">%s</a>.</p></body></html>') % (target, target, json.dumps(target), target, target)
            write(src + "/index.html", html_)
    write("_headers", "/*\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: SAMEORIGIN\n  Referrer-Policy: strict-origin-when-cross-origin\n/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n")
    print("Built %d pages -> %s" % (len(pages) + 1, DIST))

if __name__ == "__main__": main()
