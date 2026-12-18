# Aprendizajes (se reescribe tras cada publicación con los datos de Instagram y YouTube)

## Lo que ha pedido Victor tras revisar los primeros vídeos (17-dic-2026)
- El vídeo de la miel iba lento: más ritmo, frases más cortas, plano nuevo cada 1,5-2 s, voz más rápida.
- Algunos efectos de sonido estaban altos: efectos siempre bajos, por debajo de la voz.
- Duración: datos 30-45 s.

## Fútbol (@minuto90.datos)

Actualizado 18-dic-2026, 16:10.

### Ranking Instagram
| # | reel | dur. | views | alcance | ver medio | retención | skip 3 s | likes/coment./guard./compart. |
|---|---|---|---|---|---|---|---|---|
| 1 | Futbolista sin saber jugar (fut-22, 12:33) | 31,4 s | **1.763** | 1.269 | 17,9 s | **57 %** | 29,1 % | 45 / 0 / 2 / 2 (3,5 h) |
| 2 | Partido de una semana (fut-21, 11:33) | 34,7 s | 1.290 | 1.053 | **19,3 s** | 55 % | **24,0 %** | 46 / 0 / 3 / 0 (4,5 h) |
| 3 | Portero en la niebla (fut-23, 16:05) | 35,5 s | 0 | 0 | – | – | – | recién publicado (iba a las 13:00) |

**La cuenta de fútbol arranca mucho mejor que la de datos**: 1.290-1.763 views en 3-4 h (el mejor de @nolosabias240
tiene 291). El «arranque lento» de las 12:37 era caché de Windsor, no la cuenta.
- Retención 55-57 %: la gente ve más de media historia (en datos, 34-43 %). El formato historia de fútbol + 30-35 s funciona.
- Skip 24-29 %: gancho bueno. El de cifra rara («168 horas seguidas», 24 %) retiene algo mejor en los 3 primeros
  segundos que el de personaje («sin saber jugar», 29 %), pero el de personaje se reparte más (1.763 views).
- Likes ~4 % del alcance (45-46), 0 comentarios: la pregunta A/B del final no está provocando respuestas.
  Probar una pregunta más polémica o con nombre propio («¿Lo ficharías tú?»).
- Compartidos: solo fut-22 (2). Historias de «pillo/engaño» se comparten más que récords.

### Reglas (18-dic)
- Mantener 30-36 s y un plano nuevo cada ~3 s (los dos que funcionan lo cumplen).
- Gancho = cifra absurda o personaje imposible dicho en <2 s; los dos tipos funcionan (skip <30 %).
- Publicar a su hora: fut-23 salió a las 16:05 en vez de las 13:00 porque se cortaron ejecuciones; hoy hay 6 «listo» atrasados.
- Windsor: para cifras frescas usa `date_from`/`date_to` (sin `force_refresh`); `force_refresh` + `last_14dT` dio caché de 4,5 h con ceros.
- Próximo análisis: comparar fut-23 (niebla, gancho visual) con fut-21/22 y mirar si sube algún comentario.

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

## Datos (actualizado 18-dic-2026, 16:08)

### Ranking Instagram (@nolosabias240)
| # | reel | dur. | views | alcance | ver medio | retención | skip 3 s | likes/coment./guard./compart. |
|---|---|---|---|---|---|---|---|---|
| 1 | ¿Y si nacieras noble en el Japón antiguo? (18-dic, 12:05) | 33,6 s | **527** | 398 | 19,7 s | **59 %** | 34,1 % | 8 / 0 / 0 / **1** (4 h) |
| 2 | La miel que no caduca (17-dic, 15:42) | 63,8 s | 319 | 239 | 21,5 s | 34 % | 37,2 % | 5 / 0 / 0 / 0 (25 h) |
| 3 | ¿Y si te quedas encerrado en el ascensor? (18-dic, 11:05) | 34,5 s | 183 | 152 | 14,3 s | 41 % | **30,5 %** | 2 / 0 / 0 / 0 (5 h) |
| 4 | ¿Y si te pasas dos meses sin salir de la cama? (18-dic, 13:05) | 33,6 s | 170 | 138 | 16,3 s | 48 % | 33,1 % | 3 / 0 / 0 / 0 (3 h) |
| 5 | ¿Qué pasa si nace un bebé en pleno vuelo? (18-dic, 16:04) | 34,1 s | 0 | 0 | – | – | – | recién publicado (con 2 h de retraso) |

- **Japón es el mejor con diferencia**: en 4 h tiene 1,7× las views de la miel en 25 h, 59 % de retención y el 1.er compartido.
  Lo que tiene distinto: tema histórico-exótico y visual (caras sin cejas, dientes negros), cada 3 s una rareza nueva
  y una «receta» concreta (hierro + vinagre). Más temas así: costumbres raras de otras épocas/países.
- Ojo: el skip de Japón a las 13:10 (17,4 %) era con 48 personas; con 398 ha subido a 34 %. **Las cifras de la 1.ª hora
  engañan**: compara reels a partir de ~3 h y 100+ personas.
- Los 4 cortos (33-35 s) retienen 41-59 % frente al 34 % de la miel (64 s). Confirmado: 30-40 s.
- El skip está atascado en 30-37 % en todos: ningún gancho baja de ahí con público amplio. Es lo siguiente a atacar.
- Cama (48 %) mejora al ascensor (41 %): «¿Y si te pasas...?» en 2.ª persona retiene mejor que contar la historia de otro.

### YouTube (canal "En este pueblo")
Sin datos a 18-dic 16:08 (0 filas en 14 días; caché de Windsor de ~5 h). La analítica de YouTube tarda 24-72 h.

### Dónde se va la gente
- Miel: ver medio 21 s = justo al empezar la explicación (gancho de ~5 s).
- Ascensor (14 s): «Pulsa la alarma. Grita. Nadie viene.» Tres frases de relleno sin dato nuevo.
- Cama (16 s): «Ni un segundo de pie. **¿Y tu cuerpo?**» La pregunta-anuncio vuelve a coincidir con la fuga; el dato
  fuerte (25 % del gemelo) llega a los 19 s, tarde.
- Japón (20 s): justo después de la receta, en «Ese líquido negro te lo pintabas en los dientes»: repite lo ya dicho.
- Patrón en los 4: **la gente se va en la frase que anuncia o repite en vez de dar un dato nuevo**.

## Reglas que salen de los datos
1. (17-18 dic, skip 30-37 % en todos) **Dato sorprendente en la 1.ª frase (<2 s)** y algo raro en pantalla antes de 3 s.
   Para bajar del 30 %: prueba a empezar con la imagen más rara del vídeo (p. ej. la cara sin cejas) desde el frame 0.
2. (18-dic, 41-59 % con 34 s vs 34 % con 64 s) **Duración 30-40 s**. Mantener ~34 s.
3. (18-dic, fugas a 14, 16 y 20 s) **Nada de preguntas-anuncio** («¿Y tu cuerpo?», «falta lo mejor», «¿cómo es
   posible?») ni repetir lo dicho: el 2.º dato fuerte directo entre los 12 y 16 s. Cada 3 s algo nuevo.
4. (18-dic, Japón 527 views y 1 compartido) **Priorizar temas de costumbres raras de otras épocas o países**, muy
   visuales, con una «receta» o regla concreta. Siguen los «¿Y si tú...?» en 2.ª persona (cama 48 % > ascensor 41 %).
5. (18-dic, Japón 1,3 views/persona) Final que enlaza con el inicio para que lo vuelvan a ver. Mantener siempre.
6. (17-18 dic, 0 comentarios en 5 reels) La pregunta A/B del caption no basta: pregunta **dentro del vídeo** (voz +
   rótulo en los 2 últimos segundos) en los guiones de mañana.
7. Mantener: palabra clave en amarillo, plano nuevo cada 1,5-2 s, voz 1.2.

## Qué mirar en el próximo análisis
- Bebé en pleno vuelo: gancho «Dicen que vuela gratis» (mito a desmontar) frente a los «¿Y si...?».
- ¿Japón sigue creciendo (lo está empujando el algoritmo) o se frena? Compartidos y guardados.
- Skip <30 % en algún reel con 100+ personas: qué gancho lo consigue.
- Windsor: usar date_from/date_to (17-dic → hoy); force_refresh ya no está en el plan y last_14dT daba caché de 4 h.
- Primer dato de retención de YouTube (cruzar la caída con archivo/).
