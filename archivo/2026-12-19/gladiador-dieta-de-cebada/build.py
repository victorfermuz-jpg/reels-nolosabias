"""HyperFrames: "¿Y si fueras gladiador en Roma?". Uso: python3 build.py <project_dir> <timing.json>"""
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
HELMET = (f'<path d="M58 178 q142 -230 284 0 l-10 40 h-264z" fill="#B0BEC5" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
          f'<path d="M58 178 h284" stroke="#78909C" stroke-width="14"/>'
          f'<path d="M58 182 q-20 70 18 120 l38 -10 l-6 -100z M342 182 q20 70 -18 120 l-38 -10 l6 -100z" fill="#90A4AE" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
          f'<path d="M110 60 q90 -150 180 0" fill="none" stroke="#C62828" stroke-width="44" stroke-linecap="round"/>'
          f'<path d="M110 60 q90 -150 180 0" fill="none" stroke="#E53935" stroke-width="22" stroke-linecap="round" stroke-dasharray="6 16"/>')
BELT = (f'<rect x="132" y="430" width="136" height="30" fill="#5D4037" stroke="{INK}" stroke-width="6"/>'
        f'<circle cx="200" cy="445" r="12" fill="#FFD23F" stroke="{INK}" stroke-width="5"/>')
BARLEY = "#E8C26A"


def glad(cid, exprs=("smug",), arms="hips", w=520, shirt="#A1887F", front=""):
    return A.character(cid, hat_kind=HELMET, shirt=shirt, exprs=exprs, arms=arms, extra_front=BELT + front, w=w)


def you(cid, exprs=("surprised",), arms="down", w=440):
    return A.character(cid, hat_kind="cap_blue", shirt="#F2B92B", stripes=True, exprs=exprs, arms=arms, w=w)


def hand(w, arm="point"):
    x, y = A.ARMS[arm][3]
    k = w / 480
    return (x + 40) * k, (y + 60) * k


# ---------------- decorados ----------------
def bg_arena(cid, crowd=False):
    arches = ""
    for row, (y, h) in enumerate([(520, 200), (740, 220)]):
        for x in range(-40, 1100, 150):
            arches += f'<path d="M{x} {y+h} v-{h-60} q55 -70 110 0 v{h-60}z" fill="#6D4C41" stroke="{INK}" stroke-width="6"/>'
    heads = ""
    if crowd:
        import random
        r = random.Random(3)
        for y in (470, 700, 930):
            for x in range(20, 1080, 52):
                heads += f'<circle cx="{x+r.randint(-8,8)}" cy="{y+r.randint(-6,6)}" r="22" fill="{r.choice(["#FFE0B2","#D7A37A","#8D5A3B","#FFCCBC"])}" stroke="{INK}" stroke-width="4"/>'
    inner = (f'<defs><linearGradient id="{cid}-s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FC3F7"/><stop offset="1" stop-color="#B3E5FC"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-s)"/>'
             '<circle cx="860" cy="240" r="90" fill="#FFF59D"/>'
             f'<path d="M0 420 Q540 330 1080 420 V1200 H0z" fill="#D7A86E" stroke="{INK}" stroke-width="10"/>'
             f'{arches}{heads}'
             f'<path d="M0 470 Q540 380 1080 470" fill="none" stroke="#A1764A" stroke-width="18"/>'
             f'<rect y="1170" width="1080" height="40" fill="#8D6E63" stroke="{INK}" stroke-width="8"/>'
             '<rect y="1210" width="1080" height="710" fill="#F2D49B"/>'
             + "".join(f'<ellipse cx="{x}" cy="{y}" rx="40" ry="8" fill="#E0B878"/>' for x, y in [(120, 1300), (420, 1360), (760, 1290), (950, 1420), (280, 1500)]))
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_dig(cid):
    layers = "".join(f'<rect y="{y}" width="1080" height="{h}" fill="{c}"/>' for y, h, c in
                     [(0, 400, "#90CAF9"), (400, 260, "#A1887F"), (660, 320, "#8D6E63"), (980, 940, "#6D4C41")])
    pebbles = "".join(f'<ellipse cx="{x}" cy="{y}" rx="18" ry="11" fill="#5D4037"/>' for x, y in [(80, 720), (300, 860), (620, 760), (900, 880), (180, 1300), (980, 1200), (500, 1400)])
    inner = (f'{layers}{pebbles}<path d="M0 400 H1080" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M300 760 H1060 V1000 H300z" fill="#4E342E" stroke="{INK}" stroke-width="8"/>'
             '')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


# ---------------- objetos ----------------
def bowl(w=300, full=True):
    grains = "".join(f'<ellipse cx="{x}" cy="{y}" rx="13" ry="8" fill="{BARLEY}" stroke="#A67C2E" stroke-width="3" transform="rotate({(x*7)%60-30} {x} {y})"/>'
                     for x in range(60, 260, 26) for y in (70, 92)) if full else ""
    inner = (f'<path d="M40 80 q120 -90 240 0" fill="{BARLEY}" stroke="{INK}" stroke-width="8"/>{grains}'
             f'<path d="M20 90 h280 q-10 120 -140 120 q-130 0 -140 -120z" fill="#B5773C" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             '<path d="M50 130 q110 40 220 0" stroke="#8a5a2b" stroke-width="8" fill="none"/>')
    return A.svg(inner, "0 0 320 230", w, int(w * 230 / 320))


def grain(w=60):
    return A.svg(f'<ellipse cx="30" cy="18" rx="26" ry="15" fill="{BARLEY}" stroke="#7a5a1e" stroke-width="5"/><path d="M10 18 h40" stroke="#B08A3E" stroke-width="3"/>', "0 0 60 36", w, int(w * .6))


def sack(w=360):
    inner = (f'<path d="M80 60 q80 30 160 0 l20 40 q70 80 50 220 q-10 60 -150 60 q-140 0 -150 -60 q-20 -140 50 -220z" fill="#D7B77A" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M90 90 q70 24 140 0" stroke="#8D6E63" stroke-width="12" fill="none"/>'
             '<text x="160" y="270" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="54" fill="#5D4037">CEBADA</text>')
    return A.svg(inner, "0 0 320 390", w, int(w * 390 / 320))


def drumstick(w=320):
    inner = (f'<path d="M180 40 q100 -10 110 90 q10 100 -90 120 q-60 10 -90 -40 z" fill="#A0522D" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M120 200 l-70 70" stroke="#FFF8E1" stroke-width="30" stroke-linecap="round"/>'
             f'<path d="M120 200 l-70 70" stroke="{INK}" stroke-width="44" stroke-linecap="round" opacity=".0"/>'
             f'<circle cx="40" cy="262" r="22" fill="#FFF8E1" stroke="{INK}" stroke-width="7"/><circle cx="62" cy="290" r="22" fill="#FFF8E1" stroke="{INK}" stroke-width="7"/>'
             '<path d="M210 80 q40 0 50 40" stroke="#D2875A" stroke-width="12" fill="none" stroke-linecap="round"/>')
    return A.svg(inner, "0 0 320 320", w, w)


def cross(w=420):
    return A.svg(f'<path d="M40 40 L380 380 M380 40 L40 380" stroke="#fff" stroke-width="70" stroke-linecap="round"/>'
                 f'<path d="M40 40 L380 380 M380 40 L40 380" stroke="#E53935" stroke-width="46" stroke-linecap="round"/>', "0 0 420 420", w, w)


def veggies(w=520):
    inner = ''.join(f'<circle cx="{x}" cy="{y}" r="34" fill="#7CB342" stroke="{INK}" stroke-width="7"/>' for x, y in [(80, 110), (140, 70), (200, 120)])
    inner += ''.join(f'<ellipse cx="{x}" cy="130" rx="30" ry="20" fill="#8D4E2A" stroke="{INK}" stroke-width="7"/>' for x in (300, 360, 420))
    inner += f'<path d="M260 60 q60 -60 120 0 q-60 40 -120 0z" fill="#AED581" stroke="{INK}" stroke-width="7"/>'
    return A.svg(inner, "0 0 520 180", w, int(w * 180 / 520))


def section(cid, w=700):
    """corte de un brazo: hueso, músculo, capa de grasa (id -fat) y piel"""
    inner = (f'<circle id="{cid}-fat" cx="350" cy="350" r="320" fill="#FFE082" stroke="{INK}" stroke-width="12"/>'
             + "".join(f'<circle cx="{350+250*__import__("math").cos(a/57.3):.0f}" cy="{350+250*__import__("math").sin(a/57.3):.0f}" r="22" fill="#FFECB3"/>' for a in range(0, 360, 40)) +
             f'<circle cx="350" cy="350" r="215" fill="#E57373" stroke="{INK}" stroke-width="12"/>'
             '<path d="M200 300 q150 -60 300 0 M190 400 q160 60 320 0" stroke="#C62828" stroke-width="10" fill="none"/>'
             f'<circle cx="350" cy="350" r="80" fill="#FFF8E1" stroke="{INK}" stroke-width="12"/>'
             '<circle cx="350" cy="350" r="34" fill="#FFE0B2"/>')
    return A.svg(inner, "0 0 700 700", w, w)


def sword(w=520):
    inner = (f'<path d="M30 60 L400 60 L460 80 L400 100 L30 100z" fill="#CFD8DC" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
             '<path d="M40 74 H400" stroke="#fff" stroke-width="6" opacity=".8"/>'
             f'<rect x="0" y="20" width="34" height="120" rx="10" fill="#FFD23F" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="-90" y="64" width="96" height="32" rx="12" fill="#6D4C41" stroke="{INK}" stroke-width="8"/>')
    return A.svg(inner, "-100 0 570 160", w, int(w * 160 / 570))


def drop(w=70):
    return A.svg(f'<path d="M35 5 q30 45 30 65 q0 30 -30 30 q-30 0 -30 -30 q0 -20 30 -65z" fill="#E53935" stroke="{INK}" stroke-width="6"/>', "0 0 70 105", w, int(w * 1.5))


def cup(cid, w=300):
    inner = (f'<path d="M30 40 h220 l-26 250 q-4 30 -34 30 h-100 q-30 0 -34 -30z" fill="#BCAAA4" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<ellipse cx="140" cy="44" rx="110" ry="22" fill="#757575" stroke="{INK}" stroke-width="8"/>'
             '<path d="M60 120 h160" stroke="#8D6E63" stroke-width="8"/>'
             f'<path d="M250 90 q60 10 40 90 q-10 40 -50 40" fill="none" stroke="{INK}" stroke-width="14"/>')
    return A.svg(inner, "0 0 310 330", w, int(w * 330 / 310))


def puff(w=160):
    return A.svg(f'<circle cx="50" cy="60" r="40" fill="#9E9E9E"/><circle cx="100" cy="45" r="45" fill="#BDBDBD"/><circle cx="130" cy="80" r="35" fill="#9E9E9E"/>', "0 0 180 130", w, int(w * 130 / 180))


def plant(w=200):
    inner = (f'<path d="M100 200 V60" stroke="#558B2F" stroke-width="12"/>'
             + "".join(f'<path d="M100 {y} q{s*70} -40 {s*90} -10 q{-s*40} 40 {-s*90} 10z" fill="#8BC34A" stroke="{INK}" stroke-width="6"/>' for y, s in [(150, 1), (120, -1), (90, 1), (65, -1)]))
    return A.svg(inner, "0 0 200 210", w, int(w * 210 / 200))


def bone(cid, w=640):
    inner = (f'<g id="{cid}-b"><path d="M110 90 H530" stroke="{INK}" stroke-width="92" stroke-linecap="round"/>'
             '<path d="M110 90 H530" stroke="#FFF8E1" stroke-width="70" stroke-linecap="round"/>'
             + "".join(f'<circle cx="{x}" cy="{y}" r="52" fill="#FFF8E1" stroke="{INK}" stroke-width="11"/>' for x, y in [(80, 50), (80, 130), (560, 50), (560, 130)])
             + '<path d="M80 90 H560" stroke="#FFF8E1" stroke-width="60"/><path d="M180 70 H460" stroke="#fff" stroke-width="10" stroke-linecap="round"/></g>')
    return A.svg(inner, "0 -10 640 200", w, int(w * 200 / 640))


def hammer(w=360):
    inner = (f'<rect x="150" y="100" width="34" height="260" rx="12" fill="#8D5A2B" stroke="{INK}" stroke-width="9"/>'
             f'<rect x="40" y="20" width="260" height="110" rx="20" fill="#78909C" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 340 380", w, int(w * 380 / 340))


def skeleton(w=760):
    bones = (f'<circle cx="110" cy="110" r="70" fill="#FFF8E1" stroke="{INK}" stroke-width="9"/>'
             f'<circle cx="88" cy="100" r="16" fill="{INK}"/><circle cx="132" cy="100" r="16" fill="{INK}"/>'
             f'<path d="M90 150 h40" stroke="{INK}" stroke-width="8"/>'
             f'<path d="M180 110 H560" stroke="#FFF8E1" stroke-width="22" stroke-linecap="round"/>'
             + "".join(f'<path d="M{x} 110 q20 -60 50 -70 M{x} 110 q20 60 50 70" stroke="#FFF8E1" stroke-width="14" fill="none" stroke-linecap="round"/>' for x in range(220, 400, 45)) +
             f'<path d="M560 110 L720 60 M560 110 L720 170 M300 110 L250 40 M300 110 L250 190" stroke="#FFF8E1" stroke-width="18" stroke-linecap="round"/>')
    return A.svg(bones, "0 0 760 240", w, int(w * 240 / 760))


def lens(w=260):
    inner = (f'<circle cx="100" cy="100" r="80" fill="#B3E5FC" fill-opacity=".45" stroke="{INK}" stroke-width="16"/>'
             f'<path d="M160 160 l80 80" stroke="#5D4037" stroke-width="30" stroke-linecap="round"/>')
    return A.svg(inner, "0 0 260 260", w, w)


def slash(w=760):
    return A.svg('<path d="M20 200 Q380 120 740 20" stroke="#fff" stroke-width="26" fill="none" stroke-linecap="round"/>', "0 0 760 220", w, int(w * 220 / 760))


# ---------------- escenas ----------------
def rain(sid, n, t0, D, x0=60, x1=1000, z=5, w=60):
    import random
    r = random.Random(len(sid) * 31 + n)
    h, js = "", ""
    for i in range(n):
        x, dl = r.randint(x0, x1), r.random() * .8
        h += L(f"{sid}-gr{i}", grain(w), x, -80, z, f"transform:rotate({r.randint(0,180)}deg)")
        js += f'tl.fromTo("#{sid}-gr{i}",{{y:0}},{{y:{r.randint(1100,1300)},rotation:{r.randint(200,600)},duration:{1.1+r.random()*.6:.2f},ease:"power1.in",immediateRender:false}},{t0+dl:.2f});'
    return h, js


def s_hook(sid, D, split=.5, loop=False):
    t = D * split
    h = L(f"{sid}-bg", bg_arena(sid), 0, 0, 0) + FLASH.format(sid)
    if loop:
        hx, hy = hand(500, "point")
        h += L(f"{sid}-gl", glad(f"{sid}g", ("smug", "happy"), "point", w=500), -30, 700, 3)
        h += L(f"{sid}-bw", bowl(230), int(-30 + hx - 110), int(700 + hy - 150), 4)
        h += L(f"{sid}-cp", cup(sid, 170), 40, 960, 4)
        h += L(f"{sid}-yo", you(f"{sid}y", ("surprised", "worried"), "down", w=420), 620, 760, 3)
        h += big(f"{sid}-q", "¿AGUANTARÍAS?", 330, 112, "y")
        js = cam(sid, D, 1.12, 1.0)
        js += f'tl.fromTo("#{sid}-gl",{{x:-400}},{{x:0,duration:.4,ease:"power2.out"}},.05);'
        js += f'tl.fromTo("#{sid}-yo",{{x:400}},{{x:0,duration:.4,ease:"power2.out"}},.15);'
        js += pop(f"#{sid}-bw", .4) + pop(f"#{sid}-cp", .55)
        js += f'tl.set("#{sid}-q",{{opacity:0}},0);' + pop(f"#{sid}-q", t) + swap(f"{sid}y", 0, 1, t + .2) + swap(f"{sid}g", 0, 1, t + .3)
        js += bob(f"#{sid}-gl", D, 10, .7)
        return h, js
    h += L(f"{sid}-sg", A.sign("ROMA", 420), 330, 560, 20)
    h += L(f"{sid}-gl", glad(f"{sid}g", ("smug", "surprised"), "hips", w=540), 270, 700, 3)
    h += big(f"{sid}-q", "¿GLADIADOR?", 330, 130, "y")
    h += L(f"{sid}-sk", sack(380), 640, 760, 4, "opacity:0")
    h += big(f"{sid}-c", "¡CEBADA!", 330, 170, "y")
    rh, rjs = rain(sid, 22, t, D)
    h += rh
    js = cam(sid, D, 1.0, 1.1, 0, -40)
    js += f'tl.fromTo("#{sid}-gl",{{y:350}},{{y:0,duration:.35,ease:"back.out(1.6)"}},0);' + pop(f"#{sid}-q", .05) + pop(f"#{sid}-sg", .2)
    js += flash(sid, t) + f'tl.set(["#{sid}-q","#{sid}-sg"],{{opacity:0}},{t:.2f});tl.set("#{sid}-c",{{opacity:0}},0);' + pop(f"#{sid}-c", t + .05)
    js += f'tl.to("#{sid}-gl",{{x:-180,duration:.3,ease:"power2.out"}},{t:.2f});' + swap(f"{sid}g", 0, 1, t)
    js += f'tl.fromTo("#{sid}-sk",{{opacity:0,y:-500}},{{opacity:1,y:0,duration:.35,ease:"bounce.out"}},{t+.1:.2f});' + rjs
    return h, js


def s_nick(sid, D, split=.4):
    t = D * split
    h = L(f"{sid}-bg", bg_arena(sid), 0, 0, 0)
    for i, (x, y, w, sh) in enumerate([(-20, 780, 380, "#8D6E63"), (340, 730, 420, "#A1887F"), (700, 780, 380, "#795548")]):
        hx, hy = hand(w, "hold")
        h += L(f"{sid}-g{i}", glad(f"{sid}g{i}", ("happy", "smug"), "hold", w=w, shirt=sh), x, y, 3)
        h += L(f"{sid}-b{i}", bowl(int(w * .5)), int(x + hx - w * .25), int(y + hy - w * .2), 4)
    h += big(f"{sid}-t", "¡ÑAM!", 330, 170, "")
    h += L(f"{sid}-sg", A.sign("HORDEARII", 640), 220, 300, 20, "opacity:0")
    h += big(f"{sid}-t2", "COMEDORES<br>DE CEBADA", 480, 110, "y")
    js = cam(sid, D, 1.15, 1.0)
    js += pop(f"#{sid}-t", .05) + f'tl.to("#{sid}-t",{{opacity:0,duration:.1}},{t:.2f});'
    js += pop(f"#{sid}-sg", t) + f'tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .2)
    for i in range(3):
        js += f'tl.to("#{sid}-g{i}-head",{{rotation:6,duration:.15,yoyo:true,repeat:{int(D/.3)}}},{i*.1:.2f});'.replace(f"#{sid}-g{i}-head", f"#{sid}g{i}-head")
        js += swap(f"{sid}g{i}", 0, 1, t + i * .1) + bob(f"#{sid}-b{i}", D, 10, .5)
    return h, js


def s_meat(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFEBEE", "#EF9A9A"), 0, 0, 0)
    h += L(f"{sid}-dm", drumstick(420), 330, 420, 3)
    h += L(f"{sid}-x", cross(460), 310, 400, 5, "opacity:0")
    h += big(f"{sid}-t", "¿CARNE?", 250, 160, "")
    h += f'<div id="{sid}-B" class="full" style="opacity:0;z-index:8">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "g", "#F1F8E9", "#AED581"), 0, 0, 0)
    h += L(f"{sid}-gl", glad(f"{sid}g", ("think", "happy"), "hold", w=520), 280, 720, 3)
    h += L(f"{sid}-vg", veggies(560), 260, 560, 4)
    h += big(f"{sid}-t2", "VEGETARIANO", 300, 118, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.12)
    js += pop(f"#{sid}-dm", 0, .3) + pop(f"#{sid}-t", .05)
    js += f'tl.fromTo("#{sid}-x",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:.25,ease:"power3.in"}},{t*.55:.2f});' + shake(sid, t * .55 + .25, 3, 14)
    js += f'tl.set("#{sid}-B",{{opacity:1}},{t:.2f});tl.set(["#{sid}-t","#{sid}-x","#{sid}-dm"],{{opacity:0}},{t:.2f});' + pop(f"#{sid}-vg", t + .05) + f'tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .15)
    js += swap(f"{sid}g", 0, 1, t + .3) + f'tl.fromTo("#{sid}-vg",{{y:0}},{{y:-14,duration:.3,yoyo:true,repeat:{int(D/.3)},immediateRender:false}},{t+.5:.2f});'
    return h, js


def s_fat(sid, D, split=.45):
    t = D * split
    h = f'<div id="{sid}-A" class="full">'
    h += L(f"{sid}-bg", bg_arena(sid), 0, 0, 0)
    h += L(f"{sid}-gl", glad(f"{sid}g", ("smug", "happy"), "hips", w=540), 270, 700, 3)
    h += L(f"{sid}-bw", bowl(260), 60, 980, 4)
    h += big(f"{sid}-t", "¡A ENGORDAR!", 330, 120, "y")
    h += '</div>'
    h += f'<div id="{sid}-B" class="full" style="opacity:0">'
    h += L(f"{sid}-bg2", A.bg_cream(sid + "g", "#FFF8E1", "#FFCC80"), 0, 0, 0)
    h += L(f"{sid}-sc", section(sid, 640), 220, 470, 3)
    h += big(f"{sid}-t2", "GRASA", 290, 140, "y")
    h += big(f"{sid}-t3", "MÚSCULO", 610, 64, "", 4)
    h += '</div>'
    js = f'tl.fromTo("#{sid}g-body",{{scaleX:1,transformOrigin:"200px 420px"}},{{scaleX:1.35,duration:{t*.8:.2f},ease:"power1.inOut"}},0);'
    js += pop(f"#{sid}-t", .05) + swap(f"{sid}g", 0, 1, t * .5) + cam(sid, t, 1.0, 1.1, 0, 60)
    js += f'tl.set("#{sid}-cam",{{scale:1,x:0,y:0}},{t:.2f});' + cut(sid, "A", "B", t)
    js += f'tl.fromTo("#{sid}-fat",{{scale:.67,transformOrigin:"350px 350px"}},{{scale:1,duration:.6,ease:"back.out(1.7)"}},{t+.1:.2f});'
    js += f'tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .25) + f'tl.set("#{sid}-t3",{{opacity:0}},0);' + pop(f"#{sid}-t3", t + .05)
    js += f'tl.fromTo("#{sid}-B",{{scale:1.06}},{{scale:1,duration:{D-t:.2f}}},{t:.2f});'
    return h, js


def s_cut(sid, D, split=.55):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF8E1", "#FFCC80"), 0, 0, 0)
    h += L(f"{sid}-sc", section(sid, 640), 220, 470, 3)
    h += L(f"{sid}-sw", sword(560), 900, 380, 6)
    h += L(f"{sid}-sl", slash(560), 280, 430, 5, "opacity:0")
    for i, (x, y) in enumerate([(330, 560), (420, 520), (520, 500), (610, 470)]):
        h += L(f"{sid}-d{i}", drop(60), x, y, 6, "opacity:0")
    h += L(f"{sid}-ok", A.check(170), 455, 705, 7, "opacity:0")
    h += big(f"{sid}-t", "¡ZAS!", 250, 160, "")
    h += big(f"{sid}-t2", "A SALVO", 250, 150, "y")
    ts = t * .35
    js = cam(sid, D, 1.0, 1.08)
    js += f'tl.fromTo("#{sid}-sw",{{x:0,y:0,rotation:-20}},{{x:-1100,y:120,rotation:-10,duration:.3,ease:"power2.in"}},{ts:.2f});'
    js += f'tl.fromTo("#{sid}-sl",{{opacity:1,scaleX:0,transformOrigin:"100% 50%"}},{{opacity:1,scaleX:1,duration:.2,immediateRender:false}},{ts+.08:.2f});'
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", ts + .1) + shake(sid, ts + .1, 3, 12)
    for i in range(4):
        js += f'tl.fromTo("#{sid}-d{i}",{{opacity:1,y:0}},{{opacity:1,y:{180+i*40},duration:.7,ease:"power1.in",immediateRender:false}},{ts+.25+i*.08:.2f});'
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t) + pop(f"#{sid}-ok", t + .1)
    js += f'tl.fromTo("#{sid}-ok",{{scale:1}},{{scale:1.12,duration:.25,yoyo:true,repeat:3,immediateRender:false}},{t+.5:.2f});'
    return h, js


def s_show(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", bg_arena(sid, crowd=True), 0, 0, 0)
    h += L(f"{sid}-gl", glad(f"{sid}g", ("happy", "smug"), "up", w=520), 60, 700, 3)
    hx, hy = hand(520, "up")
    h += L(f"{sid}-sw", sword(360), int(60 + hx - 40), int(700 + hy - 80), 4, "transform:rotate(-70deg);transform-origin:10% 50%")
    h += L(f"{sid}-g2", glad(f"{sid}h", ("smug",), "hips", w=480, shirt="#5D4037"), 1200, 740, 3)
    h += big(f"{sid}-t", "MÁS<br>ESPECTÁCULO", 280, 112, "y")
    h += big(f"{sid}-t2", "¡A LUCHAR!", 300, 140, "")
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", .1)
    js += f'tl.fromTo("#{sid}-bg",{{y:0}},{{y:-10,duration:.2,yoyo:true,repeat:{int(D/.2)}}},0);'
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t)
    js += f'tl.to("#{sid}-g2",{{x:-640,duration:.35,ease:"power2.out"}},{t:.2f});' + swap(f"{sid}g", 0, 1, t)
    js += bob(f"#{sid}-gl", D, 14, .6)
    return h, js


def s_ash(sid, D, split=.4):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#ECEFF1", "#B0BEC5"), 0, 0, 0)
    h += L(f"{sid}-gl", glad(f"{sid}g", ("think", "worried"), "chin", w=520), 280, 720, 3)
    h += big(f"{sid}-t", "¿Y PARA<br>BEBER?", 300, 130, "")
    h += L(f"{sid}-pl", plant(220), 40, 500, 4, "opacity:0")
    h += L(f"{sid}-cp", cup(sid, 300), 720, 560, 5, "opacity:0")
    for i, (x, y) in enumerate([(700, 420), (820, 380), (760, 300)]):
        h += L(f"{sid}-pf{i}", puff(170), x, y, 6, "opacity:0")
    h += big(f"{sid}-t2", "¡CENIZA!", 280, 160, "y")
    js = cam(sid, D, 1.0, 1.12, 0, 60)
    js += pop(f"#{sid}-t", .05) + blink(f"#{sid}g-f0", [.4])
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t)
    js += pop(f"#{sid}-cp", t + .05) + swap(f"{sid}g", 0, 1, t + .15) + pop(f"#{sid}-pl", t + .3)
    for i in range(3):
        js += f'tl.fromTo("#{sid}-pf{i}",{{opacity:.9,y:0,scale:.5}},{{opacity:0,y:-160,scale:1.3,duration:1.2,ease:"sine.out",immediateRender:false}},{t+.3+i*.25:.2f});'
    js += f'tl.fromTo("#{sid}-pl",{{rotation:0}},{{rotation:-8,duration:.4,yoyo:true,repeat:5,immediateRender:false}},{t+.6:.2f});'
    return h, js


def s_bones(sid, D, split=.45):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#E3F2FD", "#90CAF9"), 0, 0, 0)
    h += L(f"{sid}-bn", bone(sid, 700), 190, 700, 3)
    h += big(f"{sid}-t", "+ CALCIO", 300, 150, "y")
    h += L(f"{sid}-hm", hammer(320), 380, -500, 6)
    h += big(f"{sid}-t2", "¡NI SE<br>INMUTA!", 280, 130, "")
    sh, sjs = sparkles(sid, [(150, 560, 120), (860, 600, 100), (520, 520, 90), (880, 900, 80)], t + .35)
    h += sh
    js = cam(sid, D, 1.0, 1.1)
    js += pop(f"#{sid}-bn", 0, .3) + f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", .1)
    js += f'tl.to("#{sid}-hm",{{y:1020,duration:.25,ease:"power3.in"}},{t:.2f});tl.to("#{sid}-hm",{{y:-200,x:500,rotation:-60,opacity:0,duration:.4,ease:"power2.out"}},{t+.25:.2f});'
    js += shake(sid, t + .25, 3, 16) + f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});tl.set("#{sid}-t2",{{opacity:0}},0);' + pop(f"#{sid}-t2", t + .3) + sjs
    return h, js


def s_proof(sid, D, split=.4):
    t = D * split
    h = L(f"{sid}-bg", bg_dig(sid), 0, 0, 0)
    h += L(f"{sid}-sk", skeleton(700), 330, 770, 2)
    h += L(f"{sid}-ar", A.character(f"{sid}a", hat_kind="safari", shirt="#4DB6AC", exprs=("think", "surprised"), arms="point", w=380), -10, 360, 3)
    hx, hy = hand(380, "point")
    h += L(f"{sid}-ln", lens(200), int(-10 + hx - 50), int(360 + hy - 50), 4)
    h += L(f"{sid}-sg", A.sign("ÉFESO · TURQUÍA", 760), 160, 190, 20, "opacity:0")
    h += big(f"{sid}-t", "ESQUELETOS", 190, 120, "y")
    js = cam(sid, D, 1.1, 1.0)
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + pop(f"#{sid}-t", .05)
    js += f'tl.fromTo("#{sid}-ln",{{x:0,y:0}},{{x:120,y:40,duration:.5,yoyo:true,repeat:{int(D/.5)},ease:"sine.inOut"}},0);'
    js += f'tl.set("#{sid}-t",{{opacity:0}},{t:.2f});' + pop(f"#{sid}-sg", t) + swap(f"{sid}a", 0, 1, t + .1)
    js += f'tl.fromTo("#{sid}-sg",{{rotation:-3}},{{rotation:3,duration:.4,yoyo:true,repeat:3,immediateRender:false}},{t+.4:.2f});'
    return h, js


BUILDERS = {"hook": s_hook, "nick": s_nick, "meat": s_meat, "fat": s_fat, "cut": s_cut, "show": s_show,
            "ash": s_ash, "bones": s_bones, "proof": s_proof,
            "loop": lambda sid, D, split=.5: s_hook(sid, D, split, loop=True)}

SFX_AT = {"hook": [("whoosh", .05, .18), ("boing", "split", .22)], "nick": [("pop", "split", .2)],
          "meat": [("buzz", .3, .15), ("ding", "split", .2)], "fat": [("boing", .1, .18), ("whoosh", "split", .15)],
          "cut": [("whoosh", .2, .22), ("ding", "split", .2)], "show": [("whoosh", "split", .18)],
          "ash": [("pop", "split", .2), ("bubble", "split", .12)], "bones": [("pop", "split", .25)],
          "proof": [("ding", "split", .2)], "loop": [("ding", "split", .2)]}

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
