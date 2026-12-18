"""HyperFrames: La tanda de 56 penaltis (Israel 2024) (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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


DIM = "#FB8C00"    # Dimona (genérico, naranja)
SHI = "#1E88E5"    # Shimshon (genérico, azul)
GK_D = "#FB8C00"
GK_S = "#7CB342"


def spin(ball, D, t0=0, turns=2):
    return f'tl.fromTo("#{ball}-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:{360*turns},svgOrigin:"100 100",duration:{max(.1,D-t0):.2f},ease:"none"}},{t0:.2f});'


def pen_scene(sid, shirt=GK_D, keeper_x=390):
    """portería + portero + balón en el punto de penalti (fondo de césped)"""
    h = L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    h += L(f"{sid}-k", F.keeper(f"{sid}k", ("neutral", "surprised"), "up", shirt=shirt, w=300), keeper_x, 610, 2)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 485, 1110, 4)
    return h


CORN = [(170, 640), (800, 640), (480, 600), (800, 820), (170, 820)]


def shots(sid, t0, t1, per=.55, start=0):
    """penaltis en bucle: el balón va a una escuadra y el portero se tira al lado contrario"""
    js, t, k = "", t0, start
    while t + per <= t1 + .01:
        tx, ty = CORN[k % len(CORN)]
        dx, dy = tx - 485, ty - 1110
        js += f'tl.fromTo("#{sid}-ball",{{x:0,y:0,scale:1}},{{x:{dx},y:{dy},scale:.55,duration:{per*.45:.2f},ease:"power2.out",immediateRender:false}},{t:.2f});'
        kx = -140 if tx > 480 else 140
        js += f'tl.fromTo("#{sid}-k",{{x:0,rotation:0}},{{x:{kx},rotation:{-25 if kx < 0 else 25},duration:{per*.4:.2f},ease:"power2.out",immediateRender:false}},{t+.03:.2f});'
        js += f'tl.set("#{sid}-ball",{{x:0,y:0,scale:1}},{t+per-.02:.2f});tl.set("#{sid}-k",{{x:0,rotation:0}},{t+per-.02:.2f});'
        t += per
        k += 1
    return js


def s_hook(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += plate(sid, "pl", 90, 150, 900, 360)
    h += big(f"{sid}-n", "56", 150, 200, "y")
    h += big(f"{sid}-q", "PENALTIS", 350, 130)
    h += pen_scene(sid)
    h += big(f"{sid}-sf", "¡SIN FIN!", 380, 150, "r")
    js = cam(sid, D, 1.0, 1.08, 0, -10) + hide(f"#{sid}-sf") + shots(sid, .05, D, .5)
    js += out(f"#{sid}-q", t - .1) + pop(f"#{sid}-sf", t, .25) + swap(f"{sid}k", 0, 1, t)
    return h, js


def s_real(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#1565C0", "#0B1437"), 0, 0, 0)
    g1 += big(f"{sid}-m", "ISRAEL", 230, 170, "y")
    g1 += big(f"{sid}-y", "2024", 420, 190)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", DIM, 10, ("smug",), "hips", w=380), 350, 700, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#37474F", "#111"), 0, 0, 0)
    g2 += big(f"{sid}-vs", "VS", 200, 130, "y")
    g2 += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "0", "0", "DIMONA", "SHIMSHON", 860), 110, 360, 5)
    g2 += L(f"{sid}-p2", F.player(f"{sid}p2", DIM, 10, ("smug",), "hips", w=330), 40, 720, 3)
    g2 += L(f"{sid}-p3", F.player(f"{sid}p3", SHI, 7, ("neutral",), "hips", w=330, pelo="rizos"), 710, 720, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-m", .02, .3) + pop(f"#{sid}-y", .25, .3)
    js += f'tl.fromTo("#{sid}-p",{{x:420}},{{x:0,duration:.35,ease:"power2.out"}},.05);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-vs", t + .02, .25) + pop(f"#{sid}-sb", t + .1, .3)
    js += f'tl.fromTo("#{sid}-p2",{{x:-300}},{{x:0,duration:.3,ease:"power2.out"}},{t+.1:.2f});'
    js += f'tl.fromTo("#{sid}-p3",{{x:300}},{{x:0,duration:.3,ease:"power2.out"}},{t+.2:.2f});'
    return h, js


def s_tied(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#4A148C", "#1A0033"), 0, 0, 0)
    g1 += big(f"{sid}-pr", "PRÓRROGA", 190, 130, "y")
    g1 += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "2", "2", "DIMONA", "SHIMSHON", 860), 110, 380, 5)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", DIM, 10, ("worried",), "down", w=330), 40, 720, 3)
    g1 += L(f"{sid}-p2", F.player(f"{sid}p2", SHI, 7, ("worried",), "down", w=330, pelo="rizos"), 710, 720, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 120, 180, 840, 230)
    g2 += big(f"{sid}-pe", "¡PENALTIS!", 200, 140, "y")
    g2 += pen_scene(sid)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-pr", .02, .25) + pop(f"#{sid}-sb", .1, .3)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-pe", t + .02, .25) + shake(sid, t + .05, 3, 12)
    js += f'tl.fromTo("#{sid}-k",{{x:-30}},{{x:30,duration:.25,yoyo:true,repeat:{max(1,int((D-t)/.25))},ease:"sine.inOut",immediateRender:false}},{t:.2f});'
    return h, js


def s_keep(sid, D, split=.7):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += plate(sid, "pl", 110, 170, 860, 250)
    h += big(f"{sid}-n", 'TIROS: <span id="' + sid + '-num">0</span>', 200, 150, "y")
    h += big(f"{sid}-e", "¡EMPATE!", 200, 160, "r")
    h += pen_scene(sid)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-n", .02, .25) + hide(f"#{sid}-e")
    js += counter(sid, f"{sid}-num", 0, 30, .1, max(.4, t - .3), fmt=False) + shots(sid, .05, D, .5)
    js += out(f"#{sid}-n", t - .1) + pop(f"#{sid}-e", t, .25) + shake(sid, t, 3, 10)
    return h, js


def s_keepers(sid, D, split=.65):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += plate(sid, "pl", 100, 150, 880, 300)
    h += big(f"{sid}-t", "¡HASTA LOS<br>PORTEROS!", 170, 110, "y")
    h += big(f"{sid}-v", "OTRA<br>VUELTA", 170, 120)
    h += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    h += L(f"{sid}-k", F.keeper(f"{sid}k", ("worried",), "up", shirt=GK_D, w=280), 400, 620, 2)
    h += L(f"{sid}-ks", F.keeper(f"{sid}ks", ("worried", "surprised"), "down", shirt=GK_S, w=330), 20, 720, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 485, 1110, 4)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-t", .02, .3) + hide(f"#{sid}-v")
    js += f'tl.fromTo("#{sid}-ks",{{x:-350}},{{x:0,duration:.4,ease:"power2.out"}},.05);'
    js += swap(f"{sid}ks", 0, 1, .6) + jump(f"#{sid}-ks", .6, 1, 30)
    js += out(f"#{sid}-t", t - .1) + pop(f"#{sid}-v", t, .25) + shots(sid, t, D, .5, 2)
    return h, js


def s_final(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += plate(sid, "pl", 120, 160, 840, 240)
    h += big(f"{sid}-u", "ÚLTIMO TIRO", 190, 120, "y")
    h += big(f"{sid}-pa", "¡PARADA!", 180, 160, "y")
    h += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    h += L(f"{sid}-k", F.keeper(f"{sid}k", ("neutral", "happy"), "up", shirt=GK_D, w=300), 390, 610, 2)
    h += L(f"{sid}-ks", F.keeper(f"{sid}ks", ("neutral", "worried"), "down", shirt=GK_S, w=330), 20, 720, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 485, 1110, 4)
    cf_h, cf_js = confetti(sid, 24, t + .2)
    h += cf_h
    ts = max(.3, t - .35)
    dx, dy = 800 - 485, 700 - 1110
    js = cam(sid, D, 1.0, 1.1, 0, -15) + pop(f"#{sid}-u", .02, .25) + hide(f"#{sid}-pa")
    js += f'tl.fromTo("#{sid}-ks",{{x:-60}},{{x:40,duration:{ts:.2f},ease:"power1.in"}},0);'
    js += f'tl.to("#{sid}-ball",{{x:{dx},y:{dy},scale:.6,duration:.35,ease:"power2.out"}},{ts:.2f});' + spin(f"{sid}bl", ts + .35, ts, 1)
    js += f'tl.to("#{sid}-k",{{x:290,rotation:25,duration:.3,ease:"power2.out"}},{ts+.02:.2f});'
    js += f'tl.to("#{sid}-ball",{{x:{dx-260},y:{dy+330},scale:.8,duration:.4,ease:"power1.out"}},{ts+.36:.2f});'
    js += swap(f"{sid}k", 0, 1, t) + swap(f"{sid}ks", 0, 1, t) + out(f"#{sid}-u", t - .1) + pop(f"#{sid}-pa", t, .25) + shake(sid, t, 3, 12) + cf_js
    return h, js


def s_score(sid, D, split=.35):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#E65100", "#3E1400"), 0, 0, 0)
    g1 += big(f"{sid}-f", "FINAL", 180, 130, "y")
    g1 += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "23", "22", "DIMONA", "SHIMSHON", 860), 110, 370, 5)
    g1 += L(f"{sid}-p", F.keeper(f"{sid}p", ("happy",), "up", shirt=GK_D, w=340), 60, 720, 3)
    g1 += L(f"{sid}-p2", F.player(f"{sid}p2", DIM, 10, ("happy",), "up", w=340), 680, 720, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#FFB300", "#E65100"), 0, 0, 0)
    g2 += plate(sid, "pl", 90, 150, 900, 420)
    g2 += big(f"{sid}-n", "56", 140, 200, "y")
    g2 += big(f"{sid}-q", "PENALTIS", 340, 130)
    g2 += big(f"{sid}-r", "RÉCORD<br>MUNDIAL", 160, 150, "y")
    g2 += L(f"{sid}-tr", F.trophy(300), 390, 640, 4)
    cf_h, cf_js = confetti(sid, 26, t + .1, 7)
    g2 += cf_h
    t2 = t + (D - t) * .55
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-f", .02, .25) + pop(f"#{sid}-sb", .1, .3)
    js += jump(f"#{sid}-p", .4, 2, 30) + jump(f"#{sid}-p2", .5, 2, 30)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-n", t + .02, .25) + pop(f"#{sid}-q", t + .15, .25) + hide(f"#{sid}-r")
    js += out(f"#{sid}-n", t2 - .1) + out(f"#{sid}-q", t2 - .1) + pop(f"#{sid}-r", t2, .3) + pop(f"#{sid}-tr", t2 + .1, .35) + cf_js
    return h, js


def s_time(sid, D, split=.45):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#1565C0", "#0B1437"), 0, 0, 0)
    g1 += big(f"{sid}-h", "+3 HORAS", 200, 160, "y")
    g1 += L(f"{sid}-sw", F.stopwatch(f"{sid}st", 330, "3:00"), 375, 470, 4)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", SHI, 7, ("worried",), "chin", w=300, pelo="rizos"), 20, 760, 3)
    g1 += L(f"{sid}-p2", F.referee(f"{sid}r", ("worried",), "hips", w=300), 760, 760, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#37474F", "#111"), 0, 0, 0)
    g2 += plate(sid, "pl", 90, 150, 900, 470)
    g2 += big(f"{sid}-ra", "RÉCORD<br>ANTERIOR", 170, 110)
    g2 += big(f"{sid}-54", "54", 400, 180, "y")
    g2 += L(f"{sid}-sg", A.sign("INGLATERRA 2022", 640), 220, 700, 21)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-h", .02, .25) + pop(f"#{sid}-sw", .1, .3)
    js += f'tl.fromTo("#{sid}st-n",{{rotation:0,svgOrigin:"150 170"}},{{rotation:1080,svgOrigin:"150 170",duration:{t:.2f},ease:"none"}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-ra", t + .02, .25) + pop(f"#{sid}-54", t + .2, .3) + pop(f"#{sid}-sg", t + .4, .3)
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += plate(sid, "pl", 60, 170, 960, 220)
    h += big(f"{sid}-q", "¿AGUANTARÍAS?", 200, 110, "y")
    h += L(f"{sid}-k", F.keeper(f"{sid}k", ("think", "smug"), "chin", shirt=GK_D, w=360), 360, 690, 3)
    h += L(f"{sid}-si", A.sign("SÍ", 240, wood=False), 50, 470, 21)
    h += L(f"{sid}-no", A.sign("NO", 240, wood=False), 790, 470, 21)
    js = cam(sid, D, 1.1, 1.0) + pop(f"#{sid}-q", .02)
    js += pop(f"#{sid}-si", D * .5) + pop(f"#{sid}-no", D * .5 + .25)
    js += swap(f"{sid}k", 0, 1, D * .5) + sway(f"#{sid}-k", D, 20, .6)
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "tied": s_tied, "keep": s_keep, "keepers": s_keepers, "final": s_final,
            "score": s_score, "time": s_time, "loop": s_loop}

SFX_AT = {"hook": [("pito", .02, .12), ("boing", "split", .15)], "real": [("pop", .05, .18), ("whoosh", "split", .15)],
          "tied": [("pop", .05, .15), ("pito", "split", .2)],
          "keep": [("whoosh", .05, .1), ("buzz", "split", .12)],
          "keepers": [("boing", .6, .12), ("whoosh", "split", .12)],
          "final": [("whoosh", "x.3", .12), ("ding", "split", .18)],
          "score": [("pop", .05, .15), ("ding", "split", .18)],
          "time": [("whoosh", .05, .12), ("pop", "split", .15)],
          "loop": [("whoosh", .05, .12), ("pop", "x.5", .15)]}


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
