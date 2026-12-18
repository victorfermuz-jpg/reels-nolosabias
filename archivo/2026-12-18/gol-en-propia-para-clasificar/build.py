"""HyperFrames: Gol en propia para clasificar (Barbados-Granada 1994) (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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


BAR = "#FFC83D"    # Barbados (color genérico)
GRE = "#E53935"    # Granada (color genérico)
GK = "#7CB342"


def bar(cid, exprs=("neutral",), arms="down", n=10, w=400, pelo="corto"):
    return F.player(cid, BAR, n, exprs, arms, w=w, pelo=pelo)


def gre(cid, exprs=("neutral",), arms="down", n=9, w=400, pelo="rizos"):
    return F.player(cid, GRE, n, exprs, arms, w=w, pelo=pelo)


def shot(sel, t, dx, dy, d=.35, rot=None):
    """balón que sale disparado (dx, dy calculados en Python, sin signos dobles)"""
    js = f'tl.to("{sel}",{{x:{dx},y:{dy},scale:.7,duration:{d:.2f},ease:"power2.in"}},{t:.2f});'
    if rot:
        js += f'tl.to("#{rot}-rot",{{rotation:540,svgOrigin:"100 100",duration:{d:.2f},ease:"none"}},{t:.2f});'
    return js


def net_shake(sel, t):
    return f'tl.fromTo("{sel}",{{scaleY:1}},{{scaleY:1.06,duration:.08,yoyo:true,repeat:3,transformOrigin:"50% 0%"}},{t:.2f});'


def s_hook(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    h += L(f"{sid}-k", F.keeper(f"{sid}k", ("neutral", "surprised"), "up", GK, w=380), 360, 640, 2)
    h += L(f"{sid}-p", bar(f"{sid}p", ("smug", "happy"), "hips", 10, 400), 40, 760, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 130), 380, 1120, 4)
    h += big(f"{sid}-q1", "¿PARA<br>CLASIFICARTE?", 300, 120)
    h += big(f"{sid}-q2", "¡GOL EN<br>PROPIA!", 300, 150, "r")
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-q1", .02, .3) + hide(f"#{sid}-q2")
    js += sway(f"#{sid}-k", t, 25, .6)
    js += shot(f"#{sid}-ball", t, 160 - 380, 620 - 1120, .35, f"{sid}bl") + net_shake(f"#{sid}-goal", t + .35)
    js += out(f"#{sid}-q1", t - .12) + pop(f"#{sid}-q2", t + .3) + swap(f"{sid}k", 0, 1, t + .3) + swap(f"{sid}p", 0, 1, t + .4)
    js += shake(sid, t + .35, 3, 14)
    return h, js


def s_real(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#1E3A8A", "#0B1437"), 0, 0, 0)
    h += big(f"{sid}-n", "BARBADOS", 320, 150, "y")
    h += L(f"{sid}-sg", A.sign("1994", 420), 330, 520, 21)
    h += big(f"{sid}-vs", "VS<br>GRANADA", 300, 140, "r")
    h += L(f"{sid}-a", bar(f"{sid}a", ("smug",), "hips", 10, 440), 300, 700, 3)
    h += L(f"{sid}-b", gre(f"{sid}b", ("smug",), "hips", 9, 420), 640, 710, 2)
    js = cam(sid, D, 1.0, 1.08, 0, -20) + pop(f"#{sid}-n", .02, .3) + pop(f"#{sid}-sg", .25, .35)
    js += f'tl.fromTo("#{sid}-a",{{y:500}},{{y:0,duration:.4,ease:"back.out(1.6)"}},.05);'
    js += hide(f"#{sid}-vs") + hide(f"#{sid}-b") + out(f"#{sid}-n", t - .12) + out(f"#{sid}-sg", t - .12)
    js += f'tl.to("#{sid}-a",{{x:-280,duration:.3,ease:"power2.out"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-b",{{x:500,opacity:1}},{{x:0,opacity:1,duration:.35,ease:"power2.out"}},{t:.2f});'
    js += pop(f"#{sid}-vs", t + .05)
    return h, js


def s_rule(sid, D, split=.65):
    t = D * split
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#4A148C", "#12052B"), 0, 0, 0)
    glow = A.svg('<circle cx="200" cy="200" r="190" fill="#FFD23F" opacity=".35"/><circle cx="200" cy="200" r="140" fill="#FFD23F" opacity=".4"/>', "0 0 400 400", 400, 400)
    h += L(f"{sid}-gl", glow, 340, 560, 2)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 220), 430, 650, 3)
    h += L(f"{sid}-ref", F.referee(f"{sid}r", ("think", "surprised"), "point", w=400), 20, 720, 4)
    h += big(f"{sid}-go", "GOL DE<br>ORO", 300, 150, "y")
    h += big(f"{sid}-x2", "¡VALE<br>DOBLE!", 300, 150, "y")
    h += big(f"{sid}-xx", "x2", 860, 170, "r", 21)
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-go", .02, .3) + pop(f"#{sid}-ball", .1, .4)
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:360,svgOrigin:"100 100",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.fromTo("#{sid}-gl",{{scale:.85}},{{scale:1.1,duration:.4,yoyo:true,repeat:{max(1,int(D/.4))},ease:"sine.inOut"}},0);'
    js += hide(f"#{sid}-x2") + hide(f"#{sid}-xx") + out(f"#{sid}-go", t - .12) + pop(f"#{sid}-x2", t) + pop(f"#{sid}-xx", t + .15)
    js += swap(f"{sid}r", 0, 1, t)
    return h, js


def s_need(sid, D, b=.4, split=.7):
    tb, t = D * b, D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += big(f"{sid}-gp", "GANAR<br>POR 2", 300, 160, "y")
    h += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "0", "0", "BARBADOS", "GRANADA", 860, clock="83'"), 110, 300, 20)
    h += L(f"{sid}-a", bar(f"{sid}a", ("smug", "happy", "worried"), "hips", 10, 420), 60, 720, 3)
    h += L(f"{sid}-b", gre(f"{sid}b", ("worried", "happy"), "down", 9, 400), 620, 730, 2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-gp", .02, .3) + hide(f"#{sid}-sb")
    js += out(f"#{sid}-gp", tb - .12) + pop(f"#{sid}-sb", tb, .3)
    js += f'tl.set("#{sid}sb-l",{{textContent:"2"}},{tb:.2f});'
    js += swap(f"{sid}a", 0, 1, tb)
    js += f'tl.set("#{sid}sb-r",{{textContent:"1"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}sb-r",{{scale:2,svgOrigin:"660 130"}},{{scale:1,svgOrigin:"660 130",duration:.3,ease:"back.out(2)"}},{t:.2f});'
    js += swap(f"{sid}a", 1, 2, t) + swap(f"{sid}b", 0, 1, t) + shake(sid, t, 3, 12)
    js += f'tl.fromTo("#{sid}-b",{{y:0}},{{y:-60,duration:.15,yoyo:true,repeat:3}},{t:.2f});'
    return h, js


def s_own(sid, D, split=.45):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += big(f"{sid}-mi", "MINUTO<br>87", 300, 170, "y")
    g1 += L(f"{sid}-a1", bar(f"{sid}a1", ("think",), "chin", 10, 460), 300, 700, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    g2 += L(f"{sid}-k", F.keeper(f"{sid}k", ("happy", "surprised"), "up", GK, w=360), 360, 650, 2)
    g2 += L(f"{sid}-a2", bar(f"{sid}a2", ("smug",), "hips", 10, 400), 620, 760, 3)
    g2 += L(f"{sid}-ball", F.ball(f"{sid}bl", 130), 640, 1120, 4)
    g2 += big(f"{sid}-ep", "¡EN PROPIA!", 300, 140, "r")
    g2 += L(f"{sid}-sg", A.sign("A PROPÓSITO", 640), 220, 480, 21)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-mi", .02, .3)
    js += blink(f"#{sid}a1-f0", [t * .5])
    js += cut(sid, "g1", "g2", t) + hide(f"#{sid}-ep") + hide(f"#{sid}-sg")
    ts = t + .25
    js += shot(f"#{sid}-ball", ts, 170 - 640, 620 - 1120, .35, f"{sid}bl") + net_shake(f"#{sid}-goal", ts + .35)
    js += pop(f"#{sid}-ep", ts + .3) + swap(f"{sid}k", 0, 1, ts + .3) + shake(sid, ts + .35, 3, 14)
    js += pop(f"#{sid}-sg", ts + .9)
    return h, js


def s_tie(sid, D, split=.35):
    t = D * split
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#1E3A8A", "#0B1437"), 0, 0, 0)
    h += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "2", "2", "BARBADOS", "GRANADA", 860, clock="90'"), 110, 300, 20)
    h += big(f"{sid}-pr", "PRÓRROGA", 300, 150, "y")
    h += L(f"{sid}-sg", A.sign("1 GOL = 2", 600), 240, 500, 21)
    h += L(f"{sid}-a", bar(f"{sid}a", ("smug", "happy"), "hips", 10, 440), 320, 720, 3)
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-sb", .02, .3)
    js += f'tl.fromTo("#{sid}sb-r",{{scale:2,svgOrigin:"660 130"}},{{scale:1,svgOrigin:"660 130",duration:.3,ease:"back.out(2)"}},.1);'
    js += hide(f"#{sid}-pr") + hide(f"#{sid}-sg") + out(f"#{sid}-sb", t - .12) + pop(f"#{sid}-pr", t) + pop(f"#{sid}-sg", t + .35)
    js += swap(f"{sid}a", 0, 1, t) + bob(f"#{sid}-a", D, 10, .5)
    return h, js


def two_goals(sid):
    h = L(f"{sid}-gl", F.goal(f"{sid}gl", 470), 20, 560, 1)
    h += L(f"{sid}-gr", F.goal(f"{sid}gr", 470), 590, 560, 1)
    return h


def s_crazy(sid, D, split=.45):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0) + two_goals(sid)
    h += L(f"{sid}-b1", gre(f"{sid}b1", ("think", "happy"), "point", 9, 380), 40, 760, 3)
    h += L(f"{sid}-b2", gre(f"{sid}b2", ("think", "happy"), "up", 7, 380, "corto"), 640, 760, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 120), 480, 1130, 4)
    h += big(f"{sid}-q", "¿EN QUÉ<br>PORTERÍA?", 300, 130)
    h += big(f"{sid}-cu", "¡EN<br>CUALQUIERA!", 300, 130, "y")
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-q", .02, .3) + hide(f"#{sid}-cu")
    js += f'tl.fromTo("#{sid}-ball",{{x:-300}},{{x:300,duration:.5,ease:"sine.inOut",yoyo:true,repeat:{max(1,int(D/.5))}}},0);'
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:900,svgOrigin:"100 100",duration:{D:.2f},ease:"none"}},0);'
    js += out(f"#{sid}-q", t - .12) + pop(f"#{sid}-cu", t) + swap(f"{sid}b1", 0, 1, t) + swap(f"{sid}b2", 0, 1, t)
    js += f'tl.fromTo("#{sid}-b1",{{x:0}},{{x:60,duration:.25,yoyo:true,repeat:{max(1,int((D-t)/.25))},immediateRender:false}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-b2",{{x:0}},{{x:-60,duration:.25,yoyo:true,repeat:{max(1,int((D-t)/.25))},immediateRender:false}},{t:.2f});'
    return h, js


def s_defend(sid, D):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0) + two_goals(sid)
    h += L(f"{sid}-k1", F.keeper(f"{sid}k1", ("worried",), "up", GK, w=330), 90, 650, 2)
    h += L(f"{sid}-k2", bar(f"{sid}k2", ("worried",), "up", 4, 330), 660, 660, 2)
    h += L(f"{sid}-ar", A.svg('<path d="M20 60 H380 M20 60 l40 -36 M20 60 l40 36 M380 60 l-40 -36 M380 60 l-40 36" fill="none" stroke="#1d1712" stroke-width="30" stroke-linecap="round"/>'
                              '<path d="M20 60 H380 M20 60 l40 -36 M20 60 l40 36 M380 60 l-40 36 M380 60 l-40 -36" fill="none" stroke="#FFD23F" stroke-width="16" stroke-linecap="round"/>', "0 0 400 120", 360, 108), 360, 540, 5)
    h += big(f"{sid}-dd", "¡LAS DOS<br>A LA VEZ!", 300, 130, "y")
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-dd", .02, .3) + pop(f"#{sid}-ar", .2, .3)
    js += sway(f"#{sid}-k1", D, 35, .4) + sway(f"#{sid}-k2", D, 35, .45)
    js += f'tl.fromTo("#{sid}-ar",{{scaleX:.9}},{{scaleX:1.1,duration:.3,yoyo:true,repeat:{max(1,int(D/.3))}}},.5);'
    return h, js


def s_win(sid, D, split=.55):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    g1 += L(f"{sid}-k", F.keeper(f"{sid}k", ("neutral", "worried"), "up", "#43A047", w=360), 360, 650, 2)
    g1 += L(f"{sid}-a", bar(f"{sid}a", ("smug", "happy"), "point", 9, 400), 40, 760, 3)
    g1 += L(f"{sid}-ball", F.ball(f"{sid}bl", 130), 400, 1120, 4)
    g1 += big(f"{sid}-go", "¡GOL DE ORO!", 300, 130, "y")
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid, "#1E3A8A", "#0B1437"), 0, 0, 0)
    g2 += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "4", "2", "BARBADOS", "GRANADA", 860), 110, 300, 20)
    g2 += L(f"{sid}-tr", F.trophy(240), 420, 560, 4)
    g2 += L(f"{sid}-p1", bar(f"{sid}p1", ("happy",), "up", 10, 380), 20, 740, 3)
    g2 += L(f"{sid}-p2", bar(f"{sid}p2", ("happy",), "up", 9, 380, "rizos"), 680, 740, 3)
    cf_h, cf_js = confetti(sid, 30, t)
    g2 += cf_h
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-go", .02, .3) + hide(f"#{sid}-go")
    ts = .25
    js += shot(f"#{sid}-ball", ts, 760 - 400, 800 - 1120, .35, f"{sid}bl") + net_shake(f"#{sid}-goal", ts + .35)
    js += pop(f"#{sid}-go", ts + .3) + swap(f"{sid}k", 0, 1, ts + .3) + swap(f"{sid}a", 0, 1, ts + .4)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-sb", t + .02, .3) + pop(f"#{sid}-tr", t + .25, .4) + cf_js
    js += f'tl.fromTo("#{sid}-p1",{{y:0}},{{y:-60,duration:.2,yoyo:true,repeat:{max(1,int((D-t)/.2))},immediateRender:false}},{t:.2f});'
    js += f'tl.fromTo("#{sid}-p2",{{y:-60}},{{y:0,duration:.2,yoyo:true,repeat:{max(1,int((D-t)/.2))},immediateRender:false}},{t:.2f});'
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    h += L(f"{sid}-a", bar(f"{sid}a", ("think", "smug"), "chin", 10, 440), 320, 680, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 120), 700, 1130, 4)
    h += big(f"{sid}-q", "¿TE LO<br>HABRÍAS METIDO?", 280, 92, "y")
    h += L(f"{sid}-si", A.sign("SÍ", 260, wood=False), 140, 540, 21)
    h += L(f"{sid}-no", A.sign("NO", 260, wood=False), 680, 540, 21)
    js = cam(sid, D, 1.12, 1.0) + pop(f"#{sid}-q", .02)
    js += pop(f"#{sid}-si", D * .5) + pop(f"#{sid}-no", D * .5 + .25)
    js += swap(f"{sid}a", 0, 1, D * .5) + sway(f"#{sid}-a", D, 20, .6)
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "rule": s_rule, "need": s_need, "own": s_own, "tie": s_tie,
            "crazy": s_crazy, "defend": s_defend, "win": s_win, "loop": s_loop}

# efectos suaves (volumen ≤ 0,3)
SFX_AT = {"hook": [("whoosh", .05, .15), ("pop", "split", .18)], "real": [("pop", .05, .18), ("whoosh", "split", .15)],
          "rule": [("ding", .1, .15), ("boing", "split", .15)], "need": [("pop", "b", .15), ("buzz", "split", .1)],
          "own": [("pop", .05, .15), ("whoosh", "split", .15)], "tie": [("pito", .1, .12), ("ding", "split", .18)],
          "crazy": [("whoosh", .05, .12), ("boing", "split", .15)], "defend": [("whoosh", .05, .12)],
          "win": [("whoosh", .2, .15), ("ding", "split", .2), ("bubble", "x.8", .12)],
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
