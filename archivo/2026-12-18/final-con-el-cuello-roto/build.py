"""HyperFrames: Final con el cuello roto (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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


def spin(ball, D, t0=0, turns=2):
    return f'tl.fromTo("#{ball}-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:{360*turns},svgOrigin:"100 100",duration:{max(.1,D-t0):.2f},ease:"none"}},{t0:.2f});'


KS = "#7CB342"   # camiseta genérica del portero
RIV = "#E53935"  # rival genérico


def kp(sid, name, exprs=("neutral",), arms="down", x=60, y=700, w=330, z=3, extra=""):
    return L(f"{sid}-{name}", F.keeper(f"{sid}{name}", exprs, arms, KS, w=w, extra_front=extra), x, y, z)


NECK = '<path d="M150 318 q50 26 100 0" fill="none" stroke="#fff" stroke-width="22"/><path d="M150 318 q50 26 100 0" fill="none" stroke="#1d1712" stroke-width="5" opacity=".5"/>'


def cross(w=180):
    return f'<div style="width:{w}px;height:{w}px;border-radius:30px;background:#fff;border:8px solid #1d1712;position:relative"><div style="position:absolute;left:{w*.38:.0f}px;top:{w*.12:.0f}px;width:{w*.2:.0f}px;height:{w*.66:.0f}px;background:#E53935"></div><div style="position:absolute;top:{w*.38:.0f}px;left:{w*.12:.0f}px;height:{w*.2:.0f}px;width:{w*.66:.0f}px;background:#E53935"></div></div>'


def s_hook(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += L(f"{sid}-gl", F.goal(f"{sid}gl", 1000), 40, 560, 1)
    g1 += plate(sid, "pl", 90, 140, 900, 380)
    g1 += big(f"{sid}-a", "UNA FINAL", 160, 130, "y")
    g1 += big(f"{sid}-b", "CUELLO ROTO", 340, 110, "r")
    g1 += kp(sid, "k", ("worried",), "hold", 375, 700, 330, 3, NECK)
    g2 = L(f"{sid}-bg2", F.bg_xray(sid + "x"), 0, 0, 0)
    g2 += big(f"{sid}-c", "¡CRACK!", 170, 170, "r")
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + sway(f"#{sid}-k", t, 12, .5)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-c", t + .02, .25) + shake(sid, t, 3, 16)
    js += f'tl.fromTo("#{sid}-bg2",{{scale:1}},{{scale:1.15,duration:{max(.2,D-t):.2f},ease:"none",immediateRender:false}},{t:.2f});'
    return h, js


def s_year(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a"), 0, 0, 0)
    g1 += big(f"{sid}-y", "1956", 260, 260, "y")
    g1 += L(f"{sid}-tr", F.trophy(380), 350, 640, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 90, 140, 900, 380)
    g2 += big(f"{sid}-f", "FINAL DE COPA", 160, 110, "y")
    g2 += big(f"{sid}-w", "WEMBLEY", 330, 130)
    g2 += L(f"{sid}-tr2", F.trophy(300), 700, 700, 3)
    g2 += kp(sid, "k", ("smug",), "hips", 60, 700, 330)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-y", .02, .3) + pop(f"#{sid}-tr", .2, .35)
    js += f'tl.fromTo("#{sid}-tr",{{rotation:-6}},{{rotation:6,duration:.4,yoyo:true,repeat:{max(1,int(t/.4))},ease:"sine.inOut",immediateRender:false}},.5);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-f", t + .02, .25) + pop(f"#{sid}-w", t + .25, .25) + pop(f"#{sid}-tr2", t + .3, .3)
    return h, js


def s_dive(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a"), 0, 0, 0)
    g1 += big(f"{sid}-q", "QUEDAN", 200, 130)
    g1 += big(f"{sid}-m", "17 MIN", 360, 200, "y")
    g1 += L(f"{sid}-sw", F.stopwatch(f"{sid}st", 340, "73:00"), 370, 650, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += L(f"{sid}-sg", A.sign("TRAUTMANN", 560, wood=False), 260, 160, 21)
    g2 += kp(sid, "k", ("worried",), "up", 40, 700, 320)
    g2 += L(f"{sid}-p", F.player(f"{sid}p", RIV, 9, ("smug",), "hips", w=320), 720, 700, 4)
    g2 += L(f"{sid}-ball", F.ball(f"{sid}bl", 100), 640, 1110, 5)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-q", .02, .25) + pop(f"#{sid}-m", .15, .3) + pop(f"#{sid}-sw", .25, .3)
    js += f'tl.fromTo("#{sid}st-n",{{rotation:0,svgOrigin:"150 170"}},{{rotation:720,svgOrigin:"150 170",duration:{max(.2,t):.2f},ease:"none"}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-sg", t + .02, .25)
    td = t + (D - t) * .45
    js += f'tl.to("#{sid}-k",{{x:300,y:260,rotation:-70,duration:.35,ease:"power2.in"}},{td:.2f});'
    js += f'tl.to("#{sid}-ball",{{x:-60,duration:.6,ease:"none"}},{t+.1:.2f});' + spin(f"{sid}bl", D, t, 1)
    return h, js


def s_hit(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += kp(sid, "k", ("surprised",), "up", 120, 760, 320)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", RIV, 9, ("surprised",), "up", w=320), 640, 700, 4)
    g1 += big(f"{sid}-pum", "¡PUM!", 230, 210, "r")
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 140, 180, 800, 220)
    g2 += big(f"{sid}-kd", "K.O.", 190, 170, "y")
    g2 += L(f"{sid}-k2", F.keeper(f"{sid}k2", ("worried",), "down", KS, w=330), 380, 560, 3, "transform:rotate(-90deg);transform-origin:50% 50%")
    g2 += L(f"{sid}-z", F.zzz(f"{sid}zz", 180), 200, 560, 5)
    g2 += L(f"{sid}-r", F.referee(f"{sid}r", ("worried",), "chin", w=280), 760, 560, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    th = min(.5, t * .4)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + hide(f"#{sid}-pum")
    js += f'tl.to("#{sid}-p",{{x:-260,duration:{th:.2f},ease:"power2.in"}},0);'
    js += pop(f"#{sid}-pum", th, .2) + shake(sid, th, 3, 22) + f'tl.to("#{sid}-k",{{rotation:-25,x:-40,duration:.2}},{th:.2f});'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-kd", t + .02, .25) + pop(f"#{sid}-z", t + .2, .3)
    return h, js


def s_stay(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#7F1D1D", "#2B0808"), 0, 0, 0)
    g1 += big(f"{sid}-c", "0 CAMBIOS", 220, 150, "y")
    g1 += big(f"{sid}-n", "NO HABÍA", 420, 110)
    g1 += L(f"{sid}-r", F.referee(f"{sid}r", ("think",), "hips", w=330), 375, 680, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += L(f"{sid}-gl", F.goal(f"{sid}gl", 1000), 40, 560, 1)
    g2 += plate(sid, "pl", 190, 150, 700, 220)
    g2 += big(f"{sid}-s", "¡SIGUE!", 170, 170, "y")
    g2 += kp(sid, "k", ("worried",), "hold", 375, 700, 330, 3, NECK)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-c", .02, .25) + pop(f"#{sid}-n", .2, .25)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-s", t + .02, .25)
    js += f'tl.fromTo("#{sid}-k",{{y:260,rotation:-20}},{{y:0,rotation:0,duration:.5,ease:"back.out(1.6)",immediateRender:false}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-k",{{rotation:-5}},{{rotation:5,duration:.45,yoyo:true,repeat:{max(1,int((D-t-.5)/.45))},ease:"sine.inOut",immediateRender:false}},{t+.5:.2f});'
    return h, js


def s_saves(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += L(f"{sid}-gl", F.goal(f"{sid}gl", 1000), 40, 560, 1)
    g1 += plate(sid, "pl", 140, 150, 800, 220)
    g1 += big(f"{sid}-pa", "¡PARADA!", 170, 150, "y")
    g1 += kp(sid, "k", ("happy",), "up", 300, 700, 330, 3, NECK)
    g1 += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 540, 640, 5)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b"), 0, 0, 0)
    g2 += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "3", "1", "SU EQUIPO", "RIVAL", 860), 110, 260, 3)
    g2 += big(f"{sid}-g", "¡GANAN!", 600, 170, "y")
    g2 += L(f"{sid}-tr", F.trophy(300), 390, 820, 3)
    cf_h, cf_js = confetti(sid, 24, t + .2, 7)
    g2 += cf_h
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10)
    js += f'tl.fromTo("#{sid}-ball",{{x:500,y:500,scale:1.6}},{{x:0,y:0,scale:1,duration:{max(.25,t*.4):.2f},ease:"power2.out"}},0);' + spin(f"{sid}bl", t, 0, 2)
    js += hide(f"#{sid}-pl") + pop(f"#{sid}-pl", max(.25, t * .4), .2) + pop(f"#{sid}-pa", max(.25, t * .4), .25) + jump(f"#{sid}-k", max(.25, t * .4), 1, 30)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-sb", t + .02, .25) + pop(f"#{sid}-g", t + .2, .25) + pop(f"#{sid}-tr", t + .3, .3) + cf_js
    return h, js


def s_xray(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_xray(sid + "a"), 0, 0, 0)
    g1 += plate(sid, "pl", 90, 120, 900, 380)
    g1 += big(f"{sid}-d", "DÍAS DESPUÉS", 140, 110, "y")
    g1 += big(f"{sid}-r", "RADIOGRAFÍA", 320, 110)
    g2 = L(f"{sid}-bg2", F.bg_xray(sid + "b"), 0, 0, 0)
    g2 += big(f"{sid}-v", "VÉRTEBRA", 140, 140)
    g2 += big(f"{sid}-ro", "¡PARTIDA!", 310, 150, "r")
    g2 += f'<div id="{sid}-ring" class="l" style="left:390px;top:790px;width:300px;height:300px;border-radius:50%;border:14px solid #FFD23F;z-index:5"></div>'
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-d", .02, .25) + pop(f"#{sid}-r", .3, .25)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-v", t + .02, .25) + pop(f"#{sid}-ro", t + .2, .3) + pop(f"#{sid}-ring", t + .1, .3)
    js += f'tl.fromTo("#{sid}-bg2",{{scale:1}},{{scale:1.12,duration:{max(.2,D-t):.2f},ease:"none",immediateRender:false}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-ring",{{scale:1}},{{scale:1.1,duration:.25,yoyo:true,repeat:{max(1,int((D-t)/.25))},ease:"sine.inOut",immediateRender:false}},{t+.45:.2f});'
    return h, js


def s_warn(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#7F1D1D", "#2B0808"), 0, 0, 0)
    g1 += big(f"{sid}-h", "HOY", 180, 150)
    g1 += big(f"{sid}-l", "¡LOCURA!", 350, 170, "r")
    g1 += kp(sid, "k", ("surprised",), "ears", 375, 680, 330)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 90, 140, 900, 230)
    g2 += big(f"{sid}-st", "¡STOP!", 150, 180, "y")
    g2 += L(f"{sid}-r", F.referee(f"{sid}r", ("worried",), "up", w=320), 40, 700, 3)
    g2 += L(f"{sid}-cx", cross(200), 760, 470, 4)
    g2 += L(f"{sid}-hs", A.sign("HOSPITAL", 440, wood=False), 600, 700, 21)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-h", .02, .25) + pop(f"#{sid}-l", .2, .3) + shake(sid, .25, 2, 10)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-st", t + .02, .25) + jump(f"#{sid}-r", t + .05, 2, 25)
    js += hide(f"#{sid}-cx") + hide(f"#{sid}-hs") + pop(f"#{sid}-cx", t + (D - t) * .5, .3) + pop(f"#{sid}-hs", t + (D - t) * .55, .3)
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-gl", F.goal(f"{sid}gl", 1000), 40, 560, 1)
    h += plate(sid, "pl", 90, 150, 900, 220)
    h += big(f"{sid}-q", "¿SEGUIRÍAS?", 175, 125, "y")
    h += kp(sid, "k", ("think", "smug"), "chin", 375, 680, 330, 3, NECK)
    h += L(f"{sid}-si", A.sign("SÍ", 240, wood=False), 50, 450, 21)
    h += L(f"{sid}-no", A.sign("NO", 240, wood=False), 790, 450, 21)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 760, 1080, 4)
    tb = D * .7
    js = cam(sid, D, 1.1, 1.0) + pop(f"#{sid}-q", .02)
    js += hide(f"#{sid}-si") + hide(f"#{sid}-no") + pop(f"#{sid}-si", D * .45) + pop(f"#{sid}-no", D * .45 + .25)
    js += swap(f"{sid}k", 0, 1, D * .45) + sway(f"#{sid}-k", D, 15, .6)
    js += f'tl.fromTo("#{sid}-ball",{{y:-1400}},{{y:0,duration:{max(.3,D-tb-.1):.2f},ease:"bounce.out",immediateRender:false}},{tb:.2f});' + hide(f"#{sid}-ball") + f'tl.set("#{sid}-ball",{{opacity:1}},{tb:.2f});'
    return h, js


BUILDERS = {"hook": s_hook, "year": s_year, "dive": s_dive, "hit": s_hit, "stay": s_stay, "saves": s_saves,
            "xray": s_xray, "warn": s_warn, "loop": s_loop}

SFX_AT = {"hook": [("pop", .05, .12), ("boing", "split", .15)],
          "year": [("ding", .05, .12), ("whoosh", "split", .12)],
          "dive": [("pito", .05, .1), ("whoosh", "x.75", .15)],
          "hit": [("boing", "x.15", .18), ("pop", "split", .12)],
          "stay": [("buzz", .05, .1), ("boing", "split", .12)],
          "saves": [("pop", "x.2", .15), ("ding", "split", .18)],
          "xray": [("bubble", .05, .1), ("buzz", "split", .12)],
          "warn": [("pito", "split", .12), ("pop", "x.75", .12)],
          "loop": [("pop", "x.45", .15), ("boing", "x.75", .15)]}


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
