"""HyperFrames: '¿Y si nacieras noble en el Japón antiguo?'. Uso: python3 build.py <project_dir> <timing.json>"""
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


# ---------------- caras: sin cejas (nb), manchas en la frente (hm), dientes negros (bt) ----------------
SMUDGE = ('<ellipse cx="{x}" cy="116" rx="34" ry="21" fill="#2b2522" opacity=".35"/>'
          '<ellipse cx="{x}" cy="116" rx="25" ry="15" fill="#2b2522"/>')
BLACK_TEETH = (f'<path d="M148 244 q52 70 104 0 z" fill="#5b2320" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
               '<path d="M153 248 h94 q-6 16 -14 22 h-66 q-8 -6 -14 -22z" fill="#121212"/>'
               '<path d="M176 249 v20 M200 249 v22 M224 249 v20" stroke="#3a3a3a" stroke-width="3"/>'
               '<path d="M160 252 h20" stroke="#555" stroke-width="3" stroke-linecap="round"/>')


def face2(expr, cid, i):
    fl = expr.split(":")
    base, fl = fl[-1], set(fl[:-1])
    op = 1 if i == 0 else 0
    br = "" if "nb" in fl else A.brows(base)
    hm = (SMUDGE.format(x=150) + SMUDGE.format(x=250)) if "hm" in fl else ""
    mo = BLACK_TEETH if "bt" in fl else A.mouth(base)
    return (f'<g id="{cid}-f{i}" opacity="{op}">{hm}<g class="eyes" style="transform-origin:200px 200px">{A.eyes(base, cid)}</g>'
            f'{br}{mo}</g>')


A.face = face2  # art.character usa esta función para dibujar las caras

HAIR_N = (f'<path d="M58 215 C52 -40 348 -40 342 215 C330 130 285 92 200 90 C115 92 70 130 58 215z" fill="#151515" '
          f'stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
          f'<ellipse cx="200" cy="18" rx="50" ry="38" fill="#151515" stroke="{INK}" stroke-width="8"/>'
          '<path d="M156 36 h88" stroke="#E53935" stroke-width="12" stroke-linecap="round"/>')
KIMONO = (f'<path d="M158 322 L200 396 L242 322" fill="none" stroke="#fff" stroke-width="13" stroke-linejoin="round"/>'
          f'<rect x="134" y="428" width="132" height="28" fill="#FFD23F" stroke="{INK}" stroke-width="6"/>')


def noble(cid, exprs=("smug",), arms="down", w=520, shirt="#B71C1C"):
    return A.character(cid, hat_kind=HAIR_N, shirt=shirt, exprs=exprs, arms=arms, skin="#FFFFFF", extra_front=KIMONO, w=w)


def you(cid, exprs=("surprised",), arms="down", w=480):
    return A.character(cid, hat_kind="cap_blue", shirt="#F2B92B", stripes=True, exprs=exprs, arms=arms, w=w)


# primer plano de la cara (w=1200): escala 2,5. Cara centrada en (540, CY)
CY = 720
def fx(x): return (x + 40) * 2.5 - 60
def fy(y): return (y + 60) * 2.5 + CY - 637.5


def closeup(sid, exprs, z=3):
    return L(f"{sid}-cu", noble(f"{sid}c", exprs, "down", w=1200), -60, int(CY - 637.5), z)


# ---------------- decorados ----------------
def bg_japan(cid):
    import random
    r = random.Random(7)
    petals = "".join(f'<ellipse cx="{r.randint(0,1080)}" cy="{r.randint(250,1450)}" rx="12" ry="8" fill="#F8BBD0" opacity=".9" transform="rotate({r.randint(0,180)})"/>' for _ in range(0))
    blossoms = "".join(f'<circle cx="{x}" cy="{y}" r="{r.randint(38,70)}" fill="{r.choice(["#F8BBD0","#F48FB1","#FCE4EC"])}" stroke="{INK}" stroke-width="5"/>'
                       for x, y in [(60, 260), (150, 200), (250, 280), (90, 380), (210, 380), (330, 210), (980, 300), (900, 240), (1040, 420), (860, 380)])
    pagoda = ""
    for k, (w, y) in enumerate([(380, 1050), (320, 900), (260, 760), (200, 630)]):
        pagoda += (f'<rect x="{540-w/2+40}" y="{y}" width="{w-80}" height="{150 if k==0 else 130}" fill="#C62828" stroke="{INK}" stroke-width="8"/>'
                   f'<path d="M{540-w/2-30} {y+10} Q540 {y-60} {540+w/2+30} {y+10} L{540+w/2-20} {y+30} H{540-w/2+20}z" fill="#3E2723" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
    pagoda += f'<path d="M540 560 v-90" stroke="{INK}" stroke-width="10"/><circle cx="540" cy="470" r="14" fill="#FFD23F" stroke="{INK}" stroke-width="6"/>'
    inner = (f'<defs><linearGradient id="{cid}-s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFCC80"/><stop offset="1" stop-color="#FFF3E0"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-s)"/>'
             '<circle cx="540" cy="760" r="300" fill="#FF7043" opacity=".85"/>'
             '<path d="M0 1150 L220 880 L380 1060 L600 820 L820 1080 L960 940 L1080 1060 V1920 H0z" fill="#B39DDB" opacity=".7"/>'
             f'<g>{pagoda}</g>'
             f'<path d="M0 230 Q160 300 360 220 M1080 320 Q960 360 840 300" stroke="#4E342E" stroke-width="22" fill="none" stroke-linecap="round"/>{blossoms}'
             '<rect y="1200" width="1080" height="720" fill="#A1887F"/>'
             + "".join(f'<path d="M0 {y} H1080" stroke="#8D6E63" stroke-width="6"/>' for y in range(1260, 1920, 70)) +
             f'<path d="M0 1200 H1080" stroke="{INK}" stroke-width="10"/>{petals}')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_court(cid):
    shoji = "".join(f'<path d="M{x} 200 V1300" stroke="#8D6E63" stroke-width="6"/>' for x in range(90, 1080, 90))
    shoji += "".join(f'<path d="M0 {y} H1080" stroke="#8D6E63" stroke-width="6"/>' for y in range(290, 1300, 110))
    posts = "".join(f'<rect x="{x}" y="160" width="46" height="1160" fill="#5D4037" stroke="{INK}" stroke-width="6"/>' for x in (0, 360, 700, 1040))
    tatami = "".join(f'<path d="M{x} 1300 L{540+(x-540)*2} 1920" stroke="#7E8F3C" stroke-width="10"/>' for x in range(-360, 1500, 240))
    lant = "".join(f'<g><path d="M{x} 160 v60" stroke="{INK}" stroke-width="5"/><ellipse cx="{x}" cy="270" rx="44" ry="56" fill="#E53935" stroke="{INK}" stroke-width="7"/>'
                   f'<path d="M{x-40} 255 h80 M{x-40} 285 h80" stroke="#B71C1C" stroke-width="5"/></g>' for x in (200, 880))
    inner = (f'<rect width="1080" height="1920" fill="#FBF0D9"/>{shoji}{posts}'
             f'<rect y="0" width="1080" height="180" fill="#4E342E"/><path d="M0 180 H1080" stroke="{INK}" stroke-width="10"/>{lant}'
             '<rect y="1300" width="1080" height="620" fill="#C9C26A"/>' + tatami +
             f'<path d="M0 1300 H1080" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


# ---------------- objetos ----------------
def tweezers(w=260):
    inner = (f'<path d="M20 20 L230 70 L30 60z" fill="#CFD8DC" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             f'<path d="M20 20 L230 70" stroke="#fff" stroke-width="4" opacity=".7"/>')
    return A.svg(inner, "0 0 250 90", w, int(w * 90 / 250))


def brush(w=300):
    inner = (f'<path d="M20 20 L230 170" stroke="#8D5A2B" stroke-width="22" stroke-linecap="round"/>'
             f'<path d="M20 20 L230 170" stroke="{INK}" stroke-width="30" stroke-linecap="round" opacity=".0"/>'
             f'<path d="M222 160 l34 26 q20 30 6 40 q-30 0 -50 -22z" fill="#151515" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 280 240", w, int(w * 240 / 280))


def brow_piece(w=200, flip=False):
    d = "M10 60 q80 -60 170 -10" if not flip else "M10 50 q90 -50 170 10"
    return A.svg(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>', "0 0 190 80", w, int(w * 80 / 190))


def tooth(cid, w=360, color="#151515", shine=True):
    inner = (f'<path d="M40 60 q0 -50 60 -50 q40 0 60 20 q20 -20 60 -20 q60 0 60 50 q0 80 -30 140 q-20 110 -50 110 q-25 0 -30 -90 q-10 -30 -20 0 q-5 90 -30 90 q-30 0 -50 -110 q-30 -60 -30 -140z" '
             f'fill="{color}" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>')
    if shine:
        inner += '<path d="M80 60 q10 -24 40 -26" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity=".55" fill="none"/>'
    return A.svg(inner, "0 0 320 330", w, int(w * 330 / 320))


def charcoal(w=360):
    inner = (f'<path d="M20 200 l40 -90 l90 -30 l50 50 l-20 90 l-100 20z" fill="#222" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M180 210 l30 -110 l80 -10 l50 70 l-40 70 l-90 10z" fill="#2E2E2E" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M110 120 l80 -80 l70 20 l0 60 l-80 40z" fill="#1A1A1A" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             '<path d="M80 130 l30 -12 M230 110 l30 0 M150 70 l26 -20" stroke="#777" stroke-width="7" stroke-linecap="round"/>')
    return A.svg(inner, "0 0 360 260", w, int(w * 260 / 360))


def pot(cid, w=520):
    inner = (f'<ellipse cx="260" cy="90" rx="230" ry="60" fill="#5D4037" stroke="{INK}" stroke-width="12"/>'
             f'<ellipse id="{cid}-liq" cx="260" cy="96" rx="200" ry="44" fill="#C8A96B"/>'
             f'<ellipse id="{cid}-blk" cx="260" cy="96" rx="200" ry="44" fill="#111" opacity="0"/>'
             f'<path d="M30 90 q0 260 230 260 q230 0 230 -260" fill="#8D6E63" stroke="{INK}" stroke-width="12"/>'
             f'<path d="M80 170 q180 60 360 0" stroke="#6D4C41" stroke-width="10" fill="none"/>')
    return A.svg(inner, "0 0 520 370", w, int(w * 370 / 520))


def nail(w=120):
    inner = (f'<rect x="10" y="6" width="60" height="16" rx="5" fill="#8D6E63" stroke="{INK}" stroke-width="6"/>'
             f'<path d="M32 22 h16 l-4 110 l-4 14 l-4 -14z" fill="#A1887F" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
             '<circle cx="40" cy="70" r="7" fill="#D84315" opacity=".7"/>')
    return A.svg(inner, "0 0 80 150", w * 80 // 150, w)


def vinegar(w=220):
    inner = (f'<path d="M70 10 h60 v70 q50 30 50 90 v200 q0 20 -20 20 h-120 q-20 0 -20 -20 v-200 q0 -60 50 -90z" fill="#FFF8E1" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             '<path d="M30 200 h140 v120 q0 12 -12 12 h-116 q-12 0 -12 -12z" fill="#D4C08A" opacity=".8"/>'
             f'<rect x="60" y="0" width="80" height="34" rx="8" fill="#E53935" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="44" y="170" width="112" height="70" rx="10" fill="#fff" stroke="{INK}" stroke-width="6"/>'
             '<text x="100" y="218" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="30" fill="#1d1712">VINAGRE</text>')
    return A.svg(inner, "0 0 200 350", w, int(w * 350 / 200))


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


# ---------------- escenas ----------------
def s_hook(sid, D, split=.5, loop=False):
    h = L(f"{sid}-bg", bg_japan(sid), 0, 0, 0) + FLASH.format(sid)
    t = D * split
    if loop:
        h += L(f"{sid}-nb", noble(f"{sid}n", ("nb:hm:bt:happy",), "hips", w=460), 20, 720, 3)
        h += L(f"{sid}-yo", you(f"{sid}y", ("surprised", "worried"), "down", w=440), 600, 760, 3)
        h += big(f"{sid}-q", "¿TE<br>ATREVES?", 300, 150, "y")
        js = cam(sid, D, 1.12, 1.0)
        js += f'tl.fromTo("#{sid}-nb",{{x:-400}},{{x:0,duration:.4,ease:"power2.out"}},.05);'
        js += f'tl.fromTo("#{sid}-yo",{{x:400}},{{x:0,duration:.4,ease:"power2.out"}},.15);'
        js += pop(f"#{sid}-q", t) + swap(f"{sid}y", 0, 1, t + .2) + bob(f"#{sid}-nb", D, 10, .7)
        return h, js
    h += L(f"{sid}-sg", A.sign("JAPÓN ANTIGUO", 700), 190, 330, 20)
    h += L(f"{sid}-yo", you(f"{sid}y", ("surprised", "think"), "down", w=500), 290, 720, 3)
    h += L(f"{sid}-nb", noble(f"{sid}n", ("smug",), "hips", w=540), 270, 700, 4, "opacity:0")
    h += big(f"{sid}-q", "¿NOBLE?", 330, 190, "y")
    sp_h, sp_js = sparkles(sid, [(160, 720, 120), (820, 680, 100), (140, 1000, 80), (850, 960, 120)], t + .1)
    h += sp_h
    js = cam(sid, D, 1.0, 1.1, 0, -40)
    js += pop(f"#{sid}-sg", .05) + f'tl.fromTo("#{sid}-yo",{{y:300}},{{y:0,duration:.35,ease:"back.out(1.6)"}},0);'
    js += swap(f"{sid}y", 0, 1, t * .6)
    js += flash(sid, t) + f'tl.set("#{sid}-yo",{{opacity:0}},{t:.2f});tl.set("#{sid}-nb",{{opacity:1}},{t:.2f});'
    js += f'tl.to("#{sid}-sg",{{opacity:0,duration:.1}},{t:.2f});' + pop(f"#{sid}-q", t + .05) + sp_js
    return h, js


def s_brows(sid, D, split=.5):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF3E0", "#FFCCBC"), 0, 0, 0)
    h += closeup(sid, ("smug", "nb:surprised"))
    h += L(f"{sid}-tw", tweezers(300), 760, 470, 6, "opacity:0")
    h += L(f"{sid}-b1", brow_piece(170), int(fx(126)), int(fy(140)), 7, "opacity:0")
    h += L(f"{sid}-b2", brow_piece(170, True), int(fx(226)), int(fy(140)), 7, "opacity:0")
    h += big(f"{sid}-t", "¡FUERA<br>CEJAS!", 300, 130, "y")
    sp_h, sp_js = sparkles(sid, [(90, 420, 120), (880, 380, 100), (900, 760, 80)], .05)
    h += sp_h
    t = D * split
    js = cam(sid, D, 1.0, 1.12, 0, 60) + sp_js + blink(f"#{sid}c-f0", [.5])
    js += f'tl.fromTo("#{sid}-tw",{{opacity:0,x:300}},{{opacity:1,x:0,duration:.3,ease:"power2.out"}},{max(.1,t-.45):.2f});'
    js += f'tl.to("#{sid}-tw",{{x:-500,y:20,duration:.35,ease:"power2.in"}},{t:.2f});'
    js += swap(f"{sid}c", 0, 1, t + .1)
    js += f'tl.set(["#{sid}-b1","#{sid}-b2"],{{opacity:1}},{t+.1:.2f});'
    js += f'tl.to("#{sid}-b1",{{x:-420,y:-300,rotation:-200,duration:.7,ease:"power1.out"}},{t+.1:.2f});'
    js += f'tl.to("#{sid}-b2",{{x:420,y:-260,rotation:220,duration:.7,ease:"power1.out"}},{t+.15:.2f});'
    js += f'tl.to(["#{sid}-b1","#{sid}-b2"],{{opacity:0,duration:.2}},{t+.7:.2f});'
    js += f'tl.to(["#{sid}-sp0","#{sid}-sp1","#{sid}-sp2"],{{opacity:0,duration:.15}},{t:.2f});'
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", t + .15) + shake(sid, t + .1, 3, 14)
    return h, js


def s_paint(sid, D, split=.75, a=.3):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#E3F2FD", "#90CAF9"), 0, 0, 0)
    h += closeup(sid, ("nb:think", "nb:smug"))
    for i, x in enumerate((150, 250)):
        h += f'<div id="{sid}-m{i}" class="l" style="left:{fx(x)-85:.0f}px;top:{fy(116)-52:.0f}px;width:170px;height:104px;border-radius:50%;background:radial-gradient(#2b2522 45%,rgba(43,37,34,0) 72%);z-index:5;opacity:0"></div>'
    h += L(f"{sid}-br", brush(330), 760, 120, 8)
    h += L(f"{sid}-ar", arrow(200, 160), 760, 380, 9, "opacity:0")
    h += big(f"{sid}-t", "¡AQUÍ<br>ARRIBA!", 1200, 120, "y")
    ta, t = D * a, D * split
    # punta del pincel en (x+277, y+175) aprox. dentro del div
    p1 = (fx(150) - 277, fy(116) - 175)
    p2 = (fx(250) - 277, fy(116) - 175)
    js = cam(sid, D, 1.05, 1.15, 0, 120)
    js += f'tl.fromTo("#{sid}-br",{{x:300,y:-200}},{{x:{p1[0]-760:.0f},y:{p1[1]-120:.0f},duration:{max(.2,ta-.05):.2f},ease:"power2.out"}},0);'
    js += f'tl.to("#{sid}-br",{{x:"+=40",y:"-=20",duration:.12,yoyo:true,repeat:3}},{ta:.2f});'
    js += f'tl.fromTo("#{sid}-m0",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.4}},{ta:.2f});'
    js += f'tl.to("#{sid}-br",{{x:{p2[0]-760:.0f},y:{p2[1]-120:.0f},duration:.3,ease:"power2.inOut"}},{ta+.5:.2f});'
    js += f'tl.fromTo("#{sid}-m1",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.4}},{ta+.8:.2f});'
    js += f'tl.to("#{sid}-br",{{x:600,y:-500,duration:.3,ease:"power2.in"}},{t-.1:.2f});'
    js += swap(f"{sid}c", 0, 1, t) + f'tl.set("#{sid}-t",{{opacity:0}},0);'
    js += pop(f"#{sid}-ar", t) + f'tl.fromTo("#{sid}-ar",{{x:0}},{{x:-30,duration:.2,yoyo:true,repeat:3}},{t+.3:.2f});'
    return h, js


def s_name(sid, D, split=.45):
    h = L(f"{sid}-bg", bg_court(sid), 0, 0, 0)
    h += L(f"{sid}-n0", noble(f"{sid}a", ("nb:hm:smug", "nb:hm:happy"), "hips", w=400, shirt="#6A1B9A"), -10, 780, 3)
    h += L(f"{sid}-n1", noble(f"{sid}b", ("nb:hm:happy", "nb:hm:smug"), "down", w=440), 320, 740, 4)
    h += L(f"{sid}-n2", noble(f"{sid}c", ("nb:hm:smug", "nb:hm:happy"), "hips", w=400, shirt="#1565C0"), 680, 780, 3)
    h += L(f"{sid}-sg", A.sign("HIKIMAYU", 620), 230, 330, 20)
    h += big(f"{sid}-t", "LO MÁS<br>ELEGANTE", 300, 140, "y")
    t = D * split
    sp_h, sp_js = sparkles(sid, [(60, 640, 110), (900, 620, 120), (480, 560, 90)], t + .1)
    h += sp_h
    js = cam(sid, D, 1.15, 1.0, 0, 0)
    js += pop(f"#{sid}-sg", .05) + f'tl.fromTo("#{sid}-sg",{{rotation:-4}},{{rotation:4,duration:.4,yoyo:true,repeat:2}},.3);'
    js += f'tl.to("#{sid}-sg",{{opacity:0,y:-60,duration:.2}},{t:.2f});'
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", t + .05) + sp_js
    for k, c in enumerate("abc"):
        js += swap(f"{sid}{c}", 0, 1, t + k * .1)
    js += bob(f"#{sid}-n1", D, 12, .7) + bob(f"#{sid}-n0", D, 8, .9) + bob(f"#{sid}-n2", D, 8, .8)
    return h, js


def s_smile(sid, D, split=.6):
    h = L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += closeup(sid, ("nb:hm:think", "nb:hm:surprised"))
    h += big(f"{sid}-t", "¡SONRÍE!", 300, 170, "y")
    t = D * split
    js = f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:60,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.fromTo("#{sid}-cam",{{scale:1.0,y:0}},{{scale:1.45,y:120,duration:{D:.2f},ease:"power2.in"}},0);'
    js += blink(f"#{sid}c-f0", [.3]) + swap(f"{sid}c", 0, 1, t)
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", t)
    return h, js


def s_teeth(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", A.bg_cream(sid, "#FCE4EC", "#F48FB1"), 0, 0, 0)
    h += closeup(sid, ("nb:hm:bt:happy",))
    h += big(f"{sid}-t", "¡NEGROS!", 290, 180, "")
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "g", "#ECEFF1", "#90A4AE"), 0, 0, 0)
    h += L(f"{sid}-th", tooth(sid, 360), 60, 470, 3)
    h += big(f"{sid}-eq", "=", 560, 200, "y")
    h += L(f"{sid}-cb", charcoal(400), 620, 560, 3)
    h += L(f"{sid}-ch", noble(f"{sid}n", ("nb:hm:bt:happy",), "hips", w=380), 350, 900, 2)
    h += '</div>'
    t = D * split
    js = f'tl.fromTo("#{sid}-cam",{{scale:1.5,y:-80}},{{scale:1.1,y:0,duration:{t:.2f},ease:"power2.out"}},0);'
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", t * .55) + shake(sid, t * .55, 3, 14)
    js += f'tl.set("#{sid}-cam",{{scale:1,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.08}},{{scale:1,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += pop(f"#{sid}-th", t + .05) + f'tl.set("#{sid}-eq",{{opacity:0}},0);' + pop(f"#{sid}-eq", t + .25) + pop(f"#{sid}-cb", t + .4)
    return h, js


def s_recipe(sid, D, split=.5):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF8E1", "#FFCC80"), 0, 0, 0)
    h += L(f"{sid}-pt", pot(sid, 560), 260, 640, 3)
    for i, (x, r) in enumerate([(380, -20), (470, 15), (560, -35), (640, 25), (520, 5)]):
        h += L(f"{sid}-nl{i}", nail(130), x, 300, 2, f"opacity:0;transform:rotate({r}deg)")
    h += L(f"{sid}-vn", vinegar(200), 740, 330, 4, "opacity:0")
    h += f'<div id="{sid}-pour" class="l" style="left:700px;top:520px;width:18px;height:0;background:#D4C08A;border-radius:9px;z-index:2;transform:rotate(18deg);transform-origin:top"></div>'
    h += big(f"{sid}-t1", "HIERRO", 330, 140, "")
    h += big(f"{sid}-t2", "+ VINAGRE", 330, 140, "y")
    for i in range(4):
        h += f'<div id="{sid}-bu{i}" class="l" style="left:{360+i*90}px;top:700px;width:{40+i%2*20}px;height:{40+i%2*20}px;border-radius:50%;border:7px solid #1d1712;background:#333;z-index:5;opacity:0"></div>'
    t = D * split
    js = cam(sid, D, 1.0, 1.1, 0, -40)
    js += pop(f"#{sid}-pt", 0, .3) + f'tl.set(["#{sid}-t1","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t1", .1)
    for i in range(5):
        js += f'tl.fromTo("#{sid}-nl{i}",{{opacity:1,y:-200}},{{opacity:1,y:400,duration:.4,ease:"power2.in"}},{.15+i*.12:.2f});tl.set("#{sid}-nl{i}",{{opacity:0}},{.55+i*.12:.2f});'
    js += f'tl.to("#{sid}-t1",{{opacity:0,duration:.1}},{t:.2f});' + pop(f"#{sid}-t2", t)
    js += f'tl.fromTo("#{sid}-vn",{{opacity:0,x:300,rotation:0}},{{opacity:1,x:0,rotation:-60,duration:.4,ease:"power2.out"}},{t:.2f});'
    js += f'tl.to("#{sid}-pour",{{height:220,duration:.3}},{t+.35:.2f});tl.to("#{sid}-pour",{{opacity:0,duration:.2}},{D-.4:.2f});'
    js += f'tl.to("#{sid}-blk",{{opacity:1,duration:{max(.3,D-t-.6):.2f}}},{t+.4:.2f});'
    for i in range(4):
        js += f'tl.fromTo("#{sid}-bu{i}",{{opacity:0,y:0,scale:.4}},{{opacity:1,y:-120,scale:1,duration:.5,ease:"sine.out"}},{t+.5+i*.15:.2f});tl.to("#{sid}-bu{i}",{{opacity:0,duration:.15}},{t+1.0+i*.15:.2f});'
    return h, js


def s_apply(sid, D, split=.75):
    h = L(f"{sid}-bg", bg_court(sid), 0, 0, 0)
    W = 640
    k = W / 480
    X, Y = 220, 420
    h += L(f"{sid}-ch", noble(f"{sid}c", ("nb:hm:think", "nb:hm:bt:happy"), "down", w=W), X, Y, 3)
    mx, my = X + (200 + 40) * k, Y + (268 + 60) * k
    h += L(f"{sid}-br", brush(260), int(mx - 245), int(my - 160), 6)
    h += L(f"{sid}-pt", pot(sid, 260), 40, 860, 2)
    h += big(f"{sid}-t", 'CAPA <span id="%s-n">1</span>' % sid, 300, 140, "y")
    t = D * split
    js = cam(sid, D, 1.0, 1.15, 0, 100)
    js += f'tl.set("#{sid}-blk",{{opacity:1}},0);'
    js += f'tl.fromTo("#{sid}-br",{{x:300,y:300}},{{x:0,y:0,duration:.35,ease:"power2.out"}},0);'
    js += f'tl.to("#{sid}-br",{{x:-60,duration:.18,yoyo:true,repeat:{max(1,int((D-.5)/.18))},ease:"sine.inOut"}},.35);'
    js += swap(f"{sid}c", 0, 1, t * .55)
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", t)
    js += f'const c{sid}={{v:1}};tl.fromTo(c{sid},{{v:1}},{{v:3,duration:{max(.3,D-t-.2):.2f},ease:"none",onUpdate:()=>{{document.querySelector("#{sid}-n").textContent=Math.round(c{sid}.v)}}}},{t:.2f});'
    return h, js


def s_ohaguro(sid, D, split=.45):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", bg_court(sid), 0, 0, 0)
    h += L(f"{sid}-ch", noble(f"{sid}c", ("nb:hm:bt:smug",), "hips", w=560), 250, 700, 3)
    h += L(f"{sid}-sg", A.sign("OHAGURO", 600), 240, 330, 20)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "g", "#E8F5E9", "#A5D6A7"), 0, 0, 0)
    h += L(f"{sid}-th", tooth(sid, 400), 340, 520, 3)
    bac = [(-300, 560, 1), (1100, 620, -1), (-300, 860, 1), (1100, 900, -1)]
    for i, (x, y, d) in enumerate(bac):
        h += L(f"{sid}-bc{i}", A.bacteria(f"{sid}bc{i}", 170), x, y, 4)
    h += big(f"{sid}-t", "¡ADIÓS<br>CARIES!", 300, 120, "y", 21)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.1)
    js += pop(f"#{sid}-sg", .05) + f'tl.fromTo("#{sid}-ch",{{y:300}},{{y:0,duration:.35,ease:"back.out(1.5)"}},0);'
    js += f'tl.set("#{sid}-cam",{{scale:1}},{t:.2f});' + cut(sid, "A", "B", t)
    js += pop(f"#{sid}-th", t + .05)
    for i, (x, y, d) in enumerate(bac):
        tx = 420 if d > 0 else -420
        s = t + .2 + i * .15
        js += f'tl.fromTo("#{sid}-bc{i}",{{x:0}},{{x:{tx},duration:.35,ease:"power1.in"}},{s:.2f});'
        js += f'tl.to("#{sid}-bc{i}",{{x:{-tx//2},y:-200,rotation:{-200*d},duration:.5,ease:"power2.out"}},{s+.35:.2f});'
    js += f'tl.fromTo("#{sid}-th",{{scale:1}},{{scale:1.06,duration:.1,yoyo:true,repeat:5,immediateRender:false}},{t+.55:.2f});'
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", t + .9)
    return h, js


def s_recap(sid, D, a=.33, b=.66):
    h = L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += f'<div id="{sid}-zz" class="full" style="transform-origin:540px 960px">{closeup(sid, ("nb:hm:bt:smug",))}</div>'
    h += big(f"{sid}-l0", "SIN CEJAS", 300, 130, "")
    h += big(f"{sid}-l1", "MANCHAS", 300, 130, "")
    h += big(f"{sid}-l2", "DIENTES<br>NEGROS", 300, 130, "y")
    ta, tb = D * a, D * b
    js = f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:-60,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.set(["#{sid}-l0","#{sid}-l1","#{sid}-l2"],{{opacity:0}},0);'
    js += f'tl.fromTo("#{sid}-zz",{{scale:1.5,y:{(700-430)+80}}},{{scale:1.6,y:{(700-430)+90},duration:{ta:.2f},ease:"none"}},0);' + pop(f"#{sid}-l0", .05)
    js += f'tl.set("#{sid}-l0",{{opacity:0}},{ta:.2f});tl.fromTo("#{sid}-zz",{{scale:1.5,y:{700-310+60}}},{{scale:1.6,y:{700-310+80},duration:{tb-ta:.2f},ease:"none",immediateRender:false}},{ta:.2f});' + pop(f"#{sid}-l1", ta + .03)
    js += f'tl.set("#{sid}-l1",{{opacity:0}},{tb:.2f});tl.fromTo("#{sid}-zz",{{scale:1.5,y:{700-873-60}}},{{scale:1.6,y:{700-873-90},duration:{D-tb:.2f},ease:"none",immediateRender:false}},{tb:.2f});' + pop(f"#{sid}-l2", tb + .03)
    return h, js


BUILDERS = {"hook": s_hook, "brows": s_brows, "paint": s_paint, "name": s_name, "smile": s_smile, "teeth": s_teeth,
            "recipe": s_recipe, "apply": s_apply, "ohaguro": s_ohaguro, "recap": s_recap,
            "loop": lambda sid, D, split=.5: s_hook(sid, D, split, loop=True)}

# efectos suaves (volumen ≤ 0,3). Momento: fracción de la escena o nombre de un corte
SFX_AT = {"hook": [("whoosh", .05, .18), ("boing", "split", .22)], "brows": [("pop", "split", .22), ("whoosh", "split", .15)],
          "paint": [("bubble", "a", .15)], "name": [("ding", "split", .22)], "smile": [("boing", "split", .2)],
          "teeth": [("pop", .27, .22), ("whoosh", "split", .15)], "recipe": [("pop", .1, .18), ("bubble", "split", .15)],
          "apply": [("pop", "split", .2)], "ohaguro": [("whoosh", "split", .15), ("ding", "split", .2)],
          "recap": [("whoosh", "a", .15), ("whoosh", "b", .15)], "loop": [("ding", "split", .2)]}

# palabras escritas para que Álvaro las lea bien -> cómo salen en pantalla
DISPLAY = {"jikimayu.": "hikimayu.", "ojaguro.": "ohaguro."}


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
