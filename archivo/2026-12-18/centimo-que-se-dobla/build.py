"""HyperFrames: ¿Y si tu paga empezara en 1 céntimo y se doblara cada día? Uso: python3 build.py <project_dir> <timing.json>"""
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


def calendar(cid, num="60", w=360, label="DÍAS"):
    inner = (f'<rect x="10" y="30" width="340" height="320" rx="24" fill="#fff" stroke="{INK}" stroke-width="12"/>'
             f'<path d="M10 54 q0 -24 24 -24 h292 q24 0 24 24 v56 h-340z" fill="#E53935" stroke="{INK}" stroke-width="12"/>'
             f'<rect x="80" y="6" width="22" height="60" rx="10" fill="#90A4AE" stroke="{INK}" stroke-width="7"/>'
             f'<rect x="258" y="6" width="22" height="60" rx="10" fill="#90A4AE" stroke="{INK}" stroke-width="7"/>'
             f'<text x="180" y="96" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="44" fill="#fff">{label}</text>'
             f'<text id="{cid}-num" x="180" y="300" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="170" fill="{INK}">{num}</text>')
    return A.svg(inner, "0 0 360 360", w, w)


# ---------------- personajes ----------------
def you(cid, exprs=("surprised",), arms="down", w=480, extra_front=""):
    return A.character(cid, hat_kind="cap_blue", shirt="#F2B92B", stripes=True, exprs=exprs, arms=arms, extra_front=extra_front, w=w)


BOSS_HAIR = (f'<path d="M70 160 C60 40 340 40 330 160 C300 120 100 120 70 160z" fill="#5D4037" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
TIE = f'<path d="M190 330 h20 l14 110 l-24 30 l-24 -30z" fill="#C62828" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'


def boss(cid, exprs=("smug",), arms="point", w=440):
    return A.character(cid, hat_kind=BOSS_HAIR, shirt="#37474F", exprs=exprs, arms=arms, extra_front=TIE, w=w)


# ---------------- dibujos ----------------
def coin(w=200, label="1", unit="c", gold=False):
    f1, f2 = ("#FFD54F", "#FFB300") if gold else ("#E0A070", "#B9733F")
    inner = (f'<circle cx="100" cy="100" r="90" fill="{f2}" stroke="{INK}" stroke-width="10"/>'
             f'<circle cx="100" cy="100" r="68" fill="{f1}" stroke="{INK}" stroke-width="6" opacity=".95"/>'
             f'<text x="100" y="{124 if unit else 128}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="{74 if len(label) < 3 else 54}" fill="{INK}">{label}</text>'
             + (f'<text x="148" y="70" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="34" fill="{INK}">{unit}</text>' if unit else ""))
    return A.svg(inner, "0 0 200 200", w, w)


def bill(w=300, label="50"):
    inner = (f'<rect x="8" y="8" width="284" height="144" rx="14" fill="#81C784" stroke="{INK}" stroke-width="9"/>'
             '<rect x="26" y="26" width="248" height="108" rx="8" fill="none" stroke="#2E7D32" stroke-width="5"/>'
             f'<circle cx="150" cy="80" r="40" fill="#A5D6A7" stroke="#2E7D32" stroke-width="5"/>'
             f'<text x="150" y="98" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="48" fill="#1B5E20">€</text>'
             f'<text x="58" y="66" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="30" fill="#1B5E20">{label}</text>'
             f'<text x="242" y="130" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="30" fill="#1B5E20">{label}</text>')
    return A.svg(inner, "0 0 300 160", w, int(w * 160 / 300))


def stack(n=5, w=360):
    """fajos de billetes apilados"""
    h = 70 + n * 34
    inner = ""
    for k in range(n):
        y = h - 70 - k * 34
        inner += (f'<rect x="10" y="{y}" width="340" height="60" rx="10" fill="#81C784" stroke="{INK}" stroke-width="8"/>'
                  f'<rect x="150" y="{y}" width="60" height="60" fill="#FFF59D" stroke="{INK}" stroke-width="6"/>')
    return A.svg(inner, f"0 0 360 {h}", w, int(w * h / 360))


def pile(w=900):
    """montaña de billetes"""
    inner = f'<path d="M20 520 Q450 -60 880 520z" fill="#66BB6A" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
    import random
    r = random.Random(7)
    for _ in range(34):
        x, y = r.randint(140, 760), r.randint(140, 480)
        if abs(x - 450) > (y - 40) * .85:
            continue
        inner += (f'<g transform="translate({x} {y}) rotate({r.randint(-35, 35)})">'
                  f'<rect x="-60" y="-28" width="120" height="56" rx="8" fill="#A5D6A7" stroke="{INK}" stroke-width="6"/>'
                  f'<text x="0" y="14" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="36" fill="#1B5E20">€</text></g>')
    return A.svg(inner, "0 0 900 540", w, int(w * 540 / 900))


def sandwich(w=320):
    inner = (f'<path d="M20 90 q140 -90 280 0 z" fill="#E6A15A" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
             '<path d="M20 98 q30 24 60 0 q30 24 60 0 q30 24 60 0 q30 24 60 0 q30 24 40 0" fill="#7CB342" stroke="#33691E" stroke-width="6"/>'
             f'<rect x="24" y="108" width="272" height="26" rx="10" fill="#E57373" stroke="{INK}" stroke-width="7"/>'
             f'<path d="M20 140 h280 q0 40 -40 40 h-200 q-40 0 -40 -40z" fill="#E6A15A" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 320 190", w, int(w * 190 / 320))


def house(w=520):
    inner = (f'<path d="M40 250 L260 50 L480 250z" fill="#E53935" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
             f'<rect x="80" y="240" width="360" height="280" fill="#FFF3E0" stroke="{INK}" stroke-width="12"/>'
             f'<rect x="220" y="370" width="90" height="150" rx="8" fill="#8D6E63" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="110" y="300" width="80" height="80" fill="#81D4FA" stroke="{INK}" stroke-width="9"/>'
             f'<rect x="340" y="300" width="80" height="80" fill="#81D4FA" stroke="{INK}" stroke-width="9"/>'
             f'<rect x="360" y="90" width="50" height="100" fill="#8D6E63" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 30 520 500", w, int(w * 500 / 520))


def case(w=440):
    inner = (f'<rect x="160" y="10" width="120" height="60" rx="20" fill="none" stroke="{INK}" stroke-width="16"/>'
             f'<rect x="20" y="60" width="400" height="260" rx="26" fill="#6D4C41" stroke="{INK}" stroke-width="12"/>'
             '<path d="M20 150 H420" stroke="#4E342E" stroke-width="10"/>'
             f'<rect x="190" y="130" width="60" height="44" rx="8" fill="#FFD54F" stroke="{INK}" stroke-width="8"/>')
    return A.svg(inner, "0 0 440 330", w, int(w * 330 / 440))


def x2_badge(w=240):
    inner = (f'<circle cx="120" cy="120" r="108" fill="#FF5A4E" stroke="{INK}" stroke-width="12"/>'
             f'<text x="120" y="158" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="110" fill="#fff" stroke="{INK}" stroke-width="6" paint-order="stroke">x2</text>')
    return A.svg(inner, "0 0 240 240", w, w)


def bars(cid, n=10, w=900, h=640):
    """barras que se doblan: la última es tan alta como todas las anteriores juntas (+1)"""
    inner = f'<path d="M40 {h-20} H{w-20}" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
    bw = (w - 100) / n
    for k in range(n):
        bh = max(6, (h - 60) * 2 ** k / 2 ** (n - 1))
        x = 60 + k * bw
        col = "#FFD23F" if k == n - 1 else "#4FC3F7"
        inner += (f'<rect id="{cid}-b{k}" x="{x:.0f}" y="{h-20-bh:.0f}" width="{bw-14:.0f}" height="{bh:.0f}" rx="6" fill="{col}" stroke="{INK}" stroke-width="7" '
                  f'style="transform-origin:{x:.0f}px {h-20}px;transform-box:view-box"/>')
    return A.svg(inner, f"0 0 {w} {h}", w, h)


def rain(sid, n=14, z=7, seed=3):
    """billetes que caen desde arriba: devuelve (html, js(t0, D))"""
    import random
    r = random.Random(seed)
    h = ""
    items = []
    for i in range(n):
        x = r.randint(-40, 900)
        h += L(f"{sid}-rn{i}", bill(200, r.choice(["50", "100", "500"])), x, -220, z, "opacity:0")
        items.append((i, r.uniform(0, .8), r.randint(-60, 60), r.uniform(.9, 1.4), r.randint(900, 1250)))

    def js(t0, D):
        s = ""
        for i, dl, rot, dur, y1 in items:
            dur = min(dur, max(.4, D - dl))
            s += (f'tl.set("#{sid}-rn{i}",{{opacity:1}},{t0+dl:.2f});'
                  f'tl.fromTo("#{sid}-rn{i}",{{y:0,rotation:0}},{{y:{y1},rotation:{rot},duration:{dur:.2f},ease:"power1.in"}},{t0+dl:.2f});')
        return s
    return h, js


def counter(sel_id, v0, v1, t, d):
    """número que sube con puntos de miles"""
    var = "c_" + sel_id.replace("-", "_")
    return (f'const {var}={{v:{v0}}};tl.fromTo({var},{{v:{v0}}},{{v:{v1},duration:{d:.2f},ease:"power2.out",'
            f'onUpdate:()=>{{document.querySelector("#{sel_id}").textContent=String(Math.round({var}.v)).replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,".")+" €"}}}},{t:.2f});')


# ---------------- escenas ----------------
def day_card(sid, D, t, day, v0, v1, bg=("#E3F2FD", "#90CAF9"), money_txt=None, cls="y"):
    """plano A de un día: calendario + cifra que sube. Ocupa de 0 a t."""
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, *bg), 0, 0, 0)
    h += L(f"{sid}-cal", calendar(sid, str(day), 400, "DÍA"), 340, 300, 3)
    h += big(f"{sid}-m", money_txt or f"{v0} €", 760, 150, cls)
    h += '</div>'
    js = f'tl.set("#{sid}-m",{{opacity:0}},0);' + pop(f"#{sid}-cal", 0, .3) + pop(f"#{sid}-m", .15, .3)
    if money_txt is None:
        js += counter(f"{sid}-m", v0, v1, .2, max(.4, t - .5))
    return h, js


def s_hook(sid, D, split=.55):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#FFF3D1", "#FFD98A"), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("think", "surprised"), "up", w=540), 200, 620, 3)
    h += L(f"{sid}-co", coin(190, "1", "c"), 470, 650, 4)
    h += L(f"{sid}-x2", x2_badge(220), 760, 560, 5, "opacity:0")
    h += big(f"{sid}-t", "1 CÉNTIMO", 300, 140, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-yb", you(f"{sid}b", ("happy",), "up", w=540), 270, 620, 3)
    rh, rjs = rain(sid, 14, 6)
    h += rh + big(f"{sid}-r", "¡MILLONARIO!", 320, 130, "y")
    h += '</div>' + FLASH.format(sid)
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += f'tl.set(["#{sid}-t","#{sid}-r"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-co", .1)
    js += f'tl.fromTo("#{sid}-co",{{rotationY:0}},{{rotationY:360,duration:.6,repeat:{max(1,int(t/.6))},ease:"none"}},.1);'
    js += pop(f"#{sid}-x2", t * .55) + swap(f"{sid}y", 0, 1, t * .55)
    js += flash(sid, t) + cut(sid, "A", "B", t) + pop(f"#{sid}-r", t + .03) + rjs(t, D - t)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:40,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.fromTo("#{sid}-yb",{{y:0}},{{y:-40,duration:.25,yoyo:true,repeat:{max(1,int((D-t)/.25)-1)},ease:"sine.inOut"}},{t:.2f});'
    return h, js


def s_start(sid, D, d2=.3, d3=.6, r=.8):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#E8F5E9", "#A5D6A7"), 0, 0, 0)
    for k, lab in enumerate(("1 céntimo", "2 céntimos", "4 céntimos")):
        h += L(f"{sid}-cal{k}", calendar(f"{sid}k{k}", str(k + 1), 300, "DÍA"), 390, 300, 3, "opacity:0")
        h += big(f"{sid}-n{k}", lab, 860, 110, "y")
    for i in range(7):
        x, y = [(450, 700), (340, 700), (560, 700), (230, 700), (450, 700), (670, 700), (450, 560)][i]
        h += L(f"{sid}-c{i}", coin(150, "1", "c"), x, y, 4, "opacity:0")
    h += L(f"{sid}-yo", you(f"{sid}y", ("smug", "worried"), "hips", w=480), 650, 560, 2, "opacity:0")
    h += big(f"{sid}-ru", "¡RUINA!", 330, 150, "r", z=21)
    t2, t3, tr = D * d2, D * d3, D * r
    js = cam(sid, D, 1.0, 1.08, 0, -20)
    js += f'tl.set(["#{sid}-n0","#{sid}-n1","#{sid}-n2","#{sid}-ru"],{{opacity:0}},0);'
    js += pop(f"#{sid}-cal0", 0, .3) + pop(f"#{sid}-c0", .1) + pop(f"#{sid}-n0", .15)
    js += f'tl.set(["#{sid}-cal0","#{sid}-n0","#{sid}-c0"],{{opacity:0}},{t2:.2f});' + pop(f"#{sid}-cal1", t2, .25, .8) + pop(f"#{sid}-n1", t2, .25, .8)
    js += pop(f"#{sid}-c1", t2) + pop(f"#{sid}-c2", t2 + .08)
    js += f'tl.set(["#{sid}-cal1","#{sid}-n1","#{sid}-c1","#{sid}-c2"],{{opacity:0}},{t3:.2f});' + pop(f"#{sid}-cal2", t3, .25, .8) + pop(f"#{sid}-n2", t3, .25, .8)
    js += "".join(pop(f"#{sid}-c{i}", t3 + (i - 3) * .07) for i in (3, 4, 5, 6))
    js += f'tl.to(["#{sid}-cal2","#{sid}-n2"],{{opacity:0,duration:.1}},{tr:.2f});' + pop(f"#{sid}-ru", tr + .03)
    js += f'tl.set(["#{sid}-c3","#{sid}-c4","#{sid}-c5","#{sid}-c6"],{{opacity:0}},{tr:.2f});tl.set("#{sid}-yo",{{opacity:1}},{tr:.2f});tl.fromTo("#{sid}-yo",{{x:300}},{{x:-350,duration:.3,ease:"back.out(1.4)"}},{tr:.2f});' + swap(f"{sid}y", 0, 1, tr + .1)
    return h, js


def s_d10(sid, D, split=.55):
    t = D * split
    h, js = day_card(sid, D, t, 10, 0, 5, ("#E3F2FD", "#90CAF9"), money_txt="5,12 €")
    h += f'<div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid + "b", "#FFEBEE", "#EF9A9A"), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("worried",), "hold", w=500), 160, 620, 3)
    h += L(f"{sid}-sw", sandwich(300), 640, 680, 3) + L(f"{sid}-x", xmark(320), 630, 600, 5, "opacity:0")
    h += big(f"{sid}-t", "¡NI UN<br>BOCADILLO!", 300, 120, "r")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1, 0, -20) + js
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + cut(sid, "A", "B", t) + pop(f"#{sid}-t", t + .03) + pop(f"#{sid}-sw", t) + pop(f"#{sid}-x", t + .3)
    return h, js


def s_d15(sid, D, split=.6):
    t = D * split
    h, js = day_card(sid, D, t, 15, 5, 163, ("#F3E5F5", "#CE93D8"))
    h += f'<div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid + "b", "#FFF3D1", "#FFD98A"), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("smug", "happy"), "point", w=520), 140, 620, 3)
    h += L(f"{sid}-bl", bill(300, "100"), 640, 700, 4) + L(f"{sid}-bl2", bill(260, "50"), 680, 610, 3)
    h += big(f"{sid}-t", "YA ES ALGO", 320, 130, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1, 0, -20) + js
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + cut(sid, "A", "B", t) + pop(f"#{sid}-t", t + .03) + pop(f"#{sid}-bl", t + .1) + pop(f"#{sid}-bl2", t + .2)
    js += swap(f"{sid}y", 0, 1, t + (D - t) * .5)
    return h, js


def s_d20(sid, D, split=.6):
    t = D * split
    h, js = day_card(sid, D, t, 20, 163, 5242, ("#E0F7FA", "#80DEEA"))
    h += f'<div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("surprised",), "up", w=500), 120, 640, 3)
    h += L(f"{sid}-st", stack(8, 340), 640, 620, 4)
    h += big(f"{sid}-t", "¡EN UN<br>SOLO DÍA!", 280, 130, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.1, 0, -20) + js
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + cut(sid, "A", "B", t) + pop(f"#{sid}-t", t + .03) + pop(f"#{sid}-st", t + .1)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:30,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    return h, js


def s_d25(sid, D, split=.62):
    t = D * split
    h, js = day_card(sid, D, t, 25, 5242, 167772, ("#FFF8E1", "#FFE082"))
    h += f'<div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid + "b", "#E8F5E9", "#A5D6A7"), 0, 0, 0)
    h += L(f"{sid}-ho", house(520), 500, 560, 3)
    h += L(f"{sid}-yo", you(f"{sid}y", ("happy",), "hips", w=440), 80, 660, 4)
    h += big(f"{sid}-t", "¡TU CASA!", 300, 140, "y")
    sp_h, sp_js = sparkles(sid, [(520, 520, 100), (960, 600, 80), (900, 1000, 90)], t + .2)
    h += sp_h + '</div>'
    js = cam(sid, D, 1.0, 1.1, 0, -20) + js
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + cut(sid, "A", "B", t) + pop(f"#{sid}-t", t + .03) + pop(f"#{sid}-ho", t + .05) + sp_js
    return h, js


def s_d28(sid, D, split=.4):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#EDE7F6", "#B39DDB"), 0, 0, 0)
    h += L(f"{sid}-cal", calendar(sid, "28", 420, "DÍA"), 330, 360, 3)
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("surprised",), "up", w=500), 290, 680, 3)
    h += big(f"{sid}-t", "+1 MILLÓN", 320, 150, "y")
    h += '</div>' + FLASH.format(sid)
    js = cam(sid, D, 1.0, 1.12, 0, -30) + pop(f"#{sid}-cal", 0, .25)
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);' + flash(sid, t) + cut(sid, "A", "B", t) + pop(f"#{sid}-t", t + .03) + shake(sid, t, 3, 18)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:45,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    return h, js


def s_d30(sid, D, split=.68):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-cal", calendar(sid, "30", 360, "DÍA"), 360, 300, 3)
    h += big(f"{sid}-m", "0 €", 720, 120, "y")
    rh, rjs = rain(sid, 16, 6, seed=5)
    h += rh
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid + "b", "#FFF3D1", "#FFD98A"), 0, 0, 0)
    h += L(f"{sid}-bs", boss(f"{sid}j", ("worried",), "point", w=420), 80, 620, 3)
    h += L(f"{sid}-yo", you(f"{sid}y", ("happy",), "up", w=420), 580, 640, 3)
    h += big(f"{sid}-t", "SOLO<br>ESE DÍA", 300, 130, "y")
    h += '</div>' + FLASH.format(sid)
    js = cam(sid, D, 1.0, 1.08, 0, -20)
    js += f'tl.set(["#{sid}-m","#{sid}-t"],{{opacity:0}},0);' + pop(f"#{sid}-cal", 0, .3) + pop(f"#{sid}-m", .15, .3)
    js += counter(f"{sid}-m", 1342177, 5368709, .2, max(.5, t - .6)) + rjs(.3, t - .3)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:50,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += flash(sid, t) + cut(sid, "A", "B", t) + pop(f"#{sid}-t", t + .03)
    js += f'tl.fromTo("#{sid}-bs",{{rotation:-4}},{{rotation:4,duration:.2,yoyo:true,repeat:{max(1,int((D-t)/.2)-1)}}},{t:.2f});'
    return h, js


def s_total(sid, D, split=.4):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#E3F2FD", "#90CAF9"), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("think",), "chin", w=520), 280, 620, 3)
    h += big(f"{sid}-t", "TODO EL MES", 320, 120, "")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-pl", pile(900), 90, 560, 3)
    h += big(f"{sid}-m", "10.737.418 €", 300, 120, "y")
    h += '</div>' + FLASH.format(sid)
    js = cam(sid, D, 1.0, 1.1, 0, -20)
    js += f'tl.set(["#{sid}-t","#{sid}-m"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05)
    js += flash(sid, t) + cut(sid, "A", "B", t) + f'tl.fromTo("#{sid}-pl",{{y:500}},{{y:0,duration:.4,ease:"back.out(1.4)"}},{t:.2f});' + pop(f"#{sid}-m", t + .15)
    js += counter(f"{sid}-m", 5368709, 10737418, t + .15, max(.4, (D - t) * .6))
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:-35,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    return h, js


def s_why(sid, D, split=.38):
    t = D * split
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFFDE7", "#FFF59D"), 0, 0, 0)
    h += L(f"{sid}-x2", x2_badge(280), 400, 330, 5)
    h += L(f"{sid}-ch", bars(f"{sid}c", 10, 900, 600), 90, 400, 3, "opacity:0")
    h += big(f"{sid}-t", "MÁS QUE TODOS<br>LOS ANTERIORES", 250, 92, "y")
    js = cam(sid, D, 1.0, 1.08, 0, -10)
    js += pop(f"#{sid}-x2", .05) + f'tl.fromTo("#{sid}-x2",{{rotation:-10}},{{rotation:10,duration:.2,yoyo:true,repeat:{max(1,int(t/.2)-1)}}},.1);'
    js += f'tl.set("#{sid}-t",{{opacity:0}},0);tl.to("#{sid}-x2",{{opacity:0,duration:.1}},{t:.2f});tl.set("#{sid}-ch",{{opacity:1}},{t:.2f});'
    for k in range(10):
        js += f'tl.fromTo("#{sid}c-b{k}",{{scaleY:0}},{{scaleY:1,duration:.25,ease:"back.out(1.6)"}},{t + .05 + k * .1:.2f});'
    js += pop(f"#{sid}-t", t + .05)
    js += f'tl.fromTo("#{sid}c-b9",{{fill:"#FFD23F"}},{{fill:"#FF8F00",duration:.25,yoyo:true,repeat:5}},{t + 1.1:.2f});'
    return h, js


def s_loop(sid, D, a=.3, b=.65):
    ta, tb = D * a, D * b
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF3D1", "#FFD98A"), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("think", "surprised"), "chin", w=540), 270, 680, 3)
    h += L(f"{sid}-cs", case(380), 20, 590, 4, "opacity:0")
    h += f'<div id="{sid}-la" class="l" style="left:10px;top:460px;width:420px;white-space:nowrap;text-align:center;font:900 72px Nunito;color:#fff;-webkit-text-stroke:10px {INK};paint-order:stroke fill;z-index:6;opacity:0">1 MILLÓN</div>'
    h += L(f"{sid}-co", coin(240, "1", "c"), 750, 580, 4, "opacity:0") + L(f"{sid}-x2", x2_badge(140), 900, 540, 5, "opacity:0")
    h += f'<div id="{sid}-lb" class="l" style="left:590px;top:460px;width:480px;white-space:nowrap;text-align:center;font:900 72px Nunito;color:#FFD23F;-webkit-text-stroke:10px {INK};paint-order:stroke fill;z-index:6;opacity:0">1 CÉNTIMO</div>'
    h += big(f"{sid}-q", "¿QUÉ PREFIERES?", 280, 110, "y")
    js = cam(sid, D, 1.1, 1.0)
    js += f'tl.set("#{sid}-q",{{opacity:0}},0);' + pop(f"#{sid}-q", .05)
    js += pop(f"#{sid}-cs", ta) + pop(f"#{sid}-la", ta + .1)
    js += pop(f"#{sid}-co", tb) + pop(f"#{sid}-lb", tb + .1) + pop(f"#{sid}-x2", tb + .25) + swap(f"{sid}y", 0, 1, tb)
    js += f'tl.fromTo("#{sid}y-head",{{rotation:-8}},{{rotation:8,duration:.4,yoyo:true,repeat:{max(1,int(D/.4)-1)},ease:"sine.inOut"}},0);'
    return h, js


def xmark(w=260):
    return A.svg('<path d="M15 15 L85 85 M85 15 L15 85" stroke="#E53935" stroke-width="13" stroke-linecap="round"/>', "0 0 100 100", w, w)


BUILDERS = {"hook": s_hook, "start": s_start, "d10": s_d10, "d15": s_d15, "d20": s_d20, "d25": s_d25,
            "d28": s_d28, "d30": s_d30, "total": s_total, "why": s_why, "loop": s_loop}

SFX_AT = {"hook": [("ding", .05, .15), ("whoosh", "split", .2)], "start": [("pop", .05, .15), ("pop", "d2", .15), ("pop", "d3", .15), ("boing", "r", .18)],
          "d10": [("ding", .05, .15), ("buzz", "split", .15)], "d15": [("ding", .05, .15), ("pop", "split", .18)],
          "d20": [("ding", .05, .15), ("whoosh", "split", .18)], "d25": [("ding", .05, .15), ("pop", "split", .2)],
          "d28": [("ding", .05, .15), ("pop", "split", .25)], "d30": [("whoosh", .05, .18), ("pop", "split", .22)],
          "total": [("whoosh", "split", .2)], "why": [("boing", .05, .15), ("bubble", "split", .15)],
          "loop": [("pop", "a", .15), ("ding", "b", .15)]}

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
