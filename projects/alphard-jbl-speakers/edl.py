"""Toyota Alphard Z 2025 (AGH40) JBL — "where are the 15 speakers?" explainer — POJI PADU, studio voice.
Raw (Drive "Raw Video", 4K 60p HLG, presenter on camera): IMG_2932 intro (AH30 JBL 17 speakers vs AGH40 15, "dekat
mana?"), IMG_2934 bahagian 1 (dashboard 1-5, driver door 6, passenger door 7), IMG_2941 bahagian 2 (rear doors 8-12),
IMG_2939 bahagian 3 (tailgate 13-15) + CTA. No maths in this video -> poji padu lowers, one comparison card and a
HUD counter ring that lights one segment per speaker as he counts.
Audio: the four clips concatenated (all48k.wav, offsets below) -> DeepFilterNet3 -> studio. "Assalamualaikum" dropped.
Whisper fixes: "Alphard AC" = Alphard AH30 (previous gen, to confirm), "bonnet belakang" = tailgate, "bayuk" = bio.
"""
R = "/home/user/drive_dl/Raw Video 16/"
W = "/home/user/work16/"
SOURCES = {"c32": R + "IMG_2932.MOV", "c34": R + "IMG_2934.MOV", "c41": R + "IMG_2941.MOV", "c39": R + "IMG_2939.MOV"}
O32, O34, O41, O39 = 0.0, 19.561333, 39.165333, 54.076
def A34(t): return O34 + t
def A41(t): return O41 + t
def A39(t): return O39 + t

THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "all48k_df.wav"
VOICE = "studio"
RENTAK = dict(bpm="auto")
GAP_MIN, GAP_PAD = 0.20, 0.05
GRAPHICS, KEYPOINTS = [], []

def seg(id, a0, a1, src, off, keys, why):
    return dict(id=id, a=(a0, a1), vsrc=src, v=a0 - off, keys=keys, why=why)
def K(a0, a1, s=1.08, s2=1.16, c=(0.5, 0.45)):
    return [(a0 - 0, s, *c), (a1, s2, *c)]

SEGMENTS = [
    seg("intro", 0.00, 18.50, "c32", O32, [(0.0, 1.05, 0.5, 0.45), (18.5, 1.18, 0.5, 0.45)], "Hook + AH30 17 vs AGH40 15 speakers, 'jom ikut saya'."),
    seg("b1", A34(0.00), A34(18.82), "c34", O34, [(0.0, 1.05, 0.5, 0.5), (18.82, 1.14, 0.5, 0.5)], "Bahagian 1: dashboard 1-5, driver door 6, passenger door 7."),
    seg("b2", A41(0.00), A41(13.86), "c41", O41, [(0.0, 1.05, 0.5, 0.5), (13.86, 1.14, 0.5, 0.5)], "Bahagian 2: rear doors 8-12."),
    seg("b3", A39(0.00), A39(18.62), "c39", O39, [(0.0, 1.05, 0.5, 0.5), (18.62, 1.14, 0.5, 0.5)], "Bahagian 3: tailgate 13-15 + CTA."),
]

F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [dict(win=(0.00, 4.06), font=F1, top="TOYOTA ALPHARD", main="*JBL*", bottom=790, width=880, top_scale=0.115,
               dim=0.40, enter="slam", exit=True)]

SPEAKERS = [A34(5.88), A34(6.76), A34(7.88), A34(9.02), A34(10.42), A34(13.20), A34(16.38),
            A41(8.18), A41(9.14), A41(10.08), A41(11.14), A41(12.66),
            A39(5.16), A39(5.88), A39(6.88)]

SHOWROOM = dict(
    cards=[
        dict(win=(9.22, 13.86), kicker="JBL premium sound", heading="BERAPA SPEAKER?", head_fs=110, ghost="JBL",
             items=[dict(kind="tiles", y=520, tiles=[(9.30, "Alphard AH30 (lama)", "17 speaker"), (9.60, "Alphard AGH40 (baru)", "15 speaker")]),
                    dict(kind="counter", at=10.26, to=15, prefix="", y=1150, fs=260, lab="Speaker JBL · AGH40", sub="varian JBL")]),
    ],
    huds=[dict(win=(A34(3.40), A39(12.80)), n=15, times=SPEAKERS, label="Speaker JBL")],
    lowers=[
        # intro
        dict(at=2.90, until=5.04, kicker="Alphard AH30 · JBL", big="*17* SPEAKER", fs=130),
        dict(at=5.06, until=9.20, kicker="Alphard AGH40", big="*15* SPEAKER JE", fs=120),
        dict(at=14.54, until=17.56, kicker="Persoalannya", big="DEKAT *MANA?*", fs=140, thump=True),
        dict(at=17.58, until=18.48, kicker="Jom", big="IKUT *SAYA*", fs=140),
        # bahagian 1
        dict(at=A34(0.00), until=A34(3.30), kicker="Bahagian 1", big="*DASHBOARD*", fs=130, thump=True),
        dict(at=A34(11.64), until=A34(14.66), kicker="Pintu", big="*DRIVER*", fs=140),
        dict(at=A34(14.68), until=A34(17.60), kicker="Pintu", big="*PASSENGER*", fs=130),
        dict(at=A34(17.68), until=A34(18.80), kicker="Itu baru", big="BAHAGIAN *1*", fs=130),
        # bahagian 2
        dict(at=A41(0.00), until=A41(3.20), kicker="Bahagian 2", big="PENUMPANG *BELAKANG*", fs=110, thump=True),
        dict(at=A41(3.26), until=A41(6.84), kicker="Pintu belakang", big="KIRI & *KANAN*", fs=130),
        # bahagian 3
        dict(at=A39(0.00), until=A39(4.36), kicker="Bahagian 3 · terakhir", big="PINTU *BUT*", fs=130, thump=True),
        dict(at=A39(7.46), until=A39(12.84), kicker="Semua speaker JBL", big="*15* SPEAKER", fs=140, thump=True),
        dict(at=A39(12.86), until=A39(18.60), kicker="Alphard Z 2025 · JBL", big="BERMINAT?", chips=[(A39(17.42), "TEKAN LINK", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/Raw Video 10/music2.mp4", start=1.52, lufs=-29, duck_db=8, fade_out=1.8)
