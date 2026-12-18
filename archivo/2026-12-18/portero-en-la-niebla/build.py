"""HyperFrames: Portero en la niebla (Sam Bartram) (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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



GK = "#7CB342"     # camiseta genérica del portero
MATE = "#E53935"   # compañeros (genérico)
RIVAL = "#1E88E5"  # rivales (genérico)


def hide(sel, t=0):
    return f'tl.set("{sel}",{{opacity:0}},{t:.2f});'


def out(sel, t):
    return f'tl.to("{sel}",{{opacity:0,scale:.7,duration:.15}},{t:.2f});'


def grp(sid, name, inner, show=False, z=2):
    return f'<div id="{sid}-{name}" class="full" style="z-index:{z};opacity:{1 if show else 0}">{inner}</div>'


def gk(cid, exprs=("neutral",), arms="up", w=460):
    return F.keeper(cid, exprs, arms, GK, w=w)


def fogl(sid, name, z=6, op=.85):
    return L(f"{sid}-{name}", F.fog(f"{sid}{name}", op), 0, 0, z)


def drift(sel, D, dx=120):
    return f'tl.fromTo("{sel}",{{x:{-dx//2}}},{{x:{dx//2},duration:{D:.2f},ease:"sine.inOut"}},0);'


def sway(sel, D, amp=30, per=.8, t0=0):
    n = max(1, int((D - t0) / per))
    return f'tl.fromTo("{sel}",{{x:-{amp}}},{{x:{amp},duration:{per:.2f},ease:"sine.inOut",yoyo:true,repeat:{n-1},immediateRender:false}},{t0:.2f});'


def snow(sid, n=26, D=3, seed=5):
    import random
    r = random.Random(seed)
    h, js = "", ""
    for i in range(n):
        x, s = r.randint(20, 1060), r.randint(10, 22)
        h += f'<div id="{sid}-sn{i}" class="l" style="left:{x}px;top:0;width:{s}px;height:{s}px;border-radius:50%;background:#fff;opacity:.8;z-index:5"></div>'
        js += f'tl.fromTo("#{sid}-sn{i}",{{y:{r.randint(-300,600)}}},{{y:{r.randint(1300,1900)},x:{r.randint(-60,60)},duration:{D:.2f},ease:"none"}},0);'
    return h, js


def s_hook(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    h += L(f"{sid}-k", gk(f"{sid}k", ("happy", "surprised"), "up", 460), 310, 640, 3)
    for i, x in enumerate((-40, 800, 880)):
        h += L(f"{sid}-m{i}", F.player(f"{sid}m{i}", MATE, 4 + i, ("happy",), "down", w=300, pelo=["corto", "rizos", "corto"][i]), x, 700 + (i // 2) * 60, 4 - i // 2)
    h += big(f"{sid}-q1", "¿Y SI ERES<br>PORTERO?", 300, 120)
    h += big(f"{sid}-q2", "¿Y TODOS<br>SE VAN?", 300, 130, "r")
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-q1", .02, .3) + hide(f"#{sid}-q2")
    js += sway(f"#{sid}-k", t, 25, .6)
    for i in range(3):
        js += f'tl.to("#{sid}-m{i}",{{x:{1300 if i != 0 else -700},duration:.7,ease:"power2.in"}},{t + i * .12:.2f});'
        js += f'tl.fromTo("#{sid}-m{i}",{{y:0}},{{y:-30,duration:.12,yoyo:true,repeat:5}},{t + i * .12:.2f});'
    js += out(f"#{sid}-q1", t - .12) + pop(f"#{sid}-q2", t) + swap(f"{sid}k", 0, 1, t + .3)
    return h, js


def s_real(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#1E3A8A", "#0B1437"), 0, 0, 0)
    sh, sjs = snow(sid, 26, D)
    h += sh
    h += big(f"{sid}-n", "SAM<br>BARTRAM", 300, 150, "y")
    h += L(f"{sid}-sg", A.sign("NAVIDAD 1937", 760), 160, 330, 21)
    h += L(f"{sid}-k", gk(f"{sid}k", ("smug", "happy"), "hips", 480), 300, 690, 3)
    js = cam(sid, D, 1.0, 1.1, 0, -20) + sjs + pop(f"#{sid}-n", .02, .3)
    js += f'tl.fromTo("#{sid}-k",{{y:500}},{{y:0,duration:.45,ease:"back.out(1.6)"}},.05);'
    js += hide(f"#{sid}-sg") + out(f"#{sid}-n", t - .12) + pop(f"#{sid}-sg", t) + swap(f"{sid}k", 0, 1, t)
    js += blink(f"#{sid}k-f1", [t + .5])
    return h, js


def s_match(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "0", "0", "CHELSEA", "CHARLTON", 860), 110, 300, 20)
    g1 += L(f"{sid}-p1", F.player(f"{sid}p1", RIVAL, 9, ("smug",), "hips", w=380), 20, 720, 3)
    g1 += L(f"{sid}-p2", F.player(f"{sid}p2", MATE, 8, ("smug",), "hips", w=380, pelo="rizos"), 680, 720, 3)
    g1 += L(f"{sid}-ball", F.ball(f"{sid}bl", 130), 475, 1150, 4)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    g2 += big(f"{sid}-po", "PORTERO DEL<br>CHARLTON", 300, 110, "y")
    g2 += L(f"{sid}-k", gk(f"{sid}k", ("smug",), "up", 480), 300, 640, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08) + pop(f"#{sid}-sb", .02, .35)
    js += f'tl.fromTo("#{sid}-p1",{{x:-400}},{{x:0,duration:.35,ease:"power2.out"}},.05);'
    js += f'tl.fromTo("#{sid}-p2",{{x:400}},{{x:0,duration:.35,ease:"power2.out"}},.1);'
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:360,svgOrigin:"100 100",duration:{D:.2f},ease:"none"}},0);'
    js += cut(sid, "g1", "g2", t) + hide(f"#{sid}-po") + pop(f"#{sid}-po", t + .05)
    js += f'tl.fromTo("#{sid}-k",{{y:300}},{{y:0,duration:.35,ease:"back.out(1.6)"}},{t:.2f});'
    js += sway(f"#{sid}-k", D, 25, .6, t + .4)
    return h, js


def s_fog(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-p1", F.player(f"{sid}p1", RIVAL, 9, ("neutral", "surprised"), "down", w=360), 40, 760, 3)
    h += L(f"{sid}-p2", F.player(f"{sid}p2", MATE, 8, ("neutral", "worried"), "down", w=360, pelo="rizos"), 680, 760, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 140), 470, 1130, 4)
    h += fogl(sid, "fa", 6, .8) + fogl(sid, "fb", 7, .7)
    h += big(f"{sid}-ni", "NIEBLA", 330, 170)
    h += big(f"{sid}-qb", "¿Y EL<br>BALÓN?", 300, 140, "y")
    js = cam(sid, D, 1.0, 1.12, 0, -20) + pop(f"#{sid}-ni", .05, .35)
    js += f'tl.fromTo("#{sid}-fa",{{opacity:0,x:-300}},{{opacity:1,x:0,duration:{t:.2f},ease:"power1.out"}},0);'
    js += f'tl.fromTo("#{sid}-fb",{{opacity:0,x:300}},{{opacity:1,x:-60,duration:{D:.2f},ease:"power1.inOut"}},.2);'
    js += f'tl.fromTo("#{sid}-ball",{{x:-160}},{{x:160,duration:.5,ease:"sine.inOut",yoyo:true,repeat:{max(1,int(t/.5))}}},0);'
    js += f'tl.to("#{sid}-ball",{{opacity:0,duration:.3}},{t:.2f});'
    js += out(f"#{sid}-ni", t - .12) + hide(f"#{sid}-qb") + pop(f"#{sid}-qb", t)
    js += swap(f"{sid}p1", 0, 1, t) + swap(f"{sid}p2", 0, 1, t)
    return h, js


def s_stop(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "1", "1", "CHELSEA", "CHARLTON", 860, clock="61'"), 110, 300, 20)
    h += L(f"{sid}-ref", F.referee(f"{sid}r", ("neutral", "surprised"), "up", w=480), 300, 690, 3)
    h += L(f"{sid}-wh", F.whistle(120), 520, 900, 4)
    h += fogl(sid, "fa", 2, .85) + fogl(sid, "fv", 6, .3)
    h += big(f"{sid}-su", "¡PARTIDO<br>SUSPENDIDO!", 300, 120, "r")
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-sb", .02, .35) + drift(f"#{sid}-fa", D, 160)
    js += f'tl.fromTo("#{sid}-wh",{{rotation:-8}},{{rotation:8,duration:.12,yoyo:true,repeat:5}},{t:.2f});'
    js += out(f"#{sid}-sb", t - .12) + hide(f"#{sid}-su") + pop(f"#{sid}-su", t) + swap(f"{sid}r", 0, 1, t) + shake(sid, t, 3, 14)
    return h, js


def s_alone(sid, D, split=.35):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += L(f"{sid}-goal1", F.goal(f"{sid}g1", 900), 90, 560, 1)
    g1 += L(f"{sid}-k1", gk(f"{sid}k1", ("neutral",), "up", 460), 310, 640, 3)
    g1 += fogl(sid, "fa", 2, .9) + fogl(sid, "fv", 6, .3)
    g1 += big(f"{sid}-ne", "NO SE<br>ENTERÓ", 300, 150, "y")
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += L(f"{sid}-goal2", F.goal(f"{sid}g2", 900), 90, 560, 1)
    g2 += L(f"{sid}-k2", gk(f"{sid}k2", ("think", "happy"), "up", 480), 300, 640, 3)
    g2 += fogl(sid, "fb", 2, .9) + fogl(sid, "fw", 6, .25)
    g2 += L(f"{sid}-sg", A.sign("ATENTO", 520), 280, 330, 21)
    g2 += big(f"{sid}-at", "«¡ESTAMOS<br>ATACANDO!»", 300, 120, "y")
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-ne", .02, .3) + drift(f"#{sid}-fa", D, 160) + drift(f"#{sid}-fb", D, -160)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-sg", t + .02) + sway(f"#{sid}-k2", D, 30, .5, t)
    tb = t + (D - t) * .5
    js += hide(f"#{sid}-at") + out(f"#{sid}-sg", tb - .12) + pop(f"#{sid}-at", tb) + swap(f"{sid}k2", 0, 1, tb)
    return h, js


def s_time(sid, D, split=.7, b=.4):
    t, tb = D * split, D * b
    h = L(f"{sid}-bg", F.bg_pitch(sid, night=True), 0, 0, 0)
    h += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    h += L(f"{sid}-k", gk(f"{sid}k", ("neutral", "worried"), "up", 460), 310, 640, 3)
    h += fogl(sid, "fa", 2, .9) + fogl(sid, "fv", 6, .35)
    h += big(f"{sid}-m5", "5 MIN", 330, 190)
    h += big(f"{sid}-m10", "10 MIN", 330, 190)
    h += big(f"{sid}-m15", "¡15 MIN!", 330, 190, "y")
    h += big(f"{sid}-na", "Y NADIE<br>VUELVE", 560, 100, "", 21)
    js = cam(sid, D, 1.0, 1.15, 0, -30) + drift(f"#{sid}-fa", D, 200) + pop(f"#{sid}-m5", .02, .3)
    js += hide(f"#{sid}-m10") + hide(f"#{sid}-m15") + hide(f"#{sid}-na")
    js += out(f"#{sid}-m5", tb - .1) + pop(f"#{sid}-m10", tb, .3) + out(f"#{sid}-m10", t - .1) + pop(f"#{sid}-m15", t, .3)
    js += pop(f"#{sid}-na", t + .5, .3) + swap(f"{sid}k", 0, 1, t)
    js += f'tl.fromTo("#{sid}-k",{{x:-6}},{{x:6,duration:.05,yoyo:true,repeat:{max(1,int((D-t)/.05))},ease:"none",immediateRender:false}},{t:.2f});'
    return h, js


def s_police(sid, D, split=.55):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid, night=True), 0, 0, 0)
    h += L(f"{sid}-k", gk(f"{sid}k", ("neutral", "surprised"), "up", 420), 20, 720, 3)
    h += L(f"{sid}-po", F.police(f"{sid}p", ("neutral", "surprised"), "point", w=460), 560, 680, 4)
    h += fogl(sid, "fa", 2, .85) + fogl(sid, "fv", 6, .35)
    h += big(f"{sid}-un", "¡UN<br>POLICÍA!", 300, 150, "y")
    h += big(f"{sid}-qh", "¿QUÉ HACE<br>USTED AQUÍ?", 300, 120)
    js = cam(sid, D, 1.0, 1.08) + drift(f"#{sid}-fa", D, 200)
    js += f'tl.fromTo("#{sid}-po",{{opacity:0,x:200,scale:.9}},{{opacity:1,x:0,scale:1,duration:{max(.4,t-.2):.2f},ease:"power1.out"}},0);'
    js += f'tl.to("#{sid}-fa",{{opacity:.45,duration:.5}},{t-.3:.2f});'
    js += pop(f"#{sid}-un", .25, .3) + hide(f"#{sid}-qh") + out(f"#{sid}-un", t - .12) + pop(f"#{sid}-qh", t)
    js += swap(f"{sid}k", 0, 1, t + .1) + swap(f"{sid}p", 0, 1, t)
    js += f'tl.fromTo("#{sid}-k",{{y:0}},{{y:-50,duration:.15,yoyo:true,repeat:1}},{t+.1:.2f});'
    return h, js


def locker_room():
    lk = "".join(f'<rect x="{x}" y="380" width="170" height="560" rx="10" fill="#90A4AE" stroke="#1d1712" stroke-width="10"/>'
                 f'<path d="M{x+30} 430 h110 M{x+30} 460 h110 M{x+30} 490 h110" stroke="#607D8B" stroke-width="8"/>'
                 f'<circle cx="{x+140}" cy="640" r="10" fill="#37474F"/>' for x in range(20, 1080, 180))
    inner = ('<rect width="1080" height="1920" fill="#FFE0B2"/>' + lk +
             '<rect y="940" width="1080" height="980" fill="#BCAAA4"/>'
             + "".join(f'<path d="M0 {y} H1080" stroke="#A1887F" stroke-width="6"/>' for y in range(1040, 1920, 100))
             + '<rect x="0" y="1150" width="1080" height="44" rx="10" fill="#8D6E63" stroke="#1d1712" stroke-width="10"/>')
    return A.svg(inner, "0 0 1080 1920", 1080, 1920)


def s_vest(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", locker_room(), 0, 0, 0)
    h += L(f"{sid}-sg", A.sign("VESTUARIO", 600), 240, 300, 20)
    towel = '<path d="M140 330 q60 60 120 0 l10 40 q-70 50 -140 0z" fill="#fff" stroke="#1d1712" stroke-width="7"/>'
    for i, (x, pel) in enumerate(((-30, "corto"), (760, "rizos"))):
        h += L(f"{sid}-m{i}", F.player(f"{sid}m{i}", MATE, None, ("neutral", "happy"), "up" if i else "hips", w=340, pelo=pel, extra_front=towel), x, 700, 2)
    h += L(f"{sid}-k", gk(f"{sid}k", ("worried",), "down", 440), 320, 720, 4)
    h += big(f"{sid}-ja", "¡JA, JA, JA!", 320, 150, "y")
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-sg", .02)
    js += f'tl.fromTo("#{sid}-k",{{x:-500}},{{x:0,duration:.4,ease:"power2.out"}},.05);'
    js += out(f"#{sid}-sg", t - .12) + hide(f"#{sid}-ja") + pop(f"#{sid}-ja", t)
    for i in range(2):
        js += swap(f"{sid}m{i}", 0, 1, t)
        js += f'tl.fromTo("#{sid}m{i}-head",{{rotation:-8}},{{rotation:8,duration:.12,yoyo:true,repeat:{max(1,int((D-t)/.12))},immediateRender:false}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-ja",{{rotation:-3}},{{rotation:3,duration:.1,yoyo:true,repeat:{max(1,int((D-t)/.1)-3)},immediateRender:false}},{t+.4:.2f});'
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    h += L(f"{sid}-k", gk(f"{sid}k", ("think", "smug"), "up", 460), 310, 640, 3)
    h += fogl(sid, "fa", 2, .8) + fogl(sid, "fv", 6, .2)
    h += big(f"{sid}-q", "¿TE HABRÍAS<br>QUEDADO?", 280, 120, "y")
    h += L(f"{sid}-si", A.sign("SÍ", 260, wood=False), 140, 540, 21)
    h += L(f"{sid}-no", A.sign("NO", 260, wood=False), 680, 540, 21)
    js = cam(sid, D, 1.12, 1.0) + pop(f"#{sid}-q", .02) + drift(f"#{sid}-fa", D, 160)
    js += pop(f"#{sid}-si", D * .5) + pop(f"#{sid}-no", D * .5 + .25)
    js += swap(f"{sid}k", 0, 1, D * .5) + sway(f"#{sid}-k", D, 25, .6)
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "match": s_match, "fog": s_fog, "stop": s_stop, "alone": s_alone,
            "time": s_time, "police": s_police, "vest": s_vest, "loop": s_loop}

# efectos suaves (volumen ≤ 0,3)
SFX_AT = {"hook": [("whoosh", .05, .15), ("whoosh", "split", .15)], "real": [("pop", .05, .18), ("ding", "split", .18)],
          "match": [("pop", .05, .18), ("whoosh", "split", .15)], "fog": [("whoosh", .05, .12), ("boing", "split", .15)],
          "stop": [("pito", "split", .12)], "alone": [("pop", .05, .15), ("whoosh", "split", .12)],
          "time": [("pop", .05, .15), ("pop", "b", .15), ("ding", "split", .18)],
          "police": [("whoosh", .1, .12), ("buzz", "split", .1)], "vest": [("pop", .05, .15), ("bubble", "split", .15)],
          "loop": [("whoosh", .05, .12), ("pop", "x.5", .15)]}


def sfx_list():
    out = []
    for sc in T["scenes"]:
        sid, kind, s, d = sc[:4]
        kw = sc[4] if len(sc) > 4 else {}
        for name, at, vol in SFX_AT.get(kind, []):
            if at in ("split", "b"):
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
