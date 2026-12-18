# Aprendizajes (se reescribe tras cada publicación con los datos de Instagram y YouTube)

## Lo que ha pedido Victor tras revisar los primeros vídeos (17-dic-2026)
- El vídeo de la miel iba lento: más ritmo, frases más cortas, plano nuevo cada 1,5-2 s, voz más rápida.
- Algunos efectos de sonido estaban altos: efectos siempre bajos, por debajo de la voz.
- Duración: datos 30-45 s.

## Fútbol (@minuto90.datos)

Actualizado 18-dic-2026, 21:05. Cifras de las 18:36: a las 21:05 Windsor solo dio caché (2,5-5 h) con los 3 rangos probados.

### Ranking Instagram
| # | reel | dur. | views | alcance | ver medio | retención | skip 3 s | likes/coment./guard./compart. |
|---|---|---|---|---|---|---|---|---|
| 1 | Futbolista sin saber jugar (fut-22, 12:33) | 31,4 s | **1.801** | 1.288 | 17,9 s | **57 %** | 29 % | 45 / 0 / 2 / 2 (6 h) |
| 2 | Partido de una semana (fut-21, 11:33) | 34,7 s | 1.299 | 1.056 | **19,2 s** | 55 % | 24 % | 46 / 0 / 3 / 0 (7 h) |
| 3 | Perder 149-0 (fut-25, 16:33) | 32,1 s | 870 | 682 | 17,0 s | 53 % | 29 % | 19 / 0 / 0 / 0 (2 h) |
| 4 | Gol en propia para clasificar (fut-24, 16:10) | 33,4 s | 632 | 430 | 17,1 s | 51 % | 25 % | 13 / 0 / 0 / 0 (2,5 h) |
| 5 | Portero en la niebla (fut-23, 16:05) | 35,5 s | 352 | 231 | 15,8 s | 45 % | 27 % | 13 / 0 / 1 / 0 (2,5 h) |
| 6 | Fichado por gambas (fut-26, 17:33) | 35,1 s | 153 | 107 | 15,1 s | 43 % | 24 % | 3 / 0 / 0 / 0 (1 h) |
| 7 | Roja a los 2 segundos (fut-27, 18:33) | 32,9 s | 0 | – | – | – | – | recién publicado |

- **Los de la tarde no estaban muertos, iban lentos**: de 17:38 a 18:36 el 149-0 pasó de 233 a 870 (+637), gol en
  propia de 372 a 632 y la niebla de 211 a 352. El empujón llega entre la 1.ª y la 3.ª hora, no en la primera.
- **Gambas, publicado solo, va igual de lento** (153 a 1 h; 149-0 tenía 233 a 1 h): publicar separado no basta
  para pasar de 500 en la primera hora. La diferencia la marca el tema/gancho y la duración, no solo el hueco.
- **La duración manda en la retención**: 31-32 s → 53-57 %; 33-34 s → 51-55 %; 35+ s → 43-45 % (niebla, gambas).
  Los dos de 35 s son los dos últimos en retención. El tiempo visto se queda en 15-19 s casi siempre: cuanto más
  corto el vídeo, más porcentaje.
- Skip rate estable en 24-29 % en todos: el gancho «¿Y si...?» + cifra funciona por igual; el 12 % del 149-0 a la
  1.ª hora era de pocos espectadores (bucle) y se ha normalizado a 29 %.
- **0 comentarios en los 7** con cualquier llamada (A/B, «Sí o no 👇», «¿Genio o caradura?»). Guardados/compartidos
  casi nulos salvo en fut-21/22 (los que más alcance tienen).
- Personaje imposible / caradura (fut-22) sigue siendo el n.º 1 en views y retención.

### Reglas (18-dic)
- **Duración 30-33 s, nunca 35**: por encima de 34 s la retención cae a ~44 % (2 de 2 casos).
- Gancho = cifra absurda o personaje imposible en <2 s y visible en pantalla. Evitar arrancar con contexto
  («Navidad de 1937...»: el más flojo de los publicados con >2 h).
- Un reel por hora, nunca dos en <45 min. Juzgar un reel a las 3 h, no a la 1 h (crece 2-4x entre 1 h y 3 h).
- Comentarios: dejar de usar «Sí o no 👇». Probar una pregunta con postura y respuesta de una palabra
  («Para mí, roja clarísima. ¿Y tú?») o «Etiqueta al amigo que...». Medir comentarios en los próximos 3.
- Temas que más tiran: personajes caraduras/imposibles y marcadores absurdos (149-0, 1.797-1.830). Más de eso.
- Windsor: cifras frescas con `date_from`/`date_to` = solo hoy (18:36 sin caché). `create_video_post` respondió
  esta vez en <60 s con media id; si da timeout, mira `get_action_history` antes de repetir.
- (21:05) Windsor de noche: `date_from=date_to=hoy` → caché 2,5 h; `17-18 dic` → 5 h; `force_refresh` → «no incluido
  en el plan». Sin cifras nuevas no se puede juzgar fut-26/27/28: el análisis de mañana a las 11:30 los medirá.
- (21:05) fut-28 dura 35,3 s, por encima de la regla de 30-33 s: comprobar mañana si repite la retención ~44 %.
- Ejecución de 19:30 no publicó y la de 20:30 se cortó; fut-28 salió a las 21:01. Fut-19 (chutar en la luna) y
  fut-20 (cuello roto) se quedan «listo» en la cola de hoy sin publicar: pasarlos a primera hora de mañana.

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
- (19-dic, perro y la Copa) Un perro (F.dog, más bajo que ancho) a top ≥740 queda cruzado por el subtítulo de 1080 px por el cuerpo, no por las patas: perros a top ≤700 (w 420-520).
- (19-dic) `A.sign` con más de ~14 letras a w 960 se corta por la derecha: para frases largas usa `big` a 92 px con placa.
- (19-dic, guerra del fútbol) Balón entre dos jugadores a top 1100 queda encima del subtítulo: balón a top ≈930 (por encima de 1080).
- (19-dic, portero 131 goles) Un texto que cambia con `setv` a otra frase más larga («MÁS QUE MUCHOS» a 112 px) se sale por los lados: baja también el `fontSize` en el mismo instante (`tl.set(...,{fontSize:92})`).
- (19-dic) Jugador secundario a x 860 con w 300 queda cortado por la derecha: x + w ≤ 1060.
- (19-dic) Con 90 palabras a 1.2 salen 26 s: para 30-31 s hacen falta ~110 palabras.
- (19-dic) No voltees un personaje con `transform:scaleX(-1)`: el dorsal sale al revés («01»). Cambia los brazos en vez de voltearlo.
- (19-dic) Si el corte de plano cae en la última palabra («prórroga»), el marcador del 2.º plano dura <1 s: corta en la cifra («tres») y deja el rótulo final para un 2.º momento (`cortes` con "b").
- (19-dic) Varias ejecuciones tocan `motor/futbol.py` y `cola/hashtags-*.json` a la vez: no hagas `git stash` + `pull`; haz commit y `git pull --rebase`, y antes de push busca `^<<<<<<<` en lo cambiado (se coló un conflicto y hubo que arreglarlo).
- (19-dic, Egipto) En escenas con rótulo `-t` fuera del grupo `-B` (z 20), ocúltalo en el corte (`tl.set("#{sid}-t",{opacity:0},t)`): si no, tapa el rótulo del 2.º plano («HOMBRES Y MUJERES» encima de «KOHL»).

## Datos (actualizado 18-dic-2026, 21:10; Windsor date_from=date_to=hoy, sin caché)

### Ranking Instagram (@nolosabias240)
| # | reel | dur. | views | alcance | ver medio | retención | skip 3 s | likes/coment./guard./compart. |
|---|---|---|---|---|---|---|---|---|
| 1 | ¿Qué pasa si nace un bebé en pleno vuelo? (16:04) | 34,1 s | **1.403** | **923** | **20,3 s** | **59 %** | 29,3 % | **45** / 0 / 0 / 0 (5 h) |
| 2 | ¿Y si nacieras noble en el Japón antiguo? (12:05) | 33,6 s | 815 | 643 | 19,0 s | 56 % | 34,3 % | 23 / 0 / 1 / 1 (9 h) |
| 3 | ¿Y si te aguantas un estornudo? (17:06) | 32,9 s | 460 | 361 | 15,0 s | 46 % | 34,9 % | 11 / 0 / 0 / **2** (4 h) |
| 4 | La miel que no caduca (17-dic, 15:42) | 63,8 s | 320 | 241 | 21,4 s | 34 % | 37,1 % | 5 / 0 / 0 / 0 (29 h, caché) |
| 5 | ¿Y si tu paga empezara en 1 céntimo...? (18:05) | 42,1 s | 193 | 152 | 18,6 s | 44 % | 30,5 % | 3 / 0 / 0 / 0 (3 h) |
| 6 | ¿Y si te quedas encerrado en el ascensor? (11:05) | 34,5 s | 188 | 157 | 13,9 s | 40 % | 30,1 % | 2 / 0 / 0 / 0 (10 h) |
| 7 | ¿Y si te pasas 2 meses en cama? (13:05) | 33,6 s | 185 | 151 | 16,1 s | 48 % | 34,2 % | 3 / 0 / 0 / 0 (8 h) |
| 8 | ¿Y si doblaras un folio 42 veces? (21:05) | 33,8 s | 0 | – | – | – | – | recién publicado |

**Bebé sigue creciendo** (895 → 1.403 de 2 h a 5 h, likes 20 → 45): el mito desmentido es el formato ganador.
Su skip subió de 22,5 % a 29 % al salir de los seguidores, pero sigue siendo el mejor. Japón también crece (+170).
**El céntimo (42 s) se estanca**: 193 views a 3 h y 44 % de retención, peor que los de 33-34 s (46-59 %).
Confirma la regla 3: pasarse de 40 s castiga. Estornudo creció x2,3 en 3 h, pero el ver medio se queda en 15 s.
0 comentarios en los 8, también con la pregunta dentro del vídeo (céntimo): la A/B no genera comentarios.
Las ejecuciones de las 19 y 20 h se cortaron; el folio salió a las 21:05 y los de 19 h y 20 h siguen «listo».

### YouTube (canal "En este pueblo")
Sin datos a 18-dic 21:10 (0 filas en 14 días, caché 4 h; la analítica de YouTube tarda 24-72 h).

### Dónde se va la gente
- Miel (21,4 s): justo al empezar la explicación; gancho de ~5 s hasta lo sorprendente.
- Ascensor (13,9 s): a los 13-15 s «Pulsa la alarma. Grita. Nadie viene.»: acción de relleno sin dato nuevo.
- Dos meses en cama (16,1 s): a los 14-17 s «Comes tumbado. Te duchas tumbado... ¿Y tu cuerpo?»: misma idea 3 veces.
- Japón (19,0 s): a los 17-22 s «La receta: limaduras de hierro en remojo con vinagre...»: el proceso aburre.
- Bebé (20,3 s): a los 18-22 s «Otros, como España, miran a los padres...»: normas país a país; adelantar el dato raro.
- Estornudo (15,0 s): a los 13-16 s «Se le hinchó el cuello. Casi no podía tragar, ni hablar.»: síntoma de relleno
  justo antes del dato fuerte (agujero en la garganta, 16 s). El agujero debía ir antes de los 10 s.
- Céntimo (18,6 s): a los 18-21 s «Día veinte: más de cinco mil euros»: lista día a día (1, 2, 3, 10, 15, 20...)
  con la misma estructura; a la 5.ª cifra la gente ya ha entendido el truco y se va. Saltar de 10 a 30.

## Reglas que salen de los datos
1. (18-dic, bebé 1.403 views y 59 % vs «¿Y si tú...?» 185-460) **Gancho = mito que todos creen + «falso»** en <2 s.
   Mejor que «¿Y si tú...?». Probar en los temas de mañana.
2. (17-18 dic, skip 37 % miel) El dato sorprendente en la primera frase, <2 s, y algo visual antes de los 3 s.
3. (18-dic, céntimo 42 s → 44 % y 193 views; 33-34 s → 46-59 %) **Duración 30-36 s; nunca más de 40 s.**
4. (18-dic, las 7 caídas a los 13-22 s) **Entre los 10 y 22 s, una rareza nueva cada 3 s**. Prohibido: relleno
   («pulsa, grita», «casi no podía tragar»), repetir una idea en 3 frases, listas con la misma estructura
   (día 1, día 10, día 15...), procesos/recetas y explicar reglas caso por caso. Consecuencia rara primero.
5. (18-dic, bebé 1.403 y Japón 815 vs ascensor/cama ~185) Temas de **mito desmentido** y **vida en otra época**
   rinden 4-7 veces más que las anécdotas de una persona. Priorizarlos.
6. (18-dic, bebé salió 3 h tras el anterior) Dejar ≥ 1 h entre reels; nunca dos en < 45 min. Juzgar a las 3-5 h.
7. (18-dic, estornudo 2 compartidos) «Algo que haces cada día puede ser peligroso» se comparte, pero el dato
   fuerte tiene que llegar antes de los 10 s.
8. (17-18 dic, 0 comentarios en 8 reels, con A/B en caption y dentro del vídeo) La A/B no funciona. Probar una
   postura de una palabra («Yo lo haría. ¿Y tú?») o «Etiqueta a quien...». Medir en los 3 próximos.
9. Mantener: final que enlaza con el inicio, palabra clave en amarillo, plano nuevo cada 1,5-2 s, voz 1.2.

## Qué mirar en el próximo análisis
- Folio 42 dobleces (lista de dobleces como el céntimo, 33,8 s): ¿cae también a los ~18 s?
- Los «listo» de 19 h y 20 h de hoy no salieron: publicarlos mañana a primera hora, antes de la cola del 19-dic.
- Bebé y Japón a las 24 h: ¿siguen creciendo? Si bebé pasa de 2.000, hacer serie de mitos desmentidos.
- Primer dato de retención de YouTube y frase en el segundo de la caída más fuerte (cruzar con archivo/).
