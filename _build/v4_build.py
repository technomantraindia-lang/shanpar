# -*- coding: utf-8 -*-
"""V4 assets: product search data, processed photos and the world map.

    python _build/v4_build.py [path/to/land-110m.json]

1. Reads ../new doc/ShanPar_ProductList_FInal.xlsx (the client's product list)
   and writes js/v4-products.js plus _build/v4-cas-to-confirm.csv, the list of
   CAS entries that are missing or invalid and show as "TBC" on the site.
2. Colour-corrects and crops the plant photos into images/v4/.
3. If a world-atlas land-110m.json path is given, draws images/v4/world-dots.svg.

The homepage itself (index-v4.html) is hand-written; this script only makes data.
"""
import csv, json, os, re, sys, zipfile
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
ROOT = os.path.dirname(SITE)
XLSX = os.path.join(ROOT, "new doc", "ShanPar_ProductList_FInal.xlsx")
PHOTOS = [os.path.join(ROOT, "WhatsApp Unknown 2026-11-07 at 11.03.47"),
          os.path.join(ROOT, "WhatsApp Unknown 2026-11-07 at 11.03.49")]

# ======================================================================= products
def read_xlsx(path):
    z = zipfile.ZipFile(path)
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        x = z.read("xl/sharedStrings.xml").decode("utf8")
        for si in re.findall(r"<si>.*?</si>", x, re.S):
            ss.append("".join(re.findall(r"<t[^>]*>([^<]*)</t>", si)))
    x = z.read("xl/worksheets/sheet1.xml").decode("utf8")
    rows = []
    for r in re.findall(r"<row [^>]*>(.*?)</row>", x, re.S):
        d = {}
        for attrs, inner in re.findall(r"<c ([^>]*?)(?:/>|>(.*?)</c>)", r, re.S):
            col = re.search(r'r="([A-Z]+)', attrs).group(1)
            v = re.search(r"<v>([^<]*)</v>", inner or "")
            val = v.group(1) if v else "".join(re.findall(r"<t[^>]*>([^<]*)</t>", inner or ""))
            if 't="s"' in attrs and val:
                val = ss[int(val)]
            d[col] = val.replace("&amp;", "&").strip()
        rows.append(d)
    return rows

GRADE_RE = re.compile(r"(?<![A-Za-z])(BPC|BP|EP|USP|NF|IP|FCC|ACS|TECH|IH|Ph\.? ?Eur)(?![A-Za-z])")
TYPOS = {"Caclium": "Calcium", "EPUSP": "EP/USP", "EP/BPUSP": "EP/BP/USP", "Lycinate": "Lysinate",
         "Triturats": "Triturates", "Glucorate": "Glucarate"}

def clean_name(raw):
    n = raw
    for a, b in TYPOS.items():
        n = n.replace(a, b)
    grades = []
    for g in GRADE_RE.findall(n):
        g = "EP" if g.lower().startswith("ph") else g
        if g not in grades:
            grades.append(g)
    name = GRADE_RE.sub("", n)
    name = re.sub(r"\bE\d{3}\b", "", name)                 # E-numbers such as E579
    name = re.sub(r"\(\s*\)", "", name)
    name = re.sub(r"\s*/\s*(/\s*)+", " / ", name)
    name = re.sub(r"\s+", " ", name).strip(" /,")
    name = re.sub(r"[\s/-]+$", "", name)
    name = re.sub(r"\s+/\s+", " / ", name)
    name = name.replace("( ", "(").replace(" )", ")")
    name = re.sub(r"\s*,\s*", ", ", name)                   # "Oxide , Granular" -> "Oxide, Granular"
    name = re.sub(r"\s*/\s*", "/", name)                     # consistent slashes
    name = re.sub(r"\bAnhy\b\.?", "Anhydrous", name)
    name = re.sub(r"\bMono\b", "Monohydrate", name)
    return name.strip(" /"), grades

CAS_TOKEN = re.compile(r"\b\d{2,7}-\d{2}-\d\b")

def cas_ok(token):
    a, b, c = token.split("-")
    digits = (a + b)[::-1]
    return sum((i + 1) * int(x) for i, x in enumerate(digits)) % 10 == int(c)

# Entries whose CAS is shared with a different substance in the sheet, or otherwise
# known to be wrong: shown as TBC until the client confirms.
CAS_FORCE_TBC = {"Chromium Propionate", "Zinc Selenate", "Magnesium Malate", "Manganese Malate",
                 "Copper Malate Trihydrate", "Magnesium Maleate"}

def parse_cas(raw, name):
    raw = (raw or "").strip()
    tokens = CAS_TOKEN.findall(raw)
    leftovers = re.sub(r"\([^)]*\)", "", CAS_TOKEN.sub("", raw))
    junk = re.search(r"\d", leftovers)                     # HS codes, EC numbers, malformed digits
    if not tokens or junk or not all(cas_ok(t) for t in tokens) or name in CAS_FORCE_TBC:
        return ""
    out = []
    for t in tokens:
        if t not in out:
            out.append(t)
    return ", ".join(out)

FAMILIES = [  # (slug, title, keywords) matched in order
    ("premixes", "Mineral premixes & triturates", ["triturat", "premix", "maltodextrin", " dcp", "di calcium phosphate", "% in "]),
    ("edetates", "Edetates (EDTA)", ["edetate", "edta"]),
    ("aspartates", "Aspartates", ["aspartate"]),
    ("chelates", "Glycinates & amino acid chelates", ["glycinate", "glycine", "lysinate", "chelate", "picolinate", "glutamate"]),
    ("citrates", "Citrates", ["citrate"]),
    ("gluconates", "Gluconates", ["gluconate", "glubionate", "gluconic"]),
    ("lactates", "Lactates", ["lactate", "lactobionate"]),
    ("fumarates", "Fumarates", ["fumarate", "fumaric"]),
    ("malates", "Malates & maleates", ["malate", "maleate"]),
    ("orotates", "Orotates", ["orotate"]),
    ("succinates", "Succinates", ["succinate"]),
    ("phosphates", "Phosphates & pyrophosphates", ["phosphate"]),
    ("sulfates", "Sulfates", ["sulfate", "sulphate"]),
    ("saccharates", "Saccharates & glucarates", ["saccharate", "glucarate"]),
    ("peroxides", "Peroxides", ["peroxide"]),
    ("preservatives", "Benzoates, propionates & sorbates", ["benzoate", "propionate", "sorbate", "benzoic"]),
    ("acetates", "Acetates & ascorbates", ["acetate", "ascorbate"]),
    ("carbonates", "Carbonates, oxides & hydroxides", ["carbonate", "oxide", "hydroxide"]),
    ("halides", "Chlorides, bromides & fluorides", ["chloride", "bromide", "fluoride", "iodide", "iodate", "iodoform"]),
    ("levulinates", "Levulinates & pidolates", ["levulin", "pidolate"]),
    ("adipates", "Adipates, tartrates & formates", ["adipate", "adipic", "tartrate", "formate", "oxalate"]),
    ("selenium", "Selenium compounds", ["selen"]),
    ("stearates", "Stearates & silicates", ["stearate", "silicate"]),
    ("acids", "Organic acids", [" acid", "lactone"]),
    ("other", "Other speciality compounds", []),
]

ELEMENTS = [  # (symbol, name, keywords)
    ("Ca", "Calcium", ["calcium"]), ("Mg", "Magnesium", ["magnesium"]), ("Zn", "Zinc", ["zinc"]),
    ("Fe", "Iron", ["ferric", "ferrous", "ferro ", "iron"]), ("K", "Potassium", ["potassium"]),
    ("Na", "Sodium", ["sodium"]), ("Cu", "Copper", ["copper"]), ("Mn", "Manganese", ["manganese"]),
    ("Se", "Selenium", ["selen"]), ("Cr", "Chromium", ["chromium"]), ("Sr", "Strontium", ["strontium"]),
    ("Mo", "Molybdenum", ["molybd"]), ("V", "Vanadium", ["vanad"]), ("Bi", "Bismuth", ["bismuth"]),
    ("Co", "Cobalt", ["cobalt"]), ("Ni", "Nickel", ["nickel"]), ("Li", "Lithium", ["lithium"]),
    ("B", "Boron", ["boron", "boro ", "borate"]), ("Ba", "Barium", ["barium"]), ("Cd", "Cadmium", ["cadmium"]),
    ("Al", "Aluminium", ["aluminum", "aluminium"]), ("Sb", "Antimony", ["stibo", "antimony"]),
    ("I", "Iodine", ["iodo", "iodide", "iodate"]),
]

def slug(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")

def build_products():
    rows = read_xlsx(XLSX)
    head = None
    products, seen, tbc = [], set(), []
    for r in rows:
        if r.get("B") == "ProductName":
            head = True
            continue
        if not head or not r.get("B"):
            continue
        raw = r["B"]
        name, grades = clean_name(raw)
        key = re.sub(r"[^a-z0-9]", "", name.lower())
        if key in seen:
            continue
        seen.add(key)
        cas = parse_cas(r.get("C", ""), name)
        if not cas:
            tbc.append((r.get("A", ""), raw, r.get("C", "")))
        low = " " + raw.lower() + " "
        fam = next((s for s, _t, words in FAMILIES if any(w in low for w in words)), "other")
        els = [sym for sym, _n, words in ELEMENTS if any(w in low for w in words)]
        cat = r.get("D", "").lower()
        markets = [m for m, w in (("pharma", "pharma"), ("food", "food"), ("speciality", "special"), ("feed", "feed")) if w in cat]
        pds = r.get("G", "").lower()
        pds = "review" if "software" in pds else ("none" if ("not" in pds or "to be" in pds) else "yes")
        products.append(OrderedDict(id=slug(name), n=name, cas=cas, g=grades, f=fam, e=els, m=markets, d=pds,
                                    q=(raw + " " + name).lower()))
    products.sort(key=lambda p: p["n"].lower())
    return products, tbc

def write_products(products, tbc):
    fam_count = Counter(p["f"] for p in products)
    el_count = Counter(e for p in products for e in p["e"])
    data = {
        "products": [{k: v for k, v in p.items()} for p in products],
        "families": [{"id": s, "t": t, "n": fam_count[s]} for s, t, _w in FAMILIES if fam_count[s]],
        "elements": [{"s": s, "t": n, "n": el_count[s]} for s, n, _w in ELEMENTS if el_count[s]],
    }
    js = "/* Generated by _build/v4_build.py from ShanPar_ProductList_FInal.xlsx. Do not edit by hand. */\n"
    js += "window.SHANPAR_V4=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    with open(os.path.join(SITE, "js", "v4-products.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write(js)
    with open(os.path.join(HERE, "v4-cas-to-confirm.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Sr. No. in client sheet", "Product name (as supplied)", "CAS as supplied", "Shown on site as"])
        for sr, raw, cas in tbc:
            w.writerow([sr, raw, cas, "CAS: TBC"])
    print(f"products: {len(products)}  CAS TBC: {len(tbc)}  with data sheet: {sum(p['d'] == 'yes' for p in products)}")
    print("families:", ", ".join(f"{s}={fam_count[s]}" for s, _t, _w in FAMILIES))
    print("elements:", ", ".join(f"{s}={c}" for s, c in el_count.most_common()))
    grades = Counter(g for p in products for g in p["g"])
    print("grades:", dict(grades))

# ======================================================================= photos
# (output name, source file, crop box as fractions (l, t, r, b), output size)
PHOTO_JOBS = [
    ("hero-plant.jpg", os.path.join(SITE, "images", "hero", "slide-1-plant.jpg"), (0.30, 0.0, 0.92, 1.0), (1000, 1000)),
    ("hero-warehouse.jpg", "WhatsApp Image 2026-06-29 at 16.44.58 (1).jpeg", (0.0, 0.0, 0.75, 1.0), (1000, 1000)),
    ("hero-dryer.jpg", "WhatsApp Image 2026-06-29 at 16.45.16 (2).jpeg", (0.0, 0.12, 1.0, 0.87), (960, 960)),
    ("hero-centrifuge.jpg", "WhatsApp Image 2026-06-29 at 16.45.16.jpeg", (0.06, 0.0, 0.81, 1.0), (960, 960)),
    ("plant-2.jpg", os.path.join(SITE, "images", "hero", "slide-1-plant.jpg"), (0.10, 0.0, 1.0, 1.0), (1400, 800)),
    ("eq-dryer.jpg", "WhatsApp Image 2026-06-29 at 16.45.16 (2).jpeg", (0.0, 0.10, 1.0, 0.85), (720, 900)),
    ("eq-centrifuge.jpg", "WhatsApp Image 2026-06-29 at 16.45.14 (2).jpeg", (0.15, 0.0, 0.75, 1.0), (720, 900)),
    ("eq-sifter.jpg", "WhatsApp Image 2026-06-29 at 16.45.21 (2).jpeg", (0.0, 0.08, 1.0, 0.92), (720, 900)),
    ("eq-blender.jpg", "WhatsApp Image 2026-06-29 at 16.45.17 (2).jpeg", (0.12, 0.0, 0.88, 1.0), (720, 900)),
    ("about-warehouse.jpg", "WhatsApp Image 2026-06-29 at 16.44.55 (2).jpeg", (0.0, 0.05, 1.0, 1.0), (1200, 900)),
    ("quality-corridor.jpg", "WhatsApp Image 2026-06-29 at 16.45.15 (2).jpeg", (0.0, 0.05, 1.0, 0.95), (900, 1080)),
]

def find_photo(name):
    if os.path.isabs(name):
        return name
    for d in PHOTOS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)

def build_photos():
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageStat
    out_dir = os.path.join(SITE, "images", "v4")
    os.makedirs(out_dir, exist_ok=True)
    for out, src, (l, t, r, b), size in PHOTO_JOBS:
        im = ImageOps.exif_transpose(Image.open(find_photo(src))).convert("RGB")
        w, h = im.size
        im = im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
        im = ImageOps.fit(im, size, Image.LANCZOS) if im.size[0] >= size[0] else ImageOps.fit(im, (im.size[0], int(im.size[0] * size[1] / size[0])), Image.LANCZOS)
        # grey-world white balance: removes the yellow cast of indoor phone photos
        if not os.path.isabs(src):                         # indoor photos only; keeps the plant's blue sky
            means = ImageStat.Stat(im).mean
            avg = sum(means) / 3
            im = Image.merge("RGB", [c.point(lambda v, k=avg / m: min(255, int(v * (1 + (k - 1) * 0.6)))) for c, m in zip(im.split(), means)])
        im = ImageOps.autocontrast(im, cutoff=0.6)
        im = ImageEnhance.Brightness(im).enhance(1.04)
        im = ImageEnhance.Color(im).enhance(1.06)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=3))
        im.save(os.path.join(out_dir, out), "JPEG", quality=82, optimize=True, progressive=True)
        print("photo", out, im.size)

# ======================================================================= map
def build_map(path):
    topo = json.load(open(path, encoding="utf-8"))
    sx, sy = topo["transform"]["scale"]; tx, ty = topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0; pts = []
        for dx, dy in arc:
            x += dx; y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    def ring(idx):
        pts = []
        for i in idx:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts.extend(a if not pts else a[1:])
        return pts
    polys = []
    for g in topo["objects"]["land"]["geometries"]:
        groups = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        for poly in groups:
            rings = [ring(r) for r in poly]
            xs = [p[0] for p in rings[0]]; ys = [p[1] for p in rings[0]]
            polys.append((rings, (min(xs), min(ys), max(xs), max(ys))))
    def inside(lon, lat):
        hit = False
        for rings, (x0, y0, x1, y1) in polys:
            if not (x0 <= lon <= x1 and y0 <= lat <= y1):
                continue
            for ring_pts in rings:
                c = False; n = len(ring_pts); j = n - 1
                for i in range(n):
                    xi, yi = ring_pts[i]; xj, yj = ring_pts[j]
                    if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                        c = not c
                    j = i
                if c:
                    hit = not hit
        return hit
    step = 2.0
    W, H = 1000, 460                                   # lon -180..180, lat 83..-56
    lat0, lat1 = 83, -56
    dots = []
    lat = lat0
    while lat >= lat1:
        lon = -180 + step / 2
        while lon < 180:
            if inside(lon, lat):
                dots.append(((lon + 180) / 360 * W, (lat0 - lat) / (lat0 - lat1) * H))
            lon += step
        lat -= step
    r = W / 360 * step * 0.38
    body = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}"/>' for x, y in dots)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="#9db5cf">{body}</svg>'
    with open(os.path.join(SITE, "images", "v4", "world-dots.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"map: {len(dots)} dots; Vadodara at {((73.18 + 180) / 360 * 100):.2f}% / {((lat0 - 22.31) / (lat0 - lat1) * 100):.2f}%,",
          f"Clarksville MD at {((-76.95 + 180) / 360 * 100):.2f}% / {((lat0 - 39.22) / (lat0 - lat1) * 100):.2f}%")

if __name__ == "__main__":
    products, tbc = build_products()
    write_products(products, tbc)
    build_photos()
    if len(sys.argv) > 1:
        build_map(sys.argv[1])
