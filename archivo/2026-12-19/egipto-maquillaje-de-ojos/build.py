"""HyperFrames: "¿Y si fueras vivir en el antiguo Egipto?". Uso: python3 build.py <project_dir> <timing.json>"""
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
LINER = (f'<path d="M190 214 q-40 16 -80 -2 l-22 -16" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
         f'<path d="M210 214 q40 16 80 -2 l22 -16" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
         f'<path d="M118 184 q34 -14 68 0 M214 184 q34 -14 68 0" fill="none" stroke="{INK}" stroke-width="7"/>')
WIG = (f'<path d="M46 230 q-30 -270 154 -270 q184 0 154 270 l24 170 h-96 l-12 -190 q-70 -70 -140 0 l-12 190 h-96z" fill="#151515" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
       + "".join(f'<path d="M{x} 40 v{h}" stroke="#333" stroke-width="6"/>' for x, h in [(110, 300), (150, 120), (250, 120), (290, 300)])
       + f'<path d="M80 120 q120 -60 240 0" fill="none" stroke="#FFD23F" stroke-width="14"/>')
BIGWIG = (f'<path d="M0 260 q-60 -360 200 -360 q260 0 200 360 l40 230 h-130 l-20 -260 q-90 -80 -180 0 l-20 260 h-130z" fill="#151515" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
          + "".join(f'<path d="M{x} -40 v{h}" stroke="#333" stroke-width="7"/>' for x, h in [(60, 500), (120, 200), (280, 200), (340, 500)])
          + f'<path d="M40 100 q160 -90 320 0" fill="none" stroke="#FFD23F" stroke-width="18"/><circle cx="200" cy="40" r="26" fill="#26A69A" stroke="{INK}" stroke-width="7"/>')
SHINE = '<path d="M130 90 q40 -30 90 -20" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round" opacity=".8"/>'
CAPBLUE = None
COLLAR = (f'<path d="M120 322 q80 60 160 0 l14 30 q-94 70 -188 0z" fill="#26A69A" stroke="{INK}" stroke-width="7"/>'
          f'<path d="M128 336 q72 50 144 0" fill="none" stroke="#FFD23F" stroke-width="9"/>')
SKIRT = f'<path d="M138 470 h124 l26 70 h-176z" fill="#fff" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
SKN = "#D9A066"


def egyptian(cid, exprs=("happy",), arms="down", w=480, look="nemes", shirt="#F5F0E1", liner=True):
    hk = {"nemes": A.hat("nemes"), "wig": WIG, "bigwig": BIGWIG, "bald": SHINE, "hair": WIG}[look]
    if look == "bald":
        hk = SHINE
    return A.character(cid, hat_kind="<g>" + (LINER if liner else "") + hk + "</g>", shirt=shirt, exprs=exprs, arms=arms, w=w,
                       skin=SKN, extra_front=COLLAR + SKIRT)


def you(cid, exprs=("surprised",), arms="down", w=460, liner=False, look="cap"):
    hk = A.hat("cap_blue") if look == "cap" else WIG
    return A.character(cid, hat_kind="<g>" + (LINER if liner else "") + hk + "</g>", shirt="#F2B92B", stripes=True, exprs=exprs, arms=arms, w=w)


def scientist(cid, exprs=("think", "surprised"), arms="point", w=460):
    goggles = (f'<rect x="104" y="166" width="88" height="64" rx="30" fill="#B3E5FC" stroke="{INK}" stroke-width="8" opacity=".7"/>'
               f'<rect x="208" y="166" width="88" height="64" rx="30" fill="#B3E5FC" stroke="{INK}" stroke-width="8" opacity=".7"/>'
               f'<path d="M192 196 h16" stroke="{INK}" stroke-width="8"/>'
               f'<path d="M80 110 q120 -120 240 0 q-30 -40 -120 -46 q-90 6 -120 46z" fill="#9E9E9E" stroke="{INK}" stroke-width="8"/>')
    coat = f'<path d="M130 322 l-20 230 h180 l-20 -230z" fill="#fff" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/><path d="M200 330 v220" stroke="{INK}" stroke-width="5"/>'
    return A.character(cid, hat_kind="<g>" + goggles + "</g>", shirt="#90CAF9", exprs=exprs, arms=arms, w=w, extra_front=coat)


def hand(w, arm="point"):
    x, y = A.ARMS[arm][3]
    k = w / 480
    return (x + 40) * k, (y + 60) * k


# ---------------- decorados ----------------
def pyr(x, base, h, c1="#E8B04B", c2="#C98A2E"):
    return (f'<path d="M{x-base/2} 900 L{x} {900-h} L{x+base/2} 900z" fill="{c1}" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
            f'<path d="M{x} {900-h} L{x+base/2} 900 L{x+base*.12} 900z" fill="{c2}"/>')


def bg_desert(cid):
    inner = (f'<defs><linearGradient id="{cid}-s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF9E5E"/><stop offset="1" stop-color="#FFE0A3"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-s)"/><circle cx="820" cy="300" r="110" fill="#FFF3B0" stroke="#FFD23F" stroke-width="16"/>'
             + pyr(260, 520, 420) + pyr(700, 640, 520) + pyr(980, 360, 280)
             + f'<path d="M0 880 q270 -60 540 0 t540 0 V1920 H0z" fill="#F2C77B" stroke="{INK}" stroke-width="9"/>'
             + "".join(f'<path d="M{x} {y} q40 -18 80 0" fill="none" stroke="#D9A75A" stroke-width="7"/>' for x, y in [(100, 1300), (500, 1400), (820, 1320), (260, 1580), (760, 1620)]))
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_nile(cid):
    reeds = "".join(f'<path d="M{x} 1010 q{(x%3-1)*10} -120 {(x%5-2)*8} -200" stroke="#2E7D32" stroke-width="9" fill="none"/><ellipse cx="{x+(x%5-2)*8}" cy="806" rx="12" ry="28" fill="#8D6E63" stroke="{INK}" stroke-width="5"/>'
                    for x in range(20, 1080, 70))
    inner = (f'<rect width="1080" height="1920" fill="#FFD59A"/>'
             + pyr(820, 420, 300)
             + f'<rect y="760" width="1080" height="300" fill="#29B6F6" stroke="{INK}" stroke-width="9"/>'
             + "".join(f'<path d="M{x} {y} q30 -14 60 0" fill="none" stroke="#B3E5FC" stroke-width="7"/>' for x, y in [(80, 820), (400, 860), (700, 820), (250, 920), (900, 940)])
             + reeds
             + f'<rect y="1040" width="1080" height="880" fill="#F2C77B" stroke="{INK}" stroke-width="9"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_lab(cid):
    shelf = "".join(f'<rect x="{x}" y="{y}" width="60" height="90" rx="12" fill="{c}" stroke="{INK}" stroke-width="6"/>'
                    for x, y, c in [(80, 380, "#81C784"), (170, 380, "#F06292"), (260, 380, "#4FC3F7"), (780, 380, "#FFD54F"), (880, 380, "#BA68C8")])
    inner = (f'<rect width="1080" height="1920" fill="#E3F2FD"/>'
             + "".join(f'<path d="M0 {y} h1080" stroke="#BBDEFB" stroke-width="4"/>' for y in range(100, 1000, 120))
             + f'<rect x="40" y="470" width="320" height="20" fill="#8D6E63" stroke="{INK}" stroke-width="6"/><rect x="740" y="470" width="300" height="20" fill="#8D6E63" stroke="{INK}" stroke-width="6"/>'
             + shelf + f'<rect y="1040" width="1080" height="880" fill="#B0BEC5" stroke="{INK}" stroke-width="9"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


# ---------------- objetos ----------------
def kohlpot(w=260):
    inner = (f'<path d="M70 120 q-40 120 20 200 h120 q60 -80 20 -200z" fill="#4DB6AC" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M80 200 h140" stroke="#FFD23F" stroke-width="12"/><path d="M84 250 h132" stroke="#1E88E5" stroke-width="10"/>'
             f'<rect x="80" y="96" width="140" height="34" rx="10" fill="#26A69A" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="138" y="-30" width="22" height="150" rx="10" fill="#8D6E63" stroke="{INK}" stroke-width="7" transform="rotate(14 150 100)"/>'
             f'<circle cx="166" cy="-26" r="16" fill="{INK}"/>')
    return A.svg(inner, "0 -60 300 400", w, int(w * 400 / 300))


def lead(w=300):
    inner = (f'<path d="M30 140 l40 -90 l120 -30 l90 60 l-10 110 l-110 40 l-110 -20z" fill="#90A4AE" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M70 50 l40 80 l80 -110 M110 130 l-80 10 M110 130 l60 100 l100 -70" fill="none" stroke="#607D8B" stroke-width="6"/>'
             f'<text x="150" y="160" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="80" fill="#fff" stroke="{INK}" stroke-width="6" paint-order="stroke">Pb</text>')
    return A.svg(inner, "0 0 300 260", w, int(w * 260 / 300))


def skull(w=200):
    inner = (f'<path d="M100 10 q90 0 90 90 q0 50 -36 66 v34 h-108 v-34 q-36 -16 -36 -66 q0 -90 90 -90z" fill="#fff" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<circle cx="66" cy="100" r="24" fill="{INK}"/><circle cx="134" cy="100" r="24" fill="{INK}"/><path d="M100 128 l-12 22 h24z" fill="{INK}"/>'
             f'<path d="M76 176 v24 M100 176 v24 M124 176 v24" stroke="{INK}" stroke-width="6"/>')
    return A.svg(inner, "0 0 200 210", w, int(w * 210 / 200))


def eye_big(cid, w=760):
    """ojo gigante: raya negra (-ln) que se dibuja"""
    inner = (f'<path d="M40 200 q340 -260 680 0 q-340 220 -680 0z" fill="#fff" stroke="{INK}" stroke-width="14" stroke-linejoin="round"/>'
             f'<circle cx="380" cy="200" r="100" fill="#6D4C41" stroke="{INK}" stroke-width="10"/><circle cx="380" cy="200" r="48" fill="{INK}"/><circle cx="350" cy="168" r="18" fill="#fff"/>'
             f'<path id="{cid}-ln" d="M30 196 q350 -250 690 6 q60 -30 110 -80" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round" stroke-dasharray="1200" stroke-dashoffset="1200"/>'
             f'<path id="{cid}-ln2" d="M60 220 q320 190 660 -4" fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round" stroke-dasharray="900" stroke-dashoffset="900"/>')
    return A.svg(inner, "0 0 860 420", w, int(w * 420 / 860), 'style="overflow:visible"')


def microscope(w=380):
    inner = (f'<rect x="60" y="440" width="260" height="50" rx="14" fill="#546E7A" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M230 440 q60 -120 0 -260" fill="none" stroke="#546E7A" stroke-width="40" stroke-linecap="round"/>'
             f'<path d="M230 440 q60 -120 0 -260" fill="none" stroke="{INK}" stroke-width="6" stroke-dasharray="4 0" opacity=".3"/>'
             f'<rect x="100" y="60" width="80" height="220" rx="18" fill="#ECEFF1" stroke="{INK}" stroke-width="10" transform="rotate(-20 140 170)"/>'
             f'<rect x="80" y="330" width="200" height="26" rx="8" fill="#90A4AE" stroke="{INK}" stroke-width="8"/>')
    return A.svg(inner, "0 0 380 500", w, int(w * 500 / 380))


def shield(w=360):
    inner = (f'<path d="M180 20 l150 50 q10 200 -150 300 q-160 -100 -150 -300z" fill="#42A5F5" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
             f'<path d="M180 60 l110 36 q4 150 -110 226z" fill="#90CAF9"/>'
             f'<path d="M110 190 l50 50 l90 -100" fill="none" stroke="#fff" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 360 390", w, int(w * 390 / 360))


def fly(w=120):
    inner = (f'<ellipse cx="40" cy="30" rx="30" ry="22" fill="#E3F2FD" stroke="{INK}" stroke-width="5" opacity=".9"/>'
             f'<ellipse cx="80" cy="30" rx="30" ry="22" fill="#E3F2FD" stroke="{INK}" stroke-width="5" opacity=".9"/>'
             f'<ellipse cx="60" cy="62" rx="26" ry="30" fill="#37474F" stroke="{INK}" stroke-width="6"/><circle cx="50" cy="50" r="7" fill="#E53935"/><circle cx="70" cy="50" r="7" fill="#E53935"/>')
    return A.svg(inner, "0 0 120 100", w, int(w * 100 / 120))


def louse(w=220, sad=False):
    legs = "".join(f'<path d="M{60 if s<0 else 160} {y} l{s*50} {d}" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>' for s in (-1, 1) for y, d in [(110, -20), (140, 10), (170, 40)])
    mouth = "M92 112 q18 -14 36 0" if sad else "M92 104 q18 16 36 0"
    inner = (legs + f'<ellipse cx="110" cy="150" rx="70" ry="80" fill="#BCAAA4" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M50 160 h120 M56 190 h108" stroke="#8D6E63" stroke-width="7"/>'
             f'<circle cx="110" cy="70" r="46" fill="#D7CCC8" stroke="{INK}" stroke-width="9"/>'
             f'<circle cx="94" cy="66" r="9" fill="{INK}"/><circle cx="126" cy="66" r="9" fill="{INK}"/><path d="{mouth}" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
             f'<path d="M92 30 l-20 -26 M128 30 l20 -26" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    return A.svg(inner, "0 -10 220 250", w, int(w * 250 / 220))


def razor(w=280):
    inner = (f'<path d="M20 80 L200 30 q40 0 44 30 L40 120z" fill="#CFD8DC" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
             f'<path d="M40 112 L240 56" stroke="#fff" stroke-width="6"/>'
             f'<rect x="-70" y="70" width="110" height="40" rx="14" fill="#FFB300" stroke="{INK}" stroke-width="8" transform="rotate(-15 0 90)"/>')
    return A.svg(inner, "-80 0 340 140", w, int(w * 140 / 340))


def hair_bits(sid, n, t0, z=6):
    import random
    r = random.Random(n * 7)
    h, js = "", ""
    for i in range(n):
        x = r.randint(300, 760)
        h += L(f"{sid}-hb{i}", A.svg(f'<path d="M5 5 q20 30 0 60" stroke="#151515" stroke-width="10" fill="none" stroke-linecap="round"/>', "0 0 30 70", 30, 70), x, 640, z, "opacity:0")
        js += f'tl.fromTo("#{sid}-hb{i}",{{opacity:1,y:0}},{{opacity:1,y:{r.randint(300,420)},rotation:{r.randint(-200,200)},duration:.7,ease:"power1.in",immediateRender:false}},{t0+i*.06:.2f});'
    return h, js


def flies(sid, n, D, z=6):
    h, js = "", ""
    pts = [(120, 520), (820, 560), (300, 420), (700, 380), (900, 760), (80, 760)]
    for i in range(n):
        x, y = pts[i % len(pts)]
        h += L(f"{sid}-fy{i}", fly(110), x, y, z)
        js += f'tl.fromTo("#{sid}-fy{i}",{{x:0,y:0}},{{x:{(-1)**i*60},y:{(-1)**(i+1)*40},duration:.3,yoyo:true,repeat:{int(D/.3)},ease:"sine.inOut"}},0);'
    return h, js


def bact(sid, pts, z=6):
    h = ""
    for i, (x, y, s) in enumerate(pts):
        h += L(f"{sid}-bc{i}", A.bacteria(f"{sid}bc{i}", s), x, y, z)
    return h


# ---------------- escenas ----------------
def s_hook(sid, D, split=.45):
    t = D * split
    h = L(f"{sid}-bg", bg_desert(sid), 0, 0, 0) + FLASH.format(sid)
    h += L(f"{sid}-yo", you(f"{sid}y", ("happy", "surprised"), "point", w=500), 60, 690, 3)
    h += L(f"{sid}-eg", egyptian(f"{sid}e", ("smug",), "hips", w=420), 640, 760, 2)
    h += big(f"{sid}-q", "¿EGIPTO?", 280, 150, "y")
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += L(f"{sid}-bg2", A.bg_spiral(sid + "s"), 0, 0, 0)
    h += L(f"{sid}-ey", eye_big(sid, 900), 90, 560, 3)
    h += L(f"{sid}-pb", lead(260), 760, 330, 5, "opacity:0")
    h += big(f"{sid}-t2", "¡PLOMO!", 250, 170, "r")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += f'tl.fromTo("#{sid}-yo",{{y:350}},{{y:0,duration:.3,ease:"back.out(1.6)"}},0);' + pop(f"#{sid}-q", 0, .3, .6)
    js += f'tl.fromTo("#{sid}-eg",{{x:500}},{{x:0,duration:.35,ease:"power2.out"}},.2);' + swap(f"{sid}y", 0, 1, t * .7)
    js += flash(sid, t) + f'tl.set("#{sid}-q",{{opacity:0}},{t:.2f});tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);'
    js += f'tl.fromTo("#{sid}-bg2",{{rotation:0,scale:1.7}},{{rotation:40,scale:1.7,duration:{D-t:.2f},ease:"none",immediateRender:false}},{t:.2f});'
    js += pop(f"#{sid}-t2", t + .05) + f'tl.to("#{sid}-ln",{{strokeDashoffset:0,duration:.5,ease:"power2.out"}},{t+.1:.2f});tl.to("#{sid}-ln2",{{strokeDashoffset:0,duration:.4}},{t+.4:.2f});'
    js += pop(f"#{sid}-pb", t + .3) + shake(sid, t + .35, 3, 14)
    return h, js


def s_all(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", bg_desert(sid), 0, 0, 0)
    h += L(f"{sid}-m", egyptian(f"{sid}m", ("happy", "smug"), "hips", w=440), 20, 700, 3)
    h += L(f"{sid}-w", egyptian(f"{sid}w", ("happy", "smug"), "hips", w=440, look="wig", shirt="#FFFFFF"), 600, 700, 3)
    h += big(f"{sid}-t", "HOMBRES Y<br>MUJERES", 240, 120, "")
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "c", "#FFF3D1", "#FFB74D"), 0, 0, 0)
    h += L(f"{sid}-ey", eye_big(sid, 860), 110, 520, 3)
    h += L(f"{sid}-kp", kohlpot(220), 820, 700, 5)
    h += big(f"{sid}-t2", "KOHL", 260, 190, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1)
    js += pop(f"#{sid}-t", .05) + f'tl.fromTo("#{sid}-m",{{x:-500}},{{x:0,duration:.3}},0);tl.fromTo("#{sid}-w",{{x:500}},{{x:0,duration:.3}},.1);'
    js += swap(f"{sid}m", 0, 1, t * .6) + swap(f"{sid}w", 0, 1, t * .7)
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .05)
    js += f'tl.to("#{sid}-ln",{{strokeDashoffset:0,duration:.6,ease:"power2.out"}},{t+.15:.2f});tl.to("#{sid}-ln2",{{strokeDashoffset:0,duration:.5}},{t+.6:.2f});'
    js += f'tl.fromTo("#{sid}-kp",{{rotation:-10}},{{rotation:10,duration:.3,yoyo:true,repeat:{int(D/.3)},immediateRender:false}},{t:.2f});'
    return h, js


def s_toxic(sid, D, split=.55):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#ECEFF1", "#90A4AE"), 0, 0, 0) + FLASH.format(sid)
    h += L(f"{sid}-pb", lead(460), 310, 520, 3)
    h += L(f"{sid}-sk", skull(200), 120, 420, 4, "opacity:0")
    h += L(f"{sid}-sk2", skull(160), 820, 760, 4, "opacity:0")
    h += big(f"{sid}-t", "TÓXICO", 250, 170, "r")
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += L(f"{sid}-bg2", bg_lab(sid + "l"), 0, 0, 0)
    h += L(f"{sid}-sc", scientist(f"{sid}s", ("think", "surprised"), "point", w=500), 290, 700, 3)
    h += L(f"{sid}-yr", A.sign("2010", 440), 320, 500, 5)
    h += big(f"{sid}-t2", "¡SORPRESA!", 250, 140, "y")
    h += '</div>'
    sh, sjs = sparkles(sid, [(130, 600, 100), (860, 640, 90)], t + .4, 9)
    h += sh
    js = cam(sid, D, 1.1, 1.0)
    js += pop(f"#{sid}-pb", 0, .3) + pop(f"#{sid}-t", .05) + pop(f"#{sid}-sk", .5) + pop(f"#{sid}-sk2", .7)
    js += f'tl.fromTo("#{sid}-pb",{{rotation:-4}},{{rotation:4,duration:.12,yoyo:true,repeat:{int(t/.12)},immediateRender:false}},.4);'
    js += flash(sid, t) + f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .1)
    js += pop(f"#{sid}-yr", t + .05) + swap(f"{sid}s", 0, 1, t + .35) + sjs
    return h, js


def s_study(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", bg_lab(sid), 0, 0, 0)
    h += L(f"{sid}-sc", scientist(f"{sid}s", ("think", "happy"), "point", w=440), 20, 700, 3)
    h += L(f"{sid}-mc", microscope(300), 700, 520, 3)
    h += big(f"{sid}-t", "DOSIS<br>PEQUEÑA", 220, 130, "y")
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "c", "#E1F5FE", "#81D4FA"), 0, 0, 0)
    h += L(f"{sid}-ey", eye_big(sid, 700), 190, 700, 3)
    h += L(f"{sid}-sh2", shield(300), 390, 440, 5)
    h += bact(sid, [(40, 520, 160), (860, 560, 150), (60, 860, 140)])
    h += big(f"{sid}-t2", "¡DEFENSA!", 230, 140, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.12, 0, -20)
    js += pop(f"#{sid}-t", .05) + pop(f"#{sid}-mc", .1) + swap(f"{sid}s", 0, 1, t * .6)
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .05)
    js += f'tl.set(["#{sid}-ln","#{sid}-ln2"],{{strokeDashoffset:0}},{t:.2f});' + pop(f"#{sid}-sh2", t + .1)
    for i, dx in enumerate([-120, 120, -120]):
        js += f'tl.fromTo("#{sid}-bc{i}",{{x:0}},{{x:{-dx//3},duration:.25,ease:"power2.in",immediateRender:false}},{t+.3+i*.15:.2f});tl.to("#{sid}-bc{i}",{{x:{dx},rotation:{dx*2},duration:.3,ease:"power2.out"}},{t+.55+i*.15:.2f});'
    return h, js


def s_nile(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", bg_nile(sid), 0, 0, 0)
    h += L(f"{sid}-eg", egyptian(f"{sid}e", ("worried", "happy"), "down", w=480, look="bald"), 300, 680, 3)
    fh, fjs = flies(sid, 5, D)
    h += fh
    h += big(f"{sid}-t", "NILO", 230, 170, "y")
    h += L(f"{sid}-sh2", shield(260), 750, 560, 7, "opacity:0")
    h += L(f"{sid}-x", A.svg(f'<path d="M30 30 L170 170 M170 30 L30 170" stroke="#E53935" stroke-width="34" stroke-linecap="round"/>', "0 0 200 200", 180, 180), 110, 560, 8, "opacity:0")
    h += big(f"{sid}-t2", "¡SALVADO!", 230, 150, "y")
    sh, sjs = sparkles(sid, [(200, 640, 90), (860, 900, 80)], t + .3, 8)
    h += sh
    js = cam(sid, D, 1.12, 1.0)
    js += pop(f"#{sid}-t", .05) + fjs + f'tl.set("#{sid}-t2",{{opacity:0}},0);'
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});' + pop(f"#{sid}-t2", t) + swap(f"{sid}e", 0, 1, t + .1)
    js += pop(f"#{sid}-sh2", t + .1) + pop(f"#{sid}-x", t + .25) + sjs
    js += f'tl.to(["#{sid}-fy0","#{sid}-fy2","#{sid}-fy4"],{{opacity:0,duration:.2}},{t+.3:.2f});'
    return h, js


def s_bald(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF3D1", "#FFD98A"), 0, 0, 0) + FLASH.format(sid)
    h += f'<div id="{sid}-A" class="full" style="z-index:3">'
    h += L(f"{sid}-eg", egyptian(f"{sid}e", ("worried",), "down", w=520, look="hair"), 280, 680, 3)
    h += '</div>'
    h += L(f"{sid}-eg2", egyptian(f"{sid}f", ("smug", "happy"), "hips", w=520, look="bald"), 280, 680, 3, "opacity:0")
    h += L(f"{sid}-rz", razor(300), 800, 560, 6)
    hb, hjs = hair_bits(sid, 8, t - .15)
    h += hb
    h += big(f"{sid}-t", "¿Y EL PELO?", 250, 130, "")
    h += big(f"{sid}-t2", "¡AL CERO!", 250, 160, "y")
    sh, sjs = sparkles(sid, [(330, 600, 90), (700, 620, 70)], t + .2, 8)
    h += sh
    js = cam(sid, D, 1.0, 1.1, 0, 40)
    js += pop(f"#{sid}-t", .05) + f'tl.fromTo("#{sid}-rz",{{x:0,y:0}},{{x:-520,y:60,duration:.35,ease:"power1.inOut",yoyo:true,repeat:1}},{max(.1,t-.5):.2f});' + hjs
    js += flash(sid, t) + f'tl.set(["#{sid}-A","#{sid}-t"],{{opacity:0}},{t:.2f});tl.set("#{sid}-eg2",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .05)
    js += swap(f"{sid}f", 0, 1, t + .4) + sjs
    return h, js


def s_lice(sid, D, split=.65):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#F1F8E9", "#C5E1A5"), 0, 0, 0)
    for i, (x, y, s) in enumerate([(60, 520, 240), (420, 430, 260), (780, 540, 230)]):
        h += L(f"{sid}-lo{i}", louse(s, sad=True), x, y, 4)
    h += big(f"{sid}-t", "PIOJOS", 250, 170, "")
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += L(f"{sid}-bg2", bg_desert(sid + "d"), 0, 0, 0)
    h += L(f"{sid}-eg", egyptian(f"{sid}e", ("happy", "smug"), "hips", w=520, look="bald"), 280, 680, 3)
    h += L(f"{sid}-ok", A.check(180), 800, 520, 5)
    h += big(f"{sid}-t2", "¡RESUELTO!", 250, 140, "y")
    h += '</div>'
    js = cam(sid, D, 1.1, 1.0)
    js += pop(f"#{sid}-t", .05)
    for i in range(3):
        js += pop(f"#{sid}-lo{i}", .05 + i * .1)
        js += f'tl.to("#{sid}-lo{i}",{{x:{(-1)**i*700},y:-80,duration:.5,ease:"power2.in"}},{t*.55+i*.12:.2f});'
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .05) + pop(f"#{sid}-ok", t + .2)
    js += swap(f"{sid}e", 0, 1, t + .3)
    return h, js


def s_wig(sid, D, split=.45):
    t = D * split
    h = L(f"{sid}-bg", bg_desert(sid), 0, 0, 0) + FLASH.format(sid)
    h += f'<div id="{sid}-A" class="full" style="z-index:3">'
    h += L(f"{sid}-eg", egyptian(f"{sid}e", ("surprised",), "down", w=520, look="bald"), 280, 680, 3)
    h += L(f"{sid}-eg2", egyptian(f"{sid}g", ("happy",), "hips", w=520, look="wig"), 280, 680, 4, "opacity:0")
    h += big(f"{sid}-t", "PELUCA", 250, 170, "y")
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += L(f"{sid}-bg2", A.bg_spiral(sid + "s"), 0, 0, 0)
    h += L(f"{sid}-p1", egyptian(f"{sid}p", ("smug",), "down", w=300, look="wig"), 30, 820, 3)
    h += L(f"{sid}-p2", egyptian(f"{sid}q", ("smug", "happy"), "hips", w=560, look="bigwig", shirt="#FFF8E1"), 400, 640, 4)
    h += big(f"{sid}-t2", "+ GRANDE<br>= + IMPORTANTE", 230, 100, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1)
    js += pop(f"#{sid}-t", .05) + f'tl.set("#{sid}-eg",{{opacity:0}},{t*.5:.2f});tl.fromTo("#{sid}-eg2",{{opacity:1,y:-60}},{{opacity:1,y:0,duration:.25,ease:"bounce.out",immediateRender:false}},{t*.5:.2f});'
    js += flash(sid, t) + f'tl.set("#{sid}-A",{{opacity:0}},{t:.2f});tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .05)
    js += f'tl.fromTo("#{sid}-bg2",{{rotation:0,scale:1.7}},{{rotation:50,scale:1.7,duration:{D-t:.2f},ease:"none",immediateRender:false}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-p2",{{scale:.6,transformOrigin:"50% 100%"}},{{scale:1,duration:.6,ease:"back.out(2)",immediateRender:false}},{t+.15:.2f});' + swap(f"{sid}q", 0, 1, t + .7)
    return h, js


def s_loop(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF3D1", "#FFB74D"), 0, 0, 0) + FLASH.format(sid)
    items = [(razor(320), 30, 560), (A.svg(WIG, "0 -60 400 520", 320, 416), 380, 420), (kohlpot(240), 790, 470)]
    for i, (svg_, x, y) in enumerate(items):
        h += L(f"{sid}-i{i}", svg_, x, y, 4, "opacity:0")
        h += L(f"{sid}-c{i}", A.check(130), x + 150, y + 250, 5, "opacity:0")
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += L(f"{sid}-bg2", bg_desert(sid + "d"), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("surprised", "happy"), "hips", w=500, liner=True, look="wig"), 60, 690, 3)
    h += L(f"{sid}-eg", egyptian(f"{sid}e", ("smug",), "hips", w=420), 640, 760, 2)
    h += big(f"{sid}-t2", "¿EGIPTO?", 280, 150, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.08)
    step = t / 3
    for i in range(3):
        js += pop(f"#{sid}-i{i}", i * step, .3) + pop(f"#{sid}-c{i}", i * step + .25, .25)
    js += flash(sid, t) + f'tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", D - 1.2)
    js += f'tl.fromTo("#{sid}-yo",{{y:300}},{{y:0,duration:.3,ease:"back.out(1.6)"}},{t:.2f});' + swap(f"{sid}y", 0, 1, t + .6)
    return h, js


BUILDERS = {"hook": s_hook, "all": s_all, "toxic": s_toxic, "study": s_study, "nile": s_nile,
            "bald": s_bald, "lice": s_lice, "wig": s_wig, "loop": s_loop}

SFX_AT = {"hook": [("whoosh", .05, .18), ("boing", "split", .2)], "all": [("whoosh", .02, .15), ("ding", "split", .2)],
          "toxic": [("buzz", .1, .12), ("ding", "split", .2)], "study": [("bubble", .1, .12), ("pop", "split", .2)],
          "nile": [("buzz", .05, .1), ("ding", "split", .2)], "bald": [("whoosh", "split", .2)],
          "lice": [("whoosh", .4, .15), ("ding", "split", .2)], "wig": [("boing", .25, .18), ("ding", "split", .2)],
          "loop": [("pop", .05, .18), ("whoosh", "split", .18)]}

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
