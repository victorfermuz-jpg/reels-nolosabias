"""HyperFrames: ¿Y si te pasas nace un bebé en pleno vuelo? Uso: python3 build.py <project_dir> <timing.json>"""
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
HAIR_M = (f'<path d="M60 200 C40 20 360 20 340 200 L350 360 Q320 380 300 340 C300 200 290 130 200 110 C110 130 100 200 100 340 Q80 380 50 360z" '
          f'fill="#5D4037" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
BELLY = f'<ellipse cx="236" cy="440" rx="74" ry="66" fill="#F48FB1" stroke="{INK}" stroke-width="10"/>'
HAT_FA = (f'<path d="M110 92 q90 -60 180 0 l-10 34 h-160z" fill="#1E3A8A" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
          '<path d="M118 112 h164" stroke="#FFD23F" stroke-width="10"/>')
TIE = f'<path d="M188 330 h24 l-6 20 l14 70 l-20 24 l-20 -24 l14 -70z" fill="#E53935" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
HAIR_DAD = f'<path d="M70 170 q-10 -150 130 -152 q140 2 130 152 q-36 -80 -130 -80 q-94 0 -130 80z" fill="#3E2723" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'


def you(cid, exprs=("surprised",), arms="down", w=480):
    return A.character(cid, hat_kind="cap_blue", shirt="#F2B92B", stripes=True, exprs=exprs, arms=arms, w=w)


def mother(cid, exprs=("surprised",), arms="hold", w=480, pregnant=True):
    return A.character(cid, hat_kind=HAIR_M, shirt="#EC407A", exprs=exprs, arms=arms,
                       extra_front=BELLY if pregnant else "", w=w)


def dad(cid, exprs=("happy",), arms="down", w=440):
    return A.character(cid, hat_kind=HAIR_DAD, shirt="#43A047", exprs=exprs, arms=arms, w=w)


def attendant(cid, exprs=("smug",), arms="point", w=460):
    return A.character(cid, hat_kind=HAT_FA, shirt="#1E3A8A", exprs=exprs, arms=arms, extra_front=TIE, w=w)


def baby(cid, exprs=("happy",), w=320):
    """bebé envuelto en una mantita"""
    faces = "".join(A.face(e, cid, i) for i, e in enumerate(exprs))
    inner = (f'<path d="M70 300 q130 -60 260 0 q40 180 -30 300 q-100 40 -200 0 q-70 -120 -30 -300z" fill="#81D4FA" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
             '<path d="M100 420 q100 40 200 0" fill="none" stroke="#4FC3F7" stroke-width="10"/>'
             f'<g id="{cid}-head" style="transform-origin:200px 320px"><circle cx="200" cy="195" r="136" fill="{A.SKIN}" stroke="{INK}" stroke-width="12"/>'
             '<ellipse cx="120" cy="246" rx="24" ry="14" fill="#FF9C9C" opacity=".6"/><ellipse cx="280" cy="246" rx="24" ry="14" fill="#FF9C9C" opacity=".6"/>'
             f'{faces}<path d="M190 62 q-10 -40 30 -40 q-30 10 -10 42" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/></g>')
    return A.svg(inner, "40 30 320 600", w, int(w * 600 / 320))


# ---------------- decorados ----------------
def bg_cabin(cid):
    wins = ""
    for x in (80, 860):
        for y in (360, 700):
            wins += (f'<rect x="{x}" y="{y}" width="140" height="200" rx="60" fill="#B3E5FC" stroke="{INK}" stroke-width="10"/>'
                     f'<ellipse cx="{x+60}" cy="{y+120}" rx="40" ry="18" fill="#fff"/>')
    seats = ""
    for x in (40, 790):
        seats += (f'<rect x="{x}" y="1010" width="250" height="300" rx="40" fill="#3949AB" stroke="{INK}" stroke-width="10"/>'
                  f'<rect x="{x+30}" y="1030" width="190" height="70" rx="20" fill="#E8EAF6" stroke="{INK}" stroke-width="7"/>')
    inner = (f'<rect width="1080" height="1920" fill="#EDE7DC"/>'
             f'<path d="M0 0 H1080 V230 Q540 330 0 230z" fill="#D7CCC8" stroke="{INK}" stroke-width="10"/>'
             + "".join(f'<circle cx="{x}" cy="250" r="12" fill="#FFD23F" stroke="{INK}" stroke-width="5"/>' for x in (380, 540, 700)) +
             f'{wins}<path d="M0 1200 L330 980 H750 L1080 1200 V1920 H0z" fill="#7986CB"/>'
             '<path d="M380 1920 L470 980 H610 L700 1920z" fill="#C5CAE9"/>'
             f'<path d="M0 1200 L330 980 H750 L1080 1200" fill="none" stroke="{INK}" stroke-width="10"/>{seats}')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_sky(cid, land=None):
    import random
    r = random.Random(5)
    clouds = "".join(f'<g transform="translate({r.randint(-60,1000)} {r.randint(200,1500)}) scale({r.choice([.8,1,1.3])})">'
                     '<ellipse cx="0" cy="0" rx="110" ry="48" fill="#fff"/><ellipse cx="60" cy="-30" rx="70" ry="50" fill="#fff"/>'
                     '<ellipse cx="-50" cy="-20" rx="60" ry="40" fill="#fff"/></g>' for _ in range(9))
    inner = (f'<defs><linearGradient id="{cid}-sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FC3F7"/><stop offset="1" stop-color="#E1F5FE"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-sg)"/>{clouds}')
    if land:
        inner += (f'<path d="M0 1180 q270 -60 540 0 q270 60 540 0 V1920 H0z" fill="{land}" stroke="{INK}" stroke-width="10"/>'
                  '<path d="M0 1260 q270 -40 540 0 q270 40 540 0" fill="none" stroke="#2E7D32" stroke-width="8" opacity=".5"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


# ---------------- objetos ----------------
def plane(cid, w=900, tail="#E53935", flag=False):
    wins = "".join(f'<circle cx="{x}" cy="150" r="16" fill="#B3E5FC" stroke="{INK}" stroke-width="6"/>' for x in range(260, 720, 60))
    fl = ""
    if flag:
        fl = (f'<g id="{cid}-tf"><rect x="770" y="40" width="96" height="66" fill="#fff" stroke="{INK}" stroke-width="6"/>'
              '<rect x="773" y="43" width="30" height="60" fill="#43A047"/><rect x="833" y="43" width="30" height="60" fill="#FB8C00"/></g>')
    inner = (f'<path d="M760 120 L840 -20 H910 L880 130z" fill="{tail}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>{fl}'
             f'<path d="M140 110 H860 q60 0 60 50 q0 50 -60 50 H150 q-110 0 -130 -50 q20 -50 120 -50z" fill="#FAFAFA" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M70 140 q20 -20 60 -20 v40 h-80z" fill="#263238" stroke="{INK}" stroke-width="7"/>'
             f'<path d="M30 185 H900" stroke="{tail}" stroke-width="12"/>{wins}'
             f'<path d="M380 180 L540 330 H620 L540 180z" fill="#CFD8DC" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M800 120 L900 60 H930 L870 135z" fill="#CFD8DC" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
    return A.svg(inner, "0 -40 960 380", w, int(w * 380 / 960))


def ticket(cid, w=640):
    inner = (f'<path d="M20 20 H620 V110 a40 40 0 0 0 0 80 V280 H20 V190 a40 40 0 0 0 0 -80z" fill="#FFF8E1" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
             f'<path d="M470 30 V270" stroke="{INK}" stroke-width="6" stroke-dasharray="16 12"/>'
             f'<text x="245" y="110" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="58" fill="#1E3A8A">GRATIS</text>'
             f'<text x="245" y="180" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="44" fill="{INK}">DE POR VIDA</text>'
             f'<text x="545" y="170" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="70" fill="#E53935">∞</text>'
             f'<g id="{cid}-stamp" opacity="0"><g transform="rotate(-14 320 150)"><rect x="140" y="80" width="360" height="140" rx="16" fill="none" stroke="#E53935" stroke-width="14"/>'
             '<text x="320" y="188" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="104" fill="#E53935">MITO</text></g></g>')
    return A.svg(inner, "0 0 640 300", w, int(w * 300 / 640))


def gift(w=320):
    inner = (f'<rect x="30" y="120" width="260" height="200" rx="12" fill="#AB47BC" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="10" y="80" width="300" height="60" rx="10" fill="#CE93D8" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="140" y="80" width="40" height="240" fill="#FFD23F" stroke="{INK}" stroke-width="7"/>'
             f'<path d="M160 80 q-80 -90 -100 -20 q10 30 100 20 q80 -90 100 -20 q-10 30 -100 20z" fill="#FFD23F" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 320 330", w, int(w * 330 / 320))


def law_book(w=320):
    inner = (f'<rect x="30" y="20" width="250" height="320" rx="14" fill="#6D4C41" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="50" y="20" width="18" height="320" fill="#4E342E"/>'
             f'<text x="170" y="170" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="72" fill="#FFD23F">LEY</text>'
             '<path d="M110 220 h120 M110 250 h120" stroke="#FFD23F" stroke-width="8" stroke-linecap="round"/>')
    return A.svg(inner, "0 0 310 360", w, int(w * 360 / 310))


def no_entry(w=300):
    inner = (f'<circle cx="150" cy="150" r="130" fill="#E53935" stroke="{INK}" stroke-width="12"/>'
             f'<rect x="60" y="125" width="180" height="50" rx="10" fill="#fff" stroke="{INK}" stroke-width="6"/>')
    return A.svg(inner, "0 0 300 300", w, w)


def globe(w=380):
    inner = (f'<circle cx="190" cy="190" r="170" fill="#4FC3F7" stroke="{INK}" stroke-width="12"/>'
             '<path d="M70 120 q40 -40 90 -20 q30 40 -10 70 q-40 10 -40 50 q-30 20 -50 -20 q-10 -40 10 -80z" fill="#66BB6A"/>'
             '<path d="M230 80 q60 0 90 60 q-20 30 -60 20 q-30 -30 -30 -80z M220 240 q50 -20 80 20 q-10 60 -60 70 q-40 -30 -20 -90z" fill="#66BB6A"/>'
             f'<circle cx="190" cy="190" r="170" fill="none" stroke="{INK}" stroke-width="12"/>')
    return A.svg(inner, "0 0 380 380", w, w)


def flag_us(w=360):
    stripes = "".join(f'<rect x="26" y="{20+k*20}" width="300" height="20" fill="{"#E53935" if k % 2 == 0 else "#fff"}"/>' for k in range(10))
    stars = "".join(f'<circle cx="{40+i*24}" cy="{36+j*24}" r="6" fill="#fff"/>' for i in range(5) for j in range(4))
    inner = (f'<path d="M20 10 V320" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>{stripes}'
             f'<rect x="26" y="20" width="134" height="110" fill="#1E3A8A"/>{stars}'
             f'<rect x="26" y="20" width="300" height="200" fill="none" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 340 330", w, int(w * 330 / 340))


def flag_es(w=360):
    inner = (f'<path d="M20 10 V320" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
             '<rect x="26" y="20" width="300" height="50" fill="#C62828"/><rect x="26" y="70" width="300" height="100" fill="#FFC400"/>'
             '<rect x="26" y="170" width="300" height="50" fill="#C62828"/>'
             f'<rect x="26" y="20" width="300" height="200" fill="none" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 340 330", w, int(w * 330 / 340))


def passport(color="#8E1B1B", w=220, mark=""):
    inner = (f'<rect x="10" y="10" width="200" height="280" rx="16" fill="{color}" stroke="{INK}" stroke-width="10"/>'
             '<circle cx="110" cy="120" r="44" fill="none" stroke="#FFD23F" stroke-width="8"/>'
             '<path d="M66 120 h88 M110 76 v88" stroke="#FFD23F" stroke-width="5"/>'
             f'<rect x="50" y="200" width="120" height="16" rx="6" fill="#FFD23F"/><rect x="70" y="230" width="80" height="12" rx="5" fill="#FFD23F"/>{mark}')
    return A.svg(inner, "0 0 220 300", w, int(w * 300 / 220))


def qmark(w=160, color="#FFD23F"):
    return f'<div style="font:900 {w}px Nunito;color:{color};-webkit-text-stroke:12px {INK};paint-order:stroke fill;line-height:1">?</div>'


def pin(w=200):
    inner = (f'<path d="M100 270 C40 170 20 140 20 100 a80 80 0 0 1 160 0 c0 40 -20 70 -80 170z" fill="#E53935" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
             f'<circle cx="100" cy="100" r="32" fill="#fff" stroke="{INK}" stroke-width="8"/>')
    return A.svg(inner, "0 0 200 280", w, int(w * 280 / 200))


def cry(sid, x, y, t0, z=8):
    """lagrimitas / notas de llanto"""
    h, js = "", ""
    for i, (dx, dy) in enumerate([(0, 0), (160, 30)]):
        h += L(f"{sid}-cr{i}", A.drop(46), x + dx, y + dy, z, "opacity:0")
        js += f'tl.fromTo("#{sid}-cr{i}",{{opacity:1,y:0}},{{opacity:0,y:120,duration:.6,repeat:3}},{t0+i*.15:.2f});'
    return h, js


# ---------------- escenas ----------------
def s_hook(sid, D, split=.5):
    t = D * split
    h = FLASH.format(sid)
    h += f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_cabin(sid), 0, 0, 0)
    h += L(f"{sid}-mo", mother(f"{sid}m", ("surprised", "happy"), "hold", w=480), 300, 640, 3)
    h += L(f"{sid}-bb", baby(f"{sid}b", ("surprised",), 230), 730, 720, 5, "opacity:0")
    h += big(f"{sid}-t", "¡UN BEBÉ!", 330, 160, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_sky(sid + "b"), 0, 0, 0)
    h += L(f"{sid}-pl", plane(sid, 900, flag=False), 90, 640, 3)
    h += big(f"{sid}-q", "¿EN PLENO<br>VUELO?", 300, 140, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += f'tl.fromTo("#{sid}-mo",{{y:300}},{{y:0,duration:.3,ease:"back.out(1.6)"}},0);'
    js += f'tl.set(["#{sid}-t","#{sid}-q"],{{opacity:0}},0);' + pop(f"#{sid}-t", .1) + pop(f"#{sid}-bb", .25) + swap(f"{sid}m", 0, 1, t * .7)
    sh, sj = sparkles(sid, [(640, 640, 90), (880, 700, 70), (700, 980, 60)], .3)
    sj += "".join(f'tl.set("#{sid}-sp{i}",{{opacity:0}},{t:.2f});' for i in range(3))
    js += flash(sid, t) + cut(sid, "A", "B", t) + pop(f"#{sid}-q", t + .05)
    js += f'tl.fromTo("#{sid}-pl",{{x:-500,y:40}},{{x:40,y:-30,duration:{max(.3,D-t):.2f},ease:"power1.out"}},{t:.2f});'
    return h + sh, js + sj


def s_myth(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#E1F5FE", "#81D4FA"), 0, 0, 0)
    h += L(f"{sid}-bb", baby(f"{sid}b", ("happy", "worried"), 240), 420, 500, 3)
    h += L(f"{sid}-tk", ticket(sid, 680), 200, 720, 6)
    h += big(f"{sid}-t", "¿GRATIS<br>DE POR VIDA?", 300, 110, "y")
    h += big(f"{sid}-m", "¡MITO!", 320, 190, "r")
    js = cam(sid, D, 1.0, 1.12)
    js += f'tl.set(["#{sid}-t","#{sid}-m"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-tk", .2)
    js += f'tl.fromTo("#{sid}-tk",{{rotation:-4}},{{rotation:4,duration:.35,yoyo:true,repeat:{max(1,int(t/.35)-1)},ease:"sine.inOut"}},.4);'
    js += f'tl.to("#{sid}-t",{{opacity:0,duration:.1}},{t:.2f});' + pop(f"#{sid}-m", t + .03)
    js += f'tl.fromTo("#{sid}-stamp",{{opacity:0,scale:2,transformOrigin:"320px 150px"}},{{opacity:1,scale:1,duration:.18,ease:"power2.in"}},{t+.1:.2f});'
    js += shake(sid, t + .28, 3, 16) + swap(f"{sid}b", 0, 1, t + .3)
    return h, js


def s_gift(sid, D, split=.45):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#EFEBE9", "#BCAAA4"), 0, 0, 0)
    h += L(f"{sid}-lb", law_book(420), 330, 540, 3)
    h += L(f"{sid}-ne", no_entry(240), 640, 820, 6, "opacity:0")
    h += big(f"{sid}-t", "NINGUNA LEY", 330, 130, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_cabin(sid + "b"), 0, 0, 0)
    h += L(f"{sid}-fa", attendant(f"{sid}a", ("happy",), "up", w=460), 120, 640, 3)
    h += L(f"{sid}-gf", gift(300), 620, 700, 5)
    h += big(f"{sid}-t2", "A VECES,<br>DE REGALO", 300, 120, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1)
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-lb", 0, .3)
    js += pop(f"#{sid}-ne", min(t - .2, .6)) + shake(sid, min(t - .2, .6) + .1, 2, 10)
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-t2", t + .03) + pop(f"#{sid}-gf", t + .15)
    js += f'tl.fromTo("#{sid}-gf",{{rotation:-8}},{{rotation:8,duration:.25,yoyo:true,repeat:{max(1,int((D-t)/.25)-1)}}},{t+.5:.2f});'
    sh, sj = sparkles(sid, [(600, 640, 80), (900, 760, 70), (640, 1000, 60)], t + .3)
    return h + sh, js + sj


def s_country(sid, D, split=.5):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_cabin(sid), 0, 0, 0)
    h += L(f"{sid}-mo", mother(f"{sid}m", ("happy", "think"), "hold", w=480, pregnant=False), 220, 640, 3)
    h += L(f"{sid}-bb", baby(f"{sid}b", ("happy",), 200), 700, 800, 5)
    h += big(f"{sid}-t", "LO COMPLICADO...", 330, 105, "")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-gl", globe(360), 360, 560, 2)
    h += L(f"{sid}-bb2", baby(f"{sid}c", ("surprised",), 260), 410, 700, 4)
    h += L(f"{sid}-q1", qmark(170), 150, 600, 6, "opacity:0") + L(f"{sid}-q2", qmark(140), 820, 660, 6, "opacity:0")
    h += big(f"{sid}-t2", "¿DE QUÉ PAÍS ES?", 330, 108, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.15, 0, -50)
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + swap(f"{sid}m", 0, 1, t * .5)
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-t2", t + .03) + pop(f"#{sid}-q1", t + .2) + pop(f"#{sid}-q2", t + .3)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:40,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.fromTo("#{sid}-gl",{{rotation:0}},{{rotation:30,duration:{max(.2,D-t):.2f},ease:"none"}},{t:.2f});'
    return h, js


def s_soil(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", bg_sky(sid, land="#66BB6A"), 0, 0, 0)
    h += L(f"{sid}-pn", pin(200), 440, 720, 4)
    h += L(f"{sid}-bb", baby(f"{sid}b", ("happy",), 220), 130, 800, 3, "opacity:0")
    h += L(f"{sid}-pp", passport("#1E3A8A", 200), 760, 760, 5, "opacity:0")
    h += big(f"{sid}-t", "NACIONALIDAD", 330, 115, "y")
    h += big(f"{sid}-t2", "POR NACER<br>EN SU SUELO", 300, 120, "")
    js = cam(sid, D, 1.05, 1.0)
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-pp", .3)
    js += f'tl.fromTo("#{sid}-pn",{{y:-600}},{{y:0,duration:.4,ease:"bounce.out"}},{t:.2f});'
    js += f'tl.to("#{sid}-t",{{opacity:0,duration:.1}},{t:.2f});' + pop(f"#{sid}-t2", t + .03) + pop(f"#{sid}-bb", t + .3)
    return h, js


def s_sky(sid, D, split=.45):
    t = D * split
    h = FLASH.format(sid)
    h += f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_sky(sid, land="#81C784"), 0, 0, 0)
    h += L(f"{sid}-fu", flag_us(300), 700, 880, 2)
    h += L(f"{sid}-pl", plane(sid, 700), 40, 560, 4)
    h += big(f"{sid}-t", "¡SU CIELO<br>TAMBIÉN!", 300, 130, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid + "b", "#E3F2FD", "#90CAF9"), 0, 0, 0)
    h += L(f"{sid}-fu2", flag_us(320), 90, 620, 2)
    h += L(f"{sid}-bb", baby(f"{sid}b", ("happy",), 280), 440, 640, 3)
    h += L(f"{sid}-pp", passport("#1E3A8A", 200), 780, 800, 5, "opacity:0")
    h += big(f"{sid}-t2", "ESTADOUNIDENSE", 340, 96, "y")
    h += '</div>'
    js = f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05)
    js += f'tl.fromTo("#{sid}-pl",{{x:-300}},{{x:300,duration:{t:.2f},ease:"none"}},0);'
    js += flash(sid, t) + cut(sid, "A", "B", t) + pop(f"#{sid}-t2", t + .05) + pop(f"#{sid}-pp", t + .25)
    js += cam(sid, D - t, 1.0, 1.1, 0, 0, 0, f"#{sid}-B")
    sh, sj = sparkles(sid, [(760, 700, 80), (980, 900, 60)], t + .4)
    return h + sh, js + sj


def s_parents(sid, D, split=.55):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#FFF8E1", "#FFE082"), 0, 0, 0)
    h += L(f"{sid}-fe", flag_es(300), 390, 300, 1)
    h += L(f"{sid}-mo", mother(f"{sid}m", ("happy",), "down", w=400, pregnant=False), 60, 660, 3)
    h += L(f"{sid}-da", dad(f"{sid}d", ("smug",), "down", w=400), 620, 660, 3)
    h += big(f"{sid}-t", "LOS PADRES", 560, 110, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-bb", baby(f"{sid}b", ("happy",), 280), 400, 640, 3)
    h += L(f"{sid}-pp", passport("#8E1B1B", 220), 120, 760, 5, "opacity:0")
    h += L(f"{sid}-fe2", flag_es(260), 760, 620, 2)
    h += big(f"{sid}-t2", "¡ESPAÑOL!", 330, 160, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.08)
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-fe", .05) + pop(f"#{sid}-t", t * .5)
    js += f'tl.fromTo(["#{sid}-mo","#{sid}-da"],{{y:300}},{{y:0,duration:.35,ease:"back.out(1.6)",stagger:.1}},.1);'
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-t2", t + .03) + pop(f"#{sid}-pp", t + .2)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:-40,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    return h, js


def s_plane(sid, D, split=.4):
    t = D * split
    h = L(f"{sid}-bg", bg_sky(sid), 0, 0, 0)
    h += f'<div id="{sid}-pw" class="l" style="left:60px;top:560px;z-index:3;transform-origin:780px 80px">{plane(sid, 960, tail="#1E88E5", flag=True)}</div>'
    h += f'<div id="{sid}-ring" class="l" style="left:770px;top:520px;width:220px;height:220px;border-radius:50%;border:14px solid #FFD23F;box-shadow:0 0 0 8px #1d1712;z-index:9;opacity:0"></div>'
    h += big(f"{sid}-t", "Y A VECES...", 320, 120, "")
    h += big(f"{sid}-t2", "¡EL PAÍS<br>DEL AVIÓN!", 280, 130, "y")
    js = f'tl.fromTo("#{sid}-pw",{{x:-200,y:20}},{{x:0,y:-10,duration:{t:.2f},ease:"power1.out"}},0);'
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05)
    js += f'tl.to("#{sid}-t",{{opacity:0,duration:.1}},{t:.2f});' + pop(f"#{sid}-t2", t + .03)
    js += pop(f"#{sid}-ring", t + .2) + f'tl.to("#{sid}-ring",{{scale:1.12,duration:.25,yoyo:true,repeat:3}},{t+.5:.2f});'
    js += cam(sid, D, 1.0, 1.15, -60, 0, t)
    return h, js


def s_two(sid, D, split=.6):
    t = D * split
    h = FLASH.format(sid) + L(f"{sid}-bg", A.bg_cream(sid, "#F3E5F5", "#CE93D8"), 0, 0, 0)
    h += L(f"{sid}-bb", baby(f"{sid}b", ("happy", "surprised"), 240), 420, 820, 3)
    h += L(f"{sid}-p1", passport("#1E3A8A", 200), 180, 560, 5, "opacity:0")
    h += L(f"{sid}-p2", passport("#8E1B1B", 200), 700, 560, 5, "opacity:0")
    h += L(f"{sid}-p3", passport("#2E7D32", 200), 440, 480, 6, "opacity:0")
    h += big(f"{sid}-n", "x2", 300, 170, "y")
    h += big(f"{sid}-n3", "¡x3!", 300, 190, "r")
    js = cam(sid, D, 1.0, 1.1)
    js += f'tl.set(["#{sid}-n","#{sid}-n3"],{{opacity:0}},0);' + pop(f"#{sid}-p1", .1) + pop(f"#{sid}-p2", .35) + pop(f"#{sid}-n", .4)
    js += f'tl.to("#{sid}-n",{{opacity:0,duration:.1}},{t:.2f});' + flash(sid, t) + pop(f"#{sid}-n3", t + .03) + pop(f"#{sid}-p3", t + .1)
    js += shake(sid, t + .1, 3, 14) + swap(f"{sid}b", 0, 1, t + .1)
    return h, js


def s_rule(sid, D, split=.45):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_cabin(sid), 0, 0, 0)
    h += L(f"{sid}-fa", attendant(f"{sid}a", ("smug",), "hips", w=440), 330, 640, 3)
    h += L(f"{sid}-sg", A.sign("AEROLÍNEAS", 620), 230, 330, 20)
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_cabin(sid + "b"), 0, 0, 0)
    h += L(f"{sid}-mo", mother(f"{sid}m", ("worried",), "hold", w=440), 100, 660, 3)
    h += L(f"{sid}-fa2", attendant(f"{sid}c", ("smug",), "point", w=420), 600, 660, 3)
    h += L(f"{sid}-ne", no_entry(200), 440, 560, 6, "opacity:0")
    h += big(f"{sid}-t", "¡NO VUELAS!", 300, 140, "r")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += pop(f"#{sid}-sg", .05) + f'tl.fromTo("#{sid}-fa",{{y:300}},{{y:0,duration:.3,ease:"back.out(1.6)"}},0);'
    js += cut(sid, "A", "B", t) + f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", t + .03) + pop(f"#{sid}-ne", t + .25)
    js += shake(sid, t + .25, 2, 12)
    return h, js


def s_loop(sid, D, split=.4):
    t = D * split
    h = L(f"{sid}-bg", bg_sky(sid), 0, 0, 0)
    h += L(f"{sid}-pl", plane(sid, 900), 90, 820, 3)
    h += L(f"{sid}-bb", baby(f"{sid}b", ("happy", "surprised"), 230), 425, 560, 5, "opacity:0")
    h += L(f"{sid}-f1", flag_us(220), 60, 560, 4, "opacity:0") + L(f"{sid}-f2", flag_es(220), 800, 560, 4, "opacity:0")
    h += big(f"{sid}-q", "¿DE DÓNDE<br>SERÍA?", 300, 130, "y")
    js = cam(sid, D, 1.12, 1.0)
    js += f'tl.fromTo("#{sid}-pl",{{x:-80}},{{x:80,duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.set("#{sid}-q",{{opacity:0}},0);' + pop(f"#{sid}-q", .05)
    js += pop(f"#{sid}-bb", t) + pop(f"#{sid}-f1", t + .2) + pop(f"#{sid}-f2", t + .35) + swap(f"{sid}b", 0, 1, t + .8)
    return h, js


BUILDERS = {"hook": s_hook, "myth": s_myth, "gift": s_gift, "country": s_country, "soil": s_soil, "sky": s_sky,
            "parents": s_parents, "plane": s_plane, "two": s_two, "rule": s_rule, "loop": s_loop}

SFX_AT = {"hook": [("pop", .1, .18), ("whoosh", "split", .18)], "myth": [("ding", .05, .15), ("boing", "split", .2)],
          "gift": [("buzz", .3, .12), ("ding", "split", .15)], "country": [("whoosh", "split", .15)],
          "soil": [("boing", "split", .18)], "sky": [("whoosh", .05, .12), ("ding", "split", .15)],
          "parents": [("pop", .05, .15), ("pop", "split", .18)], "plane": [("whoosh", .02, .15), ("ding", "split", .15)],
          "two": [("pop", .05, .15), ("boing", "split", .2)], "rule": [("buzz", "split", .15)],
          "loop": [("whoosh", .02, .15), ("pop", "split", .15)]}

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
