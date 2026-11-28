# -*- coding: utf-8 -*-
"""Two alternative homepages for client review. The live index.html is untouched.

    python _build/homes.py

  index-option-a.html  Corporate redesign modelled on the Jost Chemical and
                       Global Calcium structure (credentials first, element
                       tiles, technical data, manufacturing, regulatory).
  index-option-b.html  The current homepage design, upgraded with the same
                       positioning and depth.

Only these two files are written. build.py is imported for its product data,
header and footer; its page builders are NOT run, because several generated
pages (about, quality, contact) have since been edited by hand.
"""
import os
from html import escape as esc
from urllib.parse import quote

import build as B
import data as D

OUT = B.OUT
R = ""

# ======================================================================= shared content
# Atomic number and standard atomic weight for every element in the catalogue,
# plus the search term that finds its products on products.html?q=
ELEMENT_INFO = {
    "Ca": (20, "40.078", "calcium"), "Cu": (29, "63.546", "copper"), "Cr": (24, "51.996", "chromium"),
    "Fe": (26, "55.845", "ferr"), "Mg": (12, "24.305", "magnesium"), "Mn": (25, "54.938", "manganese"),
    "K": (19, "39.098", "potassium"), "Se": (34, "78.971", "sel"), "Na": (11, "22.990", "sodium"),
    "V": (23, "50.942", "vanad"), "Zn": (30, "65.38", "zinc"), "Bi": (83, "208.98", "bismuth"),
    "B": (5, "10.81", "boron"), "Cd": (48, "112.41", "cadmium"), "Co": (27, "58.933", "cobalt"),
    "Li": (3, "6.94", "lithium"), "Ni": (28, "58.693", "nickel"), "Sr": (38, "87.62", "strontium"),
    "Ba": (56, "137.33", "barium"), "Mo": (42, "95.95", "molybd"), "Sb": (51, "121.76", "stibo"),
}

# Identity data for the featured products. CAS numbers, formulas and molecular
# weights are standard reference values: confirm each against Shanpar's own
# specification sheets before going live.
TECH = [
    ("Calcium gluconate", "299-28-5", "C<sub>12</sub>H<sub>22</sub>CaO<sub>14</sub>", "430.37",
     "Anhydrous · monohydrate", "Calcium source for tablets, oral solutions and fortified foods."),
    ("Zinc gluconate", "4468-02-4", "C<sub>12</sub>H<sub>22</sub>O<sub>14</sub>Zn", "455.68",
     "Powder", "Zinc source for supplements, lozenges and fortification."),
    ("Ferrous fumarate", "141-01-5", "C<sub>4</sub>H<sub>2</sub>FeO<sub>4</sub>", "169.90",
     "Powder", "High-iron salt for haematinic tablets and fortified foods."),
    ("Magnesium citrate", "3344-18-1", "C<sub>12</sub>H<sub>10</sub>Mg<sub>3</sub>O<sub>14</sub>", "451.11",
     "Anhydrous · hydrated · soluble", "Soluble magnesium for supplements and effervescent products."),
    ("Ferric pyrophosphate", "10058-44-3", "Fe<sub>4</sub>(P<sub>2</sub>O<sub>7</sub>)<sub>3</sub>", "745.21",
     "Soluble · insoluble", "Colour-stable iron for cereals, dairy and infant-food fortification."),
    ("Chromium picolinate", "14639-25-9", "C<sub>18</sub>H<sub>12</sub>CrN<sub>3</sub>O<sub>6</sub>", "418.30",
     "Powder", "Chromium source for nutraceutical capsules and tablets."),
]

# (name, scope, reference, status). Validity dates from the licence list on quality.html.
# GMP / GLP dates are left out: the certificates on file expired 31-03-2026.
CREDENTIALS = [
    ("FSSC 22000", "Food safety system certification", "Plant II, Mujpur", "Valid to 11 Dec 2027"),
    ("cGMP", "Good manufacturing practice, Schedule M", "Recognised GMP manufacturer", "Certified"),
    ("US FDA", "Food facility registration", "Food product export to the USA", "Registered"),
    ("FSSAI", "Central licence", "No. 10714024000269", "Valid to 16 Jun 2029"),
    ("Drug licence", "Manufacture of bulk drugs", "No. G/25/2111", "Valid to 09 Jul 2030"),
    ("SMETA", "Ethical trade audit", "Sedex, 4-pillar", "Approved"),
    ("Halal", "Product certification", "Certificate on request", "Certified"),
    ("Kosher", "Star-K product certification", "Certificate on request", "Certified"),
]

DOCUMENTS = ["Certificate of analysis (CoA)", "Product specification", "Safety data sheet (SDS / MSDS)",
             "Technical data sheet (TDS)", "Drug master file, selected APIs", "Stability data",
             "Allergen, BSE / TSE, GMO and melamine declarations", "Halal and Kosher certificates"]

MARKETS = [
    ("Pharmaceuticals", "APIs and mineral actives made to BP, IP, USP and NF monographs, with DMF support for selected products.",
     ["Calcium gluconate", "Ferrous fumarate", "Sodium stibogluconate"], "products.html?grade=pharma"),
    ("Nutraceuticals", "Mineral salts, amino acid chelates and premixes for tablets, capsules, gummies and powders.",
     ["Magnesium glycinate", "Zinc picolinate", "Chromium picolinate"], "products.html?grade=pharma"),
    ("Food &amp; beverage", "FCC-grade fortificants for cereals, dairy, beverages and clinical nutrition.",
     ["Ferric pyrophosphate", "Ferric sodium edetate", "Calcium citrate malate"], "products.html?grade=pharma"),
    ("Personal care", "Mineral compounds for oral care, skin care and cosmetic formulations.",
     ["Zinc citrate", "Zinc peroxide", "Copper gluconate"], "products.html?q=zinc"),
    ("Speciality &amp; laboratory", "Pure and ACS reagent grades for industrial, analytical and research use.",
     ["Strontium carbonate", "Calcium peroxide", "Bismuth subsalicylate"], "products.html?grade=acs"),
]

N_PHARMA = sum("pharma" in p["grades"] for p in B.PRODUCTS)
N_ACS = sum("acs" in p["grades"] for p in B.PRODUCTS)
N_PREMIX = len(B.CAT_BY_SLUG["mineral-premixes"]["items"])

ICON_CHECK = '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path d="M10 1.5l7 3v5c0 4.3-3 7.7-7 9-4-1.3-7-4.7-7-9v-5l7-3z" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M6.5 10l2.4 2.4L13.8 7.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
ARROW = '<span aria-hidden="true">→</span>'


def utility_bar(cls):
    creds = "".join(f"<li>{c}</li>" for c in ["FSSC 22000", "cGMP", "US FDA registered", "FSSAI", "SMETA", "Halal", "Kosher"])
    return f'''
<div class="ubar {cls}">
  <div class="wrap ubar-inner">
    <ul class="ubar-creds" aria-label="Certifications">{creds}</ul>
    <div class="ubar-contact">
      <a href="tel:+912652638973" class="mono">+91 265 263 8973</a>
      <a href="mailto:info@shanpar.com">info@shanpar.com</a>
      <a href="contact.html" class="ubar-cta">Request a sample</a>
    </div>
  </div>
</div>'''


def slides():
    s = "".join(
        f'<figure class="slide{" is-active" if i == 0 else ""}" data-caption="{esc(cap)}">'
        f'<img src="images/{f}" alt="{esc(alt)}" style="object-position:{pos}"{"" if i == 0 else " loading=\"lazy\""}></figure>'
        for i, (f, cap, alt, pos) in enumerate(D.HERO_SLIDES))
    dots = "".join(f'<button role="tab" aria-selected="{str(i == 0).lower()}" aria-label="Photo {i + 1}"><i></i></button>'
                   for i in range(len(D.HERO_SLIDES)))
    bar = f'''<p class="media-caption" aria-live="polite"><span class="media-count">01 / {len(D.HERO_SLIDES):02d}</span> <span class="media-text">{D.HERO_SLIDES[0][1]}</span></p>
    <div class="media-dots" role="tablist" aria-label="Choose photo">{dots}</div>'''
    return s, bar


def write(filename, title, desc, body_cls, css, header_html, body, footer_html, scripts=("main",)):
    js = "".join(f'<script src="js/{s}.js"></script>\n' for s in scripts)
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="css/style.css">
  <link rel="stylesheet" href="css/{css}">
</head>
<body class="page-home {body_cls}">
{header_html}
<main id="main">
{body}
</main>
{footer_html}
{js}</body>
</html>
'''
    with open(os.path.join(OUT, filename), "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("wrote", filename)


def corporate_header():
    h = B.header(R, "")
    h = h.replace('class="nav-link">Infrastructure</a>', 'class="nav-link">Manufacturing</a>')
    h = h.replace('class="nav-link">Quality</a>', 'class="nav-link">Quality &amp; Regulatory</a>')
    # add a Markets link before Contact
    h = h.replace('<a href="contact.html" class="nav-link">Contact</a>',
                  '<a href="#markets" class="nav-link">Markets</a>\n      <a href="contact.html" class="nav-link">Contact</a>')
    return h


# ======================================================================= OPTION A
def option_a():
    slides_html, bar = slides()

    cred_bar = "".join(f'<li>{ICON_CHECK}<div><strong>{n}</strong><span>{s}</span></div></li>'
                       for n, s, _r, _v in CREDENTIALS[:6])

    els = sorted(B.ELEMENTS.items(), key=lambda kv: (-len(kv[1]), ELEMENT_INFO[kv[0]][0]))
    tiles = []
    for sym, names in els:
        z, w, q = ELEMENT_INFO[sym]
        n = len(names)
        tiles.append(f'''<li><a href="products.html?q={q}" class="et{" et-major" if n >= 8 else ""}">
          <span class="et-z">{z}</span><span class="et-w">{w}</span>
          <span class="et-sym">{sym}</span><span class="et-name">{D.ELEMENT_NAMES[sym]}</span>
          <span class="et-n">{n} product{"s" if n != 1 else ""}</span></a></li>''')
    tiles.append(f'''<li><a href="products/mineral-premixes.html" class="et et-special">
          <span class="et-sym">1%</span><span class="et-name">Mineral premixes</span>
          <span class="et-n">{N_PREMIX} triturations</span></a></li>''')
    tiles.append(f'''<li><a href="products.html?new=1" class="et et-special">
          <span class="et-sym">New</span><span class="et-name">Recent additions</span>
          <span class="et-n">{B.N_NEW} products</span></a></li>''')
    tiles.append('''<li><a href="contact.html" class="et et-cta">
          <span class="et-name">Request a quote or sample</span><span class="et-arrow" aria-hidden="true">→</span></a></li>''')

    lines = [
        ("APIs &amp; nutraceuticals", N_PHARMA, "products in pharma grade", "Mineral salts and chelates made to pharmacopoeia monographs. DMF available for selected APIs.", "BP · IP · USP · NF", "products.html?grade=pharma", "production.jpg"),
        ("Mineral fortifiers", None, "", "Calcium, iron, zinc and magnesium salts made to the Food Chemicals Codex for fortified foods and beverages.", "FCC · Food grade", "products.html?grade=pharma", "hero-blending.jpg"),
        ("Mineral premixes", N_PREMIX, "trace-mineral premixes", "Selenium, chromium, molybdenum and vanadium triturated on maltodextrin, sodium citrate or DCP.", "1% · 0.2% premix", "products/mineral-premixes.html", "sifter.jpg"),
        ("Speciality chemicals", N_ACS, "products in Pure / ACS grade", "Peroxides, strontium, bismuth, nickel and other compounds for industrial and laboratory use.", "Pure · ACS", "products.html?grade=acs", "centrifuge.jpg"),
    ]
    line_cards = "".join(f'''<li><a href="{href}">
        <figure><img src="images/{img}" alt="" loading="lazy"></figure>
        <div class="pl-body"><p class="pl-grade">{grade}</p><h3>{t}</h3><p>{d}</p>
        {f'<p class="pl-count"><strong>{n}</strong> {lbl}</p>' if n else ""}
        <span class="pl-more">View products {ARROW}</span></div></a></li>''' for t, n, lbl, d, grade, href, img in lines)

    fam_chips = "".join(f'<li><a href="products/{c["slug"]}.html">{esc(c["title"])} <small>{len(c["items"])}</small></a></li>' for c in B.CATS)

    tech = "".join(f'''<li class="tc">
        <div class="tc-head"><h3>{n}</h3><span class="tc-grade">Pharma &amp; food grade</span></div>
        <dl class="tc-data">
          <div><dt>CAS no.</dt><dd class="mono">{cas}</dd></div>
          <div><dt>Formula</dt><dd class="mono">{f}</dd></div>
          <div><dt>Mol. weight</dt><dd class="mono">{mw} g/mol</dd></div>
          <div><dt>Forms</dt><dd>{forms}</dd></div>
        </dl>
        <p class="tc-app">{app}</p>
        <p class="tc-docs"><span>CoA</span><span>Spec</span><span>SDS</span><span>TDS</span></p>
        <a href="contact.html?product={quote(n)}" class="tc-link">Request specification {ARROW}</a></li>''' for n, cas, f, mw, forms, app in TECH)

    stages = "".join(f'<li{" class=qc" if name in ("Raw material", "Packing") else ""}><span>{i:02d}</span>{name}</li>'
                     for i, (name, _n, _img) in enumerate(D.PROCESS, 1))

    creds = "".join(f'''<li><div class="cr-top">{ICON_CHECK}<span class="cr-status">{v}</span></div>
        <h3>{n}</h3><p>{s}</p><p class="cr-ref mono">{r}</p></li>''' for n, s, r, v in CREDENTIALS)
    docs = "".join(f"<li>{d}</li>" for d in DOCUMENTS)

    markets = "".join(f'''<li><a href="{href}"><span class="mk-no">{i:02d}</span><h3>{t}</h3><p>{d}</p>
        <ul>{"".join(f"<li>{x}</li>" for x in ex)}</ul><span class="mk-more">Products {ARROW}</span></a></li>'''
                      for i, (t, d, ex, href) in enumerate(MARKETS, 1))

    clients = "".join(f"<li>{esc(c)}</li>" for c in D.CUSTOMERS)

    body = f'''
<section class="hero hero-a" aria-roledescription="carousel" aria-label="Inside Shanpar">
  <div class="hero-media">{slides_html}</div>
  <div class="wrap hero-text">
    <p class="eyebrow">Shanpar Industries Pvt. Ltd. &nbsp;·&nbsp; Vadodara, India &nbsp;·&nbsp; Since 1982</p>
    <h1>High-purity mineral salts, manufactured to global pharmacopoeia standards.</h1>
    <p class="hero-lede">An FSSC 22000-certified, cGMP manufacturer of mineral salts, amino acid chelates and trace-mineral premixes for pharmaceutical, nutraceutical and food companies in more than 40 countries.</p>
    <div class="hero-buttons">
      <a href="products.html" class="btn btn-white">Explore {B.N_PRODUCTS} products {ARROW}</a>
      <a href="contact.html" class="btn btn-ghost">Request a quote or sample</a>
    </div>
  </div>
  <div class="wrap hero-bar">{bar}</div>
</section>

<section class="a-credbar" aria-label="Certifications">
  <div class="wrap"><ul>{cred_bar}</ul></div>
</section>

<section class="a-intro">
  <div class="wrap a-intro-inner">
    <div class="a-intro-text" data-reveal="fade-up">
      <p class="kicker">Who we are</p>
      <h2>Four decades of mineral chemistry, built for regulated markets.</h2>
      <p class="a-lead">Shanpar Industries manufactures high-purity mineral salts, chelates, premixes and speciality chemicals for the pharmaceutical, nutraceutical, food and cosmetic industries. We began in 1982 as a mineral gluconate manufacturer in Vadodara. Today our products are made to BP, IP, USP, NF, FCC and ACS specifications and are accepted by multinational customers worldwide.</p>
      <p>Every batch is made in our own plants, tested by an independent quality unit and supplied with the documentation regulated customers need.</p>
      <a href="about.html" class="text-link">Company profile</a>
    </div>
    <dl class="a-stats" data-reveal="fade-up">
      <div><dt>1982</dt><dd>Established in Vadodara, India</dd></div>
      <div><dt><span data-count="40">40</span>+</dt><dd>Export countries</dd></div>
      <div><dt><span data-count="{B.N_PRODUCTS}">{B.N_PRODUCTS}</span></dt><dd>Products in the catalogue</dd></div>
      <div><dt><span data-count="{B.N_ELEMENTS}">{B.N_ELEMENTS}</span></dt><dd>Elements we work with</dd></div>
      <div><dt>2</dt><dd>Manufacturing plants</dd></div>
      <div><dt>11,891<small>m²</small></dt><dd>Plant II site, built to ICH Q7A</dd></div>
    </dl>
  </div>
</section>

<section class="a-sec a-elements" id="products">
  <div class="wrap">
    <div class="a-head">
      <div><p class="kicker">Products by element</p><h2>Mineral compounds across {B.N_ELEMENTS} elements.</h2></div>
      <p>Salts, chelates and premixes of calcium, magnesium, zinc, iron and {B.N_ELEMENTS - 4} more elements. Select an element to see every product we make with it.</p>
    </div>
    <ul class="et-grid">{"".join(tiles)}</ul>
  </div>
</section>

<section class="a-sec a-lines">
  <div class="wrap">
    <div class="a-head">
      <div><p class="kicker">Product lines</p><h2>Four lines, one quality system.</h2></div>
      <p>Each line is made to the grade your market requires, from pharmacopoeia monographs to the Food Chemicals Codex and analytical reagent specifications.</p>
    </div>
    <ul class="pl-grid">{line_cards}</ul>
    <div class="fam-row"><p class="label">Browse by chemical family</p><ul>{fam_chips}</ul></div>
  </div>
</section>

<section class="a-sec a-tech">
  <div class="wrap">
    <div class="a-head">
      <div><p class="kicker">Technical data</p><h2>Specification-ready product information.</h2></div>
      <p>Every product is supplied with full identity data and documentation. A selection from the catalogue:</p>
    </div>
    <ul class="tc-grid">{tech}</ul>
    <p class="tc-foot">Grades follow the applicable BP, IP, USP, NF or FCC monograph for each product. <a href="products.html" class="text-link">Full catalogue</a></p>
  </div>
</section>

<section class="a-sec a-mfg" id="manufacturing">
  <div class="wrap">
    <div class="a-mfg-top">
      <figure class="a-mfg-photo"><img src="images/plant-exterior.jpg" alt="Shanpar Plant II building at Mujpur, Vadodara" loading="lazy" style="object-position:62% 50%"><figcaption>Plant II, Mujpur · in operation since 2016</figcaption></figure>
      <div class="a-mfg-text">
        <p class="kicker">Manufacturing</p>
        <h2>A plant designed to ICH Q7A.</h2>
        <p>Plant II at Mujpur was built to FSSAI, FSSC 22000, cGMP and ICH Q7A guidelines. Material moves in one direction through the plant, with separate entries for people and materials, HEPA-filtered air wherever product is exposed, and a validated purified-water system.</p>
        <dl class="a-mfg-facts">
          <div><dt>4,263<small>m²</small></dt><dd>Built-up area</dd></div>
          <div><dt>2.0<small>m³/hr</small></dt><dd>Purified water, RO + HSRO + EDI</dd></div>
          <div><dt>HEPA</dt><dd>Drying, blending and packing areas</dd></div>
          <div><dt>2 × 2,000<small>kg/hr</small></dt><dd>Steam for indirect heating</dd></div>
        </dl>
        <a href="infrastructure.html" class="text-link">Manufacturing and infrastructure</a>
      </div>
    </div>
    <div class="a-flow">
      <p class="label">12-stage controlled process · <span class="qc-key">QC release point</span></p>
      <ol>{stages}</ol>
    </div>
    <ul class="a-caps">
      <li><h3>Custom particle size</h3><p>Powders and granules milled and sifted to your mesh or particle-size target.</p></li>
      <li><h3>Custom grades</h3><p>Our technical team develops grades to customer specifications, including new salts and chelates.</p></li>
      <li><h3>Trace-mineral premixes</h3><p>Microgram-level minerals diluted evenly on maltodextrin, sodium citrate or DCP.</p></li>
      <li><h3>Scale and consistency</h3><p>Validated processes and annual product review keep lot-to-lot quality consistent.</p></li>
    </ul>
  </div>
</section>

<section class="a-sec a-quality" id="quality">
  <div class="wrap">
    <div class="a-head a-head-inv">
      <div><p class="kicker">Quality &amp; regulatory</p><h2>Certified, inspected and documented.</h2></div>
      <p>Our plants are inspected by national and international health agencies and audited by our customers. Every procedure follows FSSC 22000 and cGMP, and products are made under a HACCP programme.</p>
    </div>
    <ul class="cr-grid">{creds}</ul>
    <div class="a-q-cols">
      <div>
        <p class="label">Compendial grades</p>
        <ul class="a-comp"><li>BP</li><li>IP</li><li>USP</li><li>NF</li><li>FCC</li><li>ACS</li></ul>
        <p class="label">Our products are</p>
        <ul class="a-free"><li>Allergen free</li><li>BSE / TSE free</li><li>GMO free</li><li>Melamine free</li></ul>
      </div>
      <div>
        <p class="label">Documentation we supply</p>
        <ul class="a-docs">{docs}</ul>
      </div>
      <div class="a-qunit">
        <p class="label">Quality unit</p>
        <p class="a-qbig">21</p>
        <p>QA and QC staff working independently of production, with an in-house analytical laboratory, a separate microbiology section and annual stability studies.</p>
        <a href="quality.html" class="text-link">Quality systems</a>
      </div>
    </div>
  </div>
</section>

<section class="a-sec a-markets" id="markets">
  <div class="wrap">
    <div class="a-head">
      <div><p class="kicker">Markets</p><h2>Serving regulated industries.</h2></div>
      <p>Our products go into medicines, supplements, fortified foods and cosmetics made by leading brands.</p>
    </div>
    <ul class="mk-grid">{markets}</ul>
  </div>
</section>

<section class="a-sec a-global">
  <div class="wrap a-global-inner">
    <div>
      <p class="kicker">Global presence</p>
      <h2>Supplying more than 40 countries.</h2>
      <p>Multinational and leading Indian pharmaceutical, nutrition and food companies buy from Shanpar. We supply worldwide from Vadodara, with a sales office in Mumbai and a distributor in the USA.</p>
      <ul class="a-locs">
        <li><span class="label">Head office &amp; Plant I</span><strong>Makarpura, Vadodara</strong></li>
        <li><span class="label">Plant II</span><strong>Mujpur, Vadodara</strong></li>
        <li><span class="label">Sales office</span><strong>Mumbai</strong></li>
        <li><span class="label">USA distributor</span><strong>Canton Chem, Inc., Maryland</strong></li>
      </ul>
    </div>
    <div>
      <p class="label">Customers include</p>
      <ul class="a-clients">{clients}</ul>
    </div>
  </div>
</section>

<section class="a-cta">
  <div class="wrap a-cta-inner">
    <div>
      <p class="kicker">Enquiries</p>
      <h2>Request a quote, sample or specification.</h2>
      <p>Tell us the product, grade and quantity. Our sales team replies with specifications, documentation and pricing.</p>
    </div>
    <div class="a-cta-side">
      <a href="contact.html" class="btn btn-white">Send an enquiry {ARROW}</a>
      <dl>
        <div><dt>Email</dt><dd>info@shanpar.com</dd></div>
        <div><dt>India</dt><dd class="mono">+91 265 263 8973</dd></div>
        <div><dt>USA</dt><dd class="mono">+1 410 531 5671</dd></div>
      </dl>
    </div>
  </div>
</section>'''

    write("index-option-a.html",
          "Shanpar Industries | High-Purity Mineral Salts Manufacturer since 1982",
          f"Shanpar Industries is an FSSC 22000-certified, cGMP manufacturer of {B.N_PRODUCTS} mineral salts, chelates and premixes in BP, IP, USP, NF, FCC and ACS grades, exporting to 40+ countries.",
          "home-a", "home-a.css", utility_bar("ubar-a") + corporate_header(), body, B.footer(R))


# ======================================================================= OPTION B
def option_b():
    slides_html, bar = slides()
    ticker_names = ["Calcium Gluconate", "Zinc Citrate", "Ferrous Bisglycinate", "Magnesium Aspartate",
                    "Sodium Selenite", "Chromium Picolinate", "Copper Gluconate", "Ferric Pyrophosphate"]
    tick = "".join(f'<span{" class=o" if i % 2 else ""}>{n}</span>' for i, n in enumerate(ticker_names))
    photo_steps = [s for s in D.PROCESS if s[2]][:6]
    step_no = {s[0]: i + 1 for i, s in enumerate(D.PROCESS)}
    steps = "".join(f'''<li>
        <figure><img src="images/{img}" alt="" loading="lazy"></figure>
        <span class="step-no">Stage {step_no[name]:02d} of 12</span>
        <h3>{name}</h3><p>{note}</p></li>''' for name, note, img in photo_steps)
    lines = [
        ("APIs &amp; Nutraceuticals", "Mineral salts and chelates made to pharmacopoeia monographs. DMF available for selected products.", ["BP", "IP", "USP", "NF"], "products.html?grade=pharma"),
        ("Mineral Fortifiers", "Calcium, iron, zinc and magnesium salts for fortified foods and beverages.", ["FCC", "Food grade"], "products.html?grade=pharma"),
        ("Mineral Premixes", "Trace-mineral triturations such as sodium selenite 1% in maltodextrin and chromium 0.2%.", ["1% premix", "0.2% premix"], "products/mineral-premixes.html"),
        ("Speciality Chemicals", "Peroxides, strontium, bismuth, vanadium and other compounds for industrial and lab use.", ["Pure", "ACS"], "products.html?grade=acs"),
    ]
    seg = "".join(f'''<li><a href="{href}">
        <h3>{t}</h3><p>{d}</p><span class="tags">{"".join(f"<b>{x}</b>" for x in tags)}</span>
        <span class="seg-arrow" aria-hidden="true">→</span></a></li>''' for t, d, tags, href in lines)

    lic = "".join(f'''<li><span class="bl-name">{n}</span><span class="bl-scope">{s}</span>
        <span class="bl-ref mono">{r}</span><span class="bl-status">{v}</span></li>''' for n, s, r, v in CREDENTIALS)

    tech = "".join(f'''<li>
        <div class="bt-sym" aria-hidden="true">{B.elements_of(n)[0]}</div>
        <h3>{n}</h3>
        <dl><div><dt>CAS</dt><dd class="mono">{cas}</dd></div><div><dt>Formula</dt><dd class="mono">{f}</dd></div>
        <div><dt>MW</dt><dd class="mono">{mw}</dd></div><div><dt>Forms</dt><dd>{forms}</dd></div></dl>
        <a href="contact.html?product={quote(n)}" class="text-link">Request spec sheet</a></li>''' for n, cas, f, mw, forms, _a in TECH)

    markets = "".join(f'''<li><a href="{href}"><span class="bm-no">{i:02d}</span><h3>{t}</h3><p>{d}</p>
        <span class="bm-ex">{" · ".join(ex)}</span></a></li>''' for i, (t, d, ex, href) in enumerate(MARKETS, 1))

    hero_creds = "".join(f"<li>{c}</li>" for c in ["FSSC 22000", "cGMP", "US FDA registered", "ICH Q7A plant", "Halal · Kosher"])

    body = f'''
<section class="hero hero-b" aria-roledescription="carousel" aria-label="Inside Shanpar">
  <div class="hero-media">{slides_html}</div>
  <div class="wrap hero-text">
    <p class="eyebrow">Shanpar Industries &nbsp;/&nbsp; Vadodara, India &nbsp;/&nbsp; Est. 1982</p>
    <h1>Mineral salts <span class="h1-accent">for the world’s regulated markets.</span></h1>
    <p class="hero-lede">An FSSC 22000-certified, cGMP manufacturer of {B.N_PRODUCTS} mineral salts, chelates and premixes in BP, IP, USP, NF, FCC and ACS grades, trusted by pharmaceutical, nutrition and food brands in over 40 countries.</p>
    <div class="hero-buttons">
      <a href="products.html" class="btn btn-white">Explore products <span aria-hidden="true">→</span></a>
      <a href="contact.html" class="btn btn-ghost">Request a quote or sample</a>
    </div>
    <ul class="hero-creds" aria-label="Certifications">{hero_creds}</ul>
  </div>
  <div class="wrap hero-bar">{bar}</div>
</section>

<section class="hero-stats-band">
  <div class="wrap">
    <dl class="hero-stats">
      <div><dt>1982</dt><dd>Founded in Vadodara</dd></div>
      <div><dt><span data-count="40">40</span>+</dt><dd>Export countries</dd></div>
      <div><dt><span data-count="{B.N_PRODUCTS}">{B.N_PRODUCTS}</span></dt><dd>Products in the catalogue</dd></div>
      <div><dt><span data-count="{B.N_ELEMENTS}">{B.N_ELEMENTS}</span></dt><dd>Elements we work with</dd></div>
    </dl>
  </div>
</section>

<div class="ticker" aria-hidden="true"><div class="ticker-track">{tick}{tick}</div></div>

<section class="section b-profile">
  <div class="wrap">
    <p class="kicker">Corporate profile</p>
    <p class="statement">Since 1982, Shanpar has manufactured <em>high-purity mineral salts</em> for pharmaceutical, nutraceutical, food and cosmetic companies. Today our products are accepted by multinational customers in more than 40 countries.</p>
    <div class="b-pillars">
      <article data-reveal="fade-up"><span class="bp-no">01</span><h3>Manufacturing</h3><p>Two plants in Vadodara. Plant II was built to FSSC 22000, cGMP and ICH Q7A guidelines, with unidirectional flow and HEPA-filtered processing areas.</p><a href="infrastructure.html" class="text-link">Our plants</a></article>
      <article data-reveal="fade-up" data-delay="100"><span class="bp-no">02</span><h3>Quality</h3><p>A 21-person quality unit, independent of production, releases every batch against BP, IP, USP, NF, FCC or ACS specifications.</p><a href="quality.html" class="text-link">Quality systems</a></article>
      <article data-reveal="fade-up" data-delay="150"><span class="bp-no">03</span><h3>Global supply</h3><p>Customers in more than 40 countries, a sales office in Mumbai and a US distributor, with the documentation regulated buyers need.</p><a href="contact.html" class="text-link">Contact sales</a></article>
    </div>
  </div>
</section>

<section class="section b-quality">
  <div class="wrap">
    {B.sec_head("Quality &amp; regulatory", "Certified, inspected, documented", "Our plants are inspected by national and international health agencies and audited by our customers. Licence numbers and validity are shown below; certificates are available on request.")}
    <ul class="certs">
      <li class="c-big"><strong>FSSC<br>22000</strong><span>Food safety system certification</span></li>
      <li class="c-big"><strong>cGMP</strong><span>Schedule M good manufacturing practice</span></li>
    </ul>
    <div class="b-reg">
      <div class="b-lic">
        <p class="label">Licences &amp; certificates</p>
        <ul>{lic}</ul>
      </div>
      <div class="b-docs">
        <p class="label">Documentation available</p>
        <ul>{"".join(f"<li>{d}</li>" for d in DOCUMENTS)}</ul>
        <p class="label">Compendial grades</p>
        <p class="b-comp"><b>BP</b><b>IP</b><b>USP</b><b>NF</b><b>FCC</b><b>ACS</b></p>
      </div>
    </div>
    <a href="quality.html" class="text-link">Quality systems and licences</a>
  </div>
</section>

<section class="section process">
  <div class="wrap">
    {B.sec_head("Manufacturing", "Plant II, built to ICH Q7A", "Six of the twelve stages in our general process flow, photographed on the shop floor. Material moves one way through the plant, with separate entries for people and materials, and nothing is packed until QC releases the batch.")}
    <ol class="steps">{steps}</ol>
    <dl class="glance-grid b-glance">
      <div><dt>11,891<small>m²</small></dt><dd>Total site area</dd></div>
      <div><dt>4,263<small>m²</small></dt><dd>Built-up area</dd></div>
      <div><dt>2.0<small>m³/hr</small></dt><dd>Purified water, RO + HSRO + EDI</dd></div>
      <div><dt>2 × 2,000<small>kg/hr</small></dt><dd>Boiler capacity for indirect heating</dd></div>
      <div><dt>250<small>kVA</small></dt><dd>HT power, continuous process licence</dd></div>
      <div><dt>HEPA</dt><dd>Terminal filters in drying, blending and packing areas</dd></div>
    </dl>
    <a href="infrastructure.html" class="text-link steps-link">See all 12 stages and our utilities</a>
  </div>
</section>

<section class="section elements" id="elements">
  <div class="wrap">
    {B.sec_head("Product range", "Our periodic table", f"We supply salts, chelates and premixes of {B.N_ELEMENTS} elements. The darker the tile, the more products we make with it. Select an element to see the full list.")}
    <div class="ptable" id="ptable"><div class="ptable-panel" id="ptable-panel" aria-live="polite"></div></div>
    <div class="ptable-legend">
      <span class="label">Products per element</span>
      <ol><li><i class="lv1"></i>1</li><li><i class="lv2"></i>2–3</li><li><i class="lv3"></i>4–7</li><li><i class="lv4"></i>8–14</li><li><i class="lv5"></i>15+</li></ol>
      <a href="products.html" class="text-link">Full catalogue</a>
    </div>
  </div>
</section>

<section class="section segments-sec">
  <div class="wrap">
    {B.sec_head("Product lines", "Four product lines", "Each line is made to the grade your market asks for, from pharmacopoeia monographs to food chemical codex and analytical reagent specs.")}
    <ul class="seg-list">{seg}</ul>
  </div>
</section>

<section class="section b-tech">
  <div class="wrap">
    {B.sec_head("Technical data", "Specification-ready", "Every product page carries identity data, grades and the documents we supply. A few of our most requested products:")}
    <ul class="b-tech-grid">{tech}</ul>
  </div>
</section>

<section class="section b-markets" id="markets">
  <div class="wrap">
    {B.sec_head("Markets", "Where our minerals go", "Medicines, supplements, fortified foods and cosmetics made by leading brands.")}
    <ul class="b-mk">{markets}</ul>
  </div>
</section>

<section class="section customers b-global">
  <div class="wrap">
    {B.sec_head("Global presence", "Supplying global brands in 40+ countries", "Multinational and leading Indian companies in pharma, nutrition and food buy from us. We ship worldwide from Vadodara, with a sales office in Mumbai and a distributor in the USA.")}
    <ul class="b-locs">
      <li><span class="label">Head office &amp; Plant I</span>Makarpura, Vadodara</li>
      <li><span class="label">Plant II</span>Mujpur, Vadodara</li>
      <li><span class="label">Sales office</span>Mumbai</li>
      <li><span class="label">USA distributor</span>Canton Chem, Inc.</li>
    </ul>
    {B.cust_list(D.CUSTOMERS)}
  </div>
</section>
{B.cta(R)}'''

    write("index-option-b.html",
          "Shanpar Industries | Mineral Salts & Speciality Chemicals since 1982",
          f"Shanpar Industries, Vadodara: {B.N_PRODUCTS} mineral salts, chelates and premixes in BP, IP, USP, NF, FCC and ACS grades. FSSC 22000 and cGMP certified. Exporting to 40+ countries since 1982.",
          "home-b", "home-b.css", utility_bar("ubar-b") + B.header(R, ""), body, B.footer(R),
          scripts=("catalogue", "main"))


def main():
    option_a()
    option_b()


if __name__ == "__main__":
    main()
