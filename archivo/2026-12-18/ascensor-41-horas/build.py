"""HyperFrames: '¿Y si te quedas encerrado en el ascensor todo el finde?'. Uso: python3 build.py <project_dir> <timing.json>"""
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


# ---------------- dibujos nuevos ----------------
HAIR = (f'<path d="M66 190 q-16 -170 134 -172 q150 2 134 172 q-30 -96 -134 -96 q-104 0 -134 96z" fill="#3E2723" '
        f'stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
TIE = f'<path d="M200 326 l-16 18 l16 96 l16 -96z" fill="#C62828" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
CIG = '<path d="M214 298 l70 -12" stroke="#fff" stroke-width="13" stroke-linecap="round"/><circle cx="288" cy="285" r="8" fill="#FF7043"/>'


def nick(cid, exprs=("neutral",), arms="down", w=520, cig=False):
    return A.character(cid, hat_kind=HAIR, shirt="#7FB3E8", exprs=exprs, arms=arms,
                       extra_front=TIE + (CIG if cig else ""), w=w)


def worker(cid, exprs=("happy",), arms="point", w=460):
    helmet = (f'<path d="M72 150 q128 -200 256 0 z" fill="#FFC107" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
              f'<path d="M50 150 h300" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>')
    return A.character(cid, hat_kind=helmet, shirt="#FF8A3D", exprs=exprs, arms=arms, w=w,
                       extra_front='<path d="M140 420 h120" stroke="#FFF176" stroke-width="14"/>')


def bg_hall(cid):
    stripes = "".join(f'<rect x="{x}" y="0" width="60" height="1500" fill="#B9C7D2" opacity=".5"/>' for x in range(0, 1080, 120))
    tiles = "".join(f'<path d="M{x} 1500 L{540+(x-540)*2.2} 1920" stroke="#8D7660" stroke-width="5"/>' for x in range(-300, 1400, 120))
    inner = (f'<rect width="1080" height="1920" fill="#D4DEE6"/>{stripes}'
             '<rect y="1500" width="1080" height="420" fill="#A88A6C"/>' + tiles +
             f'<path d="M0 1500 h1080" stroke="{INK}" stroke-width="10"/>'
             # marco del ascensor
             f'<rect x="200" y="480" width="680" height="1040" rx="10" fill="#8C979F" stroke="{INK}" stroke-width="12"/>'
             f'<rect x="240" y="520" width="600" height="980" fill="#2B2F33" stroke="{INK}" stroke-width="8"/>'
             # botón de llamada
             f'<rect x="930" y="900" width="80" height="150" rx="16" fill="#8C979F" stroke="{INK}" stroke-width="8"/>'
             f'<circle cx="970" cy="975" r="22" fill="#FFD23F" stroke="{INK}" stroke-width="6"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def cab_inside(cid):
    """interior de la cabina visto desde el pasillo (600x980)"""
    inner = ('<defs><linearGradient id="%s-cg" x1="0" x2="1"><stop offset="0" stop-color="#C7CED4"/><stop offset=".5" stop-color="#EEF2F5"/><stop offset="1" stop-color="#B6BEC5"/></linearGradient></defs>' % cid +
             f'<rect width="600" height="980" fill="url(#{cid}-cg)"/>'
             '<rect x="40" y="40" width="520" height="700" fill="none" stroke="#9AA4AC" stroke-width="6"/>'
             '<rect y="0" width="600" height="40" fill="#FFF7D6"/><path d="M0 560 h600" stroke="#8C979F" stroke-width="16"/>'
             '<rect y="840" width="600" height="140" fill="#6E5A48"/>')
    return A.svg(inner, "0 0 600 980", 600, 980)


def door_svg(w=300, h=980, side="l"):
    inner = (f'<rect x="0" y="0" width="{w}" height="{h}" fill="#B7C1C8" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="20" y="20" width="{w-40}" height="{h-40}" fill="none" stroke="#DDE3E7" stroke-width="6"/>'
             f'<path d="M{w-4 if side=="l" else 4} 0 v{h}" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, f"0 0 {w} {h}", w, h)


def display(cid, text="13", w=240):
    inner = (f'<rect x="6" y="6" width="228" height="108" rx="14" fill="#111" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M36 76 l22 -32 l22 32z" fill="#FF5A4E"/>'
             f'<text id="{cid}-txt" x="150" y="92" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="78" fill="#FF5A4E">{text}</text>')
    return A.svg(inner, "0 0 240 120", w, int(w * 120 / 240))


def bg_lift(cid, light=True):
    """interior del ascensor, pared del fondo, a pantalla completa"""
    panels = "".join(f'<rect x="{x}" y="260" width="300" height="1080" rx="8" fill="none" stroke="#9AA4AC" stroke-width="8"/>' for x in (60, 390, 720))
    inner = ('<defs><linearGradient id="%s-w" x1="0" x2="1"><stop offset="0" stop-color="#AEB8C0"/><stop offset=".5" stop-color="#E6ECF0"/><stop offset="1" stop-color="#A5AFB7"/></linearGradient>'
             '<radialGradient id="%s-lt" cx=".5" cy=".1" r=".7"><stop offset="0" stop-color="#FFF8D8" stop-opacity=".7"/><stop offset="1" stop-color="#FFF8D8" stop-opacity="0"/></radialGradient></defs>' % (cid, cid) +
             f'<rect width="1080" height="1920" fill="url(#{cid}-w)"/>{panels}'
             '<rect y="0" width="1080" height="200" fill="#5E676E"/>'
             f'<rect x="240" y="60" width="600" height="80" rx="40" fill="{"#FFF6C8" if light else "#555"}" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="0" y="1030" width="1080" height="34" rx="17" fill="#C9A66B" stroke="{INK}" stroke-width="8"/>'
             '<path d="M0 1460 L1080 1460 L1080 1920 L0 1920z" fill="#6E5A48"/>'
             + "".join(f'<path d="M{x} 1460 L{540+(x-540)*1.8} 1920" stroke="#5A4838" stroke-width="5"/>' for x in range(0, 1081, 135)) +
             f'<path d="M0 1460 h1080" stroke="{INK}" stroke-width="10"/>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-lt)"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def button_panel(cid, w=170):
    btns = ""
    for i in range(6):
        y = 170 + i * 62
        btns += f'<circle cx="60" cy="{y}" r="20" fill="#E9EEF2" stroke="{INK}" stroke-width="5"/><circle cx="120" cy="{y}" r="20" fill="#E9EEF2" stroke="{INK}" stroke-width="5"/>'
    inner = (f'<rect x="6" y="6" width="168" height="560" rx="16" fill="#8C979F" stroke="{INK}" stroke-width="9"/>'
             f'<rect x="26" y="30" width="128" height="80" rx="10" fill="#111"/>'
             f'<text id="{cid}-fl" x="90" y="94" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="62" fill="#FF5A4E">20</text>'
             f'{btns}<circle cx="90" cy="520" r="28" fill="#E53935" stroke="{INK}" stroke-width="6"/>')
    return A.svg(inner, "0 0 180 572", w, int(w * 572 / 180))


def clock(cid, w=300, face="#fff"):
    ticks = "".join(f'<path d="M150 22 v26" stroke="{INK}" stroke-width="8" transform="rotate({a} 150 150)"/>' for a in range(0, 360, 30))
    inner = (f'<circle cx="150" cy="150" r="136" fill="{face}" stroke="{INK}" stroke-width="12"/>{ticks}'
             f'<g id="{cid}-h"><path d="M150 150 v-62" stroke="{INK}" stroke-width="14" stroke-linecap="round"/></g>'
             f'<g id="{cid}-m"><path d="M150 150 v-100" stroke="#E53935" stroke-width="9" stroke-linecap="round"/></g>'
             f'<circle cx="150" cy="150" r="13" fill="{INK}"/>')
    return A.svg(inner, "0 0 300 300", w, w)


def skyline(cid):
    import random
    r = random.Random(4)
    stars = "".join(f'<circle cx="{r.randint(0,1080)}" cy="{r.randint(0,900)}" r="{r.choice([3,4,5])}" fill="#fff" opacity="{r.uniform(.4,1):.2f}"/>' for _ in range(60))
    blds, wins = "", ""
    x = -40
    while x < 1100:
        bw = r.randint(110, 190); bh = r.randint(500, 900)
        col = r.choice(["#1E2A4A", "#25335A", "#18223D"])
        blds += f'<rect x="{x}" y="{1500-bh}" width="{bw}" height="{bh+420}" fill="{col}" stroke="#0E1428" stroke-width="6"/>'
        for wy in range(1500 - bh + 40, 1480, 70):
            for wx in range(x + 22, x + bw - 30, 50):
                if r.random() < .35:
                    wins += f'<rect x="{wx}" y="{wy}" width="26" height="36" fill="#FFD86B"/>'
        x += bw + r.randint(-10, 20)
    tower = (f'<rect x="390" y="420" width="300" height="1500" fill="#2E3D6B" stroke="#0E1428" stroke-width="8"/>'
             + "".join(f'<rect x="{wx}" y="{wy}" width="40" height="46" fill="{"#FFD86B" if (wx+wy)%3==0 else "#3A4C80"}"/>' for wy in range(460, 1500, 80) for wx in range(420, 680, 70)))
    inner = ('<defs><linearGradient id="%s-s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B1030"/><stop offset="1" stop-color="#3B2A6B"/></linearGradient></defs>' % cid +
             f'<rect width="1080" height="1920" fill="url(#{cid}-s)"/>{stars}'
             '<circle cx="860" cy="330" r="80" fill="#FFF3C4"/><circle cx="890" cy="310" r="70" fill="#151A40" opacity=".9"/>'
             f'<g opacity=".95">{blds}</g>{wins}{tower}<rect y="1500" width="1080" height="420" fill="#0E1428"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def alarm_btn(w=380):
    inner = (f'<circle cx="200" cy="200" r="190" fill="#B0BAC2" stroke="{INK}" stroke-width="12"/>'
             f'<circle id="ab-top" cx="200" cy="200" r="140" fill="#E53935" stroke="{INK}" stroke-width="12"/>'
             f'<path d="M150 250 q0 -100 50 -100 q50 0 50 100 z M136 252 h128" fill="#FFD23F" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<circle cx="200" cy="272" r="14" fill="#FFD23F" stroke="{INK}" stroke-width="8"/>')
    return A.svg(inner, "0 0 400 400", w, w)


def cctv(w=300):
    inner = (f'<path d="M40 40 v60 h60" fill="none" stroke="{INK}" stroke-width="14"/>'
             f'<g transform="rotate(20 160 110)"><rect x="80" y="70" width="200" height="90" rx="20" fill="#ECEFF1" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="270" y="88" width="34" height="54" rx="8" fill="#37474F" stroke="{INK}" stroke-width="8"/>'
             '<circle cx="120" cy="100" r="10" fill="#E53935"/></g>')
    return A.svg(inner, "0 0 320 240", w, int(w * 240 / 320))


def sandwich(w=320):
    inner = (f'<path d="M30 150 q130 -140 260 0 z" fill="#E8B86D" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M20 160 q140 -30 280 0 l-10 22 q-130 -20 -260 0z" fill="#8BC34A" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="30" y="178" width="260" height="30" rx="10" fill="#E57373" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="30" y="206" width="260" height="56" rx="18" fill="#E8B86D" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 320 280", w, int(w * 280 / 320))


def glass(w=220):
    inner = (f'<path d="M30 20 h160 l-20 260 h-120z" fill="#E3F4FD" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             '<path d="M42 110 h136 l-12 164 h-112z" fill="#4FC3F7"/>'
             f'<path d="M30 20 h160 l-20 260 h-120z" fill="none" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 220 300", w, int(w * 300 / 220))


def red_x(w=300):
    inner = ('<path d="M40 40 L260 260 M260 40 L40 260" stroke="#1d1712" stroke-width="64" stroke-linecap="round"/>'
             '<path d="M40 40 L260 260 M260 40 L40 260" stroke="#E53935" stroke-width="42" stroke-linecap="round"/>')
    return A.svg(inner, "0 0 300 300", w, w)


def calendar(cid, day, w=460, color="#E53935"):
    inner = (f'<rect x="10" y="30" width="440" height="420" rx="30" fill="#fff" stroke="{INK}" stroke-width="12"/>'
             f'<path d="M10 60 q0 -30 30 -30 h380 q30 0 30 30 v80 h-440z" fill="{color}" stroke="{INK}" stroke-width="12"/>'
             f'<rect x="110" y="6" width="24" height="70" rx="12" fill="#ECEFF1" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="326" y="6" width="24" height="70" rx="12" fill="#ECEFF1" stroke="{INK}" stroke-width="8"/>'
             f'<text x="230" y="330" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="150" fill="{INK}">{day}</text>')
    return A.svg(inner, "0 0 460 460", w, w)


def sky(cid, night=False):
    c1, c2 = ("#0B1030", "#2B2D6E") if night else ("#5EC8FF", "#C9F0FF")
    inner = (f'<defs><linearGradient id="{cid}-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-g)"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def shield(w=360):
    inner = (f'<path d="M180 20 l140 50 q10 200 -140 290 q-150 -90 -140 -290z" fill="#43A047" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
             '<path d="M110 190 l50 50 l90 -100" fill="none" stroke="#fff" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 360 380", w, int(w * 380 / 360))


def lift_doors(sid, inner_html, open_=True):
    """hueco del ascensor (600x980 en x=240,y=520) con el interior y las dos puertas"""
    h = f'<div id="{sid}-hole" class="l" style="left:240px;top:520px;width:600px;height:980px;overflow:hidden;z-index:2">'
    h += f'<div class="l" style="left:0;top:0">{cab_inside(sid)}</div>{inner_html}'
    h += f'<div id="{sid}-dl" class="l" style="left:0;top:0;z-index:8">{door_svg(300, 980, "l")}</div>'
    h += f'<div id="{sid}-dr" class="l" style="left:300px;top:0;z-index:8">{door_svg(300, 980, "r")}</div></div>'
    return h


def doors_to(sid, t, open_, d=.6):
    x = -300 if open_ else 0
    x0 = -300 - x
    return (f'tl.fromTo("#{sid}-dl",{{x:{x0}}},{{x:{x},duration:{d},ease:"power2.inOut"}},{t:.2f});'
            f'tl.fromTo("#{sid}-dr",{{x:{-x0}}},{{x:{-x},duration:{d},ease:"power2.inOut"}},{t:.2f});')


# ---------------- escenas ----------------
def s_hook(sid, D, split=.5, loop=False):
    h = L(f"{sid}-bg", bg_hall(sid), 0, 0, 0)
    who = nick(f"{sid}c", ("happy", "surprised") if loop else ("surprised", "worried"), "hold" if loop else "down", w=420)
    h += lift_doors(sid, L(f"{sid}-ch", who, 90, 300, 3), open_=not loop)
    h += L(f"{sid}-dsp", display(sid, "13"), 420, 330, 4)
    if loop:
        h += big(f"{sid}-q", "¿TE<br>ATREVES?", 300, 150, "y")
    else:
        h += big(f"{sid}-q", "¿TODO EL<br>FINDE?", 360, 150, "y")
    t = D * split
    if loop:  # se abren y te invitan a entrar (enlaza con el inicio, donde se cierran)
        js = cam(sid, D, 1.15, 1.0)
        js += doors_to(sid, .15, True, .7)
        js += f'tl.to("#{sid}-dsp",{{opacity:0,duration:.2}},{max(.3,t-.3):.2f});' + pop(f"#{sid}-q", max(.4, t - .2))
        js += swap(f"{sid}c", 0, 1, t + .4) + bob(f"#{sid}-ch", D, 10, .8)
    else:
        js = cam(sid, t, 1.0, 1.06)
        js += doors_to(sid, .35, False, .55)
        js += swap(f"{sid}c", 0, 1, .3)
        js += f'tl.fromTo("#{sid}-cam",{{scale:1.0,y:0}},{{scale:1.05,y:0,duration:{D-t:.2f},ease:"sine.out",immediateRender:false}},{t:.2f});'
        js += shake(sid, t, 4, 16)
        js += f'tl.to("#{sid}-dsp",{{opacity:0,duration:.15}},{t:.2f});' + pop(f"#{sid}-q", t + .05)
    return h, js


def s_hours(sid, D):
    h = L(f"{sid}-bg", bg_lift(sid), 0, 0, 0)
    h += L(f"{sid}-ch", nick(f"{sid}c", ("worried", "surprised"), "down", w=520), -40, 820, 3)
    h += L(f"{sid}-ck", clock(sid, 300), 690, 760, 4)
    h += L(f"{sid}-nm", A.sign("NICHOLAS WHITE", 700), 190, 330, 20)
    h += big(f"{sid}-n", '<span id="%s-num">0</span>' % sid, 280, 300, "y")
    h += big(f"{sid}-l", "HORAS", 600, 130)
    t = D * .45
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += pop(f"#{sid}-nm", .05) + f'tl.to("#{sid}-nm",{{opacity:0,y:-60,duration:.2}},{t:.2f});'
    js += f'tl.set("#{sid}-n",{{opacity:0}},0);tl.set("#{sid}-l",{{opacity:0}},0);'
    js += pop(f"#{sid}-n", t) + pop(f"#{sid}-l", t + .15)
    js += f'const c{sid}={{v:0}};tl.fromTo(c{sid},{{v:0}},{{v:41,duration:{max(.6, D-t-.4):.2f},ease:"power2.out",onUpdate:()=>{{document.querySelector("#{sid}-num").textContent=Math.round(c{sid}.v)}}}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-m",{{rotation:0,svgOrigin:"150 150"}},{{rotation:1440,svgOrigin:"150 150",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.fromTo("#{sid}-h",{{rotation:0,svgOrigin:"150 150"}},{{rotation:120,svgOrigin:"150 150",duration:{D:.2f},ease:"none"}},0);'
    js += pop(f"#{sid}-ck", .2) + swap(f"{sid}c", 0, 1, t)
    return h, js


def s_city(sid, D, split=.5):
    h = L(f"{sid}-bg", skyline(sid), 0, 0, 0)
    h += L(f"{sid}-sg", A.sign("NUEVA YORK · 1999", 760), 160, 330, 20)
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:15">'
    h += L(f"{sid}-cal", calendar(sid, "VIE", 360), 360, 300, 2)
    h += big(f"{sid}-hr", "23:00", 690, 170, "y")
    h += '</div>'
    t = D * split
    js = cam(sid, D, 1.0, 1.25, 0, 140)
    js += pop(f"#{sid}-sg", .1)
    js += f'tl.to("#{sid}-sg",{{opacity:0,duration:.15}},{t:.2f});'
    js += f'tl.set("#{sid}-B",{{opacity:1}},{t:.2f});' + pop(f"#{sid}-cal", t) + pop(f"#{sid}-hr", t + .2)
    return h, js


def s_stuck(sid, D, split=.5):
    h = L(f"{sid}-bg", bg_lift(sid), 0, 0, 0)
    h += L(f"{sid}-pn", button_panel(sid, 170), 870, 420, 2)
    h += L(f"{sid}-ch", nick(f"{sid}c", ("happy", "surprised"), "chin", w=600, cig=True), 200, 720, 3)
    h += f'<div id="{sid}-dark" class="full" style="background:#000;opacity:0;z-index:10"></div>'
    h += big(f"{sid}-q", "¡CLONC!", 360, 190, "y")
    t = D * split
    js = cam(sid, t, 1.0, 1.08)
    js += f'const c{sid}={{v:20}};tl.fromTo(c{sid},{{v:20}},{{v:13,duration:{t:.2f},ease:"none",onUpdate:()=>{{document.querySelector("#{sid}-fl").textContent=Math.round(c{sid}.v)}}}},0);'
    js += f'tl.fromTo("#{sid}-cam",{{scale:1.0,y:0}},{{scale:1.06,y:0,duration:{D-t:.2f},ease:"sine.out",immediateRender:false}},{t:.2f});'
    js += shake(sid, t, 5, 26)
    js += f'tl.fromTo("#{sid}-dark",{{opacity:0}},{{opacity:.55,duration:.06,yoyo:true,repeat:5}},{t:.2f});'
    js += pop(f"#{sid}-q", t + .05) + swap(f"{sid}c", 0, 1, t)
    js += blink(f"#{sid}c-f0", [.6])
    return h, js


def s_alarm(sid, D, split=.6):
    h = L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-bt", alarm_btn(380), 350, 330, 3)
    for i, (x, y, r) in enumerate([(240, 420, -30), (790, 420, 30), (220, 620, -10), (810, 620, 10)]):
        h += f'<div id="{sid}-rg{i}" class="l" style="left:{x}px;top:{y}px;width:60px;height:16px;border-radius:8px;background:#1d1712;transform:rotate({r}deg);z-index:3;opacity:0"></div>'
    h += L(f"{sid}-ch", nick(f"{sid}c", ("surprised", "worried"), "up", w=520), 520, 780, 4)
    h += f'<div id="{sid}-dark" class="full" style="background:#20242B;opacity:0;z-index:8"></div>'
    h += big(f"{sid}-n", "¡NADIE!", 380, 200, "y", 21)
    t = D * split
    js = cam(sid, D, 1.0, 1.1)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:50,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += pop(f"#{sid}-bt", 0, .35)
    js += f'tl.fromTo("#{sid}-bt",{{scale:1}},{{scale:.9,duration:.08,yoyo:true,repeat:3}},.45);'
    for i in range(4):
        js += f'tl.fromTo("#{sid}-rg{i}",{{opacity:0}},{{opacity:1,duration:.08,yoyo:true,repeat:7}},{.5+i*.04:.2f});'
    js += f'tl.fromTo("#{sid}-ch",{{x:300}},{{x:0,duration:.35,ease:"power2.out"}},.2);'
    js += f'tl.fromTo("#{sid}-ch",{{rotation:-3}},{{rotation:3,duration:.1,yoyo:true,repeat:9}},{t*.55:.2f});'
    js += f'tl.to("#{sid}-dark",{{opacity:.8,duration:.2}},{t:.2f});' + pop(f"#{sid}-n", t + .05)
    js += f'tl.to("#{sid}-ch",{{x:-260,y:40,duration:.4,ease:"power2.out"}},{t:.2f});' + swap(f"{sid}c", 0, 1, t)
    js += f'tl.set("#{sid}-ch",{{zIndex:9}},{t:.2f});'
    return h, js


def s_cam(sid, D):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", bg_lift(sid), 0, 0, 0)
    h += L(f"{sid}-cc", cctv(420), 600, 300, 3)
    h += L(f"{sid}-ch", nick(f"{sid}c", ("think",), "chin", w=480), 60, 840, 2)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += f'<div class="full" style="filter:grayscale(1) contrast(1.15) brightness(.9)">{bg_lift(sid+"g")}'
    h += L(f"{sid}-ch2", nick(f"{sid}d", ("worried",), "down", w=520), 290, 760, 2) + '</div>'
    h += '<div class="full" style="background:repeating-linear-gradient(0deg,rgba(0,0,0,.18) 0 4px,rgba(0,0,0,0) 4px 9px);z-index:4"></div>'
    h += '<div class="full" style="background:radial-gradient(circle at 50% 50%,rgba(0,0,0,0) 55%,rgba(0,0,0,.7));z-index:5"></div>'
    h += f'<div id="{sid}-rec" class="l" style="left:110px;top:330px;width:56px;height:56px;border-radius:50%;background:#FF2B2B;z-index:6"></div>'
    h += f'<div class="l" style="left:185px;top:318px;font:900 72px Nunito;color:#fff;z-index:6">REC</div>'
    h += f'<div id="{sid}-ts" class="l" style="left:110px;top:430px;font:800 58px Nunito;color:#fff;z-index:6;letter-spacing:2px">VIE 23:<span id="{sid}-mm">14</span></div>'
    h += '</div>'
    t = D * .42
    js = cam(sid, t, 1.0, 1.35, -260, 330, 0)
    js += pop(f"#{sid}-cc", .05)
    js += f'tl.fromTo("#{sid}-cc",{{rotation:-8}},{{rotation:6,duration:.5,yoyo:true,repeat:3,ease:"sine.inOut"}},.3);'
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.1}},{{scale:1,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-rec",{{opacity:1}},{{opacity:0,duration:.3,yoyo:true,repeat:{int(D/.3)}}},{t:.2f});'
    js += f'const c{sid}={{v:14}};tl.fromTo(c{sid},{{v:14}},{{v:59,duration:{D-t:.2f},ease:"none",onUpdate:()=>{{document.querySelector("#{sid}-mm").textContent=String(Math.round(c{sid}.v)).padStart(2,"0")}}}},{t:.2f});'
    return h, js


def s_nofood(sid, D, split=.6):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", A.bg_cream(sid, "#FFF3E0", "#FFCC80"), 0, 0, 0)
    h += L(f"{sid}-sw", sandwich(340), 90, 420, 2) + L(f"{sid}-gl", glass(230), 720, 380, 2)
    h += L(f"{sid}-x1", red_x(320), 100, 380, 4) + L(f"{sid}-x2", red_x(300), 690, 380, 4)
    h += L(f"{sid}-ch", nick(f"{sid}c", ("worried",), "down", w=440), 320, 820, 3)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", bg_lift(sid + "b", light=False), 0, 0, 0)
    h += f'<div class="full" style="background:rgba(10,20,60,.45);z-index:1"></div>'
    h += f'<div id="{sid}-ly" class="l" style="left:310px;top:1010px;z-index:3;transform:rotate(-90deg);transform-origin:50% 50%">{nick(f"{sid}d", ("happy",), "down", w=460)}</div>'
    for i in range(3):
        h += f'<div id="{sid}-z{i}" class="big" style="left:{-120+i*90}px;top:{760-i*130}px;font-size:{90+i*30}px;z-index:5;opacity:0">Z</div>'
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.08)
    js += pop(f"#{sid}-sw", 0) + pop(f"#{sid}-gl", .1)
    js += f'tl.fromTo("#{sid}-x1",{{scale:2.4,opacity:0}},{{scale:1,opacity:1,duration:.25,ease:"power3.in"}},{D*.08:.2f});'
    js += f'tl.fromTo("#{sid}-x2",{{scale:2.4,opacity:0}},{{scale:1,opacity:1,duration:.25,ease:"power3.in"}},{D*.33:.2f});'
    js += f'tl.set("#{sid}-cam",{{scale:1}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.15}},{{scale:1.0,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    for i in range(3):
        js += f'tl.fromTo("#{sid}-z{i}",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.3}},{t+.15+i*.2:.2f});'
    return h, js


def s_days(sid, D, split=.55):
    h = L(f"{sid}-day", sky(sid), 0, 0, 0)
    h += L(f"{sid}-nt", sky(sid + "n", True), 0, 0, 1, "opacity:0")
    h += f'<div id="{sid}-sun" class="l" style="left:120px;top:1100px;width:220px;height:220px;border-radius:50%;background:#FFD23F;border:12px solid #1d1712;z-index:2"></div>'
    h += f'<div id="{sid}-moon" class="l" style="left:760px;top:1150px;width:190px;height:190px;border-radius:50%;background:#FFF3C4;border:12px solid #1d1712;z-index:2;opacity:0"></div>'
    h += L(f"{sid}-cal", calendar(sid, "SÁB", 440), 320, 300, 4)
    h += big(f"{sid}-nn", "NOCHE", 760, 140, "y")
    h += L(f"{sid}-ck", clock(sid, 230, "#FFF8E1"), 60, 780, 5)
    h += L(f"{sid}-ch", nick(f"{sid}c", ("think", "worried"), "chin", w=420), 640, 860, 5)
    t = D * split
    js = cam(sid, D, 1.05, 1.0)
    js += f'tl.fromTo("#{sid}-cal",{{rotationX:90,opacity:0}},{{rotationX:0,opacity:1,duration:.35,ease:"back.out(2)"}},0);'
    js += f'tl.fromTo("#{sid}-sun",{{x:0,y:0}},{{x:300,y:-700,duration:{t-.1:.2f},ease:"sine.out"}},0);'
    js += f'tl.to("#{sid}-sun",{{x:-400,y:-500,duration:.4,ease:"sine.in"}},{t-.05:.2f});'
    js += f'tl.to("#{sid}-nt",{{opacity:1,duration:.3}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-moon",{{opacity:0,x:0,y:0}},{{opacity:1,x:-300,y:-650,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += f'tl.set("#{sid}-nn",{{opacity:0}},0);' + pop(f"#{sid}-nn", t + .1)
    js += f'tl.fromTo("#{sid}-m",{{rotation:0,svgOrigin:"150 150"}},{{rotation:2160,svgOrigin:"150 150",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.fromTo("#{sid}-h",{{rotation:0,svgOrigin:"150 150"}},{{rotation:180,svgOrigin:"150 150",duration:{D:.2f},ease:"none"}},0);'
    js += swap(f"{sid}c", 0, 1, t) + f'tl.fromTo("#{sid}-cal",{{scale:1}},{{scale:1.08,duration:.12,yoyo:true,repeat:1}},{t:.2f});'
    return h, js


def s_rescue(sid, D, split=.5):
    h = L(f"{sid}-bg", bg_hall(sid), 0, 0, 0)
    h += f'<div id="{sid}-beam" class="l" style="left:240px;top:520px;width:600px;height:980px;z-index:9;opacity:0;background:radial-gradient(circle at 50% 40%,rgba(255,248,200,.9),rgba(255,248,200,0) 70%)"></div>'
    h += lift_doors(sid, L(f"{sid}-ch", nick(f"{sid}c", ("worried", "happy"), "up", w=440), 80, 260, 3), open_=False)
    h += L(f"{sid}-wk", worker(f"{sid}w", ("happy",), "point", w=420), -60, 900, 10)
    h += L(f"{sid}-cal", calendar(sid, "DOM", 300, "#43A047"), 120, 300, 20)
    h += big(f"{sid}-hr", "16:00", 330, 140, "y")
    h.replace("", "")
    t = D * split
    js = cam(sid, D, 1.0, 1.12, 0, -60)
    js += pop(f"#{sid}-cal", .05) + f'tl.set("#{sid}-hr",{{opacity:0}},0);' + pop(f"#{sid}-hr", .25)
    js += f'tl.fromTo("#{sid}-hr",{{x:160}},{{x:160,duration:.01}},0);'
    js += f'tl.to(["#{sid}-cal","#{sid}-hr"],{{opacity:0,duration:.2}},{t+.5:.2f});'
    js += doors_to(sid, t, True, .7)
    js += f'tl.to("#{sid}-beam",{{opacity:1,duration:.4}},{t+.2:.2f});'
    js += f'tl.fromTo("#{sid}-wk",{{x:-500}},{{x:0,duration:.5,ease:"power2.out"}},{t+.3:.2f});'
    js += swap(f"{sid}c", 0, 1, t + .4) + f'tl.fromTo("#{sid}-ch",{{y:0}},{{y:-30,duration:.25,yoyo:true,repeat:5,ease:"sine.inOut"}},{t+.5:.2f});'
    return h, js


def s_safe(sid, D, split=.45):
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", bg_lift(sid), 0, 0, 0)
    h += L(f"{sid}-ch", nick(f"{sid}c", ("worried",), "up", w=540), 270, 760, 2)
    h += L(f"{sid}-x", red_x(380), 350, 400, 5)
    h += big(f"{sid}-no", "¡NO SALGAS!", 330, 130, "", 21)
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "g", "#E8FFF1", "#A8E6C2"), 0, 0, 0)
    h += L(f"{sid}-shd", shield(320), 380, 600, 3)
    h += big(f"{sid}-in", "DENTRO =<br>SEGURO", 300, 120, "y")
    h += L(f"{sid}-ch2", nick(f"{sid}d", ("smug", "happy"), "hips", w=420), 20, 900, 4)
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.08)
    js += f'tl.fromTo("#{sid}-ch",{{x:-6}},{{x:6,duration:.08,yoyo:true,repeat:{int(t/.08)}}},0);'
    js += f'tl.fromTo("#{sid}-x",{{scale:2.5,opacity:0}},{{scale:1,opacity:1,duration:.25,ease:"power3.in"}},.35);' + pop(f"#{sid}-no", .5)
    js += f'tl.set("#{sid}-cam",{{scale:1}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.1}},{{scale:1,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += pop(f"#{sid}-shd", t + .1) + pop(f"#{sid}-in", t + .25) + swap(f"{sid}d", 0, 1, t + (D - t) * .5)
    return h, js


BUILDERS = {"hook": s_hook, "hours": s_hours, "city": s_city, "stuck": s_stuck, "alarm": s_alarm, "cam": s_cam,
            "nofood": s_nofood, "days": s_days, "rescue": s_rescue, "safe": s_safe,
            "loop": lambda sid, D: s_hook(sid, D, .35, loop=True)}

# efectos suaves (volumen ≤ 0,3)
SFX_AT = {"hook": [("whoosh", .3, .2), ("boing", "split", .2)], "hours": [("pop", "x.45", .22)],
          "city": [("whoosh", 0, .18), ("pop", "split", .2)], "stuck": [("boing", "split", .25)],
          "alarm": [("buzz", .45, .18), ("whoosh", "split", .15)], "cam": [("whoosh", .42, .18)],
          "nofood": [("pop", .08, .22), ("pop", .33, .22), ("bubble", "split", .15)],
          "days": [("whoosh", 0, .15), ("whoosh", "split", .15)], "rescue": [("ding", "split", .25)],
          "safe": [("pop", .35, .2), ("ding", "split", .2)], "loop": [("ding", .1, .2)]}


def sfx_list():
    out = []
    for sc in T["scenes"]:
        sid, kind, s, d = sc[:4]
        kw = sc[4] if len(sc) > 4 else {}
        for name, at, vol in SFX_AT.get(kind, []):
            if at == "split":
                at = kw.get("split", .5) * d
            elif isinstance(at, str):
                at = float(at[1:]) * d
            elif at < 1:
                at = at * d if kind in ("nofood", "cam") else at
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
