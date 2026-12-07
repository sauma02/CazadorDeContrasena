"""Genera los assets locales del juego sin dependencias externas de arte."""
from pathlib import Path
import math
import random
import struct
import wave
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SPRITES = ROOT / "assets" / "sprites"
SCENES = ROOT / "assets" / "scenes"
AUDIO = ROOT / "assets" / "audio"
for folder in (SPRITES, SCENES, AUDIO):
    folder.mkdir(parents=True, exist_ok=True)

PALETTE = {
    "ink": (9, 8, 16, 255), "stone": (35, 32, 44, 255), "stone2": (54, 48, 63, 255),
    "purple": (77, 50, 91, 255), "blood": (130, 26, 42, 255), "gold": (177, 136, 57, 255),
    "wood": (78, 43, 38, 255), "wood2": (119, 65, 45, 255), "iron": (95, 98, 116, 255),
    "bone": (210, 190, 150, 255), "skin": (166, 104, 82, 255), "coat": (30, 31, 45, 255),
}


def pixel_canvas(w=64, h=64):
    return Image.new("RGBA", (w, h), PALETTE["ink"])


def save(img, path, scale=4):
    img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST).save(path)


def chest(kind, state="closed"):
    im = pixel_canvas(); d = ImageDraw.Draw(im)
    x, y, w, h = 8, 29, 48, 25
    rare = {"Común": "wood2", "Raro": "purple", "Legendario": "gold", "Maldito": "blood"}[kind]
    d.rectangle((x+2, y+5, x+w-3, y+h), fill=PALETTE["stone"], outline=PALETTE["ink"], width=2)
    if state == "open":
        d.polygon([(x+2, y+5), (x+8, y-8), (x+w-8, y-8), (x+w-3, y+5)], fill=PALETTE[rare], outline=PALETTE["ink"])
        d.rectangle((x+6, y+10, x+w-7, y+h-3), fill=PALETTE["ink"], outline=PALETTE[rare])
    elif state == "attack":
        d.polygon([(x+2, y+5), (x-4, y-2), (x+16, y+2), (x+w-6, y-4), (x+w-3, y+5)], fill=PALETTE[rare], outline=PALETTE["ink"])
        d.polygon([(x+13, y+20), (x+21, y+14), (x+29, y+21), (x+37, y+14), (x+42, y+21)], fill=PALETTE["bone"])
    else:
        d.rectangle((x+3, y, x+w-4, y+12), fill=PALETTE[rare], outline=PALETTE["ink"], width=2)
    d.rectangle((x+5, y+13, x+w-6, y+h-4), fill=PALETTE["wood"], outline=PALETTE["ink"])
    d.rectangle((x+8, y+16, x+w-9, y+19), fill=PALETTE[rare])
    d.rectangle((x+w//2-3, y+11, x+w//2+3, y+20), fill=PALETTE["gold"])
    if kind == "Maldito":
        for pts in [[(15,31),(20,24),(23,31)], [(38,39),(45,32),(43,42)]]: d.line(pts, fill=PALETTE["bone"], width=2)
    return im


def abelardo(scene):
    im = pixel_canvas(128, 96); d = ImageDraw.Draw(im)
    # Retrato caricaturesco pixelado, usado como asset paródico de escena.
    d.rectangle((0, 0, 127, 95), fill=PALETTE["stone"])
    for i in range(0, 128, 16): d.line((i, 0, i+8, 95), fill=PALETTE["stone2"], width=1)
    d.ellipse((44, 13, 84, 54), fill=PALETTE["skin"], outline=PALETTE["ink"], width=3)
    d.rectangle((39, 9, 89, 22), fill=PALETTE["coat"]); d.rectangle((48, 5, 81, 13), fill=PALETTE["coat"])
    d.rectangle((52, 29, 57, 34), fill=PALETTE["ink"]); d.rectangle((70, 29, 75, 34), fill=PALETTE["ink"])
    d.rectangle((57, 42, 71, 47), fill=PALETTE["blood"])
    d.polygon([(39, 53), (89, 53), (106, 95), (22, 95)], fill=PALETTE["coat"], outline=PALETTE["ink"])
    d.rectangle((55, 57, 72, 85), fill=PALETTE["bone"]); d.line((63, 58, 63, 88), fill=PALETTE["blood"], width=2)
    return im


def dungeon():
    im = Image.new("RGBA", (320, 180), PALETTE["ink"]); d = ImageDraw.Draw(im)
    for y in range(0, 180, 20):
        for x in range((y // 20 % 2) * 20 - 20, 320, 40):
            d.rectangle((x+2, y+2, x+36, y+17), fill=PALETTE["stone"], outline=PALETTE["stone2"])
    d.rectangle((0, 142, 319, 179), fill=(17, 15, 25, 255))
    for x in (38, 282):
        d.rectangle((x, 26, x+9, 143), fill=PALETTE["iron"])
        for y in range(34, 144, 24): d.rectangle((x-8, y, x+18, y+4), fill=PALETTE["iron"])
    for cx in (75, 246):
        d.rectangle((cx, 39, cx+4, 70), fill=PALETTE["wood"]); d.rectangle((cx-7, 35, cx+11, 44), fill=PALETTE["blood"])
        d.ellipse((cx-12, 24, cx+16, 51), fill=(121, 56, 34, 90))
    return im


def game_over():
    im = dungeon(); d = ImageDraw.Draw(im)
    d.rectangle((18, 20, 302, 130), fill=(13, 10, 20, 235), outline=PALETTE["blood"], width=3)
    d.rectangle((55, 63, 265, 102), fill=PALETTE["blood"])
    d.polygon([(160, 36), (169, 55), (191, 56), (174, 69), (180, 90), (160, 77), (140, 90), (146, 69), (129, 56), (151, 55)], fill=PALETTE["gold"])
    return im


def tone(path, freqs, duration=0.22, volume=0.24):
    rate = 22050; n = int(rate * duration)
    with wave.open(str(path), "w") as out:
        out.setnchannels(1); out.setsampwidth(2); out.setframerate(rate)
        frames = bytearray()
        for i in range(n):
            t = i / rate; env = min(1, i / 500, (n-i) / 1200)
            val = sum(math.sin(2 * math.pi * f * t) for f in freqs) / len(freqs)
            frames += struct.pack("<h", int(32767 * volume * env * val))
        out.writeframes(frames)

for kind in ("Común", "Raro", "Legendario", "Maldito"):
    for state in ("closed", "attack", "open"):
        save(chest(kind, state), SPRITES / f"cofre_{kind.lower()}_{state}.png")
for name, im in (("abelardo_screamer", abelardo("screamer")), ("abelardo_arresto", abelardo("arresto")), ("abelardo_bomba", abelardo("bomba"))): save(im, SCENES / f"{name}.png", 4)
save(dungeon(), SCENES / "mazmorra.png", 4)
save(game_over(), SCENES / "game_over.png", 4)
for name, freqs, dur in (("cofre_comun", [330, 440], .22), ("cofre_raro", [440, 660], .28), ("cofre_legendario", [523, 784, 1046], .42), ("cofre_maldito", [90, 130], .35), ("screamer", [110, 880], .55), ("arresto", [180, 240], .5), ("bomba", [70, 420], .7), ("game_over", [220, 110], .8)):
    tone(AUDIO / f"{name}.wav", freqs, dur)
print(f"Assets generados en {ROOT / 'assets'}")
