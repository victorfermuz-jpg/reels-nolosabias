"""Voz gratis para los reels.

Uso:
  python3 motor/voz.py guion.json salida_dir [--voz es-ES-AlvaroNeural] [--velocidad 1.1] [--motor edge|kokoro|prueba]

Motores:
  edge    voces neuronales de Microsoft (paquete edge-tts, gratis y sin cuenta). Necesita que la red
          permita speech.platform.bing.com. Da el tiempo exacto de cada palabra.
  kokoro  voz local (kokoro-onnx, modelo descargado de GitHub). Se usa sola si edge falla.
  prueba  audio mudo con tiempos estimados (para probar el montaje sin voz).

Sintetiza frase a frase y las une con pausas fijas. Salida: salida_dir/voice.wav (44,1 kHz mono)
y salida_dir/words.json [{"text","start","end"}...] con una entrada por palabra del guion.
"""
import argparse, asyncio, io, json, os, re, subprocess, sys, wave
import numpy as np

SR = 44100
KOKORO_DIR = os.path.expanduser("~/.cache/kokoro")
KOKORO_VOZ = {"es-ES-AlvaroNeural": "em_alex", "es-ES-ElviraNeural": "ef_dora", "es-ES-XimenaNeural": "ef_dora"}


def pip_install(pkg):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", pkg], check=True)


def decode(data):
    """mp3/wav bytes -> float32 mono 44,1 kHz"""
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "s16le", "-ac", "1", "-ar", str(SR), "pipe:1"],
                       input=data, capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.int16).astype(np.float32) / 32768


# ---------- motores ----------
def synth_edge(text, voice, rate):
    try:
        import edge_tts
    except ImportError:
        pip_install("edge-tts"); import edge_tts
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    pct = f"{round((rate - 1) * 100):+d}%"

    async def run():
        c = edge_tts.Communicate(text, voice, rate=pct, boundary="WordBoundary", proxy=proxy)
        audio, words = bytearray(), []
        async for ch in c.stream():
            if ch["type"] == "audio":
                audio += ch["data"]
            elif ch["type"] == "WordBoundary":
                words.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
        return bytes(audio), words

    audio, words = asyncio.run(run())
    if not audio:
        raise RuntimeError("edge-tts no devolvió audio")
    return decode(audio), words


_kokoro = None


def synth_kokoro(text, voice, rate):
    global _kokoro
    if _kokoro is None:
        try:
            from kokoro_onnx import Kokoro
        except ImportError:
            pip_install("kokoro-onnx"); from kokoro_onnx import Kokoro
        os.makedirs(KOKORO_DIR, exist_ok=True)
        base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
        for f, n in (("kokoro-v1.0.int8.onnx", "model.onnx"), ("voices-v1.0.bin", "voices.bin")):
            dst = os.path.join(KOKORO_DIR, n)
            if not os.path.exists(dst):
                subprocess.run(["curl", "-sfL", "-o", dst, base + f], check=True)
        _kokoro = Kokoro(os.path.join(KOKORO_DIR, "model.onnx"), os.path.join(KOKORO_DIR, "voices.bin"))
    s, sr = _kokoro.create(text, voice=KOKORO_VOZ.get(voice, voice if "_" in voice else "em_alex"), speed=rate, lang="es")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(s, -1, 1) * 32767).astype(np.int16).tobytes())
    return decode(buf.getvalue()), None


def synth_prueba(text, voice, rate):
    n = sum(0.12 + 0.055 * len(w) for w in text.split()) / rate
    return np.full(int(n * SR), 0.05, np.float32), None


MOTORES = {"edge": synth_edge, "kokoro": synth_kokoro, "prueba": synth_prueba}


# ---------- tiempos ----------
def env_frames(x, hop=441):
    n = len(x) // hop
    return np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)


def lead_trim(x, thr=0.01):
    """devuelve (audio recortado, segundos quitados al principio)"""
    e = env_frames(x)
    idx = np.where(e > thr)[0]
    if not len(idx):
        return x, 0.0
    a = max(0, idx[0] * 441 - 441 * 2)
    b = min(len(x), (idx[-1] + 1) * 441 + 441 * 4)
    return x[a:b], a / SR


def silences(x, thr=0.012, min_len=0.10):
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


def _rescale(times, i0, i1, t0, t1):
    if i0 > i1:
        return
    a, b = times[i0][0], times[i1][1]
    k = (t1 - t0) / max(1e-6, (b - a))
    for i in range(i0, i1 + 1):
        times[i] = [t0 + (times[i][0] - a) * k, t0 + (times[i][1] - a) * k]


def estimate_times(words, x):
    """reparto proporcional ajustado a las pausas reales (para motores sin tiempos)"""
    dur = len(x) / SR
    weights = [len(re.sub(r"\W", "", w)) + 1.5 for w in words]
    breaks = [i for i, w in enumerate(words[:-1]) if re.search(r"[,;:…]$|\.\.\.$", w)]
    sil = silences(x)
    tot = sum(weights)
    t, times = 0.0, []
    for wgt in weights:
        d = dur * wgt / tot
        times.append([t, t + d]); t += d
    used, anchor_i, anchor_t = set(), 0, 0.0
    for bi in breaks:
        guess = times[bi][1]
        cands = [(abs((s + e) / 2 - guess), j) for j, (s, e) in enumerate(sil) if j not in used and s > anchor_t]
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


def norm(w):
    return re.sub(r"[^\wáéíóúüñ]", "", w.lower())


def match_times(tokens, bounds, x, shift):
    """une las palabras del guion con los tiempos de edge; si no cuadran, estima"""
    real = [i for i, t in enumerate(tokens) if norm(t)]
    if bounds and len(real) == len(bounds) and all(norm(tokens[i])[:3] == norm(b[0])[:3] for i, b in zip(real, bounds)):
        times = [None] * len(tokens)
        for i, (_, s, e) in zip(real, bounds):
            times[i] = [max(0, s - shift), max(0, e - shift)]
        for i in range(len(tokens)):  # signos sueltos
            if times[i] is None:
                p = times[i - 1] if i else [0, 0]
                times[i] = [p[1], p[1]]
        return times
    return estimate_times(tokens, x)


def sentences(text):
    parts = re.findall(r"[^.?!…]+(?:\.\.\.|[.?!…]+)?", text)
    return [p.strip() for p in parts if p.strip()]


def generar(g, motor, voz, vel):
    audio, words_out, t = [np.zeros(int(0.3 * SR), np.float32)], [], 0.3
    for esc in g["escenas"]:
        for s in sentences(esc["texto"]):
            x, bounds = MOTORES[motor](s, voz, vel)
            x, shift = lead_trim(x)
            toks = s.split()
            for w, (st, en) in zip(toks, match_times(toks, bounds, x, shift)):
                words_out.append({"text": w, "start": round(t + st, 3), "end": round(t + en, 3)})
            audio.append(x); t += len(x) / SR
            gap = 0.42 if re.search(r"(\?|\.\.\.|…)$", s) else 0.28
            audio.append(np.zeros(int(gap * SR), np.float32)); t += gap
    return np.concatenate(audio), words_out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion")
    ap.add_argument("out")
    ap.add_argument("--voz", default="es-ES-AlvaroNeural")
    ap.add_argument("--velocidad", type=float, default=1.1)
    ap.add_argument("--motor", default="edge", choices=list(MOTORES))
    a = ap.parse_args()
    g = json.load(open(a.guion))
    os.makedirs(a.out, exist_ok=True)
    motor = a.motor
    try:
        y, words_out = generar(g, motor, a.voz, a.velocidad)
    except Exception as e:
        if motor != "edge":
            raise
        print(f"AVISO_VOZ: la voz de Microsoft no responde ({e}); uso Kokoro para este vídeo")
        motor = "kokoro"
        y, words_out = generar(g, motor, a.voz, a.velocidad)
    y = y / max(1e-6, np.abs(y).max()) * 0.89
    with wave.open(os.path.join(a.out, "voice.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
    json.dump(words_out, open(os.path.join(a.out, "words.json"), "w"), ensure_ascii=False, indent=0)
    print(f"voz ok ({motor}, {a.voz}): {len(y)/SR:.2f} s, {len(words_out)} palabras")


if __name__ == "__main__":
    main()
