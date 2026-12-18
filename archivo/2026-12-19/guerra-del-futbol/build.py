"""HyperFrames: La guerra del fútbol (1969) (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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


SAL = "#FB8C00"    # El Salvador (genérico, naranja)
HON = "#8E24AA"    # Honduras (genérico, morado)


def setv(sel, v, t):
    return f'tl.set("{sel}",{{textContent:"{v}"}},{t:.2f});'


def pulse(sel, t0, D, per=.3, s0=.92, s1=1.08):
    n = max(1, int((D - t0) / per))
    return f'tl.fromTo("{sel}",{{scale:{s0}}},{{scale:{s1},duration:{per:.2f},yoyo:true,repeat:{n},ease:"sine.inOut",immediateRender:false}},{t0:.2f});'


def lean(sel, D, deg=4, per=.25, t0=0):
    return f'tl.fromTo("{sel}",{{rotation:-{deg}}},{{rotation:{deg},duration:{per:.2f},yoyo:true,repeat:{max(1,int((D-t0)/per))},immediateRender:false}},{t0:.2f});'


def s_hook(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_pitch(sid + "a"), 0, 0, 0)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#B71C1C", "#2A0505"), 0, 0, 0)
    g2 += L(f"{sid}-bm", F.boom(f"{sid}bm", 520, "¡BUM!"), 280, 470, 3)
    h += grp(sid, "g2", g2, False, 1)
    h += plate(sid, "pl", 60, 150, 960, 330)
    h += big(f"{sid}-q", "DE UN PARTIDO", 170, 112)
    h += big(f"{sid}-n", "A UNA GUERRA", 310, 124, "r")
    h += L(f"{sid}-p", F.player(f"{sid}p", SAL, 9, ("neutral", "surprised"), "hips", w=340), 20, 720, 4)
    h += L(f"{sid}-p2", F.player(f"{sid}p2", HON, 10, ("neutral", "surprised"), "hips", w=340, pelo="rizos"), 720, 720, 4)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 120), 480, 930, 5)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-q", .02, .2) + pop(f"#{sid}-n", .12, .2)
    js += kick_loop(sid, f"{sid}-ball", t, -200, 200, .5, -90)
    js += f'tl.set("#{sid}-g2",{{opacity:1}},{t:.2f});tl.set("#{sid}-bg",{{opacity:0}},{t:.2f});tl.set("#{sid}-pl",{{opacity:0}},{t:.2f});'
    js += pop(f"#{sid}-bm", t, .3) + pulse(f"#{sid}bm-b", t + .3, D, .25) + shake(sid, t, 4, 16)
    js += swap(f"{sid}p", 0, 1, t) + swap(f"{sid}p2", 0, 1, t) + jump(f"#{sid}-p", t, 1, 40) + jump(f"#{sid}-p2", t, 1, 40)
    js += f'tl.to("#{sid}-ball",{{opacity:0,duration:.1}},{t:.2f});'
    return h, js


def s_real(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#1565C0", "#0B1437"), 0, 0, 0)
    g1 += big(f"{sid}-y", "1969", 330, 260, "y")
    g1 += L(f"{sid}-bl", F.ball(f"{sid}bl", 300), 390, 720, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 60, 150, 960, 440)
    g2 += big(f"{sid}-s", "EL SALVADOR", 170, 108, "y")
    g2 += big(f"{sid}-vs", "VS", 300, 90)
    g2 += big(f"{sid}-h", "HONDURAS", 410, 120, "y")
    g2 += L(f"{sid}-p", F.player(f"{sid}p", SAL, 9, ("smug",), "hips", w=340), 30, 720, 3)
    g2 += L(f"{sid}-p2", F.player(f"{sid}p2", HON, 10, ("smug",), "hips", w=340, pelo="rizos"), 710, 720, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-y", .02, .3) + pop(f"#{sid}-bl", .1, .3)
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:360,svgOrigin:"100 100",duration:{t:.2f},ease:"none"}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-s", t + .02, .2) + pop(f"#{sid}-vs", t + .15, .2) + pop(f"#{sid}-h", t + .3, .2)
    js += f'tl.fromTo("#{sid}-p",{{x:-300}},{{x:0,duration:.3,ease:"power2.out"}},{t:.2f});tl.fromTo("#{sid}-p2",{{x:300}},{{x:0,duration:.3,ease:"power2.out"}},{t:.2f});'
    return h, js


def s_ida(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#2E7D32", "#0B2E0D"), 0, 0, 0)
    g1 += big(f"{sid}-e", "ELIMINATORIA", 190, 104)
    g1 += big(f"{sid}-m", "MUNDIAL", 320, 150, "y")
    g1 += L(f"{sid}-tr", F.trophy(340), 370, 560, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#6A1B9A", "#1A0033"), 0, 0, 0)
    g2 += big(f"{sid}-i", "IDA", 150, 150, "y")
    g2 += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "0", "0", "HONDURAS", "EL SALVADOR", 860), 110, 340, 5)
    g2 += L(f"{sid}-p", F.player(f"{sid}p", HON, 10, ("happy",), "up", w=340, pelo="rizos"), 40, 720, 3)
    g2 += L(f"{sid}-p2", F.player(f"{sid}p2", SAL, 9, ("worried",), "down", w=340), 700, 720, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-e", .02, .2) + pop(f"#{sid}-m", .15, .25) + pop(f"#{sid}-tr", .2, .3)
    js += f'tl.fromTo("#{sid}-tr",{{rotation:-6}},{{rotation:6,duration:.25,yoyo:true,repeat:{max(1,int(t/.25))},immediateRender:false}},.5);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-i", t + .02, .2) + pop(f"#{sid}-sb", t + .1, .25)
    js += setv(f"#{sid}sb-l", "1", t + .6) + jump(f"#{sid}-p", t + .6, 3, 30)
    return h, js


def s_vuelta(sid, D):
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#E65100", "#3E1500"), 0, 0, 0)
    h += big(f"{sid}-v", "VUELTA", 150, 150, "y")
    h += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "0", "0", "EL SALVADOR", "HONDURAS", 860), 110, 340, 5)
    h += L(f"{sid}-p", F.player(f"{sid}p", SAL, 9, ("happy",), "up", w=340), 40, 720, 3)
    h += L(f"{sid}-p2", F.player(f"{sid}p2", HON, 10, ("worried",), "down", w=340, pelo="rizos"), 700, 720, 3)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-v", .02, .2) + pop(f"#{sid}-sb", .05, .25)
    js += setv(f"#{sid}sb-l", "1", .4) + setv(f"#{sid}sb-l", "2", .8) + setv(f"#{sid}sb-l", "3", 1.2)
    js += pulse(f"#{sid}-sb", .4, 1.4, .2, 1, 1.05) + jump(f"#{sid}-p", .4, 4, 34)
    return h, js


def s_desempate(sid, D, split=.6, b=.8):
    t = D * split
    tb = max(t + .5, D * b)
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += plate(sid, "pl", 120, 150, 840, 380)
    g1 += big(f"{sid}-d", "DESEMPATE", 170, 130, "y")
    g1 += big(f"{sid}-mx", "EN MÉXICO", 330, 120)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", SAL, 9, ("think",), "hips", w=340), 30, 720, 3)
    g1 += L(f"{sid}-p2", F.player(f"{sid}p2", HON, 10, ("think",), "hips", w=340, pelo="rizos"), 710, 720, 3)
    g1 += L(f"{sid}-ball", F.ball(f"{sid}bl", 120), 480, 930, 4)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#FFB300", "#E65100"), 0, 0, 0)
    g2 += big(f"{sid}-pr", "¡PRÓRROGA!", 160, 120, "y")
    g2 += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "3", "2", "EL SALVADOR", "HONDURAS", 860, "120'"), 110, 330, 5)
    g2 += L(f"{sid}-p3", F.player(f"{sid}p3", SAL, 9, ("happy",), "up", w=340), 40, 720, 3)
    g2 += L(f"{sid}-p4", F.player(f"{sid}p4", SAL, 7, ("happy",), "up", w=340, pelo=""), 700, 720, 3)
    cf_h, cf_js = confetti(sid, 22, t)
    g2 += cf_h
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-d", .02, .2) + pop(f"#{sid}-mx", .15, .2)
    js += kick_loop(sid, f"{sid}-ball", t, -200, 200, .6, -90)
    js += hide(f"#{sid}-pr") + cut(sid, "g1", "g2", t) + pop(f"#{sid}-pr", tb, .2) + pop(f"#{sid}-sb", t + .02, .25) + cf_js
    js += jump(f"#{sid}-p3", t + .2, 3, 34) + jump(f"#{sid}-p4", t + .3, 3, 34)
    return h, js


def s_tension(sid, D):
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#37474F", "#111"), 0, 0, 0)
    h += big(f"{sid}-y", "YA VENÍAN", 170, 130)
    h += big(f"{sid}-e", "ENFRENTADOS", 310, 112, "r")
    h += L(f"{sid}-p", F.player(f"{sid}p", SAL, 9, ("worried",), "point", w=360), 40, 700, 3)
    h += L(f"{sid}-p2", F.player(f"{sid}p2", HON, 10, ("worried",), "hips", w=360, pelo="rizos"), 680, 700, 3)
    h += L(f"{sid}-bm", F.boom(f"{sid}bm", 260, "!!"), 410, 560, 4)
    js = cam(sid, D, 1.0, 1.1, 0, -10) + pop(f"#{sid}-y", .02, .2) + pop(f"#{sid}-e", .15, .25) + pop(f"#{sid}-bm", .4, .3)
    js += f'tl.fromTo("#{sid}-p",{{x:-80}},{{x:30,duration:.5,ease:"power2.out"}},.1);tl.fromTo("#{sid}-p2",{{x:80}},{{x:-30,duration:.5,ease:"power2.out"}},.1);'
    js += pulse(f"#{sid}bm-b", .7, D, .2) + shake(sid, .6, 3, 10)
    return h, js


def s_war(sid, D, split=.55):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#B71C1C", "#2A0505"), 0, 0, 0)
    g1 += big(f"{sid}-g", "¡GUERRA!", 180, 170, "r")
    g1 += L(f"{sid}-bm", F.boom(f"{sid}bm", 620, "¡BUM!"), 230, 450, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#37474F", "#111"), 0, 0, 0)
    g2 += big(f"{sid}-h", "100 HORAS", 170, 150, "y")
    g2 += big(f"{sid}-d", "UNOS 4 DÍAS", 340, 90)
    g2 += L(f"{sid}-sw", F.stopwatch(f"{sid}st", 400, "100 H"), 340, 520, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-g", .02, .2) + pop(f"#{sid}-bm", .05, .3)
    js += pulse(f"#{sid}bm-b", .35, t, .2) + shake(sid, .1, 5, 16)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-h", t + .02, .2) + pop(f"#{sid}-d", t + .2, .2) + pop(f"#{sid}-sw", t + .1, .3)
    js += f'tl.fromTo("#{sid}st-n",{{rotation:0,svgOrigin:"150 170"}},{{rotation:1080,svgOrigin:"150 170",duration:{max(.3,D-t):.2f},ease:"none"}},{t:.2f});'
    return h, js


def s_name(sid, D, split=.4):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#1565C0", "#0B1437"), 0, 0, 0)
    g1 += big(f"{sid}-u", "UN PERIODISTA", 200, 110, "y")
    g1 += L(f"{sid}-p", F.player(f"{sid}p", "#78909C", None, ("think",), "point", w=380, pelo="corto", pelo_color="#6D4C41"), 340, 690, 3)
    g1 += L(f"{sid}-mc", F.microphone(130), 760, 760, 4)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#FFB300", "#E65100"), 0, 0, 0)
    g2 += L(f"{sid}-np", F.newspaper(760, "LA GUERRA<br>DEL FÚTBOL"), 160, 300, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-u", .02, .2) + pop(f"#{sid}-mc", .2, .25)
    js += cut(sid, "g1", "g2", t)
    js += f'tl.fromTo("#{sid}-np",{{scale:.2,rotation:-200,opacity:0}},{{scale:1,rotation:-5,opacity:1,duration:.45,ease:"back.out(1.6)"}},{t:.2f});'
    js += shake(sid, t + .45, 2, 10)
    return h, js


def s_twist(sid, D, split=.35):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#4A148C", "#1A0033"), 0, 0, 0)
    g1 += big(f"{sid}-q", "¿Y EN EL<br>MUNDIAL?", 170, 140, "y")
    g1 += L(f"{sid}-tr", F.trophy(360), 360, 560, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#37474F", "#111"), 0, 0, 0)
    g2 += big(f"{sid}-d", "3 DERROTAS", 160, 120, "r")
    g2 += big(f"{sid}-g", "0 GOLES", 310, 160, "y")
    g2 += L(f"{sid}-p", F.player(f"{sid}p", SAL, 9, ("worried",), "down", w=380), 350, 690, 3)
    g2 += L(f"{sid}-bl", F.ball(f"{sid}bl", 170), 90, 600, 4)
    g2 += L(f"{sid}-x", '<div style="font:900 240px Nunito;color:#FF5A4E;-webkit-text-stroke:14px #1d1712;paint-order:stroke fill">✕</div>', 70, 520, 5)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-q", .02, .2) + pop(f"#{sid}-tr", .1, .3)
    js += f'tl.fromTo("#{sid}-tr",{{rotation:-6}},{{rotation:6,duration:.25,yoyo:true,repeat:{max(1,int(t/.25))},immediateRender:false}},.3);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-d", t + .02, .2) + pop(f"#{sid}-g", t + .5, .25) + pop(f"#{sid}-bl", t + .3, .2) + pop(f"#{sid}-x", t + .7, .25)
    js += lean(f"#{sid}-p", D, 3, .3, t)
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += plate(sid, "pl", 120, 150, 840, 330)
    h += big(f"{sid}-q", "¿SOLO LA<br>CHISPA?", 170, 130, "y")
    h += L(f"{sid}-bm", F.boom(f"{sid}bm", 340, ""), 370, 640, 3)
    h += L(f"{sid}-bl", F.ball(f"{sid}bl", 170), 455, 725, 4)
    h += L(f"{sid}-p", F.player(f"{sid}p", SAL, 9, ("think", "smug"), "chin", w=330), 20, 740, 3)
    h += L(f"{sid}-p2", F.player(f"{sid}p2", HON, 10, ("think", "smug"), "chin", w=330, pelo="rizos"), 730, 740, 3)
    js = cam(sid, D, 1.08, 1.0) + pop(f"#{sid}-q", .02, .2) + pop(f"#{sid}-bm", .1, .3) + pop(f"#{sid}-bl", .2, .25)
    js += pulse(f"#{sid}bm-b", .4, D, .22) + swap(f"{sid}p", 0, 1, D * .5) + swap(f"{sid}p2", 0, 1, D * .5)
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:360,svgOrigin:"100 100",duration:{D:.2f},ease:"none"}},0);'
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "ida": s_ida, "vuelta": s_vuelta, "desempate": s_desempate,
            "tension": s_tension, "war": s_war, "name": s_name, "twist": s_twist, "loop": s_loop}

SFX_AT = {"hook": [("pito", .02, .12), ("boing", "split", .15)], "real": [("pop", .05, .15), ("whoosh", "split", .15)],
          "ida": [("pop", .05, .12), ("ding", "split", .15)], "vuelta": [("ding", .4, .12), ("ding", .8, .12), ("ding", 1.2, .15)],
          "desempate": [("whoosh", .05, .12), ("pito", "split", .15)], "tension": [("buzz", .4, .12)],
          "war": [("boing", .05, .15), ("whoosh", "split", .12)], "name": [("whoosh", "split", .15)],
          "twist": [("pop", .05, .12), ("buzz", "split", .12)], "loop": [("pop", .1, .15)]}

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
