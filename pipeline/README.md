# Car tagging pipeline

Overlays "AI car valuation" tags (year, model, Malaysian market price range in RM, plate) on traffic footage, 9:16 1080x1920.

1. `track.py`: YOLO11 + ByteTrack vehicle detection/tracking on `raw.mov` -> `tracks.json`
2. `summ.py`: groups detections per track -> `tracks_by_id.json`
3. `cars.py`: manual identification per track id (year, model, price, plate)
4. `tag.py`: tag sprite design (Inter font)
5. `render.py out.mp4 [--preview] [--stills t1,t2]`: composites tags + leader lines and encodes with ffmpeg

Rendered videos live in `output/` (git-ignored: they exceed GitHub's 100 MB file limit).
