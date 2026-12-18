# Aprendizajes (se reescribe tras cada publicación con los datos de Instagram y YouTube)

## Lo que ha pedido Victor tras revisar los primeros vídeos (17-dic-2026)
- El vídeo de la miel iba lento: más ritmo, frases más cortas, plano nuevo cada 1,5-2 s, voz más rápida.
- Algunos efectos de sonido estaban altos: efectos siempre bajos, por debajo de la voz.
- Duración: datos 30-45 s.

## Fútbol (@minuto90.datos)

Actualizado 18-dic-2026, 12:37.

### Ranking Instagram
| # | reel | dur. | views | alcance | ver medio | retención | skip 3 s | likes/coment./guard./compart. |
|---|---|---|---|---|---|---|---|---|
| 1 | Partido de una semana (fut-21, 11:33) | 34,7 s | 21 | 8 | 10,8 s | 31 % | 38,5 % | 0 / 0 / 0 / 0 (2 h) |
| 2 | Futbolista sin saber jugar (fut-22, 12:33) | 31,4 s | 0 | 0 | – | – | – | recién publicado |

Solo 1 reel con cifras y muy pocas (8 personas): conclusiones provisionales.
- Skip 38,5 % ≈ el de la miel en @nolosabias240 (~37 %): el gancho «168 horas seguidas» está en la media, no la bate.
- Retención 31 % (10,8 s de 34,7 s): se van hacia el día 2-3 de la historia «día a día». Si se repite en
  los siguientes, acortar los tramos repetitivos (≤2 s por día) y meter la cifra final (1.797-1.830) antes.
- Arranque lento de cuenta nueva: 21 views en 2 h (la miel tenía 79 a las 1,5 h). Vigilar a las 15:00; si
  fut-21 y fut-22 siguen <50 views, la cuenta no se está repartiendo (no es culpa del vídeo).
Mientras tanto aplica las reglas de Datos: dato fuerte en <2 s, 30-40 s, sin anunciar la explicación,
pregunta fácil A/B al final. En el próximo análisis compara skip y ver medio de fut-21, fut-22 y fut-23.

### Fallos de montaje corregidos (no repetir)
- (18-dic, partido de una semana) Los carteles fijos de arriba (z 20) tapaban el rótulo del 2.º plano: al cortar de plano, quita o funde los carteles del 1.º.
- (18-dic) `fromTo` con `yoyo:true` vuelve al valor inicial: si algo debe quedarse grande, no uses yoyo (el «día actual» se quedaba diminuto).
- (18-dic) Barras/textos finos sobre la grada (fondo muy cargado) no se leen: ponles una placa oscura detrás.
- (18-dic) Variables JS de contadores sin guiones (`const cs02_num`, no `cs02-num`): si no, la escena entera no carga.
- (18-dic) Historias «día a día»: cartel «DÍA N» + `F.week_bar` arriba y un plano nuevo en cada día funciona y da ritmo (≈3 s por día).
- (18-dic, futbolista sin saber jugar) Zoom de cámara fuerte (scale 1.5 + x) en el `-cam` saca de cuadro los rótulos grandes, que van dentro de la cámara: zoom ≤ 1,25 y desplazamiento ≤ 60 px, o rótulo más pequeño.
- (18-dic) No desplaces un fondo de 1080x1920 (top negativo): deja una franja negra abajo. Mueve los personajes, no el fondo.
- (18-dic) Nada por debajo de 1248 px, tampoco objetos (el balón tachado estaba a 1300): ponlos a la altura del personaje.
- (18-dic) Las fotos cada 2 s de `stills/` se saltan planos: para revisar, saca 1 foto por segundo (hoja 8x4).
- (18-dic, dos meses en cama) Ids repetidos: ningún elemento puede llamarse `{sid}-sh`, `-cam`, `-fl` o `-rot` (los usan cámara, temblor, flash y espiral). Una ducha con id `-sh` dejó la escena en negro 1 s.
- (18-dic, portero en la niebla) Un `x:-{dx}` con dx negativo genera `x:--80` y la escena entera no carga (se queda congelada): calcula el signo en Python (`x:{-dx}`).
- (18-dic) `F.fog` delante de todo (z 6, opacidad alta) deja a los personajes casi invisibles: niebla detrás (z 2, ~0,85) + velo suave delante (z 6, ≤0,35).
- (18-dic) Personajes secundarios a la altura de 930-1370 px quedan tapados por el subtítulo (1080 px): ponlos a los lados y arriba (top ~700).
- (18-dic, gol en propia) Un balón que «entra en la portería» con destino al centro acaba en la cara del portero: apunta a una escuadra libre (x≈160, top≈620) y calcula dx/dy en Python.
- (18-dic) Rótulos `big` de 2 líneas con palabras largas («HABRÍAS METIDO») a 110 px se salen por los lados: ≤ 14 letras por línea a 110 px; si no, baja a ~92 px.
- (18-dic, gol en propia) Un balón que vuela hacia la portería no puede cruzar la cara del personaje: calcula la trayectoria para que pase por un lado (x ≥ 250 px de su cabeza).
- (18-dic) Rótulo grande + cartel + personaje en el mismo plano: deja el cartel entre el rótulo y la cabeza (rótulo ≤150 px a top ~220, cartel ~560, personaje top ~700); si no, el cartel tapa la cara.
- (18-dic) `confetti()` del portero de la niebla: añade `opacity:1` en el destino del fromTo (si no, el lint da 30 errores y en render frío no se ve).
- (18-dic) No metas un marcador en miniatura (w 380) en una esquina: no se lee; marcador a 860 o nada.
- (18-dic, 149-0) Si copias un build.py de `archivo/<fecha>/<slug>/` a `trabajo/<slug>/`, quita un `".."` del `sys.path.insert` (son 2 niveles, no 3): si no, «No module named art».
- (18-dic) En `cortes` no uses la primera palabra de la escena («¿El castigo? El entrenador» → «El» casa con «¿El» y el corte cae en 0): elige una palabra única.
- (18-dic) Marcador que cuenta 0→149 con `counter(..., fmt=False)` durante el gancho funciona: el número sube mientras se dice la cifra.
- (18-dic, gambas) Portero que se tira «hacia el lado contrario» acaba encima del delantero si este está en ese lado: con delantero a la izquierda, chuta a la escuadra derecha y el portero solo se mueve ≤60 px.
- (18-dic) Contador con texto detrás («N GOLES») enseña «1 GOLES» mientras sube: pon el texto delante («GOLES: N»).
- (18-dic) Objetos del gancho (montón de gambas) visibles desde el primer segundo, no tras el corte; y a top ≤ 800 para que no queden bajo el subtítulo.
- (18-dic, roja a los 2 s) Dos ejecuciones montaron el mismo vídeo y la 2.ª pisó el MP4 bueno en `media` (se restauró). Antes de subir: `git pull` de main y comprueba que la entrada sigue en «idea»; si ya está «listo» o el MP4 existe en `media`, no subas nada.
- (18-dic, roja a los 2 s) Contador «N SEGUNDOS» en el gancho enseñaba «1 SEGUNDOS» y el dato tarde: pon la cifra final del gancho fija desde el frame 0 y anima otra cosa (cronómetro).
- (18-dic) Ondas/efectos con `fromTo` opacity 0→1 en yoyo rápido salen invisibles en muchas fotos: anima solo la escala y deja opacity 1.
- (18-dic) Rótulos de 2 líneas a ~90 px encima de la grada de `bg_pitch` (top ~400) no se leen: placa oscura detrás y quítala con el rótulo.
- (18-dic) `blink("#<sid>p3")` busca `.eyes` dentro de un id que no existe (avisa «target not found»): el id del personaje es el del `L(...)` (`#<sid>-p3`).
- (18-dic) `confetti()` con `opacity:1` en el «from» se pinta desde el primer fotograma de la escena: añade `immediateRender:false` al fromTo.
- (18-dic) El reloj de `F.scoreboard` a w 560 no se lee: marcador con reloj siempre a w 860.

## Datos (actualizado 18-dic-2026, 13:10)

### Ranking Instagram (@nolosabias240)
| # | reel | dur. | views | alcance | ver medio | retención | skip 3 s | likes/coment./guard./compart. |
|---|---|---|---|---|---|---|---|---|
| 1 | La miel que no caduca (17-dic, 15:42) | 63,8 s | 291 | 220 | 21,4 s | 34 % | 37,0 % | 5 / 0 / 0 / 0 |
| 2 | ¿Y si te quedas encerrado en el ascensor? (18-dic, 11:05) | 34,5 s | 160 | 132 | 14,1 s | **41 %** | 29,5 % | 2 / 0 / 0 / 0 (2 h) |
| 3 | ¿Y si nacieras noble en el Japón antiguo? (18-dic, 12:05) | 33,6 s | 143 | 48 | 14,4 s | **43 %** | **17,4 %** | 2 / 0 / 0 / 0 (1 h) |
| 4 | ¿Y si te pagan por estar 2 meses en cama? (18-dic, 13:05) | 33,6 s | 0 | 0 | – | – | – | recién publicado |

**Los «¿Y si...?» cortos funcionan mejor que la miel**: skip de 37 % → 29,5 % y 17,4 %; retención de 34 % → 41-43 %.
Japón: 143 views con solo 48 de alcance (≈3 views por persona) → la gente lo **vuelve a ver**: el bucle final funciona.
Ascensor: en 2 h ya tiene el 55 % de las views que la miel en 21 h. (A las 12:08 Windsor daba 2 views: era caché.)
Windsor: ahora **force_refresh sí trae datos frescos** (incluye el reel recién publicado); sin él, caché de ~1 h.

### YouTube (canal "En este pueblo")
Sin datos a 18-dic 13:10 (0 filas en 14 días; la analítica de YouTube tarda 24-72 h). Revisar la curva de retención en cuanto aparezca.

### Dónde se va la gente
- Miel: skip 37 %; el gancho tardaba ~5 s en llegar a lo sorprendente. Ver medio 21 s = justo al empezar la explicación.
- Ascensor (ver medio 14,1 s): a los 13-15 s dice «Pulsa la alarma. Grita. Nadie viene.» Es la parte de
  «contar lo que hace» después del tirón (11-13 s): tres frases de relleno seguidas sin dato nuevo.
- Japón (ver medio 14,4 s): a los 12-15 s dice «Pero falta lo mejor: sonríe. Tus dientes tenían que ser negros.»
  El «falta lo mejor» anuncia en vez de dar el dato (como el «¿Cómo es posible?» de la miel).
- Japón tiene la mitad de skip que el ascensor: su gancho pone al espectador dentro («¿Y si nacieras...?»)
  y a los 3 s ya hay algo raro («fuera cejas»). El ascensor gasta 2-4 s en «A Nicholas White le pasó de verdad».

## Reglas que salen de los datos
1. (17-18 dic, skip 37 % miel vs 17,4 % Japón) **El dato sorprendente en la primera frase, <2 s**, y algo raro
   o visual antes de los 3 s. «¿Y si tú...?» en 2.ª persona funciona; tras el gancho, nada de presentar al protagonista.
2. (18-dic, retención 41-43 % con 34 s vs 34 % con 64 s) **Duración 30-40 s**: los cortos retienen más. Mantener ~34 s.
3. (17-18 dic, abandono a los 14 s en los dos) **A los 12-16 s mete el segundo dato más fuerte**, no acción de relleno
   («pulsa, grita, nadie viene») ni anuncios («falta lo mejor», «¿cómo es posible?»). Di el dato directo: «Y además,
   dientes negros.» Cada 3-4 s una cifra o rareza nueva.
4. (18-dic, Japón 3 views/persona) **Final que enlaza con el inicio**: provoca que lo vuelvan a ver. Mantener siempre.
5. (17-18 dic, 0 comentarios en 3 reels, también con A/B) La pregunta A/B del caption no basta: prueba a hacer la
   pregunta **dentro del vídeo** (voz + rótulo en los 2 últimos segundos) y a fijar un comentario con ella.
6. Mantener: palabra clave en amarillo, plano nuevo cada 1,5-2 s, voz 1.2.

## Qué mirar en el próximo análisis
- Skip y ver medio de «dos meses en cama» (gancho «¿Y si te pagan...?», 2.ª persona) frente a Japón (17,4 %) y ascensor (29,5 %).
- ¿Siguen los reels de hoy por encima del 40 % de retención? Objetivo: >50 % y skip <25 %.
- Primeros comentarios o compartidos; si siguen a 0 con 5 reels, aplicar la regla 5 en los guiones de mañana.
- Primer dato de retención de YouTube y frase en el segundo de la caída más fuerte (cruzar con archivo/).
