"""HyperFrames: "¿Y si fueras pagar con chocolate?". Uso: python3 build.py <project_dir> <timing.json>"""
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
FEATHERS = "".join(
    f'<ellipse cx="200" cy="-10" rx="26" ry="92" fill="{c}" stroke="{INK}" stroke-width="7" transform="rotate({a} 200 130)"/>'
    for a, c in [(-62, "#2E7D32"), (-44, "#E53935"), (-26, "#FFD23F"), (-9, "#1E88E5"), (9, "#2E7D32"), (26, "#FFD23F"), (44, "#E53935"), (62, "#1E88E5")])
HEADDRESS = (FEATHERS +
             f'<path d="M72 128 q128 -60 256 0 v34 q-128 -50 -256 0z" fill="#FFB300" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="10" fill="#26A69A" stroke="{INK}" stroke-width="4"/>' for x, y in [(110, 132), (160, 118), (200, 114), (240, 118), (290, 132)]))
BAND = (f'<path d="M98 128 q102 -40 204 0 v26 q-102 -34 -204 0z" fill="#26A69A" stroke="{INK}" stroke-width="8"/>'
        f'<ellipse cx="200" cy="-30" rx="22" ry="70" fill="#E53935" stroke="{INK}" stroke-width="7" transform="rotate(12 200 120)"/>')
CAPE = (f'<path d="M136 330 l-30 200 h188 l-30 -200z" fill="#00897B" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
HOOD = (f'<path d="M58 210 q-10 -200 142 -200 q152 0 142 200 q-30 -110 -142 -120 q-112 10 -142 120z" fill="#4E342E" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>')
COLLAR = '<path d="M150 330 h100 l-20 40 h-60z" fill="#FFD23F" stroke="#1d1712" stroke-width="6"/>'


def noble(cid, exprs=("smug",), arms="hips", w=520):
    return A.character(cid, hat_kind=HEADDRESS, shirt="#26A69A", exprs=exprs, arms=arms, extra_back=CAPE, extra_front=COLLAR, w=w, skin="#F3C9A0")


def aztec(cid, exprs=("happy",), arms="down", w=480, shirt="#FFFFFF"):
    return A.character(cid, hat_kind=BAND, shirt=shirt, exprs=exprs, arms=arms, w=w, skin="#F3C9A0")


def thief(cid, exprs=("smug",), arms="hold", w=500):
    return A.character(cid, hat_kind=HOOD, shirt="#5D4037", exprs=exprs, arms=arms, w=w, skin="#E8B98E")


def you(cid, exprs=("surprised",), arms="down", w=440):
    return A.character(cid, hat_kind="cap_blue", shirt="#F2B92B", stripes=True, exprs=exprs, arms=arms, w=w)


def hand(w, arm="point"):
    x, y = A.ARMS[arm][3]
    k = w / 480
    return (x + 40) * k, (y + 60) * k


# ---------------- decorados ----------------
def bg_city(cid):
    steps = "".join(f'<rect x="{340+k*28}" y="{360+k*70}" width="{400-k*56}" height="72" fill="{"#E0B66E" if k%2 else "#D4A55C"}" stroke="{INK}" stroke-width="7"/>' for k in range(5, -1, -1))
    steps = "".join(f'<rect x="{200+k*50}" y="{700-k*70}" width="{680-k*100}" height="72" fill="{"#E0B66E" if k%2 else "#D4A55C"}" stroke="{INK}" stroke-width="7"/>' for k in range(6))
    inner = (f'<defs><linearGradient id="{cid}-s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FC3F7"/><stop offset="1" stop-color="#B2EBF2"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-s)"/><circle cx="880" cy="230" r="80" fill="#FFF59D"/>'
             + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.45:.0f}" fill="#fff" opacity=".8"/>' for x, y, r in [(170, 200, 90), (260, 180, 60), (700, 320, 70)])
             + f'<path d="M0 760 q120 -120 240 -30 q100 -110 220 -20 q120 -120 260 -10 q150 -110 360 0 V800 H0z" fill="#43A047" stroke="{INK}" stroke-width="8"/>'
             + steps
             + f'<rect x="420" y="250" width="240" height="110" fill="#C62828" stroke="{INK}" stroke-width="8"/><path d="M420 250 h240 l-30 -40 h-180z" fill="#8E2420" stroke="{INK}" stroke-width="8"/>'
             + f'<rect y="770" width="1080" height="1150" fill="#E8C99A"/><path d="M0 770 h1080" stroke="{INK}" stroke-width="10"/>'
             + "".join(f'<ellipse cx="{x}" cy="{y}" rx="46" ry="10" fill="#D7B07A"/>' for x, y in [(120, 1300), (460, 1380), (820, 1320), (300, 1520), (900, 1560)]))
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_market(cid):
    awn = "".join(f'<path d="M{x} 300 h120 v60 q-60 40 -120 0z" fill="{"#E53935" if i%2 else "#FFF3E0"}" stroke="{INK}" stroke-width="7"/>' for i, x in enumerate(range(0, 1080, 120)))
    inner = (f'<rect width="1080" height="1920" fill="#FFE0B2"/>'
             f'<rect y="0" width="1080" height="300" fill="#81D4FA"/>{awn}'
             f'<rect x="20" y="360" width="16" height="600" fill="#8D6E63" stroke="{INK}" stroke-width="5"/><rect x="1044" y="360" width="16" height="600" fill="#8D6E63" stroke="{INK}" stroke-width="5"/>'
             f'<rect y="1000" width="1080" height="70" fill="#A1764A" stroke="{INK}" stroke-width="9"/>'
             f'<rect y="1070" width="1080" height="850" fill="#C49A6C"/>'
             + "".join(f'<path d="M{x} 1070 v850" stroke="#A87E52" stroke-width="6"/>' for x in range(90, 1080, 180)))
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_jungle(cid):
    leaves = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.6:.0f}" fill="{c}" stroke="{INK}" stroke-width="6"/>'
                     for x, y, r, c in [(60, 120, 160, "#2E7D32"), (300, 60, 180, "#388E3C"), (620, 90, 170, "#2E7D32"), (950, 140, 180, "#43A047"),
                                        (150, 330, 140, "#43A047"), (820, 360, 150, "#388E3C"), (480, 260, 150, "#43A047")])
    inner = (f'<rect width="1080" height="1920" fill="#A5D6A7"/>{leaves}'
             f'<rect y="1150" width="1080" height="770" fill="#6D4C41"/><path d="M0 1150 h1080" stroke="{INK}" stroke-width="9"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


# ---------------- objetos ----------------
def bean(w=90, rot=0):
    return A.svg(f'<g transform="rotate({rot} 50 32)"><ellipse cx="50" cy="32" rx="44" ry="27" fill="#6D3B1F" stroke="{INK}" stroke-width="6"/>'
                 '<path d="M12 32 q38 -10 76 0" stroke="#4A2612" stroke-width="5" fill="none"/>'
                 '<ellipse cx="34" cy="22" rx="12" ry="5" fill="#A0643C" opacity=".8"/></g>', "-4 -18 108 100", w, int(w * .92))


def bean_big(cid, w=600):
    """grano grande partido: cáscara (-shell), interior vacío (-hole) y barro (-mud)"""
    inner = (f'<ellipse cx="300" cy="200" rx="280" ry="170" fill="#6D3B1F" stroke="{INK}" stroke-width="14"/>'
             f'<ellipse id="{cid}-hole" cx="300" cy="200" rx="215" ry="115" fill="#2B1608" stroke="{INK}" stroke-width="8" opacity="0"/>'
             f'<ellipse id="{cid}-mud" cx="300" cy="200" rx="215" ry="115" fill="#8D6E63" stroke="{INK}" stroke-width="8" opacity="0"/>'
             f'<g id="{cid}-pt" opacity="0">' + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#6D4C41"/>' for x, y, r in [(200, 170, 18), (300, 230, 14), (380, 160, 20), (250, 250, 10), (420, 230, 12)]) + '</g>'
             f'<path id="{cid}-ln" d="M40 200 q260 -60 520 0" stroke="#4A2612" stroke-width="10" fill="none"/>'
             '<ellipse cx="190" cy="120" rx="70" ry="22" fill="#A0643C" opacity=".7"/>')
    return A.svg(inner, "0 0 600 400", w, int(w * 400 / 600))


def choc_bar(w=380):
    sq = "".join(f'<rect x="{30+c*80}" y="{30+r*80}" width="70" height="70" rx="8" fill="#7B4A2B" stroke="#4A2612" stroke-width="5"/>' for c in range(4) for r in range(3))
    return A.svg(f'<rect x="10" y="10" width="360" height="260" rx="18" fill="#5D3A1F" stroke="{INK}" stroke-width="10"/>{sq}', "0 0 380 280", w, int(w * 280 / 380))


def cross(w=420):
    return A.svg(f'<path d="M40 40 L380 380 M380 40 L40 380" stroke="#fff" stroke-width="70" stroke-linecap="round"/>'
                 f'<path d="M40 40 L380 380 M380 40 L40 380" stroke="#E53935" stroke-width="46" stroke-linecap="round"/>', "0 0 420 420", w, w)


def tomato(w=300):
    return A.svg(f'<ellipse cx="150" cy="170" rx="130" ry="115" fill="#E53935" stroke="{INK}" stroke-width="10"/>'
                 '<ellipse cx="100" cy="130" rx="30" ry="18" fill="#FF8A80" opacity=".8"/>'
                 f'<path d="M150 60 l-40 -10 l30 30 l-50 10 l60 10 l0 30 l20 -30 l50 0 l-40 -20 l20 -30z" fill="#43A047" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>', "0 0 300 300", w, w)


def turkey(w=460):
    fan = "".join(f'<ellipse cx="230" cy="90" rx="42" ry="120" fill="{c}" stroke="{INK}" stroke-width="7" transform="rotate({a} 230 230)"/>'
                  for a, c in [(-70, "#8D6E63"), (-45, "#A1887F"), (-22, "#6D4C41"), (0, "#8D6E63"), (22, "#6D4C41"), (45, "#A1887F"), (70, "#8D6E63")])
    inner = (fan + f'<ellipse cx="230" cy="290" rx="130" ry="110" fill="#5D4037" stroke="{INK}" stroke-width="10"/>'
             f'<circle cx="230" cy="180" r="60" fill="#8D6E63" stroke="{INK}" stroke-width="9"/>'
             f'<circle cx="214" cy="170" r="10" fill="{INK}"/><circle cx="246" cy="170" r="10" fill="{INK}"/>'
             f'<path d="M218 196 l12 22 l12 -22z" fill="#FFB300" stroke="{INK}" stroke-width="5"/>'
             f'<path d="M238 210 q14 30 -2 50" stroke="#E53935" stroke-width="14" fill="none" stroke-linecap="round"/>'
             f'<path d="M200 390 v50 M260 390 v50" stroke="#FFB300" stroke-width="12" stroke-linecap="round"/>')
    return A.svg(inner, "0 -40 460 500", w, int(w * 500 / 460))


def pile(w=520, n=18):
    import random
    r = random.Random(n)
    g = ""
    for row in range(5):
        cnt = 5 - row
        for i in range(cnt):
            x = 260 - cnt * 45 + i * 90 + r.randint(-8, 8)
            y = 300 - row * 50
            g += f'<g transform="translate({x} {y}) rotate({r.randint(-30,30)})"><ellipse cx="0" cy="0" rx="44" ry="27" fill="#6D3B1F" stroke="{INK}" stroke-width="6"/><path d="M-38 0 q38 -10 76 0" stroke="#4A2612" stroke-width="5" fill="none"/></g>'
    return A.svg(g, "0 0 520 360", w, int(w * 360 / 520))


def sack(w=300, label="CACAO"):
    inner = (f'<path d="M80 60 q80 30 160 0 l20 40 q70 80 50 220 q-10 60 -150 60 q-140 0 -150 -60 q-20 -140 50 -220z" fill="#D7B77A" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M90 90 q70 24 140 0" stroke="#8D6E63" stroke-width="12" fill="none"/>'
             f'<text x="160" y="270" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="54" fill="#5D4037">{label}</text>')
    return A.svg(inner, "0 0 320 390", w, int(w * 390 / 320))


def tree(w=520):
    pods = "".join(f'<g transform="translate({x} {y}) rotate({a})"><ellipse cx="0" cy="0" rx="34" ry="62" fill="{c}" stroke="{INK}" stroke-width="7"/>'
                   f'<path d="M-14 -50 v100 M14 -50 v100" stroke="#00000033" stroke-width="5"/></g>'
                   for x, y, a, c in [(200, 430, -10, "#FFB300"), (320, 460, 12, "#F57C00"), (250, 560, 5, "#FFA000"), (180, 330, -20, "#F57C00"), (340, 340, 18, "#FFB300")])
    inner = (f'<path d="M230 820 q-20 -300 30 -480 h30 q50 180 30 480z" fill="#6D4C41" stroke="{INK}" stroke-width="10"/>'
             f'<ellipse cx="260" cy="230" rx="250" ry="200" fill="#388E3C" stroke="{INK}" stroke-width="10"/>'
             f'<ellipse cx="150" cy="200" rx="90" ry="60" fill="#43A047"/><ellipse cx="360" cy="170" rx="80" ry="55" fill="#43A047"/>' + pods)
    return A.svg(inner, "0 0 520 830", w, int(w * 830 / 520))


def knife(w=300):
    inner = (f'<path d="M20 60 L230 40 q40 20 0 40 L20 80z" fill="#CFD8DC" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             f'<rect x="-80" y="48" width="104" height="44" rx="14" fill="#6D4C41" stroke="{INK}" stroke-width="8"/>')
    return A.svg(inner, "-90 20 360 90", w, int(w * 90 / 360))


def mudpot(w=260):
    inner = (f'<path d="M30 80 h200 q0 150 -100 150 q-100 0 -100 -150z" fill="#BF6A3A" stroke="{INK}" stroke-width="10"/>'
             f'<ellipse cx="130" cy="80" rx="100" ry="24" fill="#6D4C41" stroke="{INK}" stroke-width="8"/>'
             '<path d="M70 70 q30 -30 60 0 q30 -20 50 4" fill="#8D6E63"/>')
    return A.svg(inner, "0 0 260 240", w, int(w * 240 / 260))


def cup(w=300):
    foam = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#D7A27A" stroke="{INK}" stroke-width="5"/>' for x, y, r in [(80, 40, 30), (130, 26, 36), (190, 36, 32), (230, 50, 24)])
    inner = (f'<path d="M30 60 h240 l-30 220 q-6 30 -36 30 h-108 q-30 0 -36 -30z" fill="#BF6A3A" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<ellipse cx="150" cy="62" rx="120" ry="24" fill="#5D3A1F" stroke="{INK}" stroke-width="8"/>{foam}'
             '<path d="M60 160 h180" stroke="#FFD23F" stroke-width="12"/><path d="M70 200 h160" stroke="#26A69A" stroke-width="10"/>')
    return A.svg(inner, "0 -10 300 330", w, int(w * 330 / 300))


def eqsign(w=140):
    return A.svg(f'<rect x="10" y="20" width="120" height="30" rx="10" fill="#fff" stroke="{INK}" stroke-width="8"/><rect x="10" y="80" width="120" height="30" rx="10" fill="#fff" stroke="{INK}" stroke-width="8"/>', "0 0 140 130", w, int(w * 130 / 140))


def rain(sid, n, t0, z=5, w=80, y1=(1000, 1250)):
    import random
    r = random.Random(len(sid) * 31 + n)
    h, js = "", ""
    for i in range(n):
        x, dl = r.randint(30, 980), r.random() * .8
        h += L(f"{sid}-gr{i}", bean(w, r.randint(0, 180)), x, -120, z)
        js += f'tl.fromTo("#{sid}-gr{i}",{{y:0}},{{y:{r.randint(*y1)},rotation:{r.randint(200,600)},duration:{1.0+r.random()*.6:.2f},ease:"power1.in",immediateRender:false}},{t0+dl:.2f});'
    return h, js


# ---------------- escenas ----------------
def s_hook(sid, D, split=.4, loop=False):
    t = D * split
    h = L(f"{sid}-bg", bg_city(sid), 0, 0, 0) + FLASH.format(sid)
    if loop:
        h += L(f"{sid}-nb", noble(f"{sid}n", ("smug", "happy"), "point", w=480), -20, 700, 3)
        hx, hy = hand(480, "point")
        h += L(f"{sid}-bn", bean(130), int(-20 + hx - 40), int(700 + hy - 80), 4)
        h += L(f"{sid}-yo", you(f"{sid}y", ("think", "surprised"), "chin", w=420), 640, 740, 3)
        h += L(f"{sid}-cb", choc_bar(260), 410, 560, 4)
        h += big(f"{sid}-q", "¿ACEPTARÍAS?", 300, 110, "y")
        js = cam(sid, D, 1.1, 1.0)
        js += f'tl.fromTo("#{sid}-nb",{{x:-160}},{{x:0,duration:.25,ease:"power2.out"}},0);'
        js += f'tl.fromTo("#{sid}-yo",{{x:160}},{{x:0,duration:.25,ease:"power2.out"}},0);'
        js += pop(f"#{sid}-cb", .3) + pop(f"#{sid}-bn", .45)
        js += f'tl.fromTo("#{sid}-cb",{{rotation:-6}},{{rotation:6,duration:.35,yoyo:true,repeat:{int(D/.35)},immediateRender:false}},.7);'
        js += f'tl.set("#{sid}-q",{{opacity:0}},0);' + pop(f"#{sid}-q", t) + swap(f"{sid}y", 0, 1, t + .15) + swap(f"{sid}n", 0, 1, t + .25)
        return h, js
    h += L(f"{sid}-yo", you(f"{sid}y", ("happy", "surprised"), "point", w=500), 60, 700, 3)
    hx, hy = hand(500, "point")
    h += L(f"{sid}-cb", choc_bar(280), int(60 + hx - 40), int(700 + hy - 330), 4)
    h += big(f"{sid}-q", "¿PAGAR CON<br>CHOCOLATE?", 300, 110, "y")
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += L(f"{sid}-bg2", bg_city(sid + "b"), 0, 0, 0)
    h += L(f"{sid}-nb", noble(f"{sid}n", ("smug", "happy"), "hold", w=540), 270, 690, 3)
    h += L(f"{sid}-pl", pile(300), 740, 620, 4)
    h += big(f"{sid}-t2", "CACAO =<br>DINERO", 260, 140, "y")
    h += '</div>'
    rh, rjs = rain(sid, 20, t + .1, 9)
    h += rh
    js = cam(sid, D, 1.0, 1.1, 0, -40)
    js += f'tl.fromTo("#{sid}-yo",{{y:350}},{{y:0,duration:.3,ease:"back.out(1.6)"}},0);' + pop(f"#{sid}-q", 0, .3, .6) + pop(f"#{sid}-cb", .1, .3)
    js += swap(f"{sid}y", 0, 1, t * .6)
    js += flash(sid, t) + f'tl.set(["#{sid}-q","#{sid}-cb"],{{opacity:0}},{t:.2f});tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .1) + rjs
    js += swap(f"{sid}n", 0, 1, t + .5) + bob(f"#{sid}-nb", D, 10, .6)
    return h, js


def s_beans(sid, D, split=.35):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF3E0", "#FFCC80"), 0, 0, 0)
    h += L(f"{sid}-cb", choc_bar(440), 320, 430, 3)
    h += L(f"{sid}-x", cross(460), 310, 380, 5, "opacity:0")
    h += big(f"{sid}-t", "¿TABLETAS?", 240, 130, "")
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += L(f"{sid}-bg2", bg_market(sid + "m"), 0, 0, 0)
    h += L(f"{sid}-az", aztec(f"{sid}a", ("think", "happy"), "point", w=460), 40, 690, 3)
    for i in range(5):
        h += L(f"{sid}-b{i}", bean(110, i * 25), 460 + (i % 3) * 170, 480 + (i // 3) * 140, 4, "opacity:0")
    h += big(f"{sid}-t2", "UNO A UNO", 250, 130, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1)
    js += pop(f"#{sid}-cb", 0, .25) + pop(f"#{sid}-t", .05)
    js += f'tl.fromTo("#{sid}-x",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:.2,ease:"power3.in"}},{t*.5:.2f});' + shake(sid, t * .5 + .2, 3, 12)
    js += f'tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .1)
    step = (D - t - .3) / 5
    for i in range(5):
        js += pop(f"#{sid}-b{i}", t + .15 + i * step, .22)
    js += swap(f"{sid}a", 0, 1, t + .3)
    return h, js


def s_tomato(sid, D, split=.45):
    t = D * split
    h = L(f"{sid}-bg", bg_market(sid), 0, 0, 0)
    h += L(f"{sid}-tm", tomato(360), 120, 560, 3)
    h += L(f"{sid}-eq", eqsign(150), 500, 660, 3, "opacity:0")
    h += L(f"{sid}-bn", bean(220), 700, 640, 3, "opacity:0")
    h += big(f"{sid}-t", "¿TOMATE?", 260, 150, "")
    h += big(f"{sid}-t2", "1 GRANO", 260, 160, "y")
    js = cam(sid, D, 1.12, 1.0)
    js += pop(f"#{sid}-tm", 0, .3) + pop(f"#{sid}-t", .05)
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t)
    js += pop(f"#{sid}-eq", t + .05) + pop(f"#{sid}-bn", t + .15)
    js += f'tl.fromTo("#{sid}-bn",{{rotation:-10}},{{rotation:10,duration:.25,yoyo:true,repeat:5,immediateRender:false}},{t+.5:.2f});'
    return h, js


def s_turkey(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", bg_market(sid), 0, 0, 0)
    h += L(f"{sid}-tk", turkey(440), 320, 470, 3)
    h += big(f"{sid}-t", "¿UN PAVO?", 250, 140, "")
    h += L(f"{sid}-pl", pile(600), 240, 640, 5, "opacity:0")
    h += big(f"{sid}-t2", "100 GRANOS", 250, 140, "y")
    js = cam(sid, D, 1.0, 1.1)
    js += f'tl.fromTo("#{sid}-tk",{{x:900}},{{x:0,duration:.35,ease:"power2.out"}},0);' + pop(f"#{sid}-t", .05)
    js += f'tl.fromTo("#{sid}-tk",{{rotation:-4}},{{rotation:4,duration:.18,yoyo:true,repeat:{int(D/.18)},immediateRender:false}},.4);'
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t)
    js += f'tl.to("#{sid}-tk",{{x:-260,scale:.8,duration:.3}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-pl",{{opacity:1,y:-700}},{{opacity:1,y:0,duration:.4,ease:"bounce.out",immediateRender:false}},{t+.05:.2f});' + shake(sid, t + .4, 2, 10)
    return h, js


def s_rich(sid, D, split=.3):
    t = D * split
    h = L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-nb", noble(f"{sid}n", ("happy", "smug"), "hips", w=540), 270, 690, 3)
    h += big(f"{sid}-t", "RICO", 260, 190, "y")
    for i, (x, y) in enumerate([(-30, 560), (790, 560), (60, 900), (720, 900)]):
        h += L(f"{sid}-sk{i}", sack(280), x, y, 4, "opacity:0")
    sh, sjs = sparkles(sid, [(150, 480, 110), (860, 470, 90), (520, 460, 80)], t + .4)
    h += sh
    js = f'tl.fromTo("#{sid}-bg",{{rotation:0,scale:2.3}},{{rotation:60,scale:2.3,duration:{D:.2f},ease:"none"}},0);'
    js += cam(sid, D, 1.0, 1.08) + pop(f"#{sid}-t", .05)
    for i in range(4):
        js += f'tl.fromTo("#{sid}-sk{i}",{{opacity:1,y:-800}},{{opacity:1,y:0,duration:.35,ease:"bounce.out",immediateRender:false}},{t+i*.22:.2f});'
    js += swap(f"{sid}n", 0, 1, t + .5) + sjs
    return h, js


def s_fake(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", bg_jungle(sid), 0, 0, 0) + FLASH.format(sid)
    h += L(f"{sid}-tr", tree(560), 260, 360, 2)
    h += big(f"{sid}-t", "DINERO EN<br>LOS ÁRBOLES", 260, 110, "y")
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += f'<div class="full" style="background:#37474F"></div>'
    h += L(f"{sid}-th", thief(f"{sid}t", ("smug", "happy"), "hold", w=560), 260, 680, 3)
    h += big(f"{sid}-t2", "¡FALSOS!", 280, 170, "r")
    h += '</div>'
    js = cam(sid, D, 1.15, 1.0, 0, 40)
    js += pop(f"#{sid}-t", .05) + f'tl.fromTo("#{sid}-tr",{{rotation:-2,transformOrigin:"50% 100%"}},{{rotation:2,duration:.4,yoyo:true,repeat:{int(D/.4)},immediateRender:false}},0);'
    js += flash(sid, t) + f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .05)
    js += f'tl.fromTo("#{sid}-th",{{x:-700}},{{x:0,duration:.3,ease:"power2.out"}},{t:.2f});' + swap(f"{sid}t", 0, 1, t + .4)
    return h, js


def s_mud(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#EFEBE9", "#BCAAA4"), 0, 0, 0)
    h += L(f"{sid}-bb", bean_big(sid, 640), 220, 470, 3)
    h += L(f"{sid}-kn", knife(300), 900, 420, 5)
    h += L(f"{sid}-pot", mudpot(240), 800, 800, 4, "opacity:0")
    h += big(f"{sid}-t", "VACÍO", 260, 160, "")
    h += big(f"{sid}-t2", "+ BARRO", 260, 160, "y")
    js = cam(sid, D, 1.0, 1.1)
    js += f'tl.fromTo("#{sid}-kn",{{x:0}},{{x:-520,duration:.3,ease:"power2.out"}},.05);tl.to("#{sid}-kn",{{x:300,opacity:0,duration:.3}},{t*.6:.2f});'
    js += f'tl.to("#{sid}-hole",{{opacity:1,duration:.2}},.3);' + f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", .3)
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t)
    js += pop(f"#{sid}-pot", t - .1) + f'tl.to("#{sid}-pot",{{rotation:-35,x:-80,duration:.3}},{t+.2:.2f});'
    js += f'tl.fromTo("#{sid}-mud",{{opacity:0,scale:.3,transformOrigin:"300px 200px"}},{{opacity:1,scale:1,duration:.5,ease:"back.out(1.5)"}},{t+.35:.2f});'
    js += f'tl.to("#{sid}-pt",{{opacity:1,duration:.2}},{t+.6:.2f});'
    return h, js


def s_trick(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", bg_market(sid), 0, 0, 0)
    h += L(f"{sid}-bb", bean_big(sid, 560), 260, 500, 3)
    h += L(f"{sid}-ok", A.check(170), 760, 430, 6, "opacity:0")
    h += L(f"{sid}-x", cross(220), 760, 410, 6, "opacity:0")
    h += big(f"{sid}-t", "BUENO", 260, 160, "y")
    h += big(f"{sid}-t2", "TIERRA", 260, 160, "r")
    sh, sjs = sparkles(sid, [(240, 480, 90), (760, 720, 80)], .2)
    h += sh
    js = cam(sid, D, 1.0, 1.12)
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-ok", .3) + sjs
    js += f'tl.set(["#{sid}-t","#{sid}-ok","#{sid}-sp0","#{sid}-sp1"],{{opacity:0}},{t:.2f});'
    js += f'tl.set(["#{sid}-mud","#{sid}-pt"],{{opacity:1}},{t:.2f});tl.set("#{sid}-ln",{{opacity:0}},{t:.2f});'
    js += f'tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t) + pop(f"#{sid}-x", t + .1) + shake(sid, t + .1, 3, 14)
    return h, js


def s_drink(sid, D, split=.55):
    t = D * split
    h = L(f"{sid}-bg", bg_city(sid), 0, 0, 0)
    h += L(f"{sid}-nb", noble(f"{sid}n", ("think", "happy"), "hold", w=540), 270, 690, 3)
    hx, hy = hand(540, "hold")
    h += L(f"{sid}-cp", cup(250), 760, 620, 4)
    h += big(f"{sid}-t", "NOBLES", 260, 150, "y")
    h += big(f"{sid}-t2", "¡SE BEBÍAN<br>SU DINERO!", 250, 115, "y")
    for i, (x, y) in enumerate([(120, 560), (860, 620), (160, 860)]):
        h += L(f"{sid}-b{i}", bean(110, i * 40), x, y, 5, "opacity:0")
    js = cam(sid, D, 1.0, 1.12, 0, 40)
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-cp", .15)
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t)
    js += swap(f"{sid}n", 0, 1, t + .1) + f'tl.to("#{sid}-cp",{{x:-40,y:-40,rotation:-25,duration:.3}},{t+.1:.2f});'
    for i in range(3):
        js += pop(f"#{sid}-b{i}", t + .2 + i * .12)
        js += f'tl.to("#{sid}-b{i}",{{y:-60,duration:.4,yoyo:true,repeat:2}},{t+.5+i*.1:.2f});'
    return h, js


BUILDERS = {"hook": s_hook, "beans": s_beans, "tomato": s_tomato, "turkey": s_turkey, "rich": s_rich,
            "fake": s_fake, "mud": s_mud, "trick": s_trick, "drink": s_drink,
            "loop": lambda sid, D, split=.5: s_hook(sid, D, split, loop=True)}

SFX_AT = {"hook": [("whoosh", .05, .18), ("ding", "split", .2)], "beans": [("buzz", .2, .12), ("pop", "split", .2)],
          "tomato": [("ding", "split", .2)], "turkey": [("whoosh", .02, .15), ("boing", "split", .2)],
          "rich": [("ding", .05, .2), ("pop", "split", .18)], "fake": [("whoosh", "split", .2)],
          "mud": [("whoosh", .05, .15), ("bubble", "split", .15)], "trick": [("ding", .05, .15), ("buzz", "split", .14)],
          "drink": [("bubble", .2, .12), ("ding", "split", .2)], "loop": [("pop", "split", .2)]}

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
