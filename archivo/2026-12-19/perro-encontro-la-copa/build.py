"""HyperFrames: El perro que encontró la Copa (Londres 1966) (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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


def plate(sid, name, x, y, w, h, z=19):
    return f'<div id="{sid}-{name}" class="l" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:30px;background:rgba(0,0,0,.5);z-index:{z}"></div>'


def setv(sel, v, t):
    return f'tl.set("{sel}",{{textContent:"{v}"}},{t:.2f});'


def wag(cid, D, t0=0):
    """cola del perro moviéndose"""
    n = max(1, int((D - t0) / .14))
    return f'tl.fromTo("#{cid}-tail",{{rotation:-18}},{{rotation:22,duration:.14,yoyo:true,repeat:{n},ease:"sine.inOut",immediateRender:false}},{t0:.2f});'


def sniff(cid, t, D):
    n = max(1, int(D / .12))
    return f'tl.fromTo("#{cid}-head",{{rotation:0,y:0}},{{rotation:6,y:6,duration:.12,yoyo:true,repeat:{n},ease:"sine.inOut",immediateRender:false}},{t:.2f});'


def walk(sel, D, per=.3, amp=10):
    n = max(1, int(D / per))
    return f'tl.fromTo("{sel}",{{y:0}},{{y:-{amp},duration:{per/2:.2f},yoyo:true,repeat:{n*2-1},ease:"sine.inOut",immediateRender:false}},0);'


def flashes(sid, t0, D, n=5):
    h = f'<div id="{sid}-fx" class="full" style="background:#fff;opacity:0;z-index:30"></div>'
    js = "".join(f'tl.fromTo("#{sid}-fx",{{opacity:.75}},{{opacity:0,duration:.18,immediateRender:false}},{t0 + k*(D-t0)/n:.2f});' for k in range(n))
    return h, js


OWN = "#6D4C41"   # dueño (chaqueta marrón)
ENG = "#ECEFF1"   # selección (blanca genérica)


def owner(cid, exprs=("neutral",), arms="down", w=380):
    return A.character(cid, hat_kind=F.hair("corto", "#4E342E"), shirt=OWN, exprs=exprs, arms=arms, w=w)


def s_hook(sid, D, split=.6):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#F9A825", "#8D3B00"), 0, 0, 0)
    g1 += big(f"{sid}-q", "UN PERRO", 170, 140, "y")
    g1 += big(f"{sid}-n", "ENCONTRÓ<br>LA COPA", 330, 110)
    g1 += L(f"{sid}-tr", F.trophy(300), 640, 600, 4)
    g1 += L(f"{sid}-d", F.dog(f"{sid}d", 560), 60, 600, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 120, 170, 840, 380)
    g2 += big(f"{sid}-v", "¡PASÓ DE<br>VERDAD!", 200, 130, "y")
    g2 += L(f"{sid}-d2", F.dog(f"{sid}d2", 520), 280, 640, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-q", .0, .25) + pop(f"#{sid}-n", .12, .25) + pop(f"#{sid}-tr", .05, .3)
    js += wag(f"{sid}d", t) + f'tl.fromTo("#{sid}-tr",{{rotation:-6}},{{rotation:6,duration:.25,yoyo:true,repeat:{max(1,int(t/.25))},immediateRender:false}},.4);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-v", t + .02, .25) + jump(f"#{sid}-d2", t + .1, 2, 50) + wag(f"{sid}d2", D, t)
    return h, js


def s_stolen(sid, D, a=.4, split=.7):
    ta, t = D * a, D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#546E7A", "#1C262B"), 0, 0, 0)
    g1 += L(f"{sid}-sg", A.sign("LONDRES", 520), 280, 190, 21)
    g1 += big(f"{sid}-y", "1966", 360, 200, "y")
    g1 += big(f"{sid}-m", "4 MESES<br>ANTES", 330, 130, "y")
    g1 += L(f"{sid}-pe", A.pedestal(360), 360, 900, 3)
    g1 += L(f"{sid}-tr", F.trophy(260), 410, 660, 4)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#B71C1C", "#2A0505"), 0, 0, 0)
    g2 += big(f"{sid}-r", "¡ROBADA!", 190, 170, "r")
    g2 += L(f"{sid}-pe2", A.pedestal(360), 360, 900, 3)
    g2 += big(f"{sid}-qm", "?", 560, 300, "y")
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-sg", .02, .3) + pop(f"#{sid}-y", .15, .3) + hide(f"#{sid}-m")
    js += out(f"#{sid}-y", ta - .1) + pop(f"#{sid}-m", ta, .25)
    js += f'tl.fromTo("#{sid}-tr",{{y:0}},{{y:-20,duration:.5,yoyo:true,repeat:5,ease:"sine.inOut",immediateRender:false}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-r", t + .02, .25) + pop(f"#{sid}-qm", t + .2, .3) + shake(sid, t + .05, 4, 14)
    return h, js


def s_police(sid, D, split=.65):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_park(sid + "a"), 0, 0, 0)
    g1 += plate(sid, "pl", 130, 170, 820, 220)
    g1 += big(f"{sid}-b", "LA BUSCAN", 200, 130, "y")
    g1 += L(f"{sid}-p1", F.police(f"{sid}p1", ("think",), "chin", w=340), 60, 690, 3)
    g1 += L(f"{sid}-p2", F.police(f"{sid}p2", ("neutral",), "point", w=340), 680, 690, 3)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#37474F", "#111"), 0, 0, 0)
    g2 += big(f"{sid}-n", "NADA", 220, 220, "r")
    g2 += L(f"{sid}-p3", F.police(f"{sid}p3", ("worried",), "hips", w=380), 350, 690, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-b", .02, .25)
    js += sway(f"#{sid}-p1", t, 40, .5) + sway(f"#{sid}-p2", t, 40, .6)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-n", t + .02, .25) + shake(sid, t + .05, 3, 10)
    return h, js


def s_walk(sid, D, split=.45):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_stadium(sid + "a", "#1565C0", "#0B1437"), 0, 0, 0)
    g1 += big(f"{sid}-d", "7 DÍAS<br>DESPUÉS", 190, 140, "y")
    g1 += L(f"{sid}-wk", F.week_bar(f"{sid}wk", 7, 860), 110, 520, 5)
    g1 += L(f"{sid}-pe", A.pedestal(300), 640, 830, 3)
    g1 += big(f"{sid}-qm", "?", 640, 200, "y", 5).replace("left:0;width:1080px", "left:640px;width:300px")
    g1 += L(f"{sid}-po", F.police(f"{sid}po", ("worried",), "chin", w=340), 140, 700, 3)
    g2 = L(f"{sid}-bg2", F.bg_park(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl", 210, 170, 660, 230)
    g2 += big(f"{sid}-n", "PICKLES", 190, 170, "y")
    g2 += L(f"{sid}-o", owner(f"{sid}o", ("happy",), "point", 360), 60, 640, 3)
    g2 += L(f"{sid}-dg", F.dog(f"{sid}dg", 460), 560, 720, 4)
    g2 += L(f"{sid}-ld", F.lead(260), 380, 790, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-d", .02, .3) + "".join(pop(f"#{sid}wk-d{k}", .05 + k * .12, .2) for k in range(1, 8))
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-n", t + .02, .25)
    js += walk(f"#{sid}-o", D, .36, 10) + walk(f"#{sid}-dg", D, .24, 12) + wag(f"{sid}dg", D, t)
    return h, js


def s_sniff(sid, D, split=.6):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_park(sid + "a"), 0, 0, 0)
    g1 += plate(sid, "pl", 130, 170, 820, 220)
    g1 += big(f"{sid}-s", "SNIF, SNIF", 200, 130, "y")
    g1 += L(f"{sid}-hd", F.hedge(760), 300, 560, 2)
    g1 += L(f"{sid}-dg", F.dog(f"{sid}dg", 440), 20, 650, 4)
    g2 = L(f"{sid}-bg2", F.bg_park(sid + "b"), 0, 0, 0)
    g2 += plate(sid, "pl2", 130, 170, 820, 220)
    g2 += big(f"{sid}-np", "¡NO PARA!", 200, 140, "r")
    g2 += L(f"{sid}-hd2", F.hedge(900), 90, 500, 2)
    g2 += L(f"{sid}-dg2", F.dog(f"{sid}dg2", 520), 40, 620, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 30, -10) + pop(f"#{sid}-s", .02, .25) + sniff(f"{sid}dg", .1, t) + wag(f"{sid}dg", t)
    js += f'tl.fromTo("#{sid}-dg",{{x:-60}},{{x:40,duration:{t:.2f},ease:"power1.out"}},0);'
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-np", t + .02, .25) + sniff(f"{sid}dg2", t, D - t) + wag(f"{sid}dg2", D, t)
    js += f'tl.fromTo("#{sid}-hd2",{{rotation:-1.5}},{{rotation:1.5,duration:.08,yoyo:true,repeat:{max(1,int((D-t)/.08))},immediateRender:false}},{t:.2f});'
    return h, js


def s_found(sid, D, split=.6):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_park(sid + "a"), 0, 0, 0)
    g1 += plate(sid, "pl", 120, 170, 840, 260)
    g1 += big(f"{sid}-p", "PAPEL DE<br>PERIÓDICO", 185, 100)
    g1 += L(f"{sid}-hd", F.hedge(760), 160, 680, 2)
    g1 += L(f"{sid}-pk", F.newspaper_parcel(380), 120, 560, 5)
    g1 += L(f"{sid}-dg", F.dog(f"{sid}dg", 400), 600, 640, 4)
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#F9A825", "#8D3B00"), 0, 0, 0)
    g2 += big(f"{sid}-c", "¡LA COPA!", 180, 170, "y")
    g2 += L(f"{sid}-op", F.newspaper_parcel(560, open_=True), 260, 820, 3)
    g2 += L(f"{sid}-tr", F.trophy(360), 360, 560, 4)
    cf_h, cf_js = confetti(sid, 26, t)
    g2 += cf_h
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.08, 0, -10) + pop(f"#{sid}-p", .02, .25) + pop(f"#{sid}-pk", .2, .35) + wag(f"{sid}dg", t)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-c", t + .02, .25) + pop(f"#{sid}-op", t, .2)
    js += f'tl.fromTo("#{sid}-tr",{{y:260,opacity:0}},{{y:0,opacity:1,duration:.45,ease:"back.out(1.8)",immediateRender:false}},{t+.1:.2f});' + cf_js
    return h, js


def s_hero(sid, D):
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#1565C0", "#0B1437"), 0, 0, 0)
    h += big(f"{sid}-h", "¡FAMOSO!", 180, 170, "y")
    h += L(f"{sid}-pe", A.pedestal(400), 340, 900, 3)
    h += L(f"{sid}-dg", F.dog(f"{sid}dg", 460), 310, 610, 4)
    fh, fjs = flashes(sid, .3, D, 4)
    h += fh
    js = cam(sid, D, 1.0, 1.12, 0, -20) + pop(f"#{sid}-h", .02, .25) + pop(f"#{sid}-dg", .05, .3) + wag(f"{sid}dg", D) + fjs
    return h, js


def s_win(sid, D, split=.5):
    t = D * split
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += plate(sid, "pl", 90, 170, 900, 360)
    g1 += big(f"{sid}-i", "INGLATERRA", 190, 120)
    g1 += big(f"{sid}-c", "CAMPEONA", 340, 130, "y")
    g1 += L(f"{sid}-tr", F.trophy(220), 430, 570, 5)
    g1 += L(f"{sid}-p1", F.player(f"{sid}p1", ENG, 6, ("happy",), "up", w=340), 60, 720, 3)
    g1 += L(f"{sid}-p2", F.player(f"{sid}p2", ENG, 10, ("happy",), "up", w=340, pelo="rizos"), 680, 720, 3)
    cf_h, cf_js = confetti(sid, 24, .2)
    g1 += cf_h
    g2 = L(f"{sid}-bg2", F.bg_stadium(sid + "b", "#6A1B9A", "#1A0033"), 0, 0, 0)
    g2 += big(f"{sid}-f", "A LA FIESTA:", 180, 110)
    g2 += big(f"{sid}-dn", "¡EL PERRO!", 320, 150, "y")
    g2 += L(f"{sid}-dg", F.dog(f"{sid}dg", 440, party=True), 320, 700, 4)
    g2 += L(f"{sid}-p3", F.player(f"{sid}p3", ENG, 9, ("happy",), "up", w=300), 20, 650, 3)
    g2 += L(f"{sid}-p4", F.player(f"{sid}p4", ENG, 4, ("surprised",), "point", w=300, pelo="rizos"), 760, 650, 3)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2)
    js = cam(sid, D, 1.0, 1.06, 0, -10) + pop(f"#{sid}-i", .02, .25) + pop(f"#{sid}-c", .2, .25) + pop(f"#{sid}-tr", .1, .3) + cf_js
    js += jump(f"#{sid}-p1", .2, 3, 40) + jump(f"#{sid}-p2", .3, 3, 40)
    js += cut(sid, "g1", "g2", t) + pop(f"#{sid}-f", t + .02, .25) + pop(f"#{sid}-dn", t + .35, .3) + pop(f"#{sid}-dg", t + .1, .3)
    js += wag(f"{sid}dg", D, t) + jump(f"#{sid}-dg", t + .5, 2, 40)
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_park(sid), 0, 0, 0)
    h += big(f"{sid}-e", "¡ETIQUETA!", 180, 150, "y")
    h += plate(sid, "pl", 110, 330, 860, 230)
    h += big(f"{sid}-sg", "AL QUE NUNCA<br>ENCUENTRA NADA", 340, 92)
    h += L(f"{sid}-o", owner(f"{sid}o", ("think", "surprised"), "chin", 360), 60, 640, 3)
    h += big(f"{sid}-qm", "?", 600, 200, "y", 5).replace('left:0;width:1080px', 'left:0;width:560px')
    h += L(f"{sid}-dg", F.dog(f"{sid}dg", 420), 600, 700, 4)
    h += L(f"{sid}-tr", F.trophy(170), 860, 500, 5)
    js = cam(sid, D, 1.08, 1.0) + pop(f"#{sid}-e", .02, .25) + pop(f"#{sid}-sg", .2, .3) + pop(f"#{sid}-qm", .4, .3)
    js += sway(f"#{sid}-o", D, 20, .6) + wag(f"{sid}dg", D) + pop(f"#{sid}-tr", D * .5, .3) + swap(f"{sid}o", 0, 1, D * .5)
    return h, js


BUILDERS = {"hook": s_hook, "stolen": s_stolen, "police": s_police, "walk": s_walk, "sniff": s_sniff, "found": s_found,
            "hero": s_hero, "win": s_win, "loop": s_loop}

SFX_AT = {"hook": [("ding", .02, .15), ("boing", "split", .15)],
          "stolen": [("pop", .05, .15), ("whoosh", "a", .12), ("buzz", "split", .15)],
          "police": [("pito", .05, .12), ("boing", "split", .12)],
          "walk": [("whoosh", .05, .12), ("pop", "split", .15)],
          "sniff": [("bubble", .1, .15), ("boing", "split", .12)],
          "found": [("pop", .2, .15), ("ding", "split", .2)],
          "hero": [("pop", .05, .15)],
          "win": [("pito", .05, .12), ("ding", "split", .15)],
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
