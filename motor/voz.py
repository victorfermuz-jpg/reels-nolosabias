"""Voz con Google Cloud Text-to-Speech (gratis hasta 1M caracteres/mes con Chirp 3 HD).

Uso:
  python3 motor/voz.py guion.json salida_dir [--voz es-ES-Chirp3-HD-Charon] [--velocidad 1.1]

Lee la clave de la variable de entorno GOOGLE_TTS_KEY.
Sintetiza frase a frase (cada "texto" de cada escena, partido por . ? ! …) y las une con
pausas fijas, así se sabe exactamente dónde empieza cada frase. Dentro de cada frase reparte
los tiempos de las palabras según su longitud y los ajusta a las pausas que detecta en el audio.

Salida: salida_dir/voice.wav (44,1 kHz) y salida_dir/words.json [{"text","start","end"}...]
"""
import argparse, base64, io, json, os, re, sys, urllib.request, urllib.error, wave
import numpy as np

SR = 44100
LIMITE_PARADA = 950_000  # paro antes del millón gratis
AVISO = 800_000
API = "https://texttospeech.googleapis.com/v1/text:synthesize"


def synth(text, voice, rate, key):
    body = {
        "input": {"text": text},
        "voice": {"languageCode": voice[:5], "name": voice},
        "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": SR},
    }
    if rate and abs(rate - 1) > 1e-3:
        body["audioConfig"]["speakingRate"] = rate
    req = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "X-Goog-Api-Key": key})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")
        if "speakingRate" in body["audioConfig"] and e.code == 400:
            print("aviso: la voz no acepta speakingRate, sigo a velocidad normal", file=sys.stderr)
            return synth(text, voice, 1.0, key)
        sys.exit(f"Google TTS error {e.code}: {msg}")
    raw = base64.b64decode(r["audioContent"])
    w = wave.open(io.BytesIO(raw))
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2:
        x = x.reshape(-1, 2).mean(1)
    return x


def env_frames(x, hop=441):
    n = len(x) // hop
    return np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)


def trim(x, thr=0.01):
    e = env_frames(x)
    idx = np.where(e > thr)[0]
    if not len(idx):
        return x
    a = max(0, idx[0] * 441 - 441 * 2)
    b = min(len(x), (idx[-1] + 1) * 441 + 441 * 4)
    return x[a:b]


def silences(x, thr=0.012, min_len=0.10):
    """[(start,end)] en segundos de los silencios internos"""
    e = env_frames(x) < thr
    out, s = [], None
    for i, q in enumerate(e):
        if q and s is None:
            s = i
        if not q and s is not None:
            if (i - s) * 0.01 >= min_len and s > 0:
                out.append((s * 0.01, i * 0.01))
            s = None
    return out


def word_times(words, x):
    dur = len(x) / SR
    weights = [len(re.sub(r"\W", "", w)) + 1.5 for w in words]
    breaks = [i for i, w in enumerate(words[:-1]) if re.search(r"[,;:…]$|\.\.\.$", w)]
    sil = silences(x)
    # tiempos proporcionales
    tot = sum(weights)
    t, times = 0.0, []
    for wgt in weights:
        d = dur * wgt / tot
        times.append([t, t + d])
        t += d
    # ajustar cada coma a la pausa real más cercana (en orden, sin pisar la anterior)
    used, anchor_i, anchor_t = set(), 0, 0.0
    for bi in breaks:
        guess = times[bi][1]
        cands = [(abs((s + e) / 2 - guess), j) for j, (s, e) in enumerate(sil)
                 if j not in used and s > anchor_t]
        if not cands:
            continue
        dist, j = min(cands)
        if dist > 0.6:
            continue
        used.add(j)
        s, e = sil[j]
        _rescale(times, anchor_i, bi, anchor_t, s)
        _rescale(times, bi + 1, len(times) - 1, e, dur)
        anchor_i, anchor_t = bi + 1, e
    return times


def _rescale(times, i0, i1, t0, t1):
    if i0 > i1:
        return
    a, b = times[i0][0], times[i1][1]
    k = (t1 - t0) / max(1e-6, (b - a))
    for i in range(i0, i1 + 1):
        times[i] = [t0 + (times[i][0] - a) * k, t0 + (times[i][1] - a) * k]


def sentences(text):
    parts = re.findall(r"[^.?!…]+(?:\.\.\.|[.?!…]+)?", text)
    return [p.strip() for p in parts if p.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion")
    ap.add_argument("out")
    ap.add_argument("--voz", default="es-ES-Chirp3-HD-Charon")
    ap.add_argument("--velocidad", type=float, default=1.1)
    ap.add_argument("--prueba", action="store_true", help="sin Google: audio mudo con tiempos estimados")
    a = ap.parse_args()
    key = os.environ.get("GOOGLE_TTS_KEY")
    if a.prueba:
        global synth
        def synth(text, voice, rate, key):
            n = sum(0.12 + 0.055 * len(w) for w in text.split()) / rate
            return np.full(int(n * SR), 0.05, np.float32)
        key = "prueba"
    if not key:
        sys.exit("Falta GOOGLE_TTS_KEY (Project settings → Cloud environment → variables de entorno)")
    g = json.load(open(a.guion))
    os.makedirs(a.out, exist_ok=True)
    # control de gasto: 1.000.000 caracteres gratis al mes (Chirp 3 HD)
    import datetime
    mes = datetime.datetime.utcnow().strftime("%Y-%m")
    uso_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cola", "uso_voz.json")
    uso = json.load(open(uso_path)) if os.path.exists(uso_path) else {}
    necesarios = sum(len(s) for e in g["escenas"] for s in sentences(e["texto"]))
    if not a.prueba and uso.get(mes, 0) + necesarios > LIMITE_PARADA:
        print(f"LIMITE_VOZ: este mes van {uso.get(mes,0)} caracteres; no genero más voz hasta el mes que viene.")
        sys.exit(3)
    audio = [np.zeros(int(0.3 * SR), np.float32)]
    t = 0.3
    words_out = []
    chars = 0
    for esc in g["escenas"]:
        for s in sentences(esc["texto"]):
            chars += len(s)
            x = trim(synth(s, a.voz, a.velocidad, key))
            ws = s.split()
            for w, (st, en) in zip(ws, word_times(ws, x)):
                words_out.append({"text": w, "start": round(t + st, 3), "end": round(t + en, 3)})
            audio.append(x)
            t += len(x) / SR
            gap = 0.42 if re.search(r"(\?|\.\.\.|…)$", s) else 0.28
            audio.append(np.zeros(int(gap * SR), np.float32))
            t += gap
    y = np.concatenate(audio)
    y = y / max(1e-6, np.abs(y).max()) * 0.89
    pcm = (y * 32767).astype(np.int16)
    with wave.open(os.path.join(a.out, "voice.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    json.dump(words_out, open(os.path.join(a.out, "words.json"), "w"), ensure_ascii=False, indent=0)
    if not a.prueba:
        uso[mes] = uso.get(mes, 0) + chars
        json.dump(uso, open(uso_path, "w"), indent=1)
        if uso[mes] >= AVISO:
            print(f"AVISO_80: este mes van {uso[mes]} de 1.000.000 caracteres gratis de voz.")
    print(f"voz ok: {len(y)/SR:.2f} s, {len(words_out)} palabras, {chars} caracteres")


if __name__ == "__main__":
    main()
