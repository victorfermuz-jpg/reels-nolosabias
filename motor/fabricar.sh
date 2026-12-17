#!/bin/bash
# Monta un vídeo completo.  Uso: motor/fabricar.sh <carpeta_del_video> [--prueba]
# La carpeta debe tener guion.json y build.py (tu código de escenas, basado en ejemplo/miel/build.py).
# Deja en la carpeta: final.mp4 (<20 MB, listo para Instagram) y stills/ (fotogramas para revisar).
set -euo pipefail
R=$(cd "$(dirname "$0")/.." && pwd)
V=$(cd "$1" && pwd)
PRUEBA=${2:-}
VOZ=${VOZ:-$(cat "$R/motor/voz_elegida.txt" 2>/dev/null || echo es-ES-AlvaroNeural)}
python3 -c "import edge_tts" 2>/dev/null || python3 -m pip install -q edge-tts
P="$V/hf"
rm -rf "$P"
(cd "$V" && HYPERFRAMES_SKIP_SKILLS=1 npx -y hyperframes init hf --example blank --resolution portrait --non-interactive --skip-skills --skip-transcribe >/dev/null)
rm -f "$P/index.html"
mkdir -p "$P/assets" "$P/compositions"
cp "$R"/motor/assets/* "$P/assets/"
python3 "$R/motor/voz.py" "$V/guion.json" "$P/assets" --voz "$VOZ" --velocidad "${VELOCIDAD:-1.1}" ${PRUEBA:+--motor prueba}
echo '{"music":"assets/music.wav","music_vol":0.12}' > "$V/extra.json"
python3 "$R/motor/tiempos.py" "$V/guion.json" "$P/assets/words.json" "$V/timing.json" "$V/extra.json"
TOTAL=$(python3 -c "import json;print(json.load(open('$V/timing.json'))['total'])")
python3 -c "import json;T=json.load(open('$V/timing.json'));import wave;w=wave.open('$P/assets/voice.wav');T['voice_dur']=round(w.getnframes()/w.getframerate(),2);json.dump(T,open('$V/timing.json','w'),ensure_ascii=False,indent=1)"
(cd "$P/assets" && python3 "$R/motor/musica_sfx.py" . "$TOTAL")
python3 "$V/build.py" "$P" "$V/timing.json"
npx -y hyperframes lint "$P" || true
npx -y hyperframes render "$P" -o "$V/render.mp4" -q standard --quiet
# comprimir a <20 MB (límite de jsDelivr, y GitHub va más rápido)
BR=$(python3 -c "print(int(18*8*1024/float('$TOTAL'))-160)")
ffmpeg -y -loglevel error -i "$V/render.mp4" -c:v libx264 -preset medium -b:v ${BR}k -maxrate ${BR}k -bufsize $((BR*2))k -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart "$V/final.mp4"
# fotogramas para revisar: uno cada 2 s
rm -rf "$V/stills"; mkdir -p "$V/stills"
python3 - "$V" "$TOTAL" <<'PY'
import subprocess,sys
V,T=sys.argv[1],float(sys.argv[2]); t=0.5
while t<T:
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",f"{t:.2f}","-i",f"{V}/final.mp4","-frames:v","1","-vf","scale=360:-1",f"{V}/stills/{t:05.1f}.jpg"])
    t+=2
PY
ls -la "$V/final.mp4"; echo "listo: $V/final.mp4"
