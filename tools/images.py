"""Render one packaging image (SVG) per product, plus the Medico logo and a map graphic."""
import colorsys, os, re, zlib
from xml.sax.saxutils import escape

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
data = open("js/data.js", encoding="utf-8").read()

# Walk data.js in order, tracking which category each product belongs to
products, cat = [], None
for line in data.splitlines():
    m = re.match(r'  \{ id: "([^"]+)", name: "([^"]+)"', line)
    if m:
        cat = m.group(1)
    m = re.match(r'    \["([^"]+)", (\d+), "([^"]*)", "([^"]*)", "([^"]*)", "([^"]*)",', line)
    if m and cat:
        name, _, unit, brand, strength, pack = m.groups()
        products.append(dict(name=name, unit=unit, brand=brand, strength=strength, pack=pack, cat=cat))

HUES = {"tablets": 18, "capsules": 205, "injections": 175, "anti-cancer": 285, "cardiac": 355, "diabetes": 215,
        "gastro": 130, "respiratory": 195, "eye-drops": 230, "skin-care": 330, "vitamins": 35, "surgical": 160}


def hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l, s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def text(x, y, s, size, fill="#1f2430", weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="Segoe UI, Arial, sans-serif" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def wrap(s, width):
    lines = [""]
    for word in s.split():
        if lines[-1] and len(lines[-1]) + len(word) + 1 > width:
            lines.append(word)
        else:
            lines[-1] = (lines[-1] + " " + word).strip()
    return lines


def title_of(p):
    """Product name without the strength and dosage form, for the large print on the pack."""
    s = re.sub(r"\b\d+(\.\d+)?\s?(mg|mcg|g|ml|IU|%)(?=\s|$)", "", p["name"])
    s = re.sub(r"(?<!\w)\d+(\.\d+)?%", "", s)
    s = re.sub(r"\b\d{4,}\s*IU\b|\b\d\s?Ply\b", "", s)
    s = re.sub(r"\b(Tablets|Capsules|Injection|Eye Drops|Inhaler|Respules|Cream|Gel|Ointment)\b", "", s)
    return " ".join(s.split()) or p["name"]


def form_of(p):
    n = p["name"].lower()
    rules = [("eye drops", "dropper"), ("nasal spray", "spray"), ("inhaler", "inhaler"), (r"\bpen\b", "pen"),
             ("test strips", "teststrips"), ("syringe", "syringe"), ("face mask", "mask"), ("gloves", "gloves"),
             ("infusion set", "ivset"), ("bandage", "bandage"), ("thermometer", "thermometer"),
             ("pressure monitor", "monitor"), ("iron sucrose|methylcobalamin|ondansetron 4 mg injection|diclofenac", "ampoule"),
             ("respules", "respules"), ("injection", "vial"), ("rehydration", "sachet"), ("protein powder", "tub"),
             ("capsules", "capsules"), ("softgels", "softgelbottle"), ("cream|gel\\b|ointment", "tube"),
             ("syrup|solution|suspension|shampoo|lotion", "liquid")]
    for pattern, form in rules:
        if re.search(pattern, n):
            return form
    return "tabletbottle" if p["unit"] == "Bottle" else "blister"


def footer_line(p):
    kind = re.search(r"(Tablets|Capsules|Injection|Eye Drops|Inhaler|Respules|Cream|Gel|Ointment|Softgels)", p["name"])
    return kind.group(1) if kind else p["brand"]


def carton(p, c, x=34, y=52, w=232, h=250):
    """A printed carton with a shaded side and top face."""
    d = 28
    out = [f'<polygon points="{x},{y} {x+d},{y-d*0.7} {x+w+d},{y-d*0.7} {x+w},{y}" fill="{c["light"]}"/>',
           f'<polygon points="{x+w},{y} {x+w+d},{y-d*0.7} {x+w+d},{y+h-d*0.7} {x+w},{y+h}" fill="{c["dark"]}"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#face)" stroke="#d5d9df"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="44" fill="{c["main"]}"/>',
           f'<rect x="{x+14}" y="{y+11}" width="22" height="22" rx="5" fill="#fff"/>',
           f'<path d="M{x+22} {y+14}h6v5h5v6h-5v5h-6v-5h-5v-6h5z" fill="{c["main"]}"/>',
           text(x + 44, y + 29, "MEDICO", 18, "#fff", 700, extra='letter-spacing="2"')]
    title = title_of(p)
    size, width = (23, 14) if len(wrap(title, 14)) <= 3 and max(map(len, title.split())) <= 14 else (17, 22)
    ty = y + 78
    for line in wrap(title, width)[:3]:
        out.append(text(x + 16, ty, line, size, "#161a22", 700))
        ty += size + 4
    strength = p["strength"] if p["strength"] not in ("Not applicable", "Standard", "Daily") else ""
    if strength:
        out.append(text(x + 16, ty + 4, strength, 17, c["main"], 700))
        ty += 24
    out.append(text(x + 16, ty + 6, footer_line(p), 13, "#5c6370"))
    out += [f'<path d="M{x} {y+h-62}C{x+70} {y+h-92} {x+130} {y+h-20} {x+w} {y+h-70}V{y+h}H{x}z" fill="{c["main"]}"/>',
            text(x + 14, y + h - 14, p["pack"], 13, "#fff", 600)]
    return "".join(out)


def shadow(cx, rx, y=348):
    return f'<ellipse cx="{cx}" cy="{y}" rx="{rx}" ry="11" fill="#000" opacity=".13"/>'


def label(x, y, w, h, p, c, size=12):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="18" fill="{c["main"]}"/>',
           text(x + w / 2, y + 13, "MEDICO", 11, "#fff", 700, "middle", 'letter-spacing="1"')]
    ty = y + 33
    size = min(size, round((w - 8) / (max(map(len, title_of(p).split())) * 0.58), 1))
    for line in wrap(title_of(p), max(8, int(w / (size * 0.56))))[:3]:
        out.append(text(x + w / 2, ty, line, size, "#161a22", 700, "middle"))
        ty += size + 2
    if p["strength"] not in ("Not applicable", "Standard", "Daily") and ty < y + h - 3:
        out.append(text(x + w / 2, ty + 1, p["strength"], 10, c["main"], 700, "middle"))
    return "".join(out)


def body(x, y, w, h, fill="url(#white)", r=16):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="#c3cad3"/>'


def cap(x, y, w, h, fill):
    ribs = "".join(f'<path d="M{x+i} {y+3}v{h-6}" stroke="#000" opacity=".18"/>' for i in range(6, int(w) - 3, 7))
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}"/>{ribs}'


def blister(p, c, capsule=False):
    out = [shadow(285, 80), '<g transform="rotate(7 285 250)">',
           '<rect x="222" y="150" width="130" height="196" rx="12" fill="url(#foil)" stroke="#aab2bd"/>']
    for row in range(4):
        for col in range(2):
            cx, cy = 255 + col * 64, 176 + row * 46
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="26" ry="19" fill="#fff" opacity=".65"/>')
            if capsule:
                out.append(f'<g transform="rotate(-32 {cx} {cy})"><rect x="{cx-23}" y="{cy-10}" width="46" height="20" rx="10" fill="{c["light"]}"/>'
                           f'<path d="M{cx} {cy-10}h-13a10 10 0 000 20h13z" fill="{c["main"]}"/>'
                           f'<rect x="{cx-17}" y="{cy-7}" width="32" height="4" rx="2" fill="#fff" opacity=".55"/></g>')
            else:
                out.append(f'<ellipse cx="{cx}" cy="{cy+2}" rx="20" ry="13" fill="#000" opacity=".12"/>'
                           f'<ellipse cx="{cx}" cy="{cy}" rx="20" ry="13" fill="#fdfcf8" stroke="#cfc9bd"/>'
                           f'<path d="M{cx-14} {cy}h28" stroke="#cfc9bd"/>')
    return "".join(out) + "</g>"


def item(form, p, c):
    m, dk, lt = c["main"], c["dark"], c["light"]
    if form in ("blister", "capsules"):
        return blister(p, c, form == "capsules")
    if form == "vial":
        return (shadow(295, 55) + cap(268, 148, 54, 26, m) + '<rect x="273" y="172" width="44" height="18" fill="url(#foil)"/>'
                + body(246, 186, 98, 160, "url(#glass)") + label(246, 226, 98, 86, p, c))
    if form == "ampoule":
        out = shadow(298, 66)
        for x in (262, 312):
            out += (f'<path d="M{x+17} 128c9 0 8 22 3 32l-2 16c10 7 18 14 18 28v132q0 10-10 10h-18q-10 0-10-10V204c0-14 8-21 18-28l-2-16c-5-10-6-32 3-32z" fill="url(#amber)" stroke="#9a7440"/>'
                    f'<rect x="{x+11}" y="164" width="12" height="5" fill="{m}"/>')
        return out + label(250, 236, 106, 70, p, c, 11)
    if form == "respules":
        out = shadow(292, 80)
        for i in range(4):
            x = 222 + i * 36
            out += (f'<path d="M{x+10} 176h14v26l10 18v108q0 14-17 14t-17-14V220l10-18z" fill="url(#glass)" stroke="#9fb3c2"/>'
                    f'<rect x="{x+4}" y="162" width="26" height="16" rx="3" fill="{m}"/>')
        return out + label(224, 244, 138, 60, p, c, 11)
    if form in ("tabletbottle", "softgelbottle"):
        out = shadow(296, 66) + cap(256, 154, 80, 34, dk) + body(238, 184, 116, 162, "url(#white)", 22) + label(238, 218, 116, 94, p, c, 13)
        if form == "softgelbottle":
            for x, y in ((214, 334), (232, 350), (366, 338)):
                out += f'<ellipse cx="{x}" cy="{y}" rx="16" ry="9" fill="url(#amber)" stroke="#b98124"/>'
        else:
            for x, y in ((220, 340), (366, 346)):
                out += f'<ellipse cx="{x}" cy="{y}" rx="15" ry="9" fill="#fdfcf8" stroke="#bdb6a8"/>'
        return out
    if form == "liquid":
        fill = "url(#amber)" if p["cat"] == "gastro" else "url(#white)"
        return (shadow(296, 66) + cap(270, 108, 52, 34, m) + f'<path d="M274 140h44v26q38 14 38 46v120q0 14-16 14h-88q-16 0-16-14V212q0-32 38-46z" fill="{fill}" stroke="#a9b0ba"/>'
                + label(236, 222, 120, 92, p, c, 13))
    if form == "dropper":
        return (shadow(295, 52) + f'<path d="M284 140h22l10 52h-42z" fill="{m}"/>' + cap(268, 190, 54, 30, dk)
                + body(252, 218, 86, 128, "url(#white)", 24) + label(252, 240, 86, 82, p, c, 11))
    if form == "spray":
        return (shadow(295, 55) + f'<path d="M283 112h22l6 58h-34z" fill="url(#white)" stroke="#a9b0ba"/>' + f'<rect x="254" y="168" width="82" height="22" rx="8" fill="{m}"/>'
                + body(262, 188, 66, 158, "url(#white)", 20) + label(262, 220, 66, 92, p, c, 10))
    if form == "tube":
        return (shadow(298, 58) + f'<path d="M240 120h116l-20 190h-76z" fill="url(#white)" stroke="#b9c0c9"/>'
                + "".join(f'<path d="M{x} 121v14" stroke="#b9c0c9"/>' for x in range(248, 354, 8))
                + label(256, 156, 84, 112, p, c, 12) + cap(266, 308, 64, 38, dk))
    if form == "pen":
        return (shadow(296, 70) + f'<g transform="rotate(24 296 240)"><rect x="276" y="120" width="42" height="168" rx="12" fill="{m}"/>'
                f'<rect x="276" y="120" width="42" height="40" rx="12" fill="{dk}"/><rect x="282" y="178" width="30" height="76" rx="4" fill="#fff"/>'
                + text(297, 216, "MEDICO", 11, m, 700, "middle", 'transform="rotate(-90 297 216)"')
                + '<rect x="284" y="288" width="26" height="34" rx="4" fill="url(#glass)" stroke="#9fb3c2"/><path d="M297 322v34" stroke="#7d8794" stroke-width="3"/></g>')
    if form == "inhaler":
        return (shadow(300, 70) + body(258, 112, 56, 96, "url(#foil)", 14)
                + f'<path d="M248 166h76v124h38q12 0 12 12v32q0 12-12 12H260q-12 0-12-12z" fill="{m}"/>'
                + f'<rect x="372" y="292" width="14" height="50" rx="6" fill="{dk}"/>' + label(256, 188, 60, 92, p, c, 9))
    if form == "sachet":
        zig = "".join(f"l7 -6l7 6" for _ in range(9))
        return (shadow(296, 74) + f'<g transform="rotate(8 296 240)"><path d="M232 150{zig}v192H232z" fill="url(#foil)" stroke="#a9b0ba"/>'
                + label(242, 172, 106, 148, p, c, 13) + "</g>")
    if form == "tub":
        return (shadow(296, 76) + cap(240, 150, 112, 40, m) + body(232, 188, 128, 158, "url(#white)", 18) + label(232, 216, 128, 96, p, c, 15))
    if form == "teststrips":
        out = shadow(296, 74) + cap(250, 178, 66, 28, dk) + body(244, 204, 78, 142) + label(244, 232, 78, 82, p, c, 10)
        for i, x in enumerate((338, 360)):
            out += f'<g transform="rotate({8+i*8} {x} 290)"><rect x="{x}" y="220" width="15" height="120" rx="3" fill="#fff" stroke="#b9c0c9"/><rect x="{x}" y="220" width="15" height="24" fill="{m}"/></g>'
        return out
    if form == "syringe":
        return (shadow(240, 150, 356) + '<g transform="rotate(-14 235 325)"><rect x="118" y="308" width="180" height="34" rx="5" fill="url(#glass)" stroke="#7f97a8"/>'
                + "".join(f'<path d="M{x} 308v{14 if x % 40 == 0 else 8}" stroke="#46606f"/>' for x in range(140, 280, 10))
                + f'<path d="M70 325h48" stroke="#8b949f" stroke-width="8"/><rect x="62" y="306" width="12" height="38" rx="3" fill="#4b525c"/>'
                  f'<rect x="298" y="312" width="22" height="26" fill="{m}"/><path d="M320 325h68" stroke="#8b949f" stroke-width="2.5"/></g>')
    if form == "mask":
        return (shadow(270, 110, 352) + f'<path d="M168 262q-44 4-28 40t44 24M372 262q44 4 28 40t-44 24" fill="none" stroke="#b9c0c9" stroke-width="5"/>'
                + f'<path d="M170 250q100-24 200 0v82q-100 24-200 0z" fill="{lt}" stroke="{m}" stroke-width="2"/>'
                + "".join(f'<path d="M172 {y}q98-18 196 0" fill="none" stroke="{m}" opacity=".6" stroke-width="2"/>' for y in (272, 292, 312)))
    if form == "gloves":
        return (shadow(300, 70) + f'<g transform="rotate(12 300 260)" fill="{lt}" stroke="{m}" stroke-width="3"><path d="M262 346v-70l-34-42q-8-14 4-18t26 22l8 8v-96q0-12 11-12t11 12v66h5v-82q0-12 11-12t11 12v82h5v-72q0-12 11-12t11 12v78h5v-52q0-11 10-11t10 11v108q-4 30-20 46v22z"/></g>')
    if form == "ivset":
        return (shadow(296, 70) + f'<path d="M296 132v22M296 250v18q0 40-52 40t-30 22 78 14 82-34-10-44" fill="none" stroke="#7f97a8" stroke-width="6" stroke-linecap="round"/>'
                + body(274, 152, 44, 100, "url(#glass)", 14) + f'<rect x="282" y="112" width="28" height="26" rx="4" fill="{m}"/>'
                  f'<rect x="352" y="262" width="26" height="46" rx="7" fill="{m}"/><circle cx="365" cy="285" r="8" fill="#fff"/>')
    if form == "bandage":
        return (shadow(296, 80) + '<rect x="262" y="232" width="110" height="108" fill="#e9d6b4"/><ellipse cx="372" cy="286" rx="26" ry="54" fill="#d9c196"/>'
                  '<ellipse cx="262" cy="286" rx="34" ry="54" fill="#f1e2c6" stroke="#c2a877"/>'
                + "".join(f'<ellipse cx="262" cy="286" rx="{r*0.63}" ry="{r}" fill="none" stroke="#c2a877"/>' for r in (42, 30, 18, 7))
                + "".join(f'<path d="M{x} 234v104" stroke="#d3bb8e"/>' for x in range(300, 366, 9)))
    if form == "thermometer":
        return (shadow(290, 90) + f'<g transform="rotate(-38 290 262)"><rect x="170" y="240" width="170" height="46" rx="22" fill="url(#white)" stroke="#a9b0ba"/>'
                f'<rect x="338" y="252" width="66" height="22" rx="8" fill="url(#foil)"/><rect x="196" y="249" width="74" height="28" rx="5" fill="#b9d8c2" stroke="#5f7d68"/>'
                + text(233, 270, "36.8°C", 17, "#14301e", 700, "middle") + f'<circle cx="300" cy="263" r="11" fill="{m}"/></g>')
    if form == "monitor":
        return (shadow(285, 100) + f'<path d="M232 300q-70 56-100-4" fill="none" stroke="#4b525c" stroke-width="7"/>'
                f'<rect x="92" y="236" width="74" height="76" rx="16" fill="{dk}"/>' + text(129, 280, "MEDICO", 11, "#fff", 700, "middle")
                + body(206, 190, 168, 156, "url(#white)", 22) + '<rect x="224" y="206" width="104" height="122" rx="8" fill="#c3dccb" stroke="#5f7d68"/>'
                + text(318, 244, "120", 34, "#14301e", 700, "end") + text(318, 282, "80", 30, "#14301e", 700, "end") + text(318, 316, "72", 24, "#14301e", 700, "end")
                + text(232, 224, "SYS", 10, "#14301e") + text(232, 264, "DIA", 10, "#14301e") + text(232, 300, "PUL", 10, "#14301e")
                + f'<circle cx="351" cy="232" r="13" fill="{m}"/><circle cx="351" cy="274" r="9" fill="#c3cad3"/>')
    raise ValueError(form)


def render(p):
    base = HUES[p["cat"]]
    h = base + (zlib.crc32(p["name"].encode()) % 49) - 24
    c = {"main": hsl(h, .62, .40), "dark": hsl(h, .58, .27), "light": hsl(h, .60, .80), "bg": hsl(h, .35, .95)}
    stops = lambda i, cols: f'<linearGradient id="{i}" x1="0" x2="1">' + "".join(
        f'<stop offset="{o}" stop-color="{col}"/>' for o, col in cols) + "</linearGradient>"
    defs = (f'<radialGradient id="bg" cx=".5" cy=".38" r=".75"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="{c["bg"]}"/></radialGradient>'
            + stops("face", [(0, "#fff"), (1, "#eef0f3")])
            + stops("white", [(0, "#dfe3e8"), (.3, "#ffffff"), (1, "#d3d8df")])
            + stops("glass", [(0, "#b5cfdc"), (.3, "#f4fbfd"), (1, "#a9c3d1")])
            + stops("amber", [(0, "#8a5316"), (.3, "#e3a545"), (1, "#7a4710")])
            + stops("foil", [(0, "#aeb6c0"), (.4, "#eef1f4"), (.7, "#c3cad3"), (1, "#9aa3ae")]))
    form = form_of(p)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400"><defs>{defs}</defs>'
            f'<rect width="400" height="400" fill="url(#bg)"/>{shadow(160, 135, 308)}{carton(p, c)}{item(form, p, c)}</svg>')


os.makedirs("assets/products", exist_ok=True)
for p in products:
    open(f"assets/products/{slug(p['name'])}.svg", "w", encoding="utf-8", newline="\n").write(render(p))

open("assets/logo.svg", "w", encoding="utf-8", newline="\n").write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><rect width="120" height="120" rx="26" fill="#c2450f"/>'
    '<path d="M46 20h28v26h26v28H74v26H46V74H20V46h26z" fill="#fff"/>'
    + text(60, 74, "M", 38, "#c2450f", 800, "middle") + "</svg>")

roads = "".join(f'<path d="M0 {y}L800 {y-40}" stroke="#fff" stroke-width="{w}"/>' for y, w in ((70, 8), (150, 16), (240, 6)))
roads += "".join(f'<path d="M{x} 0L{x+70} 260" stroke="#fff" stroke-width="{w}"/>' for x, w in ((90, 7), (300, 14), (520, 6), (660, 10)))
open("assets/map.svg", "w", encoding="utf-8", newline="\n").write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 260"><rect width="800" height="260" fill="#e6ebe4"/>'
    '<path d="M560 0q-60 90 40 140t30 120h90q40-80-40-130T660 0z" fill="#bcd7ea"/><rect x="150" y="150" width="120" height="70" fill="#cfe3c4"/>'
    + roads + '<path d="M400 62c-24 0-40 17-40 40 0 28 40 66 40 66s40-38 40-66c0-23-16-40-40-40z" fill="#c2450f"/><circle cx="400" cy="102" r="14" fill="#fff"/>'
    '<rect x="312" y="180" width="176" height="34" rx="6" fill="#fff"/>' + text(400, 203, "Medico, Pune", 17, "#1f2430", 700, "middle")
    + text(790, 250, "Illustrative map", 12, "#5c6370", 400, "end") + "</svg>")

forms = {}
for p in products:
    forms[form_of(p)] = forms.get(form_of(p), 0) + 1
print(len(products), "images written;", forms)
