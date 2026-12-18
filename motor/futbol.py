"""Dibujos de fútbol para los reels de @minuto90.datos (mismo estilo que art.py: trazo grueso, colores planos).
Uso en build.py:  import art as A, futbol as F   (los dos están en motor/).
Personajes (mismas ids que A.character: #<cid>-head, #<cid>-f<i>, .eyes): F.player(cid, shirt, n=dorsal, pelo="corto"|"rizos"|""),
F.referee(cid), F.keeper(cid), F.police(cid) (policía de casco alto). Brazos de art.ARMS: down, hips, point, up, hold, torch, chin, ears (tapándose los oídos). Objetos: ball, goal, red_card, held_card (tarjeta en la mano del árbitro, extra_front con arms="up"), whistle, scoreboard, trophy, shrimp, scale_weigh, bandage, week_bar (días 1-7),
<<<<<<< Updated upstream
shrimp_pile (montón de gambas), money_bag, boat (barca de pesca), crutch (muleta), foot (pie con ampollas), zzz (sueño), brick_phone (móvil ladrillo, toy=True con etiqueta JUGUETE), microphone, sound_waves (ruido fuerte), stopwatch (cronómetro con cifra), speech_bubble (bocadillo de taco), astronaut (traje + casco burbuja), golf_club, building (edificio alto), angle_marker (ángulo de tiro), mini_pitch (campo desde arriba con número), bg_park (parque/calle con árboles), dog (perro tipo collie, party=True con gorro de fiesta; el SVG empieza 60 px más arriba: #<cid>-tail cola, #<cid>-head cabeza, nariz=sniff), hedge (seto), newspaper_parcel (paquete en papel de periódico), lead (correa).
=======
shrimp_pile (montón de gambas), money_bag, boat (barca de pesca), crutch (muleta), foot (pie con ampollas), zzz (sueño), brick_phone (móvil ladrillo, toy=True con etiqueta JUGUETE), microphone, sound_waves (ruido fuerte), stopwatch (cronómetro con cifra), speech_bubble (bocadillo de taco), astronaut (traje + casco burbuja), golf_club, building (edificio alto), angle_marker (ángulo de tiro), mini_pitch (campo desde arriba con número), boom (estallido de cómic), newspaper (periódico con titular).
>>>>>>> Stashed changes
Fondos: bg_pitch (día/noche), bg_stadium, bg_harbor (puerto de isla), bg_moon, bg_xray, fog (capa encima). Si te falta algo, añádelo aquí (no en build.py).
"""
import math
from art import svg, INK, SW, character

GRASS1, GRASS2 = "#4CAF50", "#43A047"


# ---------- objetos ----------
def ball(cid="ball", w=160):
    """Balón clásico. Gira con: tl.to("#<cid>-rot",{rotation:360,...})"""
    pents = ""
    for k in range(5):
        a = math.radians(-90 + 72 * k)
        cx, cy = 100 + 62 * math.cos(a), 100 + 62 * math.sin(a)
        pts = " ".join(f"{cx+22*math.cos(math.radians(-90+72*j)+a+math.pi/2):.0f},{cy+22*math.sin(math.radians(-90+72*j)+a+math.pi/2):.0f}" for j in range(5))
        pents += f'<polygon points="{pts}" fill="{INK}"/>'
    centre = " ".join(f"{100+26*math.cos(math.radians(-90+72*j)):.0f},{100+26*math.sin(math.radians(-90+72*j)):.0f}" for j in range(5))
    inner = (f'<g id="{cid}-rot" style="transform-origin:100px 100px">'
             f'<clipPath id="{cid}-c"><circle cx="100" cy="100" r="86"/></clipPath>'
             f'<circle cx="100" cy="100" r="86" fill="#fff"/><g clip-path="url(#{cid}-c)">{pents}<polygon points="{centre}" fill="{INK}"/></g>'
             f'<circle cx="100" cy="100" r="86" fill="none" stroke="{INK}" stroke-width="{SW}"/></g>')
    return svg(inner, "0 0 200 200", w, w)


def goal(cid="goal", w=900, net=True):
    """Portería vista de frente (postes blancos + red)."""
    mesh = ""
    if net:
        mesh = "".join(f'<path d="M{x} 70 l{(x-450)*0.06:.0f} 330" stroke="#cfd8dc" stroke-width="4"/>' for x in range(80, 830, 50))
        mesh += "".join(f'<path d="M70 {y} H830" stroke="#cfd8dc" stroke-width="4"/>' for y in range(110, 400, 45))
    inner = (f'<rect x="70" y="70" width="760" height="330" fill="#fff" opacity=".18"/>{mesh}'
             f'<path d="M50 420 V50 H850 V420" fill="none" stroke="{INK}" stroke-width="44" stroke-linejoin="round"/>'
             f'<path d="M50 420 V50 H850 V420" fill="none" stroke="#fff" stroke-width="26" stroke-linejoin="round"/>')
    return svg(inner, "0 0 900 440", w, int(w * 440 / 900))


def red_card(cid="rc", w=200, color="#E53935"):
    inner = (f'<g id="{cid}-c" style="transform-origin:80px 120px"><rect x="20" y="10" width="120" height="170" rx="14" fill="{color}" stroke="{INK}" stroke-width="{SW}"/>'
             '<rect x="36" y="26" width="30" height="80" rx="10" fill="#fff" opacity=".3"/></g>')
    return svg(inner, "0 0 160 190", w, int(w * 190 / 160))


def held_card(color="#E53935", cid="hc"):
    """Tarjeta en la mano levantada: pásala como extra_front de F.referee(..., arms="up"). Anima #<cid>-c."""
    return (f'<g id="{cid}-c" style="transform-origin:330px 200px"><rect x="318" y="20" width="100" height="140" rx="12" fill="{color}" stroke="{INK}" stroke-width="{SW}" transform="rotate(12 368 90)"/>'
            '<rect x="334" y="34" width="24" height="64" rx="8" fill="#fff" opacity=".3" transform="rotate(12 368 90)"/></g>'
            f'<circle cx="318" cy="218" r="15" fill="#FFF4E6" stroke="{INK}" stroke-width="7"/>')


def whistle(w=160):
    inner = (f'<path d="M30 60 h90 a40 40 0 1 1 -10 50 h-80z" fill="#CFD8DC" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             f'<circle cx="140" cy="85" r="14" fill="#90A4AE" stroke="{INK}" stroke-width="6"/>'
             f'<path d="M30 60 q-16 -30 -10 -50" fill="none" stroke="#E53935" stroke-width="8"/>')
    return svg(inner, "0 0 200 150", w, int(w * 150 / 200))


def scoreboard(cid="sb", left="0", right="0", t1="LOCAL", t2="VISITA", w=860, clock=""):
    """Marcador. Cambia la cifra con tl.set("#<cid>-l",{textContent:"5"},t) o reemplaza el bloque."""
    ck = (f'<rect x="330" y="200" width="200" height="66" rx="12" fill="#263238" stroke="{INK}" stroke-width="6"/>'
          f'<text id="{cid}-t" x="430" y="248" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="44" fill="#FFD23F">{clock}</text>') if clock else ""
    inner = (f'<rect x="10" y="10" width="840" height="200" rx="26" fill="#37474F" stroke="{INK}" stroke-width="{SW}"/>'
             f'<rect x="40" y="70" width="320" height="120" rx="16" fill="#111"/><rect x="500" y="70" width="320" height="120" rx="16" fill="#111"/>'
             f'<text x="200" y="56" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="40" fill="#fff">{t1}</text>'
             f'<text x="660" y="56" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="40" fill="#fff">{t2}</text>'
             f'<text id="{cid}-l" x="200" y="168" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="104" fill="#FFD23F">{left}</text>'
             f'<text id="{cid}-r" x="660" y="168" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="104" fill="#FFD23F">{right}</text>'
             f'<text x="430" y="160" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="90" fill="#fff">-</text>{ck}')
    return svg(inner, "0 0 860 280", w, int(w * 280 / 860))


def trophy(w=300):
    inner = (f'<path d="M80 30 h140 v70 a70 70 0 0 1 -140 0z" fill="#FFC83D" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
             f'<path d="M80 50 h-40 q0 60 50 70 M220 50 h40 q0 60 -50 70" fill="none" stroke="{INK}" stroke-width="{SW}"/>'
             f'<rect x="135" y="168" width="30" height="50" fill="#FFC83D" stroke="{INK}" stroke-width="8"/>'
             f'<rect x="90" y="218" width="120" height="40" rx="8" fill="#8D6E63" stroke="{INK}" stroke-width="8"/>'
             '<rect x="100" y="44" width="22" height="70" rx="10" fill="#fff" opacity=".45"/>')
    return svg(inner, "0 0 300 270", w, int(w * 270 / 300))


def shrimp(w=200, cid="sh"):
    segs = "".join(f'<path d="M{60+k*22} {70+k*6} q10 -30 20 -36" fill="none" stroke="#C0522E" stroke-width="5"/>' for k in range(5))
    inner = (f'<path d="M40 90 q30 -70 120 -50 q50 14 40 60 q-10 30 -40 30 q20 -30 -10 -40 q-60 -20 -90 40 q-26 -10 -20 -40z" fill="#FF8A65" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             f'{segs}<circle cx="70" cy="70" r="7" fill="{INK}"/>'
             f'<path d="M48 76 q-40 -30 -40 -60 M54 70 q-20 -40 0 -64" fill="none" stroke="{INK}" stroke-width="4"/>')
    return svg(inner, "0 0 220 150", w, int(w * 150 / 220))


def scale_weigh(w=520, cid="bs"):
    """Báscula grande (para pesajes)."""
    inner = (f'<rect x="60" y="300" width="400" height="60" rx="14" fill="#90A4AE" stroke="{INK}" stroke-width="{SW}"/>'
             f'<rect x="230" y="120" width="60" height="180" fill="#B0BEC5" stroke="{INK}" stroke-width="{SW}"/>'
             f'<circle cx="260" cy="110" r="96" fill="#fff" stroke="{INK}" stroke-width="{SW}"/>'
             + "".join(f'<path d="M{260+80*math.cos(math.radians(a)):.0f} {110+80*math.sin(math.radians(a)):.0f} L{260+66*math.cos(math.radians(a)):.0f} {110+66*math.sin(math.radians(a)):.0f}" stroke="{INK}" stroke-width="6"/>' for a in range(-210, 31, 30))
             + f'<g id="{cid}-n" style="transform-origin:260px 110px"><path d="M260 110 L260 40" stroke="#E53935" stroke-width="10" stroke-linecap="round"/></g>'
             f'<circle cx="260" cy="110" r="12" fill="{INK}"/>')
    return svg(inner, "0 0 520 370", w, int(w * 370 / 520))


def bandage(w=120):
    inner = (f'<rect x="10" y="30" width="140" height="56" rx="26" fill="#F5C99B" stroke="{INK}" stroke-width="7" transform="rotate(-20 80 58)"/>'
             '<rect x="58" y="38" width="44" height="40" rx="6" fill="#fff" opacity=".7" transform="rotate(-20 80 58)"/>')
    return svg(inner, "0 0 160 120", w, int(w * 120 / 160))


def number(n, x=200, y=492, color="#fff"):
    """Dorsal para pasar como extra_front de A.character (coordenadas del personaje)."""
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="70" '
            f'fill="{color}" stroke="{INK}" stroke-width="6" paint-order="stroke">{n}</text>')


def week_bar(cid="wk", day=1, w=760, labels=True):
    """Barra de 7 días (para historias "día a día"). Rellena hasta `day`; el día actual es #<cid>-d<day> (anímalo)."""
    step = (w - 120) / 6
    dots = f'<path d="M60 60 H{w-60}" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
    dots += f'<path d="M60 60 H{60+step*(day-1):.0f}" stroke="#FFD23F" stroke-width="8" stroke-linecap="round"/>'
    for k in range(1, 8):
        x = 60 + step * (k - 1)
        fill = "#FFD23F" if k <= day else "#fff"
        r = 34 if k == day else 24
        dots += (f'<g id="{cid}-d{k}" style="transform-origin:{x:.0f}px 60px"><circle cx="{x:.0f}" cy="60" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="8"/>'
                 + (f'<text x="{x:.0f}" y="{60+(13 if k == day else 10)}" text-anchor="middle" font-family="Nunito" font-weight="900" '
                    f'font-size="{36 if k == day else 26}" fill="{INK}">{k}</text>' if labels else "") + '</g>')
    return svg(dots, f"0 0 {w} 120", w, int(w * 120 / w))


def crutch(w=120):
    """Muleta (ponla al lado de un personaje)."""
    inner = (f'<path d="M40 20 L60 470 M100 20 L80 470" stroke="#90A4AE" stroke-width="14" stroke-linecap="round"/>'
             f'<path d="M40 20 L60 470 M100 20 L80 470" fill="none" stroke="{INK}" stroke-width="4" opacity=".5"/>'
             f'<rect x="20" y="6" width="100" height="30" rx="14" fill="#546E7A" stroke="{INK}" stroke-width="7"/>'
             f'<rect x="44" y="200" width="54" height="22" rx="8" fill="#546E7A" stroke="{INK}" stroke-width="6"/>'
             f'<rect x="56" y="460" width="32" height="30" rx="8" fill="#37474F" stroke="{INK}" stroke-width="6"/>')
    return svg(inner, "0 0 140 500", w, int(w * 500 / 140))


def foot(w=600, blisters=3):
    """Pie descalzo visto de lado con ampollas (ids nada: anímalo entero)."""
    toes = "".join(f'<ellipse cx="{430+k*34}" cy="{196-k*8}" rx="26" ry="22" fill="#FFE0C2" stroke="{INK}" stroke-width="8"/>' for k in range(4))
    bl = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFF8F0" stroke="#E57373" stroke-width="7"/>'
                 f'<circle cx="{x-r//3}" cy="{y-r//3}" r="{r//3}" fill="#fff"/>'
                 for x, y, r in ((190, 250, 34), (330, 236, 28), (470, 150, 22))[:blisters])
    inner = (f'<path d="M60 120 q-10 -100 60 -110 h70 q30 0 40 60 q10 60 60 80 q120 20 220 30 q70 20 60 70 '
             f'q-10 50 -120 50 h-330 q-70 0 -60 -180z" fill="#FFE0C2" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
             f'{toes}{bl}')
    return svg(inner, "0 0 620 330", w, int(w * 330 / 620))


def zzz(cid="zz", w=220):
    """Tres zetas de sueño (#<cid>-z0..z2, anímalas subiendo)."""
    inner = "".join(f'<text id="{cid}-z{k}" x="{20+k*60}" y="{200-k*60}" font-family="Nunito" font-weight="900" font-size="{60+k*20}" '
                    f'fill="#fff" stroke="{INK}" stroke-width="7" paint-order="stroke">Z</text>' for k in range(3))
    return svg(inner, "0 0 240 220", w, int(w * 220 / 240))


def brick_phone(cid="ph", w=130, toy=False):
    """Móvil ladrillo de los 80 (antena + teclas). toy=True le pone una etiqueta «JUGUETE» (#<cid>-tag, anímala)."""
    keys = "".join(f'<rect x="{34+c*34}" y="{150+r*30}" width="24" height="18" rx="5" fill="#CFD8DC" stroke="{INK}" stroke-width="3"/>'
                   for r in range(4) for c in range(3))
    tag = (f'<g id="{cid}-tag" style="transform-origin:70px 250px"><path d="M10 222 h120 l14 26 l-14 26 h-120z" fill="#FFD23F" stroke="{INK}" stroke-width="6"/>'
           f'<text x="70" y="258" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="28" fill="{INK}">JUGUETE</text></g>') if toy else ""
    inner = (f'<rect x="88" y="0" width="16" height="70" rx="8" fill="#37474F" stroke="{INK}" stroke-width="5"/>'
             f'<rect x="20" y="50" width="110" height="250" rx="20" fill="#455A64" stroke="{INK}" stroke-width="{SW}"/>'
             f'<rect x="34" y="72" width="82" height="58" rx="8" fill="#AED581" stroke="{INK}" stroke-width="5"/>{keys}{tag}')
    return svg(inner, "0 -6 150 312", w, int(w * 312 / 150))


def microphone(w=110):
    inner = (f'<rect x="44" y="90" width="32" height="170" rx="14" fill="#37474F" stroke="{INK}" stroke-width="8"/>'
             f'<circle cx="60" cy="58" r="50" fill="#B0BEC5" stroke="{INK}" stroke-width="{SW}"/>'
             '<path d="M24 50 h72 M22 70 h76 M34 30 h52" stroke="#78909C" stroke-width="5"/>')
    return svg(inner, "0 0 120 270", w, int(w * 270 / 120))


# ---------- personajes ----------
HAIR = {"corto": "M66 190 q-16 -170 134 -172 q150 2 134 172 q-30 -96 -134 -96 q-104 0 -134 96z",
        "rizos": "M62 200 q-30 -60 0 -110 q10 -70 80 -80 q60 -40 120 0 q70 10 80 80 q30 50 0 110 q-40 -100 -140 -100 q-100 0 -140 100z"}


def hair(kind="corto", color="#3E2723"):
    """Pelo (para extra_front de A.character). kind: corto | rizos | "" (calvo)."""
    return f'<path d="{HAIR[kind]}" fill="{color}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>' if kind else ""


def player(cid, shirt="#E53935", n=None, exprs=("neutral",), arms="down", stripes=False, w=400, extra_front="",
           pelo="corto", pelo_color="#3E2723"):
    return character(cid, hat_kind=hair(pelo, pelo_color), shirt=shirt, stripes=stripes, exprs=exprs, arms=arms,
                     extra_front=(number(n) if n is not None else "") + extra_front, w=w)


def referee(cid, exprs=("neutral",), arms="down", w=400, extra_front=""):
    return character(cid, hat_kind=hair("corto", "#9E9E9E"), shirt="#212121", exprs=exprs, arms=arms, w=w,
                     extra_front='<path d="M170 330 l30 30 l30 -30" fill="none" stroke="#fff" stroke-width="8"/>' + extra_front)


def keeper(cid, exprs=("neutral",), arms="down", shirt="#7CB342", w=400, gloves=True, extra_front=""):
    from art import ARMS
    g = ""
    if gloves:
        (_, _, h1, h2) = ARMS[arms]
        g = "".join(f'<circle cx="{x}" cy="{y}" r="24" fill="#FFEB3B" stroke="{INK}" stroke-width="7"/>' for x, y in (h1, h2))
    cap = f'<path d="M72 150 q128 -190 256 0 z" fill="#263238" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
    return character(cid, hat_kind=cap, shirt=shirt, exprs=exprs, arms=arms, w=w,
                     extra_front=g + number(1) + extra_front)


def police(cid, exprs=("neutral",), arms="down", w=400, extra_front=""):
    """Policía genérico de casco alto (estilo antiguo), uniforme azul marino con placa."""
    helmet = (f'<path d="M96 150 q4 -150 104 -190 q100 40 104 190 z" fill="#1A237E" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
              f'<ellipse cx="200" cy="150" rx="128" ry="22" fill="#1A237E" stroke="{INK}" stroke-width="{SW}"/>'
              f'<circle cx="200" cy="-44" r="14" fill="#FFD23F" stroke="{INK}" stroke-width="6"/>'
              f'<path d="M200 60 l26 22 l-10 32 h-32 l-10 -32z" fill="#FFD23F" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')
    badge = (f'<path d="M168 360 l14 12 l-6 18 h-16 l-6 -18z" fill="#FFD23F" stroke="{INK}" stroke-width="5"/>'
             '<path d="M200 330 V510" stroke="#0D1442" stroke-width="6"/>'
             + "".join(f'<circle cx="214" cy="{y}" r="7" fill="#CFD8DC" stroke="{INK}" stroke-width="4"/>' for y in (370, 420, 470)))
    return character(cid, hat_kind=helmet, shirt="#1A237E", exprs=exprs, arms=arms, w=w, extra_front=badge + extra_front)


# ---------- fondos (1080x1920) ----------
def bg_pitch(cid="pitch", night=False):
    """Césped a rayas con líneas, en perspectiva suave. Grada arriba."""
    stripes = "".join(f'<rect x="0" y="{700+k*140}" width="1080" height="140" fill="{GRASS1 if k % 2 else GRASS2}"/>' for k in range(9))
    sky = "#0D1B3E" if night else "#8FD3FF"
    crowd = "".join(f'<circle cx="{x}" cy="{y}" r="22" fill="{c}"/>'
                    for i, (x, y, c) in enumerate((x, y, ["#E53935", "#FFD23F", "#1E88E5", "#fff", "#8E24AA"][(x // 44 + y) % 5])
                                                  for y in range(420, 640, 50) for x in range(20 + (y // 50 % 2) * 22, 1080, 44)))
    lights = "".join(f'<circle cx="{x}" cy="150" r="40" fill="#FFF59D" opacity=".9"/>' for x in (140, 940)) if night else ""
    inner = (f'<rect width="1080" height="1920" fill="{sky}"/>{lights}'
             f'<rect y="380" width="1080" height="320" fill="#455A64"/>{crowd}'
             f'<rect y="660" width="1080" height="40" fill="#1E88E5"/>'
             f'{stripes}<path d="M0 1310 H1080" stroke="#fff" stroke-width="10" opacity=".8"/>'
             '<ellipse cx="540" cy="1310" rx="300" ry="110" fill="none" stroke="#fff" stroke-width="10" opacity=".8"/>'
             '<circle cx="540" cy="1310" r="12" fill="#fff"/>')
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_stadium(cid="stad", c1="#1E3A8A", c2="#0B1437"):
    """Fondo azul de estadio con focos (para datos/cifras grandes)."""
    rays = "".join(f'<path d="M{x} -40 L{x-260} 1920 L{x+260} 1920z" fill="#fff" opacity=".06"/>' for x in (180, 540, 900))
    inner = (f'<defs><radialGradient id="{cid}-g" cx=".5" cy=".35" r=".9"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient></defs>'
             f'<rect width="1080" height="1920" fill="url(#{cid}-g)"/>{rays}'
             + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff" opacity=".25"/>' for x in range(40, 1080, 120) for y in range(60, 1920, 160)))
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_moon(cid="moon"):
    stars = "".join(f'<circle cx="{(k*197)%1080}" cy="{(k*331)%1100}" r="{2+k%4}" fill="#fff" opacity=".8"/>' for k in range(70))
    craters = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*0.35:.0f}" fill="#9E9E9E" stroke="#757575" stroke-width="5"/>'
                      for x, y, r in ((160, 1420, 70), (700, 1500, 110), (420, 1720, 90), (950, 1780, 60), (300, 1300, 40)))
    earth = ('<circle cx="840" cy="300" r="110" fill="#1E88E5" stroke="#0D47A1" stroke-width="8"/>'
             '<path d="M770 260 q40 -40 70 0 q20 40 -20 60 q-30 -10 -50 -60z M860 330 q30 -20 50 10 q-10 30 -40 20z" fill="#66BB6A"/>')
    inner = (f'<rect width="1080" height="1920" fill="#050816"/>{stars}{earth}'
             f'<path d="M0 1260 q540 -90 1080 0 V1920 H0z" fill="#BDBDBD" stroke="{INK}" stroke-width="{SW}"/>{craters}')
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def fog(cid="fog", opacity=.85):
    """Capa de niebla para poner encima de un fondo (z alto). Anímala con x lento."""
    blobs = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx*0.45:.0f}" fill="#ECEFF1"/>'
                    for x, y, rx in ((100, 700, 380), (600, 820, 460), (1000, 660, 360), (300, 1100, 520), (900, 1200, 480), (500, 1500, 560)))
    inner = f'<defs><filter id="{cid}-b"><feGaussianBlur stdDeviation="40"/></filter></defs><g filter="url(#{cid}-b)" opacity="{opacity}">{blobs}</g>'
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def bg_xray(cid="xr"):
    """Radiografía de cuello (negativo azul)."""
    vert = "".join(f'<rect x="490" y="{y}" width="100" height="70" rx="20" fill="#E3F2FD" opacity=".85"/>' for y in range(560, 1300, 92))
    crack = '<path d="M478 930 l40 14 l-12 18 l50 10 l-10 20 l60 8" fill="none" stroke="#FF5252" stroke-width="12" stroke-linecap="round"/>'
    inner = (f'<rect width="1080" height="1920" fill="#0A1F33"/>'
             '<path d="M380 300 q160 -140 320 0 q60 160 -20 280 q-20 40 -40 60 V1400 H440 V640 q-20 -20 -40 -60 q-80 -120 -20 -280z" fill="#1E4A6E" opacity=".7"/>'
             f'{vert}{crack}')
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def shrimp_pile(w=520, cid="sp"):
    """Montón de gambas (para pagos/fichajes con comida). Anímalo entero (scale desde abajo)."""
    import random
    r = random.Random(7)
    items = ""
    for row, (n, y, x0, x1) in enumerate(((9, 250, 20, 470), (7, 190, 60, 420), (5, 130, 110, 370), (3, 75, 160, 320))):
        for k in range(n):
            x = x0 + (x1 - x0) * k / max(1, n - 1) + r.randint(-10, 10)
            a = r.randint(-40, 40)
            items += (f'<g transform="translate({x:.0f} {y + r.randint(-8, 8)}) rotate({a}) scale(.42)">'
                      f'<path d="M40 90 q30 -70 120 -50 q50 14 40 60 q-10 30 -40 30 q20 -30 -10 -40 q-60 -20 -90 40 q-26 -10 -20 -40z" '
                      f'fill="{["#FF8A65", "#FF7043", "#FFAB91"][(k + row) % 3]}" stroke="{INK}" stroke-width="12" stroke-linejoin="round"/>'
                      f'<circle cx="70" cy="70" r="9" fill="{INK}"/></g>')
    inner = f'<ellipse cx="260" cy="330" rx="250" ry="34" fill="#000" opacity=".2"/>{items}'
    return svg(inner, "0 0 520 370", w, int(w * 370 / 520))


def money_bag(w=220, label="$"):
    """Saco de dinero con símbolo (label)."""
    inner = (f'<path d="M80 60 q-20 -40 20 -44 q20 10 40 0 q40 4 20 44" fill="#C8A165" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             f'<path d="M80 60 q-80 60 -60 150 q20 50 100 50 q80 0 100 -50 q20 -90 -60 -150z" fill="#D4A95E" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
             f'<path d="M78 62 h84" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
             f'<text x="120" y="205" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="90" fill="#2E7D32" stroke="{INK}" stroke-width="5" paint-order="stroke">{label}</text>')
    return svg(inner, "0 0 240 270", w, int(w * 270 / 240))


def boat(w=420, cid="boat", color="#E53935"):
    """Barca de pesca (anímala con un balanceo suave: rotation ±4)."""
    inner = (f'<path d="M190 20 V190" stroke="{INK}" stroke-width="12"/><path d="M196 30 L320 170 H196z" fill="#fff" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             f'<path d="M20 190 H400 L350 280 H70z" fill="{color}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
             f'<path d="M50 220 H372" stroke="#fff" stroke-width="10" opacity=".7"/>')
    return svg(inner, "0 0 420 300", w, int(w * 300 / 420))


def bg_harbor(cid="harbor", sunny=True):
    """Puerto de pescadores en una isla: cielo, mar, islotes con casitas de madera y muelle."""
    sky = "#8FD3FF" if sunny else "#5C7A99"
    houses = "".join(f'<rect x="{x}" y="560" width="110" height="90" fill="{c}" stroke="{INK}" stroke-width="8"/>'
                     f'<path d="M{x-10} 562 L{x+55} 500 L{x+120} 562z" fill="#5D4037" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
                     for x, c in ((120, "#E53935"), (300, "#FFF3E0"), (480, "#FFD23F"), (760, "#E53935")))
    waves = "".join(f'<path d="M{x} {y} q30 -18 60 0" fill="none" stroke="#fff" stroke-width="6" opacity=".5"/>'
                    for y in range(760, 1900, 120) for x in range(((y // 120) % 2) * 70, 1080, 160))
    inner = (f'<rect width="1080" height="1920" fill="{sky}"/>'
             + ('<circle cx="880" cy="240" r="90" fill="#FFE57F"/>' if sunny else '')
             + f'<path d="M0 650 q260 -170 560 -40 q300 -140 520 -10 V720 H0z" fill="#7CB342" stroke="{INK}" stroke-width="{SW}"/>{houses}'
             f'<rect y="700" width="1080" height="1220" fill="#1E88E5"/>{waves}'
             f'<rect x="-20" y="1180" width="540" height="40" fill="#8D6E63" stroke="{INK}" stroke-width="8"/>'
             + "".join(f'<rect x="{x}" y="1210" width="26" height="160" fill="#6D4C41" stroke="{INK}" stroke-width="6"/>' for x in (40, 200, 360, 480)))
    return svg(inner, "0 0 1080 1920", 1080, 1920)


def sound_waves(cid="sw", w=300, color="#FFD23F"):
    """Tres arcos de sonido (ruido fuerte) que salen hacia la derecha. Anímalos con #<cid>-a1/-a2/-a3 (opacity/scale)."""
    arcs = "".join(f'<path id="{cid}-a{i}" d="M{40+i*50} {150-40-i*30} q{40+i*25} {40+i*30} 0 {80+i*60}" fill="none" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>'
                   f'<path d="M{40+i*50} {150-40-i*30} q{40+i*25} {40+i*30} 0 {80+i*60}" fill="none" stroke="{color}" stroke-width="12" stroke-linecap="round"/>'
                   for i in range(3))
    return svg(arcs, "0 0 260 300", w, int(w * 300 / 260))


def stopwatch(cid="stw", w=320, text="0:02"):
    """Cronómetro con pantalla; cambia la cifra con tl.set("#<cid>-t",{textContent:"0:01"},t). La aguja es #<cid>-n (svgOrigin 150 170)."""
    inner = (f'<rect x="125" y="10" width="50" height="34" rx="8" fill="#90A4AE" stroke="{INK}" stroke-width="8"/>'
             f'<circle cx="150" cy="170" r="125" fill="#fff" stroke="{INK}" stroke-width="{SW*1.4}"/>'
             + "".join(f'<path d="M{150+100*math.cos(math.radians(a)):.0f} {170+100*math.sin(math.radians(a)):.0f} L{150+112*math.cos(math.radians(a)):.0f} {170+112*math.sin(math.radians(a)):.0f}" stroke="{INK}" stroke-width="8"/>' for a in range(0, 360, 30))
             + f'<rect x="80" y="200" width="140" height="56" rx="10" fill="#263238"/>'
             f'<text id="{cid}-t" x="150" y="245" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="46" fill="#FF5A4E">{text}</text>'
             f'<path id="{cid}-n" d="M150 170 L150 80" stroke="#E53935" stroke-width="10" stroke-linecap="round"/>'
             f'<circle cx="150" cy="170" r="12" fill="{INK}"/>')
    return svg(inner, "0 0 300 300", w, w)


def speech_bubble(text="¡#@%&!", w=520, color="#fff", txt_color="#E53935"):
    """Bocadillo de diálogo con cola abajo a la izquierda (tacos, gritos)."""
    inner = (f'<path d="M60 20 h400 a40 40 0 0 1 40 40 v120 a40 40 0 0 1 -40 40 h-300 l-80 60 l20 -60 h-40 a40 40 0 0 1 -40 -40 v-120 a40 40 0 0 1 40 -40z" '
             f'fill="{color}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
             f'<text x="260" y="152" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="96" fill="{txt_color}" stroke="{INK}" stroke-width="4" paint-order="stroke">{text}</text>')
    return svg(inner, "0 0 520 290", w, int(w * 290 / 520))


# ---------- espacio / física (18-dic, chutar en la Luna) ----------
def astronaut(cid, exprs=("neutral",), arms="down", w=400, suit="#ECEFF1", extra_front=""):
    """Astronauta genérico: traje blanco, mochila y casco de burbuja (la cara se ve a través). Mismas ids que A.character."""
    pack = f'<rect x="110" y="330" width="180" height="200" rx="26" fill="#B0BEC5" stroke="{INK}" stroke-width="{SW}"/>'
    bubble = (f'<g style="pointer-events:none"><circle cx="200" cy="195" r="168" fill="#B3E5FC" opacity=".22"/>'
              f'<circle cx="200" cy="195" r="168" fill="none" stroke="{INK}" stroke-width="{SW}"/>'
              f'<circle cx="200" cy="195" r="160" fill="none" stroke="#fff" stroke-width="6" opacity=".6"/>'
              '<path d="M90 120 q40 -70 110 -80" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round" opacity=".75"/>'
              f'<rect x="150" y="344" width="100" height="26" rx="10" fill="#90A4AE" stroke="{INK}" stroke-width="7"/></g>')
    panel = (f'<rect x="168" y="400" width="64" height="44" rx="8" fill="#455A64" stroke="{INK}" stroke-width="6"/>'
             '<circle cx="186" cy="422" r="7" fill="#E53935"/><circle cx="212" cy="422" r="7" fill="#43A047"/>')
    return character(cid, hat_kind="", shirt=suit, exprs=exprs, arms=arms, w=w, extra_back=pack,
                     extra_front=panel + bubble + extra_front)


def golf_club(w=120):
    """Palo de golf (para extra_front con arms="hold" o suelto)."""
    inner = (f'<path d="M60 10 L60 300" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
             f'<path d="M60 10 L60 300" stroke="#B0BEC5" stroke-width="8" stroke-linecap="round"/>'
             f'<path d="M52 296 h60 q14 0 10 16 l-4 10 h-66z" fill="#78909C" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
             f'<rect x="50" y="6" width="20" height="70" rx="8" fill="#212121"/>')
    return svg(inner, "0 0 140 330", w, int(w * 330 / 140))


def building(cid="bld", w=300, floors=14, color="#5C6BC0"):
    """Edificio alto con ventanas (para comparar alturas). Alto = w*3,2."""
    h = 960
    win = "".join(f'<rect x="{30+c*62}" y="{40+r*(h-80)//floors}" width="40" height="{max(14,(h-80)//floors-22)}" rx="4" fill="#FFF59D" stroke="{INK}" stroke-width="4"/>'
                  for r in range(floors) for c in range(4))
    inner = (f'<rect x="8" y="8" width="284" height="{h-16}" rx="10" fill="{color}" stroke="{INK}" stroke-width="{SW}"/>{win}'
             f'<path d="M120 8 V-40 M180 8 V-60" stroke="{INK}" stroke-width="8"/>')
    return svg(inner, "0 -70 300 1030", w, int(w * 1030 / 300))


def angle_marker(deg=45, w=420, label="45°"):
    """Ángulo de tiro: suelo + línea inclinada + arco y cifra. Línea inclinada = #ang-l (anímala con scaleX)."""
    a = math.radians(deg)
    x2, y2 = 40 + 340 * math.cos(a), 360 - 340 * math.sin(a)
    ax, ay = 40 + 150 * math.cos(a), 360 - 150 * math.sin(a)
    inner = (f'<path d="M40 360 H400" stroke="{INK}" stroke-width="22" stroke-linecap="round"/><path d="M40 360 H400" stroke="#fff" stroke-width="10" stroke-linecap="round"/>'
             f'<path d="M40 360 L{x2:.0f} {y2:.0f}" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
             f'<path d="M40 360 L{x2:.0f} {y2:.0f}" stroke="#FFD23F" stroke-width="10" stroke-linecap="round" stroke-dasharray="26 16"/>'
             f'<path d="M190 360 A150 150 0 0 0 {ax:.0f} {ay:.0f}" fill="none" stroke="#FF5A4E" stroke-width="10"/>'
             f'<text x="250" y="320" font-family="Nunito" font-weight="900" font-size="64" fill="#fff" stroke="{INK}" stroke-width="10" paint-order="stroke">{label}</text>')
    return svg(inner, "0 0 420 400", w, int(w * 400 / 420))


def mini_pitch(n=1, w=760):
    """Campo visto desde arriba, apaisado, con un número (para «N campos seguidos»)."""
    inner = (f'<rect x="6" y="6" width="748" height="168" rx="10" fill="{GRASS2}" stroke="{INK}" stroke-width="{SW}"/>'
             + "".join(f'<rect x="{12+k*92}" y="12" width="46" height="156" fill="{GRASS1}"/>' for k in range(8))
             + '<rect x="20" y="20" width="720" height="140" fill="none" stroke="#fff" stroke-width="6"/>'
             '<path d="M380 20 V160" stroke="#fff" stroke-width="6"/><circle cx="380" cy="90" r="34" fill="none" stroke="#fff" stroke-width="6"/>'
             '<rect x="20" y="50" width="70" height="80" fill="none" stroke="#fff" stroke-width="6"/><rect x="670" y="50" width="70" height="80" fill="none" stroke="#fff" stroke-width="6"/>'
             f'<text x="380" y="118" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="80" fill="#FFD23F" stroke="{INK}" stroke-width="10" paint-order="stroke">{n}</text>')
    return svg(inner, "0 0 760 180", w, int(w * 180 / 760))


<<<<<<< Updated upstream
def dog(cid="dog", w=420, coat="#8D5524", white="#FFF3E0", tongue=True, party=False):
    """Perro tipo collie mirando a la derecha. Ids: #<cid>-tail (cola, origen 70 150), #<cid>-head (cabeza, origen 300 120)."""
    legs = "".join(f'<path d="M{x} 190 v80" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
                   f'<ellipse cx="{x+8}" cy="274" rx="20" ry="10" fill="{white}" stroke="{INK}" stroke-width="6"/>'
                   for x in (110, 150, 250, 285))
    tail = (f'<g id="{cid}-tail" style="transform-origin:70px 150px"><path d="M78 150 q-60 -10 -60 -80 q30 30 70 50z" '
            f'fill="{coat}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/><path d="M26 82 q4 20 20 30" stroke="{white}" stroke-width="10" fill="none" stroke-linecap="round"/></g>')
    body = (f'<ellipse cx="195" cy="170" rx="130" ry="62" fill="{coat}" stroke="{INK}" stroke-width="9"/>'
            f'<path d="M250 130 q40 30 30 90 q-40 10 -60 -30z" fill="{white}"/>')
    tg = f'<path d="M352 150 q6 30 -10 34 q-14 -4 -8 -32z" fill="#FF6F91" stroke="{INK}" stroke-width="5"/>' if tongue else ""
    head = (f'<g id="{cid}-head" style="transform-origin:300px 120px">'
            f'<path d="M262 60 l-10 -50 l42 32z M318 52 l22 -46 l12 52z" fill="{coat}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
            f'<ellipse cx="305" cy="95" rx="62" ry="54" fill="{coat}" stroke="{INK}" stroke-width="9"/>'
            f'<path d="M300 96 q50 -10 80 14 q4 28 -30 36 q-40 2 -56 -20z" fill="{white}" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
            f'{tg}<ellipse cx="382" cy="110" rx="14" ry="11" fill="{INK}"/>'
            f'<g class="eyes" style="transform-origin:318px 80px"><circle cx="318" cy="80" r="9" fill="{INK}"/><circle cx="321" cy="77" r="3" fill="#fff"/></g>'
            f'<path d="M352 138 q-14 8 -30 2" stroke="{INK}" stroke-width="5" fill="none" stroke-linecap="round"/>'
            f'<path d="M232 120 q20 40 70 46" stroke="#D32F2F" stroke-width="12" fill="none" stroke-linecap="round"/></g>')
    if party:  # gorro de fiesta dentro de la cabeza
        head = head[:-4] + (f'<path d="M282 46 l30 -86 l34 80z" fill="#AB47BC" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
                            f'<circle cx="312" cy="-42" r="12" fill="#FFD23F" stroke="{INK}" stroke-width="5"/>'
                            '<path d="M296 10 l30 -4 M302 -14 l22 -4" stroke="#FFD23F" stroke-width="7"/></g>')
    inner = tail + legs + body + head
    return svg(inner, "0 -60 420 350", w, int(w * 350 / 420), 'style="overflow:visible"')


def hedge(w=700, cid="hedge"):
    """Seto verde (arbusto largo). Pon objetos delante o asomando por abajo."""
    blobs = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{INK}" stroke-width="8"/>'
                    for x, y, r, c in ((80, 170, 80, "#2E7D32"), (190, 120, 100, "#388E3C"), (330, 110, 110, "#2E7D32"),
                                       (470, 120, 100, "#388E3C"), (600, 160, 90, "#2E7D32")))
    leaves = "".join(f'<path d="M{x} {y} q12 -14 24 0" stroke="#66BB6A" stroke-width="6" fill="none"/>' for x, y in
                     ((120, 150), (200, 90), (300, 130), (360, 70), (450, 110), (540, 150), (240, 190), (420, 200)))
    inner = f'{blobs}<rect x="10" y="200" width="660" height="60" fill="#2E7D32" stroke="{INK}" stroke-width="8"/>{leaves}'
    return svg(inner, "0 0 700 270", w, int(w * 270 / 700))


def newspaper_parcel(w=320, cid="np", open_=False):
    """Paquete envuelto en papel de periódico atado con cuerda. open_=True: abierto (papel a los lados)."""
    lines = "".join(f'<path d="M{40+k%2*90} {60+k*22} h{70+k%3*20}" stroke="#90A4AE" stroke-width="7"/>' for k in range(7))
    if open_:
        inner = (f'<path d="M10 120 l120 -60 l20 150 l-130 40z M310 120 l-120 -60 l-20 150 l130 40z" fill="#ECEFF1" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
                 f'<path d="M30 140 h60 M40 165 h70 M220 140 h60 M210 165 h70" stroke="#90A4AE" stroke-width="7"/>')
    else:
        inner = (f'<rect x="20" y="40" width="280" height="190" rx="14" fill="#ECEFF1" stroke="{INK}" stroke-width="9"/>'
                 f'<rect x="40" y="52" width="120" height="26" fill="#455A64"/>{lines}'
                 f'<path d="M160 40 v190 M20 135 h280" stroke="#A1887F" stroke-width="10"/>'
                 f'<path d="M160 135 q-30 -40 -40 -10 q10 20 40 10 q30 -40 40 -10 q-10 20 -40 10" fill="none" stroke="#A1887F" stroke-width="8"/>')
    return svg(inner, "0 0 320 260", w, int(w * 260 / 320))


def lead(w=300):
    """Correa de perro (línea roja curva) para poner entre la mano y el collar."""
    return svg(f'<path d="M10 10 q140 160 280 100" stroke="#D32F2F" stroke-width="10" fill="none" stroke-linecap="round"/>', "0 0 300 200", w, int(w*200/300))


def bg_park(cid="park"):
    """Parque de barrio: cielo, árboles, valla, césped y camino. Suelo desde 900 px."""
    trees = "".join(f'<rect x="{x-14}" y="560" width="28" height="200" fill="#6D4C41" stroke="{INK}" stroke-width="7"/>'
                    f'<circle cx="{x}" cy="520" r="{r}" fill="{c}" stroke="{INK}" stroke-width="8"/>'
                    for x, r, c in ((90, 110, "#43A047"), (330, 90, "#388E3C"), (760, 120, "#43A047"), (1010, 95, "#388E3C")))
    houses = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{760-y}" fill="{c}" stroke="{INK}" stroke-width="7"/>'
                     + "".join(f'<rect x="{x+20+k*60}" y="{y+30}" width="34" height="44" fill="#FFF59D" stroke="{INK}" stroke-width="5"/>' for k in range(max(1,(w-20)//60)))
                     for x, y, w, c in ((150, 360, 220, "#A1887F"), (520, 300, 240, "#BCAAA4"), (860, 400, 200, "#8D6E63")))
    fence = "".join(f'<rect x="{x}" y="700" width="18" height="90" fill="#fff" stroke="{INK}" stroke-width="4"/>' for x in range(0, 1080, 48))
    inner = (f'<rect width="1080" height="1920" fill="#9AD8FF"/><circle cx="880" cy="180" r="80" fill="#FFE082"/>'
             f'{houses}{trees}<rect y="760" width="1080" height="1160" fill="#7CB342"/>'
             f'<rect y="740" width="1080" height="14" fill="#fff" stroke="{INK}" stroke-width="4"/>{fence}'
             f'<path d="M0 1150 q540 -120 1080 0 v140 q-540 -120 -1080 0z" fill="#D7CCC8" stroke="{INK}" stroke-width="6"/>')
    return svg(inner, "0 0 1080 1920", 1080, 1920)
=======
# ---------- 19-dic (guerra del fútbol) ----------
def boom(cid="boom", w=520, text="¡BUM!", color="#FF7043", txt_color="#FFD23F"):
    """Estallido de cómic (explosión, golpe, noticia bomba). Late con tl.fromTo("#<cid>-b",{scale:.9},{scale:1.08,...}) (svgOrigin 200 200)."""
    pts = " ".join(f"{200+(190 if k % 2 == 0 else 120)*math.cos(math.radians(k*22.5)):.0f},{200+(190 if k % 2 == 0 else 120)*math.sin(math.radians(k*22.5)):.0f}" for k in range(16))
    pts2 = " ".join(f"{200+(130 if k % 2 == 0 else 85)*math.cos(math.radians(k*22.5+11)):.0f},{200+(130 if k % 2 == 0 else 85)*math.sin(math.radians(k*22.5+11)):.0f}" for k in range(16))
    inner = (f'<g id="{cid}-b"><polygon points="{pts}" fill="{color}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
             f'<polygon points="{pts2}" fill="#FFD23F" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
             f'<text x="200" y="230" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="{int(min(110, 560/max(1,len(text))))}" fill="{txt_color}" stroke="{INK}" stroke-width="12" paint-order="stroke">{text}</text></g>')
    return svg(inner, "0 0 400 400", w, w, 'style="overflow:visible"')


def newspaper(w=560, headline="LA GUERRA<br>DEL FÚTBOL", name="EL DIARIO"):
    """Periódico con titular grande (2 líneas con <br>). Inclínalo con rotation al hacer pop."""
    lines = headline.split("<br>")
    fs = 64 if max(len(l) for l in lines) <= 10 else 52
    txt = "".join(f'<text x="280" y="{190+i*(fs+8)}" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="{fs}" fill="{INK}">{l}</text>' for i, l in enumerate(lines))
    cols = "".join(f'<rect x="{50+c*160}" y="{330+r*30}" width="140" height="14" rx="5" fill="#9E9E9E"/>' for c in range(3) for r in range(5))
    inner = (f'<rect x="10" y="10" width="540" height="500" rx="8" fill="#F5F1E6" stroke="{INK}" stroke-width="{SW}"/>'
             f'<text x="280" y="80" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="46" fill="#5D4037">{name}</text>'
             f'<path d="M40 102 H520" stroke="{INK}" stroke-width="6"/>{txt}{cols}')
    return svg(inner, "0 0 560 520", w, int(w * 520 / 560))
>>>>>>> Stashed changes
