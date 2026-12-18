"""HyperFrames: Futbolista sin saber jugar (Carlos Kaiser) (fútbol). Uso: python3 build.py <project_dir> <timing.json>"""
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



KSH = "#FFD23F"   # camiseta genérica del protagonista


def kaiser(cid, exprs=("neutral",), arms="down", w=500, extra_front=""):
    return F.player(cid, KSH, 10, exprs, arms, pelo="rizos", w=w, extra_front=extra_front)


def hide(sel, t=0):
    return f'tl.set("{sel}",{{opacity:0}},{t:.2f});'


def out(sel, t):
    return f'tl.to("{sel}",{{opacity:0,scale:.7,duration:.15}},{t:.2f});'


def grp(sid, name, inner, show=False, z=2):
    return f'<div id="{sid}-{name}" class="full" style="z-index:{z};opacity:{1 if show else 0}">{inner}</div>'


def s_hook(sid, D, split=.5):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-k", kaiser(f"{sid}k", ("smug", "surprised"), "hips", 520), 280, 640, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 160), 700, 1180, 4)
    h += big(f"{sid}-q1", "¿FUTBOLISTA<br>PROFESIONAL?", 330, 112)
    h += big(f"{sid}-q2", "¿SIN SABER<br>JUGAR?", 330, 140, "y")
    t = D * split
    js = cam(sid, t, 1.0, 1.06) + pop(f"#{sid}-q1", .02, .3) + hide(f"#{sid}-q2")
    js += f'tl.fromTo("#{sid}-cam",{{scale:1.06}},{{scale:1.16,y:-30,duration:{D-t:.2f},ease:"sine.out",immediateRender:false}},{t:.2f});'
    # intenta chutar y falla: se cae hacia atrás y el balón ni se mueve
    js += f'tl.to("#{sid}-k",{{x:120,duration:.25,ease:"power2.in"}},{max(.1,t-.3):.2f});'
    js += f'tl.to("#{sid}-k",{{rotation:-24,x:40,y:60,duration:.25,ease:"back.out(2)"}},{t:.2f});'
    js += f'tl.to("#{sid}-ball",{{x:30,duration:.6,ease:"power1.out"}},{t:.2f});'
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:40,svgOrigin:"100 100",duration:.6}},{t:.2f});'
    js += swap(f"{sid}k", 0, 1, t) + out(f"#{sid}-q1", t - .12) + pop(f"#{sid}-q2", t) + shake(sid, t, 3, 14)
    return h, js


def s_real(sid, D, split=.3, b=.6):
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#2E7D32", "#0B3D1A"), 0, 0, 0)
    h += L(f"{sid}-sg", A.sign("BRASIL", 520), 280, 330, 20)
    h += big(f"{sid}-n", "CARLOS<br>KAISER", 320, 140, "y")
    h += L(f"{sid}-y", A.sign("+10 AÑOS", 560), 260, 640, 21)
    h += L(f"{sid}-k", kaiser(f"{sid}k", ("neutral", "smug"), "hips", 480), 300, 700, 3)
    t, tb = D * split, D * b
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-sg", .02)
    js += f'tl.fromTo("#{sid}-k",{{y:500}},{{y:0,duration:.45,ease:"back.out(1.6)"}},.05);'
    js += hide(f"#{sid}-n") + hide(f"#{sid}-y") + out(f"#{sid}-sg", t - .12) + pop(f"#{sid}-n", t) + swap(f"{sid}k", 0, 1, t)
    js += pop(f"#{sid}-y", tb) + blink(f"#{sid}k-f1", [t + .5])
    return h, js


def s_clubs(sid, D, split=.6):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += L(f"{sid}-c1", A.sign("BOTAFOGO", 600, wood=False), 240, 320, 20)
    h += L(f"{sid}-c2", A.sign("FLUMINENSE", 660, wood=False), 210, 500, 20)
    h += L(f"{sid}-k", kaiser(f"{sid}k", ("happy", "smug"), "up", 480), 300, 690, 3)
    h += L(f"{sid}-pen", A.svg('<rect x="10" y="10" width="200" height="250" rx="10" fill="#fff" stroke="#1d1712" stroke-width="9"/><path d="M40 60 h140 M40 100 h140 M40 140 h100" stroke="#90A4AE" stroke-width="10"/><path d="M40 210 q30 -40 60 0 t60 -10" fill="none" stroke="#1E88E5" stroke-width="8"/>', "0 0 220 270", 200, 245), 40, 820, 4)
    t = D * split
    js = cam(sid, D, 1.1, 1.0) + pop(f"#{sid}-c1", .05) + pop(f"#{sid}-pen", .2)
    js += f'tl.fromTo("#{sid}-pen",{{rotation:-10}},{{rotation:6,duration:.35,yoyo:true,repeat:{max(1,int(D/.35))}}},.5);'
    js += hide(f"#{sid}-c2") + pop(f"#{sid}-c2", t) + swap(f"{sid}k", 0, 1, t)
    js += f'tl.fromTo("#{sid}-k",{{y:0}},{{y:-40,duration:.18,yoyo:true,repeat:3}},{t:.2f});'
    return h, js


def s_trick(sid, D, split=.7, b=.15):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += big(f"{sid}-tr", "EL TRUCO", 330, 150, "y")
    h += L(f"{sid}-sg", A.sign("ENTRENAMIENTO", 760), 160, 330, 20)
    h += L(f"{sid}-co", F.player(f"{sid}c", "#455A64", None, ("think", "surprised"), "point", pelo="", w=380), 0, 760, 3)
    h += L(f"{sid}-wh", F.whistle(110), 180, 1000, 4)
    h += L(f"{sid}-k", kaiser(f"{sid}k", ("happy", "worried"), "down", 460), 560, 700, 4)
    h += big(f"{sid}-ay", "¡AY, MI<br>PIERNA!", 320, 140, "r")
    t, tb = D * split, D * b
    js = cam(sid, D, 1.0, 1.08) + pop(f"#{sid}-tr", .02, .3) + hide(f"#{sid}-sg") + out(f"#{sid}-tr", tb - .1) + pop(f"#{sid}-sg", tb)
    js += f'tl.fromTo("#{sid}-k",{{x:240}},{{x:-120,duration:{t:.2f},ease:"none"}},0);'
    js += f'tl.fromTo("#{sid}-k",{{y:0}},{{y:-36,duration:.18,yoyo:true,repeat:{max(1,int(t/.18)-2)},ease:"sine.inOut"}},0);'
    js += f'tl.set("#{sid}-k",{{y:0}},{t:.2f});tl.to("#{sid}-k",{{rotation:-14,y:40,duration:.2,ease:"back.out(3)"}},{t:.2f});'
    js += swap(f"{sid}k", 0, 1, t) + swap(f"{sid}c", 0, 1, t + .2) + out(f"#{sid}-sg", t - .12)
    js += hide(f"#{sid}-ay") + pop(f"#{sid}-ay", t) + shake(sid, t, 3, 14)
    return h, js


def s_injury(sid, D, split=.3):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#E3F2FD", "#90CAF9"), 0, 0, 0)
    h += L(f"{sid}-cross", A.svg('<rect x="70" y="10" width="60" height="180" rx="10" fill="#E53935" stroke="#1d1712" stroke-width="10"/><rect x="10" y="70" width="180" height="60" rx="10" fill="#E53935" stroke="#1d1712" stroke-width="10"/><rect x="76" y="16" width="48" height="168" fill="#E53935"/>', "0 0 200 200", 200, 200), 800, 640, 2)
    h += L(f"{sid}-sg", A.sign("ENFERMERÍA", 640, wood=False), 220, 330, 20)
    h += L(f"{sid}-cr", F.crutch(130), 240, 820, 3)
    h += L(f"{sid}-k", kaiser(f"{sid}k", ("worried", "smug", "happy"), "down", 480), 300, 690, 4)
    h += L(f"{sid}-bd", F.bandage(150), 450, 760, 5)
    h += big(f"{sid}-se", "SEMANAS<br>SIN JUGAR", 320, 130, "y")
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 150), 810, 900, 4)
    h += L(f"{sid}-x", A.svg('<path d="M20 20 L180 180 M180 20 L20 180" stroke="#E53935" stroke-width="26" stroke-linecap="round"/>', "0 0 200 200", 170, 170), 800, 890, 5)
    t = D * split
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-sg", .02) + pop(f"#{sid}-cross", .1) + pop(f"#{sid}-bd", .15)
    js += hide(f"#{sid}-se") + out(f"#{sid}-sg", t - .12) + pop(f"#{sid}-se", t) + swap(f"{sid}k", 0, 1, t)
    js += hide(f"#{sid}-ball") + hide(f"#{sid}-x") + pop(f"#{sid}-ball", t + .4) + pop(f"#{sid}-x", t + .7, .3, 2)
    js += swap(f"{sid}k", 1, 2, t + 1.2) + blink(f"#{sid}k-f1", [t + .7])
    return h, js


def s_phone(sid, D, split=.75, b=.3):
    h = L(f"{sid}-bg", F.bg_stadium(sid), 0, 0, 0)
    h += big(f"{sid}-st", "★ ESTRELLA ★", 330, 120, "y")
    h += L(f"{sid}-sg", A.sign("¿OTRA OFERTA?", 700), 190, 330, 20)
    h += L(f"{sid}-k", kaiser(f"{sid}k", ("smug", "surprised"), "up", 500), 260, 600, 3)
    h += L(f"{sid}-ph", F.brick_phone(f"{sid}p", 140, toy=True), 560, 720, 4)
    h += big(f"{sid}-ju", "¡DE<br>JUGUETE!", 330, 120, "y")
    t, tb = D * split, D * b
    js = cam(sid, t, 1.0, 1.08) + pop(f"#{sid}-st", .02, .3)
    js += hide(f"#{sid}-sg") + out(f"#{sid}-st", tb - .1) + pop(f"#{sid}-sg", tb)
    js += f'tl.set("#{sid}p-tag",{{opacity:0}},0);tl.fromTo("#{sid}-ph",{{rotation:0}},{{rotation:6,duration:.25,yoyo:true,repeat:{max(1,int(t/.25))}}},{tb:.2f});'
    # corte: primer plano del móvil de juguete
    js += f'tl.fromTo("#{sid}-cam",{{scale:1.08,x:0,y:0}},{{scale:1.25,x:-60,y:60,duration:.3,ease:"power3.out",immediateRender:false}},{t:.2f});'
    js += out(f"#{sid}-sg", t - .12) + hide(f"#{sid}-ju") + pop(f"#{sid}-ju", t + .05) + swap(f"{sid}k", 0, 1, t)
    js += f'tl.set("#{sid}p-tag",{{opacity:1}},{t:.2f});' + pop(f"#{sid}p-tag", t + .1, .4)
    return h, js


def s_bangu(sid, D, split=.3, b=.7):
    t, tb = D * split, D * b
    g1 = L(f"{sid}-bg1", F.bg_pitch(sid + "a"), 0, 0, 0)
    g1 += big(f"{sid}-ca", "¡A CALENTAR!", 330, 130, "y")
    g1 += L(f"{sid}-co", F.player(f"{sid}c", "#455A64", None, ("happy",), "point", pelo="", w=400), -40, 740, 3)
    g1 += L(f"{sid}-k1", kaiser(f"{sid}k1", ("worried",), "down", 460), 600, 720, 3)
    g2 = L(f"{sid}-bg2", F.bg_pitch(sid + "b"), 0, 0, 0)
    g2 += big(f"{sid}-pe", "¡PELEA EN<br>LA GRADA!", 300, 130, "r", 30)
    g2 += L(f"{sid}-k2", kaiser(f"{sid}k2", ("smug",), "up", 420), 330, 1000, 3)
    g2 += L(f"{sid}-fan1", F.player(f"{sid}f1", "#8E24AA", None, ("surprised",), "up", pelo="corto", w=300), 40, 560, 2)
    g2 += L(f"{sid}-fan2", F.player(f"{sid}f2", "#1E88E5", None, ("worried",), "up", pelo="rizos", w=300), 740, 560, 2)
    g3 = L(f"{sid}-bg3", F.bg_stadium(sid + "c", "#B71C1C", "#3E0A0A"), 0, 0, 0)
    g3 += big(f"{sid}-ex", "¡EXPULSADO<br>SIN JUGAR!", 320, 120, "y")
    g3 += L(f"{sid}-ref", F.referee(f"{sid}r", ("neutral",), "up", w=460), 200, 680, 3)
    g3 += L(f"{sid}-rc", F.red_card(f"{sid}rc", 170), 530, 640, 4)
    h = grp(sid, "g1", g1, True) + grp(sid, "g2", g2) + grp(sid, "g3", g3)
    js = cam(sid, D, 1.0, 1.06) + pop(f"#{sid}-ca", .05)
    js += f'tl.fromTo("#{sid}-co",{{x:-300}},{{x:0,duration:.35,ease:"power2.out"}},.05);'
    js += f'tl.fromTo("#{sid}-k1",{{rotation:0}},{{rotation:5,duration:.3,yoyo:true,repeat:{max(1,int(t/.3))}}},.3);'
    js += cut(sid, "g1", "g2", t) + hide(f"#{sid}-pe") + pop(f"#{sid}-pe", t + .1)
    js += f'tl.fromTo("#{sid}-k2",{{y:200,x:0,rotation:0}},{{y:-420,x:20,rotation:-10,duration:.55,ease:"power2.out"}},{t:.2f});'
    js += f'tl.fromTo(["#{sid}-fan1","#{sid}-fan2"],{{x:0}},{{x:18,duration:.06,yoyo:true,repeat:{max(1,int((tb-t)/.06))},ease:"none"}},{t+.5:.2f});'
    js += f'tl.fromTo("#{sid}-k2",{{x:20}},{{x:-20,immediateRender:false,duration:.08,yoyo:true,repeat:{max(1,int((tb-t-.6)/.08))},ease:"none"}},{t+.6:.2f});'
    js += cut(sid, "g2", "g3", tb) + hide(f"#{sid}-ex") + hide(f"#{sid}-rc")
    js += f'tl.fromTo("#{sid}-rc",{{y:200,rotation:-30,opacity:0}},{{y:0,rotation:8,opacity:1,duration:.3,ease:"back.out(2.5)"}},{tb:.2f});'
    js += pop(f"#{sid}-ex", tb + .2) + shake(sid, tb, 3, 16)
    return h, js


def s_dilo(sid, D, split=.6):
    h = L(f"{sid}-bg", F.bg_stadium(sid, "#4527A0", "#1A0B3D"), 0, 0, 0)
    h += big(f"{sid}-oj", "⚠ OJO ⚠", 330, 150, "y")
    h += L(f"{sid}-k", kaiser(f"{sid}k", ("neutral", "smug"), "up", 500), 280, 640, 3)
    h += L(f"{sid}-mic", F.microphone(100), 600, 650, 4)
    h += big(f"{sid}-lo", "LO CUENTA<br>ÉL MISMO", 320, 130, "y")
    t = D * split
    js = cam(sid, D, 1.0, 1.1, 0, -20) + pop(f"#{sid}-oj", .02, .3) + pop(f"#{sid}-mic", .15)
    js += f'tl.fromTo("#{sid}-oj",{{rotation:-4}},{{rotation:4,duration:.15,yoyo:true,repeat:{max(1,int(t/.15)-2)}}},.3);'
    js += hide(f"#{sid}-lo") + out(f"#{sid}-oj", t - .12) + pop(f"#{sid}-lo", t) + swap(f"{sid}k", 0, 1, t) + blink(f"#{sid}k-f1", [t + .6])
    return h, js


def s_loop(sid, D):
    h = L(f"{sid}-bg", F.bg_pitch(sid), 0, 0, 0)
    h += big(f"{sid}-g", "¿GENIO", 300, 160, "y")
    h += big(f"{sid}-c", "O CARADURA?", 480, 130)
    h += L(f"{sid}-k", kaiser(f"{sid}k", ("happy", "smug"), "hips", 500), 290, 680, 3)
    h += L(f"{sid}-ball", F.ball(f"{sid}bl", 150), 640, 1180, 4)
    js = cam(sid, D, 1.12, 1.0) + pop(f"#{sid}-g", .02) + pop(f"#{sid}-c", .45)
    js += swap(f"{sid}k", 0, 1, D * .45) + bob(f"#{sid}-k", D, 10, .5)
    js += f'tl.fromTo("#{sid}bl-rot",{{rotation:0,svgOrigin:"100 100"}},{{rotation:200,svgOrigin:"100 100",duration:{D:.2f},ease:"none"}},0);'
    return h, js


BUILDERS = {"hook": s_hook, "real": s_real, "clubs": s_clubs, "trick": s_trick, "injury": s_injury,
            "phone": s_phone, "bangu": s_bangu, "dilo": s_dilo, "loop": s_loop}

# efectos suaves (volumen ≤ 0,3); "split" = en el corte, "x.5" = fracción de la escena
SFX_AT = {"hook": [("whoosh", .05, .15), ("boing", "split", .2)], "real": [("pop", .05, .18), ("ding", "split", .2)],
          "clubs": [("pop", .05, .18), ("pop", "split", .18)], "trick": [("whoosh", .05, .15), ("buzz", "split", .12)],
          "injury": [("pop", .05, .18), ("boing", "split", .18)], "phone": [("bubble", .1, .15), ("ding", "split", .2)],
          "bangu": [("pito", .05, .1), ("whoosh", "split", .18), ("pito", "b", .12)],
          "dilo": [("pop", .05, .18), ("ding", "split", .18)], "loop": [("whoosh", .05, .15)]}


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
