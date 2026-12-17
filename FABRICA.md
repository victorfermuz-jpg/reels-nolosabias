# Fábrica de reels de Victor

Escribe todo en español de España. Repositorio: `victorfermuz-jpg/reels-nolosabias` (público).
Rama `main`: código, cola, archivo y aprendizajes. Rama `media`: solo los MP4.

## Tres formatos, 30 vídeos al día

| formato | red | motor | duración | publicación |
|---|---|---|---|---|
| `datos` (datos curiosos) | Instagram @nolosabias240 | `motor/` (HyperFrames, dibujos SVG) | **30-45 s** | automática, 11:00-20:00, uno por hora |
| `futbol` (curiosidades de fútbol) | Instagram **@minuto90.datos** (cuenta Windsor `17841478007310943`) | `motor/` + `motor/futbol.py` (dibujos de fútbol) | **30-40 s** | automática, 11:30-20:30, uno por hora |
| `pueblo` ("En este pueblo...", 3D de bloques) | YouTube, canal "En este pueblo" | `motor-pueblo/` (Three.js) | **55-70 s** | **manual**: Victor los sube desde el panel (Windsor gratis solo deja 1 subida/día a YouTube) |

Reglas de Victor para TODOS los vídeos (17-dic-2026):
- **Ritmo rápido**: frases cortas, sin pausas largas, plano nuevo cada 1,5-2 s. Voz de Álvaro más rápida
  (datos y fútbol: `VELOCIDAD=1.2`; pueblo: narrador +20 %, ya está en `motor-pueblo/voz.py`).
- **Efectos de sonido suaves**: nunca por encima de la voz. Datos: volumen de efectos ≤ 0,3 y música 0,12.
  Pueblo: la mezcla de `motor-pueblo/fabricar.sh` ya los deja bajos; no los subas.
- Descripción de cada vídeo = 1-2 frases de qué va + **exactamente 5 hashtags virales** del día (ver abajo).
- Antes de escribir un guion, lee `aprendizajes.md` y aplica lo que diga.
- **Nunca mezcles cuentas**: los vídeos `futbol` van SOLO a @minuto90.datos (`17841478007310943`) y los `datos` SOLO a
  @nolosabias240 (`17841479918302235`). Cada entrada de la cola de fútbol lleva su `cuenta`; publica en esa.

```
motor/               datos y fútbol: fabricar.sh, voz.py, tiempos.py, art.py, musica_sfx.py
motor/futbol.py      fútbol: balón, portería, árbitro, portero, futbolistas, marcador, césped, estadio, Luna, niebla...
ejemplo/miel/        datos: vídeo de referencia (guion.json + build.py)
guia-de-estilo.md    datos: estilo visual
motor-pueblo/        pueblo: fabricar.sh, world.js (pueblo y personajes), voz.py, musica.py, render.mjs
motor-pueblo/ejemplo-casas/   pueblo: vídeo de referencia (guion.json + main.js)
motor-pueblo/formato-y-10-ideas.md   pueblo: estructura del formato
motor-pueblo/protagonista-3d.jpg     pueblo: PROTAGONISTA FIJO (ver abajo)
cola/AAAA-MM-DD.json los 20 vídeos de cada día
cola/hashtags-AAAA-MM-DD.json  hashtags del día por formato
cola/historial*.txt  temas ya hechos (no repetir): historial.txt (datos), historial-futbol.txt, historial-pueblo.txt
archivo/AAAA-MM-DD/<slug>/     guion y tiempos de cada vídeo hecho (para el análisis)
aprendizajes.md      lo que funciona y lo que no, según los datos (se actualiza tras cada publicación)
```

## Cola del día: `cola/AAAA-MM-DD.json` (fecha de Madrid)

```json
[{"n":1,"formato":"datos","red":"instagram","hora":11,"slug":"...","titulo":"...","idea":"...","fuente":"url",
  "estado":"idea",   // idea → listo → publicado  (o: fallo). En pueblo: listo = esperando a que Victor lo suba
  "video_url":"","caption":"","titulo_yt":"","media_id":"","youtube_id":"","nota":""}]
```
Si Victor ha dejado los temas (como el 18-dic, también los 10 de fútbol), **úsalos tal cual**. Si no hay cola para hoy, la primera
ejecución de la noche (de cualquier formato) crea las 30 entradas (10 datos 11-20 h, 10 futbol 11-20 h con
`"cuenta":"17841478007310943"`, 10 pueblo 11-20 h), sin repetir nada de los historiales, y hace push enseguida.
Si la cola ya existe pero no tiene entradas de tu formato, añádelas tú (fútbol: curiosidades reales con fuente,
formato "¿Y si...?": récords, anécdotas, partidos absurdos, física del balón).

## Panel de Victor (siempre que cambies la cola)

Artifact **Fábrica de reels** (slug `48b169cc-d9e5-4cce-bf9c-0b1959a54c96`). Tras cada push de la cola, cópiala
con `db_write` de claude-artifacts: op `set`, path `cola/<fecha>`, data `{"videos": [la lista entera]}` (si existe,
`db_get` antes y pasa su `version` como `ifVersion`). Para los vídeos de YouTube el panel muestra `video_url`,
`titulo_yt` y `caption` para que Victor los copie. Si no tienes la herramienta, sigue sin ella.

## Hashtags del día

La primera ejecución de cada formato del día (si no existe `cola/hashtags-<fecha>.json` o le falta tu formato):
busca en la web (2-3 búsquedas) qué hashtags se usan más este mes en vídeos de ese tipo en español
(datos: Reels de curiosidades / "sabías que"; pueblo: Shorts de historias animadas tipo Roblox) y guarda 5 por formato:
(futbol: Reels de curiosidades de fútbol en español) `{"datos":[5],"futbol":[5],"pueblo":[5],"fuentes":[urls]}`. Cada día se vuelven a buscar.

## Tarea A1 · Fabricar datos (cada hora de 01:00 a 10:00)

1. Clona el repo, lee este archivo, `guia-de-estilo.md` y `aprendizajes.md`. Cola y hashtags como arriba.
2. Coge la primera entrada `formato:"datos"` con `estado:"idea"`. Si no hay, termina.
3. `trabajo/<slug>/guion.json` (formato `ejemplo/miel/guion.json`): 30-45 s = unas 100-140 palabras a velocidad 1.2.
   Si la idea empieza con "¿Y si...?", úsala como gancho literal. Usa solo datos de `idea`/`fuente` (compruébalos
   si dudas). Números con letras. 7-12 escenas; `clave` = palabras en amarillo. Final que enlace con el inicio.
4. `trabajo/<slug>/build.py` copiando la estructura de `ejemplo/miel/build.py`, escenas nuevas para este guion,
   reutilizando `motor/art.py` (cambia el `sys.path.insert` para que apunte a `motor/`). Respeta la guía
   (subtítulos a 1080 px, nada por debajo de 1248 px, personajes grandes). Efectos (`sfx`) con volumen ≤ 0,3.
5. `VELOCIDAD=1.2 motor/fabricar.sh trabajo/<slug>` (~4 min). Si `final.mp4` dura <30 o >45 s, ajusta y repite.
   Si sale `AVISO_VOZ`, apúntalo en `nota`.
6. **Revisión** con una hoja de fotogramas (`ffmpeg -pattern_type glob -i 'stills/*.jpg' -vf tile=8x4 -frames:v 1 hoja.jpg`):
   textos tapados, cosas fuera de cuadro, escenas vacías, datos mal escritos. Corrige y vuelve a montar (máx. 2 vueltas).
7. Sube el MP4 a la rama `media` en `<fecha>/<NN>-<slug>.mp4`
   (`git fetch --depth 1 origin media && git worktree add /tmp/media FETCH_HEAD`, copia, commit, `git push origin HEAD:media`).
   Los dos formatos se montan a la vez y suben a la misma rama: si el push a `media` o a `main` es rechazado,
   `git pull --rebase` (en `/tmp/media`: `git pull --rebase origin media`) y repite.
   `video_url` = `https://raw.githubusercontent.com/victorfermuz-jpg/reels-nolosabias/media/<fecha>/<NN>-<slug>.mp4`
8. `caption`: frase gancho + 1-2 frases de qué va + pregunta para comentarios + los 5 hashtags `datos` del día.
   `estado:"listo"`. Copia `guion.json` y `hf/assets/words.json` a `archivo/<fecha>/<slug>/`. Añade el título a
   `cola/historial.txt`. Commit + push a main (si falla, `git pull --rebase` y repite) y actualiza el panel.

## Tarea A3 · Fabricar fútbol (cada hora de 01:30 a 10:30)

Igual que A1, con estos cambios:
- Entrada: la primera `formato:"futbol"` con `estado:"idea"`. Si no hay, termina.
- Duración **30-40 s** (unas 95-120 palabras a velocidad 1.2). Si `final.mp4` dura <30 o >40 s, ajusta y repite.
- Si la `idea` pide algo concreto ("cuéntalo día a día", "dilo", "avisa de que..."), el guion tiene que cumplirlo.
- Dibujos: en `build.py` importa `art as A` **y** `futbol as F` (los dos en `motor/`). Usa `F.player`, `F.referee`,
  `F.keeper`, `F.ball`, `F.goal`, `F.red_card`, `F.scoreboard`, `F.bg_pitch`, `F.bg_stadium`... Si necesitas un
  dibujo nuevo que pueda servir para otros vídeos, añádelo a `motor/futbol.py` (y haz push), no lo escondas en build.py.
  Nada de escudos, camisetas ni caras reales de clubes o jugadores: colores genéricos.
- Revisión como A1.6 y, además, mira que los números y nombres (marcadores, años, minutos) están bien escritos.
- MP4 en `media` como `<fecha>/fut-<NN>-<slug>.mp4`. `caption` igual que A1.8 pero con los 5 hashtags `futbol`.
- Archivo en `archivo/<fecha>/<slug>/` e historial en `cola/historial-futbol.txt`.

## Tarea A2 · Fabricar pueblo (cada hora de 01:00 a 10:00)

1. Igual que A1.1, y además lee `motor-pueblo/formato-y-10-ideas.md` y mira `motor-pueblo/protagonista-3d.jpg`.
2. Primera entrada `formato:"pueblo"` con `estado:"idea"`. Si no hay, termina.
3. `trabajo/<slug>/guion.json`: lista de `["N","frase"]` (narrador, 1.ª persona) con 2-4 réplicas cortas de otros
   (`"A"` adulto/villano grave, `"B"` mujer, `"C"` voz aguda). Empieza por "En este pueblo..." + la regla.
   Estructura rápida: gancho → 3 reglas graciosas → lo que me pasa a mí → misterio → giro → CTA
   ("Dale like y suscríbete" con un remate). 55-70 s (unas 170-210 palabras).
4. `trabajo/<slug>/main.js` copiando `motor-pueblo/ejemplo-casas/main.js`: cambia personajes, decorado y planos
   (`shot(t, fn)`, un plano cada 1,5-2 s, la cámara siempre se mueve). **El protagonista es siempre**
   `makeChar({hero:true, pants:'#a0521f', skin:'#f6d2a8'})` (pelo negro, sudadera arcoíris, mochila gris,
   zapatillas verdes). Sin logos ni nada de Roblox real. Puedes añadir objetos nuevos en tu main.js.
   Para probar planos sueltos antes del render completo: tras un primer `fabricar.sh` (o montando `build/` a mano),
   arranca `python3 -m http.server 8123` dentro de `trabajo/<slug>/build` y usa
   `node render.mjs still 1,5,10 stills_prueba`.
5. `motor-pueblo/fabricar.sh trabajo/<slug>` (~6-8 min). Revisión como en A1.6 (máx. 2 vueltas).
6. Sube a `media` como `<fecha>/yt-<NN>-<slug>.mp4`. Rellena `video_url`, `titulo_yt` (título en MAYÚSCULAS acabado en
   "..." + " #Shorts", máx. 100 caracteres) y `caption` (1-2 frases de qué va + los 5 hashtags `pueblo` del día).
   `estado:"listo"`. Archivo (guion.json + build/out/timing.json), historial (`cola/historial-pueblo.txt`), push y panel.

## Tarea B · Publicar (cada hora de 11:00 a 20:00)

1. Clona el repo y abre la cola de hoy (fecha de Madrid).
2. Entrada `formato:"datos"`, `estado:"listo"` con la `hora` más baja ≤ hora actual de Madrid. Solo **una** por ejecución.
3. Comprueba que `video_url` da 200 (`curl -sI`).
4. Instagram con Windsor.ai: `execute_action` connector `instagram`, cuenta `17841479918302235`, acción
   `create_video_post` con `video_url`, `caption`, `share_to_feed: true`. Suele tardar >60 s y dar "timed out" aunque
   publique: **antes de repetir mira `get_action_history`**. Nunca publiques dos veces el mismo vídeo.
5. Los vídeos `pueblo` NO se suben: Victor lo hace a mano. No uses `upload_video` de YouTube salvo que Victor lo pida.
6. Guarda `media_id`, `estado:"publicado"`, push y panel.
7. Haz la Tarea C.

## Tarea B2 · Publicar fútbol (cada hora de 11:30 a 20:30)

Igual que la Tarea B pero con entradas `formato:"futbol"` y en la cuenta **`17841478007310943`** (@minuto90.datos),
nunca en la de datos. Una por ejecución, `hora` ≤ hora actual de Madrid. Después haz la Tarea C solo para esa
cuenta (paso C.1 con la cuenta `17841478007310943`, sin YouTube) y escribe en la sección **Fútbol** de
`aprendizajes.md`; las cifras van en `estadisticas/<fecha>-futbol.json`.

## Tarea C · Analizar y aprender (después de cada publicación)

1. Instagram (`get_data` connector `instagram`, últimos 14 días): por reel `media_id`, `timestamp`, `media_caption`,
   `media_views`, `media_reach`, `media_like_count`, `media_comments_count`, `media_saved`, `media_shares`,
   `media_reel_avg_watch_time`, `media_reel_skip_rate`.
2. YouTube (`get_data` connector `youtube`, cuenta `218713`, últimos 14 días): por vídeo `video`, `video_title`,
   `views`, `likes`, `comments`, `shares`, `average_view_duration`, `average_view_percentage`, `subscribers_gained`;
   y para los 3 más recientes la curva de retención (`elapsed_video_time_ratio`, `audience_watch_ratio`,
   `relative_retention_performance`, filtro `["video","eq","<id>"]`).
3. Cruza con `archivo/` para saber **qué frase/escena** había en el segundo donde más gente se va (caída más fuerte
   de la curva). En Instagram, `skip_rate` alto = se van en los 3 primeros segundos → el gancho falla.
4. Reescribe `aprendizajes.md` (máx. ~60 líneas por sección, conserva las peticiones de Victor del principio y
   **no toques la sección de la otra cuenta**: B toca Datos/YouTube, B2 toca Fútbol): ranking por
   visualizaciones y retención, qué temas, ganchos y duraciones funcionan, dónde se va la gente y qué cambiar.
   Reglas concretas, con fecha y con la cifra que las respalda. Commit + push.
5. Guarda las cifras en `estadisticas/<fecha>.json`.
