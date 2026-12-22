"""Toyota Alphard Z 2025 fully loaded (black, auction grade R, 3,653 km, Modelista) — POJI PADU, VLOG SANTAI version.
Segmen "Jujur Ataupun Tidak". No voiceover: the presenter's own sound from IMG_3328 (188 s, one walk-around take,
4K 60p HLG) -> DeepFilterNet3 (vo_df.wav) -> studio chain. Presenter shots = IMG_3328 at the same clock as the audio;
b-roll cutaways (IMG_3330..3364) keep his voice underneath. Flat Formula1 titles (user: no 3D for this one).
Auction sheet photo (Drive jpg): AGH40W, 2,500 cc, grade Z, grade R, 3,639 km at auction (meter now 3,653).
Cut: "masih sama juga, macam spec-spec yang lain..." filler (55.1-59.8), the "Saya akan tunjuk kan, fully loaded, ok,
Toyota teammate" false start (95.0-98.2, he repeats it) and the garbled "actual kereta nak pegang, nak panggil..." (156-159).
Numbers on screen = the presenter's own: jual RM270,000, market RM289,000 ke atas, jimat sekitar RM20-30 ribu.
Whisper fixes: "Side-Stack" = side step, "power-bolt" = power boot, "berbalut" = berbaloi, "Serbu/hadis" = serba/ada.
Order = his walk-around (vlog): hook -> fully loaded? -> harga -> kenapa murah? -> luar -> dalam -> depan -> belakang
-> jawapan grade R + auction report -> berbaloi -> CTA. Times = IMG_3328 seconds.
"""
R = "/home/user/drive_dl/vlog/raw/"
W = "/home/user/work_alp/"
SOURCES = {f"b{n % 100:02d}": R + f"IMG_{n}.MOV" for n in
           [3330, 3331, 3333, 3334, 3336, 3337, 3338, 3339, 3340, 3341, 3342, 3343, 3360, 3361, 3363, 3364]}
SOURCES.update({"m": R + "IMG_3328.MOV"})
THEME = "showroom"
ACCENT = "E6C07B"
AUDIO = W + "vo_df.wav"
VOICE = "studio"
VAD_DB = -42
PAUSE_MIN = 0.30               # vlog santai: keep a little breathing room
GRAPHICS, KEYPOINTS = [], []
CC = (0.5, 0.5)
P = (0.40, 0.50)               # presenter framing in IMG_3328 (he stands at x 0.15-0.40)


def K(v, s=1.06, c=CC, s2=None, d=4.0):
    return [(v, s, *c)] + ([(v + d, s2, *c)] if s2 else [])


def seg(id, a0, a1, src, v, keys, why, **kw):
    return dict(id=id, a=(a0, a1), vsrc=src, v=v, keys=keys, why=why, **kw)


def talk(id, a0, a1, why, s=1.10, s2=1.16, c=P):
    """Presenter on camera: video = same clip and time as the audio."""
    return seg(id, a0, a1, "m", a0, K(a0, s, c, s2, max(1.0, a1 - a0)), why)


def walk(id, a0, a1, why):
    """Hand-held walk-around part of IMG_3328 (framing moves): gentle centred push."""
    return talk(id, a0, a1, why, 1.04, 1.09, CC)


def b(id, a0, a1, src, v, why, c=CC):
    return seg(id, a0, a1, src, v, K(v, 1.05, c, 1.12, a1 - a0), why)


CARD = "m"
SEGMENTS = [
    # hook
    talk("hookA", 1.60, 4.70, "'Kembali kita dalam segmen Jujur Ataupun Tidak' — title behind the presenter."),
    talk("hookB", 4.70, 9.50, "'Toyota Alphard Z fully loaded tahun 2025' — car title behind him."),
    talk("soalan", 10.60, 18.55, "'Apa maksud fully loaded? ... serba lengkap'.", 1.14, 1.22),
    b("flMod", 18.55, 20.10, "b31", 0.3, "Fully loaded = Modelista (front 3/4)."),
    b("flJbl", 20.10, 20.85, "b40", 0.3, "JBL (dashboard speaker)."),
    b("flMoon", 20.85, 21.45, "b43", 0.5, "Moonroof / roof (cabin from the back)."),
    b("flStep", 21.45, 23.00, "b61", 0.3, "Side step (red carpet + step)."),
    talk("itu", 23.00, 29.90, "'Itu fully loaded ok, tapi unit belakang saya ni ... kita nak jual pada harga'."),
    seg("harga", 29.90, 38.75, CARD, 0.0, K(0.0), "Card: RM270,000 vs market RM289,000 ke atas."),
    talk("murah", 38.75, 44.45, "'Jauh lebih murah, kenapa murah? Tengok sampai habis' — the open loop.", 1.14, 1.22),
    # exterior
    walk("serba", 44.50, 51.50, "'Serba lengkap ... Modelista bodykit bahagian depan' (he shows the front)."),
    b("modTepi", 51.50, 52.60, "b64", 0.2, "Modelista side."),
    b("modBlk", 52.60, 53.55, "b42", 0.3, "Modelista rear."),
    walk("rim", 53.58, 55.10, "'Sport rim' over his wheel shot."),
    walk("tayar", 59.84, 64.40, "Tyres 75-80% (filler 55.1-59.8 dropped)."),
    # interior
    walk("dalam", 64.76, 72.80, "'Dalaman ... kapet FL5, aku tak tahulah owner ni, mungkin dia ada FL5 juga'."),
    b("kapet", 72.80, 74.90, "b60", 0.2, "Red carpet close (b-roll)."),
    walk("kapet2", 74.90, 80.20, "'kapet warna merah ... ada side step'."),
    b("pilot", 80.20, 81.65, "b34", 0.3, "Pilot seats."),
    walk("moon", 81.65, 82.58, "Moonroof (his shot)."),
    b("roofmon", 82.58, 83.40, "b43", 1.2, "Roof monitor."),
    walk("jbl", 83.42, 90.70, "JBL, 15 speakers."),
    # front
    walk("depan", 91.22, 93.30, "'Bahagian depan, jom saya tunjuk'."),
    walk("teammate", 98.24, 100.00, "Toyota Teammate (false start 95.0-98.2 dropped)."),
    b("meter", 100.00, 101.75, "b36", 0.0, "Meter 3,653 km."),
    walk("auction", 101.75, 104.70, "'Auction report saya akan bagi, kejap lagi saya beritahu'."),
    walk("parking", 105.32, 106.90, "Parking assist (screen)."),
    b("cam360", 106.90, 108.25, "b39", 0.5, "360 camera on the screen."),
    b("hud", 108.25, 109.45, "b37", 0.0, "Head-up display projector."),
    walk("jblspk", 109.45, 110.56, "'JBL speaker'."),
    b("dash", 110.56, 113.40, "b40", 0.0, "Dashboard JBL speaker ('nampak tu')."),
    walk("mirror", 113.44, 115.85, "Digital inner mirror (his shot)."),
    b("mirror2", 115.85, 117.50, "b38", 0.2, "Digital inner mirror close."),
    # rear
    b("blk", 118.64, 120.40, "b41", 0.3, "'Bahagian belakang' (rear 3/4)."),
    walk("boot", 120.40, 128.40, "'Takkan murah tak ada power boot ... tak nak buka semua, buang masa'."),
    # the answer
    talk("kenapa", 129.88, 131.60, "'Kenapa unit ni murah?'", 1.14, 1.20),
    talk("gradeR", 131.68, 135.95, "'Disebabkan kereta ni datang dengan grade R'.", 1.14, 1.24),
    talk("consider", 137.14, 141.95, "'Korang kena consider, tengok berbaloi ataupun tidak'."),
    seg("report", 142.50, 152.40, CARD, 0.0, K(0.0), "Card: auction report photo, grade R = front left fender."),
    walk("sini", 152.42, 155.45, "'Dekat bahagian sini, jadi kalau korang nak tengok kereta' (points at the fender)."),
    walk("silakan", 159.46, 160.52, "'Boleh, silakan' (garbled 156-159 dropped)."),
    b("fender", 160.52, 162.60, "b63", 0.2, "Front fender close."),
    talk("jepun", 162.66, 166.90, "'Orang Jepun yang buat sebelum dijual ke dealer Malaysia'.", 1.08, 1.14, CC),
    talk("baloi", 167.10, 170.70, "'Kalau berminat, memang sangat berbaloi'.", 1.08, 1.14, CC),
    talk("jimat", 170.74, 176.80, "'Walaupun R, jimat sekitar 20-30 ribu'.", 1.12, 1.20, CC),
    talk("mile", 176.88, 180.95, "'Grade R tapi mileage 3 ribu lebih sahaja'.", 1.08, 1.14, CC),
    b("serba2", 181.12, 183.95, "b30", 0.0, "'Serba lengkap, ada side step, body kit' (front hero)."),
    talk("cta", 184.30, 187.10, "CTA on camera + salam.", 1.12, 1.06, CC),
]

FRONT, CABIN, AUCTION = W + "still_front.png", W + "still_cabin.png", W + "auction.jpg"
F1 = "/home/user/fonts_dl/f1/Formula1-Bold.ttf"
MASK_MODEL = "birefnet-general-lite"
BEHIND = [
    dict(win=(1.60, 4.70), font=F1, top="SEGMEN", main="JUJUR*?*", bottom=760, width=900, top_scale=0.30, dim=0.40, enter="slam", exit=False),
    dict(win=(4.70, 9.50), font=F1, top="TOYOTA · FULLY LOADED 2025", main="ALPHARD *Z*", bottom=760, width=1000, top_scale=0.24, dim=0.40, enter="settle", exit=True),
]

SHOWROOM = dict(
    cards=[
        dict(win=(29.90, 38.75), kicker="Toyota Alphard Z 2025 · fully loaded", heading="HARGA", head_fs=130, ghost="MURAH",
             photo=FRONT, box=(90, 470, 900, 620),
             items=[dict(kind="counter", at=30.90, to=270000, y=1330, fs=170, lab="Harga jual kita"),
                    dict(kind="chip", at=33.72, text="HARGA MARKET", y=1560, fs=30),
                    dict(kind="chip", at=36.08, text="RM289,000 KE ATAS", y=1640, solid=True)],
             footer="Alphard Z 2025 · grade R · 3,653 km · Modelista · JBL"),
        dict(win=(142.50, 152.40), kicker="Jujur · ini auction report dia", heading="AUCTION *REPORT*", head_fs=110, ghost="GRADE R",
             photo=AUCTION, box=(70, 470, 940, 601),
             items=[dict(kind="chip", at=143.14, text="GRADE R", y=1200, fs=46, solid=True),
                    dict(kind="text", at=147.28, text="Sebab grade R:", y=1330, fs=44),
                    dict(kind="text", at=149.06, text="FENDER DEPAN · KIRI", y=1420, fs=72, bold=True, accent=True),
                    dict(kind="chip", at=150.20, text="DIBAIKI DI JEPUN · SEBELUM MASUK MALAYSIA", y=1560, fs=28)],
             footer="AGH40W · 2,500 cc · grade Z · 3,639 km masa auction"),
    ],
    lowers=[
        # hook
        dict(at=7.86, until=9.48, kicker="Toyota Alphard Z · 2025", big="FULLY *LOADED*", fs=140),
        dict(at=10.72, until=18.53, kicker="Korang tahu tak?", big="FULLY LOADED *TU APA?*", fs=110, thump=True),
        dict(at=18.60, until=20.08, kicker="Fully loaded · 01", big="*MODELISTA*", fs=140),
        dict(at=20.16, until=20.83, kicker="02", big="*JBL*", fs=160),
        dict(at=20.90, until=21.43, kicker="03", big="*MOONROOF*", fs=140),
        dict(at=21.48, until=22.98, kicker="04", big="SIDE *STEP*", fs=140),
        dict(at=38.78, until=44.43, kicker="Ada sebab dia · tengok sampai habis", big="KENAPA *MURAH?*", fs=130, thump=True),
        # exterior
        dict(at=45.12, until=48.60, kicker="Unit ni", big="SERBA *LENGKAP*", fs=130),
        dict(at=48.66, until=51.48, kicker="Body kit · depan", big="*MODELISTA*", fs=140),
        dict(at=51.54, until=52.58, kicker="Modelista", big="*TEPI*", fs=140),
        dict(at=52.62, until=53.53, kicker="Modelista", big="*BELAKANG*", fs=140),
        dict(at=53.58, until=55.08, kicker="Rim", big="SPORT *RIM*", fs=140),
        dict(at=60.10, until=64.38, kicker="Bunga tayar", big="*75–80%*", fs=150),
        # interior
        dict(at=68.42, until=76.78, kicker="Dalaman · ala Civic FL5", big="KARPET *MERAH*", fs=130),
        dict(at=78.60, until=80.18, kicker="Masuk senang", big="SIDE *STEP*", fs=140),
        dict(at=80.26, until=81.63, kicker="Kerusi", big="PILOT *SEAT*", fs=140),
        dict(at=81.68, until=82.56, kicker="Bumbung", big="*MOONROOF*", fs=140),
        dict(at=82.60, until=83.38, kicker="Penumpang belakang", big="ROOF *MONITOR*", fs=130),
        dict(at=85.38, until=90.68, kicker="JBL premium sound", big="*15* SPEAKER", fs=150),
        # front
        dict(at=98.24, until=99.98, kicker="Toyota", big="*TEAMMATE*", fs=140),
        dict(at=100.00, until=104.68, kicker="Mileage", odometer=3653, suffix="KM", keep=True),
        dict(at=105.62, until=106.88, kicker="Bantuan", big="PARKING *ASSIST*", fs=120),
        dict(at=106.94, until=108.23, kicker="Kamera", big="*360°*", fs=160),
        dict(at=108.28, until=109.43, kicker="Paparan", big="HEAD-UP *DISPLAY*", fs=110),
        dict(at=109.64, until=113.38, kicker="Dashboard pun ada", big="*JBL* SPEAKER", fs=130),
        dict(at=113.44, until=117.48, kicker="Cermin", big="DIGITAL *INNER MIRROR*", fs=100),
        # rear
        dict(at=122.66, until=128.38, kicker="Belakang", big="POWER *BOOT*", fs=140),
        # the answer
        dict(at=129.88, until=131.58, kicker="Jawapan", big="KENAPA *MURAH?*", fs=130, thump=True),
        dict(at=133.58, until=135.93, kicker="Sebab kereta ni datang dengan", big="GRADE *R*", fs=170),
        dict(at=137.14, until=141.93, kicker="Grade R · korang consider", big="BERBALOI *KE TIDAK?*", fs=120),
        dict(at=162.66, until=166.88, kicker="Dibaiki sebelum masuk Malaysia", big="ORANG *JEPUN* BUAT", fs=120),
        dict(at=169.92, until=170.68, kicker="Kalau berminat", big="SANGAT *BERBALOI*", fs=130),
        dict(at=172.72, until=176.78, kicker="Walaupun grade R · boleh jimat", big="RM*20–30* RIBU", fs=140),
        dict(at=177.36, until=180.93, kicker="Grade R · tapi mileage", big="*3,653* KM", fs=150),
        dict(at=181.12, until=183.93, kicker="Fully loaded", big="SERBA *LENGKAP*", fs=130),
        # CTA
        dict(at=184.30, until=187.08, kicker="Toyota Alphard Z · grade R", big="BERMINAT?",
             chips=[(185.52, "TEKAN LINK DI BAWAH", True)], thump=True),
    ],
)

MUSIC = dict(file="/home/user/drive_dl/mx5/music.mp4", start=1.0, lufs=-29, duck_db=8, fade_out=1.8)

# ---------------------------------------------------------------- sound design (user's SFX pack -> /home/user/work_mx5/sfx_pp)
SFX_GAIN = dict(whoosh=0.16, thump=0.30, pop=0.20, click=0.20, riser=0.15, ding=0.18)
SFX_LEAD = dict(swish=0.10, swoosh2=0.01, whoosh2=0.31, shortwhoosh=0.28, dreamy=0.30, flashwhoosh=0.29,
                granular=0.14, chargeswoosh=0.21, lens=0.36, inertia=1.01, metalriser=1.69, riserpre=1.05,
                thunder=0.28, scroll=0.0, glitch=0.03, shutter=0.07, camflash=0.18, digital=0.01, notif=0.02)
_SPECIAL = {
    1.60: [("thunder", 0.18)],                                   # hook impact
    10.60: [("granular", 0.22)],                                 # "fully loaded tu apa?"
    38.75: [("chargeswoosh", 0.20)],                             # kenapa murah? (open loop)
    44.50: [("dreamy", 0.24), ("camflash", 0.14)],               # exterior
    53.58: [("lens", 0.24)],                                     # rim
    64.76: [("flashwhoosh", 0.24)],                              # interior
    91.22: [("swoosh2", 0.20)],                                  # front
    106.90: [("digital", 0.20)],                                 # 360 camera
    108.25: [("notif", 0.18)],                                   # HUD
    118.64: [("whoosh2", 0.18)],                                 # rear
    129.88: [("inertia", 0.22)],                                 # the answer
    184.30: [("swish", 0.18)],                                   # CTA
}
_ROT = [("whoosh", 0.14), ("swish", 0.20), ("swoosh2", 0.13), ("whoosh2", 0.16)]
SFX_EVENTS = []
for _i, _s in enumerate(SEGMENTS[1:], 1):
    _a = _s["a"][0]
    if _a in _SPECIAL:
        SFX_EVENTS += [(_a, n, g) for n, g in _SPECIAL[_a]]
    elif not _s["why"].startswith("Card") and _s["vsrc"] != "m":   # b-roll cutaways get a whoosh; jump cuts stay dry
        n, g = _ROT[_i % len(_ROT)]
        SFX_EVENTS.append((_a, n, g))
SFX_EVENTS += [(1.60, "thunder", 0.18),
               (100.00, "scroll", 0.16),                         # odometer rolls
               (134.10, "riserpre", 0.16),                       # build into "grade R"
               (135.14, "glitch", 0.16),                         # GRADE R
               (143.14, "shutter", 0.20),                        # auction report snap
               (149.06, "ding", 0.16),                           # fender depan kiri
               (172.72, "cash", 0.16)]                           # jimat 20-30 ribu
SFX_EVENTS = list(dict.fromkeys(SFX_EVENTS))
