"""HyperFrames: El partido que acabó 149-0 (Madagascar 2002) (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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



BAR = "#1E88E5"    # Barbados (genérico, azul)
GRA = "#E53935"    # Granada (genérico, rojo)
GK = "#7CB342"     # portero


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


def spin(ball, D, t0=0, turns=2):
    return f'tl.fromTo("#{ball}-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:{360*turns},svgOrigin:"100 100",duration:{max(.1,D-t0):.2f},ease:"none"}},{t0:.2f});'


def setv(sel, v, t):
    return f'tl.set("{sel}",{{textContent:"{v}"}},{t:.2f});'


LOS = "#E53935"    # equipo que protesta (genérico, rojo)
WIN = "#1E88E5"    # rival (genérico, azul)


def own_goal_shot(sid, ball_sel, t, bx, by, tx=160, ty=620, d=.45):
    """balón de (bx,by) a la escuadra libre (tx,ty): dx/dy calculados aquí"""
    dx, dy = tx - bx, ty - by
    return f'tl.to("{ball_sel}",{{x:{dx},y:{dy},scale:.6,duration:{d},ease:"power2.out"}},{t:.2f});'


def s_hook(sid, D, split=.3):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "0", "0", "RIVAL", "TU EQUIPO", 860), 110, 230, 20)
    h += big(f"{sid}-q", "¿Y SI PIERDES...", 520, 105)
    h += L(f"{sid}-p", F.player(f"{sid}p", LOS, 10, ("neutral", "surprised"), "down", w=380), 350, 690, 3)
    js = cam(sid, D, 1.0, 1.1, 0, -15) + pop(f"#{sid}-sb", .02, .3) + pop(f"#{sid}-q", .1, .3)
    js += out(f"#{sid}-q", t - .1)
    js += counter(sid, f"{sid}sb-l", 0, 149, t, max(.6, D - t - .3), fmt=False)
    js += swap(f"{sid}p", 0, 1, t + .3) + shake(sid, D - .35, 3, 12)
    js += f'tl.fromTo("#{sid}-sb",{{scale:1}},{{scale:1.06,duration:.1,yoyo:true,repeat:5,immediateRender:false}},{D-.6:.2f});'
    return h, js


def s_real(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#2E7D32", "#0B3D14"), 0, 0, 0)
    g1 += big(f"{sid}-m", "MADAGASCAR", 300, 125, "y")
    g1 += big(f"{sid}-y", "2002", 450, 210)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", LOS, 10, ("smug",), "hips", w=360), 360, 720, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    g2 += L(f"{sid}-k", F.keeper(f"{sid}k", ("neutral", "surprised"), "up", LOS, w=320), 380, 600, 2)
    g2 += L(f"{sid}-ball", F.ball(f"{sid}bl", 120), 820, 1110, 4)
    g2 += big(f"{sid}-op", "¡TODOS EN<br>PROPIA!", 230, 130, "r")
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-m", .02, .3) + pop(f"#{sid}-y", .25, .3)
    js += f'tl.fromTo("#{sid}-p",{{x:400}},{{x:0,duration:.35,ease:"power2.out"}},.05);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-op", t + .02, .3)
    js += own_goal_shot(sid, f"#{sid}-ball", t + .25, 820, 1110, 160, 620) + spin(f"{sid}bl", .8, t + .25)
    js += swap(f"{sid}k", 0, 1, t + .35) + f'tl.to("#{sid}-k",{{x:160,rotation:20,duration:.3}},{t+.3:.2f});'
    js += f'tl.fromTo("#{sid}-goal",{{y:0}},{{y:-10,duration:.06,yoyo:true,repeat:3,immediateRender:false}},{t+.7:.2f});'
    return h, js


def s_why(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += big(f"{sid}-f", "¡FURIOSOS!", 250, 140, "r")
    h += big(f"{sid}-pe", "¿PENALTI?", 250, 150, "y")
    h += L(f"{sid}-r", F.referee(f"{sid}r", ("smug",), "point", w=360), 80, 690, 3)
    h += L(f"{sid}-p", F.player(f"{sid}p", LOS, 10, ("worried", "surprised"), "hips", w=360), 640, 690, 3)
    h += L(f"{sid}-wh", F.whistle(150), 200, 560, 4)
    js = cam(sid, D, 1.0, 1.1, 0, -15) + pop(f"#{sid}-f", .02, .3) + hide(f"#{sid}-pe") + hide(f"#{sid}-wh")
    js += jump(f"#{sid}-p", .2, 3, 35)
    js += out(f"#{sid}-f", t - .12) + pop(f"#{sid}-pe", t, .3) + pop(f"#{sid}-wh", t + .1, .3) + swap(f"{sid}p", 0, 1, t)
    js += f'tl.fromTo("#{sid}-wh",{{rotation:-12}},{{rotation:12,duration:.1,yoyo:true,repeat:5,immediateRender:false}},{t+.4:.2f});'
    js += shake(sid, t, 3, 12)
    return h, js


def s_plan(sid, D, a=.4, split=.75):
    ta, t = D * a, D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#B71C1C", "#3E0A0A"), 0, 0, 0)
    g1 += big(f"{sid}-pr", "¡PROTESTA!", 260, 140, "y")
    g1 += L(f"{sid}-p", F.player(f"{sid}p", LOS, 10, ("worried", "smug"), "chin", w=380), 350, 680, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    g2 += L(f"{sid}-k", F.keeper(f"{sid}k", ("neutral", "surprised"), "up", LOS, w=300), 400, 610, 2)
    g2 += L(f"{sid}-p2", F.player(f"{sid}p2", LOS, 9, ("smug",), "hips", w=330), 700, 720, 3)
    g2 += L(f"{sid}-ball", F.ball(f"{sid}bl", 120), 620, 1110, 4)
    g2 += big(f"{sid}-sc", "SACA DE<br>CENTRO...", 240, 120)
    g2 += big(f"{sid}-ap", "¡A SU PROPIA<br>PORTERÍA!", 240, 110, "y")
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.1, 0, -15) + pop(f"#{sid}-pr", .02, .3) + swap(f"{sid}p", 0, 1, ta * .5)
    js += cut(sid, "g1", "g2", ta) + pop(f"#{sid}-sc", ta + .02, .3) + hide(f"#{sid}-ap")
    js += out(f"#{sid}-sc", t - .12) + pop(f"#{sid}-ap", t, .3)
    js += own_goal_shot(sid, f"#{sid}-ball", t + .1, 620, 1110, 160, 620, .4) + spin(f"{sid}bl", .7, t + .1)
    js += swap(f"{sid}k", 0, 1, t + .2) + f'tl.to("#{sid}-k",{{x:180,rotation:20,duration:.3}},{t+.15:.2f});'
    return h, js


def s_rival(sid, D, split=.55):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += big(f"{sid}-nt", "NI LA<br>TOCAN", 240, 140, "y")
    h += big(f"{sid}-mi", "MIRANDO...", 270, 130)
    h += L(f"{sid}-a", F.player(f"{sid}a", WIN, 7, ("neutral", "think"), "hips", w=340), 30, 700, 3)
    h += L(f"{sid}-b", F.player(f"{sid}b", WIN, 11, ("neutral", "smug"), "hips", w=340, pelo="rizos"), 710, 700, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 485, 1110, 4)
    h += L(f"{sid}-z", F.zzz(f"{sid}zz", 200), 820, 560, 5)
    js = cam(sid, D, 1.0, 1.08) + pop(f"#{sid}-nt", .02, .3) + hide(f"#{sid}-mi") + hide(f"#{sid}-z")
    js += sway(f"#{sid}-ball", D, 200, .6) + spin(f"{sid}bl", D, 0, 3)
    js += out(f"#{sid}-nt", t - .12) + pop(f"#{sid}-mi", t, .3) + swap(f"{sid}a", 0, 1, t) + swap(f"{sid}b", 0, 1, t)
    js += pop(f"#{sid}-z", t + .2, .3) + blink(f"#{sid}a", [t + .4]) + blink(f"#{sid}b", [t + .6])
    return h, js


def s_rate(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    h += big(f"{sid}-n", "1 GOL<br>CADA 36 s", 200, 130, "y")
    h += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "60", "0", "RIVAL", "ELLOS", 860), 110, 230, 20)
    h += L(f"{sid}-k", F.keeper(f"{sid}k", ("worried",), "up", LOS, w=300), 400, 610, 2)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 800, 1110, 4)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-n", .02, .3) + hide(f"#{sid}-sb")
    per = .55
    n = max(1, int(D / per))
    js += (f'tl.fromTo("#{sid}-ball",{{x:0,y:0,scale:1}},{{x:{160-800},y:{620-1110},scale:.6,duration:{per:.2f},ease:"power2.out",repeat:{n-1},immediateRender:false}},0);')
    js += spin(f"{sid}bl", D, 0, 5)
    js += f'tl.fromTo("#{sid}-k",{{x:-30}},{{x:120,duration:{per/2:.2f},yoyo:true,repeat:{2*n-1},ease:"sine.inOut",immediateRender:false}},0);'
    js += out(f"#{sid}-n", t - .12) + pop(f"#{sid}-sb", t, .3)
    js += counter(sid, f"{sid}sb-l", 60, 149, t + .2, max(.5, D - t - .4), fmt=False)
    return h, js


def s_fans(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#5D4037", "#1B0F0A"), 0, 0, 0)
    h += L(f"{sid}-tq", A.sign("TAQUILLA", 560), 260, 380, 2)
    h += big(f"{sid}-de", "¡QUEREMOS<br>EL DINERO!", 160, 120, "y", z=21)
    h += L(f"{sid}-a", F.player(f"{sid}a", "#8E24AA", None, ("worried", "surprised"), "up", w=340), 30, 700, 3)
    h += L(f"{sid}-b", F.player(f"{sid}b", "#FB8C00", None, ("worried", "surprised"), "up", w=340, pelo="rizos"), 370, 720, 3)
    h += L(f"{sid}-c", F.player(f"{sid}c", "#00897B", None, ("worried", "surprised"), "up", w=340, pelo=""), 710, 700, 3)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-tq", .02, .3) + hide(f"#{sid}-de")
    for i, k in enumerate("abc"):
        js += jump(f"#{sid}-{k}", .1 + i * .1, max(2, int(D / .4)), 30)
    js += pop(f"#{sid}-de", t, .3) + "".join(swap(f"{sid}{k}", 0, 1, t) for k in "abc") + shake(sid, t, 3, 10)
    js += out(f"#{sid}-tq", t - .1)
    return h, js


def s_punish(sid, D, split=.35):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid, night=True), 0, 0, 0)
    h += big(f"{sid}-ca", "¿EL CASTIGO?", 260, 115)
    h += big(f"{sid}-3", "3 AÑOS", 250, 190, "r")
    h += L(f"{sid}-c", F.player(f"{sid}c", "#455A64", None, ("think", "surprised"), "hips", w=380, pelo=""), 80, 680, 3)
    h += L(f"{sid}-r", F.referee(f"{sid}r", ("smug",), "up", w=340), 690, 700, 3)
    h += L(f"{sid}-rc", F.red_card(f"{sid}rc", 150), 860, 520, 5)
    h += L(f"{sid}-sg", A.sign("SUSPENDIDO", 560), 260, 500, 21)
    js = cam(sid, D, 1.0, 1.1, 0, -15) + pop(f"#{sid}-ca", .02, .3) + hide(f"#{sid}-3") + hide(f"#{sid}-rc") + hide(f"#{sid}-sg")
    js += out(f"#{sid}-ca", t - .12) + pop(f"#{sid}-rc", t, .3) + swap(f"{sid}c", 0, 1, t)
    js += f'tl.fromTo("#{sid}rc-c",{{rotation:-15}},{{rotation:15,duration:.12,yoyo:true,repeat:5,immediateRender:false}},{t+.2:.2f});'
    js += pop(f"#{sid}-sg", t + (D - t) * .3, .3) + pop(f"#{sid}-3", t + (D - t) * .6, .35) + shake(sid, t + (D - t) * .6, 3, 12)
    return h, js


def s_record(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#C79100", "#3E2700"), 0, 0, 0)
    h += f'<div id="{sid}-glow" class="l" style="left:290px;top:480px;width:500px;height:500px;border-radius:50%;background:radial-gradient(#FFE57F,rgba(255,215,64,0));z-index:2"></div>'
    h += L(f"{sid}-tr", F.trophy(360), 360, 560, 3)
    h += big(f"{sid}-rm", "¡RÉCORD<br>MUNDIAL!", 230, 140, "y")
    h += big(f"{sid}-n", "149 EN PROPIA", 260, 110)
    cf, cjs = confetti(sid, 26, .1)
    h += cf
    js = cam(sid, D, 1.0, 1.1, 0, -15) + pop(f"#{sid}-rm", .02, .3) + pop(f"#{sid}-tr", .1, .4) + hide(f"#{sid}-n")
    js += f'tl.fromTo("#{sid}-glow",{{scale:.8,opacity:.5}},{{scale:1.15,opacity:1,duration:.4,yoyo:true,repeat:{max(1,int(D/.4))},immediateRender:false}},0);'
    js += out(f"#{sid}-rm", t - .12) + pop(f"#{sid}-n", t, .3) + cjs
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "149", "0", "RIVAL", "TU EQUIPO", 860), 110, 230, 20)
    h += L(f"{sid}-p", F.player(f"{sid}p", LOS, 10, ("think", "smug"), "chin", w=380), 350, 690, 3)
    h += L(f"{sid}-si", A.sign("SÍ", 260, wood=False), 50, 580, 21)
    h += L(f"{sid}-no", A.sign("NO", 260, wood=False), 770, 580, 21)
    js = cam(sid, D, 1.1, 1.0) + pop(f"#{sid}-sb", .02)
    js += pop(f"#{sid}-si", D * .5) + pop(f"#{sid}-no", D * .5 + .25)
    js += swap(f"{sid}p", 0, 1, D * .5) + sway(f"#{sid}-p", D, 20, .6)
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "why": s_why, "plan": s_plan, "rival": s_rival, "rate": s_rate,
            "fans": s_fans, "punish": s_punish, "record": s_record, "loop": s_loop}

SFX_AT = {"hook": [("whoosh", .05, .15), ("ding", "split", .15)], "real": [("pop", .05, .18), ("whoosh", "split", .15)],
          "why": [("pop", .05, .15), ("pito", "split", .12)],
          "plan": [("pop", .05, .15), ("whoosh", "a", .12), ("boing", "split", .15)],
          "rival": [("whoosh", .05, .12), ("bubble", "split", .12)],
          "rate": [("pop", .05, .15), ("ding", "split", .15)],
          "fans": [("pop", .05, .15), ("buzz", "split", .1)],
          "punish": [("pop", .05, .15), ("pito", "split", .12)],
          "record": [("ding", .05, .2), ("bubble", "split", .12)], "loop": [("whoosh", .05, .12), ("pop", "x.5", .15)]}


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
