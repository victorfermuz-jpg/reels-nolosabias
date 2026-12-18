"""HyperFrames: ¿Y si doblaras un folio 42 veces? Uso: python3 build.py <project_dir> <timing.json>"""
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



GIRL_HAIR = (f'<path d="M64 200 C40 20 360 20 336 200 C330 300 350 360 300 400 C300 300 290 150 200 110 C110 150 100 300 100 400 C50 360 70 300 64 200z" '
             f'fill="#8D4E2A" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')


def student(cid, exprs=("happy",), arms="up", w=460, extra_front=""):
    return A.character(cid, hat_kind=GIRL_HAIR, shirt="#8E5BD8", exprs=exprs, arms=arms, w=w, extra_front=extra_front)


# ---------------- dibujos ----------------
def xmark(w=260):
    return A.svg('<path d="M15 15 L85 85 M85 15 L15 85" stroke="#E53935" stroke-width="13" stroke-linecap="round"/>', "0 0 100 100", w, w)


def x2_badge(w=240):
    inner = (f'<circle cx="120" cy="120" r="108" fill="#FF5A4E" stroke="{INK}" stroke-width="12"/>'
             f'<text x="120" y="158" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="110" fill="#fff" stroke="{INK}" stroke-width="6" paint-order="stroke">x2</text>')
    return A.svg(inner, "0 0 240 240", w, w)


def folio(w=300, rot=-6):
    lines = "".join(f'<path d="M40 {70+k*26} H170" stroke="#B0BEC5" stroke-width="5"/>' for k in range(8))
    inner = (f'<g transform="rotate({rot} 105 150)"><rect x="10" y="10" width="190" height="270" rx="6" fill="#fff" stroke="{INK}" stroke-width="10"/>'
             f'{lines}<path d="M150 10 L200 60 L150 60z" fill="#E0E0E0" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/></g>')
    return A.svg(inner, "-20 -10 250 310", w, int(w * 310 / 250))


def layers(n=8, w=520, h=None):
    """canto de un papel doblado: n capas blancas apiladas"""
    lh = 22
    H = n * lh + 20
    inner = "".join(f'<rect x="10" y="{10+k*lh}" width="500" height="{lh-4}" rx="6" fill="#fff" stroke="{INK}" stroke-width="5"/>' for k in range(n))
    return A.svg(inner, f"0 0 520 {H}", w, int(w * H / 520))


def column(id_, x, bottom, h, wcol=110, z=3, extra=""):
    """columna de papel doblado (crece desde abajo con scaleY)"""
    return (f'<div id="{id_}" class="l" style="left:{x}px;top:{bottom-h}px;width:{wcol}px;height:{h}px;z-index:{z};'
            f'background:repeating-linear-gradient(#fff 0 12px,#B0BEC5 12px 15px);border:8px solid {INK};border-radius:8px;'
            f'transform-origin:50% 100%;{extra}"></div>')


def ruler(w=700, label="0,1 mm"):
    ticks = "".join(f'<path d="M{30+k*32} 20 v{40 if k % 5 == 0 else 22}" stroke="{INK}" stroke-width="5"/>' for k in range(20))
    inner = (f'<rect x="10" y="10" width="660" height="110" rx="12" fill="#FFD54F" stroke="{INK}" stroke-width="10"/>{ticks}')
    return A.svg(inner, "0 0 680 130", w, int(w * 130 / 680))


def house(w=420):
    inner = (f'<path d="M40 250 L260 50 L480 250z" fill="#E53935" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
             f'<rect x="80" y="240" width="360" height="280" fill="#FFF3E0" stroke="{INK}" stroke-width="12"/>'
             f'<rect x="220" y="370" width="90" height="150" rx="8" fill="#8D6E63" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="110" y="300" width="80" height="80" fill="#81D4FA" stroke="{INK}" stroke-width="9"/>'
             f'<rect x="340" y="300" width="80" height="80" fill="#81D4FA" stroke="{INK}" stroke-width="9"/>')
    return A.svg(inner, "0 30 520 500", w, int(w * 500 / 520))


def tower(w=300, h=900):
    win = "".join(f'<rect x="{40+c*80}" y="{60+r*90}" width="50" height="56" fill="#FFF59D" stroke="{INK}" stroke-width="6"/>'
                  for r in range(int((h - 120) / 90)) for c in range(3))
    inner = f'<rect x="10" y="10" width="280" height="{h-20}" rx="10" fill="#78909C" stroke="{INK}" stroke-width="12"/>{win}'
    return A.svg(inner, f"0 0 300 {h}", w, int(w * h / 300))


def cloud(w=300):
    inner = f'<path d="M40 140 q-40 0 -30 -40 q10 -40 60 -30 q20 -60 90 -40 q60 -40 100 20 q60 0 50 60 q0 30 -40 30z" fill="#fff" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
    return A.svg(inner, "0 0 300 160", w, int(w * 160 / 300))


def plane(w=260):
    inner = (f'<path d="M20 80 q0 -26 40 -26 h170 q40 0 50 26 q-10 26 -50 26 h-170 q-40 0 -40 -26z" fill="#ECEFF1" stroke="{INK}" stroke-width="9"/>'
             f'<path d="M110 80 l-40 70 h40 l50 -70z M40 58 l-14 -40 h26 l30 40z" fill="#E53935" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>')
    return A.svg(inner, "0 0 300 170", w, int(w * 170 / 300))


def moon(w=300):
    inner = ('<circle cx="100" cy="100" r="90" fill="#E0E0E0" stroke="#1d1712" stroke-width="10"/>'
             '<circle cx="70" cy="70" r="18" fill="#BDBDBD"/><circle cx="125" cy="120" r="26" fill="#BDBDBD"/><circle cx="60" cy="135" r="12" fill="#BDBDBD"/>')
    return A.svg(inner, "0 0 200 200", w, w)


def bg_space(cid, earth=True):
    stars = "".join(f'<circle cx="{(k*197)%1080}" cy="{(k*331)%1900}" r="{2+k%4}" fill="#fff" opacity=".8"/>' for k in range(90))
    e = ('<ellipse cx="540" cy="1900" rx="1000" ry="560" fill="#1E88E5" stroke="#0D47A1" stroke-width="14"/>'
         '<path d="M140 1500 q120 -80 260 -20 q80 60 -20 120 q-140 20 -240 -100z M640 1420 q160 -40 260 40 q-40 80 -180 60z" fill="#66BB6A"/>') if earth else ""
    inner = f'<rect width="1080" height="1920" fill="#0B1033"/>{stars}{e}'
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_sky(cid):
    inner = (f'<defs><linearGradient id="{cid}-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4FC3F7"/><stop offset="1" stop-color="#E1F5FE"/></linearGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-g)"/><rect y="1230" width="1080" height="690" fill="#7CB342" stroke="{INK}" stroke-width="12"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def trophy(w=300):
    inner = (f'<path d="M60 20 h180 v80 q0 90 -90 100 q-90 -10 -90 -100z" fill="#FFD54F" stroke="{INK}" stroke-width="10"/>'
             f'<path d="M60 40 h-40 q0 70 50 70 M240 40 h40 q0 70 -50 70" fill="none" stroke="{INK}" stroke-width="10"/>'
             f'<rect x="130" y="200" width="40" height="50" fill="#FFB300" stroke="{INK}" stroke-width="9"/>'
             f'<rect x="80" y="250" width="140" height="40" rx="8" fill="#8D6E63" stroke="{INK}" stroke-width="9"/>'
             f'<text x="150" y="130" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="80" fill="{INK}">12</text>')
    return A.svg(inner, "0 0 300 300", w, w)


def roll(w=300):
    inner = (f'<rect x="40" y="30" width="200" height="220" fill="#fff" stroke="{INK}" stroke-width="10"/>'
             f'<ellipse cx="140" cy="30" rx="100" ry="28" fill="#fff" stroke="{INK}" stroke-width="10"/>'
             f'<ellipse cx="140" cy="30" rx="34" ry="10" fill="#BCAAA4" stroke="{INK}" stroke-width="7"/>'
             f'<path d="M40 250 q100 28 200 0" fill="none" stroke="{INK}" stroke-width="10"/>')
    return A.svg(inner, "0 0 280 290", w, int(w * 290 / 280))


def paper_ball(w=260):
    inner = (f'<path d="M40 120 l30 -70 l60 -30 l70 20 l40 60 l-10 80 l-60 50 l-80 -10 l-50 -40z" fill="#fff" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>'
             f'<path d="M70 50 l40 70 l90 -40 M110 120 l-30 90 M110 120 l110 30" fill="none" stroke="#90A4AE" stroke-width="6"/>')
    return A.svg(inner, "0 0 280 260", w, int(w * 260 / 280))


def counter_u(sel_id, v0, v1, t, d, unit):
    var = "c_" + sel_id.replace("-", "_")
    return (f'const {var}={{v:{v0}}};tl.fromTo({var},{{v:{v0}}},{{v:{v1},duration:{d:.2f},ease:"power2.out",'
            f'onUpdate:()=>{{document.querySelector("#{sel_id}").textContent=String(Math.round({var}.v)).replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,".")+" {unit}"}}}},{t:.2f});')


def grow(sel, t, d=.6, ease="power2.out"):
    return f'tl.fromTo("{sel}",{{scaleY:0}},{{scaleY:1,duration:{d:.2f},ease:"{ease}"}},{t:.2f});'


def badge(id_, n, x=40, y=170, z=22):
    """píldora fija «N DOBLECES» arriba a la izquierda"""
    return (f'<div id="{id_}" class="l" style="left:{x}px;top:{y}px;z-index:{z};padding:10px 26px;border-radius:40px;background:#FF5A4E;'
            f'border:7px solid {INK};font:900 52px Nunito;color:#fff;white-space:nowrap">{n} DOBLECES</div>')


# ---------------- escenas ----------------
def s_hook(sid, D, split=.55):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#FFF3D1", "#FFD98A"), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("think", "surprised"), "up", w=540), 160, 620, 3)
    h += L(f"{sid}-fo", folio(260), 560, 520, 4)
    h += L(f"{sid}-x2", x2_badge(200), 780, 820, 5, "opacity:0")
    h += big(f"{sid}-t", "42 DOBLECES", 270, 140, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_space(sid), 0, 0, 0)
    h += L(f"{sid}-mo", moon(300), 690, 430, 2)
    h += column(f"{sid}-co", 785, 1500, 800, 110, 3)
    h += big(f"{sid}-r", "¡A LA LUNA!", 290, 130, "y")
    h += '</div>' + FLASH.format(sid)
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += f'tl.set(["#{sid}-t","#{sid}-r"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-fo", .1)
    js += f'tl.fromTo("#{sid}-fo",{{rotation:-8}},{{rotation:8,duration:.3,yoyo:true,repeat:{max(1,int(t/.3)-1)}}},.1);'
    js += pop(f"#{sid}-x2", t * .55) + swap(f"{sid}y", 0, 1, t * .55)
    js += flash(sid, t) + cut(sid, "A", "B", t) + grow(f"#{sid}-co", t, .7) + pop(f"#{sid}-r", t + .2)
    js += f'tl.fromTo("#{sid}-mo",{{y:-60}},{{y:20,duration:{D-t:.2f},ease:"sine.inOut"}},{t:.2f});'
    return h, js


def s_grosor(sid, D, split=.5):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#E3F2FD", "#90CAF9"), 0, 0, 0)
    h += L(f"{sid}-ly", layers(1, 760), 160, 640, 3)
    h += L(f"{sid}-ru", ruler(760), 160, 760, 3)
    h += L(f"{sid}-ar", arrow(170, 90), 455, 440, 4)
    h += big(f"{sid}-t", "0,1 mm", 260, 170, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid + "b", "#FFFDE7", "#FFF59D"), 0, 0, 0)
    for k, n in enumerate((1, 2, 4, 8)):
        h += L(f"{sid}-l{k}", layers(n, 440), 80, 900 - int((n * 22 + 20) * 440 / 520), 3 + k, "opacity:0")
    h += L(f"{sid}-x2", x2_badge(240), 620, 560, 6)
    h += L(f"{sid}-yo", you(f"{sid}y", ("surprised",), "point", w=360), 640, 800, 2)
    h += big(f"{sid}-t2", "x2 CADA VEZ", 280, 130, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.08, 0, -20)
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-ar", .15)
    js += f'tl.fromTo("#{sid}-ly",{{scale:.4}},{{scale:1,duration:.5,ease:"back.out(1.6)"}},0);'
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-t2", t + .03) + pop(f"#{sid}-x2", t + .05)
    step = (D - t - .2) / 4
    for k in range(4):
        js += f'tl.set("#{sid}-l{k}",{{opacity:1}},{t + .1 + k*step:.2f});'
        if k:
            js += f'tl.set("#{sid}-l{k-1}",{{opacity:0}},{t + .1 + k*step:.2f});'
        js += f'tl.fromTo("#{sid}-l{k}",{{scaleY:.5}},{{scaleY:1,duration:.2,ease:"back.out(2)"}},{t + .1 + k*step:.2f});'
    js += f'tl.fromTo("#{sid}-x2",{{rotation:-10}},{{rotation:10,duration:.2,yoyo:true,repeat:{max(1,int((D-t)/.2)-1)}}},{t:.2f});'
    return h, js


def s_casa(sid, D, split=.5):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#F3E5F5", "#CE93D8"), 0, 0, 0)
    h += badge(f"{sid}-b1", 10)
    h += L(f"{sid}-ly", layers(14, 260), 640, 770, 3)
    h += L(f"{sid}-yo", you(f"{sid}y", ("smug",), "point", w=460), 140, 620, 3)
    h += big(f"{sid}-t", "10 CM", 300, 170, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_sky(sid), 0, 0, 0)
    h += badge(f"{sid}-b2", 17)
    h += L(f"{sid}-ho", house(400), 80, 830, 3)
    h += column(f"{sid}-co", 640, 1240, 900, 120, 4)
    h += L(f"{sid}-cl", cloud(260), 780, 420, 2)
    h += big(f"{sid}-t2", "13 METROS", 260, 130, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.08, 0, -20)
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-b1", 0, .3)
    js += f'tl.fromTo("#{sid}-ly",{{scaleY:0,transformOrigin:"50% 100%"}},{{scaleY:1,duration:.5,ease:"back.out(1.6)"}},.1);'
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-b2", t, .3) + grow(f"#{sid}-co", t, .6) + pop(f"#{sid}-t2", t + .25)
    return h, js


def s_espacio(sid, D, split=.5):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", bg_sky(sid), 0, 0, 0)
    h += badge(f"{sid}-b1", 23)
    h += L(f"{sid}-tw", tower(240, 760), 120, 480, 3)
    h += column(f"{sid}-co", 640, 1240, 800, 120, 4)
    h += L(f"{sid}-cl", cloud(300), 700, 620, 5) + L(f"{sid}-cl2", cloud(220), 60, 400, 2)
    h += big(f"{sid}-t", "¡CASI 1 KM!", 270, 130, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_space(sid), 0, 0, 0)
    h += badge(f"{sid}-b2", 30)
    h += column(f"{sid}-co2", 485, 1400, 760, 110, 3)
    h += L(f"{sid}-pl", plane(240), 120, 1060, 4)
    h += big(f"{sid}-t2", "107 KM", 270, 160, "y")
    h += '</div>' + FLASH.format(sid)
    js = cam(sid, D, 1.0, 1.08, 0, -20)
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-b1", 0, .3) + grow(f"#{sid}-co", 0, .6) + pop(f"#{sid}-t", .2)
    js += f'tl.fromTo("#{sid}-cl",{{x:0}},{{x:-80,duration:{t:.2f},ease:"none"}},0);'
    js += flash(sid, t) + cut(sid, "A", "B", t) + pop(f"#{sid}-b2", t, .3) + grow(f"#{sid}-co2", t, .6) + pop(f"#{sid}-t2", t + .2)
    js += counter_u(f"{sid}-t2", 1, 107, t + .2, max(.4, (D - t) * .6), "KM")
    js += f'tl.fromTo("#{sid}-pl",{{x:0}},{{x:140,duration:{D-t:.2f},ease:"none"}},{t:.2f});'
    return h, js


def s_luna(sid, D, split=.6):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += badge(f"{sid}-b1", 42)
    h += big(f"{sid}-m", "0 KM", 380, 120, "y")
    h += L(f"{sid}-yo", you(f"{sid}y", ("surprised",), "up", w=500), 290, 640, 3)
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_space(sid + "b", earth=False), 0, 0, 0)
    h += L(f"{sid}-mo", moon(340), 130, 520, 2)
    h += column(f"{sid}-co", 880, 1240, 1300, 110, 3)
    h += big(f"{sid}-t", "¡ADIÓS,<br>LUNA!", 260, 130, "y")
    h += '</div>' + FLASH.format(sid)
    js = cam(sid, D, 1.0, 1.1, 0, -20)
    js += f'tl.set(["#{sid}-m","#{sid}-t"],{{opacity:0}},0);' + pop(f"#{sid}-b1", 0, .3) + pop(f"#{sid}-m", .1, .3)
    js += counter_u(f"{sid}-m", 107, 439804, .15, max(.5, t - .4), "KM")
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:50,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += flash(sid, t) + cut(sid, "A", "B", t) + grow(f"#{sid}-co", t, .5) + pop(f"#{sid}-t", t + .1) + shake(sid, t + .3, 3, 16)
    js += f'tl.fromTo("#{sid}-mo",{{y:0}},{{y:120,duration:{D-t:.2f},ease:"none"}},{t:.2f});'
    return h, js


def s_trampa(sid, D, split=.45):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#FFEBEE", "#EF9A9A"), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("smug", "worried"), "hips", w=520), 280, 620, 3)
    h += big(f"{sid}-t", "¡TRAMPA!", 300, 160, "r")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid + "b", "#ECEFF1", "#B0BEC5"), 0, 0, 0)
    h += L(f"{sid}-yb", you(f"{sid}b", ("worried",), "hips", w=500), 80, 620, 3)
    h += L(f"{sid}-pb", paper_ball(280), 660, 700, 4)
    h += L(f"{sid}-x", xmark(300), 650, 680, 5, "opacity:0")
    h += big(f"{sid}-t2", "MÁXIMO: 7", 280, 140, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.08, 0, -20)
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + swap(f"{sid}y", 0, 1, .3) + shake(sid, .1, 3, 14)
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-t2", t + .03) + pop(f"#{sid}-x", t + (D - t) * .55)
    js += f'tl.fromTo("#{sid}-pb",{{scale:1}},{{scale:.85,duration:.15,yoyo:true,repeat:{max(1,int((D-t)/.15)-1)}}},{t:.2f});'
    return h, js


def s_record(sid, D, split=.45):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-tr", trophy(420), 330, 560, 3)
    h += big(f"{sid}-t", "RÉCORD: 12", 280, 140, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", A.bg_cream(sid + "b", "#EDE7F6", "#B39DDB"), 0, 0, 0)
    h += L(f"{sid}-gi", student(f"{sid}g", ("happy",), "up", w=500), 120, 620, 3)
    h += L(f"{sid}-tr2", trophy(240), 620, 640, 4)
    h += big(f"{sid}-t2", "BRITNEY<br>GALLIVAN", 250, 110, "y")
    sp_h, sp_js = sparkles(sid, [(620, 560, 90), (900, 800, 80), (560, 900, 70)], t + .2)
    h += sp_h + '</div>' + FLASH.format(sid)
    js = cam(sid, D, 1.0, 1.08, 0, -20)
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-tr", .1)
    js += f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:40,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += flash(sid, t) + cut(sid, "A", "B", t) + pop(f"#{sid}-t2", t + .03) + pop(f"#{sid}-tr2", t + .1) + sp_js
    js += f'tl.fromTo("#{sid}-gi",{{y:0}},{{y:-30,duration:.25,yoyo:true,repeat:{max(1,int((D-t)/.25)-1)},ease:"sine.inOut"}},{t:.2f});'
    return h, js


def s_rollo(sid, D, split=.55):
    t = D * split
    h = f'<div id="{sid}-A" class="full">' + L(f"{sid}-bg", A.bg_cream(sid, "#E8F5E9", "#A5D6A7"), 0, 0, 0)
    h += L(f"{sid}-ro", roll(300), 100, 600, 4)
    h += (f'<div id="{sid}-st" class="l" style="left:330px;top:820px;width:760px;height:90px;z-index:3;background:#fff;'
          f'border:8px solid {INK};border-left:none;transform-origin:0 50%"></div>')
    h += big(f"{sid}-t", "PAPEL<br>HIGIÉNICO", 260, 120, "y")
    h += f'</div><div id="{sid}-B" class="full" style="opacity:0">' + L(f"{sid}-bg2", bg_sky(sid + "b"), 0, 0, 0)
    h += (f'<div id="{sid}-st2" class="l" style="left:-20px;top:1120px;width:1120px;height:70px;z-index:3;'
          f'background:repeating-linear-gradient(90deg,#fff 0 80px,#CFD8DC 80px 84px);border:7px solid {INK};transform:skewX(-20deg)"></div>')
    h += L(f"{sid}-gi", student(f"{sid}g", ("smug",), "point", w=380), 80, 640, 4)
    h += L(f"{sid}-cl", cloud(240), 700, 640, 2)
    h += big(f"{sid}-t2", "+1 KM", 290, 170, "y")
    h += '</div>'
    js = cam(sid, D, 1.0, 1.08, 0, -20)
    js += f'tl.set(["#{sid}-t","#{sid}-t2"],{{opacity:0}},0);' + pop(f"#{sid}-t", .05) + pop(f"#{sid}-ro", .05)
    js += f'tl.fromTo("#{sid}-st",{{scaleX:0}},{{scaleX:1,duration:{max(.4,t-.3):.2f},ease:"power1.out"}},.15);'
    js += cut(sid, "A", "B", t) + pop(f"#{sid}-t2", t + .03)
    js += f'tl.fromTo("#{sid}-st2",{{backgroundPositionX:"0px"}},{{backgroundPositionX:"-600px",duration:{D-t:.2f},ease:"none"}},{t:.2f});'
    return h, js


def s_loop(sid, D, a=.3, b=.65):
    ta, tb = D * a, D * b
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF3D1", "#FFD98A"), 0, 0, 0)
    h += L(f"{sid}-yo", you(f"{sid}y", ("think", "surprised"), "chin", w=520), 280, 680, 3)
    h += L(f"{sid}-ho", house(300), 40, 560, 4, "opacity:0")
    h += f'<div id="{sid}-la" class="l" style="left:10px;top:460px;width:380px;white-space:nowrap;text-align:center;font:900 72px Nunito;color:#fff;-webkit-text-stroke:10px {INK};paint-order:stroke fill;z-index:6;opacity:0">¿TECHO?</div>'
    h += L(f"{sid}-mo", moon(240), 770, 570, 4, "opacity:0")
    h += f'<div id="{sid}-lb" class="l" style="left:690px;top:460px;width:380px;white-space:nowrap;text-align:center;font:900 72px Nunito;color:#FFD23F;-webkit-text-stroke:10px {INK};paint-order:stroke fill;z-index:6;opacity:0">¿LUNA?</div>'
    h += big(f"{sid}-q", "¿HASTA DÓNDE?", 280, 110, "y")
    js = cam(sid, D, 1.1, 1.0)
    js += f'tl.set("#{sid}-q",{{opacity:0}},0);' + pop(f"#{sid}-q", .05)
    js += pop(f"#{sid}-ho", ta) + pop(f"#{sid}-la", ta + .1)
    js += pop(f"#{sid}-mo", tb) + pop(f"#{sid}-lb", tb + .1) + swap(f"{sid}y", 0, 1, tb)
    js += f'tl.fromTo("#{sid}y-head",{{rotation:-8}},{{rotation:8,duration:.4,yoyo:true,repeat:{max(1,int(D/.4)-1)},ease:"sine.inOut"}},0);'
    return h, js


BUILDERS = {"hook": s_hook, "grosor": s_grosor, "casa": s_casa, "espacio": s_espacio, "luna": s_luna,
            "trampa": s_trampa, "record": s_record, "rollo": s_rollo, "loop": s_loop}

SFX_AT = {"hook": [("pop", .05, .15), ("whoosh", "split", .2)], "grosor": [("ding", .05, .15), ("bubble", "split", .15)],
          "casa": [("pop", .05, .15), ("whoosh", "split", .18)], "espacio": [("pop", .05, .15), ("whoosh", "split", .2)],
          "luna": [("ding", .05, .15), ("pop", "split", .22)], "trampa": [("buzz", .05, .15), ("boing", "split", .15)],
          "record": [("ding", .05, .15), ("pop", "split", .18)], "rollo": [("whoosh", .1, .15), ("pop", "split", .18)],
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
