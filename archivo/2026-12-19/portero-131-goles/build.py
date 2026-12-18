"""HyperFrames: El portero de los 131 goles (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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
        js += f'tl.fromTo("#{sid}-cf{i}",{{y:-200,rotation:0,opacity:1}},{{y:{r.randint(700,1300)},opacity:1,x:{r.randint(-120,120)},rotation:{r.randint(-540,540)},duration:{r.uniform(1.4,2.4):.2f},ease:"power1.in"}},{t+r.uniform(0,.6):.2f});'
    return h, js





def hide(sel, t=0):
    return f'tl.set("{sel}",{{opacity:0}},{t:.2f});'


def out(sel, t):
    return f'tl.to("{sel}",{{opacity:0,scale:.7,duration:.15}},{t:.2f});'


def grp(sid, name, inner, show=False, z=2):
    return f'<div id="{sid}-{name}" class="full" style="z-index:{z};opacity:{1 if show else 0}">{inner}</div>'


def sway(sel, D, amp=30, per=.8, t0=0):
    n = max(1, int((D - t0) / per))
    return f'tl.fromTo("{sel}",{{x:-{amp}}},{{x:{amp},duration:{per:.2f},ease:"sine.inOut",yoyo:true,repeat:{n-1},immediateRender:false}},{t0:.2f});'


def jump(sel, t, n=3, h=40):
    return f'tl.fromTo("{sel}",{{y:0}},{{y:-{h},duration:.16,ease:"power1.out",yoyo:true,repeat:{n*2-1},immediateRender:false}},{t:.2f});'


def card_up(sel, t):
    """tarjeta roja que sube desde abajo y se queda"""
    return f'tl.fromTo("{sel}",{{y:200,rotation:-25,opacity:0}},{{y:0,rotation:8,opacity:1,duration:.3,ease:"back.out(2.5)"}},{t:.2f});'


def waves(sid, cid, t0, D):
    js = ""
    for i in range(3):
        js += (f'tl.fromTo("#{cid}-w",{{scale:.8}},{{scale:1.12,duration:.12,yoyo:true,repeat:{max(1,int((D-t0)/.12))},ease:"none",immediateRender:false}},{t0:.2f});' if i == 0 else "")
    return js


def plate(sid, name, x, y, w, h, z=19):
    return f'<div id="{sid}-{name}" class="l" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:30px;background:rgba(0,0,0,.5);z-index:{z}"></div>'



def setv(sel, v, t):
    return f'tl.set("{sel}",{{textContent:"{v}"}},{t:.2f});'


def pulse(sel, t0, D, per=.3, s0=.92, s1=1.08):
    n = max(1, int((D - t0) / per))
    return f'tl.fromTo("{sel}",{{scale:{s0}}},{{scale:{s1},duration:{per:.2f},yoyo:true,repeat:{n},ease:"sine.inOut",immediateRender:false}},{t0:.2f});'


def lean(sel, D, deg=4, per=.25, t0=0):
    return f'tl.fromTo("{sel}",{{rotation:-{deg}}},{{rotation:{deg},duration:{per:.2f},yoyo:true,repeat:{max(1,int((D-t0)/per))},immediateRender:false}},{t0:.2f});'


KEEP = "#FB8C00"   # portero (naranja genérico)
RIV = "#1E88E5"    # rivales/delanteros (azul genérico)
DEL = "#8E24AA"


def kp(cid, exprs=("neutral",), arms="down", w=360):
    return F.keeper(cid, exprs, arms, KEEP, w)


def s_hook(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid + "a"), 0, 0, 0)
    h += plate(sid, "pl", 60, 150, 960, 360)
    h += big(f"{sid}-q", "UN PORTERO", 170, 112)
    h += big(f"{sid}-n", "131 GOLES", 300, 170, "y")
    h += L(f"{sid}-k", kp(f"{sid}k", ("smug", "happy"), "hold", 380), 350, 690, 4)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 130), 540, 920, 5)
    h += L(f"{sid}-d1", F.player(f"{sid}d1", RIV, 9, ("neutral", "worried"), "hips", w=300), -10, 760, 3)
    h += L(f"{sid}-d2", F.player(f"{sid}d2", DEL, 11, ("neutral", "worried"), "hips", w=300, pelo="rizos"), 790, 760, 3)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-q", .02, .2) + pop(f"#{sid}-n", .02, .25)
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:540,svgOrigin:"100 100",duration:{D:.2f},ease:"none"}},0);'
    js += pulse(f"#{sid}-n", .3, t, .3, 1, 1.06)
    js += setv(f"#{sid}-q", "MÁS QUE MUCHOS", t) + f'tl.set("#{sid}-q",{{fontSize:92}},{t:.2f});' + setv(f"#{sid}-n", "DELANTEROS", t)
    js += f'tl.set("#{sid}-n",{{fontSize:140}},{t:.2f});' + pop(f"#{sid}-n", t, .2)
    js += swap(f"{sid}k", 0, 1, t) + swap(f"{sid}d1", 0, 1, t) + swap(f"{sid}d2", 0, 1, t) + jump(f"#{sid}-k", t, 2, 40)
    return h, js


def s_real(sid, D, split=.3):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#1565C0", "#0B1437"), 0, 0, 0)
    g1 += big(f"{sid}-e", "¡EXISTE!", 260, 180, "y")
    g1 += L(f"{sid}-k1", kp(f"{sid}k1", ("surprised",), "up", 400), 340, 640, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 60, 150, 960, 400)
    g2 += big(f"{sid}-n", "ROGÉRIO CENI", 170, 110, "y")
    g2 += big(f"{sid}-c", "SÃO PAULO", 300, 96)
    g2 += big(f"{sid}-b", "BRASIL", 410, 90)
    g2 += L(f"{sid}-k2", kp(f"{sid}k2", ("smug",), "hips", 380), 350, 690, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-e", .02, .25) + shake(sid, .05, 2, 10)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-n", t + .02, .25) + pop(f"#{sid}-c", t + 1.0, .2) + pop(f"#{sid}-b", t + 1.5, .2) + setv(f"#{sid}-b", "+20 AÑOS", D * .82) + pop(f"#{sid}-b", D * .82, .2)
    js += f'tl.fromTo("#{sid}-k2",{{x:-400}},{{x:0,duration:.35,ease:"power2.out"}},{t:.2f});'
    return h, js


def s_count(sid, D, split=.6):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#FFB300", "#E65100"), 0, 0, 0)
    g1 += big(f"{sid}-l", "GOLES:", 170, 120)
    g1 += big(f"{sid}-c", '<span id="' + sid + '-num">0</span>', 290, 260, "y")
    g1 += L(f"{sid}-bl", F.ball(f"{sid}bl", 300), 390, 680, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 60, 150, 960, 330)
    g2 += big(f"{sid}-s", "¡SIENDO", 170, 120)
    g2 += big(f"{sid}-p", "PORTERO!", 300, 140, "y")
    g2 += L(f"{sid}-gl", F.goal(f"{sid}gl", 760), 160, 560, 1)
    g2 += L(f"{sid}-k", kp(f"{sid}k", ("happy",), "up", 360), 360, 700, 3)
    cf_h, cf_js = confetti(sid, 22, .2)
    g1 += cf_h
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-l", .02, .2) + pop(f"#{sid}-bl", .05, .3)
    js += counter(sid, f"{sid}-num", 0, 131, .1, max(.5, t - .5), fmt=False) + cf_js
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:720,svgOrigin:"100 100",duration:{t:.2f},ease:"none"}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-s", t + .02, .2) + pop(f"#{sid}-p", t + .15, .25) + jump(f"#{sid}-k", t + .2, 3, 34)
    return h, js


def s_how(sid, D, split=.3, b=.75):
    t, tb = D * split, D * b
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#4A148C", "#1A0033"), 0, 0, 0)
    g1 += big(f"{sid}-q", "¿CÓMO?", 260, 190, "y")
    g1 += L(f"{sid}-k1", kp(f"{sid}k1", ("think",), "chin", 400), 340, 640, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 160, 150, 760, 200)
    g2 += big(f"{sid}-f", "FALTAS", 165, 140, "y")
    g2 += L(f"{sid}-gl", F.goal(f"{sid}gl", 760), 160, 400, 1)
    g2 += L(f"{sid}-w1", F.player(f"{sid}w1", RIV, 4, ("worried",), "hold", w=230), 560, 600, 2)
    g2 += L(f"{sid}-w2", F.player(f"{sid}w2", RIV, 5, ("worried",), "hold", w=230, pelo="rizos"), 720, 600, 2)
    g2 += L(f"{sid}-k2", kp(f"{sid}k2", ("smug",), "hips", 340), 40, 720, 3)
    g2 += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 300, 950, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-q", .02, .25) + lean(f"#{sid}-k1", t, 4, .3)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-f", t + .02, .25)
    # falta: el balón va a la escuadra izquierda libre (x≈230, top≈450)
    js += f'tl.fromTo("#{sid}-ball",{{x:0,y:0,scale:1}},{{x:{230-300},y:{450-950},scale:.6,duration:.5,ease:"power2.in",immediateRender:false}},{t+.4:.2f});'
    js += f'tl.set("#{sid}-ball",{{x:0,y:0,scale:1}},{tb:.2f});'
    js += setv(f"#{sid}-f", "Y PENALTIS", tb) + pop(f"#{sid}-f", tb, .2) + hide(f"#{sid}-w1", tb) + hide(f"#{sid}-w2", tb)
    js += f'tl.fromTo("#{sid}-ball",{{x:0,y:0,scale:1}},{{x:{720-300},y:{450-950},scale:.6,duration:.4,ease:"power2.in",immediateRender:false}},{tb+.25:.2f});'
    return h, js


def s_run(sid, D, split=.4, b=.85):
    t, tb = D * split, D * b
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += L(f"{sid}-gl", F.goal(f"{sid}gl", 900), 90, 380, 1)
    g1 += plate(sid, "pl", 160, 150, 760, 190)
    g1 += big(f"{sid}-s", "SALE...", 160, 140, "y")
    g1 += L(f"{sid}-k1", kp(f"{sid}k1", ("smug",), "down", 360), 360, 700, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl2", 60, 150, 960, 330)
    g2 += big(f"{sid}-t", "TODO", 165, 130)
    g2 += big(f"{sid}-c", "EL CAMPO", 290, 140, "y")
    g2 += L(f"{sid}-k2", kp(f"{sid}k2", ("happy",), "point", 340), 360, 720, 3)
    g2 += L(f"{sid}-ball", F.ball(f"{sid}bl", 120), 680, 940, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-s", .02, .2)
    js += f'tl.fromTo("#{sid}-k1",{{y:0,scale:1}},{{y:60,scale:1.12,duration:{t:.2f},ease:"sine.in"}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-t", t + .02, .2) + pop(f"#{sid}-c", t + .15, .25)
    js += f'tl.fromTo("#{sid}-k2",{{x:-320}},{{x:0,duration:{max(.3,tb-t):.2f},ease:"none"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-ball",{{x:-320}},{{x:0,duration:{max(.3,tb-t):.2f},ease:"none"}},{t:.2f});'
    js += jump(f"#{sid}-k2", t, max(1, int((tb - t) / .32)), 20)
    js += setv(f"#{sid}-t", "¡Y CHUTA!", tb) + hide(f"#{sid}-c", tb) + pop(f"#{sid}-t", tb, .2)
    js += f'tl.to("#{sid}-ball",{{x:300,y:-560,scale:.5,duration:.4,ease:"power2.out"}},{tb+.05:.2f});'
    return h, js


def s_risk(sid, D, split=.35):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#37474F", "#111"), 0, 0, 0)
    g1 += big(f"{sid}-f", "SI FALLABA...", 230, 120, "r")
    g1 += L(f"{sid}-k1", kp(f"{sid}k1", ("worried",), "ears", 380), 350, 650, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 60, 150, 960, 330)
    g2 += big(f"{sid}-a", "¡A CORRER", 165, 130, "y")
    g2 += big(f"{sid}-p", "A SU PORTERÍA!", 300, 96)
    g2 += L(f"{sid}-gl", F.goal(f"{sid}gl", 420), 20, 560, 1)
    g2 += L(f"{sid}-k2", kp(f"{sid}k2", ("worried",), "up", 330), 650, 720, 3)
    g2 += L(f"{sid}-d", F.player(f"{sid}d", RIV, 9, ("happy",), "up", w=240), 820, 640, 2)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-f", .02, .25) + shake(sid, .1, 3, 12)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-a", t + .02, .2) + pop(f"#{sid}-p", t + .2, .2)
    js += f'tl.fromTo("#{sid}-k2",{{x:0}},{{x:-260,duration:{max(.4,D-t):.2f},ease:"none"}},{t:.2f});'
    js += jump(f"#{sid}-k2", t, max(1, int((D - t) / .3)), 22) + jump(f"#{sid}-d", t + .2, 3, 30)
    return h, js


def s_record(sid, D):
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#FFB300", "#E65100"), 0, 0, 0)
    h += big(f"{sid}-a", "EL PORTERO", 160, 110)
    h += big(f"{sid}-b", "MÁS GOLEADOR", 280, 110, "y")
    h += big(f"{sid}-c", "DE LA HISTORIA", 400, 84)
    h += L(f"{sid}-tr", F.trophy(260), 90, 620, 2)
    h += L(f"{sid}-k", kp(f"{sid}k", ("happy",), "up", 380), 440, 660, 3)
    cf_h, cf_js = confetti(sid, 26, .1, 7)
    h += cf_h
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-a", .02, .2) + pop(f"#{sid}-b", .2, .25) + pop(f"#{sid}-c", .45, .2)
    js += pop(f"#{sid}-tr", .1, .3) + cf_js + jump(f"#{sid}-k", .3, 3, 30)
    js += f'tl.fromTo("#{sid}-tr",{{rotation:-6}},{{rotation:6,duration:.25,yoyo:true,repeat:{max(1,int(D/.25))},immediateRender:false}},.4);'
    return h, js


def s_club(sid, D, split=.6):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#1565C0", "#0B1437"), 0, 0, 0)
    g1 += big(f"{sid}-n", '+<span id="' + sid + '-num">0</span>', 170, 220, "y")
    g1 += big(f"{sid}-p", "PARTIDOS", 400, 120)
    g1 += L(f"{sid}-k1", kp(f"{sid}k1", ("smug",), "hips", 360), 360, 700, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 60, 150, 960, 330)
    g2 += big(f"{sid}-m", "CON EL", 165, 120)
    g2 += big(f"{sid}-c", "MISMO CLUB", 290, 130, "y")
    g2 += L(f"{sid}-k2", kp(f"{sid}k2", ("happy",), "point", 360), 360, 700, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-p", .1, .2)
    js += counter(sid, f"{sid}-num", 0, 1000, .05, max(.4, t - .4)) + pulse(f"#{sid}-n", t - .3, t, .15, 1, 1.06)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-m", t + .02, .2) + pop(f"#{sid}-c", t + .12, .25)
    return h, js


def s_loop(sid, D, split=.35):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#B71C1C", "#2A0505"), 0, 0, 0)
    g1 += big(f"{sid}-c", "¡UN CRACK!", 250, 170, "y")
    g1 += L(f"{sid}-k1", kp(f"{sid}k1", ("happy",), "up", 400), 340, 640, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 60, 150, 960, 330)
    g2 += big(f"{sid}-q", "¿LE DEJARÍAS", 165, 110)
    g2 += big(f"{sid}-p", "TIRAR?", 290, 150, "y")
    g2 += L(f"{sid}-k2", kp(f"{sid}k2", ("think", "smug"), "hold", 380), 350, 690, 3)
    g2 += L(f"{sid}-ball", F.ball(f"{sid}bl", 130), 540, 920, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-c", .02, .25) + jump(f"#{sid}-k1", .1, 2, 30)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-q", t + .02, .2) + pop(f"#{sid}-p", t + .15, .25)
    js += swap(f"{sid}k2", 0, 1, t + (D - t) * .5)
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:360,svgOrigin:"100 100",duration:{D:.2f},ease:"none"}},0);'
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "count": s_count, "how": s_how, "run": s_run,
            "risk": s_risk, "record": s_record, "club": s_club, "loop": s_loop}

SFX_AT = {"hook": [("pito", .02, .12), ("boing", "split", .15)], "real": [("pop", .05, .15), ("whoosh", "split", .15)],
          "count": [("ding", .1, .12), ("ding", "split", .15)], "how": [("pop", .05, .12), ("whoosh", "split", .12), ("whoosh", "b", .12)],
          "run": [("whoosh", "split", .12), ("boing", "b", .15)], "risk": [("buzz", .1, .12), ("whoosh", "split", .12)],
          "record": [("ding", .05, .15)], "club": [("pop", .05, .12), ("ding", "split", .12)], "loop": [("pop", .05, .15)]}

def sfx_list():
    out = []
    for sc in T["scenes"]:
        sid, kind, s, d = sc[:4]
        kw = sc[4] if len(sc) > 4 else {}
        for name, at, vol in SFX_AT.get(kind, []):
            if at in ("split", "a", "b"):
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
