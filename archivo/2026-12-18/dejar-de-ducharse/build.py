"""HyperFrames: ¿Y si dejaras de ducharte? Uso: python3 build.py <project_dir> <timing.json>"""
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


# ---------------- dibujos de este vídeo ----------------
def xmark(w=260):
    return A.svg('<path d="M15 15 L85 85 M85 15 L15 85" stroke="#E53935" stroke-width="13" stroke-linecap="round"/>', "0 0 100 100", w, w)


def soap(cid, w=300):
    inner = (f'<rect x="20" y="40" width="260" height="140" rx="50" fill="#F48FB1" stroke="{INK}" stroke-width="10"/>'
             '<path d="M60 80 q40 -20 80 0" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" opacity=".8"/>'
             f'<circle cx="230" cy="30" r="22" fill="#E1F5FE" stroke="{INK}" stroke-width="6"/><circle cx="268" cy="8" r="14" fill="#E1F5FE" stroke="{INK}" stroke-width="5"/>')
    return A.svg(inner, "0 -20 300 210", w, int(w * 210 / 300))


def bg_bath(cid):
    tiles = "".join(f'<rect x="{x}" y="{y}" width="120" height="120" fill="none" stroke="#B3E5FC" stroke-width="6"/>' for x in range(0, 1080, 120) for y in range(0, 1200, 120))
    inner = (f'<rect width="1080" height="1920" fill="#E1F5FE"/>{tiles}<rect y="1200" width="1080" height="720" fill="#90A4AE"/>'
             + "".join(f'<path d="M{x} 1200 V1920" stroke="#78909C" stroke-width="6"/>' for x in range(90, 1080, 180)) +
             f'<path d="M0 1200 H1080" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def stink(cid, w=220, color="#7CB342"):
    inner = "".join(f'<path d="M{x} 300 q-40 -40 0 -80 q40 -40 0 -80 q-40 -40 0 -80" fill="none" stroke="{color}" stroke-width="14" stroke-linecap="round"/>' for x in (50, 110, 170))
    return A.svg(inner, "0 0 220 320", w, int(w * 320 / 220))


def lavender(w=240):
    buds = "".join(f'<ellipse cx="{120+(-18 if k%2 else 18)}" cy="{40+k*28}" rx="20" ry="16" fill="#9575CD" stroke="{INK}" stroke-width="6"/>' for k in range(7))
    inner = f'<path d="M120 60 V420" stroke="#558B2F" stroke-width="14" stroke-linecap="round"/><path d="M120 330 q-60 -20 -70 -80 q50 10 70 60z" fill="#7CB342" stroke="{INK}" stroke-width="6"/>{buds}'
    return A.svg(inner, "0 0 240 440", w, int(w * 440 / 240))


def pine(w=280):
    inner = (f'<rect x="125" y="330" width="40" height="80" fill="#6D4C41" stroke="{INK}" stroke-width="8"/>'
             f'<path d="M145 10 l90 130 h-50 l80 100 h-50 l70 100 h-280 l70 -100 h-50 l80 -100 h-50z" fill="#2E7D32" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 290 420", w, int(w * 420 / 290))


def sink(w=520):
    inner = (f'<path d="M230 20 v60 h-50" fill="none" stroke="#90A4AE" stroke-width="22" stroke-linecap="round"/>'
             f'<path d="M20 140 h480 q0 140 -240 140 q-240 0 -240 -140z" fill="#ECEFF1" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<rect x="210" y="280" width="100" height="160" fill="#CFD8DC" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 520 450", w, int(w * 450 / 520))


def hands(w=360):
    inner = (f'<ellipse cx="120" cy="90" rx="90" ry="60" fill="{A.SKIN}" stroke="{INK}" stroke-width="10" transform="rotate(-20 120 90)"/>'
             f'<ellipse cx="240" cy="90" rx="90" ry="60" fill="{A.SKIN}" stroke="{INK}" stroke-width="10" transform="rotate(20 240 90)"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="#81D4FA" stroke-width="5"/>' for x, y, r in [(90, 40, 20), (180, 30, 26), (270, 44, 18), (140, 150, 16), (230, 150, 20)]))
    return A.svg(inner, "0 -10 360 210", w, int(w * 210 / 360))


def comb(w=300):
    inner = (f'<rect x="10" y="10" width="280" height="50" rx="14" fill="#FF7043" stroke="{INK}" stroke-width="9"/>'
             + "".join(f'<rect x="{x}" y="56" width="14" height="70" rx="5" fill="#FF7043" stroke="{INK}" stroke-width="6"/>' for x in range(24, 280, 30)))
    return A.svg(inner, "0 0 300 140", w, int(w * 140 / 300))


def card(text, color, w=440):
    return (f'<div style="width:{w}px;height:300px;border-radius:36px;background:{color};border:12px solid {INK};'
            f'display:flex;align-items:center;justify-content:center;text-align:center;font:900 68px Nunito;line-height:1.05;color:#fff;'
            f'-webkit-text-stroke:10px {INK};paint-order:stroke fill;box-shadow:0 14px 0 rgba(0,0,0,.3)">{text}</div>')


def drops_fall(sid, x0, y0, n, t0, D, z=5, fill="#4FC3F7", dx=40, fall=320):
    h, js = "", ""
    for i in range(n):
        h += L(f"{sid}-d{i}", drop(46, fill), x0 + i * dx, y0, z, "opacity:0")
        rep = max(0, int((D - t0) / .55) - 1)
        js += f'tl.fromTo("#{sid}-d{i}",{{y:0,opacity:1}},{{y:{fall},opacity:1,duration:.5,ease:"power1.in",repeat:{rep},immediateRender:false}},{t0 + (i % 3) * .17:.2f});'
    return h, js


def doctor(cid, exprs=("smug",), arms="point", w=480):
    return scientist(cid, exprs, arms, w)


# ---------------- escenas ----------------
def s_hook(sid, D, split=.5):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_bath(sid), 0, 0, 0)
    h += L(f"{sid}-sw", shower(380), 640, 620, 2) + L(f"{sid}-ne", no_entry(240), 720, 760, 6, "opacity:0")
    h += L(f"{sid}-yo", you(f"{sid}y", ("surprised", "worried"), "up", w=540), 140, 600, 3)
    h += big(f"{sid}-t", "¿SIN<br>DUCHA?", 280, 140, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-dr", doctor(f"{sid}d", ("smug", "happy"), "point", w=500), 80, 620, 3)
    h += L(f"{sid}-ca", calendar(f"{sid}c", "5", 320, "AÑOS"), 640, 640, 4)
    h += big(f"{sid}-r", "¡5 AÑOS!", 300, 170, "r")
    h += '</div>' + FLASH.format(sid)
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += f'tl.set(["#{sid}-t","#{sid}-r"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-ne", .35)
    js += f'tl.fromTo("#{sid}-yo",{{y:260}},{{y:0,duration:.3,ease:"back.out(1.6)"}},0);' + swap(f"{sid}y", 0, 1, t * .6)
    js += flash(sid, t) + cut(sid, "A", "B", t) + pop(f"#{sid}-r", t + .03) + pop(f"#{sid}-ca", t + .15) + shake(sid, t, 3, 18)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:30,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);' + swap(f"{sid}d", 0, 1, t + (D - t) * .5)
    return h, js


def s_less(sid, D, split=.6, mid=.3):
    t, m = D * split, D * mid
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_bath(sid), 0, 0, 0)
    h += L(f"{sid}-so", soap(f"{sid}s", 560), 260, 560, 3)
    h += L(f"{sid}-sw", shower(560), 260, 440, 2, "opacity:0")
    dh, djs = drops_fall(sid, 520, 640, 3, m, t, fall=300, dx=70)
    h += dh
    h += big(f"{sid}-t", "MENOS JABÓN", 230, 115, "y") + big(f"{sid}-t2", "MENOS AGUA", 230, 115, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid + "b", "#FFEBEE", "#EF9A9A"), 0, 0, 0)
    h += L(f"{sid}-sw2", shower(460), 300, 480, 2) + L(f"{sid}-ne", no_entry(380), 350, 560, 5, "opacity:0")
    h += big(f"{sid}-r", "¡ADIÓS<br>DUCHA!", 260, 140, "r")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.08)
    js += f'tl.set(["#{sid}-t","#{sid}-t2","#{sid}-r"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-so", .05)
    js += f'tl.to("#{sid}-so",{{scale:.4,duration:{max(.2,m-.1):.2f},ease:"power1.in"}},.5);tl.to("#{sid}-so",{{opacity:0,duration:.1}},{m:.2f});'
    js += f'tl.set("#{sid}-t",{{opacity:0}},{m:.2f});' + pop(f"#{sid}-t2", m) + pop(f"#{sid}-sw", m)
    js += djs
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-r", t + .03) + pop(f"#{sid}-ne", t + .2) + shake(sid, t + .2, 2, 14)
    return h, js


def s_smell(sid, D, split=.4):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#F1F8E9", "#C5E1A5"), 0, 0, 0)
    h += L(f"{sid}-st", stink(sid, 240), 720, 520, 4, "opacity:0")
    h += L(f"{sid}-yo", you(f"{sid}y", ("think", "happy"), "chin", w=560), 220, 600, 3)
    h += L(f"{sid}-x", xmark(300), 690, 520, 6, "opacity:0") + L(f"{sid}-ok", A.check(200), 80, 560, 6, "opacity:0")
    h += big(f"{sid}-t", "¿Y EL OLOR?", 270, 125, "y") + big(f"{sid}-r", "¡NO OLÍA<br>MAL!", 250, 135, "y", z=21)
    js = cam(sid, D, 1.0, 1.14, 0, -50)
    js += f'tl.set(["#{sid}-t","#{sid}-r"],{{opacity:0}},0);' + pop(f"#{sid}-t", .03) + pop(f"#{sid}-st", .1)
    js += f'tl.fromTo("#{sid}-st",{{y:0}},{{y:-30,duration:.3,yoyo:true,repeat:{max(1,int(D/.3))}}},.1);'
    js += f'tl.to("#{sid}-t",{{opacity:0,duration:.08}},{t:.2f});' + pop(f"#{sid}-r", t) + pop(f"#{sid}-x", t + .1) + pop(f"#{sid}-ok", t + .25)
    js += swap(f"{sid}y", 0, 1, t)
    return h, js


def s_skin(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF8E1", "#FFE082"), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("worried", "happy"), "down", w=640), 220, 520, 3)
    for i, (x, y) in enumerate([(420, 760), (620, 740), (520, 900), (700, 880)]):
        h += L(f"{sid}-o{i}", drop(60, "#FFD54F"), x, y, 5)
    sp, spjs = sparkles(sid, [(300, 640, 120), (760, 660, 100), (840, 900, 80)], t + .05)
    h += sp + big(f"{sid}-t", "MENOS<br>GRASA", 230, 140, "y") + big(f"{sid}-r", "SIN BRILLO", 280, 125, "", z=21)
    js = cam(sid, D, 1.0, 1.12, 0, -40)
    js += f'tl.set(["#{sid}-t","#{sid}-r"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05)
    for i in range(4):
        js += f'tl.to("#{sid}-o{i}",{{scale:0,opacity:0,duration:.2}},{.3 + i * (t - .4) / 4:.2f});'
    js += f'tl.to("#{sid}-t",{{opacity:0,duration:.08}},{t:.2f});' + pop(f"#{sid}-r", t) + spjs + swap(f"{sid}y", 0, 1, t)
    return h, js


def s_person(sid, D, split=.6):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#EDE7F6", "#B39DDB"), 0, 0, 0)
    h += L(f"{sid}-lv", lavender(250), 150, 520, 3) + L(f"{sid}-x1", xmark(300), 120, 600, 5, "opacity:0")
    h += L(f"{sid}-pn", pine(300), 620, 520, 3) + L(f"{sid}-x2", xmark(300), 620, 600, 5, "opacity:0")
    h += big(f"{sid}-t", "NI LAVANDA", 260, 110, "") + big(f"{sid}-t2", "NI PINO", 390, 110, "")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("smug", "happy"), "hips", w=560), 260, 600, 3)
    h += big(f"{sid}-r", "OLOR A<br>PERSONA", 270, 140, "y")
    h += '</div>' + FLASH.format(sid)
    js = cam(sid, D, 1.0, 1.08)
    js += f'tl.set(["#{sid}-t","#{sid}-t2","#{sid}-r"],{{opacity:0}},0);' + pop(f"#{sid}-t", .03) + pop(f"#{sid}-lv", .03)
    js += pop(f"#{sid}-x1", t * .3) + pop(f"#{sid}-t2", t * .5) + pop(f"#{sid}-pn", t * .45) + pop(f"#{sid}-x2", t * .75)
    js += flash(sid, t) + cut(sid, "A", "B", t) + pop(f"#{sid}-r", t + .03) + swap(f"{sid}y", 0, 1, t + (D - t) * .5)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:30,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    return h, js


def s_germs(sid, D, split=.45):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#E8F5E9", "#A5D6A7"), 0, 0, 0)
    h += f'<div class="l" style="left:140px;top:430px;width:800px;height:600px;border-radius:300px;background:#FFE0B2;border:12px solid {INK};z-index:1"></div>'
    pts = [(220, 520), (470, 480), (700, 540), (300, 760), (580, 740)]
    for i, (x, y) in enumerate(pts):
        h += L(f"{sid}-b{i}", A.bacteria(f"{sid}b{i}", 170), x, y, 3)
    h += L(f"{sid}-so", soap(f"{sid}s", 380), -420, 620, 5)
    h += big(f"{sid}-t", "BACTERIAS<br>BUENAS", 200, 120, "y") + big(f"{sid}-r", "¡FUERA!", 250, 160, "r", z=21)
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += f'tl.set(["#{sid}-t","#{sid}-r"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05)
    for i in range(5):
        js += pop(f"#{sid}-b{i}", .05 + i * .08) + f'tl.fromTo("#{sid}-b{i}",{{rotation:-8}},{{rotation:8,duration:.25,yoyo:true,repeat:{max(1,int(t/.25))}}},.1);'
    js += f'tl.to("#{sid}-so",{{x:1500,duration:{min(.9, D - t):.2f},ease:"power1.inOut"}},{t:.2f});'
    for i, (x, y) in enumerate(pts):
        js += f'tl.to("#{sid}-b{i}",{{x:{1200 - x},y:{-200 + i * 60},rotation:200,opacity:0,duration:.4}},{t + .1 + x / 2000:.2f});'
    js += f'tl.to("#{sid}-t",{{opacity:0,duration:.08}},{t:.2f});' + pop(f"#{sid}-r", t + .05)
    return h, js


def s_hands(sid, D, split=.2):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#FFF3E0", "#FFCC80"), 0, 0, 0)
    h += L(f"{sid}-dr", doctor(f"{sid}d", ("surprised",), "up", w=540), 270, 600, 3)
    h += big(f"{sid}-t", "¡OJO!", 280, 170, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_bath(sid + "b"), 0, 0, 0)
    h += L(f"{sid}-si", sink(560), 260, 620, 2) + L(f"{sid}-ha", hands(380), 350, 660, 4)
    dh, djs = drops_fall(sid, 520, 560, 2, t, D, z=3, fall=140)
    h += dh + L(f"{sid}-ok", A.check(200), 800, 480, 6, "opacity:0")
    h += big(f"{sid}-r", "MANOS:<br>SIEMPRE", 230, 130, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += f'tl.set(["#{sid}-t","#{sid}-r"],{{opacity:0}},0);' + pop(f"#{sid}-t", .03)
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-r", t + .03) + djs + pop(f"#{sid}-ok", t + (D - t) * .7)
    js += f'tl.fromTo("#{sid}-ha",{{x:-20,rotation:-4}},{{x:20,rotation:4,duration:.2,yoyo:true,repeat:{max(1,int((D-t)/.2))}}},{t:.2f});'
    return h, js


def s_hair(sid, D, split=.55):
    t = D * split
    h = L(f"{sid}-bg", bg_bath(sid), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("happy", "smug"), "down", w=560), 260, 600, 3)
    dh, djs = drops_fall(sid, 400, 560, 6, .05, t, z=5, fall=120, dx=45)
    h += dh + L(f"{sid}-cb", comb(280), 760, 520, 6, "opacity:0")
    h += big(f"{sid}-t", "PELO<br>MOJADO", 230, 140, "y") + big(f"{sid}-r", "¡Y LISTO!", 280, 140, "", z=21)
    js = cam(sid, D, 1.0, 1.1, 0, -40)
    js += f'tl.set(["#{sid}-t","#{sid}-r"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + djs
    js += f'tl.set([' + ",".join(f'"#{sid}-d{i}"' for i in range(6)) + f'],{{opacity:0}},{t:.2f});'
    js += f'tl.to("#{sid}-t",{{opacity:0,duration:.08}},{t:.2f});' + pop(f"#{sid}-r", t) + pop(f"#{sid}-cb", t)
    js += f'tl.fromTo("#{sid}-cb",{{x:0}},{{x:-260,duration:.35,yoyo:true,repeat:{max(1,int((D-t)/.35))}}},{t+.2:.2f});' + swap(f"{sid}y", 0, 1, t)
    return h, js


def s_ask(sid, D, split=.35):
    t = D * split
    h = L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-a", card("A) DUCHA<br>CADA DÍA", "#29B6F6", 440), 50, 560, 3, "opacity:0")
    h += L(f"{sid}-b", card("B) 5 AÑOS<br>SIN JABÓN", "#FF7043", 440), 590, 560, 3, "opacity:0")
    h += big(f"{sid}-t", "¿TÚ QUÉ<br>HARÍAS?", 220, 140, "y")
    js = cam(sid, D, 1.0, 1.06)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:40,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.set(["#{sid}-t"],{{opacity:0}},0);' + pop(f"#{sid}-t", .03)
    js += pop(f"#{sid}-a", t) + pop(f"#{sid}-b", t + (D - t) * .45)
    return h, js


def s_loop(sid, D, split=.45):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#E3F2FD", "#90CAF9"), 0, 0, 0)
    h += L(f"{sid}-dr", doctor(f"{sid}d", ("smug",), "hips", w=540), 270, 600, 3)
    h += big(f"{sid}-t", "LO TIENE<br>CLARO", 260, 140, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_bath(sid + "b"), 0, 0, 0)
    h += L(f"{sid}-sw", shower(380), 640, 620, 2) + L(f"{sid}-ne", no_entry(240), 720, 760, 6, "opacity:0")
    h += L(f"{sid}-yo", you(f"{sid}y", ("surprised",), "up", w=540), 140, 600, 3)
    h += big(f"{sid}-q", "¿SIN<br>DUCHA?", 280, 140, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += f'tl.set(["#{sid}-t","#{sid}-q"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05)
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-q", t + .05) + pop(f"#{sid}-ne", t + .3)
    return h, js


BUILDERS = {"hook": s_hook, "less": s_less, "smell": s_smell, "skin": s_skin, "person": s_person, "germs": s_germs,
            "hands": s_hands, "hair": s_hair, "ask": s_ask, "loop": s_loop}

SFX_AT = {"hook": [("whoosh", .03, .15), ("pop", "split", .25)], "less": [("bubble", .05, .12), ("buzz", "split", .15)],
          "smell": [("boing", .05, .15), ("ding", "split", .15)], "skin": [("bubble", .1, .12), ("ding", "split", .15)],
          "person": [("pop", .05, .15), ("whoosh", "split", .15)], "germs": [("boing", .05, .12), ("whoosh", "split", .15)],
          "hands": [("pop", .03, .15), ("bubble", "split", .12)], "hair": [("bubble", .05, .12), ("ding", "split", .15)],
          "ask": [("pop", "split", .18)], "loop": [("whoosh", "split", .15)]}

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
