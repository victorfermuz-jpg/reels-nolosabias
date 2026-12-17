"""Make timing.json from the script (+ optional word timestamps). Usage: timing.py out.json [words.json] [voice_path]"""
import json, sys, re

SCRIPT = [
    ("tomb", "Abres una tumba egipcia de hace tres mil años.", ["tumba", "tres", "mil"]),
    ("jar", "Entre el polvo, encuentras un tarro.", ["tarro."]),
    ("open", "Lo abres... y huele a miel. Miel de verdad.", ["miel.", "verdad."]),
    ("eat", "Y lo más loco: te la podrías comer.", ["comer."]),
    ("how", "¿Cómo es posible?", ["posible?"]),
    ("water", "Primero: casi no tiene agua. Solo un diecisiete por ciento.", ["agua.", "diecisiete"]),
    ("bact", "Cualquier bacteria que cae dentro... se seca como una pasa.", ["bacteria", "pasa."]),
    ("acid", "Segundo: es ácida. Tanto como un zumo de naranja.", ["ácida.", "naranja."]),
    ("bee", "Y tercero: las abejas le añaden una enzima que, al mezclarse con agua, fabrica agua oxigenada.", ["abejas", "enzima", "oxigenada."]),
    ("kit", "Sí, como la del botiquín. Por eso en el antiguo Egipto la ponían en las heridas.", ["botiquín.", "Egipto", "heridas."]),
    ("comb", "Además, las abejas baten las alas sobre el panal para secarla... hasta dejarla perfecta.", ["alas", "perfecta."]),
    ("years", "El resultado es uno de los pocos alimentos que, bien cerrado, puede durar miles de años.", ["miles", "años."]),
    ("pantry", "Así que la próxima vez que veas un tarro de miel olvidado en la despensa... piénsalo dos veces.", ["miel", "despensa...", "dos", "veces."]),
    ("loop", "Porque puede que, dentro de tres mil años, alguien abra una tumba... y encuentre tu tarro.", ["tres", "mil", "tumba...", "tu", "tarro."]),
]


def chunks(words):
    """group words into 1-3 word captions, breaking after punctuation"""
    out, cur = [], []
    for w in words:
        if cur and sum(len(x["text"]) + 1 for x in cur) + len(w["text"]) > 16:
            out.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.,:?!…]$", w["text"]) or len(cur) == 3:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def main():
    out = sys.argv[1]
    words_in = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2] != "-" else None
    voice = sys.argv[3] if len(sys.argv) > 3 else None
    all_words = []  # (scene_index, text, start, end)
    t = 0.3
    flat = [(i, w) for i, (_, s, _) in enumerate(SCRIPT) for w in s.split()]
    if words_in:
        assert len(words_in) == len(flat), f"word count mismatch {len(words_in)} vs {len(flat)}"
        for (i, w), wi in zip(flat, words_in):
            all_words.append({"si": i, "text": w, "start": wi["start"], "end": wi["end"]})
    else:
        for i, w in flat:
            d = 0.12 + 0.055 * len(w)
            all_words.append({"si": i, "text": w, "start": t, "end": t + d})
            t += d + (0.35 if w.endswith((".", "?", "...")) else 0.18 if w.endswith((",", ":")) else 0.03)
    total = all_words[-1]["end"] + 1.2
    # scenes: start at first word of scene (first scene at 0)
    starts = []
    for i in range(len(SCRIPT)):
        ws = [w for w in all_words if w["si"] == i]
        starts.append(0 if i == 0 else max(0, ws[0]["start"] - 0.12))
    scenes = []
    for i, (kind, _, _) in enumerate(SCRIPT):
        s = starts[i]
        e = starts[i + 1] if i + 1 < len(SCRIPT) else total
        sid = f"s{i+1:02d}"
        kw = {}
        if kind == "kit":
            ws = [w for w in all_words if w["si"] == i]
            # switch to Egypt at "Por"
            por = next(w for w in ws if w["text"] == "Por")
            kw = {"split": round((por["start"] - s) / (e - s), 3)}
        scenes.append([sid, kind, round(s, 3), round(e - s, 3), kw])
    caps = []
    for i, (_, _, kws) in enumerate(SCRIPT):
        ws = [w for w in all_words if w["si"] == i]
        for g in chunks(ws):
            caps.append([" ".join(w["text"] for w in g), g[0]["start"], g[-1]["end"] + 0.08, kws])
    # captions: each ends when next starts (no gaps under 0.4s)
    for a, b in zip(caps, caps[1:]):
        if b[1] - a[2] < 0.4:
            a[2] = b[1]
    T = {"scenes": scenes, "caps": caps, "total": round(total, 2)}
    if voice:
        T["voice"] = voice
    if len(sys.argv) > 4:
        T.update(json.load(open(sys.argv[4])))
    json.dump(T, open(out, "w"), ensure_ascii=False, indent=1)
    print("total", total, "scenes", len(scenes), "caps", len(caps))


main()
