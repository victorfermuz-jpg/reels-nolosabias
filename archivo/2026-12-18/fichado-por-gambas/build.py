"""HyperFrames: Fichado a cambio de su peso en gambas (Noruega 2002) (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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


KK = "#1E88E5"     # Kristensen (genérico, azul)
SELL = "#8E24AA"   # club que vende (genérico)
BUY = "#FB8C00"    # club de la isla (genérico)


def rain(sid, n, t, D, seed=5, z=6, w=130):
    """gambas que caen del cielo"""
    import random
    r = random.Random(seed)
    h, js = "", ""
    for i in range(n):
        x = r.randint(20, 940)
        h += L(f"{sid}-rn{i}", F.shrimp(w, f"{sid}rn{i}"), x, -200, z, "opacity:0")
        js += (f'tl.fromTo("#{sid}-rn{i}",{{y:0,rotation:{r.randint(-60,60)},opacity:1}},{{y:{r.randint(900,1300)},rotation:{r.randint(-300,300)},'
               f'opacity:1,duration:{r.uniform(1.0,1.8):.2f},ease:"power1.in",immediateRender:false}},{t+r.uniform(0,max(.1,D*.6)):.2f});')
    return h, js


def s_hook(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#00838F", "#00363A"), 0, 0, 0)
    h += big(f"{sid}-q", "¿FICHADO<br>POR...", 200, 130)
    h += big(f"{sid}-g", "¡GAMBAS!", 230, 170, "y")
    h += L(f"{sid}-p", F.player(f"{sid}p", KK, 9, ("neutral", "surprised"), "up", w=380), 350, 690, 3)
    h += L(f"{sid}-pl", F.shrimp_pile(320, f"{sid}pl"), 20, 800, 4)
    h += L(f"{sid}-pr", F.shrimp_pile(320, f"{sid}pr"), 740, 800, 4)
    rh, rjs = rain(sid, 10, t, D - t)
    h += rh
    js = cam(sid, D, 1.0, 1.1, 0, -15) + pop(f"#{sid}-q", .02, .3) + hide(f"#{sid}-g") + pop(f"#{sid}-pl", .1, .3) + pop(f"#{sid}-pr", .2, .3)
    js += out(f"#{sid}-q", t - .1) + pop(f"#{sid}-g", t, .3) + swap(f"{sid}p", 0, 1, t)
    js += rjs + shake(sid, t, 3, 12)
    return h, js


def s_real(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#B71C1C", "#3E0A0A"), 0, 0, 0)
    g1 += big(f"{sid}-m", "NORUEGA", 260, 140, "y")
    g1 += big(f"{sid}-y", "2002", 420, 200)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", KK, 9, ("smug",), "hips", w=360), 360, 720, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    g2 += L(f"{sid}-k", F.keeper(f"{sid}k", ("neutral", "surprised"), "up", w=300), 400, 610, 2)
    g2 += L(f"{sid}-p2", F.player(f"{sid}p2", KK, 9, ("smug", "happy"), "up", w=320), 20, 730, 3)
    g2 += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 380, 1110, 4)
    g2 += big(f"{sid}-de", "DELANTERO", 240, 130, "y")
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-m", .02, .3) + pop(f"#{sid}-y", .25, .3)
    js += f'tl.fromTo("#{sid}-p",{{x:400}},{{x:0,duration:.35,ease:"power2.out"}},.05);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-de", t + .02, .3)
    js += own_goal_shot(sid, f"#{sid}-ball", t + .25, 380, 1110, 860, 620) + spin(f"{sid}bl", .8, t + .25)
    js += swap(f"{sid}k", 0, 1, t + .35) + f'tl.to("#{sid}-k",{{x:-50,rotation:-10,duration:.3}},{t+.3:.2f});'
    js += swap(f"{sid}p2", 0, 1, t + .7) + jump(f"#{sid}-p2", t + .75, 2, 30)
    return h, js


def s_money(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#4A148C", "#1A0033"), 0, 0, 0)
    g1 += big(f"{sid}-d", "¿DINERO?", 240, 150, "y")
    g1 += L(f"{sid}-a", F.player(f"{sid}a", SELL, None, ("smug",), "point", w=380, pelo=""), 200, 690, 3)
    g1 += L(f"{sid}-mb", F.money_bag(270), 740, 520, 4)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#E65100", "#3E1A00"), 0, 0, 0)
    g2 += big(f"{sid}-n", "NO PUEDEN<br>PAGAR", 220, 130, "r")
    g2 += L(f"{sid}-b", F.player(f"{sid}b", BUY, None, ("worried", "surprised"), "hips", w=380, pelo="rizos", pelo_color="#9E9E9E"), 350, 690, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.1, 0, -15) + pop(f"#{sid}-d", .02, .3) + pop(f"#{sid}-mb", .2, .35)
    js += f'tl.fromTo("#{sid}-mb",{{rotation:-8}},{{rotation:8,duration:.25,yoyo:true,repeat:5,immediateRender:false}},.5);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-n", t + .02, .3) + swap(f"{sid}b", 0, 1, t + .5) + shake(sid, t + .5, 3, 10)
    return h, js


def s_idea(sid, D, split=.55):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_harbor(sid + "a"), 0, 0, 0)
    g1 += big(f"{sid}-i", "ISLA DE<br>PESCADORES", 180, 110)
    g1 += L(f"{sid}-bt", F.boat(440, f"{sid}bt"), 560, 760, 3)
    g1 += L(f"{sid}-b", F.player(f"{sid}b", BUY, None, ("think",), "chin", w=340, pelo="rizos", pelo_color="#9E9E9E"), 80, 700, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#FF8A65", "#BF360C"), 0, 0, 0)
    g2 += big(f"{sid}-g", "¡GAMBAS!", 220, 170, "y")
    g2 += L(f"{sid}-b2", F.player(f"{sid}b2", BUY, None, ("happy",), "up", w=380, pelo="rizos", pelo_color="#9E9E9E"), 350, 690, 3)
    g2 += L(f"{sid}-s1", F.shrimp(230, f"{sid}s1"), 640, 560, 4)
    g2 += L(f"{sid}-s2", F.shrimp(200, f"{sid}s2"), 90, 720, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-i", .02, .3)
    js += f'tl.fromTo("#{sid}-bt",{{rotation:-4,x:0}},{{rotation:4,x:-40,duration:.6,yoyo:true,repeat:{max(1,int(t/.6))},ease:"sine.inOut",immediateRender:false}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-g", t + .02, .3) + pop(f"#{sid}-s1", t + .15, .35) + pop(f"#{sid}-s2", t + .3, .35)
    js += f'tl.fromTo("#{sid}-s1",{{rotation:-12}},{{rotation:12,duration:.2,yoyo:true,repeat:5,immediateRender:false}},{t+.5:.2f});'
    return h, js


def s_weigh(sid, D, split=.4):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#00838F", "#00363A"), 0, 0, 0)
    g1 += big(f"{sid}-c", "¿CUÁNTAS?", 230, 150, "y")
    g1 += L(f"{sid}-pl", F.shrimp_pile(420, f"{sid}pl"), 600, 620, 4)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", KK, 9, ("think",), "chin", w=360), 120, 700, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#B71C1C", "#2A0505"), 0, 0, 0)
    g2 += big(f"{sid}-px", "¡PESAJE!", 120, 140, "y")
    g2 += L(f"{sid}-sc", F.scale_weigh(520, f"{sid}bs"), 280, 870, 2)
    g2 += L(f"{sid}-p2", F.player(f"{sid}p2", KK, 9, ("smug",), "up", w=330), 375, 350, 3)
    g2 += L(f"{sid}-r", F.referee(f"{sid}r", ("neutral",), "point", w=300), 20, 560, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-c", .02, .3) + pop(f"#{sid}-pl", .15, .35)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-px", t + .02, .3)
    js += f'tl.fromTo("#{sid}-p2",{{y:-300}},{{y:0,duration:.35,ease:"bounce.out"}},{t+.05:.2f});'
    js += f'tl.fromTo("#{sid}bs-n",{{rotation:-150}},{{rotation:60,duration:.6,ease:"back.out(3)",immediateRender:false}},{t+.35:.2f});'
    js += shake(sid, t + .38, 2, 10)
    return h, js


def s_result(sid, D, split=.45):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#1E3A8A", "#0B1437"), 0, 0, 0)
    g1 += big(f"{sid}-k", '<span id="' + sid + '-num">0</span> KG', 380, 230, "y")
    g1 += L(f"{sid}-sc", F.scale_weigh(520, f"{sid}bs"), 280, 760, 2)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#FF7043", "#7F1D00"), 0, 0, 0)
    g2 += big(f"{sid}-t", "75 KG DE<br>GAMBAS", 190, 120, "y")
    g2 += big(f"{sid}-cr", "¡CRUDAS!", 450, 100, "r")
    g2 += L(f"{sid}-pl", F.shrimp_pile(700, f"{sid}pl"), 190, 600, 2)
    rh, rjs = rain(sid, 8, t, D - t, seed=11)
    g2 += rh
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-k", .02, .3)
    js += counter(sid, f"{sid}-num", 0, 75, .05, max(.4, t - .3), fmt=False)
    js += f'tl.fromTo("#{sid}bs-n",{{rotation:-150}},{{rotation:60,duration:{max(.4,t-.3):.2f},ease:"power2.out"}},.05);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-t", t + .02, .3) + pop(f"#{sid}-pl", t + .1, .4, .3) + hide(f"#{sid}-cr") + pop(f"#{sid}-cr", t + (D - t) * .6, .3) + rjs + shake(sid, t + .1, 3, 12)
    return h, js


def s_goals(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-goal", F.goal(f"{sid}g", 900), 90, 560, 1)
    h += f'<div id="{sid}-plate" class="l" style="left:140px;top:150px;width:800px;height:330px;border-radius:30px;background:rgba(0,0,0,.55);z-index:19"></div>'
    h += big(f"{sid}-n", 'GOLES: <span id="' + sid + '-num">0</span>', 200, 150, "y")
    h += big(f"{sid}-m", "½ KILO<br>POR GOL", 170, 140, "y")
    h += L(f"{sid}-p", F.player(f"{sid}p", KK, 9, ("happy",), "up", w=340), 690, 720, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 600, 1110, 4)
    h += L(f"{sid}-s1", F.shrimp(200, f"{sid}s1"), 120, 800, 5)
    h += L(f"{sid}-s2", F.shrimp(200, f"{sid}s2"), 380, 760, 5)
    per = .5
    n = max(1, int(t / per))
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-n", .02, .3) + hide(f"#{sid}-m") + hide(f"#{sid}-s1") + hide(f"#{sid}-s2")
    js += counter(sid, f"{sid}-num", 0, 14, .05, max(.4, t - .3), fmt=False)
    js += (f'tl.fromTo("#{sid}-ball",{{x:0,y:0,scale:1}},{{x:{160-600},y:{620-1110},scale:.6,duration:{per:.2f},ease:"power2.out",repeat:{n-1},immediateRender:false}},0);')
    js += spin(f"{sid}bl", t, 0, 4) + hide(f"#{sid}-ball", t)
    js += out(f"#{sid}-n", t - .12) + pop(f"#{sid}-m", t, .3) + pop(f"#{sid}-s1", t + .15, .35) + pop(f"#{sid}-s2", t + .3, .35)
    return h, js


def s_joke(sid, D, split=.6):
    t = D * split
    h = L(f"{sid}-bg", F.bg_harbor(sid), 0, 0, 0)
    h += f'<div id="{sid}-plate" class="l" style="left:120px;top:170px;width:840px;height:200px;border-radius:30px;background:rgba(0,0,0,.45);z-index:19"></div>'
    h += big(f"{sid}-b", "¿BROMA...", 190, 150, "y")
    h += big(f"{sid}-s", "...O EN SERIO?", 200, 120, "r")
    h += L(f"{sid}-p", F.player(f"{sid}p", BUY, None, ("think", "surprised"), "chin", w=380, pelo="rizos", pelo_color="#9E9E9E"), 350, 690, 3)
    h += L(f"{sid}-s1", F.shrimp(200, f"{sid}s1"), 760, 520, 4)
    js = cam(sid, D, 1.0, 1.1, 0, -15) + pop(f"#{sid}-b", .02, .3) + hide(f"#{sid}-s") + pop(f"#{sid}-s1", .2, .3)
    js += f'tl.fromTo("#{sid}-p",{{rotation:-4}},{{rotation:4,duration:.4,yoyo:true,repeat:{max(1,int(D/.4))},ease:"sine.inOut",immediateRender:false}},0);'
    js += out(f"#{sid}-b", t - .12) + pop(f"#{sid}-s", t, .3) + swap(f"{sid}p", 0, 1, t) + blink(f"#{sid}p", [.5])
    return h, js


def s_summer(sid, D, split=.35):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#4A148C", "#1A0033"), 0, 0, 0)
    g1 += big(f"{sid}-q", "¡QUEJAS!", 240, 150, "r")
    g1 += L(f"{sid}-a", F.player(f"{sid}a", SELL, None, ("worried",), "point", w=380, pelo=""), 350, 690, 3)
    g2 = L(f"{sid}-bg2", F.bg_harbor(sid + "b"), 0, 0, 0)
    g2 += big(f"{sid}-v", "VERANO DE<br>MARISCO", 170, 130, "y")
    g2 += L(f"{sid}-p", F.player(f"{sid}p", KK, 9, ("happy",), "up", w=380), 350, 690, 3)
    g2 += L(f"{sid}-s1", F.shrimp(170, f"{sid}s1"), 650, 610, 4)
    g2 += L(f"{sid}-pl", F.shrimp_pile(300, f"{sid}pl"), 20, 990, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-q", .02, .3) + jump(f"#{sid}-a", .1, 3, 30)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-v", t + .02, .3) + pop(f"#{sid}-pl", t + .2, .35)
    js += f'tl.fromTo("#{sid}-s1",{{y:0,rotation:0}},{{y:-30,rotation:20,duration:.3,yoyo:true,repeat:{max(1,int((D-t)/.3))},ease:"sine.inOut",immediateRender:false}},{t:.2f});'
    js += bob(f"#{sid}-p", D, 10, .6)
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#00838F", "#00363A"), 0, 0, 0)
    h += big(f"{sid}-q", "¿POR GAMBAS?", 220, 120, "y")
    h += L(f"{sid}-p", F.player(f"{sid}p", KK, 9, ("think", "smug"), "chin", w=380), 350, 690, 3)
    h += L(f"{sid}-si", A.sign("SÍ", 260, wood=False), 50, 520, 21)
    h += L(f"{sid}-no", A.sign("NO", 260, wood=False), 770, 520, 21)
    h += L(f"{sid}-pl", F.shrimp_pile(300, f"{sid}pl"), 20, 1000, 4)
    js = cam(sid, D, 1.1, 1.0) + pop(f"#{sid}-q", .02) + pop(f"#{sid}-pl", .1)
    js += pop(f"#{sid}-si", D * .5) + pop(f"#{sid}-no", D * .5 + .25)
    js += swap(f"{sid}p", 0, 1, D * .5) + sway(f"#{sid}-p", D, 20, .6)
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "money": s_money, "idea": s_idea, "weigh": s_weigh, "result": s_result,
            "goals": s_goals, "joke": s_joke, "summer": s_summer, "loop": s_loop}

SFX_AT = {"hook": [("whoosh", .05, .15), ("boing", "split", .15)], "real": [("pop", .05, .18), ("whoosh", "split", .15)],
          "money": [("ding", .05, .15), ("buzz", "split", .1)],
          "idea": [("whoosh", .05, .12), ("bubble", "split", .15)],
          "weigh": [("pop", .05, .15), ("boing", "split", .15), ("pito", "split", .1)],
          "result": [("ding", .05, .15), ("pop", "split", .18)],
          "goals": [("whoosh", .05, .12), ("ding", "split", .15)],
          "joke": [("pop", .05, .15), ("boing", "split", .12)],
          "summer": [("buzz", .05, .1), ("bubble", "split", .12)],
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
