"""HyperFrames: Expulsado a los 2 segundos (Inglaterra 2000) (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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



TOD = "#1E88E5"    # equipo de Todd (genérico, azul)
RIV = "#E53935"    # rival (genérico, rojo)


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


def s_hook(sid, D, split=.5):
    t = D * split
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#B71C1C", "#3E0A0A"), 0, 0, 0)
    h += big(f"{sid}-q", "¡ROJA A LOS", 170, 130)
    h += big(f"{sid}-n", "2 SEGUNDOS", 320, 125, "y")
    h += L(f"{sid}-sw", F.stopwatch(f"{sid}st", 250, "0:00"), 760, 500, 4)
    h += L(f"{sid}-r", F.referee(f"{sid}r", ("smug",), "point", w=360), 40, 700, 3)
    h += L(f"{sid}-rc", F.red_card(f"{sid}rc", 190), 360, 520, 5)
    h += L(f"{sid}-p", F.player(f"{sid}p", TOD, 7, ("neutral", "surprised"), "down", w=360), 560, 700, 3)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-q", .02, .25) + pop(f"#{sid}-n", .15, .25) + card_up(f"#{sid}-rc", .05)
    js += setv(f"#{sid}st-t", "0:01", .5) + setv(f"#{sid}st-t", "0:02", 1.0)
    js += f'tl.fromTo("#{sid}st-n",{{rotation:0,svgOrigin:"150 170"}},{{rotation:24,svgOrigin:"150 170",duration:1.0,ease:"steps(2)"}},0);'
    js += swap(f"{sid}p", 0, 1, .6) + jump(f"#{sid}-p", .6, 1, 40) + shake(sid, 1.0, 3, 12)
    js += f'tl.fromTo("#{sid}-rc",{{rotation:8}},{{rotation:-8,duration:.2,yoyo:true,repeat:{max(1,int((D-1.2)/.2))},immediateRender:false}},1.2);'
    return h, js


def setv(sel, v, t):
    return f'tl.set("{sel}",{{textContent:"{v}"}},{t:.2f});'


def s_real(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#1565C0", "#0B1437"), 0, 0, 0)
    g1 += big(f"{sid}-m", "LEE TODD", 250, 160, "y")
    g1 += L(f"{sid}-p", F.player(f"{sid}p", TOD, 7, ("smug",), "hips", w=380), 350, 690, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 140, 170, 800, 420)
    g2 += big(f"{sid}-i", "INGLATERRA", 200, 120)
    g2 += big(f"{sid}-y", "2000", 350, 190, "y")
    g2 += L(f"{sid}-p2", F.player(f"{sid}p2", TOD, 7, ("happy",), "up", w=340), 80, 720, 3)
    g2 += L(f"{sid}-p3", F.player(f"{sid}p3", RIV, 4, ("neutral",), "hips", w=340, pelo="rizos"), 660, 720, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-m", .02, .3)
    js += f'tl.fromTo("#{sid}-p",{{x:420}},{{x:0,duration:.35,ease:"power2.out"}},.05);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-i", t + .02, .25) + pop(f"#{sid}-y", t + .2, .3) + jump(f"#{sid}-p2", t + .3, 2, 30)
    return h, js


def s_whistle(sid, D, a=.4, split=.7):
    ta, t = D * a, D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += L(f"{sid}-sg", A.sign("DOMINGO", 520), 280, 200, 21)
    g1 += plate(sid, "pl", 170, 380, 740, 230)
    g1 += big(f"{sid}-af", "LIGA DE<br>AFICIONADOS", 400, 90)
    g1 += L(f"{sid}-r", F.referee(f"{sid}r", ("neutral", "smug"), "hips", w=340), 370, 700, 3)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", TOD, 7, ("neutral",), "down", w=320), 30, 730, 3)
    g1 += L(f"{sid}-p2", F.player(f"{sid}p2", RIV, 4, ("neutral",), "down", w=320, pelo="rizos"), 730, 730, 3)
    g1 += L(f"{sid}-ball", F.ball(f"{sid}bl", 110), 485, 1130, 4)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#FFB300", "#E65100"), 0, 0, 0)
    g2 += big(f"{sid}-pi", "¡PIIIIII!", 200, 170, "y")
    g2 += L(f"{sid}-wh", F.whistle(520), 140, 600, 4)
    g2 += L(f"{sid}-w", F.sound_waves(f"{sid}sw", 340), 660, 480, 4, "transform-origin:0 50%")
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-sg", .02, .3) + pop(f"#{sid}-af", .15, .3)
    js += out(f"#{sid}-af", ta - .1) + out(f"#{sid}-pl", ta - .1) + swap(f"{sid}r", 0, 1, ta) + f'tl.to("#{sid}-r",{{y:-20,duration:.15,yoyo:true,repeat:1}},{ta:.2f});'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-pi", t + .02, .25) + pop(f"#{sid}-wh", t, .25)
    js += f'tl.fromTo("#{sid}-w",{{scale:.8}},{{scale:1.15,duration:.12,yoyo:true,repeat:{max(1,int((D-t)/.12))},ease:"none",immediateRender:false}},{t+.05:.2f});'
    js += shake(sid, t + .05, 5, 14)
    return h, js


def s_taco(sid, D, split=.55):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += big(f"{sid}-al", "JUSTO AL LADO", 220, 115, "y")
    g1 += L(f"{sid}-r", F.referee(f"{sid}r", ("neutral",), "hips", w=360), 560, 700, 3)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", TOD, 7, ("worried",), "up", w=360), 90, 700, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#1565C0", "#0B1437"), 0, 0, 0)
    g2 += L(f"{sid}-bb", F.speech_bubble("¡#@%&!", 600), 360, 260, 5)
    g2 += L(f"{sid}-p2", F.player(f"{sid}p2", TOD, 7, ("worried", "surprised"), "point", w=380), 120, 690, 3)
    g2 += L(f"{sid}-r2", F.referee(f"{sid}r2", ("neutral", "surprised"), "down", w=320), 720, 720, 2)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-al", .02, .3)
    js += f'tl.fromTo("#{sid}-p",{{rotation:-3}},{{rotation:3,duration:.1,yoyo:true,repeat:{max(1,int(t/.1))},immediateRender:false}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-bb", t + .05, .3) + shake(sid, t + .1, 3, 12)
    js += swap(f"{sid}r2", 0, 1, t + .5) + swap(f"{sid}p2", 0, 1, t + .5)
    return h, js


def s_red(sid, D, split=.45):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += big(f"{sid}-np", "NI LO PIENSA", 230, 120)
    g1 += L(f"{sid}-r", F.referee(f"{sid}r", ("smug",), "hips", w=400), 340, 680, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#B71C1C", "#2A0505"), 0, 0, 0)
    g2 += big(f"{sid}-ro", "¡ROJA!", 170, 180, "r")
    g2 += L(f"{sid}-rc", F.red_card(f"{sid}rc", 300), 120, 450, 5)
    g2 += L(f"{sid}-sw", F.stopwatch(f"{sid}st", 280, "0:02"), 680, 470, 5)
    g2 += L(f"{sid}-p", F.player(f"{sid}p", TOD, 7, ("surprised",), "up", w=360), 360, 730, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-np", .02, .3) + f'tl.fromTo("#{sid}-r",{{rotation:-3}},{{rotation:3,duration:.3,yoyo:true,repeat:3,immediateRender:false}},.1);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-ro", t + .02, .25) + card_up(f"#{sid}-rc", t + .05) + pop(f"#{sid}-sw", t + .35, .3)
    js += shake(sid, t + .1, 4, 14) + jump(f"#{sid}-p", t + .2, 1, 50)
    return h, js


def s_record(sid, D, split=.6):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#4A148C", "#1A0033"), 0, 0, 0)
    g1 += big(f"{sid}-lr", "LA MÁS<br>RÁPIDA", 180, 150, "y")
    g1 += L(f"{sid}-sw", F.stopwatch(f"{sid}st", 360, "0:02"), 360, 600, 4)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#FFB300", "#E65100"), 0, 0, 0)
    g2 += big(f"{sid}-h", "DE LA<br>HISTORIA", 180, 140)
    g2 += L(f"{sid}-tr", F.trophy(340), 80, 560, 4)
    g2 += L(f"{sid}-p", F.player(f"{sid}p", TOD, 7, ("smug",), "hips", w=360), 560, 700, 3)
    cf_h, cf_js = confetti(sid, 24, t)
    g2 += cf_h
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.1, 0, -10) + pop(f"#{sid}-lr", .02, .3) + pop(f"#{sid}-sw", .1, .3)
    js += f'tl.fromTo("#{sid}st-n",{{rotation:0,svgOrigin:"150 170"}},{{rotation:720,svgOrigin:"150 170",duration:{t:.2f},ease:"none"}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-h", t + .02, .25) + pop(f"#{sid}-tr", t + .1, .35) + cf_js
    return h, js


def s_ban(sid, D, split=.6):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#37474F", "#111"), 0, 0, 0)
    g1 += plate(sid, "pl", 90, 170, 900, 360)
    g1 += big(f"{sid}-s", "SANCIÓN", 190, 110, "r")
    g1 += big(f"{sid}-d", 'DÍAS: <span id="' + sid + '-num">0</span>', 330, 150, "y")
    g1 += L(f"{sid}-p", F.player(f"{sid}p", TOD, 7, ("worried",), "down", w=380), 350, 690, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#2E7D32", "#0B2E0D"), 0, 0, 0)
    g2 += big(f"{sid}-m", "MULTA", 190, 130, "r")
    g2 += big(f"{sid}-l", "27 LIBRAS", 350, 140, "y")
    g2 += L(f"{sid}-mb", F.money_bag(280, "£"), 700, 600, 4)
    g2 += L(f"{sid}-p2", F.player(f"{sid}p2", TOD, 7, ("worried",), "hips", w=360), 120, 700, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-s", .02, .25) + pop(f"#{sid}-d", .1, .25)
    js += counter(sid, f"{sid}-num", 0, 35, .15, max(.4, t - .4), fmt=False)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-m", t + .02, .25) + pop(f"#{sid}-l", t + .2, .3) + pop(f"#{sid}-mb", t + .3, .3)
    js += f'tl.fromTo("#{sid}-mb",{{rotation:-8}},{{rotation:8,duration:.25,yoyo:true,repeat:3,immediateRender:false}},{t+.6:.2f});'
    return h, js


def s_nopay(sid, D):
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#B71C1C", "#3E0A0A"), 0, 0, 0)
    h += big(f"{sid}-n", "¡NO PAGO!", 220, 160, "r")
    h += L(f"{sid}-p", F.player(f"{sid}p", TOD, 7, ("worried", "smug"), "hips", w=400), 340, 680, 3)
    h += L(f"{sid}-mb", F.money_bag(220, "£"), 60, 600, 4)
    h += L(f"{sid}-x", '<div style="font:900 260px Nunito;color:#FF5A4E;-webkit-text-stroke:14px #1d1712;paint-order:stroke fill">✕</div>', 70, 520, 5)
    js = cam(sid, D, 1.0, 1.1, 0, -15) + pop(f"#{sid}-n", .3, .3) + pop(f"#{sid}-mb", .05, .3) + pop(f"#{sid}-x", .5, .3)
    js += swap(f"{sid}p", 0, 1, D * .5) + shake(sid, .3, 3, 10)
    js += f'tl.fromTo("#{sid}-p",{{rotation:-4}},{{rotation:4,duration:.2,yoyo:true,repeat:{max(1,int(D/.2))},immediateRender:false}},0);'
    return h, js


def s_score(sid, D, split=.7):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#1565C0", "#0B1437"), 0, 0, 0)
    g1 += big(f"{sid}-lm", "¿LO MEJOR?", 160, 120, "y")
    g1 += L(f"{sid}-sb", F.scoreboard(f"{sid}sb", "0", "0", "SU EQUIPO", "RIVAL", 860), 110, 340, 5)
    g1 += L(f"{sid}-p", F.player(f"{sid}p", TOD, 9, ("happy",), "up", w=340), 80, 720, 3)
    g1 += L(f"{sid}-p2", F.player(f"{sid}p2", TOD, 11, ("happy",), "up", w=340, pelo="rizos"), 660, 720, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 190, 180, 700, 220)
    g2 += big(f"{sid}-se", "SIN ÉL", 200, 170, "r")
    g2 += L(f"{sid}-p3", F.player(f"{sid}p3", TOD, 7, ("worried",), "down", w=380), 350, 700, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-lm", .02, .25) + pop(f"#{sid}-sb", .2, .3)
    tc = max(.6, D * .3)
    js += counter(sid, f"{sid}sb-l", 0, 11, tc, max(.4, t - tc - .2), fmt=False) + setv(f"#{sid}sb-r", "2", tc + .3)
    js += jump(f"#{sid}-p", tc + .3, 3, 30) + jump(f"#{sid}-p2", tc + .4, 3, 30)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-se", t + .02, .25)
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#B71C1C", "#3E0A0A"), 0, 0, 0)
    h += big(f"{sid}-q", "¿ROJA?", 200, 170, "r")
    h += L(f"{sid}-r", F.referee(f"{sid}r", ("think", "smug"), "point", w=380), 350, 690, 3)
    h += L(f"{sid}-rc", F.red_card(f"{sid}rc", 160), 720, 640, 5)
    h += L(f"{sid}-si", A.sign("SÍ", 260, wood=False), 50, 470, 21)
    h += L(f"{sid}-no", A.sign("NO", 260, wood=False), 770, 470, 21)
    js = cam(sid, D, 1.1, 1.0) + pop(f"#{sid}-q", .02) + card_up(f"#{sid}-rc", .1)
    js += pop(f"#{sid}-si", D * .5) + pop(f"#{sid}-no", D * .5 + .25)
    js += swap(f"{sid}r", 0, 1, D * .5) + sway(f"#{sid}-r", D, 20, .6)
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "whistle": s_whistle, "taco": s_taco, "red": s_red, "record": s_record,
            "ban": s_ban, "nopay": s_nopay, "score": s_score, "loop": s_loop}

SFX_AT = {"hook": [("pito", .02, .12), ("boing", "x.5", .15)], "real": [("pop", .05, .18), ("whoosh", "split", .15)],
          "whistle": [("pop", .05, .15), ("pito", "split", .2)],
          "taco": [("whoosh", .05, .12), ("buzz", "split", .15)],
          "red": [("pop", .05, .12), ("boing", "split", .15)],
          "record": [("ding", .05, .15), ("pop", "split", .18)],
          "ban": [("whoosh", .05, .12), ("ding", "split", .15)],
          "nopay": [("buzz", .3, .12)],
          "score": [("pop", .05, .15), ("ding", "x.5", .15), ("boing", "split", .12)],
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
