import json, sys, cv2
from ultralytics import YOLO
m = YOLO("yolo11m.pt")
cap = cv2.VideoCapture("raw.mov")
fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(fps, n, flush=True)
start = int(18.1*fps)
out = {}
i = -1
while True:
    ok, fr = cap.read()
    if not ok: break
    i += 1
    if i < start or i % 2: continue
    if i == int(47.5*fps)//2*2 or i == start:
        m.predictor = None  # reset tracker at scene cut
    r = m.track(fr, persist=True, imgsz=1280, classes=[2,3,5,7], conf=0.2, tracker="bytetrack.yaml", verbose=False)[0]
    dets = []
    if r.boxes.id is not None:
        for b, t, c, cf in zip(r.boxes.xyxy.tolist(), r.boxes.id.int().tolist(), r.boxes.cls.int().tolist(), r.boxes.conf.tolist()):
            dets.append([t, c, round(cf,3)] + [round(v,1) for v in b])
    out[i] = dets
    if i % 200 == 0: print(i, len(dets), flush=True)
json.dump(out, open("tracks.json","w"))
print("done")
