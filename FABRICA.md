# Fábrica de reels · @nolosabias240

Canal de **datos curiosos** en Instagram. 10 reels al día, publicados a las 11, 12, … 20 h (hora de Madrid).
Dueño: Victor. Escribe todo en español de España.

Repositorio: `victorfermuz-jpg/reels-nolosabias` (público).
- Rama `main`: código, cola de vídeos y estadísticas.
- Rama `media`: solo los MP4 (Instagram los descarga desde aquí).

```
motor/fabricar.sh    monta un vídeo completo a partir de guion.json + build.py
motor/voz.py         voz gratis de Microsoft (edge-tts) con Kokoro de reserva
motor/tiempos.py     tiempos de escenas y subtítulos
motor/art.py         librería de dibujos SVG (personaje, fondos, objetos)
motor/musica_sfx.py  música y efectos generados por código
motor/voz_elegida.txt  voz elegida por Victor: es-ES-AlvaroNeural a +10 % (no cambiarla)
ejemplo/miel/        vídeo de referencia completo (guion.json + build.py)
guia-de-estilo.md    estilo visual y aprendizajes (LEER antes de cada vídeo)
cola/AAAA-MM-DD.json los 10 vídeos de cada día
cola/historial.txt   títulos ya hechos (no repetir)
```

## Cola del día: `cola/AAAA-MM-DD.json` (fecha de Madrid)

```json
[{"n":1,"hora":11,"slug":"miel-que-no-caduca","titulo":"La miel que no caduca",
  "idea":"resumen de 1-2 frases con el dato y por qué sorprende",
  "estado":"idea",            // idea → listo → publicado  (o: fallo, sin_voz)
  "video_url":"", "caption":"", "media_id":"", "nota":""}]
```

## Panel de Victor (siempre que cambies la cola)

Victor ve la fábrica en el artifact **Fábrica de reels** (slug `48b169cc-d9e5-4cce-bf9c-0b1959a54c96`).
Cada vez que hagas push de un cambio en `cola/<fecha>.json`, copia la cola al panel con la herramienta
`db_write` de claude-artifacts: op `set`, path `cola/<fecha>`, data `{"videos": [la lista entera de la cola]}`
(lee antes el documento con `db_get` para sacar su `version` y pásala como `ifVersion` si ya existe).
Si no tienes esa herramienta, sigue sin ella: el panel no es imprescindible.

## Tarea A · Fabricar (cada hora de 01:00 a 10:00)

Cada ejecución hace **un** vídeo.

1. `git clone https://github.com/victorfermuz-jpg/reels-nolosabias` y lee este archivo y `guia-de-estilo.md`.
2. Fecha de hoy en Madrid (`TZ=Europe/Madrid date +%F`). Si no existe `cola/<fecha>.json`, créala:
   **10 ideas** de datos curiosos reales y comprobables (busca en la web si dudas de un dato), variadas
   (animales, cuerpo humano, historia, espacio, comida, tecnología…), que no estén en `cola/historial.txt`,
   con horas 11 a 20. Haz commit y push de la cola enseguida.
3. Coge la primera entrada con `estado:"idea"`. Si no queda ninguna, termina.
4. Escribe `trabajo/<slug>/guion.json` (formato en `ejemplo/miel/guion.json`):
   - **30-45 s** (Victor, 17-dic): con la voz de Álvaro son unas 95-135 palabras. Si `final.mp4` sale de
     menos de 30 s o más de 45 s, ajusta el guion y vuelve a montarlo. Gancho en la primera frase, frases cortas, giro final y
     **final en bucle** que enlaza con la primera frase.
   - Números escritos con letras ("tres mil"). 7-12 escenas; `clave` = palabras en amarillo.
5. Escribe `trabajo/<slug>/build.py` copiando la estructura de `ejemplo/miel/build.py` y haciendo
   escenas nuevas para este guion (una función `s_<id>` por cada `id` del guion). Reutiliza `motor/art.py`
   y añade dibujos nuevos en tu build.py si hacen falta. Cambia el `sys.path.insert` para que apunte a `motor/`.
   Respeta la guía: subtítulos a 1080 px, objeto clave por encima de 1000 px, nada por debajo de 1248 px,
   plano nuevo cada 2-3 s, personajes grandes y con cambios de cara.
6. `motor/fabricar.sh trabajo/<slug>` (tarda ~5 min). La voz es gratis y sin límite. Si sale `AVISO_VOZ`
   (Microsoft no respondió y se usó la voz de reserva Kokoro), apúntalo en `nota` y avisa a Victor.
7. **Revisión**: mira los fotogramas de `trabajo/<slug>/stills/` (haz una hoja con
   `ffmpeg -pattern_type glob -i 'stills/*.jpg' -vf tile=8x4 -frames:v 1 hoja.jpg`). Comprueba: textos
   tapados, elementos fuera de cuadro, escenas vacías, subtítulos cortados, datos mal escritos.
   Si hay fallos, corrige build.py y vuelve a renderizar (máximo 2 vueltas). Apunta lo aprendido
   (1-3 líneas) en `guia-de-estilo.md` → "Aprendizajes".
8. Sube el vídeo a la rama `media` en `<fecha>/<NN>-<slug>.mp4`:
   ```bash
   git fetch --depth 1 origin media && git worktree add /tmp/media origin/media || \
     (git worktree add --detach /tmp/media && cd /tmp/media && git checkout --orphan media && git rm -rf . -q)
   ```
   copia el MP4, commit y `git push origin HEAD:media`.
   `video_url` = `https://raw.githubusercontent.com/victorfermuz-jpg/reels-nolosabias/media/<fecha>/<NN>-<slug>.mp4`
9. Escribe el `caption`: 1 frase gancho + 1-2 frases + pregunta para comentarios + 5-8 hashtags en español
   (#datoscuriosos #sabiasque #curiosidades + 3-5 del tema). Pon `estado:"listo"`, añade el título a
   `cola/historial.txt`, borra `trabajo/` (no se sube) y haz commit + push a `main`.
   Si el push falla porque alguien cambió `main`, `git pull --rebase` y repite.
10. Si algo falla sin arreglo: `estado:"fallo"` + `nota` con el motivo, push, y sigue con la siguiente hora.

## Tarea B · Publicar (cada hora de 11:00 a 20:00)

1. Clona el repo y abre `cola/<fecha de Madrid>.json`.
2. Busca la entrada `listo` con la `hora` más baja que sea ≤ la hora actual de Madrid. Si no hay, termina.
   Publica **solo una** por ejecución.
3. Comprueba que `video_url` responde (`curl -sI` → 200). Si no, prueba
   `https://cdn.jsdelivr.net/gh/victorfermuz-jpg/reels-nolosabias@media/<fecha>/<archivo>`.
4. Publica con Windsor.ai: `execute_action` connector `instagram`, cuenta `17841479918302235`,
   acción `create_video_post` con `video_url`, `caption` y `share_to_feed: true`.
   **Ojo:** la llamada suele tardar más de 60 s y puede dar "timed out" aunque se haya publicado.
   Antes de repetirla, mira `get_action_history` (connector `instagram`): si sale el mismo `video_url`
   con `succeeded: true`, ya está publicado. **Nunca publiques dos veces el mismo vídeo.**
   (Probado el 17-dic-2026: Instagram acepta las URL de raw.githubusercontent.)
5. **YouTube Shorts** (el mismo vídeo, en la misma ejecución): `execute_action` connector `youtube`,
   cuenta `218713`, acción `upload_video` con `video_url` (el mismo), `title` = el título + " #Shorts"
   (máx. 100 caracteres), `description` = el caption, `tags` = los hashtags sin #, `category_id: "27"`,
   `made_for_kids: false`, `privacy_status: "public"`. Igual que en Instagram: si da timeout, mira
   `get_action_history` (connector `youtube`) antes de repetir. Guarda el id en `youtube_id`.
   Si YouTube falla, apúntalo en `nota` pero no repitas Instagram.
6. Guarda `media_id`, `estado:"publicado"`, commit + push. Si falla, `nota` con el error y avisa a Victor.
7. En la ejecución de las 20:00, además: saca con Windsor `get_data` (connector `instagram`) las
   visualizaciones, likes, comentarios, guardados y compartidos de los reels de los últimos 7 días y
   guárdalos en `estadisticas/<fecha>.json`.
