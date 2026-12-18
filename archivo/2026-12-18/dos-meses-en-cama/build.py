"""HyperFrames: ¿Y si te pasas dos meses sin salir de la cama? Uso: python3 build.py <project_dir> <timing.json>"""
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
def you(cid, exprs=("surprised",), arms="down", w=480):
    return A.character(cid, hat_kind="cap_blue", shirt="#F2B92B", stripes=True, exprs=exprs, arms=arms, w=w)


GLASSES = (f'<circle cx="152" cy="200" r="38" fill="none" stroke="{INK}" stroke-width="8"/>'
           f'<circle cx="248" cy="200" r="38" fill="none" stroke="{INK}" stroke-width="8"/><path d="M190 200 h20" stroke="{INK}" stroke-width="8"/>')
HAIR_S = (f'<path d="M66 170 C60 20 340 20 334 170 C300 110 240 96 200 98 C150 96 100 110 66 170z" fill="#9E9E9E" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
COAT = (f'<path d="M200 330 v180" stroke="{INK}" stroke-width="5"/><path d="M170 324 L200 380 L230 324" fill="none" stroke="#90A4AE" stroke-width="10"/>'
        f'<rect x="150" y="400" width="34" height="40" rx="5" fill="#E3F2FD" stroke="{INK}" stroke-width="5"/>')


def scientist(cid, exprs=("smug",), arms="point", w=480):
    return A.character(cid, hat_kind=HAIR_S, shirt="#FFFFFF", exprs=exprs, arms=arms,
                       extra_front=COAT + f'<g transform="translate(0 0)">{GLASSES}</g>', w=w)


PACK = f'<rect x="100" y="300" width="200" height="200" rx="30" fill="#B0BEC5" stroke="{INK}" stroke-width="10"/>'


def astronaut(cid, exprs=("happy",), arms="up", w=440):
    return A.character(cid, hat_kind="visor", shirt="#ECEFF1", exprs=exprs, arms=arms, extra_back=PACK, w=w)


def lying(id_, svg_html, w, cx, cy, z=3, ang=-90, extra=""):
    """personaje tumbado (cabeza a la izquierda), centrado en (cx, cy)"""
    h = int(w * 760 / 480)
    return (f'<div id="{id_}" class="l" style="left:{cx - w/2:.0f}px;top:{cy - h/2:.0f}px;z-index:{z};'
            f'transform:rotate({ang}deg);transform-origin:50% 50%;{extra}">{svg_html}</div>')


# ---------------- decorados ----------------
def bg_room(cid):
    win = (f'<rect x="640" y="300" width="320" height="380" rx="14" fill="#1A237E" stroke="{INK}" stroke-width="10"/>'
           '<circle cx="880" cy="390" r="40" fill="#FFF59D"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff"/>' for x, y in [(690, 360), (760, 450), (700, 560), (900, 520), (820, 610)]) +
           f'<path d="M800 300 V680 M640 490 H960" stroke="{INK}" stroke-width="8"/>')
    frame = (f'<rect x="130" y="360" width="240" height="190" rx="8" fill="#FFE082" stroke="{INK}" stroke-width="8"/>'
             '<path d="M150 530 l60 -80 l50 60 l40 -40 l50 60z" fill="#66BB6A"/>')
    inner = (f'<rect width="1080" height="1920" fill="#B3E5FC"/>'
             + "".join(f'<path d="M{x} 0 V1200" stroke="#81D4FA" stroke-width="14"/>' for x in range(60, 1080, 120)) +
             f'{win}{frame}<rect y="1200" width="1080" height="720" fill="#BC8A5F"/>'
             + "".join(f'<path d="M0 {y} H1080" stroke="#A0714A" stroke-width="6"/>' for y in range(1260, 1920, 70)) +
             f'<path d="M0 1200 H1080" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_lab(cid):
    tiles = "".join(f'<rect x="{x}" y="{y}" width="135" height="135" fill="none" stroke="#CFD8DC" stroke-width="4"/>' for x in range(0, 1080, 135) for y in range(0, 1200, 135))
    mon = ""
    for k, x in enumerate((90, 770)):
        mon += (f'<rect x="{x}" y="620" width="220" height="160" rx="12" fill="#263238" stroke="{INK}" stroke-width="8"/>'
                f'<path d="M{x+15} 710 h40 l15 -40 l20 80 l20 -60 l15 20 h80" fill="none" stroke="#69F0AE" stroke-width="7"/>'
                f'<rect x="{x+100}" y="780" width="20" height="60" fill="#90A4AE" stroke="{INK}" stroke-width="5"/>')
    inner = (f'<rect width="1080" height="1920" fill="#ECEFF1"/>{tiles}{mon}'
             '<rect y="1200" width="1080" height="720" fill="#B0BEC5"/>'
             + "".join(f'<path d="M{x} 1200 L{540+(x-540)*2} 1920" stroke="#90A4AE" stroke-width="6"/>' for x in range(-360, 1500, 180)) +
             f'<path d="M0 1200 H1080" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_space(cid):
    import random
    r = random.Random(3)
    stars = "".join(f'<circle cx="{r.randint(0,1080)}" cy="{r.randint(0,1920)}" r="{r.choice([3,4,6])}" fill="#fff" opacity="{r.choice([.5,.8,1])}"/>' for _ in range(120))
    inner = (f'<rect width="1080" height="1920" fill="#0D1B3E"/>{stars}'
             f'<circle cx="900" cy="1500" r="420" fill="#1E88E5" stroke="{INK}" stroke-width="10"/>'
             '<path d="M560 1350 q120 -60 200 40 q80 100 200 20 q60 -30 120 30 V1700 q-200 40 -380 -20z" fill="#43A047"/>'
             '<circle cx="180" cy="300" r="70" fill="#FFF59D" opacity=".9"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


# ---------------- objetos ----------------
def bed(cid, w=1000):
    inner = (f'<rect x="20" y="-200" width="80" height="430" rx="18" fill="#8D5A2B" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="930" y="-40" width="60" height="270" rx="16" fill="#8D5A2B" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="90" y="130" width="850" height="80" fill="#A1683A" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="90" y="30" width="850" height="105" rx="20" fill="#FFFFFF" stroke="{INK}" stroke-width="10"/>'
             '<path d="M110 110 H920" stroke="#90CAF9" stroke-width="10"/>'
             f'<rect x="110" y="200" width="30" height="60" fill="#6D4C41" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="890" y="200" width="30" height="60" fill="#6D4C41" stroke="{INK}" stroke-width="8"/>')
    return A.svg(inner, "0 -220 1000 500", w, int(w * 500 / 1000))


def blanket(w=520):
    inner = (f'<path d="M10 40 q0 -30 30 -30 h440 q30 0 30 30 v120 h-500z" fill="#E57373" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             '<path d="M30 60 H490 M30 100 H490" stroke="#C62828" stroke-width="8" opacity=".6"/>')
    return A.svg(inner, "0 0 520 170", w, int(w * 170 / 520))


def bed_set(sid, exprs=("worried",), cy=880, z=3, blank=True):
    """cama + personaje tumbado encima (cabeza a la izquierda). Todo dentro de #{sid}-bed (para inclinarlo)."""
    h = f'<div id="{sid}-bed" class="full" style="z-index:{z};transform-origin:540px 990px">'
    h += L(f"{sid}-bd", bed(sid, 1000), 40, cy - 125, 1)
    h += lying(f"{sid}-ly", you(f"{sid}y", exprs, "down", w=520), 520, 560, cy + 40, 2)
    if blank:
        h += L(f"{sid}-bk", blanket(500), 470, cy + 10, 3)
    h += '</div>'
    return h


def calendar(cid, num="60", w=360, label="DÍAS"):
    inner = (f'<rect x="10" y="30" width="340" height="320" rx="24" fill="#fff" stroke="{INK}" stroke-width="12"/>'
             f'<path d="M10 54 q0 -24 24 -24 h292 q24 0 24 24 v56 h-340z" fill="#E53935" stroke="{INK}" stroke-width="12"/>'
             f'<rect x="80" y="6" width="22" height="60" rx="10" fill="#90A4AE" stroke="{INK}" stroke-width="7"/>'
             f'<rect x="258" y="6" width="22" height="60" rx="10" fill="#90A4AE" stroke="{INK}" stroke-width="7"/>'
             f'<text x="180" y="96" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="44" fill="#fff">{label}</text>'
             f'<text id="{cid}-num" x="180" y="300" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="170" fill="{INK}">{num}</text>')
    return A.svg(inner, "0 0 360 360", w, w)


def flag_de(w=300):
    inner = (f'<path d="M20 10 V300" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
             '<rect x="26" y="20" width="250" height="56" fill="#212121"/><rect x="26" y="76" width="250" height="56" fill="#E53935"/>'
             '<rect x="26" y="132" width="250" height="56" fill="#FFCA28"/>'
             f'<rect x="26" y="20" width="250" height="168" fill="none" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 290 310", w, int(w * 310 / 290))


def rocket(w=220):
    inner = (f'<path d="M100 10 q60 60 60 170 h-120 q0 -110 60 -170z" fill="#ECEFF1" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<circle cx="100" cy="100" r="26" fill="#4FC3F7" stroke="{INK}" stroke-width="8"/>'
             f'<path d="M40 150 l-30 50 h30z M160 150 l30 50 h-30z" fill="#E53935" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             '<path d="M70 185 q30 70 60 0z" fill="#FFA726"/>')
    return A.svg(inner, "0 0 200 260", w, int(w * 260 / 200))


def drop(w=70, fill="#4FC3F7"):
    return A.drop(w, fill)


def plate(w=260):
    inner = (f'<ellipse cx="130" cy="70" rx="120" ry="50" fill="#fff" stroke="{INK}" stroke-width="10"/>'
             '<ellipse cx="130" cy="64" rx="70" ry="26" fill="#FFB74D"/><circle cx="105" cy="58" r="12" fill="#66BB6A"/><circle cx="150" cy="66" r="10" fill="#E53935"/>')
    return A.svg(inner, "0 0 260 130", w, int(w * 130 / 260))


def shower(w=300):
    inner = (f'<path d="M20 20 h160 v60" fill="none" stroke="#90A4AE" stroke-width="20" stroke-linecap="round"/>'
             f'<path d="M110 80 h140 l-20 40 h-100z" fill="#B0BEC5" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 280 130", w, int(w * 130 / 280))


def leg(cid, w=420):
    """pierna de perfil con el gemelo (#{cid}-calf se encoge)"""
    inner = (f'<path d="M150 10 h120 v260 q0 20 -10 40 l-20 380 h-70 l-10 -380 q-14 -30 -10 -60z" fill="#FFF4E6" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
             f'<g id="{cid}-calf" style="transform-origin:250px 420px"><path d="M250 300 q110 60 70 200 q-20 60 -70 100z" fill="#FFAB91" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/></g>'
             f'<path d="M170 690 h80 q90 0 110 50 h-200z" fill="#fff" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 420 760", w, int(w * 760 / 420))


def hip_bone(cid, w=560):
    inner = (f'<path d="M80 60 q-80 120 40 240 q60 50 120 40 q30 -10 40 30 q10 -40 40 -30 q60 10 120 -40 q120 -120 40 -240 q-60 60 -140 60 q-20 0 -60 0 q-80 0 -140 -60z" '
             f'fill="#FFF8E1" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
             f'<circle cx="190" cy="230" r="40" fill="#FFE0B2" stroke="{INK}" stroke-width="9"/><circle cx="370" cy="230" r="40" fill="#FFE0B2" stroke="{INK}" stroke-width="9"/>'
             f'<g id="{cid}-holes" opacity="0">' + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#D7CCC8"/>' for x, y, r in [(130, 130, 14), (420, 140, 16), (280, 120, 10), (110, 220, 10), (450, 220, 12), (300, 300, 9)]) + '</g>')
    return A.svg(inner, "0 0 560 360", w, int(w * 360 / 560))


def phone(w=200):
    inner = (f'<rect x="10" y="10" width="160" height="300" rx="26" fill="#263238" stroke="{INK}" stroke-width="10"/>'
             '<rect x="26" y="40" width="128" height="230" rx="10" fill="#4FC3F7"/>'
             '<path d="M50 120 a50 50 0 0 1 80 0 M64 140 a28 28 0 0 1 52 0" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"/><circle cx="90" cy="160" r="9" fill="#fff"/>')
    return A.svg(inner, "0 0 180 320", w, int(w * 320 / 180))


def no_entry(w=300):
    inner = (f'<circle cx="150" cy="150" r="130" fill="#E53935" stroke="{INK}" stroke-width="12"/>'
             f'<rect x="60" y="125" width="180" height="50" rx="10" fill="#fff" stroke="{INK}" stroke-width="6"/>')
    return A.svg(inner, "0 0 300 300", w, w)


def walker(w=420):
    inner = (f'<path d="M40 280 V40 h320 V280 M40 140 h320" fill="none" stroke="#90A4AE" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="M40 280 V40 h320 V280" fill="none" stroke="{INK}" stroke-width="4" opacity=".5"/>'
             + "".join(f'<circle cx="{x}" cy="290" r="20" fill="#455A64" stroke="{INK}" stroke-width="7"/>' for x in (40, 360)))
    return A.svg(inner, "0 0 400 320", w, int(w * 320 / 400))


def zzz(sid, x, y, t0, D, z=8):
    h, js = "", ""
    for i in range(3):
        h += f'<div id="{sid}-z{i}" class="l" style="left:{x+i*50}px;top:{y-i*60}px;z-index:{z};font:900 {70+i*20}px Nunito;color:#fff;-webkit-text-stroke:8px {INK};paint-order:stroke fill;opacity:0">Z</div>'
        js += f'tl.fromTo("#{sid}-z{i}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.3}},{t0+i*.2:.2f});'
    return h, js


# ---------------- escenas ----------------
def s_hook(sid, D, split=.5, loop=False):
    t = D * split
    h = L(f"{sid}-bg", bg_room(sid), 0, 0, 0) + FLASH.format(sid)
    if loop:
        h += bed_set(sid, ("happy", "think"), 860)
        h += L(f"{sid}-cal", calendar(sid, "60", 300), 70, 300, 6)
        h += big(f"{sid}-q", "¿AGUANTARÍAS?", 380, 100, "y")
        js = cam(sid, D, 1.12, 1.0)
        js += pop(f"#{sid}-cal", .05) + f'tl.set("#{sid}-q",{{opacity:0}},0);'
        js += swap(f"{sid}y", 0, 1, t * .5) + f'tl.to("#{sid}-cal",{{opacity:0,duration:.15}},{t:.2f});' + pop(f"#{sid}-q", t)
        zh, zj = zzz(sid, 220, 640, .3, D)
        return h + zh, js + zj
    h += f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-yo", you(f"{sid}y", ("surprised", "worried"), "down", w=500), 290, 640, 3)
    h += L(f"{sid}-cal", calendar(sid, "2", 320, "MESES"), 380, 290, 6)
    h += '</div><div id="{0}-B" class="full" style="opacity:0">'.format(sid)
    h += bed_set(sid, ("worried",), 860)
    h += big(f"{sid}-q", "¿SIN SALIR<br>DE LA CAMA?", 330, 125, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.12, 0, -40)
    js += f'tl.fromTo("#{sid}-yo",{{y:300}},{{y:0,duration:.35,ease:"back.out(1.6)"}},0);' + pop(f"#{sid}-cal", .1)
    js += swap(f"{sid}y", 0, 1, t * .6)
    js += flash(sid, t) + cut(sid, "A", "B", t) + f'tl.set("#{sid}-q",{{opacity:0}},0);' + pop(f"#{sid}-q", t + .05)
    js += f'tl.fromTo("#{sid}-bed",{{y:-60}},{{y:0,duration:.3,ease:"bounce.out"}},{t:.2f});'
    return h, js


def s_real(sid, D, split=.4):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("surprised",), "up", w=560), 260, 640, 3)
    h += big(f"{sid}-t", "¡NO ES<br>BROMA!", 320, 150, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_lab(sid), 0, 0, 0)
    h += L(f"{sid}-sc", scientist(f"{sid}s", ("smug", "happy"), "point", w=520), 120, 640, 3)
    h += L(f"{sid}-fg", flag_de(260), 700, 620, 2)
    h += L(f"{sid}-rk", rocket(180), 760, 920, 4)
    h += big(f"{sid}-l", "AGENCIA ESPACIAL<br>ALEMANA", 330, 82, "")
    h += '</div>'
    js = f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:40,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.fromTo("#{sid}-yo",{{scale:.6}},{{scale:1,duration:.3,ease:"back.out(2)"}},0);' + f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", .05)
    js += cut(sid, "A", "B", t) + f'tl.fromTo("#{sid}-B",{{scale:1.1}},{{scale:1,duration:{D-t:.2f},ease:"sine.out"}},{t:.2f});'
    js += f'tl.set("#{sid}-l",{{opacity:0}},0);' + pop(f"#{sid}-l", t + .05) + pop(f"#{sid}-fg", t + .2) + swap(f"{sid}s", 0, 1, t + .5)
    js += f'tl.fromTo("#{sid}-rk",{{y:0}},{{y:-60,duration:.5,yoyo:true,repeat:5,ease:"sine.inOut"}},{t:.2f});'
    return h, js


def s_tilt(sid, D, split=.4):
    t = D * split
    h = L(f"{sid}-bg", bg_lab(sid), 0, 0, 0)
    h += bed_set(sid, ("worried", "surprised"), 860)
    h += big(f"{sid}-t", "60 DÍAS", 330, 170, "y")
    h += big(f"{sid}-h", "CABEZA ABAJO", 330, 110, "")
    h += L(f"{sid}-ar", arrow(180, 90), 110, 560, 8, "opacity:0")
    js = cam(sid, D, 1.0, 1.1, 0, -20)
    js += f'tl.set(["#{sid}-t","#{sid}-h"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05)
    js += f'const c{sid}={{v:1}};tl.fromTo(c{sid},{{v:1}},{{v:60,duration:{max(.3,t-.3):.2f},ease:"power1.out",onUpdate:()=>{{document.querySelector("#{sid}-t").textContent=Math.round(c{sid}.v)+" DÍAS"}}}},.05);'
    js += f'tl.to("#{sid}-t",{{opacity:0,duration:.1}},{t:.2f});' + pop(f"#{sid}-h", t + .03)
    js += f'tl.to("#{sid}-bed",{{rotation:-8,duration:.6,ease:"back.out(2)"}},{t:.2f});' + swap(f"{sid}y", 0, 1, t + .2)
    js += pop(f"#{sid}-ar", t + .4) + f'tl.fromTo("#{sid}-ar",{{y:0}},{{y:30,duration:.2,yoyo:true,repeat:5}},{t+.7:.2f});'
    return h, js


def s_fluid(sid, D, split=.65):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_lab(sid), 0, 0, 0)
    h += f'<div id="{sid}-tw" class="full" style="transform:rotate(-8deg);transform-origin:540px 990px">'
    h += bed_set(sid, ("surprised",), 860, blank=False)
    for i in range(5):
        h += L(f"{sid}-d{i}", drop(60), 860, 820 + (i % 2) * 40, 6, "opacity:0")
    h += '</div>'
    h += big(f"{sid}-t", "¡LÍQUIDOS<br>A LA CABEZA!", 330, 115, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_space(sid), 0, 0, 0)
    h += L(f"{sid}-as", astronaut(f"{sid}a", ("happy",), "up", w=500), 290, 620, 3)
    h += big(f"{sid}-s", "COMO EN EL<br>ESPACIO", 330, 130, "y")
    h += '</div>'
    js = cam(sid, D, 1.05, 1.15, 60, 0)
    for i in range(5):
        s = .1 + i * .3
        js += f'tl.fromTo("#{sid}-d{i}",{{opacity:1,x:0}},{{opacity:1,x:-620,duration:.8,ease:"power1.in"}},{s:.2f});tl.set("#{sid}-d{i}",{{opacity:0}},{s+.8:.2f});'
    js += f'tl.set(["#{sid}-t","#{sid}-s"],{{opacity:0}},0);' + pop(f"#{sid}-t", .3)
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-s", t + .05)
    js += f'tl.fromTo("#{sid}-as",{{rotation:-15,y:30}},{{rotation:15,y:-30,duration:{max(.2,D-t):.2f},ease:"sine.inOut"}},{t:.2f});'
    return h, js


def s_rule(sid, D, split=.3):
    t = D * split
    h = L(f"{sid}-bg", bg_room(sid), 0, 0, 0)
    h += bed_set(sid, ("think", "smug"), 860)
    h += L(f"{sid}-sg", A.sign("REGLA N.º 1", 640), 220, 320, 20)
    h += f'<div id="{sid}-ring" class="l" style="left:500px;top:900px;width:180px;height:180px;border-radius:50%;border:14px solid #FFD23F;box-shadow:0 0 0 8px #1d1712;z-index:9;opacity:0"></div>'
    h += big(f"{sid}-t", "¡HOMBRO<br>PEGADO!", 320, 130, "y")
    js = cam(sid, D, 1.0, 1.18, 0, -60, t)
    js += pop(f"#{sid}-sg", .05) + f'tl.to("#{sid}-sg",{{opacity:0,duration:.12}},{t:.2f});tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", t + .1)
    js += pop(f"#{sid}-ring", t) + f'tl.to("#{sid}-ring",{{scale:1.15,duration:.25,yoyo:true,repeat:5}},{t+.4:.2f});'
    js += swap(f"{sid}y", 0, 1, t + .3)
    return h, js


def s_eat(sid, D, a=.33, b=.66):
    ta, tb = D * a, D * b
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_room(sid), 0, 0, 0)
    h += bed_set(sid + "a", ("happy",), 860)
    h += L(f"{sid}-pl", plate(280), 120, 760, 8)
    h += L(f"{sid}-sp", A.spoon(240), 300, 690, 9)
    h += big(f"{sid}-t1", "COMES<br>TUMBADO", 330, 130, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid, "#E1F5FE", "#81D4FA"), 0, 0, 0)
    h += bed_set(sid + "b", ("surprised",), 860, blank=False)
    h += L(f"{sid}-shw", shower(320), 160, 520, 8)
    for i in range(6):
        h += L(f"{sid}-w{i}", drop(46), 250 + i * 30, 600, 7, "opacity:0")
    h += big(f"{sid}-t2", "TE DUCHAS<br>TUMBADO", 300, 120, "y")
    h += f'</div><div id="{sid}-C" class="full" style="opacity:0">' + L(f"{sid}-bg3", A.bg_cream(sid + "c", "#FFEBEE", "#EF9A9A"), 0, 0, 0)
    h += L(f"{sid}-st", you(f"{sid}s", ("worried",), "down", w=440), 320, 640, 3)
    h += f'<div id="{sid}-x" class="l" style="left:240px;top:600px;width:600px;height:600px;z-index:6;opacity:0"><svg viewBox="0 0 100 100" width="600" height="600"><path d="M15 15 L85 85 M85 15 L15 85" stroke="#E53935" stroke-width="12" stroke-linecap="round"/></svg></div>'
    h += big(f"{sid}-t3", "NI UN SEGUNDO<br>DE PIE", 320, 98, "r")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1)
    js += f'tl.set(["#{sid}-t1","#{sid}-t2","#{sid}-t3"],{{opacity:0}},0);' + pop(f"#{sid}-t1", .05) + pop(f"#{sid}-pl", .1)
    js += f'tl.fromTo("#{sid}-sp",{{rotation:0}},{{rotation:-25,duration:.2,yoyo:true,repeat:{max(1,int(ta/.2)-1)}}},.2);'
    js += cut(sid, "A", "B", ta) + pop(f"#{sid}-t2", ta + .03) + pop(f"#{sid}-shw", ta)
    for i in range(6):
        js += f'tl.fromTo("#{sid}-w{i}",{{opacity:1,y:0}},{{opacity:1,y:300,duration:.5,ease:"power1.in",repeat:1}},{ta+.1+i*.07:.2f});tl.set("#{sid}-w{i}",{{opacity:0}},{ta+1.2+i*.07:.2f});'
    js += cut(sid, "B", "C", tb) + pop(f"#{sid}-t3", tb + .03) + pop(f"#{sid}-x", tb + .25) + shake(sid, tb + .25, 3, 14)
    return h, js


def s_muscle(sid, D, split=.25):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("think",), "chin", w=540), 270, 640, 3)
    h += big(f"{sid}-q", "¿Y TU<br>CUERPO?", 330, 140, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid, "#FFF3E0", "#FFAB91"), 0, 0, 0)
    h += L(f"{sid}-lg", leg(sid, 420), 120, 480, 3)
    h += L(f"{sid}-lb", A.sign("GEMELO", 400), 580, 760, 6)
    h += big(f"{sid}-n", "-0 %", 320, 200, "r")
    h += '</div>'
    js = f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:-40,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.fromTo("#{sid}-yo",{{y:300}},{{y:0,duration:.3,ease:"back.out(1.6)"}},0);' + f'tl.set("#{sid}-q",{{opacity:0}},0);' + pop(f"#{sid}-q", .05)
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-lb", t + .1)
    js += f'tl.fromTo("#{sid}-calf",{{scale:1}},{{scale:.62,duration:{max(.5,D-t-1):.2f},ease:"power1.inOut"}},{t+.4:.2f});'
    js += f'tl.set("#{sid}-n",{{opacity:0}},0);' + pop(f"#{sid}-n", t + .3)
    js += f'const c{sid}={{v:0}};tl.fromTo(c{sid},{{v:0}},{{v:25,duration:{max(.5,D-t-1):.2f},ease:"power1.inOut",onUpdate:()=>{{document.querySelector("#{sid}-n").textContent="-"+Math.round(c{sid}.v)+" %"}}}},{t+.4:.2f});'
    js += cam(sid, D - t, 1.0, 1.08, 0, 0, 0, f"#{sid}-B")
    return h, js


def s_bone(sid, D, split=.45):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#EDE7F6", "#B39DDB"), 0, 0, 0)
    h += L(f"{sid}-hb", hip_bone(sid, 640), 220, 440, 3)
    h += L(f"{sid}-sg", A.sign("CADERA", 440), 320, 330, 20)
    h += big(f"{sid}-n", "-2 A 4 %", 870, 150, "r")
    js = cam(sid, D, 1.0, 1.12)
    js += pop(f"#{sid}-hb", 0, .35) + pop(f"#{sid}-sg", .15)
    js += f'tl.set("#{sid}-n",{{opacity:0}},0);' + pop(f"#{sid}-n", t)
    js += f'tl.to("#{sid}-holes",{{opacity:1,duration:{max(.3,D-t-.3):.2f}}},{t:.2f});' + shake(sid, t, 2, 10)
    return h, js


def s_phone(sid, D, split=.6):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_room(sid), 0, 0, 0)
    h += bed_set(sid, ("happy",), 860)
    h += L(f"{sid}-ph", phone(200), 150, 650, 8)
    h += big(f"{sid}-t", "MÓVIL", 300, 140, "")
    h += big(f"{sid}-t2", "+ INTERNET", 450, 120, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_lab(sid), 0, 0, 0)
    h += L(f"{sid}-dr", A.door(sid, 360), 120, 560, 2)
    h += L(f"{sid}-ne", no_entry(300), 150, 700, 5)
    h += L(f"{sid}-vi", you(f"{sid}v", ("worried",), "down", w=380), 600, 660, 3)
    h += big(f"{sid}-t3", "VISITAS: 0", 330, 140, "r")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1)
    js += f'tl.set(["#{sid}-t","#{sid}-t2","#{sid}-t3"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-t2", t * .45) + pop(f"#{sid}-ph", .1)
    js += f'tl.fromTo("#{sid}-ph",{{rotation:-8}},{{rotation:8,duration:.3,yoyo:true,repeat:{max(1,int(t/.3)-1)}}},.2);'
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-t3", t + .03) + pop(f"#{sid}-ne", t + .2) + shake(sid, t + .2, 2, 12)
    return h, js


def s_rehab(sid, D, split=.35):
    t = D * split
    h = L(f"{sid}-bg", bg_lab(sid), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("worried", "happy"), "hold", w=500), 290, 640, 3)
    h += L(f"{sid}-wk", walker(460), 310, 960, 4)
    h += L(f"{sid}-sg", A.sign("REHABILITACIÓN", 820), 130, 320, 20)
    h += big(f"{sid}-t", "2 SEMANAS", 500, 130, "y")
    js = cam(sid, D, 1.1, 1.0)
    js += pop(f"#{sid}-sg", .05) + f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", t)
    js += f'tl.fromTo(["#{sid}-yo","#{sid}-wk"],{{x:-80,rotation:-3}},{{x:80,rotation:3,duration:.45,yoyo:true,repeat:{max(1,int(D/.45)-1)},ease:"sine.inOut"}},0);'
    js += swap(f"{sid}y", 0, 1, t + .3)
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "tilt": s_tilt, "fluid": s_fluid, "rule": s_rule, "eat": s_eat,
            "muscle": s_muscle, "bone": s_bone, "phone": s_phone, "rehab": s_rehab,
            "loop": lambda sid, D, split=.5: s_hook(sid, D, split, loop=True)}

SFX_AT = {"hook": [("whoosh", .05, .18), ("boing", "split", .2)], "real": [("pop", .03, .2), ("whoosh", "split", .15)],
          "tilt": [("ding", .05, .15), ("boing", "split", .18)], "fluid": [("bubble", .1, .15), ("whoosh", "split", .15)],
          "rule": [("ding", .03, .18)], "eat": [("pop", .03, .18), ("bubble", "a", .15), ("buzz", "b", .15)],
          "muscle": [("whoosh", "split", .15)], "bone": [("pop", "split", .2)],
          "phone": [("ding", .05, .15), ("buzz", "split", .15)], "rehab": [("pop", .03, .18)],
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
