"""HyperFrames: "¿Y si fueras pirata?". Uso: python3 build.py <project_dir> <timing.json>"""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "motor"))
import art as A

PROJ = sys.argv[1]
T = json.load(open(sys.argv[2]))
INK = A.INK

CSS_COMMON = """
#root{position:absolute;inset:0;overflow:hidden;font-family:'Nunito',sans-serif}
.l{position:absolute}
.cam{position:absolute;inset:0;transform-origin:50% 50%}
.full{position:absolute;left:0;top:0;width:1080px;height:1920px}
.big{position:absolute;left:0;width:1080px;text-align:center;font-weight:900;color:#fff;line-height:1.02;
 -webkit-text-stroke:16px #1d1712;paint-order:stroke fill;letter-spacing:-1px;text-shadow:0 10px 0 rgba(0,0,0,.35)}
.big.y{color:#FFD23F}
.big.r{color:#FF5A4E}
"""


def L(id_, html, x, y, z=1, extra=""):
    return f'<div id="{id_}" class="l" style="left:{x}px;top:{y}px;z-index:{z};{extra}">{html}</div>'


def big(id_, text, y, size=150, cls="", z=20):
    return f'<div id="{id_}" class="big {cls}" style="top:{y}px;font-size:{size}px;z-index:{z}">{text}</div>'


def blink(sel, times):
    return "".join(f'tl.to("{sel} .eyes",{{scaleY:.1,duration:.06,yoyo:true,repeat:1}},{t:.2f});' for t in times)


def swap(cid, a, b, t):
    return f'tl.set("#{cid}-f{a}",{{opacity:0}},{t:.2f});tl.set("#{cid}-f{b}",{{opacity:1}},{t:.2f});'


def pop(sel, t, d=.4, frm=0):
    return f'tl.fromTo("{sel}",{{scale:{frm},opacity:0}},{{scale:1,opacity:1,duration:{d},ease:"back.out(2.2)"}},{t:.2f});'


def cam(sid, D, s0=1.0, s1=1.1, x=0, y=0, t0=0, sel=None):
    s = sel or f"#{sid}-cam"
    return f'tl.fromTo("{s}",{{scale:{s0},x:0,y:0}},{{scale:{s1},x:{x},y:{y},duration:{max(.1,D-t0):.2f},ease:"sine.inOut"}},{t0:.2f});'


def cut(sid, a, b, t):
    """cambio de plano seco: oculta el grupo a y enseña el b"""
    return f'tl.set("#{sid}-{a}",{{opacity:0}},{t:.2f});tl.set("#{sid}-{b}",{{opacity:1}},{t:.2f});'


def shake(sid, t, n=6, amp=22):
    return f'tl.fromTo("#{sid}-sh",{{x:0,y:0}},{{x:{amp},y:-{amp//2},duration:.05,yoyo:true,repeat:{n*2-1},ease:"none"}},{t:.2f});tl.set("#{sid}-sh",{{x:0,y:0}},{t+n*.1+.01:.2f});'


def bob(sel, D, amp=8, per=.9):
    n = max(1, int(D / per))
    return f'tl.fromTo("{sel}",{{y:0}},{{y:-{amp},duration:{per/2:.2f},ease:"sine.inOut",yoyo:true,repeat:{n*2-1}}},0);'


def sparkle(w=110, color="#FFD23F"):
    return A.svg(f'<path d="M50 0 L62 38 L100 50 L62 62 L50 100 L38 62 L0 50 L38 38z" fill="{color}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>', "-5 -5 110 110", w, w)


def arrow(w=220, rot=0):
    inner = (f'<g transform="rotate({rot} 100 100)"><path d="M20 90 h110 v-40 l60 50 l-60 50 v-40 h-110z" fill="#FFD23F" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/></g>')
    return A.svg(inner, "0 0 200 200", w, w)


def sparkles(sid, pts, t0, z=6):
    h, js = "", ""
    for i, (x, y, s) in enumerate(pts):
        h += L(f"{sid}-sp{i}", sparkle(s), x, y, z, "opacity:0")
        js += pop(f"#{sid}-sp{i}", t0 + i * .08, .3)
        js += f'tl.to("#{sid}-sp{i}",{{rotation:90,duration:1.2,ease:"none"}},{t0 + i * .08:.2f});'
    return h, js


def flash(sid, t):
    return f'tl.fromTo("#{sid}-fl",{{opacity:.9}},{{opacity:0,duration:.25,immediateRender:false}},{t:.2f});'


FLASH = '<div id="{}-fl" class="full" style="background:#fff;opacity:0;z-index:30"></div>'


# ---------------- personajes ----------------
TRI = (f'<path d="M36 150 q20 -70 70 -60 q30 -100 94 -100 q64 0 94 100 q50 -10 70 60 q-164 -50 -328 0z" fill="#263238" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
       f'<path d="M50 140 q150 -46 300 0" fill="none" stroke="#FFD23F" stroke-width="10"/>'
       '<circle cx="200" cy="60" r="20" fill="#fff"/><circle cx="193" cy="58" r="5" fill="#263238"/><circle cx="207" cy="58" r="5" fill="#263238"/>'
       '<path d="M176 86 l48 -16 M176 70 l48 16" stroke="#fff" stroke-width="7" stroke-linecap="round"/>')
BAND = (f'<path d="M66 160 q134 -200 268 0 z" fill="#E53935" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="#fff"/>' for x, y in [(130, 120), (200, 80), (270, 120), (165, 140), (235, 140)]) +
        f'<path d="M322 140 l64 10 l-14 34z M322 150 l50 52 l-30 12z" fill="#E53935" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
PATCH = (f'<path d="M80 130 L330 236" stroke="{INK}" stroke-width="9"/>'
         f'<ellipse cx="252" cy="202" rx="36" ry="32" fill="{INK}"/>')


def pirate(cid, exprs=("smug",), arms="down", w=520, kind="band", patch=False, shirt="#F2B92B", stripes=True):
    h = (TRI if kind == "tri" else BAND) + (PATCH if patch else "")
    if kind == "tri":
        shirt, stripes = "#5D2A7A", False
    return A.character(cid, hat_kind=h, shirt=shirt, stripes=stripes, exprs=exprs, arms=arms, w=w)


def hand(w, arm="point"):
    x, y = A.ARMS[arm][3]
    k = w / 480
    return (x + 40) * k, (y + 60) * k


# ---------------- decorados ----------------
def waves(y, c1, c2, n=8):
    return "".join(f'<path d="M{x} {y} q45 -30 90 0 t90 0" fill="none" stroke="{c2}" stroke-width="8" stroke-linecap="round"/>' for x in range(-40, 1100, 230))


def bg_ship(cid, night=False):
    sky = ("#1A237E", "#3949AB") if night else ("#4FC3F7", "#B3E5FC")
    inner = (f'<defs><linearGradient id="{cid}-s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-s)"/>'
             + ('<circle cx="820" cy="300" r="90" fill="#FFF9C4"/><circle cx="790" cy="280" r="90" fill="#1A237E" opacity=".0"/>' if night else '<circle cx="200" cy="260" r="80" fill="#FFF59D"/>') +
             f'<rect y="760" width="1080" height="300" fill="{"#283593" if night else "#1E88E5"}"/>' + waves(820, 0, "#90CAF9") + waves(900, 0, "#64B5F6") +
             f'<rect x="880" y="120" width="40" height="980" fill="#6D4C41" stroke="{INK}" stroke-width="8"/>'
             f'<path d="M920 200 q130 180 0 420z" fill="#FFF8E1" stroke="{INK}" stroke-width="8"/>'
             f'<path d="M880 200 q-120 180 0 420z" fill="#FFF3E0" stroke="{INK}" stroke-width="8"/>'
             f'<rect y="980" width="1080" height="40" fill="#5D4037" stroke="{INK}" stroke-width="8"/>'
             + "".join(f'<rect x="{x}" y="900" width="26" height="90" fill="#795548" stroke="{INK}" stroke-width="6"/>' for x in range(20, 1080, 110)) +
             f'<rect y="1020" width="1080" height="900" fill="#A1683A"/>'
             + "".join(f'<path d="M0 {y} H1080" stroke="#7B4A26" stroke-width="7"/>' for y in range(1100, 1920, 90))
             + "".join(f'<path d="M{x} {y} v90" stroke="#7B4A26" stroke-width="6"/>' for y in range(1100, 1920, 90) for x in ((y // 90) % 2 * 160 + 80, (y // 90) % 2 * 160 + 500, (y // 90) % 2 * 160 + 860)))
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_island(cid):
    inner = (f'<defs><linearGradient id="{cid}-s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFB74D"/><stop offset="1" stop-color="#FFE0B2"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-s)"/><circle cx="540" cy="560" r="120" fill="#FFF176"/>'
             '<rect y="600" width="1080" height="1320" fill="#1E88E5"/>' + waves(680, 0, "#90CAF9") + waves(800, 0, "#64B5F6") + waves(1400, 0, "#64B5F6") + waves(1600, 0, "#90CAF9") +
             f'<ellipse cx="540" cy="1150" rx="470" ry="120" fill="#FFE082" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M190 1110 q-20 -260 40 -470" fill="none" stroke="#8D6E63" stroke-width="34" stroke-linecap="round"/>'
             f'<path d="M190 1110 q-20 -260 40 -470" fill="none" stroke="{INK}" stroke-width="6" stroke-dasharray="4 40"/>'
             + "".join(f'<path d="M230 640 q{dx} {dy} {dx*2} {dy*2+60} q{-dx} {-dy+10} {-dx*2} {-dy*2-60}z" fill="#43A047" stroke="{INK}" stroke-width="7"/>' for dx, dy in [(90, -40), (-90, -40), (110, 10), (-100, 10), (20, -80)]))
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


# ---------------- objetos ----------------
def scroll(w=380, title="CONTRATO"):
    inner = (f'<rect x="30" y="40" width="320" height="400" fill="#FFF3D6" stroke="{INK}" stroke-width="9"/>'
             f'<rect x="10" y="20" width="360" height="44" rx="22" fill="#E8D3A2" stroke="{INK}" stroke-width="9"/>'
             f'<rect x="10" y="420" width="360" height="44" rx="22" fill="#E8D3A2" stroke="{INK}" stroke-width="9"/>'
             f'<text x="190" y="128" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="46" fill="#5D4037">{title}</text>'
             + "".join(f'<path d="M70 {y} H{310 - (y * 7) % 60}" stroke="#A1887F" stroke-width="10" stroke-linecap="round"/>' for y in range(175, 360, 38)) +
             f'<circle cx="290" cy="380" r="30" fill="#C62828" stroke="{INK}" stroke-width="6"/>')
    return A.svg(inner, "0 0 380 480", w, int(w * 480 / 380))


def quill(w=200):
    inner = (f'<path d="M30 230 Q60 110 190 10 Q150 140 40 220z" fill="#fff" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
             f'<path d="M30 236 L150 60" stroke="{INK}" stroke-width="5"/>')
    return A.svg(inner, "0 0 200 240", w, int(w * 1.2))


def coin(w=80, label="8"):
    inner = (f'<circle cx="40" cy="40" r="34" fill="#FFC107" stroke="{INK}" stroke-width="6"/><circle cx="40" cy="40" r="24" fill="none" stroke="#FFE082" stroke-width="4"/>'
             f'<text x="40" y="54" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="38" fill="#8D5A00">{label}</text>')
    return A.svg(inner, "0 0 80 80", w, w)


def chest(w=380, full=True):
    pile = "".join(f'<circle cx="{x}" cy="{y}" r="24" fill="#FFC107" stroke="{INK}" stroke-width="5"/>' for x, y in
                   [(80, 150), (130, 130), (180, 120), (230, 125), (280, 140), (320, 160), (105, 165), (205, 150), (255, 160), (155, 160)]) if full else ""
    inner = (f'<path d="M30 40 q170 -90 340 0 v120 h-340z" fill="#8D5A2B" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
             f'<rect x="30" y="160" width="340" height="190" rx="10" fill="#A0652F" stroke="{INK}" stroke-width="9"/>{pile}'
             f'<rect x="30" y="160" width="340" height="40" fill="#FFB300" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="175" y="200" width="50" height="60" rx="8" fill="#FFD23F" stroke="{INK}" stroke-width="7"/>')
    return A.svg(inner, "0 -10 400 370", w, int(w * 370 / 400))


def hook(w=120):
    inner = (f'<rect x="20" y="110" width="80" height="60" rx="14" fill="#6D4C41" stroke="{INK}" stroke-width="7"/>'
             f'<path d="M60 110 V60 q0 -40 -34 -40 q-24 0 -26 26" fill="none" stroke="#B0BEC5" stroke-width="16" stroke-linecap="round"/>'
             f'<path d="M60 110 V60 q0 -40 -34 -40 q-24 0 -26 26" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" opacity=".6"/>')
    return A.svg(inner, "-10 0 120 180", w, int(w * 1.5), 'style="overflow:visible"')


def cards(w=460):
    inner = ""
    for i, (a, s) in enumerate([(-22, "A"), (0, "K"), (22, "Q")]):
        inner += (f'<g transform="rotate({a} 230 360)"><rect x="150" y="60" width="160" height="230" rx="16" fill="#fff" stroke="{INK}" stroke-width="8"/>'
                  f'<text x="175" y="115" font-family="Nunito" font-weight="900" font-size="48" fill="{"#E53935" if i != 1 else INK}">{s}</text>'
                  f'<path d="M230 150 q-40 40 0 80 q40 -40 0 -80z" fill="{"#E53935" if i != 1 else INK}"/></g>')
    return A.svg(inner, "40 20 380 300", w, int(w * 300 / 380))


def cross(w=420):
    return A.svg(f'<path d="M40 40 L380 380 M380 40 L40 380" stroke="#fff" stroke-width="70" stroke-linecap="round"/>'
                 f'<path d="M40 40 L380 380 M380 40 L40 380" stroke="#E53935" stroke-width="46" stroke-linecap="round"/>', "0 0 420 420", w, w)


def lantern(sid, w=200):
    inner = (f'<path d="M60 20 h80 l10 30 h-100z" fill="#455A64" stroke="{INK}" stroke-width="7"/>'
             f'<rect x="40" y="50" width="120" height="150" rx="16" fill="#FFF8E1" fill-opacity=".5" stroke="{INK}" stroke-width="8"/>'
             f'<path id="{sid}-flame" d="M100 90 q30 40 0 80 q-30 -40 0 -80z" fill="#FFA000" stroke="#E65100" stroke-width="5"/>'
             f'<rect x="50" y="200" width="100" height="22" fill="#455A64" stroke="{INK}" stroke-width="7"/>')
    return A.svg(inner, "0 0 200 240", w, int(w * 1.2))


def ship(w=320):
    inner = (f'<path d="M20 200 h280 l-40 70 h-200z" fill="#6D4C41" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             f'<rect x="150" y="20" width="16" height="180" fill="#5D4037"/>'
             f'<path d="M166 30 q90 70 0 150z" fill="#fff" stroke="{INK}" stroke-width="7"/><path d="M150 40 q-80 60 0 130z" fill="#fff" stroke="{INK}" stroke-width="7"/>'
             f'<rect x="166" y="6" width="50" height="30" fill="#263238"/>')
    return A.svg(inner, "0 0 320 280", w, int(w * 280 / 320))


def stack(n, w=140):
    h = 40 + n * 26
    inner = "".join(f'<ellipse cx="70" cy="{h - 30 - k*26}" rx="58" ry="20" fill="#FFC107" stroke="{INK}" stroke-width="6"/>' for k in range(n))
    return A.svg(inner, f"0 0 140 {h}", w, int(w * h / 140))


def zz(w=90):
    return A.svg(f'<text x="10" y="80" font-family="Nunito" font-weight="900" font-size="90" fill="#fff" stroke="{INK}" stroke-width="5">Z</text>', "0 0 100 100", w, w)


def rain(sid, n, t0, D, maker, x0=60, x1=1000, z=5):
    import random
    r = random.Random(len(sid) * 31 + n)
    h, js = "", ""
    for i in range(n):
        x, dl = r.randint(x0, x1), r.random() * .8
        h += L(f"{sid}-rn{i}", maker(), x, -100, z)
        js += f'tl.fromTo("#{sid}-rn{i}",{{y:0}},{{y:{r.randint(1000,1200)},rotation:{r.randint(200,600)},duration:{1.1+r.random()*.6:.2f},ease:"power1.in",immediateRender:false}},{t0+dl:.2f});'
    return h, js


def hide(sels, t):
    s = ",".join(f'"{x}"' for x in sels)
    return f'tl.set([{s}],{{opacity:0}},{t:.2f});'


def later(sel, t):
    return f'tl.set("{sel}",{{opacity:0}},0);' + pop(sel, t)


# ---------------- escenas ----------------
def s_hook(sid, D, split=.5, loop=False):
    t = D * split
    h = L(f"{sid}-bg", bg_ship(sid), 0, 0, 0) + FLASH.format(sid)
    if loop:
        h += f'<div id="{sid}-pw" class="l" style="left:40px;top:700px;z-index:3">' + pirate(f"{sid}y", ("think", "smug"), "point", 500) + '</div>'
        hx, hy = hand(500, "point")
        h += L(f"{sid}-qu", quill(170), int(40 + hx - 40), int(700 + hy - 190), 4)
        h += L(f"{sid}-sc", scroll(330), 680, 600, 4)
        h += big(f"{sid}-t", "¿Y TÚ?", 330, 160, "")
        h += big(f"{sid}-q", "¿FIRMARÍAS?", 330, 120, "y")
        js = cam(sid, D, 1.12, 1.0)
        js += f'tl.fromTo("#{sid}-pw",{{x:-400}},{{x:0,duration:.35,ease:"power2.out"}},0);' + pop(f"#{sid}-sc", .2) + pop(f"#{sid}-t", .1)
        js += hide([f"#{sid}-t"], t) + later(f"#{sid}-q", t) + swap(f"{sid}y", 0, 1, t + .1)
        js += f'tl.fromTo("#{sid}-qu",{{rotation:0}},{{rotation:14,duration:.18,yoyo:true,repeat:{int(D/.18)},immediateRender:false}},{t:.2f});'
        return h, js
    h += f'<div id="{sid}-pw" class="l" style="left:270px;top:700px;z-index:3">' + pirate(f"{sid}y", ("smug", "surprised"), "point", 540) + '</div>'
    h += big(f"{sid}-q", "¿PIRATA?", 330, 160, "y")
    h += L(f"{sid}-sc", scroll(360), 650, 560, 4, "opacity:0")
    h += big(f"{sid}-c", "¡CONTRATO!", 300, 140, "y")
    js = cam(sid, D, 1.0, 1.1, 0, -40)
    js += f'tl.fromTo("#{sid}-pw",{{y:350}},{{y:0,duration:.3,ease:"back.out(1.6)"}},0);' + pop(f"#{sid}-q", .05)
    js += flash(sid, t) + hide([f"#{sid}-q"], t) + later(f"#{sid}-c", t + .05)
    js += f'tl.to("#{sid}-pw",{{x:-230,duration:.3,ease:"power2.out"}},{t:.2f});' + swap(f"{sid}y", 0, 1, t)
    js += f'tl.fromTo("#{sid}-sc",{{opacity:0,y:-500,rotation:-20}},{{opacity:1,y:0,rotation:6,duration:.4,ease:"bounce.out"}},{t+.1:.2f});'
    return h, js


def s_vote(sid, D, split=.3, out=.7):
    t, to = D * split, D * out
    h = L(f"{sid}-bg", bg_ship(sid), 0, 0, 0)
    h += L(f"{sid}-cp", pirate(f"{sid}c", ("smug", "worried"), "hips", 480, "tri"), 300, 700, 3)
    for i, x in enumerate((560, 790)):
        h += L(f"{sid}-v{i}", pirate(f"{sid}v{i}", ("happy",), "up", 300, shirt=["#4FC3F7", "#81C784"][i], stripes=False), x, 760, 4, "opacity:0")
    h += big(f"{sid}-t", "¿CAPITÁN?", 300, 150, "")
    h += big(f"{sid}-t2", "¡A VOTAR!", 300, 150, "y")
    h += big(f"{sid}-t3", "¡FUERA!", 300, 170, "r")
    js = cam(sid, D, 1.12, 1.0)
    js += pop(f"#{sid}-t", .05) + f'tl.fromTo("#{sid}-cp",{{y:300}},{{y:0,duration:.3,ease:"back.out(1.6)"}},0);'
    js += hide([f"#{sid}-t"], t) + later(f"#{sid}-t2", t) + f'tl.to("#{sid}-cp",{{x:-280,duration:.3,ease:"power2.out"}},{t:.2f});'
    js += pop(f"#{sid}-v0", t + .1) + pop(f"#{sid}-v1", t + .22)
    js += "".join(f'tl.fromTo("#{sid}-v{i}",{{y:0}},{{y:-30,duration:.2,yoyo:true,repeat:{int((D-t)/.2)},immediateRender:false}},{t+.4+i*.1:.2f});' for i in range(2))
    js += hide([f"#{sid}-t2"], to) + later(f"#{sid}-t3", to) + swap(f"{sid}c", 0, 1, to - .25)
    js += f'tl.to("#{sid}-cp",{{x:-1200,rotation:-50,duration:.45,ease:"power2.in"}},{to+.05:.2f});' + shake(sid, to, 3, 14)
    return h, js


def s_arm(sid, D, split=.45):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFEBEE", "#EF9A9A"), 0, 0, 0)
    hx, hy = hand(520, "point")
    h += (f'<div id="{sid}-pw" class="l" style="left:280px;top:700px;z-index:3">' + pirate(f"{sid}y", ("worried", "happy"), "point", 520)
          + L(f"{sid}-hk", hook(110), int(hx - 30), int(hy - 150), 4) + '</div>')
    h += big(f"{sid}-t", "¿BRAZO<br>DERECHO?", 290, 125, "")
    h += big(f"{sid}-n", "600", 240, 230, "y")
    h += L(f"{sid}-sg", A.sign("PIEZAS DE A OCHO", 700), 190, 500, 20, "opacity:0")
    h += L(f"{sid}-ch", chest(340), 660, 700, 4, "opacity:0")
    rh, rjs = rain(sid, 16, t + .1, D, lambda: coin(80), 560, 1000)
    h += rh
    js = cam(sid, D, 1.0, 1.1)
    js += pop(f"#{sid}-t", .05) + f'tl.fromTo("#{sid}-hk",{{rotation:-20}},{{rotation:20,duration:.25,yoyo:true,repeat:3}},.1);'
    js += hide([f"#{sid}-t"], t) + later(f"#{sid}-n", t) + pop(f"#{sid}-sg", t + .15) + pop(f"#{sid}-ch", t + .05)
    js += f'tl.to("#{sid}-pw",{{x:-230,duration:.3,ease:"power2.out"}},{t:.2f});' + swap(f"{sid}y", 0, 1, t + .1) + rjs
    return h, js


def s_list(sid, D, split=.4, split2=.7):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF8E1", "#FFCC80"), 0, 0, 0)
    rows = [("BRAZO IZQ.: 500", .03), ("UN OJO: 100", split), ("UN DEDO: 100", split2)]
    for i, (txt, f) in enumerate(rows):
        h += L(f"{sid}-r{i}", A.sign(txt, 640), 30, 300 + i * 180, 5, "opacity:0")
    h += L(f"{sid}-p", pirate(f"{sid}p", ("smug", "surprised"), "hips", 400, "tri", patch=True), 650, 640, 3, "opacity:0")
    js = cam(sid, D, 1.08, 1.0)
    for i, (txt, f) in enumerate(rows):
        js += f'tl.fromTo("#{sid}-r{i}",{{x:-1100,opacity:1}},{{x:0,opacity:1,duration:.25,ease:"back.out(1.4)",immediateRender:false}},{D*f:.2f});tl.set("#{sid}-r{i}",{{opacity:1}},{D*f:.2f});'
    js += f'tl.fromTo("#{sid}-p",{{y:400,opacity:1}},{{y:0,opacity:1,duration:.3,ease:"back.out(1.6)",immediateRender:false}},.05);tl.set("#{sid}-p",{{opacity:1}},.05);'
    js += swap(f"{sid}p", 0, 1, D * split2)
    return h, js


def s_ins(sid, D, split=.5):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#E3F2FD", "#90CAF9"), 0, 0, 0)
    h += L(f"{sid}-sc", scroll(420, "SEGURO"), 330, 440, 3)
    h += L(f"{sid}-ok", A.check(200), 620, 820, 5, "opacity:0")
    h += big(f"{sid}-t", "SEGURO DE<br>ACCIDENTES", 200, 110, "y") + '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += f'<div id="{sid}-spw" class="full">' + A.bg_spiral(sid) + '</div>'
    h += L(f"{sid}-p", pirate(f"{sid}p", ("surprised", "happy"), "up", 520), 280, 720, 3)
    h += big(f"{sid}-t2", "¡SIGLO XVII!", 330, 130, "") + '</div>'
    js = cam(sid, D, 1.0, 1.1) + pop(f"#{sid}-t", .05) + pop(f"#{sid}-ok", t * .55)
    js += f'tl.fromTo("#{sid}-ok",{{rotation:-30}},{{rotation:0,duration:.3,immediateRender:false}},{t*.55:.2f});'
    js += cut(sid, "A", "B", t) + later(f"#{sid}-t2", t + .05) + swap(f"{sid}p", 0, 1, t + .3)
    js += f'tl.fromTo("#{sid}-spw",{{rotation:0,scale:1.7}},{{rotation:120,scale:1.7,duration:{D-t:.2f},ease:"none"}},{t:.2f});'
    js += bob(f"#{sid}-p", D, 12, .6)
    return h, js


def s_loot(sid, D, split=.35, split2=.65):
    t, t2 = D * split, D * split2
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_ship(sid), 0, 0, 0)
    h += L(f"{sid}-ch", chest(520), 280, 560, 3)
    h += big(f"{sid}-t", "¿BOTÍN?", 300, 170, "y")
    sh, sjs = sparkles(sid, [(250, 540, 110), (800, 600, 90), (540, 470, 80)], .2)
    h += sh + '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid + "g", "#FFF8E1", "#FFE082"), 0, 0, 0)
    xs = [40, 245, 450, 655, 860]
    for i, x in enumerate(xs):
        n = 6
        h += L(f"{sid}-k{i}", stack(n, 180), x, 980 - int(180 * (40 + n * 26) / 140), 3)
    h += L(f"{sid}-k2b", stack(6, 180), 450, 980 - 2 * int(180 * (40 + 6 * 26) / 140) + 40, 3, "opacity:0")
    h += L(f"{sid}-tri", A.svg(TRI, "30 -20 340 180", 220, 116), 430, 390, 4, "opacity:0")
    h += big(f"{sid}-t2", "A PARTES<br>IGUALES", 260, 120, "y")
    h += big(f"{sid}-t3", "CAPITÁN: ×2", 250, 120, "")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1) + pop(f"#{sid}-ch", 0, .3) + pop(f"#{sid}-t", .05) + sjs
    js += cut(sid, "A", "B", t) + later(f"#{sid}-t2", t + .05)
    js += "".join(f'tl.fromTo("#{sid}-k{i}",{{y:300}},{{y:0,duration:.25,ease:"back.out(1.6)",immediateRender:false}},{t+i*.06:.2f});' for i in range(5))
    js += hide([f"#{sid}-t2"], t2) + later(f"#{sid}-t3", t2)
    js += f'tl.fromTo("#{sid}-k2b",{{opacity:1,y:-300}},{{opacity:1,y:0,duration:.3,ease:"bounce.out",immediateRender:false}},{t2+.05:.2f});tl.set("#{sid}-k2b",{{opacity:1}},{t2+.05:.2f});'
    js += pop(f"#{sid}-tri", t2 + .3)
    return h, js


def s_cards(sid, D, split=.6):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#66BB6A", "#2E7D32"), 0, 0, 0)
    h += L(f"{sid}-cd", cards(520), 280, 470, 3)
    h += L(f"{sid}-co", stack(5, 160), 800, 820, 3) + L(f"{sid}-co2", stack(3, 160), 90, 880, 3)
    h += L(f"{sid}-x", cross(480), 300, 420, 5, "opacity:0")
    h += big(f"{sid}-t", "PROHIBIDO", 250, 150, "r") + '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_ship(sid + "n", night=True), 0, 0, 0)
    h += L(f"{sid}-p", pirate(f"{sid}p", ("happy",), "down", 480), 300, 760, 3)
    h += L(f"{sid}-ln", lantern(sid, 190), 80, 640, 4)
    h += f'<div id="{sid}-dk" class="full" style="background:#0D1033;opacity:0;z-index:6"></div>'
    for i in range(3):
        h += L(f"{sid}-z{i}", zz(90 + i * 20), 740 + i * 60, 820 - i * 100, 7, "opacity:0")
    h += big(f"{sid}-t2", "20:00", 230, 190, "y") + big(f"{sid}-t3", "¡LUCES FUERA!", 450, 110, "")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1) + pop(f"#{sid}-cd", 0, .3) + pop(f"#{sid}-t", .05)
    js += f'tl.fromTo("#{sid}-x",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:.25,ease:"power3.in"}},{t*.45:.2f});' + shake(sid, t * .45 + .25, 3, 14)
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-t2", t + .02) + later(f"#{sid}-t3", t + .25)
    js += f'tl.to("#{sid}-flame",{{scale:0,transformOrigin:"50% 100%",duration:.25}},{t+.4:.2f});tl.to("#{sid}-dk",{{opacity:.55,duration:.25}},{t+.45:.2f});'
    js += "".join(pop(f"#{sid}-z{i}", t + .6 + i * .15) for i in range(3))
    return h, js


def s_island(sid, D, split=.45):
    t = D * split
    h = L(f"{sid}-bg", bg_island(sid), 0, 0, 0)
    h += L(f"{sid}-sh2", ship(320), 700, 560, 2)
    h += L(f"{sid}-p", pirate(f"{sid}p", ("smug", "worried"), "hips", 420), 330, 470, 3)
    h += big(f"{sid}-t", "¿ROBABAS?", 250, 135, "")
    h += big(f"{sid}-t2", "¡SOLO EN<br>UNA ISLA!", 200, 115, "y")
    js = cam(sid, D, 1.06, 1.0) + pop(f"#{sid}-t", .05) + f'tl.fromTo("#{sid}-p",{{y:300}},{{y:0,duration:.3,ease:"back.out(1.6)"}},0);'
    js += hide([f"#{sid}-t"], t) + later(f"#{sid}-t2", t) + swap(f"{sid}p", 0, 1, t + .1)
    js += f'tl.to("#{sid}-sh2",{{x:600,duration:{D-t:.2f},ease:"power1.in"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-sh2",{{rotation:-3}},{{rotation:3,duration:.4,yoyo:true,repeat:{int(D/.4)}}},0);'
    return h, js


BUILDERS = {"hook": s_hook, "vote": s_vote, "arm": s_arm, "list": s_list, "ins": s_ins, "loot": s_loot,
            "cards": s_cards, "island": s_island,
            "loop": lambda sid, D, split=.5: s_hook(sid, D, split, loop=True)}

SFX_AT = {"hook": [("whoosh", .05, .18), ("boing", "split", .2)], "vote": [("pop", "split", .2), ("whoosh", "out", .2)],
          "arm": [("ding", "split", .2)], "list": [("pop", .05, .2), ("pop", "split", .2), ("pop", "split2", .2)],
          "ins": [("ding", .3, .18), ("whoosh", "split", .15)], "loot": [("ding", .05, .18), ("boing", "split2", .18)],
          "cards": [("buzz", .25, .14), ("whoosh", "split", .15)], "island": [("whoosh", "split", .15)],
          "loop": [("ding", "split", .2)]}

DISPLAY = {}


def sfx_list():
    out = []
    for sc in T["scenes"]:
        sid, kind, s, d = sc[:4]
        kw = sc[4] if len(sc) > 4 else {}
        for name, at, vol in SFX_AT.get(kind, []):
            at = kw.get(at, .5) * d if isinstance(at, str) else at * d
            out.append([f"assets/{name}.wav", round(s + at, 2), min(vol, .3)])
    return out


def write_scene(sid, kind, D, kw):
    h, js = BUILDERS[kind](sid, D, **kw)
    doc = f"""<template>
<style>{CSS_COMMON.replace('#root', '#' + sid)}</style>
<div id="{sid}" data-composition-id="{sid}" data-width="1080" data-height="1920" data-layout-allow-overflow data-layout-allow-overlap>
<div id="{sid}-cam" class="cam"><div id="{sid}-sh" class="cam">{h}</div></div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["{sid}"] = tl;
</script>
</template>"""
    open(f"{PROJ}/compositions/{sid}.html", "w").write(doc)


def write_caps(caps):
    items, js = "", ""
    for i, (text, s, e, kw) in enumerate(caps):
        words = [DISPLAY.get(w, w) for w in text.split(" ")]
        kw = [DISPLAY.get(k + ".", k + ".")[:-1] for k in kw]
        html = " ".join(f'<span class="k">{w}</span>' if kw and w.strip("¿?¡!.,:").lower() in [k.lower() for k in kw] else w for w in words)
        items += f'<div id="cp{i}" class="cap clip" data-start="{s:.2f}" data-duration="{max(.1, e - s):.2f}" data-track-index="0"><span class="in" id="cpi{i}">{html}</span></div>\n'
        js += f'tl.fromTo("#cpi{i}",{{scale:.7}},{{scale:1,duration:.16,ease:"back.out(3)"}},{s:.2f});\n'
    doc = f"""<template>
<style>
#caps{{position:absolute;inset:0}}
.cap{{position:absolute;left:40px;width:1000px;top:1080px;white-space:nowrap;text-align:center;font-family:'Nunito',sans-serif;font-weight:900;font-size:84px;line-height:1.05;color:#fff;
 -webkit-text-stroke:12px #1d1712;paint-order:stroke fill;text-shadow:0 6px 0 rgba(0,0,0,.35)}}
.cap .in{{display:inline-block}}
.cap .k{{color:#FFD23F}}
</style>
<div id="caps" data-composition-id="caps" data-width="1080" data-height="1920" data-layout-allow-overflow data-layout-allow-overlap>
{items}</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["caps"] = tl;
</script>
</template>"""
    open(f"{PROJ}/compositions/caps.html", "w").write(doc)


def main():
    os.makedirs(f"{PROJ}/compositions", exist_ok=True)
    T["sfx"] = sfx_list()
    hosts = ""
    for sc in T["scenes"]:
        sid, kind, s, d = sc[:4]
        kw = sc[4] if len(sc) > 4 else {}
        write_scene(sid, kind, d, kw)
        hosts += (f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{s:.2f}" '
                  f'data-duration="{d:.2f}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:1"></div>\n')
    write_caps(T["caps"])
    total = T["total"]
    hosts += (f'<div id="caps" data-composition-id="caps" data-composition-src="compositions/caps.html" data-start="0" data-duration="{total:.2f}" '
              f'data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:10"></div>\n')
    audio = ""
    if T.get("voice"):
        audio += f'<audio id="vo" class="clip" src="{T["voice"]}" data-start="0" data-duration="{T.get("voice_dur", total):.2f}" data-track-index="3" data-volume="1"></audio>\n'
    if T.get("music"):
        audio += f'<audio id="bgm" class="clip" src="{T["music"]}" data-start="0" data-duration="{total:.2f}" data-track-index="4" data-volume="{T.get("music_vol",0.12)}" data-fade-out="1.5"></audio>\n'
    import wave as _w
    for i, (f, s, v) in enumerate(T.get("sfx", [])):
        _x = _w.open(f"{PROJ}/{f}"); dur = _x.getnframes() / _x.getframerate(); _x.close()
        audio += f'<audio id="fx{i}" class="clip" src="{f}" data-start="{s:.2f}" data-duration="{dur:.2f}" data-track-index="{5+i%3}" data-volume="{v}"></audio>\n'
    doc = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:'Nunito';font-weight:900;src:url(assets/nunito-latin-900-normal.woff2) format('woff2')}}
@font-face{{font-family:'Nunito';font-weight:800;src:url(assets/nunito-latin-800-normal.woff2) format('woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;font-family:'Nunito',sans-serif}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.2f}" data-width="1080" data-height="1920">
{hosts}{audio}</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>"""
    open(f"{PROJ}/index.html", "w").write(doc)


main()
