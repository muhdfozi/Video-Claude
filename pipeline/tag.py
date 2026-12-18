"""Tag sprite renderer — mirrors reference design, localised for Malaysia."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = "/usr/share/fonts/opentype/inter/"
SS = 3  # supersample

COLORS = {
    "lime":   (200, 242, 90),
    "yellow": (248, 224, 76),
    "salmon": (242, 131, 107),
    "cyan":   (94, 211, 232),
}


def font(w, px):
    name = {"bold": "Inter-Bold.otf", "semi": "Inter-SemiBold.otf", "xb": "Inter-ExtraBold.otf",
            "med": "Inter-Medium.otf"}[w]
    return ImageFont.truetype(FD + name, int(px * SS))


def make_tag(year, model, price, plate, color, scale=1.0):
    c = COLORS[color]
    s = SS * scale
    f_chip = font("bold", 22 * scale)
    f_model = font("semi", 25 * scale)
    f_price = font("xb", 44 * scale)
    f_lbl = font("bold", 13 * scale)
    f_plate = font("bold", 19 * scale)

    pad_x, pad_y = 16 * s, 12 * s
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))

    def tw(t, f):
        b = tmp.textbbox((0, 0), t, font=f)
        return b[2] - b[0], b
    chip_txt = f"≈ {year}"
    cw, _ = tw(chip_txt, f_chip)
    chip_w, chip_h = cw + 14 * s, 28 * s
    mw, _ = tw(model, f_model)
    row1_w = chip_w + 10 * s + mw
    pw, pb = tw(price, f_price)
    plw, _ = tw(plate or "", f_plate)
    plate_w, plate_h = (plw + 18 * s if plate else -12 * s), 28 * s
    lbl = "ANGGARAN PASARAN"
    lw, _ = tw(lbl, f_lbl)
    row3_w = plate_w + 12 * s + lw + 60 * s
    W = int(max(row1_w, pw, row3_w) + pad_x * 2 + 6 * s)
    H = int(pad_y + chip_h + 6 * s + 52 * s + 6 * s + plate_h + pad_y + 2 * s)

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cut = 16 * s
    poly = [(0, 0), (W - cut, 0), (W - 1, cut), (W - 1, H - 1), (0, H - 1)]
    # soft shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon(poly, fill=(0, 0, 0, 60))
    # body
    d.polygon(poly, fill=(10, 11, 15, 232), outline=(120, 124, 135, 150), width=max(1, int(1.2 * s)))
    # left accent bar
    d.rectangle([0, 0, 3.2 * s, H - 1], fill=c + (255,))

    x0, y = pad_x + 4 * s, pad_y
    # year chip
    d.rectangle([x0, y, x0 + chip_w, y + chip_h], fill=c + (255,))
    d.text((x0 + chip_w / 2, y + chip_h / 2 + 1 * s), chip_txt, font=f_chip, fill=(12, 12, 14, 255), anchor="mm")
    d.text((x0 + chip_w + 10 * s, y + chip_h / 2 + 1 * s), model, font=f_model, fill=(250, 250, 250, 255), anchor="lm")
    y += chip_h + 6 * s
    # price
    d.text((x0 - 2 * s, y + 26 * s), price, font=f_price, fill=c + (255,), anchor="lm")
    y += 52 * s + 6 * s
    # plate badge (Malaysian style: black plate, white letters, white rim)
    if plate:
        d.rounded_rectangle([x0, y, x0 + plate_w, y + plate_h], radius=4 * s, fill=(0, 0, 0, 255),
                            outline=(235, 235, 235, 255), width=int(1.6 * s))
        d.text((x0 + plate_w / 2, y + plate_h / 2 + 1 * s), plate, font=f_plate, fill=(255, 255, 255, 255), anchor="mm")
    d.text((x0 + plate_w + 12 * s, y + plate_h / 2 + 1 * s), lbl, font=f_lbl, fill=(165, 168, 178, 255), anchor="lm")
    # /// stripes
    sx = W - pad_x - 34 * s
    sy0, sy1 = y + plate_h - 2 * s, y + 4 * s
    for k, a in enumerate((70, 140, 230)):
        ox = sx + k * 10 * s
        d.line([(ox, sy0), (ox + 8 * s, sy1)], fill=c + (a,), width=int(3.2 * s))

    out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * s)), img)
    return out.resize((W // SS, H // SS), Image.LANCZOS)


if __name__ == "__main__":
    import sys
    bg = Image.new("RGBA", (1000, 600), (120, 130, 140, 255))
    t1 = make_tag("2019", "Perodua Myvi 1.5 AV", "RM38,000 – 44,000", "VKD 1234", "lime")
    t2 = make_tag("2012", "Honda City?", "RM18,000 – 24,000", "WTB 8821", "salmon")
    bg.alpha_composite(t1, (40, 40)); bg.alpha_composite(t2, (40, 260))
    bg.save(sys.argv[1])
