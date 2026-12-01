"""Reference-inspired effects for POJI PADU (user's 3 real-estate reference TikToks, studied frame by frame):

1. KINETIC words (EDL `KINETIC`): word-by-word typography synced to speech, mixed sizes in ONE font (the user's
   Formula1-Bold), key words big / in the accent colour, short tight-leading stacks of 1-3 lines, each word pops in
   (scale 1.35 -> 1, 160 ms) and the whole phrase is placed BEHIND the presenter (person mask), above the head/shoulders.
2. FLOOR text (EDL `FLOOR`): a word painted in perspective on the ground in front of the presenter (homography on the
   SOURCE frame, so it moves with the camera zoom), the presenter's feet stay on top (mask).
3. ZOOMBLUR (EDL `ZOOMBLUR`): radial zoom-blur "speed" transition on the cut INTO the listed segments + whoosh.

Own identity kept from poji padu: one font, white + champagne accent, soft dark shadow, no colour grade.
All EDL times are SOURCE (audio) seconds; this module maps them to output time with src2out.
"""
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

STYLE = {"s": (66, "w", 0.95), "m": (112, "w", 1.0), "B": (196, "w", 1.0), "A": (196, "a", 1.0), "X": (250, "a", 1.0)}


def _ease(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3


class KFX:
    def __init__(self, edl, src2out, subs, OW, OH, FPS, sfx_events):
        self.OW, self.OH, self.k = OW, OH, OW / 1080.0
        self.font = getattr(edl, "KINETIC_FONT", None)
        acc = getattr(edl, "ACCENT", "E6C07B")
        self.acc = tuple(int(acc[i:i + 2], 16) for i in (0, 2, 4))
        self._fonts = {}
        # ---- kinetic phrases
        self.phrases = []
        for ph in getattr(edl, "KINETIC", []) or []:
            lines, cur = [], []
            for tok in ph["words"]:
                if tok == "/":
                    lines.append(cur); cur = []; continue
                t, txt, st = tok
                to = src2out(t)
                if to is None: continue
                cur.append(dict(t=to, txt=txt, st=st))
            if cur: lines.append(cur)
            lines = [l for l in lines if l]
            if not lines: continue
            a = min(w["t"] for l in lines for w in l)
            b = src2out(ph["until"] - 0.04)
            b = (b + 0.04) if b is not None else a + 2.0
            self._layout(lines, ph.get("x", 540) * self.k, ph.get("y", 820) * self.k)
            for l in lines:
                for w in l:
                    if w["st"] in "AX": sfx_events.append((w["t"], "pop"))
            self.phrases.append(dict(a=a, b=b, lines=lines, behind=ph.get("behind", True)))
        # ---- zoom-blur cuts
        self.cuts = []
        for sid in getattr(edl, "ZOOMBLUR", []) or []:
            o = next((s["o0"] for s in subs if s["seg"]["id"] == sid), None)
            if o is not None and o > 0.05:
                self.cuts.append(o); sfx_events.append((o, "whoosh"))
        # ---- floor text (built lazily at source resolution)
        self.floors = []
        for fl in getattr(edl, "FLOOR", []) or []:
            a = src2out(fl["win"][0]); b = src2out(fl["win"][1] - 0.04)
            if a is None or b is None: continue
            self.floors.append(dict(fl, a=a, b=b + 0.04, cache=None))

    # ------------------------------------------------------------ text sprites
    def _font(self, px):
        px = max(8, int(px))
        if px not in self._fonts: self._fonts[px] = ImageFont.truetype(self.font, px)
        return self._fonts[px]

    def _sprite(self, txt, st):
        fs, col, al = STYLE[st]
        f = self._font(fs * self.k)
        bb = f.getbbox(txt)
        pad = int(24 * self.k)
        w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
        a = np.asarray(m, np.float32) / 255.0
        sh = np.asarray(m.filter(ImageFilter.GaussianBlur(9 * self.k)), np.float32) / 255.0
        sh = np.roll(sh, int(5 * self.k), axis=0) * 0.50
        rgb = np.array(self.acc if col == "a" else (250, 248, 243), np.float32)[::-1]       # BGR
        A = a * al
        Atot = A + sh * (1 - A)
        pm = rgb[None, None, :] * A[..., None]                                                 # premultiplied (shadow is black)
        return dict(pm=pm, A=Atot, w=w, h=h, cap=bb[3] - bb[1], pad=pad)

    def _layout(self, lines, cx, cy):
        gap = 16 * self.k
        rows = []
        for l in lines:
            for w in l: w["spr"] = self._sprite(w["txt"], w["st"])
            width = sum(w["spr"]["w"] - 2 * w["spr"]["pad"] for w in l) + gap * (len(l) - 1)
            capm = max(w["spr"]["cap"] for w in l)
            sc = min(1.0, 1000 * self.k / max(1, width))
            if sc < 1.0:
                for w in l:
                    w["spr"] = self._sprite_scaled(w["spr"], sc)
                width *= sc; capm *= sc
            rows.append((l, width, capm))
        lead = 0.18
        total = sum(c for _, _, c in rows) + lead * sum(c for _, _, c in rows[1:]) * 0.5
        y = cy - total / 2
        for l, width, capm in rows:
            lcx = min(max(cx, width / 2 + 30 * self.k), 1050 * self.k - width / 2)      # keep the line on screen
            x = lcx - width / 2
            for w in l:
                s = w["spr"]
                w["x"] = x - s["pad"]; w["y"] = y + capm - s["cap"] - s["pad"]          # bottom-aligned on the baseline
                x += s["w"] - 2 * s["pad"] + gap
            y += capm * (1 + lead * 0.5)

    @staticmethod
    def _sprite_scaled(s, sc):
        w, h = max(1, int(s["w"] * sc)), max(1, int(s["h"] * sc))
        return dict(pm=cv2.resize(s["pm"], (w, h), interpolation=cv2.INTER_AREA), A=cv2.resize(s["A"], (w, h), interpolation=cv2.INTER_AREA),
                    w=w, h=h, cap=s["cap"] * sc, pad=int(s["pad"] * sc))

    # ------------------------------------------------------------ per frame
    def phrase_at(self, T):
        return next((p for p in self.phrases if p["a"] <= T < p["b"]), None)

    def needs_mask(self, T):
        p = self.phrase_at(T)
        return p is not None and p["behind"]

    def apply_kinetic(self, out, T, mask):
        p = self.phrase_at(T)
        if p is None: return out
        OH, OW = out.shape[:2]
        pm = np.zeros((OH, OW, 3), np.float32); A = np.zeros((OH, OW), np.float32)
        fo = min(1.0, max(0.0, (p["b"] - T) / 0.12))
        for l in p["lines"]:
            for w in l:
                age = T - w["t"]
                if age < 0: continue
                e = _ease(age / 0.16); sc = 1 + 0.35 * (1 - e); al = min(1.0, age / 0.08) * fo
                s = w["spr"]; spm, sA = s["pm"], s["A"]
                ww, hh = s["w"], s["h"]
                if sc > 1.002:
                    ww, hh = int(s["w"] * sc), int(s["h"] * sc)
                    spm = cv2.resize(spm, (ww, hh)); sA = cv2.resize(sA, (ww, hh))
                x0 = int(round(w["x"] + s["w"] / 2 - ww / 2)); y0 = int(round(w["y"] + s["h"] / 2 - hh / 2))
                xa, ya, xb, yb = max(0, x0), max(0, y0), min(OW, x0 + ww), min(OH, y0 + hh)
                if xb <= xa or yb <= ya: continue
                sp = spm[ya - y0:yb - y0, xa - x0:xb - x0] * al; sa = sA[ya - y0:yb - y0, xa - x0:xb - x0] * al
                pm[ya:yb, xa:xb] = sp + pm[ya:yb, xa:xb] * (1 - sa[..., None])
                A[ya:yb, xa:xb] = sa + A[ya:yb, xa:xb] * (1 - sa)
        f = out.astype(np.float32)
        comp = f * (1 - A[..., None]) + pm
        if p["behind"] and mask is not None:
            m = mask[..., None]
            comp = comp * (1 - m) + f * m
        return np.clip(comp, 0, 255).astype(np.uint8)

    def floor_at(self, T):
        return next((fl for fl in self.floors if fl["a"] <= T < fl["b"]), None)

    def apply_floor(self, frame, T, mask_fn):
        fl = self.floor_at(T)
        if fl is None: return frame
        H, W = frame.shape[:2]
        if fl["cache"] is None or fl["cache"][0] != (W, H):
            f = ImageFont.truetype(self.font, 400)
            bb = f.getbbox(fl["text"]); tw, th = bb[2] - bb[0] + 80, bb[3] - bb[1] + 80
            m = Image.new("L", (tw, th), 0); ImageDraw.Draw(m).text((40 - bb[0], 40 - bb[1]), fl["text"], font=f, fill=255)
            m = m.filter(ImageFilter.GaussianBlur(1.2))
            src = np.float32([[0, 0], [tw, 0], [tw, th], [0, th]])
            dst = np.float32([[x * W, y * H] for x, y in fl["quad"]])
            M = cv2.getPerspectiveTransform(src, dst)
            warped = cv2.warpPerspective(np.asarray(m, np.float32) / 255.0, M, (W, H))
            ys, xs = np.nonzero(warped > 0.003)
            box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
            fl["cache"] = ((W, H), warped[box[1]:box[3], box[0]:box[2]], box)
        _, wA, (x0, y0, x1, y1) = fl["cache"]
        al = min(1.0, (T - fl["a"]) / 0.35) * min(1.0, max(0.0, (fl["b"] - T) / 0.25)) * fl.get("alpha", 0.85)
        A = wA * al
        if mask_fn is not None:
            m = mask_fn()
            if m is not None: A = A * (1 - m[y0:y1, x0:x1])
        col = np.array(fl.get("rgb", (245, 243, 238)), np.float32)[::-1]
        frame = frame.copy()
        reg = frame[y0:y1, x0:x1].astype(np.float32)
        frame[y0:y1, x0:x1] = np.clip(reg * (1 - A[..., None]) + col * A[..., None], 0, 255).astype(np.uint8)
        return frame

    def apply_zoomblur(self, out, T, span=0.11):
        c = next((c for c in self.cuts if abs(T - c) < span), None)
        if c is None: return out
        st = 1 - abs(T - c) / span
        OH, OW = out.shape[:2]
        acc = out.astype(np.float32); n = 6
        for i in range(1, n):
            sc = 1 + 0.045 * i * st
            M = np.float32([[sc, 0, (1 - sc) * OW / 2], [0, sc, (1 - sc) * OH / 2]])
            acc += cv2.warpAffine(out, M, (OW, OH), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        return np.clip(acc / n * (1 + 0.10 * st), 0, 255).astype(np.uint8)
