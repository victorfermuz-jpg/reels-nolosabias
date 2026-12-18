"""HyperFrames: '¿Y si no te cortaras las uñas nunca más?'. Uso: python3 build.py <project_dir> <timing.json>"""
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

def sandwich(w=320):
    inner = (f'<path d="M30 150 q130 -140 260 0 z" fill="#E8B86D" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M20 160 q140 -30 280 0 l-10 22 q-130 -20 -260 0z" fill="#8BC34A" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="30" y="178" width="260" height="30" rx="10" fill="#E57373" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="30" y="206" width="260" height="56" rx="18" fill="#E8B86D" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 320 280", w, int(w * 280 / 320))

def red_x(w=300):
    inner = ('<path d="M40 40 L260 260 M260 40 L40 260" stroke="#1d1712" stroke-width="64" stroke-linecap="round"/>'
             '<path d="M40 40 L260 260 M260 40 L40 260" stroke="#E53935" stroke-width="42" stroke-linecap="round"/>')
    return A.svg(inner, "0 0 300 300", w, w)

def sky(cid, night=False):
    c1, c2 = ("#0B1030", "#2B2D6E") if night else ("#5EC8FF", "#C9F0FF")
    inner = (f'<defs><linearGradient id="{cid}-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-g)"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)

# ---------------- dibujos nuevos ----------------
import math
NAIL = "#EFD9A8"


def curl(ax, ay, r, turns=2.2, a0=math.pi / 2, dirn=1, sw=12):
    """uña enroscada: empieza en (ax, ay) y se enrolla hacia dentro"""
    cx, cy = ax - r * math.cos(a0), ay - r * math.sin(a0)
    n = int(40 * turns)
    pts = []
    for k in range(n + 1):
        th = turns * 2 * math.pi * k / n
        rad = r * (1 - .8 * k / n)
        pts.append((cx + rad * math.cos(a0 + dirn * th), cy + rad * math.sin(a0 + dirn * th)))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{sw+9}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{NAIL}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def nails_at(x, y, lvl, s=1.0):
    """uñas que cuelgan de la mano (x, y); lvl 0-3"""
    if lvl == 0:
        return ""
    r = {1: 20, 2: 38, 3: 62}[lvl] * s
    out = ""
    for i, dx in enumerate((-30, -14, 2, 18, 34)):
        rr = r * (1 - .12 * abs(i - 2))
        out += curl(x + dx * s, y - 4 * s, rr, 1.6 + .3 * lvl, math.pi / 2, 1 if i % 2 else -1, max(6, int(7 * s + lvl)))
    return out


GREY = (f'<path d="M66 190 q-16 -170 134 -172 q150 2 134 172 q-30 -96 -134 -96 q-104 0 -134 96z" fill="#CFD8DC" '
        f'stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
        '<path d="M150 238 q50 -26 100 0 q-50 14 -100 0z" fill="#ECEFF1" stroke="#1d1712" stroke-width="5"/>')


def guy(cid, exprs=("neutral",), lvl=3, w=480, old=False, arms="point"):
    front = nails_at(380, 314, lvl, 1.5) if arms == "point" else ""
    svg_ = A.character(cid, hat_kind=GREY if old else "cap_red", shirt="#8E6BBF" if old else "#F2B92B", stripes=not old,
                       exprs=exprs, arms=arms, w=w, extra_front=front)
    return svg_.replace("<svg ", '<svg style="overflow:visible" ', 1)


def hand(cid, lvl=3, w=600, bent=False):
    tips = [(110, 330), (200, 150), (285, 115), (370, 135), (450, 200)]
    fing = ""
    for i, (x, y) in enumerate(tips[1:]):
        rot = (-14, 10, -18, 22)[i] if bent else 0
        bx = x
        fing += (f'<g transform="rotate({rot} {bx} 430)"><rect x="{x-36}" y="{y}" width="72" height="{450-y}" rx="36" fill="{A.SKIN}" stroke="{INK}" stroke-width="10"/>'
                 f'<path d="M{x-20} {y+110} q20 12 40 0" stroke="{INK}" stroke-width="5" fill="none" opacity=".5"/></g>')
    thumb = (f'<g transform="rotate({-50 if not bent else -25} 180 560)"><rect x="140" y="330" width="80" height="250" rx="40" fill="{A.SKIN}" stroke="{INK}" stroke-width="10"/></g>')
    palm = (f'<rect x="150" y="400" width="340" height="330" rx="90" fill="{A.SKIN}" stroke="{INK}" stroke-width="10"/>'
            f'<rect x="190" y="720" width="260" height="190" fill="#F2B92B" stroke="{INK}" stroke-width="10"/>'
            f'<path d="M190 760 h260 M190 820 h260" stroke="#fff" stroke-width="16"/>')
    nails = ""
    if lvl == 0:
        nails = "".join(f'<rect x="{x-24}" y="{y+6}" width="48" height="34" rx="14" fill="{NAIL}" stroke="{INK}" stroke-width="6"/>' for x, y in tips[1:])
    else:
        rs = {1: (30, 30, 30, 30, 30), 2: (55, 60, 62, 58, 52), 3: (95, 92, 108, 98, 86)}[lvl]
        dirs = (-1, -1, 1, 1, 1)
        for i, ((x, y), r) in enumerate(zip(tips, rs)):
            if i == 0:
                x, y = 40, 380
            nails += curl(x, y + 10, r, 1.6 + .35 * lvl, math.pi / 2 if i else math.pi, dirs[i], 12 + 2 * lvl)
    inner = f'{thumb}{palm}{fing}<g id="{cid}-nl">{nails}</g>'
    return A.svg(inner, "-170 -260 900 1180", w, int(w * 1180 / 900), 'style="overflow:visible"')


def scissors(cid, w=560):
    b1 = (f'<g id="{cid}-b1"><path d="M300 300 L560 40 q20 -10 22 12 L330 330z" fill="#CFD8DC" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
          f'<circle cx="190" cy="430" r="80" fill="none" stroke="#E53935" stroke-width="36"/><circle cx="190" cy="430" r="80" fill="none" stroke="{INK}" stroke-width="6"/>'
          f'<path d="M250 370 L310 310" stroke="#E53935" stroke-width="40" stroke-linecap="round"/></g>')
    b2 = (f'<g id="{cid}-b2"><path d="M300 300 L40 40 q-20 -10 -22 12 L270 330z" fill="#ECEFF1" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
          f'<circle cx="410" cy="430" r="80" fill="none" stroke="#E53935" stroke-width="36"/><circle cx="410" cy="430" r="80" fill="none" stroke="{INK}" stroke-width="6"/>'
          f'<path d="M350 370 L290 310" stroke="#E53935" stroke-width="40" stroke-linecap="round"/></g>')
    inner = f'{b2}{b1}<circle cx="300" cy="306" r="18" fill="#90A4AE" stroke="{INK}" stroke-width="8"/>'
    return A.svg(inner, "0 0 600 530", w, int(w * 530 / 600))


def ruler(w=150, h=900):
    marks = "".join(f'<path d="M0 {40+k*41} h{60 if k%5==0 else 34}" stroke="{INK}" stroke-width="6"/>' for k in range(21))
    inner = (f'<rect x="5" y="5" width="140" height="{h-10}" rx="14" fill="#FFD23F" stroke="{INK}" stroke-width="10"/>{marks}'
             f'<text x="100" y="70" font-family="Nunito" font-weight="900" font-size="44" fill="{INK}" text-anchor="middle">2m</text>')
    return A.svg(inner, f"0 0 150 {h}", w, h)


def car(color, w=480):
    inner = (f'<path d="M20 180 v-60 q0 -20 20 -24 l70 -10 l60 -60 q14 -12 34 -12 h150 q20 0 34 14 l56 58 l50 8 q24 4 24 28 v58z" '
             f'fill="{color}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M180 40 h70 v50 h-118z M280 40 h60 l48 50 h-108z" fill="#B3E5FC" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
             f'<circle cx="110" cy="190" r="40" fill="#37474F" stroke="{INK}" stroke-width="9"/><circle cx="110" cy="190" r="14" fill="#CFD8DC"/>'
             f'<circle cx="370" cy="190" r="40" fill="#37474F" stroke="{INK}" stroke-width="9"/><circle cx="370" cy="190" r="14" fill="#CFD8DC"/>')
    return A.svg(inner, "0 0 480 240", w, int(w * 240 / 480))


def long_nail(w=1000):
    pts = " L".join(f"{20 + k*24:.0f} {60 + 26*math.sin(k*.7):.1f}" for k in range(41))
    d = "M" + pts
    inner = (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
             f'<path d="{d}" fill="none" stroke="{NAIL}" stroke-width="18" stroke-linecap="round"/>')
    return A.svg(inner, "0 0 1000 120", w, int(w * 120 / 1000))


def bg_road(cid):
    inner = (f'<defs><linearGradient id="{cid}-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5EC8FF"/><stop offset="1" stop-color="#C9F0FF"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-g)"/><rect y="1000" width="1080" height="920" fill="#546E7A"/>'
             f'<path d="M0 1000 h1080" stroke="{INK}" stroke-width="10"/><path d="M0 1160 h1080" stroke="#FFF59D" stroke-width="14" stroke-dasharray="70 50"/>'
             f'<rect y="900" width="1080" height="100" fill="#7CB342"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_museum(cid):
    frames = "".join(f'<rect x="{x}" y="320" width="170" height="220" fill="#FFF8E1" stroke="#C9A227" stroke-width="16"/>' for x in (40, 870))
    inner = (f'<rect width="1080" height="1920" fill="#7B2D3B"/>{frames}'
             f'<path d="M0 260 h1080" stroke="#C9A227" stroke-width="14"/>'
             f'<rect y="1260" width="1080" height="660" fill="#A1673A"/>'
             + "".join(f'<path d="M0 {1260+k*60} h1080" stroke="#8D5530" stroke-width="5"/>' for k in range(11)) +
             f'<path d="M0 1260 h1080" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def vitrina(cid, w=620):
    inner = (f'<rect x="60" y="760" width="500" height="200" fill="#ECEFF1" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="40" y="740" width="540" height="40" fill="#CFD8DC" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="150" y="820" width="320" height="80" rx="10" fill="#C9A227" stroke="{INK}" stroke-width="7"/>'
             f'<text x="310" y="878" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="48" fill="{INK}">+9 METROS</text>')
    glass = (f'<rect x="50" y="20" width="520" height="720" fill="rgba(200,240,255,.25)" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M110 80 l90 -40 M110 160 l170 -80 M480 620 l60 -30" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity=".7"/>')
    return A.svg(inner + glass, "0 0 620 970", w, int(w * 970 / 620))


def red_x2(w):
    return red_x(w)


# ---------------- escenas ----------------
def s_hook(sid, D, split=.5, loop=False):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF3D1", "#FFD98A"), 0, 0, 0)
    h += L(f"{sid}-sp", A.bg_spiral(sid + "s"), 0, 0, 1, "opacity:0")
    h += f'<div class="l" style="left:0;top:1260px;width:1080px;height:660px;background:#E0B872;border-top:10px solid #1d1712;z-index:2"></div>'
    h += L(f"{sid}-ch", guy(f"{sid}c", ("surprised", "happy") if loop else ("smug", "surprised"), 3, 540), 180, 560, 5)
    if loop:
        h += big(f"{sid}-q", "¿SIN<br>CORTAR?", 260, 150, "y")
        h += big(f"{sid}-sn", "¿SÍ O NO?", 300, 150, "y")
    else:
        h += L(f"{sid}-scc", scissors(sid + "x", 300), 80, 280, 6)
        h += L(f"{sid}-xx", red_x(300), 80, 280, 7)
        h += big(f"{sid}-q", "¡9 METROS!", 300, 160, "y")
    t = D * split
    js = bob(f"#{sid}-ch", D, 8, .8)
    if loop:
        js += cam(sid, D, 1.12, 1.0)
        js += f'tl.set("#{sid}-sn",{{opacity:0}},0);' + pop(f"#{sid}-q", .2)
        js += f'tl.to("#{sid}-q",{{opacity:0,duration:.15}},{D*.62:.2f});' + pop(f"#{sid}-sn", D * .64)
        js += swap(f"{sid}c", 0, 1, D * .62)
    else:
        js += cam(sid, t, 1.0, 1.08)
        js += pop(f"#{sid}-scc", 0, .3) + f'tl.fromTo("#{sid}-xx",{{scale:2.4}},{{scale:1,duration:.25,ease:"power3.in"}},.35);'
        js += f'tl.to(["#{sid}-scc","#{sid}-xx"],{{opacity:0,duration:.15}},{t:.2f});'
        js += f'tl.fromTo("#{sid}-cam",{{scale:1.0}},{{scale:1.06,duration:{D-t:.2f},ease:"sine.out",immediateRender:false}},{t:.2f});'
        js += f'tl.to("#{sid}-sp",{{opacity:1,duration:.15}},{t:.2f});tl.fromTo("#{sid}-sp",{{rotation:0,scale:1.7}},{{rotation:40,scale:1.7,duration:{D-t:.2f},ease:"none"}},{t:.2f});'
        js += shake(sid, t, 4, 16) + swap(f"{sid}c", 0, 1, t)
        js += f'tl.set("#{sid}-q",{{opacity:0}},0);' + pop(f"#{sid}-q", t + .05)
    return h, js


def s_start(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", sky(sid), 0, 0, 0)
    h += f'<div class="l" style="left:0;top:1200px;width:1080px;height:720px;background:#E8A33D;border-top:10px solid #1d1712;z-index:1"></div>'
    h += L(f"{sid}-sg", A.sign("INDIA", 440), 320, 290, 20)
    h += big(f"{sid}-ag", "14 AÑOS", 470, 150, "y")
    h += L(f"{sid}-ch", guy(f"{sid}c", ("happy", "smug"), 0, 440, arms="hips"), 320, 700, 3)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "g", "#FFF8E1", "#FFE082"), 0, 0, 0)
    h += big(f"{sid}-tt", "SOLO LA<br>IZQUIERDA", 250, 120, "y")
    h += L(f"{sid}-hd", hand(sid + "h", 0, 520), 280, 420, 3)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.1, 0, -40)
    js += pop(f"#{sid}-sg", .05) + pop(f"#{sid}-ag", .3) + swap(f"{sid}c", 0, 1, t * .5)
    js += f'tl.fromTo("#{sid}-ch",{{x:-500}},{{x:0,duration:.45,ease:"power2.out"}},0);'
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.12}},{{scale:1,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += f'tl.set("#{sid}-tt",{{opacity:0}},0);' + pop(f"#{sid}-tt", t + .05) + pop(f"#{sid}-hd", t + .15, .4, .5)
    js += f'tl.fromTo("#{sid}-hd",{{rotation:-6}},{{rotation:6,duration:.3,yoyo:true,repeat:{max(1,int((D-t)/.3)-1)},ease:"sine.inOut"}},{t+.5:.2f});'
    return h, js


def s_years(sid, D, q=.4, d=.7):
    tq, td = D * q, D * d
    h = L(f"{sid}-day", sky(sid), 0, 0, 0)
    h += L(f"{sid}-nt", sky(sid + "n", True), 0, 0, 1, "opacity:0")
    h += f'<div class="l" style="left:0;top:1200px;width:1080px;height:720px;background:#E8A33D;border-top:10px solid #1d1712;z-index:2"></div>'
    h += L(f"{sid}-cal", year_cal(sid, ("1962", "1992", "2018"), 380), 60, 300, 4)
    h += big(f"{sid}-n", f'<span id="{sid}-n0">10</span><span id="{sid}-n1" style="display:none">40</span><span id="{sid}-n2" style="display:none">66</span>', 650, 230, "y", 6)
    h += f'<div class="l" style="left:30px;top:900px;width:460px;text-align:center;z-index:6"><div class="big" style="position:relative;width:460px;font-size:90px">AÑOS</div></div>'
    for i, lvl in enumerate((1, 2, 3)):
        h += L(f"{sid}-g{i}", guy(f"{sid}c{i}", (("neutral", "think", "worried")[i],), lvl, 480), 470, 640, 5, "" if i == 0 else "opacity:0")
    js = cam(sid, D, 1.0, 1.08)
    js += f'tl.fromTo("#{sid}-nt",{{opacity:0}},{{opacity:.85,duration:.25,yoyo:true,repeat:{max(1,int(D/.25)-1)}}},0);'
    js += pop(f"#{sid}-cal", 0, .3) + pop(f"#{sid}-n", .05, .3)
    for i, tt in ((1, tq), (2, td)):
        js += f'tl.set("#{sid}-n{i-1}",{{display:"none"}},{tt:.2f});tl.set("#{sid}-n{i}",{{display:"inline"}},{tt:.2f});'
        js += f'tl.set("#{sid}-y{i-1}",{{opacity:0}},{tt:.2f});tl.set("#{sid}-y{i}",{{opacity:1}},{tt:.2f});'
        js += f'tl.set("#{sid}-g{i-1}",{{opacity:0}},{tt:.2f});tl.set("#{sid}-g{i}",{{opacity:1}},{tt:.2f});'
        js += f'tl.fromTo("#{sid}-n",{{scale:1.5}},{{scale:1,duration:.3,ease:"back.out(2)"}},{tt:.2f});'
        js += f'tl.fromTo("#{sid}-g{i}",{{scale:1.1}},{{scale:1,duration:.3,ease:"back.out(2)"}},{tt:.2f});'
    return h, js


def s_curls(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-hd", hand(sid + "h", 3, 640), 220, 280, 3)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "g", "#E3F2FD", "#90CAF9"), 0, 0, 0)
    h += big(f"{sid}-t1", "PULGAR:", 250, 120, "")
    h += big(f"{sid}-t2", "¡CASI 2 M!", 390, 140, "y")
    h += L(f"{sid}-ru", ruler(140, 860), 60, 300, 4)
    h += L(f"{sid}-hd2", hand(sid + "k", 3, 480), 420, 600, 3)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.18, 0, 60)
    js += pop(f"#{sid}-hd", 0, .35, .6)
    js += f'tl.fromTo("#{sid}h-nl",{{rotation:-4,svgOrigin:"300 300"}},{{rotation:4,svgOrigin:"300 300",duration:.4,yoyo:true,repeat:{max(1,int(t/.4)-1)},ease:"sine.inOut"}},0);'
    js += f'tl.fromTo("#{sid}-bg",{{rotation:0,scale:1.7}},{{rotation:30,scale:1.7,duration:{t:.2f},ease:"none"}},0);'
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.set(["#{sid}-t1","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t1", t + .02) + pop(f"#{sid}-t2", t + .25)
    js += f'tl.fromTo("#{sid}-ru",{{scaleY:0,transformOrigin:"50% 100%"}},{{scaleY:1,duration:.5,ease:"power2.out"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-hd2",{{x:400}},{{x:0,duration:.4,ease:"power2.out"}},{t:.2f});'
    return h, js


def s_hand(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", A.bg_cream(sid, "#FFEBEE", "#EF9A9A"), 0, 0, 0)
    h += f'<div class="l" style="left:0;top:1260px;width:1080px;height:660px;background:#C62828;border-top:10px solid #1d1712;z-index:1"></div>'
    h += big(f"{sid}-kg", "¡PESAN!", 300, 150, "r")
    h += L(f"{sid}-ch", guy(f"{sid}c", ("worried",), 3, 520), 200, 600, 3)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "g", "#FFF3E0", "#FFCC80"), 0, 0, 0)
    h += big(f"{sid}-no", "NO SE<br>ABRE", 240, 130, "r")
    h += L(f"{sid}-hd", hand(sid + "h", 3, 560, bent=True), 260, 560, 3)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.1, 0, -30)
    js += f'tl.set("#{sid}-kg",{{opacity:0}},0);' + pop(f"#{sid}-kg", .15)
    js += f'tl.fromTo("#{sid}-ch",{{rotation:0,transformOrigin:"50% 100%"}},{{rotation:7,duration:{max(.3,t-.2):.2f},ease:"sine.in"}},.1);'
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.1}},{{scale:1,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += f'tl.set("#{sid}-no",{{opacity:0}},0);' + pop(f"#{sid}-no", t + .1)
    js += f'tl.fromTo("#{sid}-hd",{{x:-14}},{{x:14,duration:.08,yoyo:true,repeat:7,ease:"none"}},{t+.4:.2f});'
    return h, js


def s_total(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += big(f"{sid}-t", "+9<br>METROS", 280, 190, "y")
    h += L(f"{sid}-hd", hand(sid + "h", 3, 500), 300, 640, 3)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", bg_road(sid + "r"), 0, 0, 0)
    h += big(f"{sid}-t2", "= 2 COCHES", 300, 140, "y")
    h += L(f"{sid}-ln", long_nail(1040), 20, 610, 4)
    h += L(f"{sid}-c1", car("#E53935", 500), 30, 760, 3) + L(f"{sid}-c2", car("#1E88E5", 500), 545, 760, 3)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.1)
    js += f'tl.fromTo("#{sid}-bg",{{rotation:0,scale:1.7}},{{rotation:-30,scale:1.7,duration:{t:.2f},ease:"none"}},0);'
    js += pop(f"#{sid}-t", .05) + pop(f"#{sid}-hd", .15, .4, .6)
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-c1",{{x:-600}},{{x:0,duration:.4,ease:"power2.out"}},{t:.2f});tl.fromTo("#{sid}-c2",{{x:700}},{{x:0,duration:.4,ease:"power2.out"}},{t+.1:.2f});'
    js += f'tl.fromTo("#{sid}-ln",{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:.6,ease:"power2.out"}},{t+.35:.2f});'
    js += f'tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .2)
    return h, js


def s_cut(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", sky(sid), 0, 0, 0)
    h += f'<div class="l" style="left:0;top:1200px;width:1080px;height:720px;background:#90A4AE;border-top:10px solid #1d1712;z-index:1"></div>'
    h += L(f"{sid}-cal", year_cal(sid, ("2018",), 380), 350, 280, 4)
    h += L(f"{sid}-sg", A.sign("82 AÑOS", 420), 60, 640, 20)
    h += L(f"{sid}-ch", guy(f"{sid}c", ("think", "happy"), 3, 480, old=True), 430, 640, 3)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "g", "#E8EAF6", "#9FA8DA"), 0, 0, 0)
    h += L(f"{sid}-ny", A.sign("NUEVA YORK", 620, wood=False), 230, 280, 20)
    h += L(f"{sid}-sc", scissors(sid + "x", 560), 260, 470, 4)
    for i in range(4):
        h += f'<div id="{sid}-f{i}" class="l" style="left:{180+i*190}px;top:520px;z-index:3;opacity:0">{A.svg(curl(80, 20, 55, 2.2, -math.pi/2, 1 if i%2 else -1, 14), "0 0 170 170", 150, 150)}</div>'
    h += big(f"{sid}-ch2", "¡CHAS!", 880, 120, "y")
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.08, 0, -30)
    js += pop(f"#{sid}-cal", .05, .3) + pop(f"#{sid}-sg", .4) + swap(f"{sid}c", 0, 1, t * .6)
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += pop(f"#{sid}-ny", t)
    js += f'tl.fromTo("#{sid}x-b1",{{rotation:-18,svgOrigin:"300 306"}},{{rotation:0,svgOrigin:"300 306",duration:.12,yoyo:true,repeat:3,ease:"power3.in"}},{t+.1:.2f});'
    js += f'tl.fromTo("#{sid}x-b2",{{rotation:18,svgOrigin:"300 306"}},{{rotation:0,svgOrigin:"300 306",duration:.12,yoyo:true,repeat:3,ease:"power3.in"}},{t+.1:.2f});'
    for i in range(4):
        js += f'tl.fromTo("#{sid}-f{i}",{{opacity:1,y:0,rotation:0}},{{opacity:1,y:{300+i*40},rotation:{(-1)**i*120},duration:.9,ease:"power2.in",immediateRender:false}},{t+.25+i*.08:.2f});'
        js += f'tl.set("#{sid}-f{i}",{{opacity:0}},{t+1.2+i*.08:.2f});'
    js += f'tl.set("#{sid}-ch2",{{opacity:0}},0);' + pop(f"#{sid}-ch2", t + .2)
    return h, js


def s_museum(sid, D, split=.5):
    h = L(f"{sid}-bg", bg_museum(sid), 0, 0, 0)
    h += L(f"{sid}-sg", A.sign("MUSEO", 420), 330, 300, 20)
    h += L(f"{sid}-vt", vitrina(sid + "v", 560), 260, 470, 3)
    h += L(f"{sid}-hd", hand(sid + "h", 3, 300), 390, 520, 4)
    h += L(f"{sid}-t1", traveller(f"{sid}a", "#4FC3F7", "cap_blue", ("surprised",), "point", 300), -30, 760, 5)
    h += L(f"{sid}-t2", traveller(f"{sid}b", "#81C784", "visor", ("happy",), "up", 300), 800, 760, 5)
    for i in range(4):
        h += f'<div id="{sid}-st{i}" class="big y" style="left:{(300,700,340,720)[i]-540}px;top:{(560,600,940,900)[i]}px;font-size:80px;z-index:6;opacity:0">✦</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.05)
    js += pop(f"#{sid}-sg", .05) + pop(f"#{sid}-vt", 0, .35, .7) + pop(f"#{sid}-hd", .2, .35, .5)
    js += f'tl.fromTo("#{sid}-t1",{{x:-300}},{{x:0,duration:.35}},.1);tl.fromTo("#{sid}-t2",{{x:300}},{{x:0,duration:.35}},.2);'
    js += f'tl.fromTo("#{sid}-cam",{{scale:1.05,y:0}},{{scale:1.22,y:60,duration:{D-t:.2f},ease:"sine.inOut",immediateRender:false}},{t:.2f});'
    js += f'tl.to("#{sid}-sg",{{opacity:0,duration:.15}},{t:.2f});'
    for i in range(4):
        js += f'tl.fromTo("#{sid}-st{i}",{{opacity:1,scale:0}},{{opacity:1,scale:1.2,duration:.3,yoyo:true,repeat:1,immediateRender:false}},{t+.1+i*.15:.2f});'
    return h, js


def traveller(cid, shirt, hat="cap_red", exprs=("happy",), arms="up", w=360):
    return A.character(cid, hat_kind=hat, shirt=shirt, exprs=exprs, arms=arms, w=w)


def year_cal(cid, years, w=420):
    txt = "".join(f'<text id="{cid}-y{i}" x="230" y="290" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="140" fill="{INK}" opacity="{1 if i==0 else 0}">{y}</text>' for i, y in enumerate(years))
    inner = (f'<rect x="10" y="30" width="440" height="330" rx="30" fill="#fff" stroke="{INK}" stroke-width="12"/>'
             f'<path d="M10 60 q0 -30 30 -30 h380 q30 0 30 30 v60 h-440z" fill="#1E88E5" stroke="{INK}" stroke-width="12"/>{txt}')
    return A.svg(inner, "0 0 460 380", w, int(w * 380 / 460))


BUILDERS = {"hook": s_hook, "start": s_start, "years": s_years, "curls": s_curls, "hand": s_hand,
            "total": s_total, "cut": s_cut, "museum": s_museum,
            "loop": lambda sid, D: s_hook(sid, D, .35, loop=True)}

SFX_AT = {"hook": [("whoosh", .1, .15), ("boing", "split", .2)], "start": [("pop", .1, .2), ("whoosh", "split", .15)],
          "years": [("pop", "q", .2), ("pop", "d", .22)], "curls": [("bubble", .1, .14), ("ding", "split", .2)],
          "hand": [("buzz", .2, .12), ("pop", "split", .18)], "total": [("pop", .1, .18), ("whoosh", "split", .18)],
          "cut": [("pop", .1, .18), ("pop", "split", .22)], "museum": [("ding", .2, .2), ("bubble", "split", .14)],
          "loop": [("ding", .3, .2)]}


def sfx_list():
    out = []
    for sc in T["scenes"]:
        sid, kind, s, d = sc[:4]
        kw = sc[4] if len(sc) > 4 else {}
        for name, at, vol in SFX_AT.get(kind, []):
            if at in ("split", "q", "d"):
                at = kw.get(at, .5) * d
            elif isinstance(at, str):
                at = float(at[1:]) * d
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
        words = text.split(" ")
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
