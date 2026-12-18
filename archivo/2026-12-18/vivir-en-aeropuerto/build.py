"""HyperFrames: '¿Y si tuvieras que vivir en un aeropuerto?'. Uso: python3 build.py <project_dir> <timing.json>"""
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
HAIR = (f'<path d="M66 190 q-16 -170 134 -172 q150 2 134 172 q-30 -96 -134 -96 q-104 0 -134 96z" fill="#2B1D16" '
        f'stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
MOUST = '<path d="M150 238 q50 -26 100 0 q-50 14 -100 0z" fill="#2B1D16" stroke="#1d1712" stroke-width="5"/>'


def mehran(cid, exprs=("neutral",), arms="down", w=480, extra=""):
    return A.character(cid, hat_kind=HAIR + MOUST, shirt="#8E6BBF", exprs=exprs, arms=arms, w=w, extra_front=extra)


def worker(cid, exprs=("happy",), arms="point", w=440):
    return A.character(cid, hat_kind="cap_blue", shirt="#FF8A3D", exprs=exprs, arms=arms, w=w,
                       extra_front='<path d="M140 420 h120" stroke="#FFF176" stroke-width="14"/>')


def traveller(cid, shirt, hat="cap_red", exprs=("happy",), arms="up", w=360):
    return A.character(cid, hat_kind=hat, shirt=shirt, exprs=exprs, arms=arms, w=w)


def plane(w=420, cid="pl"):
    wins = "".join(f'<circle cx="{x}" cy="78" r="7" fill="#4FC3F7" stroke="{INK}" stroke-width="3"/>' for x in range(110, 330, 28))
    inner = (f'<path d="M40 70 l-26 -56 h44 l50 48z" fill="#E53935" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
             f'<path d="M30 64 h320 q50 0 56 26 q-6 26 -56 26 h-300 q-20 -20 -20 -52z" fill="#fff" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             f'{wins}<path d="M376 72 q16 4 22 16 h-26z" fill="#263238"/>'
             f'<path d="M170 100 l70 0 l-60 56 h-40z" fill="#CFD8DC" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
             f'<path d="M30 98 h360" stroke="#E53935" stroke-width="6"/>')
    return A.svg(inner, "0 0 420 170", w, int(w * 170 / 420))


def bg_terminal(cid, night=False):
    c1, c2 = ("#0B1030", "#2B2D6E") if night else ("#6CCBFF", "#D6F3FF")
    stars = "".join(f'<circle cx="{(i*137)%1000+40}" cy="{(i*89)%560+300}" r="4" fill="#fff" opacity=".8"/>' for i in range(30)) if night else ""
    mull = "".join(f'<rect x="{x}" y="250" width="22" height="820" fill="#5E676E" stroke="{INK}" stroke-width="5"/>' for x in (40, 280, 520, 760, 1000))
    tiles = "".join(f'<path d="M{x} 1260 L{540+(x-540)*2.2} 1920" stroke="#9EA7AE" stroke-width="5"/>' for x in range(-300, 1400, 130))
    inner = (f'<defs><linearGradient id="{cid}-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="{"#3A3F55" if night else "#E9E2D3"}"/>'
             f'<rect x="40" y="250" width="1000" height="820" fill="url(#{cid}-g)"/>{stars}'
             f'<rect x="40" y="900" width="1000" height="170" fill="{"#1B2238" if night else "#8FA3AD"}"/>'
             f'<path d="M40 960 h1000" stroke="#FFF59D" stroke-width="6" stroke-dasharray="40 30" opacity=".7"/>'
             f'{mull}<rect x="40" y="250" width="1000" height="820" fill="none" stroke="{INK}" stroke-width="10"/>'
             f'<rect y="0" width="1080" height="250" fill="{"#2A2F42" if night else "#CFC6B4"}"/>'
             f'<rect y="1070" width="1080" height="190" fill="{"#4A5068" if night else "#D8CFBF"}"/>'
             f'<rect y="1260" width="1080" height="660" fill="{"#565C74" if night else "#C7CDD2"}"/>{tiles}'
             f'<path d="M0 1260 h1080" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def board(cid, w=900):
    rows = [("PARÍS", "#FFD23F"), ("MADRID", "#fff"), ("LONDRES", "#fff"), ("TEHERÁN", "#FF5A4E")]
    txt = "".join(f'<text x="40" y="{110+i*62}" font-family="Nunito" font-weight="900" font-size="48" fill="{c}">{n}</text>'
                  f'<text x="560" y="{110+i*62}" font-family="Nunito" font-weight="900" font-size="48" fill="{c}">{"RETRASO" if i==3 else "%02d:%02d" % (8+i*3, (i*25)%60)}</text>'
                  for i, (n, c) in enumerate(rows))
    inner = (f'<rect x="6" y="6" width="888" height="328" rx="22" fill="#14181F" stroke="{INK}" stroke-width="12"/>'
             f'<rect x="6" y="6" width="888" height="56" rx="22" fill="#263238"/>'
             f'<text x="40" y="48" font-family="Nunito" font-weight="900" font-size="36" fill="#9EE7FF">SALIDAS</text>{txt}')
    return A.svg(inner, "0 0 900 340", w, int(w * 340 / 900))


def suitcase(w=200):
    inner = (f'<rect x="70" y="10" width="60" height="40" rx="14" fill="none" stroke="{INK}" stroke-width="12"/>'
             f'<rect x="10" y="40" width="180" height="220" rx="24" fill="#26A69A" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M60 40 v220 M140 40 v220" stroke="#00796B" stroke-width="10"/>'
             f'<circle cx="45" cy="272" r="14" fill="{INK}"/><circle cx="155" cy="272" r="14" fill="{INK}"/>')
    return A.svg(inner, "0 0 200 290", w, int(w * 290 / 200))


def papers(w=420):
    lines = "".join(f'<path d="M90 {150+i*40} h{200 - (i%2)*60}" stroke="#90A4AE" stroke-width="12" stroke-linecap="round"/>' for i in range(6))
    inner = (f'<rect x="70" y="40" width="300" height="400" rx="16" fill="#FFF8E1" stroke="{INK}" stroke-width="10" transform="rotate(8 220 240)"/>'
             f'<rect x="40" y="30" width="300" height="400" rx="16" fill="#fff" stroke="{INK}" stroke-width="10"/>'
             f'<text x="190" y="110" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="44" fill="{INK}">REFUGIADO</text>{lines}'
             f'<circle cx="270" cy="360" r="46" fill="none" stroke="#E53935" stroke-width="9"/><path d="M246 360 h48" stroke="#E53935" stroke-width="9"/>')
    return A.svg(inner, "0 0 400 460", w, int(w * 460 / 400))


def eiffel(w=380):
    hatch = "".join(f'<path d="M{150-k*9} {150+k*42} L{150+k*9} {192+k*42} M{150+k*9} {150+k*42} L{150-k*9} {192+k*42}" stroke="#6D4C41" stroke-width="5"/>' for k in range(1, 9))
    inner = (f'<path d="M150 10 L170 150 L200 340 Q240 470 290 590 H220 Q190 470 150 460 Q110 470 80 590 H10 Q60 470 100 340 L130 150 Z" '
             f'fill="#A1887F" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>{hatch}'
             f'<rect x="92" y="330" width="116" height="22" fill="#8D6E63" stroke="{INK}" stroke-width="7"/>'
             f'<rect x="122" y="140" width="56" height="16" fill="#8D6E63" stroke="{INK}" stroke-width="6"/>')
    return A.svg(inner, "0 0 300 600", w, int(w * 600 / 300))


def bench(w=900):
    seats = "".join(f'<path d="M{20+i*176} 30 h150 q12 0 12 12 v110 h-174 v-110 q0 -12 12 -12z" fill="#E53935" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>' for i in range(5))
    inner = (f'{seats}<rect x="10" y="150" width="880" height="44" rx="12" fill="#C62828" stroke="{INK}" stroke-width="9"/>'
             f'<path d="M80 194 v80 M820 194 v80 M450 194 v80" stroke="#546E7A" stroke-width="18"/>')
    return A.svg(inner, "0 0 900 290", w, int(w * 290 / 900))


def bg_bath(cid):
    tiles = "".join(f'<path d="M0 {y} h1080" stroke="#9FD3E3" stroke-width="5"/>' for y in range(0, 1300, 110))
    tiles += "".join(f'<path d="M{x} 0 v1300" stroke="#9FD3E3" stroke-width="5"/>' for x in range(0, 1080, 110))
    inner = (f'<rect width="1080" height="1920" fill="#D8F1F8"/>{tiles}<rect y="1300" width="1080" height="620" fill="#B0BEC5"/>'
             f'<path d="M0 1300 h1080" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="300" y="280" width="480" height="360" rx="30" fill="#E3F2FD" stroke="{INK}" stroke-width="12"/>'
             f'<path d="M360 330 l80 -0 M360 330 l0 80" stroke="#fff" stroke-width="18" stroke-linecap="round"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def sink(w=560):
    inner = (f'<path d="M20 40 h520 q-20 150 -260 150 q-240 0 -260 -150z" fill="#fff" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<rect x="250" y="0" width="60" height="50" rx="10" fill="#B0BEC5" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="250" y="190" width="60" height="140" fill="#ECEFF1" stroke="{INK}" stroke-width="8"/>')
    return A.svg(inner, "0 0 560 330", w, int(w * 330 / 560))


def notebook(w=300):
    lines = "".join(f'<path d="M50 {70+i*34} h{180 - (i%3)*40}" stroke="#5C6BC0" stroke-width="8" stroke-linecap="round"/>' for i in range(6))
    inner = (f'<rect x="10" y="10" width="280" height="300" rx="14" fill="#FFFDE7" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M30 10 v300" stroke="#E57373" stroke-width="8"/>{lines}'
             f'<path d="M230 250 l50 -140 l18 8 l-50 140 z" fill="#FFB300" stroke="{INK}" stroke-width="6"/>')
    return A.svg(inner, "0 0 310 320", w, int(w * 320 / 310))


def books(w=260):
    cols = ["#E53935", "#1E88E5", "#43A047", "#FB8C00", "#8E24AA"]
    inner = "".join(f'<rect x="{20+(i%2)*14}" y="{20+i*56}" width="220" height="50" rx="8" fill="{c}" stroke="{INK}" stroke-width="8"/>' for i, c in enumerate(cols))
    return A.svg(inner, "0 0 270 310", w, int(w * 310 / 270))


def year_cal(cid, years=("1988", "2003", "2006"), w=420):
    txt = "".join(f'<text id="{cid}-y{i}" x="230" y="290" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="140" fill="{INK}" opacity="{1 if i==0 else 0}">{y}</text>' for i, y in enumerate(years))
    inner = (f'<rect x="10" y="30" width="440" height="330" rx="30" fill="#fff" stroke="{INK}" stroke-width="12"/>'
             f'<path d="M10 60 q0 -30 30 -30 h380 q30 0 30 30 v60 h-440z" fill="#1E88E5" stroke="{INK}" stroke-width="12"/>{txt}')
    return A.svg(inner, "0 0 460 380", w, int(w * 380 / 460))


def clapper(cid, w=440):
    stripes = "".join(f'<path d="M{20+i*80} 0 l40 0 l-30 70 h-40z" fill="#fff"/>' for i in range(5))
    inner = (f'<rect x="10" y="110" width="400" height="250" rx="16" fill="#263238" stroke="{INK}" stroke-width="10"/>'
             f'<text x="210" y="270" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="62" fill="#fff">ESCENA 1</text>'
             f'<g id="{cid}-arm"><g transform="translate(10 30)"><rect width="400" height="70" fill="#263238" stroke="{INK}" stroke-width="10"/>{stripes}</g></g>')
    return A.svg(inner, "0 0 420 370", w, int(w * 370 / 420))


def bg_cinema(cid):
    folds = "".join(f'<path d="M{x} 0 q30 900 0 1920" stroke="#7B1010" stroke-width="22" fill="none"/>' for x in range(30, 1080, 90))
    inner = (f'<rect width="1080" height="1920" fill="#B71C1C"/>{folds}'
             f'<rect x="120" y="260" width="840" height="900" fill="#1a1a1a" opacity=".55"/>'
             f'<rect y="1300" width="1080" height="620" fill="#3E2723"/><path d="M0 1300 h1080" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def ambulance(w=820):
    inner = (f'<rect x="10" y="40" width="560" height="300" rx="24" fill="#fff" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M570 120 h140 q60 0 90 80 v140 h-230z" fill="#fff" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M600 140 h100 q36 0 56 60 h-156z" fill="#81D4FA" stroke="{INK}" stroke-width="7"/>'
             f'<path d="M10 250 h790" stroke="#E53935" stroke-width="22"/>'
             f'<path d="M250 100 h60 v50 h50 v60 h-50 v50 h-60 v-50 h-50 v-60 h50z" fill="#E53935" stroke="{INK}" stroke-width="6"/>'
             f'<rect x="80" y="14" width="80" height="30" rx="8" fill="#29B6F6" stroke="{INK}" stroke-width="6"/>'
             f'<circle cx="160" cy="350" r="52" fill="#37474F" stroke="{INK}" stroke-width="10"/><circle cx="160" cy="350" r="20" fill="#CFD8DC"/>'
             f'<circle cx="660" cy="350" r="52" fill="#37474F" stroke="{INK}" stroke-width="10"/><circle cx="660" cy="350" r="20" fill="#CFD8DC"/>')
    return A.svg(inner, "0 0 820 410", w, int(w * 410 / 820))


def exit_sign(w=520):
    inner = (f'<rect x="10" y="10" width="{500}" height="130" rx="18" fill="#2E7D32" stroke="{INK}" stroke-width="10"/>'
             f'<text x="210" y="100" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="72" fill="#fff">SALIDA</text>'
             f'<path d="M390 75 h80 m-30 -30 l30 30 l-30 30" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 520 150", w, int(w * 150 / 520))


def counter_js(sid, sel, v0, v1, d, t, pad=False):
    return (f'const c{sid}{abs(hash(sel))%9999}={{v:{v0}}};tl.fromTo(c{sid}{abs(hash(sel))%9999},{{v:{v0}}},{{v:{v1},duration:{d:.2f},ease:"none",'
            f'onUpdate:()=>{{document.querySelector("{sel}").textContent=Math.round(c{sid}{abs(hash(sel))%9999}.v)}}}},{t:.2f});')


def fly(sel, D, x0=-500, x1=1200, y=0, t=0):
    return f'tl.fromTo("{sel}",{{x:{x0},y:{y}}},{{x:{x1},y:{y-120},duration:{D:.2f},ease:"none"}},{t:.2f});'


# ---------------- escenas ----------------
def s_hook(sid, D, split=.5, loop=False):
    h = L(f"{sid}-bg", bg_terminal(sid), 0, 0, 0)
    h += L(f"{sid}-pl", plane(380), 0, 560, 1)
    h += L(f"{sid}-bd", board(sid, 860), 110, 290, 3)
    h += L(f"{sid}-sc", suitcase(190), 720, 1000, 4)
    h += L(f"{sid}-ch", mehran(f"{sid}c", ("happy", "surprised") if loop else ("neutral", "surprised"), "hold" if loop else "down", w=480), 280, 640, 5)
    if loop:
        h += big(f"{sid}-q", "¿18 AÑOS<br>AQUÍ?", 300, 150, "y")
        h += big(f"{sid}-sn", "¿SÍ O NO?", 300, 150, "y")
    else:
        h += big(f"{sid}-q", "¡18 AÑOS!", 330, 160, "y")
    t = D * split
    js = fly(f"#{sid}-pl", D, -420, 1150, 0)
    if loop:
        js += cam(sid, D, 1.12, 1.0)
        js += f'tl.set("#{sid}-sn",{{opacity:0}},0);'
        js += f'tl.to("#{sid}-bd",{{opacity:0,duration:.2}},.2);' + pop(f"#{sid}-q", .3)
        js += f'tl.to("#{sid}-q",{{opacity:0,duration:.15}},{D*.62:.2f});' + pop(f"#{sid}-sn", D * .64)
        js += swap(f"{sid}c", 0, 1, D * .62) + bob(f"#{sid}-ch", D, 10, .8)
    else:
        js += cam(sid, t, 1.0, 1.08)
        js += f'tl.fromTo("#{sid}-ch",{{x:-500}},{{x:0,duration:.45,ease:"power2.out"}},0);'
        js += f'tl.fromTo("#{sid}-sc",{{x:-500}},{{x:0,duration:.5,ease:"power2.out"}},0);'
        js += f'tl.fromTo("#{sid}-cam",{{scale:1.0}},{{scale:1.06,duration:{D-t:.2f},ease:"sine.out",immediateRender:false}},{t:.2f});'
        js += shake(sid, t, 4, 16) + swap(f"{sid}c", 0, 1, t)
        js += f'tl.to("#{sid}-bd",{{opacity:0,duration:.15}},{t:.2f});' + f'tl.set("#{sid}-q",{{opacity:0}},0);' + pop(f"#{sid}-q", t + .05)
    return h, js


def s_who(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", bg_terminal(sid), 0, 0, 0)
    h += L(f"{sid}-nm", A.sign("MEHRAN NASSERI", 760), 160, 320, 20)
    h += L(f"{sid}-ch", mehran(f"{sid}c", ("smug", "happy"), "hips", w=500), 290, 620, 3)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", sky(sid + "s"), 0, 0, 0)
    h += f'<div class="l" style="left:0;top:1180px;width:1080px;height:740px;background:#7CB342;border-top:10px solid #1d1712;z-index:1"></div>'
    h += L(f"{sid}-ef", eiffel(360), 360, 520, 2)
    h += L(f"{sid}-pl", plane(360), 0, 700, 3)
    h += L(f"{sid}-sg", A.sign("PARÍS · 1988", 700), 190, 320, 20)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.1, 0, -40)
    js += pop(f"#{sid}-nm", .05) + swap(f"{sid}c", 0, 1, t * .5) + blink(f"#{sid}c-f0", [.4])
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.12}},{{scale:1,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += fly(f"#{sid}-pl", D - t, -400, 1150, 0, t) + pop(f"#{sid}-sg", t + .1) + pop(f"#{sid}-ef", t, .45, .6)
    return h, js


def s_papers(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", A.bg_cream(sid, "#FFF3E0", "#FFCC80"), 0, 0, 0)
    h += L(f"{sid}-pp", papers(400), 340, 300, 3)
    h += L(f"{sid}-ch", mehran(f"{sid}c", ("neutral", "surprised"), "up", w=440), -30, 700, 2)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", bg_terminal(sid + "b"), 0, 0, 0)
    h += L(f"{sid}-s1", A.sign("FRANCIA", 440, wood=False), 50, 320, 3)
    h += L(f"{sid}-s2", A.sign("OTRO PAÍS", 440, wood=False), 590, 320, 3)
    h += L(f"{sid}-x1", red_x(220), 160, 290, 4) + L(f"{sid}-x2", red_x(220), 700, 290, 4)
    h += L(f"{sid}-ch2", mehran(f"{sid}d", ("worried",), "down", w=480), 300, 640, 2)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.08)
    js += pop(f"#{sid}-pp", 0, .3)
    js += f'tl.to("#{sid}-pp",{{x:900,y:-500,rotation:200,scale:.4,duration:.6,ease:"power2.in"}},{t*.45:.2f});'
    js += swap(f"{sid}c", 0, 1, t * .45)
    js += f'tl.set("#{sid}-cam",{{scale:1}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.1}},{{scale:1,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += pop(f"#{sid}-s1", t) + pop(f"#{sid}-s2", t + .1)
    t2 = t + (D - t) * .55
    js += f'tl.set(["#{sid}-x1","#{sid}-x2"],{{opacity:0}},0);'
    js += f'tl.fromTo("#{sid}-x1",{{scale:2.4,opacity:0}},{{scale:1,opacity:1,duration:.22,ease:"power3.in"}},{t+.35:.2f});'
    js += f'tl.fromTo("#{sid}-x2",{{scale:2.4,opacity:0}},{{scale:1,opacity:1,duration:.22,ease:"power3.in"}},{t2:.2f});'
    js += f'tl.fromTo("#{sid}-ch2",{{x:-50}},{{x:50,duration:.25,yoyo:true,repeat:{max(1,int((D-t)/.25)-1)},ease:"sine.inOut"}},{t:.2f});'
    return h, js


def s_bench(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", bg_terminal(sid), 0, 0, 0)
    h += L(f"{sid}-tg", A.sign("TERMINAL 1", 640, wood=False), 220, 300, 20)
    h += L(f"{sid}-sc", suitcase(170), 140, 1040, 3)
    h += L(f"{sid}-ch", mehran(f"{sid}c", ("think",), "down", w=480), 330, 640, 4)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", bg_terminal(sid + "n", night=True), 0, 0, 0)
    h += L(f"{sid}-bn", bench(940), 70, 960, 2)
    h += f'<div id="{sid}-ly" class="l" style="left:330px;top:520px;z-index:3;transform:rotate(-90deg);transform-origin:50% 50%">{mehran(f"{sid}d", ("happy",), "down", w=420)}</div>'
    for i in range(3):
        h += f'<div id="{sid}-z{i}" class="big" style="left:{80+i*90}px;top:{560-i*120}px;font-size:{90+i*30}px;z-index:5;opacity:0">Z</div>'
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.1, 0, -40)
    js += pop(f"#{sid}-tg", .05) + f'tl.fromTo("#{sid}-ch",{{x:500}},{{x:0,duration:.5,ease:"power2.out"}},0);'
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.15}},{{scale:1.0,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    for i in range(3):
        js += f'tl.fromTo("#{sid}-z{i}",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.3}},{t+.15+i*.2:.2f});'
    return h, js


def s_routine(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", bg_bath(sid), 0, 0, 0)
    h += L(f"{sid}-ch", mehran(f"{sid}c", ("happy",), "hold", w=460), 310, 420, 2)
    h += L(f"{sid}-sk", sink(560), 260, 900, 3)
    for i in range(5):
        h += f'<div id="{sid}-b{i}" class="l" style="left:{330+i*90}px;top:{560+(i%2)*60}px;width:{50+(i%3)*14}px;height:{50+(i%3)*14}px;border-radius:50%;border:6px solid #1d1712;background:rgba(255,255,255,.85);z-index:4;opacity:0"></div>'
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", bg_terminal(sid + "b"), 0, 0, 0)
    h += L(f"{sid}-wk", worker(f"{sid}w", ("happy",), "point", w=440), -40, 660, 3)
    h += L(f"{sid}-sw", sandwich(300), 390, 420, 4)
    h += L(f"{sid}-ch2", mehran(f"{sid}d", ("surprised", "happy"), "up", w=440), 640, 660, 3)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.1, 0, 60)
    js += f'tl.fromTo("#{sid}-ch",{{y:0}},{{y:30,duration:.2,yoyo:true,repeat:{max(1,int(t/.2)-1)},ease:"sine.inOut"}},0);'
    for i in range(5):
        js += f'tl.fromTo("#{sid}-b{i}",{{opacity:0,y:0,scale:.3}},{{opacity:1,y:-160,scale:1,duration:.6,ease:"power1.out"}},{.1+i*.15:.2f});'
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.1}},{{scale:1,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-wk",{{x:-450}},{{x:0,duration:.4,ease:"power2.out"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-sw",{{x:-300,scale:.3,opacity:0}},{{x:0,scale:1,opacity:1,duration:.45,ease:"back.out(2)"}},{t+.3:.2f});'
    js += swap(f"{sid}d", 0, 1, t + .7)
    return h, js


def s_diary(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", bg_terminal(sid), 0, 0, 0)
    h += L(f"{sid}-bk", books(240), 780, 560, 2)
    h += L(f"{sid}-ch", mehran(f"{sid}c", ("think", "happy"), "hold", w=480), 180, 560, 3)
    h += L(f"{sid}-nb", notebook(300), 270, 330, 4)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "g", "#FFF8E1", "#FFE082"), 0, 0, 0)
    h += big(f"{sid}-nm", "«SIR<br>ALFRED»", 270, 160, "y")
    h += L(f"{sid}-t1", traveller(f"{sid}a", "#4FC3F7", "cap_red", ("happy",), "up", 340), -40, 720, 3)
    h += L(f"{sid}-t2", traveller(f"{sid}b", "#81C784", "visor", ("surprised",), "point", 340), 780, 720, 3)
    h += L(f"{sid}-ch2", mehran(f"{sid}d", ("smug",), "hips", w=420), 330, 680, 4)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.15, 120, 160)
    js += pop(f"#{sid}-nb", .05) + pop(f"#{sid}-bk", .2) + swap(f"{sid}c", 0, 1, t * .6)
    js += f'tl.fromTo("#{sid}-nb",{{rotation:-4}},{{rotation:4,duration:.2,yoyo:true,repeat:{max(1,int(t/.2)-1)}}},.3);'
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.1}},{{scale:1,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += f'tl.set("#{sid}-nm",{{opacity:0}},0);' + pop(f"#{sid}-nm", t + .1)
    js += f'tl.fromTo("#{sid}-t1",{{x:-300}},{{x:0,duration:.35}},{t:.2f});tl.fromTo("#{sid}-t2",{{x:300}},{{x:0,duration:.35}},{t+.1:.2f});'
    return h, js


def s_years(sid, D, q=.4, d=.7):
    tq, td = D * q, D * d
    h = L(f"{sid}-day", sky(sid), 0, 0, 0)
    h += L(f"{sid}-nt", sky(sid + "n", True), 0, 0, 1, "opacity:0")
    h += f'<div class="l" style="left:0;top:1180px;width:1080px;height:740px;background:#8FA3AD;border-top:10px solid #1d1712;z-index:2"></div>'
    h += L(f"{sid}-pl", plane(320), 0, 980, 2)
    h += L(f"{sid}-cal", year_cal(sid), 330, 290, 4)
    h += big(f"{sid}-n", f'<span id="{sid}-n0">0</span><span id="{sid}-n1" style="display:none">15</span><span id="{sid}-n2" style="display:none">18</span>', 690, 230, "y")
    h += L(f"{sid}-ch", mehran(f"{sid}c", ("neutral", "think", "worried"), "chin", w=360), 720, 820, 5)
    js = cam(sid, D, 1.0, 1.08)
    js += f'tl.fromTo("#{sid}-nt",{{opacity:0}},{{opacity:.85,duration:.25,yoyo:true,repeat:{max(1,int(D/.25)-1)}}},0);'
    js += fly(f"#{sid}-pl", D, -350, 1150, 0)
    js += pop(f"#{sid}-cal", 0, .3) + pop(f"#{sid}-n", .05, .3)
    js += (f'const c{sid}={{v:0}};tl.fromTo(c{sid},{{v:0}},{{v:10,duration:{max(.3,tq-.2):.2f},ease:"none",onUpdate:()=>{{'
           f'document.querySelector("#{sid}-n0").textContent=Math.round(c{sid}.v);'
           f'document.querySelector("#{sid}-y0").textContent=1988+Math.round(c{sid}.v)}}}},.05);')
    for i, tt in ((1, tq), (2, td)):
        js += f'tl.set("#{sid}-n{i-1}",{{display:"none"}},{tt:.2f});tl.set("#{sid}-n{i}",{{display:"inline"}},{tt:.2f});'
        js += f'tl.set("#{sid}-y{i-1}",{{opacity:0}},{tt:.2f});tl.set("#{sid}-y{i}",{{opacity:1}},{tt:.2f});'
        js += f'tl.fromTo("#{sid}-n",{{scale:1.5}},{{scale:1,duration:.3,ease:"back.out(2)"}},{tt:.2f});'
        js += f'tl.fromTo("#{sid}-cal",{{scale:1.12}},{{scale:1,duration:.25}},{tt:.2f});'
    js += swap(f"{sid}c", 0, 1, tq) + swap(f"{sid}c", 1, 2, td)
    return h, js


def s_movie(sid, D, split=.5):
    h = L(f"{sid}-bg", bg_cinema(sid), 0, 0, 0)
    h += L(f"{sid}-cl", clapper(sid, 440), 320, 330, 3)
    h += f'<div id="{sid}-spot" class="l" style="left:140px;top:200px;width:800px;height:1000px;z-index:2;opacity:0;background:radial-gradient(ellipse at 50% 30%,rgba(255,248,200,.75),rgba(255,248,200,0) 65%)"></div>'
    h += big(f"{sid}-tt", "LA<br>TERMINAL", 300, 170, "y")
    h += L(f"{sid}-ch", mehran(f"{sid}c", ("surprised", "happy"), "up", w=420), 40, 760, 4)
    h += L(f"{sid}-t1", traveller(f"{sid}a", "#FFB74D", "cap_blue", ("surprised",), "up", 340), 740, 800, 4)
    t = D * split
    js = cam(sid, D, 1.0, 1.1, 0, -40)
    js += pop(f"#{sid}-cl", .05)
    js += f'tl.fromTo("#{sid}-arm",{{rotation:-25,svgOrigin:"20 100"}},{{rotation:0,svgOrigin:"20 100",duration:.15,ease:"power3.in"}},{t*.55:.2f});'
    js += f'tl.to("#{sid}-cl",{{opacity:0,scale:.6,duration:.2}},{t:.2f});'
    js += f'tl.set("#{sid}-tt",{{opacity:0}},0);' + pop(f"#{sid}-tt", t + .05)
    js += f'tl.to("#{sid}-spot",{{opacity:1,duration:.3}},{t:.2f});' + swap(f"{sid}c", 0, 1, t + .2)
    return h, js


def s_leave(sid, D, split=.5):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", bg_terminal(sid), 0, 0, 0)
    h += L(f"{sid}-ex", exit_sign(560), 260, 280, 20)
    h += big(f"{sid}-yr", "2006", 470, 220, "y")
    h += L(f"{sid}-sc", suitcase(170), 560, 1040, 3)
    h += L(f"{sid}-ch", mehran(f"{sid}c", ("think", "happy"), "down", w=460), 180, 640, 4)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", sky(sid + "s"), 0, 0, 0)
    h += f'<div class="l" style="left:0;top:940px;width:1080px;height:980px;background:#78909C;border-top:10px solid #1d1712;z-index:1"></div>'
    h += L(f"{sid}-am", ambulance(680), 20, 610, 3)
    h += f'<div id="{sid}-lt" class="l" style="left:80px;top:590px;width:110px;height:50px;border-radius:25px;background:#29B6F6;z-index:4;opacity:0;box-shadow:0 0 60px 30px rgba(41,182,246,.7)"></div>'
    h += L(f"{sid}-ch2", mehran(f"{sid}d", ("worried",), "down", w=330), 720, 520, 2)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.08)
    js += pop(f"#{sid}-ex", .05) + f'tl.set("#{sid}-yr",{{opacity:0}},0);' + pop(f"#{sid}-yr", .2)
    js += f'tl.to(["#{sid}-ch","#{sid}-sc"],{{x:360,duration:{max(.3,t-.4):.2f},ease:"power1.in"}},.4);' + swap(f"{sid}c", 0, 1, .5)
    js += f'tl.set("#{sid}-cam",{{scale:1}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-am",{{x:1000}},{{x:0,duration:.6,ease:"power2.out"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-lt",{{x:1000,opacity:1}},{{x:0,opacity:1,duration:.6,ease:"power2.out"}},{t:.2f});'
    js += f'tl.to("#{sid}-lt",{{opacity:.2,duration:.15,yoyo:true,repeat:{max(1,int((D-t)/.15)-5)}}},{t+.6:.2f});'
    js += f'tl.fromTo("#{sid}-ch2",{{opacity:0,y:60}},{{opacity:1,y:0,duration:.3}},{t+.5:.2f});'
    return h, js


BUILDERS = {"hook": s_hook, "who": s_who, "papers": s_papers, "bench": s_bench, "routine": s_routine,
            "diary": s_diary, "years": s_years, "movie": s_movie, "leave": s_leave,
            "loop": lambda sid, D: s_hook(sid, D, .35, loop=True)}

# efectos suaves (volumen ≤ 0,3): (nombre, instante, volumen); instante = segundos, "split", "q", "d" o "x.NN" (fracción)
SFX_AT = {"hook": [("whoosh", .1, .15), ("boing", "split", .2)], "who": [("pop", .1, .2), ("whoosh", "split", .15)],
          "papers": [("whoosh", "x.22", .18), ("pop", "split", .18), ("buzz", "x.78", .12)],
          "bench": [("pop", .1, .18), ("bubble", "split", .14)], "routine": [("bubble", .1, .14), ("pop", "split", .2)],
          "diary": [("pop", .1, .18), ("ding", "split", .2)], "years": [("pop", "q", .2), ("pop", "d", .22)],
          "movie": [("pop", "x.28", .22), ("ding", "split", .22)], "leave": [("pop", .2, .18), ("whoosh", "split", .18)],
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
