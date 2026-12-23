"""5-second vertical cartoon preview in the style of the reference Shorts.
Pillow draws every frame, ffmpeg encodes. Edit WORDS / COLORS below, then re-run.
Env: WIDTH (default 1080, height is 16:9 vertical), OUT (default preview.mp4)."""
import math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W = int(os.environ.get("WIDTH", 1080)); W -= W % 2
H = (W * 16 // 9) // 2 * 2
OUT = os.environ.get("OUT", "preview.mp4")
FPS, DUR = 30, 5
N = FPS * DUR
WORDS = ["He", "wakes", "up", "slowly,", "and", "the", "cat", "is", "staring."]

CW, CH = 1296, 2304          # design canvas = 1080x1920 plus 20% margin for the camera push-in
INK = (20, 18, 30)

def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "arialbd.ttf"):
        try: return ImageFont.truetype(p, size)
        except OSError: pass
    return ImageFont.load_default()

def background():
    im = Image.new("RGB", (CW, CH), (246, 196, 72))
    d = ImageDraw.Draw(im)
    for y in range(0, 1500, 6):                       # warm wall gradient
        t = y / 1500
        d.rectangle([0, y, CW, y + 6], fill=(int(250 - 30 * t), int(205 - 45 * t), int(80 + 10 * t)))
    d.rectangle([0, 1380, CW, 1420], fill=(200, 120, 60))          # skirting
    # checkered floor with growing rows (cheap perspective)
    y, row = 1420, 0
    while y < CH:
        h = 70 + row * 22
        tile = 150 + row * 30
        for i, x in enumerate(range(-tile, CW + tile, tile)):
            c = (60, 170, 170) if (i + row) % 2 == 0 else (240, 240, 230)
            d.rectangle([x, y, x + tile, y + h], fill=c)
        y += h; row += 1
    # night window with moon
    d.rectangle([130, 280, 560, 820], fill=(26, 34, 84), outline=(120, 70, 40), width=26)
    d.ellipse([380, 360, 470, 450], fill=(250, 245, 200))
    for sx, sy in ((200, 380), (260, 500), (330, 640), (470, 700)):
        d.ellipse([sx, sy, sx + 10, sy + 10], fill=(255, 255, 255))
    d.line([345, 280, 345, 820], fill=(120, 70, 40), width=18)
    d.line([130, 550, 560, 550], fill=(120, 70, 40), width=18)
    # picture frames + lamp
    d.rectangle([760, 300, 960, 500], fill=(90, 160, 200), outline=(140, 80, 40), width=14)
    d.rectangle([1010, 340, 1170, 480], fill=(230, 120, 90), outline=(140, 80, 40), width=14)
    d.line([1050, 880, 1050, 1380], fill=INK, width=14)
    d.polygon([(960, 880), (1140, 880), (1100, 740), (1000, 740)], fill=(250, 240, 180))
    # couch
    d.rounded_rectangle([760, 1180, 1290, 1620], 70, fill=(150, 40, 50), outline=INK, width=10)
    d.rounded_rectangle([760, 1020, 1290, 1300], 60, fill=(120, 30, 42), outline=INK, width=10)
    d.rounded_rectangle([760, 1380, 1290, 1470], 40, fill=(170, 55, 62))
    return im

def character(d, t):
    bob = math.sin(t * 2 * math.pi * 0.8) * 8
    cx, top = 430, 1020 + bob
    d.line([cx - 30, top + 560, cx - 70, 1780], fill=INK, width=16)   # legs
    d.line([cx + 30, top + 560, cx + 70, 1780], fill=INK, width=16)
    d.ellipse([cx - 110, 1770, cx - 20, 1810], fill=INK); d.ellipse([cx + 20, 1770, cx + 110, 1810], fill=INK)
    d.rounded_rectangle([cx - 85, top + 290, cx + 85, top + 590], 40, fill=(60, 150, 100), outline=INK, width=10)  # shirt
    wave = math.sin(t * 2 * math.pi * 1.1) * 25
    d.line([cx - 85, top + 330, cx - 190, top + 470 + wave], fill=INK, width=14)  # arms
    d.line([cx + 85, top + 330, cx + 190, top + 460 - wave], fill=INK, width=14)
    d.ellipse([cx - 150, top, cx + 150, top + 300], fill=(252, 250, 246), outline=INK, width=10)  # head
    blink = (int(t * 10) % 14 == 0)
    for ex in (-55, 55):                                          # sleepy half-lidded eyes
        d.ellipse([cx + ex - 20, top + 130, cx + ex + 20, top + 170], fill=INK)
        d.rectangle([cx + ex - 24, top + 120, cx + ex + 24, top + (162 if blink else 140)], fill=(252, 250, 246))
        d.line([cx + ex - 26, top + 140, cx + ex + 26, top + 140], fill=INK, width=8)
    d.line([cx - 35, top + 225, cx + 35, top + 222], fill=INK, width=8)  # mouth

def cat(d, t):
    sway = math.sin(t * 2 * math.pi * 1.4) * 30
    x, y = 960, 1255
    d.line([x + 120, y + 60, x + 210, y + 10 + sway, x + 250, y - 90 + sway], fill=(235, 130, 40), width=26)  # tail
    d.ellipse([x - 130, y, x + 150, y + 190], fill=(240, 140, 50), outline=INK, width=8)           # body
    d.ellipse([x - 150, y - 150, x + 20, y + 20], fill=(240, 140, 50), outline=INK, width=8)       # head
    d.polygon([(x - 150, y - 90), (x - 140, y - 200), (x - 85, y - 140)], fill=(240, 140, 50), outline=INK)
    d.polygon([(x + 20, y - 90), (x + 10, y - 200), (x - 45, y - 140)], fill=(240, 140, 50), outline=INK)
    for ex in (-100, -35):
        d.ellipse([x + ex - 18, y - 100, x + ex + 18, y - 55], fill=(150, 220, 90), outline=INK, width=4)
        d.ellipse([x + ex - 5, y - 95, x + ex + 5, y - 62], fill=INK)
    for sy in (40, 85, 130):
        d.line([x - 60, y + sy, x - 20, y + sy + 10], fill=(200, 90, 30), width=10)

def vignette():
    ys, xs = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xs - W / 2) / (W / 2)) ** 2 + ((ys - H / 2) / (H / 2)) ** 2) / 1.41
    m = np.clip(1 - 0.75 * r ** 2.2, 0.25, 1)[..., None]
    tint = np.array([0.80, 0.85, 1.12])                           # cool blue edges like the references
    return m * (1 - (1 - m) * (1 - tint) * 2.0)

def caption(frame, t):
    idx = min(int(t / DUR * len(WORDS)), len(WORDS) - 1)
    d = ImageDraw.Draw(frame)
    f = font(int(W * 0.105))
    w = d.textlength(WORDS[idx], font=f)
    d.text(((W - w) / 2, H * 0.66), WORDS[idx], font=f, fill="white", stroke_width=max(4, W // 120), stroke_fill=(0, 0, 0))

def main():
    bg, vg = background(), vignette()
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(N):
        t = i / FPS
        z = 1.0 + 0.12 * (t / DUR)                                # slow camera push-in
        scene = bg.copy(); d = ImageDraw.Draw(scene)
        cat(d, t); character(d, t)
        cw, ch = 1080 / z, 1920 / z
        x0, y0 = CW / 2 - cw / 2, CH / 2 - ch / 2 + 40
        frame = scene.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        caption(frame, t)
        arr = (np.asarray(frame, dtype=np.float32) * vg).clip(0, 255).astype(np.uint8)
        enc.stdin.write(arr.tobytes())
    enc.stdin.close(); enc.wait()
    print("wrote", OUT)

if __name__ == "__main__":
    main()
