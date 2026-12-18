"""HyperFrames: El partido que duró una semana (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "motor"))
import art as A
import futbol as F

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



# ---------------- piezas comunes ----------------
DAYLBL = {1: "DÍA 1 · 29 MAYO", 7: "DÍA 7 · 5 JUNIO"}


def day_head(sid, n):
    """cartel del día + barra de la semana (arriba, zona 300-560)"""
    lbl = DAYLBL.get(n, f"DÍA {n}")
    w = 700 if n in DAYLBL else 420
    h = L(f"{sid}-day", A.sign(lbl, w), (1080 - w) // 2, 300, 20)
    h += L(f"{sid}-wk", F.week_bar(f"{sid}wk", n, 760), 160, 470, 20,
           "background:rgba(13,27,62,.78);border:6px solid #1d1712;border-radius:60px")
    js = pop(f"#{sid}-day", .02, .35) + f'tl.fromTo("#{sid}-wk",{{y:-30,opacity:0}},{{y:0,opacity:1,duration:.3,ease:"power2.out"}},.1);'
    js += f'tl.fromTo("#{sid}wk-d{n}",{{scale:.4}},{{scale:1,duration:.4,ease:"back.out(4)"}},.3);'
    return h, js


def head_out(sid, t):
    return f'tl.to(["#{sid}-day","#{sid}-wk"],{{opacity:0,y:-40,duration:.2}},{t:.2f});'


def counter(sid, cnt_id, v0, v1, t, d, fmt=True):
    var = cnt_id.replace("-", "_")
    f = '(v=>v>=1000?Math.floor(v/1000)+"."+String(v%1000).padStart(3,"0"):v)' if fmt else '(v=>v)'
    return (f'const c{var}={{v:{v0}}};tl.fromTo(c{var},{{v:{v0}}},{{v:{v1},duration:{d:.2f},ease:"power2.out",'
            f'onUpdate:()=>{{document.querySelector("#{cnt_id}").textContent={f}(Math.round(c{var}.v))}}}},{t:.2f});')


def kick_loop(sid, ball, D, x0, x1, per=.7, y=-80, rot=None):
    rot = rot or f"{sid}bl"
    n = max(1, int(D / per))
    return (f'tl.fromTo("#{ball}",{{x:{x0}}},{{x:{x1},duration:{per:.2f},ease:"sine.inOut",yoyo:true,repeat:{n-1}}},0);'
            f'tl.fromTo("#{ball}",{{y:0}},{{y:{y},duration:{per/2:.2f},ease:"power1.out",yoyo:true,repeat:{2*n-1}}},0);'
            f'tl.fromTo("#{rot}-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:720,svgOrigin:"100 100",duration:{D:.2f},ease:"none"}},0);')


def confetti(sid, n=30, t=0, seed=3):
    import random
    r = random.Random(seed)
    h, js = "", ""
    cols = ["#FFD23F", "#E53935", "#1E88E5", "#fff", "#43A047"]
    for i in range(n):
        x = r.randint(40, 1040)
        h += f'<div id="{sid}-cf{i}" class="l" style="left:{x}px;top:200px;width:22px;height:34px;background:{r.choice(cols)};border:4px solid #1d1712;border-radius:4px;z-index:15;opacity:0"></div>'
        js += f'tl.fromTo("#{sid}-cf{i}",{{y:-200,rotation:0,opacity:1}},{{y:{r.randint(700,1300)},x:{r.randint(-120,120)},rotation:{r.randint(-540,540)},duration:{r.uniform(1.4,2.4):.2f},ease:"power1.in"}},{t+r.uniform(0,.6):.2f});'
    return h, js


# ---------------- escenas ----------------
def s_hook(sid, D, split=.4, loop=False):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-p1", F.player(f"{sid}a", "#E53935", 9, ("happy", "surprised") if not loop else ("worried", "think"), "down", w=430), -30, 760, 3)
    h += L(f"{sid}-p2", F.player(f"{sid}b", "#1E88E5", 7, ("smug", "surprised") if not loop else ("worried", "smug"), "down", pelo="rizos", w=430), 680, 760, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 150), 465, 1080, 4)
    t = D * split
    if loop:
        h += big(f"{sid}-q", "¿AGUANTARÍAS<br>7 DÍAS?", 320, 125, "y")
        h += L(f"{sid}-wk", F.week_bar(f"{sid}wk", 7, 760), 160, 620, 20)
        js = cam(sid, D, 1.12, 1.0) + kick_loop(sid, f"{sid}-ball", D, -260, 260, .8)
        js += pop(f"#{sid}-q", .1) + pop(f"#{sid}-wk", .4)
        js += swap(f"{sid}a", 0, 1, D * .5) + swap(f"{sid}b", 0, 1, D * .6)
        js += bob(f"#{sid}-p1", D, 10, .5) + bob(f"#{sid}-p2", D, 10, .55)
        return h, js
    h += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "0", "0", clock="00:00", w=760), 160, 330, 6)
    h += big(f"{sid}-q", "¿UNA SEMANA<br>ENTERA?", 330, 130, "y")
    h += big(f"{sid}-d", "7 DÍAS", 640, 150)
    js = cam(sid, t, 1.0, 1.06) + kick_loop(sid, f"{sid}-ball", D, -260, 260, .6)
    js += f'tl.fromTo("#{sid}-cam",{{scale:1.06}},{{scale:1.15,y:-40,duration:{D-t:.2f},ease:"sine.out",immediateRender:false}},{t:.2f});'
    js += pop(f"#{sid}-sb", .02, .3) + f'tl.to("#{sid}-sb",{{opacity:0,scale:.6,duration:.15}},{t-.1:.2f});'
    js += f'tl.set("#{sid}-q",{{opacity:0}},0);tl.set("#{sid}-d",{{opacity:0}},0);'
    js += shake(sid, t, 4, 14) + pop(f"#{sid}-q", t) + pop(f"#{sid}-d", t + .25)
    js += swap(f"{sid}a", 0, 1, t) + swap(f"{sid}b", 0, 1, t + .1)
    return h, js


def s_real(sid, D, split=.5):
    h = L(f"{sid}-bg", F.bg_stadium(sid), 0, 0, 0)
    h += L(f"{sid}-sg", A.sign("ALEMANIA · 2019", 720), 180, 330, 20)
    h += big(f"{sid}-n", f'<span id="{sid}-num">0</span>', 520, 330, "y")
    h += big(f"{sid}-l", "HORAS", 880, 140)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 360), 360, 560, 3)
    h += L(f"{sid}-ref", F.referee(f"{sid}r", ("surprised", "worried"), "up", w=380), -60, 1000, 4)
    t = D * split
    js = cam(sid, D, 1.0, 1.1, 0, -30)
    js += pop(f"#{sid}-sg", .02) + pop(f"#{sid}-ball", .1)
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:540,svgOrigin:"100 100",duration:{t:.2f},ease:"none"}},0);'
    js += f'tl.to("#{sid}-ball",{{scale:0,opacity:0,duration:.2}},{t-.1:.2f});'
    js += f'tl.set("#{sid}-n",{{opacity:0}},0);tl.set("#{sid}-l",{{opacity:0}},0);'
    js += pop(f"#{sid}-n", t) + pop(f"#{sid}-l", t + .15) + counter(sid, f"{sid}-num", 0, 168, t, max(.6, D - t - .3), False)
    js += f'tl.fromTo("#{sid}-ref",{{x:-300}},{{x:0,duration:.4,ease:"power2.out"}},{t:.2f});' + swap(f"{sid}r", 0, 1, t + .8)
    return h, js


def s_day1(sid, D, split=.5):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    hh, hj = day_head(sid, 1)
    h += hh
    h += L(f"{sid}-ref", F.referee(f"{sid}r", ("neutral", "surprised"), "up", w=420), 330, 640, 4)
    h += L(f"{sid}-wh", F.whistle(150), 640, 790, 5)
    h += L(f"{sid}-p1", F.player(f"{sid}a", "#E53935", 9, ("happy",), "up", w=380), -40, 820, 3)
    h += L(f"{sid}-p2", F.player(f"{sid}b", "#1E88E5", 7, ("happy",), "up", pelo="rizos", w=380), 740, 820, 3)
    h += big(f"{sid}-pi", "¡PIIIIP!", 590, 150, "y")
    t = D * split
    js = cam(sid, D, 1.0, 1.1, 0, -20) + hj
    js += head_out(sid, t - .15)
    js += f'tl.set("#{sid}-pi",{{opacity:0}},0);' + pop(f"#{sid}-pi", t) + swap(f"{sid}r", 0, 1, t)
    js += f'tl.fromTo("#{sid}-wh",{{rotation:0}},{{rotation:-12,duration:.08,yoyo:true,repeat:7}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-p1",{{x:-450}},{{x:0,duration:.45,ease:"power2.out"}},{t+.15:.2f});'
    js += f'tl.fromTo("#{sid}-p2",{{x:450}},{{x:0,duration:.45,ease:"power2.out"}},{t+.15:.2f});'
    js += f'tl.fromTo(["#{sid}-p1","#{sid}-p2"],{{y:0}},{{y:-40,duration:.2,yoyo:true,repeat:5,ease:"sine.inOut"}},{t+.6:.2f});'
    return h, js


def s_day2(sid, D, split=.5):
    h = L(f"{sid}-bg", F.bg_pitch(sid, night=True), 0, 0, 0)
    h += '<div class="l" style="left:780px;top:190px;width:150px;height:150px;border-radius:50%;background:#FFF8E1;box-shadow:0 0 60px #FFF59D;z-index:1"></div>'
    hh, hj = day_head(sid, 2)
    h += hh
    h += L(f"{sid}-p1", F.player(f"{sid}a", "#E53935", 9, ("worried", "smug"), "hips", w=500), 60, 700, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 170), 620, 1050, 4)
    h += L(f"{sid}-zz", F.zzz(f"{sid}zz", 220), 560, 640, 5, "opacity:0")
    h += big(f"{sid}-no", "¡AQUÍ NO<br>SE DUERME!", 320, 120, "y")
    t = D * split
    js = cam(sid, D, 1.08, 1.0) + hj + kick_loop(sid, f"{sid}-ball", D, 0, 160, .5, -140)
    js += f'tl.fromTo("#{sid}-zz",{{opacity:0,y:40}},{{opacity:1,y:-40,duration:.6}},.3);tl.to("#{sid}-zz",{{opacity:0,scale:.2,duration:.15}},{t:.2f});'
    js += head_out(sid, t - .15) + f'tl.set("#{sid}-no",{{opacity:0}},0);' + pop(f"#{sid}-no", t)
    js += swap(f"{sid}a", 0, 1, t) + shake(sid, t, 3, 12)
    return h, js


def s_day3(sid, D, split=.5):
    h = L(f"{sid}-bg", F.bg_pitch(sid, night=True), 0, 0, 0)
    hh, hj = day_head(sid, 3)
    h += hh
    h += L(f"{sid}-p1", F.player(f"{sid}a", "#E53935", 9, ("think", "worried"), "down", w=520), 280, 660, 3)
    h += L(f"{sid}-zz", F.zzz(f"{sid}zz", 240), 700, 600, 5)
    # plano 2: primer plano del pie
    h += f'<div id="{sid}-g2" class="full" style="z-index:12;opacity:0">'
    h += F.bg_stadium(sid + "x", "#FFB74D", "#E65100").replace("<svg", '<svg style="position:absolute;left:0;top:0"', 1)
    h += L(f"{sid}-ft", F.foot(860), 110, 560, 3)
    h += big(f"{sid}-am", "¡AMPOLLAS!", 330, 150, "r")
    h += '</div>'
    t = D * split
    js = cam(sid, t, 1.0, 1.12, 0, -30) + hj + blink(f"#{sid}a-f0", [.6, 1.0])
    js += f'tl.fromTo("#{sid}a-head",{{rotation:0}},{{rotation:14,duration:.5,ease:"sine.inOut",yoyo:true,repeat:3}},.2);'
    for k in range(3):
        js += f'tl.fromTo("#{sid}zz-z{k}",{{opacity:0,y:30}},{{opacity:1,y:-30,duration:.5,repeat:2,repeatDelay:.1}},{.1+k*.15:.2f});'
    js += head_out(sid, t - .15) + f'tl.set("#{sid}-g2",{{opacity:1}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-ft",{{scale:.7,rotation:-6}},{{scale:1,rotation:0,duration:.4,ease:"back.out(2)"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-ft",{{x:0}},{{x:-60,duration:{max(.2,D-t-.4):.2f},ease:"sine.inOut"}},{t+.4:.2f});'
    js += pop(f"#{sid}-am", t + .15)
    return h, js


def s_day4(sid, D, split=.35):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    hh, hj = day_head(sid, 4)
    h += hh
    h += L(f"{sid}-goal", F.goal(f"{sid}g", 860), 110, 640, 3)
    for i in range(3):
        h += L(f"{sid}-b{i}", F.ball(f"{sid}b{i}", 130), 475, 1150, 4, "opacity:0")
    h += big(f"{sid}-n", f'+<span id="{sid}-num">0</span>', 300, 190, "y")
    h += big(f"{sid}-l", "GOLES", 500, 110)
    t = D * split
    js = cam(sid, D, 1.0, 1.08) + hj + head_out(sid, t - .15)
    js += f'tl.set("#{sid}-n",{{opacity:0}},0);tl.set("#{sid}-l",{{opacity:0}},0);'
    js += pop(f"#{sid}-n", t) + pop(f"#{sid}-l", t + .1) + counter(sid, f"{sid}-num", 0, 1000, t, max(.6, D - t - .4))
    for i in range(3):
        x = [-260, 0, 250][i]
        t0 = .2 + i * (D * .8 / 3)
        js += f'tl.fromTo("#{sid}-b{i}",{{x:0,y:0,scale:1.4,opacity:1}},{{x:{x},y:-360,scale:.8,duration:.45,ease:"power2.out"}},{t0:.2f});'
        js += f'tl.to("#{sid}-b{i}",{{opacity:0,duration:.1}},{t0+.7:.2f});'
        js += f'tl.fromTo("#{sid}-goal",{{scaleY:1}},{{scaleY:1.04,duration:.08,yoyo:true,repeat:1}},{t0+.45:.2f});'
    return h, js


def s_day5(sid, D, split=.5):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    hh, hj = day_head(sid, 5)
    h += hh
    h += L(f"{sid}-cr", F.crutch(130), 250, 830, 3)
    h += L(f"{sid}-p1", F.player(f"{sid}a", "#1E88E5", 7, ("worried", "surprised"), "down", pelo="rizos", w=460, extra_front=''), 280, 700, 4)
    h += L(f"{sid}-bd", F.bandage(150), 420, 760, 5)
    h += L(f"{sid}-cross", A.svg('<rect x="70" y="10" width="60" height="180" rx="10" fill="#E53935" stroke="#1d1712" stroke-width="10"/><rect x="10" y="70" width="180" height="60" rx="10" fill="#E53935" stroke="#1d1712" stroke-width="10"/><rect x="76" y="16" width="48" height="168" fill="#E53935"/>', "0 0 200 200", 200, 200), 790, 640, 5)
    h += big(f"{sid}-lg", "LIGAMENTOS<br>ROTOS", 320, 120, "r")
    t = D * split
    js = cam(sid, D, 1.0, 1.1, 0, -20) + hj + head_out(sid, t - .15)
    js += f'tl.fromTo(["#{sid}-p1","#{sid}-cr","#{sid}-bd"],{{x:-500}},{{x:0,duration:.6,ease:"power2.out"}},.1);'
    js += f'tl.fromTo("#{sid}-p1",{{rotation:0}},{{rotation:-4,duration:.3,yoyo:true,repeat:{max(1,int(D/.3))}}},.7);'
    js += pop(f"#{sid}-cross", .4) + f'tl.set("#{sid}-lg",{{opacity:0}},0);' + pop(f"#{sid}-lg", t)
    js += swap(f"{sid}a", 0, 1, t) + shake(sid, t, 3, 14)
    return h, js


def s_day6(sid, D, split=.3):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    hh, hj = day_head(sid, 6)
    h += hh
    xs = [-40, 330, 700]
    for i, x in enumerate(xs):
        h += L(f"{sid}-r{i}", F.referee(f"{sid}r{i}", ("neutral", "happy") if i != 1 else ("worried", "neutral"), "up" if i == 2 else "down", w=380), x, 760, 3 + i)
    h += big(f"{sid}-n", f'+<span id="{sid}-num">0</span>', 300, 220, "y")
    h += big(f"{sid}-l", "ÁRBITROS", 540, 120)
    t = D * split
    js = cam(sid, D, 1.0, 1.08) + hj + head_out(sid, t - .15)
    js += f'tl.set("#{sid}-n",{{opacity:0}},0);tl.set("#{sid}-l",{{opacity:0}},0);'
    js += pop(f"#{sid}-n", t) + pop(f"#{sid}-l", t + .1) + counter(sid, f"{sid}-num", 0, 30, t, max(.6, D - t - .5), False)
    for i in range(3):
        js += f'tl.fromTo("#{sid}-r{i}",{{y:600}},{{y:0,duration:.4,ease:"back.out(1.5)"}},{.15+i*.35:.2f});'
        js += swap(f"{sid}r{i}", 0, 1, t + .3 + i * .2)
    return h, js


def s_day7(sid, D, split=.6):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += '<div class="l full" style="z-index:1;background:linear-gradient(180deg,rgba(255,140,60,.55),rgba(255,140,60,0) 40%)"></div>'
    hh, hj = day_head(sid, 7)
    h += hh
    h += L(f"{sid}-ref", F.referee(f"{sid}r", ("neutral", "happy"), "up", w=400), 340, 700, 4)
    h += L(f"{sid}-p1", F.player(f"{sid}a", "#E53935", 9, ("worried", "happy"), "down", w=380), -40, 820, 3)
    h += L(f"{sid}-p2", F.player(f"{sid}b", "#1E88E5", 7, ("worried", "happy"), "down", pelo="rizos", w=380), 740, 820, 3)
    h += L(f"{sid}-p1u", F.player(f"{sid}c", "#E53935", 9, ("happy",), "up", w=380), -40, 820, 3, "opacity:0")
    h += L(f"{sid}-p2u", F.player(f"{sid}d", "#1E88E5", 7, ("happy",), "up", pelo="rizos", w=380), 740, 820, 3, "opacity:0")
    h += big(f"{sid}-f", "¡FINAL!", 560, 180, "y")
    ch, cj = confetti(sid, 30, D * split)
    h += ch
    t = D * split
    js = cam(sid, D, 1.0, 1.1, 0, -20) + hj + head_out(sid, t - .15) + cj
    js += f'tl.set("#{sid}-f",{{opacity:0}},0);' + pop(f"#{sid}-f", t) + swap(f"{sid}r", 0, 1, t)
    js += cut(sid, "p1", "p1u", t + .1) + cut(sid, "p2", "p2u", t + .1)
    js += f'tl.fromTo(["#{sid}-p1u","#{sid}-p2u"],{{y:0}},{{y:-50,duration:.2,yoyo:true,repeat:5}},{t+.15:.2f});'
    return h, js


def s_score(sid, D, split=.65):
    h = L(f"{sid}-bg", F.bg_stadium(sid), 0, 0, 0)
    h += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", f'<tspan id="{sid}-ln">0</tspan>', f'<tspan id="{sid}-rn">0</tspan>', "LOCAL", "VISITANTE", w=980, clock="168:00"), 50, 560, 5)
    h += L(f"{sid}-sg", A.sign("RÉCORD MUNDIAL", 720), 180, 330, 20)
    h += L(f"{sid}-tr", F.trophy(300), 390, 880, 6)
    t = D * split
    js = cam(sid, D, 1.0, 1.06)
    js += pop(f"#{sid}-sb", .02, .35)
    js += counter(sid, f"{sid}-ln", 0, 1797, .1, t * .55) + counter(sid, f"{sid}-rn", 0, 1830, t * .45, t * .5)
    js += f'tl.set("#{sid}-sg",{{opacity:0}},0);tl.set("#{sid}-tr",{{opacity:0}},0);'
    js += pop(f"#{sid}-sg", t) + pop(f"#{sid}-tr", t + .15)
    js += f'tl.fromTo("#{sid}-tr",{{rotation:-8}},{{rotation:8,duration:.3,yoyo:true,repeat:{max(1,int((D-t)/.3))}}},{t+.5:.2f});'
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "day1": s_day1, "day2": s_day2, "day3": s_day3, "day4": s_day4,
            "day5": s_day5, "day6": s_day6, "day7": s_day7, "score": s_score,
            "loop": lambda sid, D: s_hook(sid, D, loop=True)}

# efectos suaves (volumen ≤ 0,3); "split" = en el corte, "x.5" = fracción de la escena
SFX_AT = {"hook": [("whoosh", .1, .18), ("boing", "split", .2)], "real": [("pop", .05, .2), ("ding", "split", .2)],
          "day1": [("pop", .05, .18), ("pito", "split", .12)], "day2": [("pop", .05, .18), ("boing", "split", .2)],
          "day3": [("pop", .05, .18), ("whoosh", "split", .18)], "day4": [("pop", .05, .18), ("bubble", "split", .15)],
          "day5": [("pop", .05, .18), ("buzz", "split", .12)], "day6": [("pop", .05, .18), ("pop", "split", .2)],
          "day7": [("pop", .05, .18), ("pito", "split", .12), ("ding", "x.8", .18)],
          "score": [("bubble", .1, .15), ("ding", "split", .22)], "loop": [("whoosh", .05, .15)]}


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
