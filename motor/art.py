"""SVG art helpers for the 'datos curiosos' style: round-head stick characters, props, backgrounds."""
INK = "#1d1712"
SKIN = "#FFF4E6"
SW = 10  # main stroke width


def svg(inner, vb, w, h, extra=""):
    return f'<svg viewBox="{vb}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" {extra}>{inner}</svg>'


# ---------- faces ----------
def eyes(expr, cid):
    if expr == "surprised":
        e = ""
        for x in (150, 250):
            e += f'<circle cx="{x}" cy="195" r="30" fill="#fff" stroke="{INK}" stroke-width="7"/><circle cx="{x}" cy="198" r="11" fill="{INK}"/>'
        return e
    if expr == "happy":
        return f'<path d="M128 205 q22 -28 44 0 M228 205 q22 -28 44 0" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
    if expr == "smug":
        return (f'<path d="M126 196 h48 M226 196 h48" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
                f'<circle cx="152" cy="206" r="10" fill="{INK}"/><circle cx="252" cy="206" r="10" fill="{INK}"/>')
    if expr == "worried":
        return f'<circle cx="152" cy="205" r="12" fill="{INK}"/><circle cx="248" cy="205" r="12" fill="{INK}"/>'
    if expr == "think":
        return f'<circle cx="160" cy="190" r="12" fill="{INK}"/><circle cx="258" cy="190" r="12" fill="{INK}"/>'
    return f'<circle cx="152" cy="200" r="13" fill="{INK}"/><circle cx="248" cy="200" r="13" fill="{INK}"/>'


def brows(expr):
    d = {
        "surprised": "M120 140 q30 -22 60 -4 M220 136 q30 -18 60 4",
        "happy": "M126 158 q24 -14 48 0 M226 158 q24 -14 48 0",
        "smug": "M122 172 l52 -8 M226 158 l52 10",
        "worried": "M126 162 l46 -18 M228 144 l46 18",
        "think": "M128 152 q26 -16 50 -2 M230 160 l50 -14",
    }.get(expr, "M128 160 q24 -10 48 0 M226 160 q24 -10 48 0")
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'


def mouth(expr):
    if expr == "surprised":
        return f'<ellipse cx="200" cy="268" rx="20" ry="26" fill="#5b2320" stroke="{INK}" stroke-width="7"/>'
    if expr == "happy":
        return f'<path d="M160 250 q40 50 80 0 z" fill="#5b2320" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/><path d="M178 268 q22 12 44 0" fill="#ff8a8a"/>'
    if expr == "smug":
        return f'<path d="M172 262 q34 14 58 -12" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
    if expr == "worried":
        return (f'<path d="M172 272 q10 -10 20 0 q10 10 20 0 q10 -10 20 0" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
                '<path d="M300 130 q14 26 0 34 q-14 -8 0 -34z" fill="#8fd3ff" stroke="#2a6f9e" stroke-width="4"/>')
    if expr == "think":
        return f'<path d="M180 268 h36" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
    return f'<path d="M176 258 q24 18 48 0" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'


def face(expr, cid, i):
    op = 1 if i == 0 else 0
    return (f'<g id="{cid}-f{i}" opacity="{op}"><g class="eyes" style="transform-origin:200px 200px">{eyes(expr, cid)}</g>'
            f'{brows(expr)}{mouth(expr)}</g>')


# ---------- hats ----------
def hat(kind):
    if kind.startswith("<"):  # SVG propio (pelo, gorro del portero...) que se mueve con la cabeza
        return kind
    if kind == "safari":
        return (f'<path d="M78 128 q122 -150 244 0 z" fill="#D9B77A" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
                f'<path d="M84 118 q116 -26 232 0" fill="none" stroke="#7a4a22" stroke-width="16"/>'
                f'<ellipse cx="200" cy="130" rx="178" ry="30" fill="#E7C98E" stroke="{INK}" stroke-width="{SW}"/>')
    if kind == "cap_red":
        return (f'<path d="M72 150 q128 -190 256 0 z" fill="#E5463B" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
                f'<path d="M250 140 q90 -6 120 20 q-40 14 -126 4z" fill="#C8332A" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>')
    if kind == "cap_blue":
        return (f'<path d="M72 150 q128 -190 256 0 z" fill="#2F6FD6" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
                f'<path d="M72 150 q128 -26 256 0" fill="none" stroke="#1d4fa3" stroke-width="12"/>')
    if kind == "nemes":  # striped egyptian headcloth, generic
        s = ""
        for k in range(6):
            s += f'<path d="M{70+k*4} {150+k*40} h{260-k*8}" stroke="#2C5DA8" stroke-width="16"/>'
        return (f'<clipPath id="nm"><path d="M64 150 q136 -200 272 0 l30 230 h-70 l-24 -180 h-144 l-24 180 h-70z"/></clipPath>'
                f'<path d="M64 150 q136 -200 272 0 l30 230 h-70 l-24 -180 h-144 l-24 180 h-70z" fill="#F2C94C"/>'
                + '<g clip-path="url(#nm)">' + "".join(f'<rect x="0" y="{-40+k*36}" width="420" height="16" fill="#2C5DA8"/>' for k in range(14)) + '</g>' +
                f'<path d="M64 150 q136 -200 272 0 l30 230 h-70 l-24 -180 h-144 l-24 180 h-70z" fill="none" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
                f'<path d="M70 132 q130 -40 260 0" fill="none" stroke="#2C5DA8" stroke-width="18"/>')
    if kind == "visor":  # future explorer
        return (f'<path d="M72 150 q128 -190 256 0 z" fill="#EDEFF7" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
                f'<rect x="96" y="150" width="208" height="58" rx="29" fill="#39E6F2" stroke="{INK}" stroke-width="8" opacity=".85"/>')
    return ""


# ---------- arms ----------
ARMS = {
    "down": ("M142 360 q-30 60 -36 120", "M258 360 q30 60 36 120", (106, 482), (294, 482)),
    "hips": ("M142 360 l-56 60 l54 44", "M258 360 l56 60 l-54 44", (140, 464), (260, 464)),
    "point": ("M142 360 q-30 60 -36 120", "M258 360 q60 -20 112 -40", (106, 482), (372, 318)),
    "up": ("M142 360 q-30 60 -36 120", "M258 360 q50 -60 60 -140", (106, 482), (318, 218)),
    "hold": ("M142 360 q-10 70 40 96", "M258 360 q10 70 -40 96", (182, 456), (218, 456)),
    "torch": ("M142 360 q-30 60 -36 120", "M258 360 q50 0 76 -60", (106, 482), (334, 298)),
    "chin": ("M142 360 q-30 60 -36 120", "M258 360 q-10 -30 -48 -60", (106, 482), (210, 300)),
    "ears": ("M142 360 q-90 -30 -90 -146", "M258 360 q90 -30 90 -146", (52, 214), (348, 214)),  # tapándose los oídos
}


def character(cid, hat_kind="safari", shirt="#F2B92B", stripes=False, exprs=("neutral",), arms="down",
              skin=SKIN, extra_back="", extra_front="", w=400):
    a1, a2, h1, h2 = ARMS[arms]
    body = f'<rect x="132" y="318" width="136" height="196" rx="52" fill="{shirt}" stroke="{INK}" stroke-width="{SW}"/>'
    if stripes:
        body += ('<clipPath id="%s-cl"><rect x="137" y="323" width="126" height="186" rx="48"/></clipPath>' % cid)
        body += f'<g clip-path="url(#{cid}-cl)">' + "".join(
            f'<rect x="130" y="{340+k*38}" width="140" height="17" fill="#fff"/>' for k in range(5)) + "</g>"
        body += f'<rect x="132" y="318" width="136" height="196" rx="52" fill="none" stroke="{INK}" stroke-width="{SW}"/>'
    body += f'<rect x="214" y="380" width="28" height="30" rx="5" fill="none" stroke="{INK}" stroke-width="5" opacity=".6"/>'
    legs = (f'<path d="M176 500 l-6 160 M224 500 l6 160" stroke="{INK}" stroke-width="{SW}" stroke-linecap="round"/>'
            f'<ellipse cx="160" cy="666" rx="30" ry="15" fill="#fff" stroke="{INK}" stroke-width="7"/>'
            f'<ellipse cx="240" cy="666" rx="30" ry="15" fill="#fff" stroke="{INK}" stroke-width="7"/>')
    armp = (f'<path d="{a1}" fill="none" stroke="{INK}" stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{a2}" fill="none" stroke="{INK}" stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round"/>')
    hands = "".join(f'<circle cx="{x}" cy="{y}" r="15" fill="{skin}" stroke="{INK}" stroke-width="7"/>' for x, y in (h1, h2))
    head = (f'<circle cx="200" cy="195" r="136" fill="{skin}" stroke="{INK}" stroke-width="{SW}"/>'
            '<ellipse cx="120" cy="246" rx="24" ry="14" fill="#FF9C9C" opacity=".55"/>'
            '<ellipse cx="280" cy="246" rx="24" ry="14" fill="#FF9C9C" opacity=".55"/>')
    faces = "".join(face(e, cid, i) for i, e in enumerate(exprs))
    inner = (f'{extra_back}{legs}<g id="{cid}-body">{body}</g>{armp}{hands}'
             f'<g id="{cid}-head" style="transform-origin:200px 320px">{head}{faces}{hat(hat_kind)}</g>{extra_front}')
    return svg(inner, "-40 -60 480 760", w, int(w * 760 / 480))


# ---------- props ----------
def torch_svg(w=120, cid="tq"):
    inner = (f'<rect x="50" y="90" width="20" height="150" rx="8" fill="#7a4a22" stroke="{INK}" stroke-width="7"/>'
             f'<g id="{cid}-fl" style="transform-origin:60px 100px"><path d="M60 10 q40 40 22 80 q-22 18 -44 0 q-18 -40 22 -80z" fill="#FF8A1F" stroke="{INK}" stroke-width="6"/>'
             '<path d="M60 44 q18 22 8 44 q-8 8 -16 0 q-10 -22 8 -44z" fill="#FFE066"/></g>')
    return svg(inner, "0 0 120 250", w, int(w * 250 / 120))


def clay_jar(cid="jar", w=360):
    inner = (f'<g id="{cid}-lid" style="transform-origin:180px 92px"><ellipse cx="180" cy="92" rx="70" ry="20" fill="#A0522D" stroke="{INK}" stroke-width="{SW}"/>'
             f'<rect x="164" y="58" width="32" height="34" rx="12" fill="#A0522D" stroke="{INK}" stroke-width="8"/></g>'
             f'<path d="M120 100 q-10 40 -60 90 q-40 70 0 150 q40 60 120 60 q80 0 120 -60 q40 -80 0 -150 q-50 -50 -60 -90z" fill="#C8743A" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
             '<path d="M70 240 q110 40 220 0" fill="none" stroke="#7a3d17" stroke-width="12"/>'
             '<path d="M78 280 q102 34 204 0" fill="none" stroke="#E8A15C" stroke-width="8"/>'
             '<path d="M100 200 q20 -30 40 -50" fill="none" stroke="#F3C08A" stroke-width="14" stroke-linecap="round" opacity=".7"/>')
    return svg(inner, "0 30 360 380", w, int(w * 380 / 360))


def honey_jar(cid="hj", w=300, label="MIEL", dusty=False):
    dust = ('<path d="M40 120 l220 -50 M60 330 l40 -120 M250 300 l-60 -150" stroke="#ccc" stroke-width="3" opacity=".8"/>'
            '<path d="M30 110 q30 30 60 10 q20 30 50 0" fill="none" stroke="#ddd" stroke-width="3"/>') if dusty else ""
    inner = (f'<g id="{cid}-lid" style="transform-origin:150px 70px"><rect x="62" y="48" width="176" height="52" rx="14" fill="#D9862B" stroke="{INK}" stroke-width="{SW}"/>'
             '<path d="M70 70 h160" stroke="#B26A1A" stroke-width="6"/></g>'
             f'<rect x="40" y="100" width="220" height="250" rx="50" fill="#FFB320" stroke="{INK}" stroke-width="{SW}"/>'
             '<rect x="62" y="122" width="40" height="160" rx="20" fill="#FFE08A" opacity=".7"/>'
             f'<rect x="70" y="190" width="160" height="90" rx="20" fill="#FFF6DF" stroke="{INK}" stroke-width="7"/>'
             f'<text x="150" y="252" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="48" fill="#7a3d17">{label}</text>{dust}')
    return svg(inner, "20 30 260 340", w, int(w * 340 / 260))


def bee(cid="bee", w=220, wings_id=None):
    wid = wings_id or f"{cid}-w"
    inner = (f'<g id="{wid}" style="transform-origin:110px 70px"><ellipse cx="88" cy="46" rx="34" ry="44" fill="#DFF4FF" stroke="{INK}" stroke-width="6" opacity=".9" transform="rotate(-20 88 46)"/>'
             f'<ellipse cx="132" cy="46" rx="34" ry="44" fill="#DFF4FF" stroke="{INK}" stroke-width="6" opacity=".9" transform="rotate(20 132 46)"/></g>'
             '<clipPath id="%s-c"><ellipse cx="110" cy="110" rx="76" ry="56"/></clipPath>' % cid +
             f'<ellipse cx="110" cy="110" rx="76" ry="56" fill="#FFC93C"/>'
             f'<g clip-path="url(#{cid}-c)"><rect x="80" y="40" width="20" height="140" fill="{INK}"/><rect x="122" y="40" width="20" height="140" fill="{INK}"/></g>'
             f'<ellipse cx="110" cy="110" rx="76" ry="56" fill="none" stroke="{INK}" stroke-width="8"/>'
             f'<path d="M186 110 l22 6 l-22 6z" fill="{INK}"/>'
             f'<circle cx="50" cy="100" r="40" fill="#FFC93C" stroke="{INK}" stroke-width="8"/>'
             f'<circle cx="38" cy="94" r="7" fill="{INK}"/><circle cx="62" cy="94" r="7" fill="{INK}"/>'
             f'<path d="M38 114 q12 10 24 0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
             f'<path d="M40 62 q-10 -30 -22 -34 M62 62 q6 -30 20 -36" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
             f'<circle cx="18" cy="28" r="7" fill="{INK}"/><circle cx="82" cy="26" r="7" fill="{INK}"/>')
    return svg(inner, "0 0 220 180", w, int(w * 180 / 220))


def bacteria(cid="bac", w=200):
    cil = "".join(f'<path d="M{100+80*c} {100+80*s} l{18*c} {18*s}" stroke="#2b7a2b" stroke-width="7" stroke-linecap="round"/>'
                  for c, s in [(1, 0), (0.7, 0.7), (0, 1), (-0.7, 0.7), (-1, 0), (-0.7, -0.7), (0, -1), (0.7, -0.7)])
    inner = (f'{cil}<path d="M100 20 q60 0 76 50 q16 60 -20 92 q-40 30 -90 10 q-50 -24 -44 -80 q10 -72 78 -72z" fill="#7BD84B" stroke="{INK}" stroke-width="8"/>'
             f'<circle cx="80" cy="90" r="20" fill="#fff" stroke="{INK}" stroke-width="5"/><circle cx="124" cy="90" r="20" fill="#fff" stroke="{INK}" stroke-width="5"/>'
             f'<circle cx="84" cy="94" r="8" fill="{INK}"/><circle cx="120" cy="94" r="8" fill="{INK}"/>'
             f'<path d="M86 130 q16 12 32 0" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
    return svg(inner, "-20 -20 240 240", w, w)


def raisin(w=200):
    inner = (f'<path d="M100 40 q50 -4 64 40 q14 50 -14 76 q-34 26 -80 10 q-44 -20 -40 -66 q6 -56 70 -60z" fill="#6B3A2E" stroke="{INK}" stroke-width="8"/>'
             '<path d="M60 80 q20 10 40 -6 M90 120 q24 10 50 -4 M110 60 q14 16 34 10 M50 112 q14 -4 20 10" fill="none" stroke="#3d1f17" stroke-width="6" stroke-linecap="round"/>'
             f'<path d="M70 92 l16 6 M114 92 l16 -6" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
             f'<path d="M88 134 q14 -8 28 0" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
    return svg(inner, "-20 -20 240 240", w, w)


def orange(w=200):
    inner = (f'<circle cx="100" cy="110" r="82" fill="#FF9A1F" stroke="{INK}" stroke-width="8"/>'
             '<circle cx="70" cy="80" r="16" fill="#FFC56B" opacity=".8"/>'
             f'<path d="M100 30 q20 -24 46 -16 q-14 26 -46 16z" fill="#4CAF50" stroke="{INK}" stroke-width="6"/>')
    return svg(inner, "0 0 200 200", w, w)


def kit(w=300):
    inner = (f'<rect x="20" y="70" width="260" height="190" rx="26" fill="#fff" stroke="{INK}" stroke-width="{SW}"/>'
             f'<path d="M110 70 v-30 h80 v30" fill="none" stroke="{INK}" stroke-width="{SW}"/>'
             '<path d="M130 110 h40 v40 h40 v40 h-40 v40 h-40 v-40 h-40 v-40 h40z" fill="#22B573"/>')
    return svg(inner, "0 20 300 260", w, int(w * 260 / 300))


def bottle(w=180):
    inner = (f'<rect x="60" y="20" width="60" height="40" rx="8" fill="#fff" stroke="{INK}" stroke-width="8"/>'
             f'<path d="M50 60 h80 q30 20 30 60 v180 q0 24 -24 24 h-92 q-24 0 -24 -24 v-180 q0 -40 30 -60z" fill="#7B3F1C" stroke="{INK}" stroke-width="{SW}"/>'
             f'<rect x="34" y="150" width="112" height="90" rx="12" fill="#fff" stroke="{INK}" stroke-width="6"/>'
             '<text x="90" y="208" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="38" fill="#1d1712">H₂O₂</text>')
    return svg(inner, "0 0 180 320", w, int(w * 320 / 180))


def drop(w=120, fill="#4FC3F7"):
    inner = f'<path d="M60 6 q46 70 46 104 a46 46 0 0 1 -92 0 q0 -34 46 -104z" fill="{fill}" stroke="{INK}" stroke-width="7"/><ellipse cx="44" cy="112" rx="10" ry="16" fill="#fff" opacity=".6"/>'
    return svg(inner, "0 0 120 170", w, int(w * 170 / 120))


def spoon(w=320):
    inner = (f'<rect x="120" y="60" width="200" height="26" rx="13" fill="#C9CED6" stroke="{INK}" stroke-width="7" transform="rotate(-20 120 70)"/>'
             f'<ellipse cx="80" cy="100" rx="70" ry="44" fill="#C9CED6" stroke="{INK}" stroke-width="8"/>'
             '<ellipse cx="80" cy="96" rx="52" ry="28" fill="#FFB320"/><path d="M60 120 q4 40 -4 70 q-8 10 -10 0 q2 -30 0 -60z" fill="#FFB320"/>')
    return svg(inner, "0 20 340 200", w, int(w * 200 / 340))


def check(w=200):
    inner = (f'<circle cx="100" cy="100" r="86" fill="#3DDC84" stroke="{INK}" stroke-width="10"/>'
             '<path id="chk" d="M56 104 l32 32 l58 -66" fill="none" stroke="#fff" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg(inner, "0 0 200 200", w, w)


# ---------- backgrounds (1080x1920) ----------
def bg_tomb(cid="tomb"):
    blocks = ""
    for r in range(15):
        off = 0 if r % 2 == 0 else 90
        for c in range(-1, 7):
            blocks += f'<rect x="{c*180+off}" y="{r*90}" width="180" height="90" fill="none" stroke="#3a2416" stroke-width="5"/>'
    glyphs = ""
    import math
    for i, (x, y) in enumerate([(160, 330), (900, 380), (220, 720), (860, 760), (540, 260), (130, 1040), (950, 1080)]):
        k = i % 4
        if k == 0:
            glyphs += f'<g transform="translate({x} {y})"><ellipse cx="0" cy="0" rx="44" ry="22" fill="none" stroke="#C9A26B" stroke-width="7"/><circle r="12" fill="#C9A26B"/><path d="M-20 22 q-6 30 -26 36" fill="none" stroke="#C9A26B" stroke-width="7"/></g>'
        elif k == 1:
            glyphs += f'<g transform="translate({x} {y})"><path d="M-40 0 q20 -30 40 0 t40 0 M-40 30 q20 -30 40 0 t40 0" fill="none" stroke="#C9A26B" stroke-width="7"/></g>'
        elif k == 2:
            glyphs += f'<g transform="translate({x} {y})"><circle cx="0" cy="-30" r="20" fill="none" stroke="#C9A26B" stroke-width="7"/><path d="M0 -10 v70 M-28 14 h56" stroke="#C9A26B" stroke-width="7"/></g>'
        else:
            glyphs += f'<g transform="translate({x} {y})"><path d="M-30 30 q0 -50 30 -50 q20 0 20 20 l20 0 M0 30 v-50" fill="none" stroke="#C9A26B" stroke-width="7"/></g>'
    inner = ('<defs><linearGradient id="%s-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a2e1b"/><stop offset=".62" stop-color="#7a4d2c"/><stop offset=".621" stop-color="#9a6a3e"/><stop offset="1" stop-color="#6b4527"/></linearGradient>'
             '<radialGradient id="%s-l" cx=".5" cy=".55" r=".55"><stop offset="0" stop-color="#FFCB6B" stop-opacity=".55"/><stop offset="1" stop-color="#FFCB6B" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="%s-v" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient></defs>' % (cid, cid, cid) +
             f'<rect width="1080" height="1920" fill="url(#{cid}-g)"/><g opacity=".55">{blocks}</g><g opacity=".6">{glyphs}</g>'
             '<path d="M0 1190 h1080" stroke="#3a2416" stroke-width="8"/>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-l)"/><rect width="1080" height="1920" fill="url(#{cid}-v)"/>')
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_cream(cid="cream", c1="#FFF3D1", c2="#FFD98A"):
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="#E9B65A" opacity=".35"/>' for x in range(30, 1080, 90) for y in range(30, 1920, 90))
    inner = (f'<defs><radialGradient id="{cid}-g" cx=".5" cy=".45" r=".8"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-g)"/>{dots}')
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_spiral(cid="spi"):
    rings = "".join(f'<circle cx="0" cy="0" r="{r}" fill="{"#FFB938" if i % 2 else "#FFD36E"}"/>' for i, r in enumerate(range(1500, 0, -110)))
    rays = "".join(f'<path d="M0 0 L{1600}  -60 L1600 60z" fill="#fff" opacity=".18" transform="rotate({a})"/>' for a in range(0, 360, 30))
    inner = f'<g transform="translate(540 900)"><g id="{cid}-rot">{rings}{rays}</g></g>'
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_comb(cid="comb"):
    import math
    hexes = ""
    R = 95
    for row in range(-1, 14):
        for col in range(-1, 8):
            cx = col * R * 1.732 + (R * 0.866 if row % 2 else 0)
            cy = row * R * 1.5
            pts = " ".join(f"{cx+R*math.cos(math.radians(60*k+30)):.0f},{cy+R*math.sin(math.radians(60*k+30)):.0f}" for k in range(6))
            fill = "#FFB21E" if (row * 3 + col) % 5 else "#FFCE54"
            hexes += f'<polygon points="{pts}" fill="{fill}" stroke="#C97A00" stroke-width="12"/>'
    inner = f'<rect width="1080" height="1920" fill="#F5A300"/>{hexes}'
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_kitchen(cid="kit"):
    tiles = "".join(f'<rect x="{x}" y="{y}" width="120" height="120" fill="none" stroke="#E2C49C" stroke-width="4"/>' for x in range(0, 1080, 120) for y in range(0, 1300, 120))
    inner = (f'<rect width="1080" height="1920" fill="#F7E7CC"/>{tiles}'
             '<rect y="1300" width="1080" height="620" fill="#C98B55"/><path d="M0 1300 h1080" stroke="#8a5a32" stroke-width="10"/>'
             + "".join(f'<path d="M{x} 1300 v620" stroke="#B57A47" stroke-width="6"/>' for x in range(0, 1080, 180)))
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def cupboard(cid="cb", w=760):
    shelves = "".join(f'<rect x="40" y="{y}" width="680" height="18" fill="#8a5a32"/>' for y in (300, 560))
    jars = (f'<rect x="90" y="190" width="90" height="110" rx="18" fill="#E8F1F8" stroke="{INK}" stroke-width="6"/><rect x="90" y="180" width="90" height="26" rx="6" fill="#D9534F" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="520" y="200" width="120" height="100" rx="18" fill="#F3E3B3" stroke="{INK}" stroke-width="6"/><rect x="520" y="190" width="120" height="24" rx="6" fill="#4C8BF5" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="100" y="460" width="160" height="100" rx="14" fill="#E9573F" stroke="{INK}" stroke-width="6"/><rect x="540" y="430" width="70" height="130" rx="30" fill="#9CCC65" stroke="{INK}" stroke-width="6"/>')
    inner = (f'<rect x="20" y="20" width="720" height="620" rx="20" fill="#5C3A1E" stroke="{INK}" stroke-width="{SW}"/>'
             f'<rect x="40" y="40" width="680" height="580" fill="#3E2614"/>{shelves}{jars}')
    return svg(inner, "0 0 760 660", w, int(w * 660 / 760))


def door(cid, w=380, side="l"):
    inner = (f'<rect x="10" y="10" width="360" height="640" rx="16" fill="#9B6638" stroke="{INK}" stroke-width="{SW}"/>'
             '<rect x="50" y="50" width="280" height="250" rx="10" fill="none" stroke="#6d4421" stroke-width="8"/>'
             '<rect x="50" y="340" width="280" height="270" rx="10" fill="none" stroke="#6d4421" stroke-width="8"/>'
             f'<circle cx="{330 if side=="l" else 50}" cy="330" r="16" fill="#F2C94C" stroke="{INK}" stroke-width="6"/>')
    return svg(inner, "0 0 380 660", w, int(w * 660 / 380))


def pedestal(w=420):
    inner = (f'<path d="M40 40 h340 l-30 60 h-280z" fill="#B88A55" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
             f'<rect x="90" y="100" width="240" height="260" fill="#A47645" stroke="{INK}" stroke-width="{SW}"/>'
             f'<path d="M60 360 h300 l20 50 h-340z" fill="#B88A55" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
             '<path d="M130 160 h160 M130 220 h160 M130 280 h160" stroke="#7d5530" stroke-width="6"/>')
    return svg(inner, "0 20 420 400", w, int(w * 400 / 420))


def sign(text, w=520, wood=True):
    fill = "#B5773C" if wood else "#2C6E8F"
    inner = (f'<rect x="10" y="10" width="{w-20}" height="130" rx="18" fill="{fill}" stroke="{INK}" stroke-width="{SW}"/>'
             f'<rect x="26" y="26" width="{w-52}" height="98" rx="12" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="5"/>'
             f'<text x="{w/2}" y="100" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="64" fill="#FFF6E5">{text}</text>')
    return svg(inner, f"0 0 {w} 150", w, 150)
