# Aprendizajes (se reescribe tras cada publicación con los datos de Instagram y YouTube)

## Lo que ha pedido Victor tras revisar los primeros vídeos (17-dic-2026)
- El vídeo de la miel iba lento: más ritmo, frases más cortas, plano nuevo cada 1,5-2 s, voz más rápida.
- Algunos efectos de sonido estaban altos: efectos siempre bajos, por debajo de la voz.
- Duración: datos 30-45 s.

## Fútbol (@minuto90.datos)

Actualizado 18-dic-2026, 17:38 (Windsor con date_from/date_to, sin caché: cifras de las 17:38).

### Ranking Instagram
| # | reel | dur. | views | alcance | ver medio | retención | skip 3 s | likes/coment./guard./compart. |
|---|---|---|---|---|---|---|---|---|
| 1 | Futbolista sin saber jugar (fut-22, 12:33) | 31,4 s | **1.784** | 1.282 | 17,9 s | 57 % | 29 % | 45 / 0 / 2 / 2 (5 h) |
| 2 | Partido de una semana (fut-21, 11:33) | 34,7 s | 1.296 | 1.054 | 19,2 s | 55 % | 24 % | 46 / 0 / 3 / 0 (6 h) |
| 3 | Gol en propia para clasificar (fut-24, 16:10) | 33,4 s | 372 | 290 | 16,8 s | 50 % | 17 % | 8 / 0 / 0 / 0 (1,5 h) |
| 4 | Perder 149-0 (fut-25, 16:33) | 32,1 s | 233 | 69 | **19,1 s** | **60 %** | **12 %** | 5 / 0 / 0 / 0 (1 h) |
| 5 | Portero en la niebla (fut-23, 16:05) | 35,5 s | 211 | 138 | 14,3 s | 40 % | 25 % | 7 / 0 / 0 / 0 (1,5 h) |
| 6 | Fichado por gambas (fut-26, 17:33) | 35,1 s | 0 | – | – | – | – | recién publicado |

- **fut-21/22 ya están parados** (+6 y +19 views en 1 h): confirmado que el alcance llega en las 2-3 primeras horas.
- **Los tres de la tarde (fut-23/24/25) van muy por detrás** (211-372 views a 1-1,5 h; fut-21/22 pasaron de 1.000).
  Causa probable: salieron 3 reels en 28 min (16:05, 16:10, 16:33) y se repartieron el empujón. Instagram no
  enseña a la vez tres reels nuevos de una cuenta pequeña a la misma gente. Mirar a las 18:30 si alguno despega.
- **149-0 tiene el mejor gancho y la mejor retención** (skip 12 %, 60 %): cifra absurda + marcador que sube en
  el gancho. Pero alcance 69 para 233 views: lo están viendo pocas personas varias veces (bucle), aún no se reparte.
- **El portero en la niebla es el más flojo en retención (40 %)**: es el más largo (35,5 s) y la historia tarda en
  llegar al giro. Más de 35 s sin cifra fuerte al principio → la gente se va antes de la mitad.
- 0 comentarios en los 5: ni A/B, ni «¿Genio o caradura?», ni «Sí o no 👇». Hay que cambiar la llamada.
- Guardados/compartidos casi nulos fuera de fut-21/22.

### Reglas (18-dic)
- Duración 31-34 s. Por encima de 35 s la retención baja (niebla 35,5 s → 40 %).
- Gancho = **cifra absurda dicha en <2 s y visible en pantalla** (149-0: skip 12 %; 168 h: 24 %). Personaje imposible
  también vale (29 %) y se comparte más. Evitar arrancar con contexto («Navidad de 1937...»).
- **Un reel por hora, nunca dos en menos de 45 min**: los tres seguidos de las 16:05-16:33 se pisaron.
  Desde las 17:33 se va al día (fut-26); quedan 4 «listo» (17-20 h) y solo 3 huecos (18:30, 19:30, 20:30): el de las 20 h pasará a mañana si no hay hueco.
- Probar en el caption una pregunta con postura («Para mí, un genio. ¿Y tú?») o «Etiqueta a quien...» para sacar comentarios.
- Windsor: para cifras frescas usa `date_from`/`date_to` con solo el día de hoy (a las 17:38 el rango 17-18 dic venía
  con caché de 82 min y sin fut-25; solo hoy vino sin caché). `create_video_post` dio timeout a 60 s pero publicó:
  mira `get_action_history` y saca el `media_id` con `get_data`.
- Próximo análisis (18:30): primera hora de fut-26 (gambas, publicado solo) frente a fut-25; si fut-26 pasa de 500
  en 1 h, confirmado que publicar separado es la clave.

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
- (18-dic, uñas) Si giras `A.bg_spiral` (rotation), ponle `scale:1.7` en el from y el to: si no, salen esquinas negras.
- (18-dic, uñas) Un objeto en la mano `"up"` de `A.character` queda pegado a la cara: usa la mano `"point"` (372,318) y, si sobresale del SVG, `style="overflow:visible"`.

## Datos (actualizado 18-dic-2026, 17:10; cifras de las ~16:08 por caché de Windsor)

### Ranking Instagram (@nolosabias240)
| # | reel | dur. | views | alcance | ver medio | retención | skip 3 s | likes/coment./guard./compart. |
|---|---|---|---|---|---|---|---|---|
| 1 | ¿Y si nacieras noble en el Japón antiguo? (18-dic, 12:05) | 33,6 s | **527** | **398** | **19,7 s** | **59 %** | 34,1 % | 8 / 0 / 0 / **1** (4 h) |
| 2 | La miel que no caduca (17-dic, 15:42) | 63,8 s | 319 | 239 | 21,5 s | 34 % | 37,2 % | 5 / 0 / 0 / 0 (24 h) |
| 3 | ¿Y si te quedas encerrado en el ascensor? (18-dic, 11:05) | 34,5 s | 183 | 152 | 14,3 s | 41 % | 30,5 % | 2 / 0 / 0 / 0 (5 h) |
| 4 | ¿Y si te pasas 2 meses en cama? (18-dic, 13:05) | 33,6 s | 170 | 138 | 16,3 s | 48 % | 33,1 % | 3 / 0 / 0 / 0 (3 h) |
| 5 | ¿Qué pasa si nace un bebé en pleno vuelo? (18-dic, 16:04) | 34,1 s | 0 | – | – | – | – | sin datos aún (caché 1 h) |
| 6 | ¿Y si te aguantas un estornudo? (18-dic, 17:06) | 32,9 s | – | – | – | – | – | recién publicado (iba a las 15:00) |

**Japón es el mejor reel de la cuenta**: en 4 h supera a la miel en 24 h, y retiene el 59 % (la gente ve 20 de 34 s).
Es el único con un compartido. Lo que tiene distinto: tema de «cómo era vivir en otra época», muy visual (cara sin
cejas, dientes negros) y un dato raro nuevo cada 3 s.
El skip de Japón ha subido de 17 % (con 48 personas) a 34 % (con 398): con poco alcance el skip no es fiable;
juzga el gancho a partir de ~150 de alcance. Con alcance real, todos los «¿Y si...?» están en 30-34 % (miel 37 %).
Windsor: `force_refresh` ya NO funciona (plan sin refresco: devuelve caché de ~4 h). Pedir con `date_from`/`date_to`
explícitos (17-dic → hoy) sí trae datos frescos (`cache_age` vacío) e incluye el reel recién publicado.

### YouTube (canal "En este pueblo")
Sin datos a 18-dic 16:10 (0 filas en 14 días; la analítica de YouTube tarda 24-72 h). Revisar la curva en cuanto aparezca.

### Dónde se va la gente
- Miel (ver medio 21,5 s): justo al empezar la explicación; gancho de ~5 s hasta lo sorprendente.
- Ascensor (14,3 s): a los 13-15 s «Pulsa la alarma. Grita. Nadie viene.»: acción de relleno sin dato nuevo.
- Dos meses en cama (16,3 s): a los 14-17 s «Comes tumbado. Te duchas tumbado. Ni un segundo de pie. ¿Y tu cuerpo?»:
  tres frases que repiten la misma idea y luego una pregunta que anuncia en vez de dar el dato.
- Japón (19,7 s): a los 17-22 s «La receta: limaduras de hierro en remojo con vinagre...»: el «cómo se hacía» (proceso)
  aburre más que el «qué» (rareza). Aun así es el que más aguanta.

## Reglas que salen de los datos
1. (17-18 dic, skip 37 % miel vs 30-34 % «¿Y si...?») **El dato sorprendente en la primera frase, <2 s**, y algo raro
   o visual antes de los 3 s. «¿Y si tú...?» en 2.ª persona; tras el gancho, nada de presentar al protagonista.
2. (18-dic, retención 41-59 % con 34 s vs 34 % con 64 s) **Duración 30-40 s**. Mantener ~34 s.
3. (18-dic, las 4 caídas a los 14-22 s) **Entre los 12 y 22 s, una rareza nueva cada 3 s**. Prohibido: acciones de
   relleno («pulsa, grita»), repetir la misma idea en 3 frases («comes tumbado, te duchas tumbado...»), anuncios
   («¿y tu cuerpo?», «falta lo mejor») y recetas/procesos paso a paso. Di el resultado raro, no cómo se llega.
4. (18-dic, Japón 527 views y 59 %) **Temas de «vida en otra época/cultura» con algo que se ve** (cejas, dientes)
   rinden el triple que las anécdotas de una persona (ascensor 183). Para los temas de mañana, priorízalos.
5. (18-dic, Japón 1,3 views/persona) **Final que enlaza con el inicio**: mantener siempre.
6. (17-18 dic, 0 comentarios en 4 reels con A/B en el caption) Haz la pregunta **dentro del vídeo** (voz + rótulo
   en los 2 últimos segundos) en los guiones de mañana.
7. Mantener: palabra clave en amarillo, plano nuevo cada 1,5-2 s, voz 1.2.

## Qué mirar en el próximo análisis
- 17:10: Windsor solo daba caché (1 h con date_from/date_to, 5 h con 14 días): ninguna cifra nueva desde las 16:08.
  Quedan 5 «listo» atrasados (16-20 h) con una publicación por hora: el de las 20 h no saldrá hoy si no se recupera alguno.
- Bebé en pleno vuelo (gancho «¿Qué pasa si...?», no 2.ª persona) frente a los «¿Y si tú...?».
- ¿Algún otro reel pasa de 300 views en 4 h como Japón? Si los de hoy se quedan en ~180, el tema pesa más que el gancho.
- Primer comentario o guardado.
- Primer dato de retención de YouTube y frase en el segundo de la caída más fuerte (cruzar con archivo/).
