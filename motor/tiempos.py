"""guion.json + words.json -> timing.json (escenas, subtítulos, duración total).

Uso: python3 motor/tiempos.py guion.json words.json timing.json [extra.json]

guion.json: {"escenas":[{"id":"tumba","texto":"...","clave":["tumba","mil"],
                          "cortes":{"Por":"b"}}, ...]}
  - "id": tipo de escena (el nombre de la función s_<id> en tu build.py)
  - "clave": palabras que salen en amarillo en el subtítulo
  - "cortes" (opcional): palabra -> nombre; guarda en kw[nombre] la fracción (0-1) de la
    escena donde empieza esa palabra, para cambiar de plano a mitad de escena.
timing.json: {"scenes":[[sid,id,start,dur,kw],...],"caps":[[texto,start,end,clave],...],
              "total":x,"voice":"assets/voice.wav"}
"""
import json, re, sys


def chunks(words):
    out, cur = [], []
    for w in words:
        if cur and sum(len(x["text"]) + 1 for x in cur) + len(w["text"]) > 16:
            out.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.,:;?!…]$", w["text"]) or len(cur) == 3:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def main():
    g = json.load(open(sys.argv[1]))
    words = json.load(open(sys.argv[2]))
    out = sys.argv[3]
    esc = g["escenas"]
    flat = [(i, w) for i, e in enumerate(esc) for w in e["texto"].split()]
    assert len(flat) == len(words), f"palabras distintas: guion {len(flat)} vs voz {len(words)}"
    allw = [{"si": i, "text": w, "start": x["start"], "end": x["end"]} for (i, w), x in zip(flat, words)]
    total = round(allw[-1]["end"] + 1.2, 2)
    starts = []
    for i in range(len(esc)):
        ws = [w for w in allw if w["si"] == i]
        starts.append(0 if i == 0 else max(0, ws[0]["start"] - 0.12))
    scenes = []
    for i, e in enumerate(esc):
        s = starts[i]
        end = starts[i + 1] if i + 1 < len(esc) else total
        kw = {}
        for palabra, nombre in (e.get("cortes") or {}).items():
            ws = [w for w in allw if w["si"] == i and w["text"].strip("¿?¡!.,:;…") == palabra]
            if ws:
                kw[nombre] = round((ws[0]["start"] - s) / (end - s), 3)
        scenes.append([f"s{i+1:02d}", e["id"], round(s, 3), round(end - s, 3), kw])
    caps = []
    for i, e in enumerate(esc):
        ws = [w for w in allw if w["si"] == i]
        for grp in chunks(ws):
            caps.append([" ".join(w["text"] for w in grp), grp[0]["start"], grp[-1]["end"] + 0.08, e.get("clave", [])])
    for a, b in zip(caps, caps[1:]):
        if b[1] - a[2] < 0.4:
            a[2] = b[1]
    T = {"scenes": scenes, "caps": caps, "total": total, "voice": "assets/voice.wav"}
    if len(sys.argv) > 4:
        T.update(json.load(open(sys.argv[4])))
    json.dump(T, open(out, "w"), ensure_ascii=False, indent=1)
    print("total", total, "escenas", len(scenes), "subtítulos", len(caps))


if __name__ == "__main__":
    main()
