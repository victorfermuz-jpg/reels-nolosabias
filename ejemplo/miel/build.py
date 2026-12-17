"""Generate the HyperFrames project for 'La miel que no caduca'. Usage: python3 build.py <project_dir> <timing.json>"""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "motor"))
import art as A

PROJ = sys.argv[1]
T = json.load(open(sys.argv[2]))  # {"scenes":[[id,start,dur],...], "caps":[[text,start,end,kw],...], "total":x, "voice":"assets/voice.mp3", "sfx":[[file,start,vol],...]}

CSS_COMMON = """
#root{position:absolute;inset:0;overflow:hidden;font-family:'Nunito',sans-serif}
.l{position:absolute}
.cam{position:absolute;inset:0;transform-origin:50% 50%}
.big{position:absolute;left:0;width:1080px;text-align:center;font-weight:900;color:#fff;
 -webkit-text-stroke:16px #1d1712;paint-order:stroke fill;letter-spacing:-1px;text-shadow:0 10px 0 rgba(0,0,0,.35)}
.big.y{color:#FFD23F}
.dust{position:absolute;width:10px;height:10px;border-radius:50%;background:#FFE7A3;opacity:.0}
"""


def L(id_, html, x, y, z=1, extra=""):
    return f'<div id="{id_}" class="l" style="left:{x}px;top:{y}px;z-index:{z};{extra}">{html}</div>'


def big(id_, text, y, size=150, cls="", z=20):
    return f'<div id="{id_}" class="big {cls}" style="top:{y}px;font-size:{size}px;z-index:{z}">{text}</div>'


def dust(prefix, n, seed=1, area=(0, 300, 1080, 1300)):
    import random
    r = random.Random(seed)
    html, js = "", ""
    for i in range(n):
        x, y = r.randint(area[0], area[2]), r.randint(area[1], area[3])
        s = r.uniform(.5, 1.6)
        html += f'<div id="{prefix}-d{i}" class="dust" style="left:{x}px;top:{y}px;transform:scale({s:.2f})"></div>'
        d = r.uniform(2.5, 5)
        js += f'tl.fromTo("#{prefix}-d{i}",{{opacity:0,y:0}},{{opacity:{r.uniform(.4,.9):.2f},y:-{r.randint(60,200)},x:{r.randint(-60,60)},duration:{d:.2f},ease:"sine.inOut"}},{r.uniform(0,1.5):.2f});\n'
    return html, js


def blink(sel, times):
    return "".join(f'tl.to("{sel} .eyes",{{scaleY:.1,duration:.06,yoyo:true,repeat:1}},{t:.2f});' for t in times)


def swap(cid, a, b, t):
    return f'tl.set("#{cid}-f{a}",{{opacity:0}},{t:.2f});tl.set("#{cid}-f{b}",{{opacity:1}},{t:.2f});'


def pop(sel, t, d=.45, frm=0):
    return f'tl.fromTo("{sel}",{{scale:{frm},opacity:0}},{{scale:1,opacity:1,duration:{d},ease:"back.out(2.2)"}},{t:.2f});'


def cam(sid, D, s0=1.0, s1=1.1, x=0, y=0):
    return f'tl.fromTo("#{sid}-cam",{{scale:{s0},x:0,y:0}},{{scale:{s1},x:{x},y:{y},duration:{D:.2f},ease:"sine.inOut"}},0);'


def bob(sel, D, amp=8, per=.9):
    n = max(1, int(D / per))
    return f'tl.fromTo("{sel}",{{y:0}},{{y:-{amp},duration:{per/2:.2f},ease:"sine.inOut",yoyo:true,repeat:{n*2-1}}},0);'


# ---------------- scenes ----------------
def s_tomb(sid, D, loop=False):
    hat = "visor" if loop else "safari"
    shirt = "#9AD0EC" if loop else "#F2B92B"
    h = L(f"{sid}-bg", A.bg_tomb(sid), 0, 0, 0)
    h += L(f"{sid}-t1", A.torch_svg(110, f"{sid}a"), 70, 560, 2) + L(f"{sid}-t2", A.torch_svg(110, f"{sid}b"), 900, 560, 2)
    h += L(f"{sid}-ped", A.pedestal(320), 590, 1080, 3)
    jar = A.honey_jar(f"{sid}hj", 190, dusty=True) if loop else A.clay_jar(f"{sid}j", 230)
    h += L(f"{sid}-jar", jar, 655 if loop else 640, 830 if loop else 860, 4)
    h += L(f"{sid}-ch", A.character(f"{sid}c", hat, shirt, False, ("surprised", "happy"), "torch", w=560), 40, 700, 5)
    dh, dj = dust(sid, 26, 3 if loop else 1)
    h += dh
    label = "AÑO 5026" if loop else "3.000 AÑOS"
    h += f'<div id="{sid}-sign" class="l" style="left:280px;top:380px;z-index:20">{A.sign(label, 520)}</div>'
    js = cam(sid, D, 1.0, 1.12, 0, -40) + dj
    js += f'tl.fromTo("#{sid}-ch",{{x:-500}},{{x:0,duration:.7,ease:"power2.out"}},0);'
    js += pop(f"#{sid}-sign", .35)
    js += f'tl.fromTo("#{sid}-sign",{{rotation:-6}},{{rotation:3,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:{max(1,int(D/1.2))}}},.8);'
    for k in "ab":
        js += f'tl.fromTo("#{sid}{k}-fl",{{scaleY:.9,scaleX:1.05}},{{scaleY:1.12,scaleX:.94,duration:.18,yoyo:true,repeat:{int(D/.18)}}},0);'
    js += blink(f"#{sid}c-f0", [1.4]) + swap(f"{sid}c", 0, 1, D * .7)
    if loop:
        js += f'tl.fromTo("#{sid}-jar",{{filter:"drop-shadow(0 0 0px #FFD23F)"}},{{filter:"drop-shadow(0 0 40px #FFD23F)",duration:.6,yoyo:true,repeat:3}},{D*.4:.2f});'
    return h, js


def s_jar(sid, D):
    h = L(f"{sid}-bg", A.bg_tomb(sid), 0, 0, 0, "transform:scale(1.3);filter:blur(6px)")
    h += f'<div id="{sid}-beam" class="l" style="left:290px;top:0;width:500px;height:1400px;z-index:1;background:linear-gradient(180deg,rgba(255,230,150,.0),rgba(255,230,150,.45));clip-path:polygon(40% 0,60% 0,100% 100%,0 100%)"></div>'
    h += L(f"{sid}-ped", A.pedestal(560), 260, 1000, 2)
    h += L(f"{sid}-jar", A.clay_jar(f"{sid}j", 460), 310, 590, 3)
    dh, dj = dust(sid, 34, 7, (150, 300, 930, 1300))
    h += dh
    js = cam(sid, D, 1.0, 1.18, 0, 60) + dj
    js += f'tl.fromTo("#{sid}-beam",{{opacity:0}},{{opacity:1,duration:.8}},0);'
    js += f'tl.fromTo("#{sid}-jar",{{y:20,opacity:.0}},{{y:0,opacity:1,duration:.5,ease:"power2.out"}},.05);'
    return h, js


def s_open(sid, D):
    h = L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += f'<div id="{sid}-glow" class="l" style="left:140px;top:300px;width:800px;height:800px;border-radius:50%;z-index:1;background:radial-gradient(circle,#FFF2B0 0%,rgba(255,210,63,.6) 40%,rgba(255,210,63,0) 70%)"></div>'
    h += L(f"{sid}-jar", A.clay_jar(f"{sid}j", 420), 330, 440, 3)
    h += L(f"{sid}-ch", A.character(f"{sid}c", "safari", "#F2B92B", False, ("surprised", "happy"), "down", w=900), 90, 1060, 5)
    js = f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:40,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += cam(sid, D, 1.0, 1.06)
    js += f'tl.fromTo("#{sid}j-lid",{{y:0,rotation:0}},{{y:-420,x:260,rotation:200,duration:.7,ease:"power2.out"}},.35);'
    js += f'tl.to("#{sid}j-lid",{{opacity:0,duration:.2}},.9);'
    js += f'tl.fromTo("#{sid}-glow",{{scale:.2,opacity:0}},{{scale:1.2,opacity:1,duration:.6,ease:"power2.out"}},.4);'
    js += f'tl.fromTo("#{sid}-ch",{{y:400}},{{y:0,duration:.5,ease:"back.out(1.6)"}},.2);'
    js += swap(f"{sid}c", 0, 1, D * .55)
    return h, js


def s_eat(sid, D):
    h = L(f"{sid}-bg", A.bg_cream(sid), 0, 0, 0)
    h += L(f"{sid}-ch", A.character(f"{sid}c", "safari", "#F2B92B", False, ("smug", "happy"), "hold", w=560), 260, 820, 3)
    h += L(f"{sid}-sp", A.spoon(300), 520, 1060, 4)
    h += big(f"{sid}-q", "¿SE PUEDE<br>COMER?", 330, 130)
    h += L(f"{sid}-ok", A.check(230), 425, 600, 6)
    js = cam(sid, D, 1.04, 1.0)
    js += pop(f"#{sid}-q", .1)
    js += f'tl.fromTo("#{sid}-sp",{{rotation:-30,y:60}},{{rotation:0,y:0,duration:.5,ease:"back.out(2)"}},.2);'
    js += pop(f"#{sid}-ok", D * .5)
    js += swap(f"{sid}c", 0, 1, D * .5) + bob(f"#{sid}-ch", D)
    return h, js


def s_how(sid, D):
    h = L(f"{sid}-bg", A.bg_spiral(sid), 0, 0, 0)
    h += L(f"{sid}-jar", A.honey_jar(f"{sid}hj", 420), 330, 560, 3)
    qs = [(130, 420, -18, 220), (800, 380, 15, 260), (120, 1080, 12, 200), (820, 1050, -10, 230)]
    for i, (x, y, r, s) in enumerate(qs):
        h += f'<div id="{sid}-q{i}" class="big" style="left:{x-540+90}px;top:{y}px;width:180px;font-size:{s}px;z-index:5">?</div>'
    js = f'tl.fromTo("#{sid}-rot",{{rotation:0,svgOrigin:"0 0"}},{{rotation:-60,svgOrigin:"0 0",duration:{D:.2f},ease:"none"}},0);'
    js += f'tl.fromTo("#{sid}-jar",{{scale:0,rotation:-360}},{{scale:1,rotation:0,duration:.6,ease:"back.out(1.5)"}},0);'
    for i, (x, y, r, s) in enumerate(qs):
        js += f'tl.fromTo("#{sid}-q{i}",{{scale:0,rotation:0,opacity:0}},{{scale:1,rotation:{r},opacity:1,duration:.4,ease:"back.out(3)"}},{.25+i*.12:.2f});'
    return h, js


def s_water(sid, D):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#EAF7FF", "#9ED8F5"), 0, 0, 0)
    # tank showing honey vs water
    h += (f'<div id="{sid}-tank" class="l" style="left:430px;top:640px;width:320px;height:560px;border:12px solid #1d1712;border-radius:40px;background:#FFB320;overflow:hidden;z-index:3">'
          f'<div id="{sid}-w" style="position:absolute;left:0;bottom:0;width:100%;height:17%;background:#4FC3F7;border-top:8px solid #1d1712"></div></div>')
    h += L(f"{sid}-drop", A.drop(130), 525, 420, 4)
    h += big(f"{sid}-n", '<span id="%s-num">17</span>%%' % sid, 330, 190, "y")
    h += big(f"{sid}-lab", "DE AGUA", 520, 100)
    h += L(f"{sid}-ch", A.character(f"{sid}c", "safari", "#F2B92B", False, ("neutral",), "point", w=420), -30, 820, 5)
    js = cam(sid, D, 1.0, 1.06)
    js += f'tl.fromTo("#{sid}-tank",{{y:80,opacity:0}},{{y:0,opacity:1,duration:.4,ease:"power2.out"}},0);'
    js += f'tl.fromTo("#{sid}-drop",{{y:-400}},{{y:260,duration:.6,ease:"power2.in"}},.2);tl.to("#{sid}-drop",{{opacity:0,duration:.05}},.8);'
    js += f'tl.fromTo("#{sid}-w",{{height:"0%"}},{{height:"17%",duration:.9,ease:"power2.out"}},.8);'
    js += pop(f"#{sid}-n", .8) + pop(f"#{sid}-lab", 1.0)
    js += f'const c{sid}={{v:0}};tl.fromTo(c{sid},{{v:0}},{{v:17,duration:.9,ease:"power2.out",onUpdate:()=>{{document.querySelector("#{sid}-num").textContent=Math.round(c{sid}.v)}}}},.8);'
    js += f'tl.fromTo("#{sid}-ch",{{x:-300}},{{x:0,duration:.5,ease:"power2.out"}},.3);'
    return h, js


def s_bact(sid, D):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF6DA", "#FFE3A0"), 0, 0, 0)
    h += f'<div id="{sid}-pool" class="l" style="left:-40px;top:1180px;width:1160px;height:900px;background:#FFB320;border-top:14px solid #1d1712;border-radius:50% 50% 0 0/80px 80px 0 0;z-index:3"></div>'
    h += L(f"{sid}-b", A.bacteria(f"{sid}b", 380), 350, 380, 4)
    h += L(f"{sid}-r", A.raisin(340), 370, 780, 5)
    h += big(f"{sid}-tag", "BACTERIA", 320, 100)
    h += big(f"{sid}-tag2", "¡SECA!", 470, 170, "y")
    js = cam(sid, D, 1.0, 1.08, 0, -40)
    js += pop(f"#{sid}-tag", .05)
    js += f'tl.fromTo("#{sid}-b",{{y:-250,rotation:-20}},{{y:560,rotation:10,duration:{D*.4:.2f},ease:"power1.in"}},0);'
    js += f'tl.to("#{sid}-tag",{{opacity:0,duration:.2}},{D*.4:.2f});'
    js += f'tl.to("#{sid}-b",{{scale:.6,opacity:0,duration:.35}},{D*.45:.2f});'
    js += f'tl.fromTo("#{sid}-r",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:.4,ease:"back.out(2)"}},{D*.5:.2f});'
    js += pop(f"#{sid}-tag2", D * .55)
    return h, js


def s_acid(sid, D):
    h = L(f"{sid}-bg", A.bg_cream(sid), 0, 0, 0)
    h += ('<div id="%s-bar" class="l" style="left:140px;top:900px;width:800px;height:90px;border:10px solid #1d1712;border-radius:45px;z-index:3;'
          'background:linear-gradient(90deg,#E53935,#FB8C00,#FDD835,#7CB342,#43A047,#1E88E5,#5E35B1)"></div>') % sid
    for i, n in enumerate([0, 7, 14]):
        h += f'<div class="big" style="left:{140+i*400-540}px;top:1000px;font-size:64px;z-index:3">{n}</div>'
    h += f'<div id="{sid}-mk" class="l" style="left:340px;top:860px;width:26px;height:170px;background:#fff;border:8px solid #1d1712;border-radius:14px;z-index:4"></div>'
    h += L(f"{sid}-jar", A.honey_jar(f"{sid}hj", 200), 180, 600, 4)
    h += L(f"{sid}-or", A.orange(200), 400, 640, 4)
    h += big(f"{sid}-ph", "pH 3,9", 300, 170, "y")
    h += big(f"{sid}-ac", "ÁCIDA", 490, 100)
    js = cam(sid, D, 1.0, 1.06)
    js += f'tl.fromTo("#{sid}-bar",{{scaleX:0}},{{scaleX:1,duration:.5,ease:"power2.out"}},0);'
    js += f'tl.fromTo("#{sid}-mk",{{x:500}},{{x:0,duration:.9,ease:"back.out(1.4)"}},.3);'
    js += pop(f"#{sid}-ph", .5) + pop(f"#{sid}-ac", .7) + pop(f"#{sid}-jar", .2) + pop(f"#{sid}-or", D * .55)
    return h, js


def s_bee(sid, D):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#FFF8E1", "#FFE0A3"), 0, 0, 0)
    h += L(f"{sid}-jar", A.honey_jar(f"{sid}hj", 340), 230, 720, 3)
    h += L(f"{sid}-bee", A.bee(f"{sid}b", 260), 60, 360, 5)
    h += L(f"{sid}-drop", A.drop(110), 345, 300, 4)
    h += L(f"{sid}-bot", A.bottle(200), 640, 700, 6)
    h += big(f"{sid}-t", "AGUA<br>OXIGENADA", 300, 120, "y")
    for i in range(6):
        h += f'<div id="{sid}-bu{i}" class="l" style="left:{280+i*45}px;top:{760}px;width:34px;height:34px;border-radius:50%;border:6px solid #fff;z-index:4"></div>'
    js = cam(sid, D, 1.0, 1.05)
    js += f'tl.fromTo("#{sid}b-w",{{scaleY:1}},{{scaleY:.4,duration:.05,yoyo:true,repeat:{int(D/.05)}}},0);'
    js += f'tl.fromTo("#{sid}-bee",{{x:-400,y:0}},{{x:200,y:220,duration:{D*.3:.2f},ease:"sine.inOut"}},0);'
    js += f'tl.to("#{sid}-bee",{{x:700,y:900,duration:{D*.25:.2f},ease:"sine.inOut"}},{D*.3:.2f});'
    js += f'tl.fromTo("#{sid}-jar",{{scale:1}},{{scale:1.08,duration:.15,yoyo:true,repeat:1}},{D*.3:.2f});'
    js += f'tl.fromTo("#{sid}-drop",{{y:-300,opacity:1}},{{y:520,duration:.5,ease:"power2.in"}},{D*.5:.2f});tl.to("#{sid}-drop",{{opacity:0,duration:.05}},{D*.5+.5:.2f});'
    for i in range(6):
        js += f'tl.fromTo("#{sid}-bu{i}",{{y:0,opacity:0,scale:.3}},{{y:-{180+i*30},opacity:1,scale:1,duration:.8,ease:"power1.out"}},{D*.55+i*.08:.2f});tl.to("#{sid}-bu{i}",{{opacity:0,duration:.2}},{D*.55+i*.08+.8:.2f});'
    js += pop(f"#{sid}-bot", D * .68) + pop(f"#{sid}-t", D * .72)
    return h, js


def s_kit(sid, D, split=.38):
    h = L(f"{sid}-bg", A.bg_cream(sid, "#E8FFF1", "#A8E6C2"), 0, 0, 0)
    h += L(f"{sid}-kit", A.kit(460), 310, 520, 3)
    h += L(f"{sid}-bot", A.bottle(190), 450, 560, 4)
    # egypt part
    h += f'<div id="{sid}-eg" class="l" style="left:0;top:0;width:1080px;height:1920px;z-index:8;opacity:0">'
    h += A.bg_tomb(sid + "t").replace("<svg", '<svg style="position:absolute;left:0;top:0"', 1)
    h += L(f"{sid}-sg", A.sign("EGIPTO", 420), 330, 330, 3)
    h += L(f"{sid}-ch", A.character(f"{sid}c", "nemes", "#FFFFFF", False, ("worried", "happy"), "hold", w=600), 240, 640, 4)
    h += f'<div id="{sid}-band" class="l" style="left:560px;top:1180px;width:110px;height:46px;background:#fff;border:7px solid #1d1712;border-radius:12px;z-index:6;transform:rotate(-24deg)"></div>'
    h += L(f"{sid}-hj", A.honey_jar(f"{sid}hj", 180), 110, 840, 6)
    h += '</div>'
    js = cam(sid, D, 1.0, 1.08)
    js += pop(f"#{sid}-kit", 0) + f'tl.fromTo("#{sid}-bot",{{y:-200,opacity:0}},{{y:-260,opacity:1,duration:.4,ease:"back.out(2)"}},.25);'
    t = D * split
    js += f'tl.fromTo("#{sid}-eg",{{opacity:0,scale:1.15}},{{opacity:1,scale:1,duration:.3,ease:"power2.out"}},{t:.2f});'
    js += pop(f"#{sid}-sg", t + .2) + pop(f"#{sid}-hj", t + .5) + pop(f"#{sid}-band", t + .7)
    js += swap(f"{sid}c", 0, 1, t + .9)
    return h, js


def s_comb(sid, D):
    h = L(f"{sid}-bg", A.bg_comb(sid), 0, 0, 0)
    pos = [(140, 520, 300), (620, 380, 260), (420, 980, 330)]
    for i, (x, y, w) in enumerate(pos):
        h += L(f"{sid}-be{i}", A.bee(f"{sid}b{i}", w), x, y, 4)
    for i in range(7):
        h += f'<div id="{sid}-wl{i}" class="l" style="left:{60+i*140}px;top:{900+(i%3)*60}px;width:120px;height:14px;border-radius:7px;background:#fff;opacity:0;z-index:5"></div>'
    for i in range(5):
        h += L(f"{sid}-dr{i}", A.drop(70), 160 + i * 170, 1150, 5, "opacity:0")
    h += big(f"{sid}-t", "¡FUUUU!", 330, 140)
    js = cam(sid, D, 1.1, 1.0)
    for i in range(3):
        js += f'tl.fromTo("#{sid}b{i}-w",{{scaleY:1}},{{scaleY:.3,duration:.04,yoyo:true,repeat:{int(D/.04)}}},0);'
        js += bob(f"#{sid}-be{i}", D, 14, .5 + i * .1)
    for i in range(7):
        js += f'tl.fromTo("#{sid}-wl{i}",{{x:-200,opacity:0}},{{x:300,opacity:.8,duration:.6,ease:"none",repeat:{max(0,int(D/.7)-1)},repeatDelay:.1}},{i*.1:.2f});'
    for i in range(5):
        js += f'tl.fromTo("#{sid}-dr{i}",{{y:0,opacity:.9}},{{y:-900,opacity:0,duration:1.4,ease:"power1.out"}},{.3+i*.25:.2f});'
    js += pop(f"#{sid}-t", .2)
    return h, js


def s_years(sid, D):
    h = L(f"{sid}-bg", A.bg_cream(sid), 0, 0, 0)
    h += L(f"{sid}-jar", A.honey_jar(f"{sid}hj", 260), 410, 950, 3)
    h += big(f"{sid}-n", '+<span id="%s-num">0</span>' % sid, 330, 230, "y")
    h += big(f"{sid}-l", "AÑOS", 590, 120)
    h += f'<div id="{sid}-seal" class="l" style="left:360px;top:740px;width:360px;height:120px;z-index:4;border:10px dashed #E53935;border-radius:20px;opacity:0"></div>'
    h += f'<div id="{sid}-bar" class="l" style="left:150px;top:760px;width:780px;height:16px;border-radius:8px;background:#1d1712;z-index:4"></div>'
    h += L(f"{sid}-c0", A.sign("HOY", 240, wood=False), 130, 790, 5, "opacity:0")
    h += L(f"{sid}-c1", A.sign("5026", 260, wood=False), 690, 790, 5, "opacity:0")
    h += f'<div id="{sid}-dot" class="l" style="left:140px;top:742px;width:52px;height:52px;border-radius:50%;background:#FFD23F;border:8px solid #1d1712;z-index:6"></div>'
    js = cam(sid, D, 1.0, 1.08)
    js += pop(f"#{sid}-jar", 0) + pop(f"#{sid}-n", .2) + pop(f"#{sid}-l", .35)
    js += f'tl.fromTo("#{sid}hj-lid",{{y:-80,rotation:-15}},{{y:0,rotation:0,duration:.4,ease:"bounce.out"}},.4);'
    js += f'const c{sid}={{v:0}};tl.fromTo(c{sid},{{v:0}},{{v:3000,duration:{D*.7:.2f},ease:"power1.inOut",onUpdate:()=>{{document.querySelector("#{sid}-num").textContent=(v=>v>=1000?Math.floor(v/1000)+"."+String(v%1000).padStart(3,"0"):v)(Math.round(c{sid}.v/100)*100)}}}},.3);'
    js += pop(f"#{sid}-c0", .3) + pop(f"#{sid}-c1", D*.6)
    js += f'tl.fromTo("#{sid}-dot",{{x:0}},{{x:750,duration:{D*.7:.2f},ease:"power1.inOut"}},.3);'
    return h, js


def s_pantry(sid, D):
    h = L(f"{sid}-bg", A.bg_kitchen(sid), 0, 0, 0)
    h += L(f"{sid}-cb", A.cupboard(sid, 760), 160, 330, 2)
    h += L(f"{sid}-hj", A.honey_jar(f"{sid}hj", 150, dusty=True), 330, 505, 3)
    h += L(f"{sid}-dl", A.door(f"{sid}l", 380, "l"), 160, 330, 4, "transform-origin:0 50%")
    h += L(f"{sid}-dr", A.door(f"{sid}r", 380, "r"), 540, 330, 4, "transform-origin:100% 50%")
    h += L(f"{sid}-ch", A.character(f"{sid}c", "cap_red", "#F2B92B", True, ("neutral", "think"), "chin", w=440), 560, 1130, 6)
    js = cam(sid, D, 1.0, 1.1, 0, 60)
    js += f'tl.fromTo("#{sid}-dl",{{scaleX:1}},{{scaleX:.15,duration:.5,ease:"power2.out"}},.3);'
    js += f'tl.fromTo("#{sid}-dr",{{scaleX:1}},{{scaleX:.15,duration:.5,ease:"power2.out"}},.3);'
    js += f'tl.fromTo("#{sid}-hj",{{filter:"drop-shadow(0 0 0px #FFD23F)"}},{{filter:"drop-shadow(0 0 30px #FFD23F)",duration:.5,yoyo:true,repeat:3}},.8);'
    js += swap(f"{sid}c", 0, 1, D * .55) + blink(f"#{sid}c-f0", [1.0])
    return h, js


BUILDERS = {"tomb": s_tomb, "jar": s_jar, "open": s_open, "eat": s_eat, "how": s_how, "water": s_water,
            "bact": s_bact, "acid": s_acid, "bee": s_bee, "kit": s_kit, "comb": s_comb, "years": s_years,
            "pantry": s_pantry, "loop": lambda sid, D: s_tomb(sid, D, loop=True)}


def write_scene(sid, kind, D, kw):
    h, js = BUILDERS[kind](sid, D, **kw)
    doc = f"""<template>
<style>{CSS_COMMON.replace('#root', '#' + sid)}</style>
<div id="{sid}" data-composition-id="{sid}" data-width="1080" data-height="1920" data-layout-allow-overflow data-layout-allow-overlap>
<div id="{sid}-cam" class="cam">{h}</div>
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
        audio += f'<audio id="vo" class="clip" src="{T["voice"]}" data-start="0" data-duration="{T.get('voice_dur', total):.2f}" data-track-index="3" data-volume="1"></audio>\n'
    if T.get("music"):
        audio += f'<audio id="bgm" class="clip" src="{T["music"]}" data-start="0" data-duration="{total:.2f}" data-track-index="4" data-volume="{T.get("music_vol",0.18)}" data-fade-out="1.5"></audio>\n'
    for i, (f, s, v) in enumerate(T.get("sfx", [])):
        import wave as _w
        _x = _w.open(f"{PROJ}/{f}"); dur = _x.getnframes() / _x.getframerate(); _x.close()
        audio += f'<audio id="fx{i}" class="clip" src="{f}" data-start="{s:.2f}" data-duration="{dur:.2f}" data-track-index="5" data-volume="{v}"></audio>\n'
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
