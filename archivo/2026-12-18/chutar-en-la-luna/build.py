"""HyperFrames: Chutar un balón en la Luna (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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


SUIT = "#ECEFF1"
FOOT = (272, 1110)   # balón a los pies del astronauta en (60,720) w330


def spin(ball, D, t0=0, turns=2):
    return f'tl.fromTo("#{ball}-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:{360*turns},svgOrigin:"100 100",duration:{max(.1,D-t0):.2f},ease:"none"}},{t0:.2f});'


def arc(sel, t, d, dx, peak, dy_end=0):
    """vuelo parabólico: x lineal, y sube y baja"""
    return (f'tl.fromTo("{sel}",{{x:0}},{{x:{dx},duration:{d:.2f},ease:"none",immediateRender:false}},{t:.2f});'
            f'tl.fromTo("{sel}",{{y:0}},{{y:{-peak},duration:{d/2:.2f},ease:"power1.out",immediateRender:false}},{t:.2f});'
            f'tl.to("{sel}",{{y:{dy_end},duration:{d/2:.2f},ease:"power1.in"}},{t+d/2:.2f});')


def astro(sid, name, exprs=("neutral",), arms="down", x=60, y=720, w=330, z=3):
    return L(f"{sid}-{name}", F.astronaut(f"{sid}{name}", exprs, arms, w=w), x, y, z)


def s_hook(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_moon(sid), 0, 0, 0)
    h += plate(sid, "pl", 90, 150, 900, 380)
    h += big(f"{sid}-n", "475 m", 160, 200, "y")
    h += big(f"{sid}-q", "EN LA LUNA", 370, 120)
    h += astro(sid, "a", ("smug", "surprised"), "hips")
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), *FOOT, 4)
    js = cam(sid, D, 1.0, 1.08, 0, -10)
    js += f'tl.to("#{sid}-ball",{{x:700,y:-1000,scale:.5,duration:.9,ease:"power2.out"}},{t:.2f});' + spin(f"{sid}bl", t + .9, t, 2)
    js += swap(f"{sid}a", 0, 1, t + .1) + jump(f"#{sid}-a", t, 1, 40)
    return h, js


def s_grav(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_moon(sid + "a"), 0, 0, 0)
    g1 += plate(sid, "pl", 120, 150, 840, 380)
    g1 += big(f"{sid}-g", "GRAVEDAD", 170, 120)
    g1 += big(f"{sid}-d", "÷ 6", 320, 190, "y")
    g1 += astro(sid, "a", ("happy",), "up", 375, 720, 330)
    g2 = L(f"{sid}-bg2", F.bg_moon(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl2", 90, 150, 900, 380)
    g2 += big(f"{sid}-s", "SIN AIRE", 165, 150, "y")
    g2 += big(f"{sid}-f", "NADA LO FRENA", 360, 100)
    g2 += astro(sid, "b", ("surprised",), "point", 40, 740, 300)
    g2 += L(f"{sid}-ball", F.ball(f"{sid}bl", 130), 420, 640, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-g", .02, .25) + pop(f"#{sid}-d", .2, .3)
    js += f'tl.fromTo("#{sid}-a",{{y:0}},{{y:-260,duration:{max(.3,t/2):.2f},ease:"power1.out",yoyo:true,repeat:1}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-s", t + .02, .25) + pop(f"#{sid}-f", t + .2, .25)
    js += f'tl.fromTo("#{sid}-ball",{{x:-60}},{{x:360,duration:{D-t:.2f},ease:"none",immediateRender:false}},{t:.2f});' + spin(f"{sid}bl", D, t, 2)
    return h, js


def s_kick(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_moon(sid + "a"), 0, 0, 0)
    g1 += plate(sid, "pl", 90, 160, 900, 230)
    g1 += big(f"{sid}-v", "100 KM/H", 180, 160, "y")
    g1 += astro(sid, "a", ("smug", "happy"), "hips")
    g1 += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), *FOOT, 4)
    g2 = L(f"{sid}-bg2", F.bg_moon(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl2", 140, 150, 800, 220)
    g2 += big(f"{sid}-an", "ÁNGULO", 170, 140)
    g2 += L(f"{sid}-am", F.angle_marker(45, 560, "45°"), 330, 430, 6)
    g2 += astro(sid, "b", ("think",), "point", 20, 760, 290)
    g2 += L(f"{sid}-ball2", F.ball(f"{sid}b2", 90), 330, 900, 7)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    tk = min(.5, t * .4)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-v", .02, .25)
    js += f'tl.to("#{sid}-ball",{{x:900,y:-60,duration:.35,ease:"power2.in"}},{tk:.2f});' + spin(f"{sid}bl", tk + .4, tk, 2)
    js += swap(f"{sid}a", 0, 1, tk) + jump(f"#{sid}-a", tk, 1, 30)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-an", t + .02, .25) + pop(f"#{sid}-am", t + .1, .35)
    js += f'tl.fromTo("#{sid}-ball2",{{x:0,y:0}},{{x:330,y:-330,duration:{max(.4,(D-t)*.8):.2f},ease:"power1.out",immediateRender:false}},{t+.3:.2f});' + spin(f"{sid}b2", D, t, 2)
    return h, js


def s_earth(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += plate(sid, "pl", 90, 150, 900, 260)
    h += big(f"{sid}-e", "EN LA TIERRA", 180, 120, "y")
    h += big(f"{sid}-m", "80 m", 160, 210, "y")
    h += L(f"{sid}-p", F.player(f"{sid}p", "#E53935", 9, ("smug", "worried"), "hips", w=330), 60, 720, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), *FOOT, 4)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-e", .02, .25) + hide(f"#{sid}-m")
    tk = .25
    dur = max(.8, t - tk + .3)
    js += arc(f"#{sid}-ball", tk, dur, 560, 380, 0) + spin(f"{sid}bl", tk + dur, tk, 2)
    js += out(f"#{sid}-e", t - .1) + pop(f"#{sid}-m", t, .3) + swap(f"{sid}p", 0, 1, t)
    return h, js


def s_up(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_moon(sid), 0, 0, 0)
    h += plate(sid, "pl", 90, 140, 900, 230)
    h += big(f"{sid}-n", "120 m", 140, 200, "y")
    h += L(f"{sid}-b", F.building(f"{sid}bd", 260), 790, 380, 2)
    h += astro(sid, "a", ("surprised",), "up", 30, 790, 280)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 440, 1100, 4)
    h += L(f"{sid}-sg", A.sign("40 PISOS", 420), 300, 620, 21)
    js = cam(sid, D, 1.0, 1.06, 0, 20) + pop(f"#{sid}-n", .02, .25) + pop(f"#{sid}-b", .05, .3)
    js += f'tl.fromTo("#{sid}-ball",{{x:0,y:0}},{{x:140,y:-700,duration:{max(.5,t):.2f},ease:"power2.out"}},0);' + spin(f"{sid}bl", D, 0, 2)
    js += hide(f"#{sid}-sg") + pop(f"#{sid}-sg", t, .3) + f'tl.to("#{sid}-ball",{{y:-660,duration:{max(.2,D-t):.2f},ease:"sine.inOut"}},{t:.2f});'
    return h, js


def s_air(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_moon(sid), 0, 0, 0)
    h += plate(sid, "pl", 90, 150, 900, 370)
    h += big(f"{sid}-a1", "24", 150, 200, "y")
    h += big(f"{sid}-a2", "SEGUNDOS", 355, 120)
    h += L(f"{sid}-sw", F.stopwatch(f"{sid}st", 300, "0:24"), 390, 560, 4)
    h += astro(sid, "a", ("think", "worried"), "chin", 30, 770, 290)
    h += L(f"{sid}-z", F.zzz(f"{sid}zz", 160), 260, 700, 5)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 120), 820, 620, 4)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-a1", .02, .25) + pop(f"#{sid}-a2", .15, .25) + pop(f"#{sid}-sw", .2, .3)
    js += f'tl.fromTo("#{sid}st-n",{{rotation:0,svgOrigin:"150 170"}},{{rotation:1440,svgOrigin:"150 170",duration:{D:.2f},ease:"none"}},0);'
    js += bob(f"#{sid}-ball", D, 30, 1.2) + spin(f"{sid}bl", D, 0, 1) + swap(f"{sid}a", 0, 1, t) + pop(f"#{sid}-z", .3, .3)
    return h, js


def s_land(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_moon(sid + "a"), 0, 0, 0)
    g1 += plate(sid, "pl", 90, 150, 900, 260)
    g1 += big(f"{sid}-n", "475 m", 160, 200, "y")
    g1 += astro(sid, "a", ("surprised",), "up", 40, 780, 290)
    g1 += L(f"{sid}-ball", F.ball(f"{sid}bl", 120), 700, 1080, 4)
    g1 += "".join(L(f"{sid}-d{i}", f'<div style="width:{w}px;height:{w*.5:.0f}px;border-radius:50%;background:#E0E0E0;border:6px solid #1d1712"></div>', x, 1160, 5)
                  for i, (x, w) in enumerate(((600, 90), (820, 80), (700, 60))))
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#1B5E20", "#06200A"), 0, 0, 0)
    g2 += big(f"{sid}-c", "+4 CAMPOS", 150, 140, "y")
    for i in range(4):
        g2 += L(f"{sid}-m{i}", F.mini_pitch(4 - i, 640), 220, 360 + i * 160, 3)
    g2 += L(f"{sid}-ball2", F.ball(f"{sid}b2", 90), 495, 880, 6)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    tl_ = min(.6, t * .5)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-n", .02, .25)
    js += f'tl.fromTo("#{sid}-ball",{{x:200,y:-1300}},{{x:0,y:0,duration:{tl_:.2f},ease:"power2.in"}},0);' + spin(f"{sid}bl", tl_, 0, 1)
    js += "".join(f'tl.fromTo("#{sid}-d{i}",{{scale:0}},{{scale:1.3,duration:.3,ease:"power2.out"}},{tl_:.2f});' for i in range(3))
    js += shake(sid, tl_, 2, 10)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-c", t + .02, .25)
    for i in range(4):
        js += pop(f"#{sid}-m{3-i}", t + .05 + i * .12, .25)
    js += f'tl.fromTo("#{sid}-ball2",{{y:0}},{{y:-500,duration:{max(.4,D-t-.3):.2f},ease:"none",immediateRender:false}},{t+.2:.2f});' + spin(f"{sid}b2", D, t, 2)
    return h, js


def s_golf(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_moon(sid + "a"), 0, 0, 0)
    g1 += plate(sid, "pl", 90, 150, 900, 380)
    g1 += big(f"{sid}-y", "1971", 150, 200, "y")
    g1 += big(f"{sid}-r", "ES REAL", 360, 120)
    g1 += astro(sid, "a", ("smug",), "hold", 330, 560, 340)
    g1 += L(f"{sid}-cl", F.golf_club(100), 440, 905, 4, "transform:rotate(18deg);transform-origin:50% 0")
    g2 = L(f"{sid}-bg2", F.bg_moon(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl2", 120, 150, 840, 330)
    g2 += big(f"{sid}-g", "¡GOLF EN<br>LA LUNA!", 160, 120, "y")
    g2 += astro(sid, "b", ("happy",), "up", 60, 740, 300)
    g2 += L(f"{sid}-gb", '<div style="width:56px;height:56px;border-radius:50%;background:#fff;border:7px solid #1d1712"></div>', 330, 1150, 5)
    cf_h, cf_js = confetti(sid, 20, t + .3, 5)
    g2 += cf_h
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-y", .02, .25) + pop(f"#{sid}-r", .2, .25)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-g", t + .02, .3) + jump(f"#{sid}-b", t + .1, 2, 30)
    js += arc(f"#{sid}-gb", t + .1, max(.6, D - t - .2), 560, 520, -300) + cf_js
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_moon(sid), 0, 0, 0)
    h += plate(sid, "pl", 90, 170, 900, 220)
    h += big(f"{sid}-q", "¿JUGARÍAS?", 190, 130, "y")
    h += astro(sid, "a", ("think", "smug"), "chin", 375, 620, 330)
    h += L(f"{sid}-si", A.sign("SÍ", 240, wood=False), 50, 470, 21)
    h += L(f"{sid}-no", A.sign("NO", 240, wood=False), 790, 470, 21)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 700, 1010, 4)
    tb = D * .7
    js = cam(sid, D, 1.1, 1.0) + pop(f"#{sid}-q", .02)
    js += pop(f"#{sid}-si", D * .45) + pop(f"#{sid}-no", D * .45 + .25)
    js += swap(f"{sid}a", 0, 1, D * .45) + sway(f"#{sid}-a", D, 15, .6)
    js += f'tl.fromTo("#{sid}-ball",{{y:-1400}},{{y:0,duration:{max(.3,D-tb-.1):.2f},ease:"bounce.out"}},{tb:.2f});' + hide(f"#{sid}-ball") + f'tl.set("#{sid}-ball",{{opacity:1}},{tb:.2f});'
    return h, js


BUILDERS = {"hook": s_hook, "grav": s_grav, "kick": s_kick, "earth": s_earth, "up": s_up, "air": s_air,
            "land": s_land, "golf": s_golf, "loop": s_loop}

SFX_AT = {"hook": [("whoosh", "split", .15)], "grav": [("boing", .05, .15), ("whoosh", "split", .12)],
          "kick": [("pop", .05, .15), ("whoosh", "x.2", .12), ("ding", "split", .12)],
          "earth": [("pito", .05, .12), ("boing", "split", .12)],
          "up": [("whoosh", .05, .12), ("pop", "split", .15)],
          "air": [("bubble", .05, .12), ("pop", "split", .12)],
          "land": [("boing", "x.25", .15), ("ding", "split", .15)],
          "golf": [("pop", .05, .15), ("ding", "split", .18)],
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
