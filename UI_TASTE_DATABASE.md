# Shanpar V2 — UI Taste & Component Design System Database

> **Purpose**: This file stores the complete design taste, structural anatomy, styling recipes, and interactive component blueprints of the **Shanpar V2** project. When adapting this aesthetic to other websites or building new sections, reference this exact specification.

---

## 1. Aesthetic DNA & Design Philosophy

- **Style Category**: Swiss Precision Industrial Modernism + Scientific Monograph.
- **Visual Personality**: High-contrast, mathematically structured, calm, authoritative, sterile yet premium.
- **Rhythm & Alternation**: Alternate section backgrounds between pure white (`#ffffff`) and soft paper grey-indigo (`#f5f5fa`). This creates natural breathing rhythm without requiring heavy container boxes or loud dividers.
- **Typography Philosophy**: High-impact condensed sans headlines (`Archivo`), paired with crisp legible body sans (`IBM Plex Sans`), and precise engineering monospace (`IBM Plex Mono`) for all numbers, metrics, tags, and kickers.
- **Micro-Interactions**: Apple/Linear-grade smooth spring-like easing (`cubic-bezier(0.16, 1, 0.3, 1)`), sliding top-gradient indicator lines on cards, diagonal sheen sweep on button hovers, directional scroll reveals, and count-up numbers.

---

## 2. Design Tokens & CSS Variables

```css
:root {
  /* Surface & Base */
  --white: #ffffff;
  --paper: #f5f5fa;         /* Light indigo-grey paper for alternate section bands */
  --ink: #131429;           /* Deep ink dark text & primary dark elements */
  --ink-2: #474961;         /* Secondary body copy, descriptions */
  --ink-3: #8c8ea3;         /* Muted metadata, step numbers, labels */
  --line: #e3e3ee;          /* Hairline dividers, borders */

  /* Brand Accents */
  --indigo: #4335a6;        /* Primary brand accent, kickers, active tabs */
  --indigo-deep: #2b2178;   /* Deep CTA backgrounds, dark accents */
  --blue: #1f86d6;          /* Secondary interactive accent, focus outlines */
  --tint: #ece9fb;          /* Soft violet pill fills, active badges */

  /* Data & Scale Colors */
  --lv1: #ece9fb;
  --lv2: #d3cdf5;
  --lv3: #a99de8;
  --lv4: #6f5fd0;
  --lv5: #4335a6;
  --s1: #5a4bc8;
  --s2: #2f95dd;

  /* Typography Stack */
  --display: "Archivo", "Arial Narrow", "Segoe UI", system-ui, sans-serif;
  --sans: "IBM Plex Sans", "Segoe UI", system-ui, -apple-system, Roboto, Arial, sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, "Cascadia Mono", Consolas, monospace;

  /* Font Scales */
  --fs-xs: 0.8125rem;
  --fs-sm: 0.9375rem;
  --fs-md: 1.0625rem;
  --fs-lg: 1.25rem;
  --fs-h2: clamp(2rem, 1.2rem + 3vw, 4rem);

  /* Layout & Geometry */
  --wrap: 1280px;
  --gutter: clamp(16px, 4vw, 48px);
  --section: clamp(72px, 9vw, 140px);
  --header-h: 80px;
  --radius: 8px;
  --ease: cubic-bezier(0.16, 1, 0.3, 1);
}
```

---

## 3. Core Typography & Micro-Elements

### A. Section Kicker (Mono Tracker with Inline Rule)
The hallmark technical kicker in Shanpar V2:
```html
<p class="kicker">Category Label</p>
```
```css
.kicker {
  font-family: var(--mono);
  font-size: var(--fs-xs);
  letter-spacing: .1em;
  text-transform: uppercase;
  color: var(--indigo);
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 18px;
}

.kicker::before {
  content: "";
  width: 24px;
  height: 2px;
  background: currentColor;
}
```

### B. Standard Section Header (`.sec-head`)
Asymmetrical two-column grid layout (Title vs Lede description):
```html
<div class="sec-head">
  <div data-reveal="fade-left">
    <p class="kicker">Infrastructure</p>
    <h2>Plant II at a glance</h2>
  </div>
  <p data-reveal="fade-right" data-delay="100">
    Our Mujpur site sits 30 km from Vadodara airport, with its own purified water system, steam, compressed air and HEPA-filtered air handling.
  </p>
</div>
```
```css
.sec-head {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
  gap: 24px 80px;
  align-items: end;
  margin-bottom: clamp(40px, 5vw, 80px);
}

.sec-head > p {
  color: var(--ink-2);
  max-width: 52ch;
  line-height: 1.6;
}

@media (max-width: 900px) {
  .sec-head {
    grid-template-columns: minmax(0, 1fr);
    gap: 20px;
  }
}
```

### C. Buttons (Pill Radius + Light Sheen Animation)
```html
<a href="#" class="btn btn-indigo">Explore products <span aria-hidden="true">→</span></a>
<a href="#" class="btn btn-ink">Request a quote</a>
<a href="#" class="btn btn-white">Send an enquiry</a>
<a href="#" class="btn btn-ghost">Request a sample</a>
```
```css
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-height: 52px;
  padding: 0 26px;
  font: 500 var(--fs-sm)/1 var(--sans);
  text-decoration: none;
  cursor: pointer;
  border: 1.5px solid transparent;
  border-radius: 999px;
  position: relative;
  overflow: hidden;
  white-space: nowrap;
  transition: background-color .25s, color .25s, border-color .25s, transform .25s var(--ease), box-shadow .25s;
}

.btn:hover {
  transform: translateY(-2px);
}

/* Light sheen reflection sliding across button on hover */
.btn::after {
  content: "";
  position: absolute;
  top: -50%;
  left: -75%;
  width: 50%;
  height: 200%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, .28), transparent);
  transform: rotate(25deg);
  opacity: 0;
  pointer-events: none;
}

.btn:hover::after {
  opacity: 1;
  animation: btnSheen .75s ease-out;
}

@keyframes btnSheen {
  0% { left: -75%; }
  100% { left: 140%; }
}

.btn span {
  transition: transform .25s var(--ease);
}

.btn:hover span {
  transform: translateX(5px);
}

.btn-indigo { background: var(--indigo); color: var(--white); }
.btn-indigo:hover { background: var(--indigo-deep); box-shadow: 0 8px 24px -4px rgba(43, 33, 120, .5); }

.btn-ink { background: var(--ink); color: var(--white); min-height: 44px; padding: 0 20px; }
.btn-ink:hover { background: var(--indigo); box-shadow: 0 8px 22px -4px rgba(67, 53, 166, .45); }

.btn-white { background: var(--white); color: var(--indigo-deep); }
.btn-white:hover { box-shadow: 0 10px 28px -4px rgba(255, 255, 255, .45), 0 4px 14px rgba(0, 0, 0, .15); }

.btn-ghost { border: 1.5px solid rgba(255, 255, 255, .45); color: var(--white); }
.btn-ghost:hover { background: rgba(255, 255, 255, .16); border-color: var(--white); box-shadow: 0 8px 24px -4px rgba(255, 255, 255, .25); }
```

---

## 4. Animation & Scroll Reveal System

Shanpar V2 features an IntersectionObserver-driven reveal system that works **bidirectionally** (re-animating when scrolled back into view):

```html
<!-- Reveal Types -->
<div data-reveal="fade-up" data-delay="100">...</div>
<div data-reveal="fade-left" data-delay="150">...</div>
<div data-reveal="fade-right" data-delay="200">...</div>
<div data-reveal="zoom-in" data-delay="250">...</div>
<div data-reveal="fade-in">...</div>
```

```css
html.js-ready [data-reveal] {
  opacity: 0;
  transition-property: opacity, transform;
  transition-duration: 0.85s;
  transition-timing-function: cubic-bezier(0.16, 1, 0.3, 1);
  will-change: opacity, transform;
}

html.js-ready [data-reveal="fade-up"] { transform: translateY(45px); }
html.js-ready [data-reveal="fade-left"] { transform: translateX(-50px); }
html.js-ready [data-reveal="fade-right"] { transform: translateX(50px); }
html.js-ready [data-reveal="fade-in"] { transform: scale(0.96); }
html.js-ready [data-reveal="zoom-in"] { transform: scale(0.9); }

html.js-ready [data-reveal].is-revealed {
  opacity: 1;
  transform: translate(0, 0) scale(1);
}

/* Stagger Delays: 50ms - 600ms */
html.js-ready [data-reveal][data-delay="50"]  { transition-delay: 50ms; }
html.js-ready [data-reveal][data-delay="100"] { transition-delay: 100ms; }
html.js-ready [data-reveal][data-delay="150"] { transition-delay: 150ms; }
html.js-ready [data-reveal][data-delay="200"] { transition-delay: 200ms; }
html.js-ready [data-reveal][data-delay="300"] { transition-delay: 300ms; }
html.js-ready [data-reveal][data-delay="400"] { transition-delay: 400ms; }
```

---

## 5. Catalog of Section Blueprints & Components

### Section 1: Hero Carousel with Media Nav & Dynamic Captions
- **Anatomy**: Multi-slide full-width background photo, left-aligned punchy text block, pill buttons, floating glass bottom bar with caption, slide index (`01 / 05`), and active progress line tabs.
```html
<section class="hero" aria-roledescription="carousel">
  <div class="hero-media">
    <figure class="slide is-active" data-caption="Plant II, Mujpur">
      <img src="..." alt="...">
    </figure>
  </div>
  <div class="wrap hero-text">
    <p class="eyebrow" data-reveal="fade-left">Shanpar Industries / Vadodara, India / Est. 1982</p>
    <h1 data-reveal="fade-left" data-delay="100">Mineral salts <span class="h1-accent">made to monograph.</span></h1>
    <p class="hero-lede" data-reveal="fade-up" data-delay="200">Gluconates, citrates, glycinates and 132 more products in BP, IP, USP grades...</p>
    <div class="hero-buttons" data-reveal="fade-up" data-delay="300">
      <a href="products.html" class="btn btn-white">Explore products →</a>
      <a href="contact.html" class="btn btn-ghost">Request a sample</a>
    </div>
  </div>
  <div class="wrap hero-bar" data-reveal="fade-up" data-delay="350">
    <p class="media-caption"><span class="media-count">01 / 05</span> <span class="media-text">Plant II, Mujpur</span></p>
    <div class="media-dots">
      <button role="tab" aria-selected="true"><i></i></button>
      <button role="tab" aria-selected="false"><i></i></button>
    </div>
  </div>
</section>
```

---

### Section 2: High-Density Stats Band (`.facts-band` / `.hero-stats-band`)
- **Anatomy**: Clean horizontal band with hairline divider, 4-column metric list. Numbers count up smoothly on scroll (`[data-count]`).
```html
<section class="facts-band">
  <div class="wrap">
    <dl class="facts" data-reveal="fade-up">
      <div>
        <dt><span data-count="1982">1982</span></dt>
        <dd>Founded in Vadodara</dd>
      </div>
      <div>
        <dt><span data-count="40">40</span><small>+</small></dt>
        <dd>Export countries</dd>
      </div>
      <div>
        <dt><span data-count="135">135</span></dt>
        <dd>Products in catalogue</dd>
      </div>
      <div>
        <dt>11,891<small>m²</small></dt>
        <dd>Total site area</dd>
      </div>
    </dl>
  </div>
</section>
```
```css
.facts {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  padding: 40px 0;
}
.facts dt {
  font-family: var(--display);
  font-size: clamp(2rem, 1.5rem + 2vw, 3.5rem);
  font-weight: 700;
  line-height: 1;
  color: var(--ink);
}
.facts dt small {
  font-family: var(--mono);
  font-size: 0.8rem;
  color: var(--ink-3);
  margin-left: 4px;
}
.facts dd {
  margin-top: 8px;
  font-size: var(--fs-sm);
  color: var(--ink-2);
}
```

---

### Section 3: Infinite Marquee Ticker (`.ticker`)
- **Anatomy**: Subtle infinite horizontal ticker between sections showcasing product or client names with alternating opacity.
```html
<div class="ticker" aria-hidden="true" data-reveal="fade-in">
  <div class="ticker-track">
    <span>Calcium Gluconate</span><span class="o">Zinc Citrate</span>
    <span>Ferrous Bisglycinate</span><span class="o">Magnesium Aspartate</span>
  </div>
</div>
```
```css
.ticker {
  overflow: hidden;
  padding: 16px 0;
  border-block: 1px solid var(--line);
  background: var(--white);
}
.ticker-track {
  display: flex;
  gap: 32px;
  width: max-content;
  animation: ticker 40s linear infinite;
  font-family: var(--mono);
  font-size: var(--fs-sm);
  text-transform: uppercase;
  letter-spacing: .08em;
}
.ticker-track span.o {
  color: var(--ink-3);
}
@keyframes ticker {
  to { transform: translateX(-50%); }
}
```

---

### Section 4: Interactive Category Rows with Left Accent Expansion (`.seg-list`)
- **Anatomy**: Clean horizontal list separated by lines. On hover, a gradient left bar expands (`a::before`), the card gets soft violet background, title slides right, pill tags turn indigo, and arrow zooms!
```html
<section class="section segments-sec">
  <div class="wrap">
    <div class="sec-head">
      <div data-reveal="fade-left"><p class="kicker">Markets</p><h2>Four product lines</h2></div>
      <p data-reveal="fade-right">Each line is made to the grade your market asks for...</p>
    </div>
    <ul class="seg-list">
      <li data-reveal="fade-left" data-delay="100">
        <a href="#">
          <h3>APIs &amp; Nutraceuticals</h3>
          <p>Mineral salts and chelates made to pharmacopoeia monographs.</p>
          <span class="tags"><b>BP</b><b>IP</b><b>USP</b><b>NF</b></span>
          <span class="seg-arrow" aria-hidden="true">→</span>
        </a>
      </li>
    </ul>
  </div>
</section>
```
```css
.seg-list { border-top: 2px solid var(--ink); }
.seg-list li { border-bottom: 1px solid var(--line); }
.seg-list a {
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr) minmax(0, .7fr) 32px;
  gap: 16px 40px;
  align-items: center;
  padding: clamp(24px, 3vw, 40px) 0;
  text-decoration: none;
  position: relative;
  transition: padding .35s var(--ease), background-color .35s var(--ease), box-shadow .35s;
}
.seg-list a::before {
  content: "";
  position: absolute;
  left: 0; top: 0; bottom: 0;
  width: 0;
  background: linear-gradient(180deg, var(--indigo), var(--blue));
  transition: width .35s var(--ease);
}
.seg-list a:hover::before { width: 5px; }
.seg-list a:hover {
  padding-inline: 24px 20px;
  background: #f7f6fd;
  box-shadow: 0 10px 30px -10px rgba(67, 53, 166, .12);
}
.seg-list h3 {
  font-family: var(--display);
  font-weight: 700;
  font-size: clamp(1.6rem, 1rem + 2.4vw, 3.25rem);
  letter-spacing: -0.035em;
  transition: color .3s, transform .35s var(--ease);
}
.seg-list a:hover h3 { color: var(--indigo); transform: translateX(4px); }
.tags b {
  font: 500 var(--fs-xs)/1 var(--mono);
  padding: 8px 12px;
  border: 1px solid var(--ink);
  border-radius: 999px;
  transition: all .25s var(--ease);
}
.seg-list a:hover .tags b {
  background: var(--indigo);
  border-color: var(--indigo);
  color: var(--white);
  transform: translateY(-2px);
}
.seg-arrow {
  font-size: 1.5rem;
  color: var(--indigo);
  transition: transform .35s var(--ease);
}
.seg-list a:hover .seg-arrow {
  transform: translateX(10px) scale(1.15);
}
```

---

### Section 5: Precision Grid Cards with Top Accent Line (`.fam-cards`)
- **Anatomy**: 4-column card grid. Huge Archivo metric/count at top, title pushed to bottom, monospace sub-label. On hover: card lifts (`translateY(-6px)`), top gradient accent line expands (`scaleX(1)`), right arrow fades in.
```html
<ul class="fam-cards">
  <li data-reveal="zoom-in" data-delay="50">
    <a href="#">
      <span class="fc-count">21</span>
      <h3>Citrates</h3>
      <span class="fc-els">B Bi Ca Cu Fe K Mg …</span>
    </a>
  </li>
</ul>
```
```css
.fam-cards {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}
.fam-cards a {
  display: flex;
  flex-direction: column;
  min-height: 168px;
  padding: 22px;
  border-radius: var(--radius);
  background: var(--white);
  border: 1px solid var(--line);
  text-decoration: none;
  position: relative;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(19, 20, 41, 0.03);
  transition: border-color .3s, transform .35s var(--ease), box-shadow .35s var(--ease);
}
.fam-cards a::before {
  content: "";
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 3px;
  background: linear-gradient(90deg, var(--indigo), var(--blue));
  opacity: 0;
  transform: scaleX(0);
  transform-origin: left;
  transition: transform .35s var(--ease), opacity .3s;
}
.fam-cards a::after {
  content: "→";
  position: absolute;
  top: 22px; right: 22px;
  font-size: 1.15rem;
  font-weight: 600;
  color: var(--indigo);
  opacity: 0;
  transform: translateX(-6px);
  transition: transform .3s var(--ease), opacity .25s;
}
.fam-cards a:hover {
  border-color: rgba(34, 45, 101, 0.35);
  transform: translateY(-6px);
  box-shadow: 0 16px 36px -10px rgba(34, 45, 101, 0.14);
}
.fam-cards a:hover::before { opacity: 1; transform: scaleX(1); }
.fam-cards a:hover::after { opacity: 1; transform: translateX(0); }
.fc-count {
  font-family: var(--display);
  font-weight: 700;
  font-size: 2.6rem;
  line-height: 1;
  color: var(--indigo);
  transition: color .3s, transform .35s var(--ease);
}
.fam-cards a:hover .fc-count { color: var(--blue); transform: scale(1.08); }
.fam-cards h3 {
  margin-top: auto;
  padding-top: 18px;
  font-family: var(--display);
  font-weight: 700;
  font-size: 1.25rem;
}
.fc-els {
  margin-top: 6px;
  font-family: var(--mono);
  font-size: .75rem;
  color: var(--ink-3);
}
```

---

### Section 6: Highlighted Hero Certification Cards (`.certs`)
- **Anatomy**: 12-column CSS grid. The first two priority cards span 6 columns each (`.c-big`), filled in solid indigo and deep ink. Subsequent cards span 3 columns each on white with subtle borders.
```html
<ul class="certs">
  <li class="c-big" data-reveal="fade-left">
    <strong>FSSC<br>22000</strong>
    <span>Food safety system certification</span>
  </li>
  <li class="c-big" data-reveal="fade-right">
    <strong>cGMP</strong>
    <span>Schedule M good manufacturing practice</span>
  </li>
  <li data-reveal="fade-up" data-delay="100">
    <strong>US FDA</strong>
    <span>Registered for food exports</span>
  </li>
</ul>
```
```css
.certs {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 12px;
}
.certs li {
  grid-column: span 3;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 24px;
  border-radius: var(--radius);
  background: var(--white);
  border: 1px solid var(--line);
  transition: transform .35s var(--ease), border-color .3s, box-shadow .35s var(--ease);
}
.certs li:hover {
  transform: translateY(-8px);
  border-color: var(--indigo);
  box-shadow: 0 20px 40px -12px rgba(67, 53, 166, 0.18);
}
.certs .c-big {
  grid-column: span 6;
  min-height: 260px;
  background: var(--indigo);
  border-color: var(--indigo);
  color: var(--white);
}
.certs .c-big:nth-child(2) {
  background: var(--ink);
  border-color: var(--ink);
}
.certs .c-big strong {
  font-size: clamp(3rem, 1.6rem + 4vw, 6rem);
  line-height: .9;
  letter-spacing: -0.05em;
}
```

---

### Section 7: Spec Grid Architecture (`.glance-grid`)
- **Anatomy**: Minimalist technical specification matrix with hairline dividing grid. Monospace unit badges inside `<dt>`.
```html
<dl class="glance-grid">
  <div data-reveal="fade-left"><dt>11,891<small>m²</small></dt><dd>Total site area</dd></div>
  <div data-reveal="fade-up"><dt>4,263<small>m²</small></dt><dd>Built-up area</dd></div>
  <div data-reveal="fade-right"><dt>2.0<small>m³/hr</small></dt><dd>Purified water, RO + HSRO + EDI</dd></div>
</dl>
```
```css
.glance-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1px;
  background: var(--line);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  overflow: hidden;
}
.glance-grid > div {
  background: var(--white);
  padding: 32px;
}
.glance-grid dt {
  font-family: var(--display);
  font-size: 2.25rem;
  font-weight: 700;
  color: var(--indigo);
}
.glance-grid dt small {
  font-family: var(--mono);
  font-size: .85rem;
  color: var(--ink-3);
  margin-left: 6px;
}
```

---

### Section 8: Step-by-Step Flow Stages (`.steps`)
- **Anatomy**: 6-column sequential process flow. Clean card containing ratio image, mono pill counter (`Stage 01 of 12`), bold title, and step description.
```html
<ol class="steps">
  <li data-reveal="fade-up" data-delay="50">
    <figure><img src="..." alt="" loading="lazy"></figure>
    <span class="step-no">Stage 01 of 12</span>
    <h3>Raw material</h3>
    <p>Tested raw material and process water enter the reaction.</p>
  </li>
</ol>
```
```css
.steps {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 20px;
}
.steps li {
  display: flex;
  flex-direction: column;
  transition: transform .35s var(--ease);
}
.steps li:hover { transform: translateY(-6px); }
.step-no {
  font-family: var(--mono);
  font-size: var(--fs-xs);
  color: var(--indigo);
  margin-block: 14px 6px;
  text-transform: uppercase;
}
```

---

### Section 9: Client Monogram / Logo Grid (`.clients`)
- **Anatomy**: Uniform grid bordered by hairlines (`border-top`, `border-left`, items have `border-right`, `border-bottom`). Clean, minimalist typography.
```html
<ul class="clients" data-reveal="fade-up">
  <li>Pfizer</li><li>Abbott</li><li>Nestlé</li><li>GSK</li><li>DSM</li>
</ul>
```
```css
.clients {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  border-top: 1px solid var(--line);
  border-left: 1px solid var(--line);
}
.clients li {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 112px;
  padding: 16px;
  border-right: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  font-family: var(--display);
  font-weight: 700;
  font-size: 1.25rem;
  color: var(--ink-2);
  transition: color .2s, background-color .2s;
}
.clients li:hover {
  color: var(--indigo);
  background: var(--paper);
}
```

---

### Section 10: High-Conversion RFQ Contact Module
- **Anatomy**: Two-column layout (`.contact-inner`). Left has direct RFQ form card with monograph pill selectors, two-column field rows (`.fg.two`), trust micro-badges, and submit button. Right has active live factory desk card with pulsing status dot (`.cd-dot`).
```html
<section class="section contact-sec">
  <div class="wrap contact-inner">
    <form class="enquiry rfq-card" id="enquiry-form">
      <div class="rfq-head">
        <span class="rfq-badge">Direct Manufacturer RFQ · Vadodara Plant</span>
        <h2>Request product specifications &amp; quote</h2>
        <p class="rfq-sub">Direct factory response within 24 hours.</p>
      </div>
      <div class="fg two">
        <div class="field-wrap">
          <label>Product name <span class="req">*</span></label>
          <input required placeholder="e.g. Zinc Citrate">
        </div>
        <div class="field-wrap">
          <label>Target Monograph</label>
          <div class="grade-pill-group">
            <button type="button" class="grade-pill is-selected">All</button>
            <button type="button" class="grade-pill">BP</button>
            <button type="button" class="grade-pill">USP</button>
          </div>
        </div>
      </div>
      <!-- Additional fields... -->
      <button type="submit" class="btn btn-indigo">Send enquiry →</button>
    </form>
    
    <aside class="contact-direct cd-card">
      <div class="cd-status"><i class="cd-dot"></i> <span>Direct Factory Desk · Active</span></div>
      <p class="label">Head office &amp; exports</p>
      <a href="mailto:info@shanpar.com" class="cd-link">info@shanpar.com</a>
    </aside>
  </div>
</section>
```

---

### Section 11: Call to Action Banner (`.cta`)
- **Anatomy**: Deep indigo background (`var(--indigo-deep)`), huge Archivo display title, contact specification list on the right, and high-contrast white button.
```html
<section class="cta">
  <div class="wrap cta-inner">
    <h2 data-reveal="fade-left">Tell us the product, grade and quantity.</h2>
    <div class="cta-side" data-reveal="fade-right" data-delay="100">
      <p>Our sales team will get back to you with specifications and pricing.</p>
      <dl>
        <div><dt>Email</dt><dd>info@shanpar.com</dd></div>
        <div><dt>Phone</dt><dd>+91 265 263 8973</dd></div>
      </dl>
      <a href="contact.html" class="btn btn-white">Send an enquiry <span aria-hidden="true">→</span></a>
    </div>
  </div>
</section>
```
```css
.cta {
  background: var(--indigo-deep);
  color: var(--white);
  padding: clamp(72px, 8vw, 120px) 0;
}
.cta-inner {
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr);
  gap: 40px 80px;
  align-items: center;
}
.cta h2 {
  font-family: var(--display);
  font-size: clamp(2.2rem, 1.5rem + 3vw, 4.2rem);
  line-height: 1.05;
  letter-spacing: -0.04em;
}
.cta dl {
  display: flex;
  gap: 24px;
  margin: 24px 0 32px;
  font-family: var(--mono);
  font-size: var(--fs-sm);
}
.cta dt { color: rgba(255, 255, 255, 0.6); }
.cta dd { color: var(--white); font-weight: 500; }
```

---

## 6. How to Replicate This UI Taste for Any New Website

When asked to build or convert a new website/section in this "Shanpar V2" style:

1. **Apply the Color & Token Palette**:
   - Backgrounds: Alternate `#ffffff` and `#f5f5fa`.
   - Core Accent: Deep indigo `#4335a6` with cobalt blue `#1f86d6` for focus and gradients.
   - Text: Pure `#131429` ink for crisp contrast; `#474961` for descriptions.
   - Hairlines: Crisp 1px `#e3e3ee` borders.

2. **Structure Sections with Asymmetrical Headers**:
   - Always lead with `<div class="sec-head">`.
   - Top kicker: `<p class="kicker">Category</p>` with the signature 24px horizontal line prefix.
   - Headline: Bold, tight letter-spaced `Archivo` headline (`letter-spacing: -0.035em`).
   - Lede: Compact max 52ch body description aligned on the right.

3. **Card Micro-Interactions**:
   - Every card must have an 8px radius, white fill, hairline border.
   - On hover: Lift by 6px (`translateY(-6px)`), top horizontal gradient expansion (`::before`), and right arrow reveal (`::after`).

4. **Motion & Scroll Polish**:
   - Tag interactive or section elements with `data-reveal="fade-up"`, `fade-left`, `fade-right`, or `zoom-in`.
   - Add staggered `data-delay="50"`, `100`, `150`, `200` to sibling cards.
   - Add numeric count-up targets with `<span data-count="...">`.

5. **Industrial / Scientific Confidence**:
   - Use monospace tags for certifications, grades, numbers, and technical specs.
   - Integrate stats bands and clean specification grids (`.glance-grid`).
   - Conclude with the signature high-contrast deep indigo CTA banner.
