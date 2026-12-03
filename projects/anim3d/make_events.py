"""Events, SFX, muzik & kapsyen untuk video 3D Raysha + kawan kuning, dikunci pada perkataan VO.
  python3 projects/anim3d/make_events.py
"""
import json, re
from pathlib import Path
P = Path(__file__).parent
vt = json.loads((P / "vo_timing.json").read_text()); tl = json.loads((P / "timeline.json").read_text())
B = 60 / tl["bpm"]; LAG = 0.12
L = lambda i: vt["lines"][i]["startBeat"]
def W(i, word, nth=0):
    hits = [w for w in vt["lines"][i]["words"] if word.lower() in w["w"].lower()]
    return round((hits[nth]["t"] + LAG) / B, 2)
E = dict(pika0=W(0, "Pikachu"), malaysia=W(0, "Malaysia"), l2=L(1), tidur1=W(1, "tidur"), l3=L(2), malam=W(2, "malam"), main3=W(2, "main"), tidur3=W(2, "tidur"),
         l4=L(3), sekolah4=W(3, "sekolah"), basikal=W(3, "basikal"), l5=L(4), sampai=W(4, "Sampai"), main5=W(4, "main"), belajar=W(4, "belajar"),
         l6=L(5), kawan=W(5, "kawan"), l7=L(6), makan7=W(6, "makan"), banyak=W(6, "banyak"), l8=L(7), chicken=W(7, "chicken"), sayur=W(7, "vegetable"),
         nasi=W(7, "nasi"), noodle=W(7, "noodle"), egg=W(7, "egg"), ais=W(7, "ice"), l9=L(8), balik=W(8, "balik"), l10=L(9), main10=W(9, "main"), playground=W(9, "playground"),
         l11=L(10), happy=W(10, "happy"), l12=L(11), main12=W(11, "main"), tidur12=W(11, "tidur"))
E["outro"] = float(int(vt["lines"][-1]["endBeat"]) + 2); E["total"] = E["outro"] + 5
S = [[0, "pop"], [E["pika0"] - 0.3, "zip"], [E["pika0"], "hit"], [E["malaysia"], "sparkle"],
     [E["l2"] - 0.5, "whoosh"], [E["tidur1"], "pop"], [E["main3"], "boing"], [E["tidur3"], "pop"],
     [E["l4"] - 0.5, "whoosh"], [E["sekolah4"], "ding"], [E["basikal"], "zip"], [E["l5"] - 0.5, "whoosh"], [E["main5"], "boing"], [E["belajar"], "ding"],
     [E["l6"] - 0.5, "whoosh"], [E["kawan"], "sparkle"], [E["l7"] - 0.5, "whoosh"], [E["makan7"], "munch"], [E["banyak"], "pop"],
     [E["chicken"], "pop"], [E["sayur"], "pop"], [E["nasi"], "pop"], [E["noodle"], "pop"], [E["egg"], "pop"], [E["ais"], "sparkle"],
     [E["l9"] - 0.5, "whoosh"], [E["balik"], "zip"], [E["l10"] - 0.5, "whoosh"], [E["main10"], "boing"], [E["playground"], "pop"],
     [E["l11"] - 0.5, "whoosh"], [E["happy"], "hit"], [E["happy"] + 0.1, "sparkle"], [E["l12"] - 0.5, "whoosh"], [E["tidur12"], "pop"],
     [E["outro"], "hit"], [E["outro"] + 0.1, "sparkle"]]
tl["sfx"] = sorted([[round(b, 2), k] for b, k in S]); tl["totalBeats"] = E["total"]
tl["music"] = {"breakBeat": E["l12"] + 4, "returnBeat": E["outro"] - 0.01, "endBeat": E["outro"], "introBeats": 6, "crashBeats": [E["l4"], E["l7"], E["happy"]]}
(P / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=2)); (P / "events.json").write_text(json.dumps(E, indent=1))
caps = []
for i, ln in enumerate(tl["lines"]):
    words = vt["lines"][i]["words"]; chunks = ln["text"].split("|"); counts = [len(c.replace("*", "").split()) for c in chunks]; tot = sum(counts); cum = 0
    nxt = vt["lines"][i + 1]["start"] if i + 1 < len(vt["lines"]) else vt["lines"][i]["end"] + 0.8
    starts = []
    for k, c in enumerate(chunks):
        idx = min(len(words) - 1, round(cum / tot * len(words))); starts.append(vt["lines"][i]["start"] if k == 0 else words[idx]["t"] + LAG - 0.05); cum += counts[k]
    for k, c in enumerate(chunks):
        segs = [{"t": p[1:-1], "hl": True} if p.startswith("*") else {"t": p, "hl": False} for p in re.split(r"(\*[^*]+\*)", c.strip()) if p]
        caps.append({"line": i + 1, "start": round(starts[k], 3), "end": round(starts[k + 1] if k + 1 < len(chunks) else nxt, 3), "hidden": bool(ln.get("captionHidden")), "segs": segs})
(P / "captions.json").write_text(json.dumps(caps, ensure_ascii=False, indent=1))
print(len(caps), "kapsyen; outro", E["outro"])
