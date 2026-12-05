"""Static site generator for hibachiat-house.com. Run: python3 tools/build.py  (writes HTML into repo root)

Everything marked TODO is a placeholder until the client confirms it. Change it here once and rebuild.
"""
import json, os, html
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
BASE = 'https://hibachiat-house.com'
BRAND = 'Hibachi at House'                       # TODO confirm exact brand name
TEL = ''                                         # TODO e.g. '+14045550123'  (empty = placeholder mode)
TEL_DISPLAY = '(XXX) XXX-XXXX'                   # TODO e.g. '(404) 555-0123'
EMAIL = 'info@hibachiat-house.com'               # TODO confirm mailbox exists
FORM_ENDPOINT = ''                               # TODO Formspree / Worker URL; empty = form opens a pre-filled email
STATE = 'Georgia'
CSSV = 2                                         # bump after CSS/JS edits (assets are cached as immutable)
e = html.escape
TEL_HREF = 'tel:' + TEL if TEL else '/book/'
SMS_HREF = 'sms:' + TEL if TEL else '/book/'

CITIES = {
 'Metro Atlanta': ['Atlanta', 'Buckhead', 'Sandy Springs', 'Dunwoody', 'Brookhaven', 'Decatur', 'Smyrna', 'Marietta', 'Kennesaw', 'Roswell', 'Alpharetta', 'Johns Creek', 'Milton', 'Duluth', 'Lawrenceville', 'Suwanee', 'Peachtree City', 'Stockbridge', 'McDonough', 'Douglasville'],
 'North Georgia': ['Cumming', 'Gainesville', 'Canton', 'Woodstock', 'Cartersville', 'Dahlonega', 'Lake Lanier'],
 'Central & East Georgia': ['Athens', 'Macon', 'Warner Robins', 'Augusta', 'Lake Oconee'],
 'Coastal & South Georgia': ['Savannah', 'Brunswick', 'St. Simons Island', 'Columbus', 'Valdosta'],
}  # TODO client to confirm which areas they actually travel to

def btn(label='Get a Free Quote', href='/book/', cta='quote', cls='lg', arrow=True):
    arr = ' →' if arrow else ''
    return f'<a class="btn {cls}" href="{href}" data-cta="{cta}">{label}{arr}</a>'
def call(label=None, cls='ghost lg', cta='call'):
    lab = label or ('Call ' + TEL_DISPLAY if TEL else 'Call or Text Us')
    return f'<a class="btn {cls}" href="{TEL_HREF}" data-cta="{cta}">{lab}</a>'

def photo(name, alt, cls='', eager=False, sizes='(max-width: 860px) 100vw, 560px'):
    """Responsive <img> from assets/img/<name>-1400.webp and -800.webp (made by tools/optimize_images.py)."""
    w, h = Image.open(os.path.join(ROOT, 'assets/img', name + '-1400.webp')).size
    load = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ''
    src = f'/assets/img/{name}-1400.webp'
    srcset = f'/assets/img/{name}-800.webp 800w, {src} 1400w'
    return f'<img src="{src}" srcset="{srcset}" sizes="{sizes}" alt="{e(alt)}" width="{w}" height="{h}"{load}{c}>'

PHOTOS = {
 'backyard-night-party': 'Backyard hibachi dinner at night: U-shaped tables under string lights facing the hibachi grill and sauce bottles',
 'tent-party-setup': 'Daytime hibachi party: tables set in a U-shape under a white tent with the flat-top hibachi grill and propane tank beside them',
}

FAQ = [
 ('How does hibachi at home work?', f'A private hibachi chef comes to your home or venue anywhere we serve in {STATE}, sets up a propane teppanyaki grill outdoors, and cooks fried rice, vegetables and your chosen proteins right in front of your guests, with the tricks and showmanship you know from a hibachi restaurant. When the party is over, the chef packs up the grill.'),
 ('Which areas in Georgia do you serve?', 'We serve Metro Atlanta and many cities across Georgia, including Marietta, Alpharetta, Roswell, Lawrenceville, Athens, Macon, Augusta, Savannah and Columbus. Send us your address in the quote form and we will confirm availability and any travel fee.'),
 ('How much does a hibachi party cost?', 'Pricing depends on your guest count, protein choices, date and location. Request a free quote and we will reply with an exact price for your party, with no obligation.'),
 ('What do I need to provide?', 'Usually just tables, chairs, plates, utensils and drinks for your guests, plus a flat outdoor space for the grill. We bring the chef, the grill, the food and the sauces. We will confirm the details with you when you book.'),
 ('Can the chef cook indoors?', 'For safety, the grill is set up outdoors or in a covered open-air area such as a patio, deck, porch or garage with the door open.'),
 ('How far in advance should I book?', 'Weekends and holidays fill up first, so we recommend booking two to four weeks ahead. Last-minute requests are welcome too, just ask and we will check the schedule.'),
 ('Can you handle allergies or dietary needs?', 'Tell us about allergies, vegetarian guests or other needs in the quote form. We will let you know what we can accommodate before you book.'),
 ('What if it rains?', 'The chef can cook under a covered outdoor space. If there is none, contact us and we will work with you on options.'),
]  # TODO client to confirm what they provide, indoor/rain policy, deposit and cancellation policy
def faq_html(items=FAQ):
    return ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in items)
def faq_schema(items=FAQ):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}

NAV = [('/menu/', 'Menu'), ('/how-it-works/', 'How It Works'), ('/service-areas/', 'Service Areas'), ('/faq/', 'FAQ')]

BUSINESS = {
 '@context': 'https://schema.org', '@type': ['FoodService', 'LocalBusiness'], '@id': BASE + '/#business',
 'name': BRAND, 'url': BASE + '/', 'email': EMAIL, 'image': [BASE + '/assets/img/og.jpg', BASE + '/assets/img/backyard-night-party-1400.webp', BASE + '/assets/img/tent-party-setup-1400.webp'],
 'description': f'Private hibachi chef catering at home in {STATE}. A hibachi chef cooks live on a teppanyaki grill at your backyard party, birthday or event across Metro Atlanta and Georgia.',
 'areaServed': [{'@type': 'State', 'name': STATE}] + [{'@type': 'City', 'name': c + ', GA'} for c in CITIES['Metro Atlanta'][:8]],
 'address': {'@type': 'PostalAddress', 'addressRegion': 'GA', 'addressCountry': 'US'},
 'makesOffer': [{'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': n}} for n in ['Hibachi at home party', 'Private hibachi chef catering', 'Birthday hibachi party', 'Corporate hibachi catering']],
}
if TEL:
    BUSINESS['telephone'] = TEL

def layout(path, title, desc, body, extra_schema=(), current=None, noindex=False):
    url = BASE + path
    cur_attr = ' aria-current="page"'
    nav = ''.join(f'<a href="{h}"{cur_attr if h == current else ""}>{l}</a>' for h, l in NAV)
    crumbs = []
    if path not in ('/', '/404.html'):
        crumbs = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': title.split(' | ')[0], 'item': url}]}]
    schemas = [BUSINESS] + list(extra_schema) + crumbs
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">'
    tel_line = f'<a href="{TEL_HREF}" data-cta="footer-call">{TEL_DISPLAY}</a><br>'
    foot_links = ''.join(f'<li><a href="{h}">{l}</a></li>' for h, l in NAV)
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{robots}
<meta property="og:type" content="website"><meta property="og:site_name" content="{BRAND}"><meta property="og:locale" content="en_US">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/assets/img/og.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#15110e">
<link rel="icon" type="image/png" href="/assets/img/favicon-192.png"><link rel="apple-touch-icon" href="/assets/img/favicon-192.png">
<link rel="stylesheet" href="/assets/css/style.css?v={CSSV}">
{ld}
</head><body>
<a class="skip" href="#main">Skip to content</a>
<div class="topbar">Private hibachi chef parties across {STATE} · <a href="/book/" data-cta="topbar-quote">Get your free quote</a></div>
<header class="site"><div class="wrap nav">
<a class="brand" href="/">Hibachi <span>at House</span></a>
<button class="menu-toggle" aria-label="Menu" aria-expanded="false" aria-controls="menu">☰</button>
<nav class="menu" id="menu" aria-label="Main">{nav}<a class="btn sm" href="/book/" data-cta="menu-quote">Get a Quote</a></nav>
</div></header>
<main id="main">{body}</main>
<footer class="site"><div class="wrap"><div class="fgrid">
<div><h4>{BRAND}</h4><p>Private hibachi chef catering at home. We bring the grill, the chef and the show to backyard parties across Metro Atlanta and {STATE}.</p>
<p><a href="/book/" data-cta="footer-quote">Request a free quote →</a></p></div>
<div><h4>Contact</h4><p>{tel_line}<a href="mailto:{EMAIL}">{EMAIL}</a></p><p>Serving {STATE} only<br><a href="/service-areas/">See service areas</a></p></div>
<div><h4>Explore</h4><ul>{foot_links}<li><a href="/book/">Book / Get a Quote</a></li></ul></div>
</div><div class="copy">© 2026 {BRAND}. All rights reserved. · Web Design and Marketing by <a href="https://zoompoint.net" rel="noopener">ZOOMPOINT</a></div></div></footer>
<div class="mbar"><a class="call" href="{TEL_HREF}" data-cta="mbar-call">Call</a><a class="book" href="/book/" data-cta="mbar-quote">Get a Quote</a><a class="text" href="{SMS_HREF}" data-cta="mbar-text">Text</a></div>
<script src="/assets/js/main.js?v={CSSV}" defer></script>
</body></html>'''

def page_head(h1, lead, crumb):
    return f'<section class="page-head"><div class="wrap"><div class="crumbs"><a href="/">Home</a> / {e(crumb)}</div><h1>{h1}</h1><p>{lead}</p></div></section>'

def final_cta(h='Bring the hibachi restaurant to your backyard', p=f'Tell us your date, city and guest count. We will reply with a free, no-obligation quote.'):
    return f'<section class="final"><div class="wrap"><h2>{h}</h2><p>{p}</p><div class="cta-row" style="justify-content:center">{btn("Get My Free Quote", cta="final-quote")}{call()}</div></div></section>'

pages = {}

# ---------- HOME ----------
occasions = [('🎂', 'Birthdays', 'Kids and adults love the onion volcano, flying shrimp and fire show.'),
             ('💍', 'Engagements & Anniversaries', 'A memorable, sit-down dinner without anyone stuck in the kitchen.'),
             ('🎓', 'Graduations & Reunions', 'Feed the whole family hot, fresh food cooked to order.'),
             ('🏢', 'Corporate & Team Events', 'A fun, interactive dinner for clients, teams and office parties.')]
occ_html = ''.join(f'<div class="card"><div class="icon" aria-hidden="true">{i}</div><h3>{t}</h3><p>{d}</p></div>' for i, t, d in occasions)
metro = ', '.join(CITIES['Metro Atlanta'][:10])
home_body = f'''
<section class="hero"><div class="wrap"><div>
<div class="eyebrow">Hibachi at home · {STATE}</div>
<h1>A Private Hibachi Chef, <em>Live at Your House</em></h1>
<p class="lead">We bring the teppanyaki grill, the chef and the show to your backyard, patio or event across Metro Atlanta and {STATE}. You enjoy the party; we cook, entertain and clean up the grill.</p>
<div class="cta-row">{btn()}{call()}</div>
<ul class="chips"><li>Fresh fried rice &amp; vegetables</li><li>Chicken · steak · shrimp &amp; more</li><li>Fire show &amp; tricks</li></ul>
<p class="microcopy" style="margin-top:14px">Free quote · No obligation · Serving {STATE} only</p>
</div>{photo('backyard-night-party', PHOTOS['backyard-night-party'], 'hero-art', eager=True)}</div></section>

<section class="alt"><div class="wrap"><div class="grid g4 center">
<div class="stat"><strong>We bring the grill</strong><span class="microcopy">Propane teppanyaki setup</span></div>
<div class="stat"><strong>Cooked in front of you</strong><span class="microcopy">Hot, fresh, made to order</span></div>
<div class="stat"><strong>Dinner + entertainment</strong><span class="microcopy">The hibachi show at home</span></div>
<div class="stat"><strong>Statewide in Georgia</strong><span class="microcopy">Atlanta to Savannah</span></div>
</div></div></section>

<section><div class="wrap"><div class="center"><h2>Perfect for every celebration</h2><p class="sub">Skip the restaurant wait and the long table split across the room. Everyone sits together at home while the chef cooks for your group.</p></div>
<div class="grid g4">{occ_html}</div>
<p class="center" style="margin-top:28px">{btn('Plan My Party', cta='occasions-quote')}</p></div></section>

<section class="alt"><div class="wrap"><div class="center"><h2>Real hibachi parties at home</h2><p class="sub">This is what a hibachi night looks like: tables around the grill, everyone together, and the chef cooking in the middle of the party.</p></div>
<div class="grid g2">
<figure class="photo">{photo('backyard-night-party', PHOTOS['backyard-night-party'], sizes='(max-width: 860px) 100vw, 550px')}<figcaption>An evening backyard party under string lights</figcaption></figure>
<figure class="photo">{photo('tent-party-setup', PHOTOS['tent-party-setup'], sizes='(max-width: 860px) 100vw, 550px')}<figcaption>A daytime party under a tent, grill set up beside the tables</figcaption></figure>
</div><p class="center" style="margin-top:28px">{btn('Book a Party Like This', cta='gallery-quote')}</p></div></section>

<section class="tint"><div class="wrap"><div class="center"><h2>Book in 3 easy steps</h2></div>
<div class="grid g3 steps" style="margin-top:22px">
<div class="step"><h3>Request a quote</h3><p>Send your date, city, guest count and protein preferences. It takes about one minute.</p></div>
<div class="step"><h3>Confirm your party</h3><p>We reply with your price and details. Confirm, and your chef is on the calendar.</p></div>
<div class="step"><h3>Enjoy the show</h3><p>Set out tables, chairs and plates. Your chef arrives, sets up and cooks a hibachi dinner for everyone.</p></div>
</div><p class="center" style="margin-top:28px">{btn('Start My Quote', cta='steps-quote')}</p></div></section>

<section class="alt"><div class="wrap"><div class="grid g2" style="align-items:center">
<div><h2>What’s on the grill</h2><p>Every guest gets a classic hibachi dinner cooked fresh on the teppan grill. Choose your proteins when you request a quote.</p>
<ul class="checks"><li>Hibachi fried rice and grilled vegetables</li><li>Proteins such as chicken, steak, shrimp and salmon</li><li>Premium upgrades such as filet mignon, scallops and lobster tail</li><li>Signature yum yum sauce and ginger sauce</li></ul>
<p style="margin-top:20px"><a class="btn ghost" href="/menu/" data-cta="home-menu">See the Menu</a></p></div>
<div class="notice"><h3>Pricing, made simple</h3><p style="margin:0">Your price depends on guest count, protein choices, date and location. Request a free quote and we will send an exact price for your party, with no obligation.</p><p style="margin:14px 0 0">{btn('Get Pricing', cta='pricing-quote', cls='sm')}</p></div>
</div></div></section>

<section><div class="wrap"><div class="grid g2" style="align-items:center">
<div><h2>Serving Metro Atlanta and all of {STATE}</h2><p>We travel to homes, rentals and venues across {STATE}, including {e(metro)}, plus Athens, Macon, Augusta, Savannah and Columbus.</p>
<p><a href="/service-areas/">See all Georgia service areas →</a></p></div>
<div class="notice"><h3>Not sure if we cover your city?</h3><p style="margin:0">Add your address to the quote form and we will confirm availability within {STATE}.</p></div>
</div></div></section>

<section class="tint"><div class="wrap" style="max-width:820px"><div class="center"><h2>Frequently asked questions</h2></div>{faq_html(FAQ[:5])}
<p class="center" style="margin-top:20px"><a href="/faq/">More questions and answers →</a></p></div></section>
{final_cta()}'''
pages['/'] = (f'Hibachi at Home in Georgia | Private Hibachi Chef Atlanta | {BRAND}', f'Private hibachi chef parties at your home in Atlanta and across Georgia. We bring the grill, the chef and the show. Get a free quote in one minute.', home_body, [faq_schema(FAQ[:5])], '/')

# ---------- MENU ----------
menu_body = f'''{page_head('Hibachi at Home Menu', 'A classic hibachi dinner for every guest, cooked fresh on the grill in front of you.', 'Menu')}
<section><div class="wrap" style="max-width:900px">
<h2>Included with every guest</h2>
<ul class="checks"><li>Hibachi fried rice</li><li>Grilled hibachi vegetables</li><li>Signature yum yum sauce and ginger sauce</li></ul>
<h2 style="margin-top:40px">Choose your proteins</h2>
<ul class="menu-list"><li><strong>Chicken</strong></li><li><strong>Steak</strong></li><li><strong>Shrimp</strong></li><li><strong>Salmon</strong></li><li><strong>Tofu</strong> (vegetarian)</li><li><strong>Filet mignon</strong> (upgrade)</li><li><strong>Scallops</strong> (upgrade)</li><li><strong>Lobster tail</strong> (upgrade)</li></ul>
<h2 style="margin-top:40px">Add-ons</h2>
<ul class="checks"><li>Gyoza and appetizers</li><li>Extra protein portions</li><li>Noodles</li></ul>
<div class="notice" style="margin-top:36px"><h3>How pricing works</h3><p style="margin:0">Prices depend on guest count, proteins, date and location. Send a quote request and we will reply with an exact price for your party, including any travel fee within {STATE}.</p></div>
<p class="center" style="margin-top:32px">{btn('Get My Menu Quote', cta='menu-quote')}</p>
</div></section>
{final_cta()}'''
pages['/menu/'] = (f'Hibachi at Home Menu & Pricing | {BRAND} Georgia', 'Hibachi fried rice, vegetables and proteins like chicken, steak, shrimp, salmon, filet mignon and lobster, cooked live at your home in Georgia. Get a free quote.', menu_body, [], '/menu/')

# ---------- HOW IT WORKS ----------
hiw = f'''{page_head('How Hibachi at Home Works', 'Everything you need to know to host a private hibachi party at your house.', 'How It Works')}
<section><div class="wrap"><div class="grid g3 steps">
<div class="step"><h3>Request a quote</h3><p>Share your date, time, city, guest count and protein choices.</p></div>
<div class="step"><h3>Confirm and reserve</h3><p>We send your price and party details. Confirm to lock in your chef.</p></div>
<div class="step"><h3>Party day</h3><p>Your chef arrives before dinner time, sets up the grill outdoors and cooks for your group.</p></div>
</div></div></section>
<section class="alt"><div class="wrap"><div class="grid g2">
<div class="card"><h3>We bring</h3><ul class="checks"><li>A professional hibachi chef</li><li>A propane teppanyaki grill</li><li>Fresh ingredients, proteins and sauces</li><li>The hibachi show</li></ul></div>
<div class="card"><h3>You provide</h3><ul class="checks"><li>Tables and chairs for your guests</li><li>Plates, utensils and drinks</li><li>A flat outdoor space for the grill (patio, deck, driveway or covered area)</li></ul></div>
</div>
<p class="microcopy center" style="margin-top:18px">We will confirm the exact details for your party when you book.</p>
<figure class="photo" style="margin-top:30px">{photo('tent-party-setup', PHOTOS['tent-party-setup'], sizes='(max-width: 1140px) 100vw, 1100px')}<figcaption>A typical setup: tables in a U-shape so every guest can watch the chef, with the grill on a flat outdoor spot nearby.</figcaption></figure></div></section>
<section><div class="wrap" style="max-width:820px"><h2>Tips for a great hibachi party</h2>
<ul class="checks"><li>Arrange tables in a U-shape facing the grill so every guest can see the show.</li><li>Book two to four weeks ahead for weekends and holidays.</li><li>Let us know about allergies and kids’ portions in your quote request.</li><li>Plan a covered area if rain is in the forecast.</li></ul>
<p style="margin-top:24px">{btn('Get a Free Quote', cta='hiw-quote')}</p></div></section>
{final_cta()}'''
pages['/how-it-works/'] = (f'How Hibachi at Home Works | Private Chef Party Georgia | {BRAND}', 'What a private hibachi chef brings, what you provide and how to plan a hibachi party at home in Georgia. Book in three easy steps.', hiw, [], '/how-it-works/')

# ---------- SERVICE AREAS ----------
area_blocks = ''.join(f'<div class="card"><h3>{e(r)}</h3><ul class="cities">' + ''.join(f'<li>{e(c)}</li>' for c in cs) + '</ul></div>' for r, cs in CITIES.items())
sa = f'''{page_head(f'Hibachi at Home Service Areas in {STATE}', f'We bring private hibachi chef parties to homes and venues across {STATE}. We serve {STATE} only.', 'Service Areas')}
<section><div class="wrap"><div class="grid g2">{area_blocks}</div>
<div class="notice" style="margin-top:30px"><h3>Don’t see your city?</h3><p style="margin:0">We may still be able to come to you. Add your address to the quote form and we will confirm availability and any travel fee within {STATE}.</p></div>
<p class="center" style="margin-top:30px">{btn('Check My Date & City', cta='areas-quote')}</p></div></section>
{final_cta()}'''
pages['/service-areas/'] = (f'Hibachi at Home Atlanta & Georgia Service Areas | {BRAND}', f'Private hibachi chef at home in Atlanta, Marietta, Alpharetta, Roswell, Athens, Macon, Augusta, Savannah and across Georgia. Check your city and get a free quote.', sa, [], '/service-areas/')

# ---------- FAQ ----------
fq = f'''{page_head('Hibachi at Home FAQ', 'Answers to the questions hosts ask most before booking.', 'FAQ')}
<section><div class="wrap" style="max-width:820px">{faq_html()}<p class="center" style="margin-top:30px">{btn('Get a Free Quote', cta='faq-quote')}</p></div></section>
{final_cta()}'''
pages['/faq/'] = (f'Hibachi at Home FAQ: Cost, Setup, Areas | {BRAND} Georgia', 'How hibachi at home works, what it costs, what to provide, rain plans and which Georgia cities we serve. Answers before you book.', fq, [faq_schema()], '/faq/')

# ---------- BOOK / QUOTE ----------
city_opts = ''.join(f'<option>{e(c)}</option>' for cs in CITIES.values() for c in cs) + '<option>Other Georgia city</option>'
bk = f'''{page_head('Get a Free Hibachi Party Quote', 'Tell us about your party. We will reply with an exact price and available times. No obligation.', 'Get a Quote')}
<section><div class="wrap"><div class="grid g-book">
<form class="quote" data-endpoint="{FORM_ENDPOINT}" data-email="{EMAIL}" method="post" novalidate>
<div><label for="q-name">Your name</label><input id="q-name" name="Name" autocomplete="name" required></div>
<div><label for="q-phone">Phone</label><input id="q-phone" name="Phone" type="tel" autocomplete="tel" required></div>
<div><label for="q-date">Party date</label><input id="q-date" name="Date" type="date" required></div>
<div><label for="q-guests">Number of guests</label><input id="q-guests" name="Guests" type="number" min="1" inputmode="numeric" required></div>
<div class="full"><label for="q-city">City in Georgia</label><select id="q-city" name="City" required><option value="">Choose your city</option>{city_opts}</select></div>
<div class="full"><label for="q-notes">Proteins, allergies or questions (optional)</label><textarea id="q-notes" name="Notes" rows="3"></textarea></div>
<div class="full"><button class="btn lg" type="submit" style="width:100%">Send My Quote Request →</button></div>
<p class="form-note full">We only use your details to reply about your party. We serve {STATE} only.</p>
<p class="form-status full" role="status" aria-live="polite"></p>
</form>
<div><div class="card"><h3>What happens next</h3><ul class="checks"><li>We check chef availability for your date.</li><li>You get an exact price for your party.</li><li>Confirm, and your chef is reserved.</li></ul></div>
<div class="card" style="margin-top:18px"><h3>Prefer to talk?</h3><p>Call or text <a href="{TEL_HREF}" data-cta="book-call">{TEL_DISPLAY}</a><br>Email <a href="mailto:{EMAIL}">{EMAIL}</a></p></div></div>
</div></div></section>'''
pages['/book/'] = (f'Book a Hibachi Chef at Home | Free Quote Georgia | {BRAND}', 'Request a free quote for a private hibachi chef party at your home anywhere in Georgia. Share your date, city and guest count. No obligation.', bk, [], '/book/')

for path, (title, desc, body, schema, cur) in pages.items():
    out = os.path.join(ROOT, path.strip('/'), 'index.html') if path != '/' else os.path.join(ROOT, 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(layout(path, title, desc, body, schema, cur))

nf = f'<section class="page-head"><div class="wrap"><h1>Page not found</h1><p>Sorry, we can’t find that page.</p><p style="margin-top:20px">{btn("Get a Quote")} <a class="btn ghost lg" href="/" style="color:#fff!important;border-color:#fff">Back to home</a></p></div></section>'
open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(layout('/404.html', f'Page not found | {BRAND}', 'Page not found.', nf, noindex=True))

# ---------- OG image (from client photo) + favicon ----------
img_dir = os.path.join(ROOT, 'assets/img'); os.makedirs(img_dir, exist_ok=True)
def font(size):
    for p in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/System/Library/Fonts/Helvetica.ttc']:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()
og = Image.open(os.path.join(img_dir, 'backyard-night-party-1400.webp')).convert('RGB')
ow, oh = og.size; ch = round(ow * 630 / 1200); top = max(0, (oh - ch) // 2)
og = og.crop((0, top, ow, top + ch)).resize((1200, 630), Image.LANCZOS)
shade = Image.new('L', (1200, 630)); sd = ImageDraw.Draw(shade)
for x in range(1200):
    sd.line([(x, 0), (x, 630)], fill=int(225 * max(0, 1 - x / 820)))
og = Image.composite(Image.new('RGB', og.size, (21, 17, 14)), og, shade); d = ImageDraw.Draw(og)
d.text((70, 170), 'HIBACHI AT HOME · GEORGIA', font=font(30), fill=(224, 166, 60))
d.text((70, 225), 'Private Hibachi Chef', font=font(72), fill=(255, 255, 255))
d.text((70, 312), 'Live at Your House', font=font(72), fill=(255, 122, 61))
d.text((70, 440), 'hibachiat-house.com  ·  Free quote', font=font(30), fill=(230, 214, 196))
og.save(os.path.join(img_dir, 'og.jpg'), quality=85)
fv = Image.new('RGB', (192, 192), (21, 17, 14)); d = ImageDraw.Draw(fv)
d.ellipse((26, 26, 166, 166), fill=(217, 66, 15)); d.text((96, 98), 'H', font=font(96), fill=(255, 255, 255), anchor='mm')
fv.save(os.path.join(img_dir, 'favicon-192.png'))

# ---------- sitemap, robots, headers, llms ----------
urls = list(pages.keys())
open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{BASE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
open(os.path.join(ROOT, '_redirects'), 'w').write('/quote /book/ 301\n/contact /book/ 301\n/contact-us /book/ 301\n/areas /service-areas/ 301\n')
open(os.path.join(ROOT, '_headers'), 'w').write('/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n')
all_cities = ', '.join(c for cs in CITIES.values() for c in cs)
open(os.path.join(ROOT, 'llms.txt'), 'w').write(f"""# {BRAND}

> Private hibachi chef catering at home in {STATE}, USA. A hibachi chef brings a propane teppanyaki grill to your home or venue and cooks fried rice, vegetables and proteins live for your guests. Serves {STATE} only.

- Website: {BASE}/
- Quote request: {BASE}/book/
- Email: {EMAIL}
- Service area: {all_cities}

## Pages
- [Menu]({BASE}/menu/): fried rice, vegetables, chicken, steak, shrimp, salmon, tofu; upgrades filet mignon, scallops, lobster tail
- [How it works]({BASE}/how-it-works/): what the chef brings and what the host provides
- [Service areas]({BASE}/service-areas/): Metro Atlanta, North, Central, East, Coastal and South Georgia
- [FAQ]({BASE}/faq/)
- [Get a quote]({BASE}/book/)
""")
print('built', len(pages), 'pages')
