#!/bin/bash
# Monta un vídeo "En este pueblo...".  Uso: motor-pueblo/fabricar.sh <carpeta>
# La carpeta debe tener guion.json ([["N","frase"],["A","réplica"],...]) y main.js (planos de la historia,
# basado en motor-pueblo/ejemplo-casas/main.js). Deja final.mp4 (<20 MB) y stills/ en la carpeta.
# Voces: N narrador (Álvaro +20 %), A villano/adulto grave, B mujer (Elvira), C niño/voz aguda.
set -euo pipefail
R=$(cd "$(dirname "$0")" && pwd)
V=$(cd "$1" && pwd)
P="$V/build"; rm -rf "$P"; mkdir -p "$P/out" "$P/frames"
cp "$R"/{world.js,index.html,render.mjs} "$P/"; cp "$V/main.js" "$P/main.js"
# dependencias (cacheadas)
NM="$HOME/.cache/pueblo-node"
if [ ! -d "$NM/node_modules/three" ]; then mkdir -p "$NM" && (cd "$NM" && npm init -y >/dev/null && npm install -s three@0.170.0 @fontsource/montserrat@5 >/dev/null); fi
ln -s "$NM/node_modules" "$P/node_modules"
python3 -c "import edge_tts" 2>/dev/null || python3 -m pip install -q edge-tts
python3 "$R/voz.py" "$V/guion.json" "$P/out"
# servidor local
(cd "$P" && python3 -m http.server 8123 >/dev/null 2>&1 & echo $! > "$P/server.pid")
sleep 1
trap 'kill $(cat "$P/server.pid") 2>/dev/null || true' EXIT
node "$P/render.mjs" info 0 "$P/frames" > "$P/info.json"
DUR=$(python3 -c "import json;print(json.load(open('$P/info.json'))['dur'])")
NF=$(python3 -c "import math;print(math.ceil($DUR*30))")
echo "duración $DUR s, $NF fotogramas"
W=${WORKERS:-4}; STEP=$(( (NF + W - 1) / W )); pids=()
for i in $(seq 0 $((W-1))); do a=$((i*STEP)); b=$(( (i+1)*STEP < NF ? (i+1)*STEP : NF )); node "$P/render.mjs" $a $b "$P/frames" > "$P/r$i.log" 2>&1 & pids+=($!); done
for p in "${pids[@]}"; do wait $p; done
grep -h "pageerror\|console:" "$P"/r*.log | head -5 || true
(cd "$P/out" && python3 "$R/musica.py" . "$DUR")
# mezcla: voz + música baja + efectos SUAVES (Victor: los efectos estaban altos)
python3 - "$P" <<'PY'
import json,sys,wave,numpy as np
P=sys.argv[1]; SR=44100
def rd(f):
    w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if w.getnchannels()==2: x=x.reshape(-1,2).mean(1)
    return x
info=json.load(open(P+'/info.json')); n=int(info['dur']*SR)+SR
mix=np.zeros(n,np.float32)
v=rd(P+'/out/voice.wav'); mix[:len(v)]+=v
m=rd(P+'/out/music.wav')[:n]; mix[:len(m)]+=m*0.10
VOL={'pop':('pop',0.18),'boom':('boing',0.22),'ding':('ding',0.16),'cut':('whoosh',0.05)}
cache={}
for ev in info['ev']:
    k,t=ev[0],ev[1]
    if k not in VOL: continue
    f,vol=VOL[k]; s=cache.setdefault(f,rd(f'{P}/out/{f}.wav')); i=int(t*SR); e=min(n,i+len(s))
    if e>i: mix[i:e]+=s[:e-i]*vol
mix=np.clip(mix/max(1,np.abs(mix).max()/0.95),-1,1)
w=wave.open(P+'/mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
PY
BR=$(python3 -c "print(int(18*8*1024/float('$DUR'))-160)")
ffmpeg -y -loglevel error -framerate 30 -i "$P/frames/%05d.jpg" -i "$P/mix.wav" -c:v libx264 -preset medium -b:v ${BR}k -maxrate ${BR}k -bufsize $((BR*2))k -pix_fmt yuv420p -c:a aac -b:a 128k -shortest -movflags +faststart "$V/final.mp4"
rm -rf "$V/stills"; mkdir -p "$V/stills"
python3 - "$V" "$DUR" <<'PY'
import subprocess,sys
V,T=sys.argv[1],float(sys.argv[2]); t=0.5
while t<T:
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",f"{t:.2f}","-i",f"{V}/final.mp4","-frames:v","1","-vf","scale=360:-1",f"{V}/stills/{t:05.1f}.jpg"]); t+=2
PY
ls -la "$V/final.mp4"; echo "listo: $V/final.mp4"
