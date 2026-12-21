"""Static site generator for hibachiat-house.com. Run: python3 tools/build.py  (writes HTML into repo root)

Everything marked TODO is a placeholder until the client confirms it. Change it here once and rebuild.
"""
import hashlib, re
import json, os, html
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
BASE = 'https://hibachiat-house.com'
BRAND = 'Hibachi at House'                       # TODO confirm exact brand name
TEL = '+14703708241'
TEL_DISPLAY = '(470) 370-8241'
EMAIL = 'Hibachiathouse@gmail.com'
ACUITY = 'https://app.acuityscheduling.com/schedule.php?owner=41014008&appointmentType=101235547&ref=embedded_csp'
STATE = 'Georgia'
CSSV = 12                                         # bump after CSS/JS edits (assets are cached as immutable)
e = html.escape
TEL_HREF = 'tel:' + TEL if TEL else '/book/'
SMS_HREF = 'sms:' + TEL if TEL else '/book/'

# Client menu (supplied 2026-12-07). Prices in USD.
PRICE_ADULT, PRICE_KID, EVENT_MIN = 50, 30, 500  # client 2026-12-16
# client 2026-12-16: 2 proteins per adult and per child, chosen from BASE_PROTEINS; only filet and lobster cost extra
BASE_PROTEINS = ['Chicken', 'Steak', 'Shrimp', 'Scallop', 'Salmon', 'Tofu']
UPGRADES = [('Filet Mignon', 8), ('Lobster Tail', 15)]
PROTEIN_LIST = ', '.join(p.lower() for p in BASE_PROTEINS[:-1]) + ' or ' + BASE_PROTEINS[-1].lower()
UPGRADE_LIST = ' and '.join(f'{n.lower()} +${p}' for n, p in UPGRADES)
APPETIZERS = [('Gyoza (8 pcs)', 10), ('Edamame', 8), ('Noodle', 5)]
PRICE_LINE = f'${PRICE_ADULT} per adult · ${PRICE_KID} per kid · kids under 3 free · ${EVENT_MIN} event minimum'
TRAVEL_FEE, TRAVEL_MILES, TRAVEL_PER_MILE = 50, 50, 1   # client 2026-12-08: $50 covers up to 50 miles, then $1 per extra mile
TRAVEL_LINE = f'${TRAVEL_FEE} travel fee for up to {TRAVEL_MILES} miles, plus ${TRAVEL_PER_MILE} per mile beyond {TRAVEL_MILES} miles'
PAYMENT = 'Cash only'
DEPOSIT_OVER = 30                                 # client 2026-12-15: no sales tax; no deposit unless more than 30 guests
TAX_DEPOSIT_LINE = f'No sales tax. No deposit for parties of {DEPOSIT_OVER} guests or fewer; parties of more than {DEPOSIT_OVER} guests require a deposit'
GTM_ID = 'GTM-KC87MMGS'
HERO_CITIES = ['Atlanta', 'Marietta', 'Alpharetta', 'Roswell', 'Lawrenceville', 'Athens', 'Savannah']

CITIES = {
 'Metro Atlanta': ['Atlanta', 'Buckhead', 'Sandy Springs', 'Dunwoody', 'Brookhaven', 'Decatur', 'Smyrna', 'Marietta', 'Kennesaw', 'Roswell', 'Alpharetta', 'Johns Creek', 'Milton', 'Duluth', 'Lawrenceville', 'Suwanee', 'Peachtree City', 'Stockbridge', 'McDonough', 'Douglasville'],
 'North Georgia': ['Cumming', 'Gainesville', 'Canton', 'Woodstock', 'Cartersville', 'Dahlonega', 'Lake Lanier'],
 'Central & East Georgia': ['Athens', 'Macon', 'Warner Robins', 'Augusta', 'Lake Oconee'],
 'Coastal & South Georgia': ['Savannah', 'Brunswick', 'St. Simons Island', 'Columbus', 'Valdosta'],
}  # TODO client to confirm which areas they actually travel to

def btn(label='Book Your Party', href='/book/', cta='book', cls='lg', arrow=True):
    arr = ' →' if arrow else ''
    return f'<a class="btn {cls}" href="{href}" data-cta="{cta}">{label.replace("&", "&amp;")}{arr}</a>'
def call(label=None, cls='ghost lg', cta='call'):
    lab = label or ('Call ' + TEL_DISPLAY if TEL else 'Call or Text Us')
    return f'<a class="btn {cls}" href="{TEL_HREF}" data-cta="{cta}">{lab}</a>'

def photo(name, alt, cls='', eager=False, sizes='(max-width: 860px) 100vw, 560px'):
    """Responsive <img> from assets/img/<name>-1400.webp and -800.webp (made by tools/optimize_images.py)."""
    w, h = Image.open(os.path.join(ROOT, 'assets/img', name + '-1400.webp')).size
    load = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ''
    v = '?v=' + hashlib.md5(open(os.path.join(ROOT, 'assets/img', name + '-1400.webp'), 'rb').read()).hexdigest()[:8]
    src = f'/assets/img/{name}-1400.webp{v}'
    srcset = f'/assets/img/{name}-800.webp{v} 800w, {src} 1400w'
    return f'<img src="{src}" srcset="{srcset}" sizes="{sizes}" alt="{e(alt)}" width="{w}" height="{h}"{load}{c}>'

PHOTOS = {
 'backyard-night-party': 'Backyard hibachi dinner at night: U-shaped tables under string lights facing the hibachi grill and sauce bottles',
 'tent-party-setup': 'Daytime hibachi party: tables set in a U-shape under a white tent with the flat-top hibachi grill and propane tank beside them',
 'hibachi-fire-show': 'Hibachi chef sending up a tall flame at an evening backyard dinner with candlelit tables and white flowers',
 'grill-flames-steak-shrimp': 'Flames rising from the hibachi grill over steak, shrimp and vegetables at a night party',
 'cabin-party-group': 'Large group eating hibachi fried rice at a long outdoor table while the chef cooks at a mountain cabin',
 'chef-guest-fried-rice': 'Hibachi chef and a guest in a tall chef hat cooking fried rice together on a covered patio',
 'pool-party-aerial': 'Aerial view of a large poolside hibachi party with long tables in a U-shape around the chef and grill',
}
# Gallery photos in display order: (name, caption)
GALLERY_PHOTOS = [
 ('hibachi-fire-show', 'Fire show at an evening backyard dinner'),
 ('grill-flames-steak-shrimp', 'Steak, shrimp and vegetables over the flame'),
 ('pool-party-aerial', 'A big poolside party with tables around the grill'),
 ('cabin-party-group', 'Family dinner at a mountain cabin'),
 ('chef-guest-fried-rice', 'Cooking fried rice together'),
 ('backyard-night-party', 'An evening backyard party under string lights'),
 ('tent-party-setup', 'A daytime party under a tent'),
]
# Client videos (supplied 2026-12-13). name, title, description, seconds
VIDEOS = [
 ('hibachi-onion-volcano', 'Onion volcano', 'Hibachi chef lights the onion volcano and grills fresh vegetables at a poolside party at home.', 15),
 ('hibachi-fried-rice', 'Fried rice', 'Hibachi chef cooks fried rice on the flat-top grill while guests watch at a backyard party.', 11),
 ('hibachi-food-toss', 'Food toss', 'Guests try to catch food tossed by the hibachi chef during a party at home.', 7),
]
VIDEO_DATE = '2026-12-12'
def video_schema(name, title, desc, secs):
    return {'@context': 'https://schema.org', '@type': 'VideoObject', 'name': f'{title} | {BRAND} hibachi at home', 'description': desc,
            'thumbnailUrl': f'{BASE}/assets/video/{name}-poster.webp', 'contentUrl': f'{BASE}/assets/video/{name}.mp4',
            'uploadDate': VIDEO_DATE, 'duration': f'PT{secs}S'}

FAQ = [
 ('How does hibachi at home work?', f'A private hibachi chef comes to your home or venue anywhere we serve in {STATE}, sets up a propane teppanyaki grill outdoors or indoors, and cooks fried rice, vegetables and your chosen proteins right in front of your guests, with the tricks and showmanship you know from a hibachi restaurant. When the party is over, the chef packs up the grill.'),
 ('Which areas in Georgia do you serve?', 'We serve Metro Atlanta and many cities across Georgia, including Marietta, Alpharetta, Roswell, Lawrenceville, Athens, Macon, Augusta, Savannah and Columbus. Choose your date on our online booking page, or email us your city, and we will confirm availability. The travel fee is ' + TRAVEL_LINE + '.'),
 ('How much does a hibachi party cost?', f'${PRICE_ADULT} per adult and ${PRICE_KID} per kid, and kids under 3 eat free. Each adult and each child gets 2 proteins, chosen from {PROTEIN_LIST}. Upgrade proteins: {UPGRADE_LIST}. There is a ${EVENT_MIN} minimum per event, and gratuity is not included.'),
 ('Do you charge sales tax or require a deposit?', f'There is no sales tax: you pay only the per-person price, any upgrades and the travel fee. There is also no deposit for parties of {DEPOSIT_OVER} guests or fewer. Parties of more than {DEPOSIT_OVER} guests require a deposit to reserve the date; contact us for details.'),
 ('Is gratuity included?', 'No. Gratuity is not included in the price, so please plan to tip your chef separately.'),
 ('How do I pay?', 'We accept cash only. Please have cash ready for the party total, the travel fee and gratuity on the day of your event.'),
 ('Is there a travel fee?', f'Yes. {TRAVEL_LINE[0].upper() + TRAVEL_LINE[1:]}. For example, a party 60 miles away has a travel fee of ${TRAVEL_FEE + 10 * TRAVEL_PER_MILE}.'),
 ('What do I need to provide?', 'Usually just tables, chairs, plates, utensils and drinks for your guests, plus a flat space for the grill, outdoors or indoors. We bring the chef, the grill, the food and the sauces. We will confirm the details with you when you book.'),
 ('Can the chef cook indoors?', 'Yes. We offer both outdoor and indoor hibachi. Tell us about your space when you book and we will confirm the best setup for your home or venue.'),
 ('How far in advance should I book?', 'Weekends and holidays fill up first, so we recommend booking two to four weeks ahead. Last-minute requests are welcome too, just ask and we will check the schedule.'),
 ('Can you handle allergies or dietary needs?', 'Tell us about allergies, vegetarian guests or other needs when you book online or by email. We will let you know what we can accommodate.'),
 ('What if it rains?', 'We offer indoor hibachi as well, so the party can move inside or under a covered outdoor space. Contact us and we will work out the best option with you.'),
]  # TODO client to confirm what they provide, indoor/rain policy and cancellation policy
def faq_html(items=FAQ):
    return ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in items)
def faq_schema(items=FAQ):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}

NAV = [('/menu/', 'Menu'), ('/gallery/', 'Gallery'), ('/how-it-works/', 'How It Works'), ('/service-areas/', 'Service Areas'), ('/faq/', 'FAQ')]

BUSINESS = {
 '@context': 'https://schema.org', '@type': ['FoodService', 'LocalBusiness'], '@id': BASE + '/#business', 'logo': BASE + '/assets/img/logo-600.png',
 'name': BRAND, 'url': BASE + '/', 'email': EMAIL, 'image': [BASE + '/assets/img/og.jpg', BASE + '/assets/img/backyard-night-party-1400.webp', BASE + '/assets/img/tent-party-setup-1400.webp'],
 'description': f'Private hibachi chef catering at home in {STATE}. A hibachi chef cooks live on a teppanyaki grill at your backyard party, birthday or event across Metro Atlanta and Georgia.',
 'areaServed': [{'@type': 'State', 'name': STATE}] + [{'@type': 'City', 'name': c + ', GA'} for c in CITIES['Metro Atlanta'][:8]],
 'address': {'@type': 'PostalAddress', 'addressRegion': 'GA', 'addressCountry': 'US'},
 'priceRange': '$$', 'hasMenu': BASE + '/menu/', 'paymentAccepted': 'Cash', 'currenciesAccepted': 'USD',
 'makesOffer': [{'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': 'Hibachi at home party (adult)'}, 'price': PRICE_ADULT, 'priceCurrency': 'USD', 'description': f'Per adult, 2 proteins included. ${EVENT_MIN} minimum per event. {TAX_DEPOSIT_LINE}. {TRAVEL_LINE[0].upper() + TRAVEL_LINE[1:]}. Cash only. Gratuity not included.'},
                {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': 'Hibachi at home party (kid)'}, 'price': PRICE_KID, 'priceCurrency': 'USD', 'description': 'Per kid. Kids under 3 eat free.'}],
}
if TEL:
    BUSINESS['telephone'] = TEL

HEAD_EXTRA = {'/': f'<link rel="preload" as="image" href="/assets/video/{VIDEOS[0][0]}-poster.webp" fetchpriority="high">\n'}

def hero_video():
    first = VIDEOS[0][0]
    tabs = ''.join(f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" data-src="/assets/video/{n}.mp4" data-poster="/assets/video/{n}-poster.webp" data-name="{n}">{e(t)}</button>' for i, (n, t, d, sec) in enumerate(VIDEOS))
    return (f'<div class="hero-art hero-video" data-hero-video>'
            f'<video muted playsinline loop preload="none" poster="/assets/video/{first}-poster.webp" aria-label="Hibachi at home party video">'
            f'<source src="/assets/video/{first}.mp4" type="video/mp4"></video>'
            f'<button type="button" class="hv-play" aria-label="Play video">▶</button>'
            f'<button type="button" class="hv-sound" aria-pressed="false">🔇 Tap for sound</button>'
            f'<div class="hv-tabs" role="tablist" aria-label="Choose a video">{tabs}</div></div>')

LOGO_V = '?v=' + hashlib.md5(open(os.path.join(ROOT, 'assets/img/logo-160.webp'), 'rb').read()).hexdigest()[:8]

# Google Ads conversion tracking (Block A = head, Block B = before </body>). Not on /thank-you/.
TRACK_HEAD = '<!-- Save gclid to cookie -->\n<script>\n(function() {\n  var params = new URLSearchParams(window.location.search);\n  var gclid = params.get(\'gclid\');\n  if (gclid) {\n    var d = new Date();\n    d.setTime(d.getTime() + (90 * 24 * 60 * 60 * 1000));\n    document.cookie = \'gclid=\' + gclid + \';expires=\' + d.toUTCString() + \';path=/;domain=.hibachiat-house.com\';\n  }\n})();\n</script>\n\n<!-- Google Ads Conversion Tracking — Hibachi At House -->\n<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18620811278"></script>\n<script>\n  var CONV = {\n    aw:     \'AW-18620811278\',\n    acuity: \'AW-18620811278/Ws9iCJLh3ssdEI6QjK9F\',   // HAH - Acuity Booking\n    phone:  \'AW-18620811278/vlBVCK_j3ssdEI6QjK9F\'    // HAH - Website Phone Click (tel)\n  };\n  window.dataLayer = window.dataLayer || [];\n  function gtag(){dataLayer.push(arguments);}\n  gtag(\'js\', new Date());\n  gtag(\'config\', CONV.aw);\n\n  function fireConv(s) { if (s) gtag(\'event\', \'conversion\', {\'send_to\': s}); }\n\n  window.addEventListener(\'message\', function(e) {\n    try {\n      var d = typeof e.data === \'string\' ? JSON.parse(e.data) : e.data;\n      if (d.event === \'AcuityEvent\') fireConv(CONV.acuity);\n    } catch(err) {}\n  }, false);\n\n  document.addEventListener(\'click\', function(e) {\n    if (e.target.closest(\'a[href^="tel:"]\')) fireConv(CONV.phone);\n  });\n</script>\n'
TRACK_BODY = "<script>\n  window.addEventListener('message', function(e) {\n    try {\n      var data = typeof e.data === 'string' ? JSON.parse(e.data) : e.data;\n      if (data && data.type === 'acuityRedirect' && data.url) {\n        window.location.href = data.url;\n      }\n    } catch(err) {}\n  });\n</script>\n"

def layout(path, title, desc, body, extra_schema=(), current=None, noindex=False, tracking=True):
    url = BASE + path
    cur_attr = ' aria-current="page"'
    nav = ''.join(f'<a href="{h}"{cur_attr if h == current else ""}>{l}</a>' for h, l in NAV)
    crumbs = []
    if path not in ('/', '/404.html', '/thank-you/'):
        crumbs = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': title.split(' | ')[0], 'item': url}]}]
    schemas = [BUSINESS] + list(extra_schema) + crumbs
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    track_head, track_body = (TRACK_HEAD, TRACK_BODY) if tracking else ('', '')
    robots = ('<meta name="robots" content="noindex, nofollow">' if noindex == 'nofollow' else '<meta name="robots" content="noindex">') if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">'
    tel_line = f'<a href="{TEL_HREF}" data-cta="footer-call">{TEL_DISPLAY}</a><br>'
    foot_links = ''.join(f'<li><a href="{h}">{l}</a></li>' for h, l in NAV)
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
{track_head}<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','{GTM_ID}');</script>
<!-- End Google Tag Manager --><meta name="viewport" content="width=device-width,initial-scale=1">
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
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png{LOGO_V}"><link rel="icon" type="image/png" sizes="192x192" href="/assets/img/favicon-192.png{LOGO_V}"><link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png{LOGO_V}">
{HEAD_EXTRA.get(path, "")}<link rel="stylesheet" href="/assets/css/style.css?v={CSSV}">
{ld}
</head><body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
<a class="skip" href="#main">Skip to content</a>
<div class="topbar">Private hibachi chef parties across {STATE} · <a href="/book/" data-cta="topbar-book">Get an instant quote &amp; book online</a></div>
<header class="site"><div class="wrap nav">
<a class="brand" href="/" aria-label="{BRAND} home"><img src="/assets/img/logo-160.webp{LOGO_V}" srcset="/assets/img/logo-160.webp{LOGO_V} 1x, /assets/img/logo-320.webp{LOGO_V} 2x" alt="{BRAND} logo" width="56" height="56"><span class="brand-name">Hibachi <span>at House</span></span></a>
<button class="menu-toggle" aria-label="Menu" aria-expanded="false" aria-controls="menu">☰</button>
<nav class="menu" id="menu" aria-label="Main">{nav}<a class="btn sm" href="/book/" data-cta="menu-book">Quote &amp; Book</a></nav>
</div></header>
<main id="main">{body}</main>
<footer class="site"><div class="wrap"><div class="fgrid">
<div><img class="foot-logo" src="/assets/img/logo-160.webp{LOGO_V}" srcset="/assets/img/logo-160.webp{LOGO_V} 1x, /assets/img/logo-320.webp{LOGO_V} 2x" alt="{BRAND} logo" width="88" height="88" loading="lazy"><h4>{BRAND}</h4><p>Private hibachi chef catering at home. We bring the grill, the chef and the show to backyard parties across Metro Atlanta and {STATE}.</p>
<p><a href="/book/" data-cta="footer-book">Book your party online →</a></p></div>
<div><h4>Contact</h4><p>{tel_line}<a href="mailto:{EMAIL}">{EMAIL}</a></p><p>Serving {STATE} only<br><a href="/service-areas/">See service areas</a></p></div>
<div><h4>Explore</h4><ul>{foot_links}<li><a href="/book/">Book Online</a></li></ul></div>
</div><div class="copy">© 2026 {BRAND}. All rights reserved.</div></div></footer>
<div class="mbar"><a class="call" href="{TEL_HREF}" data-cta="mbar-call">Call</a><a class="book" href="/book/" data-cta="mbar-book">Quote &amp; Book</a><a class="text" href="{SMS_HREF}" data-cta="mbar-text">Text</a></div>
<script src="/assets/js/main.js?v={CSSV}" defer></script>
{track_body}</body></html>'''

def page_head(h1, lead, crumb):
    return f'<section class="page-head"><div class="wrap"><div class="crumbs"><a href="/">Home</a> / {e(crumb)}</div><h1>{h1}</h1><p>{lead}</p></div></section>'

def final_cta(h='Bring the hibachi restaurant to your backyard', p='Get your instant price, then pick your date online in a few minutes. Serving homes and venues across Georgia.'):
    return f'<section class="final"><div class="wrap"><h2>{h}</h2><p>{p}</p><div class="cta-row" style="justify-content:center">{btn("Get Quote & Book", cta="final-book")}{call()}</div></div></section>'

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
<div class="eyebrow">Private Hibachi Chef · Live Cooking · Fresh Food</div>
<h1>Hibachi at Home in <em>Georgia</em></h1>
<div class="hero-price" aria-label="Pricing"><span><strong>${PRICE_ADULT}</strong> Adults</span><span><strong>${PRICE_KID}</strong> Kids</span><span class="min">${EVENT_MIN} minimum per event</span></div>
<p class="lead">Chef, grill and food brought to your home.</p>
<ul class="hero-facts">
<li><strong>Included</strong>Private hibachi chef, propane teppanyaki grill and fresh food, with 2 proteins per guest</li>
<li><strong>Serving</strong>{', '.join(HERO_CITIES)} and across {STATE} · <a href="/service-areas/">All areas</a></li>
</ul>
<div class="cta-row">{btn('Get Quote & Book', cta='hero-book')}{call()}</div>
<p class="microcopy">No tax · No deposit up to {DEPOSIT_OVER} guests · Kids under 3 free · {PAYMENT} · Travel ${TRAVEL_FEE} up to {TRAVEL_MILES} miles · Outdoor &amp; indoor</p>
</div>{hero_video()}</div></section>

<section class="alt"><div class="wrap"><div class="grid g4 center">
<div class="stat"><strong>Chef, grill &amp; food</strong><span class="microcopy">All brought to your home</span></div>
<div class="stat"><strong>No tax, no deposit</strong><span class="microcopy">Deposit only for parties over {DEPOSIT_OVER} guests</span></div>
<div class="stat"><strong>{PAYMENT}</strong><span class="microcopy">Gratuity not included</span></div>
<div class="stat"><strong>Travel ${TRAVEL_FEE}</strong><span class="microcopy">Up to {TRAVEL_MILES} mi, then ${TRAVEL_PER_MILE}/mile</span></div>
</div></div></section>

<section><div class="wrap"><div class="center"><h2>Perfect for every celebration</h2><p class="sub">Skip the restaurant wait and the long table split across the room. Everyone sits together at home while the chef cooks for your group.</p></div>
<div class="grid g4">{occ_html}</div>
<p class="center" style="margin-top:28px">{btn('Plan My Party', cta='occasions-book')}</p></div></section>

<section class="alt"><div class="wrap"><div class="center"><h2>Real hibachi parties at home</h2><p class="sub">This is what a hibachi night looks like: tables around the grill, everyone together, and the chef cooking in the middle of the party.</p></div>
<div class="grid g2">
<figure class="photo">{photo('pool-party-aerial', PHOTOS['pool-party-aerial'], sizes='(max-width: 860px) 100vw, 550px')}<figcaption>A big poolside party with tables around the grill</figcaption></figure>
<figure class="photo">{photo('hibachi-fire-show', PHOTOS['hibachi-fire-show'], sizes='(max-width: 860px) 100vw, 550px')}<figcaption>The fire show, right in your backyard</figcaption></figure>
</div><p class="center" style="margin-top:28px">{btn('Book a Party Like This', cta='gallery-book')} &nbsp; <a class="btn ghost lg" href="/gallery/" data-cta="home-gallery">See Videos &amp; Gallery</a></p></div></section>

<section class="tint"><div class="wrap"><div class="center"><h2>Book in 3 easy steps</h2></div>
<div class="grid g3 steps" style="margin-top:22px">
<div class="step"><h3>Pick your date</h3><p>Open our online booking page and choose an available date and time for your party.</p></div>
<div class="step"><h3>Share your details</h3><p>Add your address, guest count and protein preferences. You get a confirmation by email.</p></div>
<div class="step"><h3>Enjoy the show</h3><p>Set out tables, chairs and plates. Your chef arrives, sets up and cooks a hibachi dinner for everyone.</p></div>
</div><p class="center" style="margin-top:28px">{btn('Start Booking', cta='steps-book')}</p></div></section>

<section class="alt"><div class="wrap"><div class="grid g2" style="align-items:center">
<div><h2>What’s on the grill</h2><p>Every guest gets a classic hibachi dinner cooked fresh on the teppan grill, with 2 proteins per person. Share your choices when you book.</p>
<ul class="checks"><li>2 proteins per adult and per child: {PROTEIN_LIST}</li><li>Upgrade proteins: {' · '.join(f'{n} +${p}' for n, p in UPGRADES)}</li><li>Appetizers: gyoza, edamame and noodles</li></ul>
<p style="margin-top:20px"><a class="btn ghost" href="/menu/" data-cta="home-menu">See the Menu</a></p></div>
<div class="notice"><h3>Simple, per-person pricing</h3><ul class="price-mini"><li><strong>${PRICE_ADULT}</strong> per adult</li><li><strong>${PRICE_KID}</strong> per kid</li><li><strong>Free</strong> for kids under 3</li></ul><p class="microcopy" style="margin:10px 0 0">${EVENT_MIN} minimum per event · No sales tax · No deposit up to {DEPOSIT_OVER} guests<br>{PAYMENT} · Gratuity not included<br>Travel fee: ${TRAVEL_FEE} up to {TRAVEL_MILES} miles, then ${TRAVEL_PER_MILE} per extra mile</p><p style="margin:14px 0 0">{btn('Book Online', cta='pricing-book', cls='sm')} <a href="/menu/" data-cta="pricing-menu">Full menu</a></p></div>
</div></div></section>

<section><div class="wrap"><div class="grid g2" style="align-items:center">
<div><h2>Serving Metro Atlanta and all of {STATE}</h2><p>We travel to homes, rentals and venues across {STATE}, including {e(metro)}, plus Athens, Macon, Augusta, Savannah and Columbus.</p>
<p><a href="/service-areas/">See all Georgia service areas →</a></p></div>
<div class="notice"><h3>Not sure if we cover your city?</h3><p style="margin:0">Email us your city or add your address when you book, and we will confirm availability within {STATE}.</p></div>
</div></div></section>

<section class="tint"><div class="wrap" style="max-width:820px"><div class="center"><h2>Frequently asked questions</h2></div>{faq_html(FAQ[:5])}
<p class="center" style="margin-top:20px"><a href="/faq/">More questions and answers →</a></p></div></section>
{final_cta()}'''
pages['/'] = (f'Hibachi at Home Georgia: ${PRICE_ADULT} Adults, ${PRICE_KID} Kids | {BRAND}', f'Private hibachi chef at home in Atlanta & across Georgia. Adults ${PRICE_ADULT}, kids ${PRICE_KID}, ${EVENT_MIN} minimum. No tax, no deposit up to {DEPOSIT_OVER} guests. Chef, grill & food included.', home_body, [faq_schema(FAQ[:5]), video_schema(*VIDEOS[0])], '/')

# ---------- MENU ----------
app_html = ''.join(f'<li><span>{e(n)}</span><span class="price">${p}</span></li>' for n, p in APPETIZERS)
menu_body = f'''{page_head('Hibachi at Home Menu & Prices', f'Outdoor and indoor hibachi, cooked fresh in front of your guests. ${PRICE_ADULT} per adult, ${PRICE_KID} per kid.', 'Menu')}
<section><div class="wrap" style="max-width:920px">
<h2>Price per guest</h2>
<div class="grid g3 price-cards">
<div class="card center"><div class="amount">${PRICE_ADULT}</div><h3>Per adult</h3><p>2 proteins included</p></div>
<div class="card center"><div class="amount">${PRICE_KID}</div><h3>Per kid</h3><p>2 proteins included</p></div>
<div class="card center"><div class="amount">Free</div><h3>Kids under 3</h3><p>No charge</p></div>
</div>
<div class="notice" style="margin-top:22px"><h3>Good to know</h3><ul class="checks"><li><strong>${EVENT_MIN} minimum</strong> per event</li><li><strong>No sales tax</strong>: the prices you see are what you pay (plus travel fee and gratuity)</li><li><strong>No deposit</strong> for parties of {DEPOSIT_OVER} guests or fewer; parties of more than {DEPOSIT_OVER} guests require a deposit</li><li><strong>Cash only</strong>: please have cash ready on the day of your party</li><li>Gratuity is <strong>not included</strong></li><li><strong>Travel fee:</strong> ${TRAVEL_FEE} for up to {TRAVEL_MILES} miles, plus ${TRAVEL_PER_MILE} per mile beyond {TRAVEL_MILES} miles</li><li>Outdoor and indoor hibachi available</li></ul></div>

<h2 style="margin-top:44px">Protein choices</h2>
<p><span class="pill">2 per adult · 2 per child</span></p>
<p class="protein-list">{' · '.join(BASE_PROTEINS)}</p>
<p class="protein-up">Upgrade proteins: {' · '.join(f'<strong>{e(n)} +${p}</strong>' for n, p in UPGRADES)}</p>

<h2 style="margin-top:44px">Appetizers &amp; add-ons</h2>
<ul class="price-list">{app_html}</ul>

<p class="center" style="margin-top:36px">{btn('Book Your Party', cta='menu-book')}</p>
<p class="microcopy center">Questions about the menu? Call or text <a href="{TEL_HREF}" data-cta="menu-call">{TEL_DISPLAY}</a> or email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div></section>
{final_cta()}'''
MENU_SCHEMA = {'@context': 'https://schema.org', '@type': 'Menu', 'name': f'{BRAND} hibachi at home menu', 'url': BASE + '/menu/',
 'hasMenuSection': [
  {'@type': 'MenuSection', 'name': 'Price per guest', 'hasMenuItem': [
    {'@type': 'MenuItem', 'name': 'Adult hibachi dinner (2 proteins)', 'offers': {'@type': 'Offer', 'price': PRICE_ADULT, 'priceCurrency': 'USD'}},
    {'@type': 'MenuItem', 'name': 'Kid hibachi dinner (2 proteins)', 'offers': {'@type': 'Offer', 'price': PRICE_KID, 'priceCurrency': 'USD'}},
    {'@type': 'MenuItem', 'name': 'Kids under 3', 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'USD'}}]},
  {'@type': 'MenuSection', 'name': 'Protein choices (2 per adult, 2 per child)', 'hasMenuItem': [{'@type': 'MenuItem', 'name': n, 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'USD'}} for n in BASE_PROTEINS]},
  {'@type': 'MenuSection', 'name': 'Upgrade proteins', 'hasMenuItem': [{'@type': 'MenuItem', 'name': n + ' upgrade', 'offers': {'@type': 'Offer', 'price': p, 'priceCurrency': 'USD'}} for n, p in UPGRADES]},
  {'@type': 'MenuSection', 'name': 'Appetizers', 'hasMenuItem': [{'@type': 'MenuItem', 'name': n, 'offers': {'@type': 'Offer', 'price': p, 'priceCurrency': 'USD'}} for n, p in APPETIZERS]}]}
pages['/menu/'] = (f'Hibachi at Home Menu & Prices: ${PRICE_ADULT} Adults | {BRAND}', f'Hibachi at home menu in Georgia: adults ${PRICE_ADULT}, kids ${PRICE_KID}, under 3 free, ${EVENT_MIN} minimum. 2 proteins each incl. steak, shrimp, scallop & salmon. No sales tax.', menu_body, [MENU_SCHEMA], '/menu/')

# ---------- GALLERY ----------
vid_cards = ''.join(f'''<figure class="vcard"><video controls playsinline preload="none" poster="/assets/video/{n}-poster.webp" aria-label="{e(t)} video"><source src="/assets/video/{n}.mp4" type="video/mp4"></video><figcaption><strong>{e(t)}</strong>{e(d)}</figcaption></figure>''' for n, t, d, sec in VIDEOS)
pic_cards = ''.join(f'<figure class="photo"><a href="/assets/img/{n}-1400.webp" data-lightbox data-cta="gallery-photo">{photo(n, PHOTOS[n], sizes="(max-width: 860px) 100vw, 370px")}</a><figcaption>{e(c)}</figcaption></figure>' for n, c in GALLERY_PHOTOS)
gal = f'''{page_head('Hibachi at Home Gallery', f'Real hibachi parties at home: fire shows, fried rice on the grill and guests joining the fun across {STATE}.', 'Gallery')}
<section><div class="wrap"><div class="center"><h2>Watch the show</h2><p class="sub">Short clips from real parties. Tap a video to play with sound.</p></div>
<div class="grid g3 vgrid">{vid_cards}</div></div></section>
<section class="alt"><div class="wrap"><div class="center"><h2>Party photos</h2><p class="sub">Backyards, patios and poolside parties. Tap a photo to see it larger.</p></div>
<div class="grid g3 pgrid">{pic_cards}</div>
<p class="center" style="margin-top:30px">{btn('Get Quote & Book', cta='gallery-page-book')}</p></div></section>
<dialog class="lightbox" aria-label="Photo viewer"><button type="button" class="lb-close" aria-label="Close">×</button><img alt=""></dialog>
{final_cta()}'''
GALLERY_SCHEMA = [video_schema(*v) for v in VIDEOS] + [{'@context': 'https://schema.org', '@type': 'ImageGallery', 'name': f'{BRAND} hibachi at home gallery', 'url': BASE + '/gallery/',
  'image': [{'@type': 'ImageObject', 'contentUrl': f'{BASE}/assets/img/{n}-1400.webp', 'caption': c} for n, c in GALLERY_PHOTOS]}]
pages['/gallery/'] = (f'Hibachi at Home Videos & Photos | {BRAND} Georgia', f'Watch real hibachi at home parties in Georgia: onion volcano, fried rice and food toss. Adults ${PRICE_ADULT}, kids ${PRICE_KID}. Book your date online.', gal, GALLERY_SCHEMA, '/gallery/')

# ---------- HOW IT WORKS ----------
hiw = f'''{page_head('How Hibachi at Home Works', 'Everything you need to know to host a private hibachi party at your house.', 'How It Works')}
<section><div class="wrap"><div class="grid g3 steps">
<div class="step"><h3>Book online</h3><p>Choose your date and time, then share your city, guest count and protein choices.</p></div>
<div class="step"><h3>Get your confirmation</h3><p>You receive a booking confirmation by email. We reach out if we need any details.</p></div>
<div class="step"><h3>Party day</h3><p>Your chef arrives before dinner time, sets up the grill outdoors or indoors and cooks for your group.</p></div>
</div></div></section>
<section class="alt"><div class="wrap"><div class="grid g2">
<div class="card"><h3>We bring</h3><ul class="checks"><li>A professional hibachi chef</li><li>A propane teppanyaki grill</li><li>Fresh ingredients, proteins and sauces</li><li>The hibachi show</li></ul></div>
<div class="card"><h3>You provide</h3><ul class="checks"><li>Tables and chairs for your guests</li><li>Plates, utensils and drinks</li><li>A flat space for the grill: patio, deck, driveway, covered area, or indoors</li></ul></div>
</div>
<p class="microcopy center" style="margin-top:18px">We will confirm the exact details for your party when you book.</p>
<figure class="photo" style="margin-top:30px">{photo('tent-party-setup', PHOTOS['tent-party-setup'], sizes='(max-width: 1140px) 100vw, 1100px')}<figcaption>A typical setup: tables in a U-shape so every guest can watch the chef, with the grill on a flat outdoor spot nearby.</figcaption></figure></div></section>
<section><div class="wrap" style="max-width:820px"><h2>Tips for a great hibachi party</h2>
<ul class="checks"><li>Arrange tables in a U-shape facing the grill so every guest can see the show.</li><li>Book two to four weeks ahead for weekends and holidays.</li><li>Let us know about allergies and kids’ portions when you book.</li><li>Plan a covered area if rain is in the forecast.</li></ul>
<p style="margin-top:24px">{btn('Book Your Party', cta='hiw-book')}</p></div></section>
{final_cta()}'''
pages['/how-it-works/'] = (f'How Hibachi at Home Works | Private Chef Party Georgia | {BRAND}', f'Hibachi party at home in Georgia: adults ${PRICE_ADULT}, kids ${PRICE_KID}, ${EVENT_MIN} minimum. What the chef brings, what you provide and how to book in 3 steps.', hiw, [], '/how-it-works/')

# ---------- SERVICE AREAS ----------
area_blocks = ''.join(f'<div class="card"><h3>{e(r)}</h3><ul class="cities">' + ''.join(f'<li>{e(c)}</li>' for c in cs) + '</ul></div>' for r, cs in CITIES.items())
sa = f'''{page_head(f'Hibachi at Home Service Areas in {STATE}', f'We bring private hibachi chef parties to homes and venues across {STATE}. We serve {STATE} only.', 'Service Areas')}
<section><div class="wrap"><div class="grid g2">{area_blocks}</div>
<div class="notice" style="margin-top:30px"><h3>Don’t see your city?</h3><p style="margin:0">We may still be able to come to you. Email us your address and we will confirm availability within {STATE}. Travel fee: ${TRAVEL_FEE} for up to {TRAVEL_MILES} miles, plus ${TRAVEL_PER_MILE} per mile beyond that.</p></div>
<p class="center" style="margin-top:30px">{btn('Check My Date & City', cta='areas-book')}</p></div></section>
{final_cta()}'''
pages['/service-areas/'] = (f'Hibachi at Home Atlanta & Georgia Service Areas | {BRAND}', f'Hibachi at home in Atlanta, Marietta, Alpharetta, Roswell, Athens, Savannah & across Georgia. Adults ${PRICE_ADULT}, kids ${PRICE_KID}. Travel ${TRAVEL_FEE} up to {TRAVEL_MILES} miles.', sa, [], '/service-areas/')

# ---------- FAQ ----------
fq = f'''{page_head('Hibachi at Home FAQ', 'Answers to the questions hosts ask most before booking.', 'FAQ')}
<section><div class="wrap" style="max-width:820px">{faq_html()}<p class="center" style="margin-top:30px">{btn('Book Your Party', cta='faq-book')}</p></div></section>
{final_cta()}'''
pages['/faq/'] = (f'Hibachi at Home FAQ: Cost, Travel Fee, Setup | {BRAND} Georgia', f'Hibachi at home FAQ: adults ${PRICE_ADULT}, kids ${PRICE_KID}, ${EVENT_MIN} minimum, no tax, no deposit up to {DEPOSIT_OVER} guests, cash only, travel ${TRAVEL_FEE} up to {TRAVEL_MILES} miles, indoor or outdoor.', fq, [faq_schema()], '/faq/')

# ---------- BOOK (Acuity Scheduling embed) ----------
# Acuity intake-form field IDs (read from the live form 2026-12-20) for URL pre-fill
ACUITY_FIELDS = {'address': 19546062, 'adults': 19546063, 'kids': 19546065, 'event': 19546066, 'allergies': 19546067}
QUOTE_CFG = {'adult': PRICE_ADULT, 'kid': PRICE_KID, 'min': EVENT_MIN, 'travel': TRAVEL_FEE, 'travelMiles': TRAVEL_MILES,
             'depositOver': DEPOSIT_OVER, 'acuity': ACUITY, 'fields': ACUITY_FIELDS,
             'upgrades': [[n.split()[0].lower(), n, p] for n, p in UPGRADES],
             'apps': [[n.split()[0].lower(), n, p] for n, p in APPETIZERS]}
def stepper(key, name, sub, val=0, mx=200, icon=''):
    ic = f'<span class="qx-ic" aria-hidden="true">{icon}</span>' if icon else ''
    return (f'<div class="qx-row">{ic}<span class="qx-name">{name}<small>{sub}</small></span><div class="qx-step">'
            f'<button type="button" class="qx-btn" data-step="-1" aria-label="Fewer: {name}">−</button>'
            f'<input type="number" class="qx-in" data-key="{key}" value="{val}" min="0" max="{mx}" inputmode="numeric" aria-label="{name}">'
            f'<button type="button" class="qx-btn" data-step="1" aria-label="More: {name}">+</button></div></div>')
def mini(key, name):
    return (f'<div class="qx-mrow"><span>{name}</span><div class="qx-mstep"><button type="button" data-m="{key}" data-step="-1" aria-label="Fewer: {name}">−</button>'
            f'<output data-mv="{key}">0</output><button type="button" data-m="{key}" data-step="1" aria-label="More: {name}">+</button></div></div>')
MINI_ITEMS = [('adults', 'Adults'), ('kids', 'Kids (3–12)'), ('under3', 'Under 3')] + [(n.split()[0].lower(), n) for n, _ in UPGRADES] + [(n.split()[0].lower(), n) for n, _ in APPETIZERS]
QX_EDIT = ('<div class="qx-editwrap" data-q-editwrap hidden><button type="button" class="qx-edit-tg" data-q-edittg aria-expanded="false"><span aria-hidden="true">✎</span> Edit guests &amp; extras <em>Change</em></button>'
           '<div class="qx-edit" data-q-editor hidden>' + ''.join(mini(k, n) for k, n in MINI_ITEMS) + '</div></div>')
EVENT_TYPES = ['Birthday', 'Family gathering', 'Graduation', 'Anniversary', 'Holiday party', 'Corporate event', 'Wedding / engagement', 'Other']
UP_ICONS = {'filet': '🥩', 'lobster': '🦞', 'gyoza': '🥟', 'edamame': '🌱', 'noodle': '🍜'}
bk = f'''{page_head('Get Your Instant Quote & Book Online', f'See your price in seconds, then pick your date. You only type your details once. Serving all of {STATE}.', 'Book Online')}
<section class="qx-sec"><div class="wrap">
<div class="qx" id="quote" data-step="1" data-quote='{html.escape(json.dumps(QUOTE_CFG), quote=True)}'>
 <header class="qx-head">
  <p class="qx-kicker">Free instant estimate</p>
  <h2>Price your hibachi party in 30 seconds</h2>
  <ul class="qx-trust"><li>No payment to book</li><li>No sales tax</li><li>No deposit up to {DEPOSIT_OVER} guests</li></ul>
 </header>
 <div class="qx-body">
  <div class="qx-main">
   <div class="qx-panel" data-panel="1">
    <h3 class="qx-h"><span>1</span>Who’s coming?</h3>
    <div class="qx-box">
     {stepper('adults', 'Adults', f'${PRICE_ADULT} per person', 10, 200, '🧑')}
     {stepper('kids', 'Kids (3–12)', f'${PRICE_KID} per kid', 0, 200, '🧒')}
     {stepper('under3', 'Under 3', 'Free', 0, 50, '👶')}
    </div>
    <div class="qx-incl"><b>Included for every adult and kid</b><span>2 proteins</span><span>Hibachi fried rice</span><span>Grilled vegetables</span><span>Live chef show</span>
     <p>Choose proteins at the party: {PROTEIN_LIST}.</p></div>
    <h3 class="qx-h"><span>2</span>Upgrades &amp; extras <small>optional</small></h3>
    <div class="qx-box qx-extras">
     {''.join(stepper(n.split()[0].lower(), n, f'+${p} per portion', 0, 200, UP_ICONS.get(n.split()[0].lower(), '')) for n, p in UPGRADES)}
     {''.join(stepper(n.split()[0].lower(), n, f'${p} each', 0, 50, UP_ICONS.get(n.split()[0].lower(), '')) for n, p in APPETIZERS)}
    </div>
   </div>
   <form class="qx-panel qx-form" id="qx-form" data-panel="2" hidden novalidate>
    <h3 class="qx-h"><span>3</span>Where should the chef come?</h3>
    <div class="qx-fields">
     <label>First name *<input name="firstName" autocomplete="given-name" required></label>
     <label>Last name *<input name="lastName" autocomplete="family-name" required></label>
     <label>Mobile phone *<input name="phone" type="tel" autocomplete="tel" inputmode="tel" required></label>
     <label>Email *<input name="email" type="email" autocomplete="email" required></label>
     <label class="full">Party address (street, city, ZIP) *<input name="address" autocomplete="street-address" required placeholder="123 Main St, Marietta, GA 30060"></label>
     <label>Occasion<select name="event"><option value="">Choose…</option>{''.join(f'<option>{ev}</option>' for ev in EVENT_TYPES)}</select></label>
     <label>Food allergies<input name="allergies" placeholder="e.g. shellfish, or none"></label>
    </div>
    <p class="qx-err" data-q-err hidden>Please fill in the fields marked *.</p>
    <p class="qx-privacy">We only use your details to plan your party. No payment is taken online.</p>
   </form>
  </div>
  <aside class="qx-sum" aria-live="polite">
   <p class="qx-sum-k">Your estimate</p>
   <div class="qx-total" data-q-total>$550</div>
   <p class="qx-pp" data-q-pp></p>
   <ul class="qx-lines" data-q-lines></ul>
   <div data-q-slot2>{QX_EDIT}</div>
   <p class="qx-dep" data-q-deposit hidden>Parties over {DEPOSIT_OVER} guests need a deposit. We will confirm the amount with you.</p>
   <p class="qx-fine">Includes the ${TRAVEL_FEE} travel fee (up to {TRAVEL_MILES} miles; +${TRAVEL_PER_MILE}/mile beyond). No sales tax. Gratuity not included. {PAYMENT}.</p>
  </aside>
 </div>
 <div class="qx-done" hidden>
  <div class="qx-done-row"><span data-q-done></span><button type="button" class="qx-editbtn" data-q-edit aria-expanded="false"><span aria-hidden="true">✎</span> Edit quote</button></div>
  <div data-q-slot3></div>
  <div class="qx-upd" data-q-upd hidden><span>Your quote changed. Send the new numbers to the booking form?</span><button type="button" class="btn sm" data-q-update>Update booking details</button></div>
 </div>
 <footer class="qx-bar">
  <div class="qx-prog"><span class="on"></span><span></span><span></span><em data-q-stepname>Step 1 of 3 · Guests</em></div>
  <div class="qx-bar-r"><span class="qx-bar-total" data-q-bartotal></span>
   <button type="button" class="qx-link" data-q-back hidden>← Back</button>
   <button type="button" class="btn" data-q-next>Continue →</button></div>
 </footer>
</div>
<p class="qx-skip"><button type="button" class="qx-link" data-q-skip>Already have a quote? Go straight to the calendar</button></p>
</div></section>
<section id="booking-calendar" class="qx-cal" hidden><div class="wrap">
<div class="qx-calhead"><h2>Pick your date &amp; time</h2><p data-q-calnote>Your details are already filled in. Choose a time, add your email and confirm.</p></div>
<div class="grid g-book">
<div class="acuity"><iframe data-src="{ACUITY}" title="Schedule your hibachi party" width="100%" height="800" frameborder="0" allow="payment"></iframe>
</div>
<div><div class="card"><h3>What happens next</h3><ul class="checks"><li>Pick an available date and time.</li><li>Get your confirmation by email.</li><li>We call or text to confirm details. No payment online.</li></ul></div>
<div class="card" style="margin-top:18px"><h3>Questions first?</h3><p>Email <a href="mailto:{EMAIL}" data-cta="book-email">{EMAIL}</a><br>Call or text <a href="{TEL_HREF}" data-cta="book-call">{TEL_DISPLAY}</a></p><p class="microcopy">We serve {STATE} only.</p></div></div>
</div></div></section>
<noscript><section><div class="wrap"><p class="center">Booking calendar: <a href="{ACUITY}">open the Acuity booking page</a>.</p></div></section></noscript>
<script src="https://embed.acuityscheduling.com/js/embed.js" defer></script>'''
pages['/book/'] = (f'Book a Hibachi Chef at Home: ${PRICE_ADULT}/Adult | Georgia | {BRAND}', f'Book your hibachi chef at home in Georgia online. Adults ${PRICE_ADULT}, kids ${PRICE_KID}, ${EVENT_MIN} minimum, no tax, no deposit up to {DEPOSIT_OVER} guests. Pick your date online in minutes.', bk, [], '/book/')

CHANGED, PAGE_HTML = {}, {}
for path, (title, desc, body, schema, cur) in pages.items():
    out = os.path.join(ROOT, path.strip('/'), 'index.html') if path != '/' else os.path.join(ROOT, 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    new_html = layout(path, title, desc, body, schema, cur)
    old_html = open(out, encoding='utf-8').read() if os.path.exists(out) else ''
    CHANGED[path] = (new_html != old_html)
    PAGE_HTML[path] = new_html
    open(out, 'w', encoding='utf-8').write(new_html)

# ---------- THANK YOU (Acuity redirect target; noindex, no Google Ads code, not in sitemap) ----------
ty = f'''<section class="page-head"><div class="wrap"><h1>Thank you, your hibachi party is booked!</h1><p class="lead">We got your booking. Here is what happens next.</p></div></section>
<section><div class="wrap"><div class="center"><h2>What happens next</h2></div>
<div class="grid g4 steps" style="margin-top:22px">
<div class="step"><h3>Check your email</h3><p>Your booking confirmation is on its way. Look in your spam folder if you don't see it in a few minutes.</p></div>
<div class="step"><h3>We confirm the details</h3><p>We may call or text you from {TEL_DISPLAY} to go over your address, guest count and proteins.</p></div>
<div class="step"><h3>Get ready</h3><p>Set out tables, chairs, plates, utensils and drinks, plus a flat spot for the grill. Have cash ready ({PAYMENT.lower()}) for the total, travel fee and gratuity.</p></div>
<div class="step"><h3>Enjoy the show</h3><p>Your chef arrives, sets up the grill and cooks a live hibachi dinner for your whole party.</p></div>
</div>
<div class="notice" style="margin-top:30px;text-align:center"><h3>Questions or changes?</h3><p>Call or text <a href="{TEL_HREF}" data-cta="thanks-call">{TEL_DISPLAY}</a> or email <a href="mailto:{EMAIL}" data-cta="thanks-email">{EMAIL}</a>.</p>
<p style="margin-top:14px">{call()} &nbsp; <a class="btn ghost" href="/menu/" data-cta="thanks-menu">See the Menu</a></p></div>
</div></section>'''
os.makedirs(os.path.join(ROOT, 'thank-you'), exist_ok=True)
open(os.path.join(ROOT, 'thank-you', 'index.html'), 'w', encoding='utf-8').write(
    layout('/thank-you/', f'Thank You for Booking | {BRAND}', 'Your hibachi party booking is confirmed. Here is what happens next.', ty, noindex='nofollow', tracking=False))

nf = f'<section class="page-head"><div class="wrap"><h1>Page not found</h1><p>Sorry, we can’t find that page.</p><p style="margin-top:20px">{btn("Book Now")} <a class="btn ghost lg" href="/" style="color:#fff!important;border-color:#fff">Back to home</a></p></div></section>'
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
d.text((70, 440), 'hibachiat-house.com  ·  Book online', font=font(30), fill=(230, 214, 196))
lg = Image.open(os.path.join(img_dir, 'logo-600.png')).convert('RGBA').resize((300, 300), Image.LANCZOS)
og.paste(lg, (870, 300), lg)
og.save(os.path.join(img_dir, 'og.jpg'), quality=85)

# ---------- sitemap, robots, headers, llms ----------
# sitemap: lastmod only moves when a page's HTML actually changes; image + video entries for Google
import datetime
from xml.sax.saxutils import escape as xesc
sm_path = os.path.join(ROOT, 'sitemap.xml')
prev = dict(re.findall(r'<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>', open(sm_path).read())) if os.path.exists(sm_path) else {}
today = datetime.date.today().isoformat()
vid_by_name = {v[0]: v for v in VIDEOS}
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">']
for u in pages:
    loc = BASE + u
    if CHANGED.get(u):
        lm = today
    elif prev.get(loc):
        lm = prev[loc]
    else:  # first run: last git commit that touched the page
        f = os.path.join(ROOT, u.strip('/'), 'index.html') if u != '/' else os.path.join(ROOT, 'index.html')
        lm = os.popen(f'git -C "{ROOT}" log -1 --format=%cs -- "{f}"').read().strip() or today
    sm.append(f'<url><loc>{loc}</loc><lastmod>{lm}</lastmod>')
    h = PAGE_HTML[u]
    seen = []
    for src in re.findall(r'<img [^>]*?src="(/assets/img/[^"?]+)', h):
        if src not in seen and 'logo' not in src:
            seen.append(src); sm.append(f'  <image:image><image:loc>{BASE}{src}</image:loc></image:image>')
    vseen = []
    for name in re.findall(r'/assets/video/([a-z0-9-]+)\.mp4', h):
        if name in vid_by_name and name not in vseen:
            vseen.append(name); n, t, d, secs = vid_by_name[name]
            sm.append(f'  <video:video><video:thumbnail_loc>{BASE}/assets/video/{n}-poster.webp</video:thumbnail_loc>'
                      f'<video:title>{xesc(t + " | " + BRAND + " hibachi at home")}</video:title><video:description>{xesc(d)}</video:description>'
                      f'<video:content_loc>{BASE}/assets/video/{n}.mp4</video:content_loc><video:duration>{secs}</video:duration>'
                      f'<video:publication_date>{VIDEO_DATE}</video:publication_date><video:family_friendly>yes</video:family_friendly></video:video>')
    sm.append('</url>')
sm.append('</urlset>')
open(sm_path, 'w').write('\n'.join(sm) + '\n')
open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
open(os.path.join(ROOT, '_redirects'), 'w').write('/quote /book/ 301\n/contact /book/ 301\n/contact-us /book/ 301\n/areas /service-areas/ 301\n')
open(os.path.join(ROOT, '_headers'), 'w').write('/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Strict-Transport-Security: max-age=31536000; includeSubDomains\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n')
all_cities = ', '.join(c for cs in CITIES.values() for c in cs)
open(os.path.join(ROOT, 'llms.txt'), 'w').write(f"""# {BRAND}

> Private hibachi chef catering at home in {STATE}, USA. A hibachi chef brings a propane teppanyaki grill to your home or venue and cooks fried rice, vegetables and proteins live for your guests. Serves {STATE} only.

- Website: {BASE}/
- Online booking (Acuity Scheduling): {BASE}/book/
- Phone (call or text): {TEL_DISPLAY}
- Email: {EMAIL}
- Service area: {all_cities}

## Pages
- Pricing: {PRICE_LINE}; no sales tax; no deposit for {DEPOSIT_OVER} guests or fewer (deposit required over {DEPOSIT_OVER} guests); gratuity not included; cash only; outdoor and indoor hibachi
- Travel fee: {TRAVEL_LINE}
- [Menu]({BASE}/menu/): 2 proteins per adult and per child, chosen from {PROTEIN_LIST}; upgrade proteins {', '.join(n + ' +$' + str(p) for n, p in UPGRADES)}; appetizers {', '.join(n + ' $' + str(p) for n, p in APPETIZERS)}
- [Gallery]({BASE}/gallery/): party videos (onion volcano, fried rice, food toss) and photos
- [How it works]({BASE}/how-it-works/): what the chef brings and what the host provides
- [Service areas]({BASE}/service-areas/): Metro Atlanta, North, Central, East, Coastal and South Georgia
- [FAQ]({BASE}/faq/)
- [Book online]({BASE}/book/)
""")
print('built', len(pages), 'pages')
