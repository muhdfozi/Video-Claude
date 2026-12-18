import json, collections
T = json.load(open("tracks.json"))
CUT = 2849
tr = collections.defaultdict(list)
for f, dets in T.items():
    f = int(f)
    for t, c, cf, x1, y1, x2, y2 in dets:
        key = f"{'A' if f < CUT else 'B'}{t}"
        tr[key].append((f, c, cf, x1, y1, x2, y2))
rows = []
for k, v in tr.items():
    v.sort()
    n = len(v); f0, f1 = v[0][0], v[-1][0]
    ws = [d[5]-d[3] for d in v]
    best = max(v, key=lambda d: (d[5]-d[3])*(d[6]-d[4]))
    cls = collections.Counter(d[1] for d in v).most_common(1)[0][0]
    rows.append((k, cls, f0/60, f1/60, n, max(ws), best))
rows.sort(key=lambda r: r[2])
for k, cls, t0, t1, n, mw, b in rows:
    if n >= 20 and mw >= 50:
        print(f"{k:5s} cls={cls} {t0:6.2f}-{t1:6.2f}s n={n:4d} maxw={mw:5.0f} best@{b[0]/60:.2f}s box={[int(x) for x in b[3:]]}")
json.dump({k: v for k, v in tr.items()}, open("tracks_by_id.json", "w"))
