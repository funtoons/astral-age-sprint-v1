#!/usr/bin/env python3
"""Astral Age Sprint — procedural pilot video generator.

Everything is original and generated here: nebula skies, chrome geometry,
glowing sigils, a hooded traveller, and a synth-pad soundtrack. No borrowed
clips, art, music, logos or characters. Deterministic: same inputs always
produce the same frames, audio and (with fixed ffmpeg flags) the same MP4.

Output: video.mp4 (720x1280, 60 s, 30 fps, H.264 + AAC) and keyframes.jpg
(the 8-still sheet the judge sees, made with the exact commands in RULES).
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 720, 1280
FPS = 30
DUR = 60
NFRAMES = FPS * DUR
SEED = 7
OUT = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(OUT, "frames")
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

rng = np.random.default_rng(SEED)

# ---------------------------------------------------------------- nebula base
def make_nebula():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32)
    # deep-space vertical gradient: indigo top -> violet -> magenta bottom
    top = np.array([10, 6, 42], np.float32)
    mid = np.array([38, 10, 78], np.float32)
    bot = np.array([74, 16, 74], np.float32)
    f = (yy / H)[:, :, None]
    img += top * (1 - f) ** 2 + mid * 2 * f * (1 - f) + bot * f * f
    blobs = [
        # (cx, cy, radius, colour)
        (180, 260, 260, (150, 60, 200)),
        (540, 420, 300, (40, 120, 220)),
        (360, 760, 340, (220, 60, 160)),
        (120, 1020, 280, (30, 160, 190)),
        (600, 1080, 300, (200, 90, 60)),
        (360, 180, 200, (90, 200, 230)),
    ]
    for cx, cy, r, col in blobs:
        d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)
        g = np.exp(-d2 * 2.2)[:, :, None]
        img += g * np.array(col, np.float32) * 0.55
    # fine dust streaks
    for _ in range(26):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(30, 90)
        d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)
        col = rng.uniform(60, 160)
        img += np.exp(-d2 * 3.0)[:, :, None] * col * 0.25
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")

NEBULA = make_nebula()

# ------------------------------------------------------------------- stars
STARS = []
for _ in range(320):
    STARS.append((
        float(rng.uniform(0, W)), float(rng.uniform(0, H)),
        float(rng.uniform(0.6, 2.6)), float(rng.uniform(0, 6.28)),
        float(rng.uniform(0.5, 2.2)),
        (255, 255, 255) if rng.random() < 0.7 else
        (170, 220, 255) if rng.random() < 0.5 else (255, 200, 230),
    ))

def draw_stars(layer, t):
    d = ImageDraw.Draw(layer)
    for x, y, r, ph, sp, col in STARS:
        b = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * sp + ph))
        a = int(255 * b)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
        if r > 2.0:  # cross sparkle on the big ones
            d.line([x - r * 2.4, y, x + r * 2.4, y], fill=col + (a // 2,), width=1)
            d.line([x, y - r * 2.4, x, y + r * 2.4], fill=col + (a // 2,), width=1)

# ------------------------------------------------------------- the traveller
def draw_traveller(d, cx, cy, s, t, staff=True, glow=(120, 220, 255)):
    """Hooded traveller silhouette, original design: deep-violet cloak,
    cyan rim light, hood shadowing the face, glowing star orb on a staff."""
    # glow halo behind the figure
    for rr, al in ((150, 26), (110, 40), (75, 60)):
        d.ellipse([cx - rr * s, cy - rr * s * 1.25, cx + rr * s, cy + rr * s * 1.25],
                  fill=glow + (al,))
    # cloak: flowing robe
    sway = math.sin(t * 0.9) * 6 * s
    cloak = [
        (cx - 52 * s + sway, cy + 150 * s),
        (cx - 44 * s, cy + 20 * s),
        (cx - 30 * s, cy - 78 * s),
        (cx, cy - 96 * s),
        (cx + 30 * s, cy - 78 * s),
        (cx + 44 * s, cy + 20 * s),
        (cx + 52 * s + sway, cy + 150 * s),
        (cx + 18 * s, cy + 150 * s),
        (cx, cy + 132 * s),
        (cx - 18 * s, cy + 150 * s),
    ]
    d.polygon(cloak, fill=(26, 14, 52, 255))
    # cloak folds
    d.line([cx - 22 * s, cy - 40 * s, cx - 30 * s, cy + 140 * s],
           fill=(52, 28, 96, 255), width=max(2, int(3 * s)))
    d.line([cx + 22 * s, cy - 40 * s, cx + 30 * s, cy + 140 * s],
           fill=(52, 28, 96, 255), width=max(2, int(3 * s)))
    # rim light on the cloak edge
    d.line([cx + 30 * s, cy - 78 * s, cx + 44 * s, cy + 20 * s,
            cx + 52 * s + sway, cy + 150 * s], fill=(140, 230, 255, 255),
           width=max(2, int(3 * s)))
    # hood
    d.ellipse([cx - 34 * s, cy - 128 * s, cx + 34 * s, cy - 58 * s],
              fill=(34, 18, 66, 255))
    d.polygon([(cx - 34 * s, cy - 92 * s), (cx, cy - 138 * s),
               (cx + 34 * s, cy - 92 * s), (cx, cy - 78 * s)],
              fill=(34, 18, 66, 255))
    # face shadow with two faint glowing eyes
    d.ellipse([cx - 20 * s, cy - 108 * s, cx + 20 * s, cy - 66 * s],
              fill=(6, 2, 16, 255))
    ey = cy - 88 * s
    for ex in (-8, 8):
        d.ellipse([cx + ex * s - 2.4 * s, ey - 2.4 * s,
                   cx + ex * s + 2.4 * s, ey + 2.4 * s],
                  fill=(150, 240, 255, 255))
    if staff:
        sx = cx + 58 * s
        d.line([sx, cy + 150 * s, sx, cy - 130 * s],
               fill=(90, 60, 140, 255), width=max(3, int(4 * s)))
        pulse = 1.0 + 0.18 * math.sin(t * 2.4)
        orr = 16 * s * pulse
        for rr, al in ((34, 40), (24, 90)):
            d.ellipse([sx - rr, cy - 138 * s - rr, sx + rr, cy - 138 * s + rr],
                      fill=(255, 220, 120, al))
        d.ellipse([sx - orr, cy - 138 * s - orr, sx + orr, cy - 138 * s + orr],
                  fill=(255, 240, 170, 255))
        # four-point star sparkle on the orb
        d.polygon([(sx, cy - 138 * s - 26 * s), (sx + 5 * s, cy - 138 * s - 5 * s),
                   (sx + 26 * s, cy - 138 * s), (sx + 5 * s, cy - 138 * s + 5 * s),
                   (sx, cy - 138 * s + 26 * s), (sx - 5 * s, cy - 138 * s + 5 * s),
                   (sx - 26 * s, cy - 138 * s), (sx - 5 * s, cy - 138 * s - 5 * s)],
                  fill=(255, 250, 210, 220))

def draw_sigil(d, cx, cy, r, t, col=(120, 240, 255)):
    """Rotating glowing rune ring."""
    for rr, wd, al in ((r, 3, 220), (r * 0.82, 2, 160), (r * 1.12, 2, 120)):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                  outline=col + (al,), width=wd)
    n = 24
    for i in range(n):
        a = t * 0.35 + i * 2 * math.pi / n
        x1, y1 = cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82
        x2, y2 = cx + math.cos(a) * r * 1.12, cy + math.sin(a) * r * 1.12
        d.line([x1, y1, x2, y2], fill=col + (200,), width=3)
        if i % 3 == 0:
            mx, my = cx + math.cos(a) * r * 0.97, cy + math.sin(a) * r * 0.97
            d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=(255, 220, 140, 230))
    # inner star
    pts = []
    for i in range(10):
        rr = r * 0.38 if i % 2 == 0 else r * 0.16
        a = -math.pi / 2 + i * math.pi / 5 + t * 0.2
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, outline=(255, 200, 120, 170), width=3)

def draw_pyramid(d, cx, base_y, w, h, t):
    """Chrome pyramid with neon edges."""
    apex = (cx, base_y - h)
    left = (cx - w / 2, base_y)
    right = (cx + w / 2, base_y)
    d.polygon([apex, left, right], fill=(52, 48, 96, 255))
    d.polygon([apex, (cx, base_y), right], fill=(96, 88, 150, 255))
    d.polygon([apex, left, (cx, base_y)], fill=(30, 28, 64, 255))
    d.line([apex, left, right, apex], fill=(150, 240, 255, 255), width=4)
    d.line([apex, (cx, base_y)], fill=(220, 180, 255, 255), width=3)
    # glowing horizontal bands (width shrinks toward the apex)
    for f in (0.35, 0.62, 0.85):
        y = base_y - h * f
        hw = w / 2 * (1 - f)
        d.line([cx - hw, y, cx + hw, y], fill=(255, 120, 200, 200), width=3)

def draw_grid_floor(d, t):
    """Neon perspective grid, synthwave floor."""
    horizon = 860
    d.line([0, horizon, W, horizon], fill=(120, 240, 255, 180), width=3)
    for i in range(-8, 9):
        x0 = W / 2 + i * 46
        d.line([x0, horizon, W / 2 + i * 130, H], fill=(255, 80, 190, 150), width=2)
    off = (t * 60) % 70
    for k in range(6):
        y = horizon + off + k * 70
        if y > H:
            break
        wdt = 2 + k
        d.line([0, y, W, y], fill=(80, 200, 255, 140), width=wdt)

def draw_crystal(d, cx, cy, w, h, col, t):
    pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2),
           (cx - w / 2, cy)]
    d.polygon(pts, fill=col + (210,))
    d.polygon([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2)],
              fill=(255, 255, 255, 60))
    d.line(pts + [pts[0]], fill=(255, 255, 255, 220), width=2)

def draw_portal(d, cx, cy, rx, ry, t):
    for k in range(7, 0, -1):
        f = k / 7
        col = (int(120 + 100 * f), int(80 + 120 * f), 255)
        d.ellipse([cx - rx * f, cy - ry * f, cx + rx * f, cy + ry * f],
                  outline=col + (int(60 + 140 * f),), width=5)
    # swirling core
    for i in range(40):
        a = t * 1.4 + i * 0.55
        rr = (i / 40) * rx * 0.8
        x = cx + math.cos(a) * rr
        y = cy + math.sin(a) * rr * 0.8
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 240, 180, 200))

def text_center(d, y, s, font, fill, stroke=0, stroke_fill=(0, 0, 0, 255)):
    bb = d.textbbox((0, 0), s, font=font)
    wdt = bb[2] - bb[0]
    d.text(((W - wdt) / 2 - bb[0], y), s, font=font, fill=fill,
           stroke_width=stroke, stroke_fill=stroke_fill)

# ------------------------------------------------------------------- frames
def render_frame(idx):
    t = idx / FPS
    shot = min(7, int(t // 7.5))
    p = (t % 7.5) / 7.5  # progress inside the shot
    zoom = 1.0 + 0.05 * p
    # slow pan of the nebula background
    bg = NEBULA.copy()
    pan = int(14 * math.sin(t * 0.05))
    bg = bg.transform((W, H), Image.AFFINE, (1, 0, pan, 0, 1, 0),
                      resample=Image.BICUBIC)
    frame = bg.convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(frame)
    g = ImageDraw.Draw(glow)
    draw_stars(glow, t)

    if shot == 0:
        # SHOT 1 — hook: traveller under the nebula, giant crescent moon
        g.ellipse([500, 180, 720, 400], fill=(255, 240, 200, 70))
        g.ellipse([525, 205, 695, 375], fill=(255, 246, 214, 235))
        g.ellipse([490, 180, 660, 370], fill=(20, 10, 50, 110))  # crescent bite
        draw_sigil(g, 360, 620, 300, t)
        draw_traveller(g, 360, 760, 1.35, t)
        text_center(d, 96, "ASTRAL AGE", ImageFont.truetype(FONT_B, 74),
                    (255, 255, 255, 255), stroke=3, stroke_fill=(40, 10, 80, 255))
        text_center(d, 190, "ONE MINUTE OF STAR MAGIC",
                    ImageFont.truetype(FONT_B, 30), (150, 240, 255, 255))
    elif shot == 1:
        # SHOT 2 — chrome pyramid corridor, neon grid floor
        draw_grid_floor(g, t)
        draw_pyramid(g, 360, 880, 560, 560, t)
        draw_pyramid(g, 130, 880, 260, 260, t)
        draw_pyramid(g, 590, 880, 260, 260, t)
        draw_traveller(g, 360, 980, 0.95, t)
        text_center(d, 110, "THE ROAD OF CHROME",
                    ImageFont.truetype(FONT_B, 40), (255, 255, 255, 255),
                    stroke=2, stroke_fill=(40, 10, 80, 255))
    elif shot == 2:
        # SHOT 3 — the sigil circle: runes, crystals, traveller inside
        draw_sigil(g, 360, 560, 330, t)
        draw_crystal(g, 130, 900, 90, 200, (120, 220, 255), t)
        draw_crystal(g, 590, 900, 90, 200, (255, 140, 220), t)
        draw_crystal(g, 360, 240, 70, 150, (180, 255, 200), t)
        draw_traveller(g, 360, 640, 1.15, t)
        text_center(d, 1120, "THE SIGIL WAKENS",
                    ImageFont.truetype(FONT_B, 36), (255, 230, 150, 255))
    elif shot == 3:
        # SHOT 4 — star burst: traveller raises the staff, sky ignites
        burst = 0.6 + 0.4 * math.sin(p * math.pi)
        for i in range(26):
            a = i * 2 * math.pi / 26 + t * 0.15
            r1 = 90 + 60 * burst
            r2 = 320 + 260 * burst
            x1, y1 = 360 + math.cos(a) * r1, 560 + math.sin(a) * r1
            x2, y2 = 360 + math.cos(a) * r2, 560 + math.sin(a) * r2
            g.line([x1, y1, x2, y2], fill=(255, 220, 140, 170), width=4)
        draw_sigil(g, 360, 560, 200 + 60 * burst, t)
        draw_traveller(g, 360, 700, 1.25, t)
        text_center(d, 110, "STARLIGHT, ANSWER ME",
                    ImageFont.truetype(FONT_B, 38), (255, 255, 255, 255),
                    stroke=2, stroke_fill=(40, 10, 80, 255))
    elif shot == 4:
        # SHOT 5 — flight over the nebula sea, comet trail
        for i in range(60):
            f = (i / 60 + t * 0.08) % 1.0
            x = (i * 137) % W
            y = 200 + f * 900
            r = 2 + 3 * f
            g.ellipse([x - r, y - r, x + r, y + r],
                      fill=(255, 255, 255, int(120 + 100 * f)))
        # comet: thin bright streak with a glowing head
        cx, cy = 120 + t * 9, 300 - t * 2
        g.line([cx - 260, cy + 78, cx, cy], fill=(255, 220, 140, 200), width=4)
        g.line([cx - 180, cy + 54, cx, cy], fill=(255, 240, 200, 255), width=2)
        for rr, al in ((26, 60), (16, 130)):
            g.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                      fill=(255, 235, 170, al))
        g.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 250, 220, 255))
        draw_traveller(g, 360, 720, 1.1, t)
        text_center(d, 110, "ACROSS THE NEBULA SEA",
                    ImageFont.truetype(FONT_B, 38), (255, 255, 255, 255),
                    stroke=2, stroke_fill=(40, 10, 80, 255))
    elif shot == 5:
        # SHOT 6 — crystal prism cave, rainbow beams
        for i, col in enumerate([(255, 120, 120), (255, 220, 120),
                                 (140, 255, 160), (120, 220, 255),
                                 (220, 140, 255)]):
            x0 = 60 + i * 150
            g.polygon([(x0, 0), (x0 + 60, 0), (x0 + 260, H), (x0 + 200, H)],
                      fill=col + (36,))
        draw_crystal(g, 180, 820, 150, 340, (120, 220, 255), t)
        draw_crystal(g, 540, 820, 150, 340, (255, 140, 220), t)
        draw_crystal(g, 360, 420, 110, 260, (200, 255, 220), t)
        draw_traveller(g, 360, 900, 1.0, t)
        text_center(d, 110, "THE PRISM CAVES",
                    ImageFont.truetype(FONT_B, 40), (255, 255, 255, 255),
                    stroke=2, stroke_fill=(40, 10, 80, 255))
    elif shot == 6:
        # SHOT 7 — climax: the star gate portal
        draw_portal(g, 360, 560, 300, 380, t)
        draw_traveller(g, 360, 880, 1.2, t)
        text_center(d, 110, "THE STAR GATE OPENS",
                    ImageFont.truetype(FONT_B, 40), (255, 255, 255, 255),
                    stroke=2, stroke_fill=(40, 10, 80, 255))
    else:
        # SHOT 8 — callback: the same traveller as shot 1, star in hand
        g.ellipse([500, 180, 720, 400], fill=(255, 240, 200, 70))
        g.ellipse([525, 205, 695, 375], fill=(255, 246, 214, 235))
        g.ellipse([490, 180, 660, 370], fill=(20, 10, 50, 110))
        draw_sigil(g, 360, 620, 300, t)
        draw_traveller(g, 360, 760, 1.35, t, staff=False)
        # the star, held up in the traveller's raised hand
        hx, hy = 360 + 58, 760 - 130 * 1.35
        for rr, al in ((60, 50), (40, 110)):
            g.ellipse([hx - rr, hy - rr, hx + rr, hy + rr],
                      fill=(255, 230, 140, al))
        g.polygon([(hx, hy - 46), (hx + 10, hy - 10), (hx + 46, hy),
                   (hx + 10, hy + 10), (hx, hy + 46), (hx - 10, hy + 10),
                   (hx - 46, hy), (hx - 10, hy - 10)],
                  fill=(255, 250, 210, 255))
        text_center(d, 96, "ASTRAL AGE", ImageFont.truetype(FONT_B, 74),
                    (255, 255, 255, 255), stroke=3, stroke_fill=(40, 10, 80, 255))
        text_center(d, 190, "THE JOURNEY BEGINS",
                    ImageFont.truetype(FONT_B, 30), (150, 240, 255, 255))

    # soft glow pass + vignette
    glow = glow.filter(ImageFilter.GaussianBlur(1.2))
    frame = Image.alpha_composite(frame, glow)
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-W * 0.25, -H * 0.2, W * 1.25, H * 1.2], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(90))
    black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    frame = Image.composite(frame, black, vig)
    # gentle push-in zoom
    if zoom > 1.0:
        zw, zh = int(W * zoom), int(H * zoom)
        frame = frame.resize((zw, zh), Image.BICUBIC)
        frame = frame.crop(((zw - W) // 2, (zh - H) // 2,
                            (zw - W) // 2 + W, (zh - H) // 2 + H))
    return frame.convert("RGB")

# ------------------------------------------------------------------- audio
def make_audio(path):
    sr = 44100
    n = sr * DUR
    t = np.arange(n) / sr
    audio = np.zeros(n)
    # pad chords: Am - F - C - G, 15 s each
    chords = [
        [110.00, 130.81, 164.81, 220.00],
        [87.31, 110.00, 130.81, 174.61],
        [130.81, 164.81, 196.00, 261.63],
        [98.00, 123.47, 146.83, 196.00],
    ]
    for ci, freqs in enumerate(chords):
        s0, s1 = ci * 15 * sr, (ci + 1) * 15 * sr
        seg = np.arange(s1 - s0) / sr
        env = np.minimum(1, seg / 2.0) * np.minimum(1, (15 - seg) / 3.0)
        for f in freqs:
            audio[s0:s1] += 0.10 * np.sin(2 * np.pi * f * seg) * env
            audio[s0:s1] += 0.04 * np.sin(2 * np.pi * f * 2 * seg) * env
            audio[s0:s1] += 0.02 * np.sin(2 * np.pi * f * 0.5 * seg) * env
    # bass roots
    for ci, root in enumerate([55.0, 43.65, 65.41, 49.0]):
        s0, s1 = ci * 15 * sr, (ci + 1) * 15 * sr
        seg = np.arange(s1 - s0) / sr
        audio[s0:s1] += 0.12 * np.sin(2 * np.pi * root * seg)
    # sparkle arpeggio: A minor pentatonic, one note per 0.25 s
    scale = [440.0, 523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]
    pat = [0, 2, 4, 5, 4, 2, 1, 3, 5, 6, 5, 3, 2, 4, 1, 0]
    for i in range(DUR * 4):
        f = scale[pat[i % len(pat)]] * (1 if (i // 16) % 2 == 0 else 0.5)
        s0 = i * sr // 4
        ln = sr // 4
        seg = np.arange(ln) / sr
        env = np.exp(-seg * 6.0)
        audio[s0:s0 + ln] += 0.09 * np.sin(2 * np.pi * f * seg) * env
        audio[s0:s0 + ln] += 0.03 * np.sin(2 * np.pi * f * 2 * seg) * env
    # shimmer: slow tremolo on the whole mix
    audio *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.25 * t)
    audio = np.clip(audio / np.max(np.abs(audio)) * 0.85, -1, 1)
    pcm = (audio * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

# -------------------------------------------------------------------- main
def run(cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)

def main():
    os.makedirs(FRAMES, exist_ok=True)
    for idx in range(NFRAMES):
        img = render_frame(idx)
        img.save(os.path.join(FRAMES, "frame_%04d.png" % idx))
        if idx % 300 == 0:
            print("frame %d/%d" % (idx, NFRAMES), flush=True)
    audio_path = os.path.join(OUT, "audio.wav")
    make_audio(audio_path)
    video_path = os.path.join(OUT, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-threads", "1",
         "-framerate", str(FPS), "-i", os.path.join(FRAMES, "frame_%04d.png"),
         "-i", audio_path,
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
         "-preset", "medium",
         "-c:a", "aac", "-b:a", "160k",
         "-metadata", "creation_time=1970-01-01T00:00:00.000000Z",
         "-movflags", "+faststart", "-shortest", video_path])
    # keyframes sheet: exact commands from RULES
    d = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", video_path]).decode().strip()
    for i in range(8):
        tt = (i + 0.5) * float(d) / 8
        run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % tt, "-i", video_path,
             "-frames:v", "1", "-vf",
             "scale=248:441:force_original_aspect_ratio=decrease,"
             "pad=248:441:(ow-iw)/2:(oh-ih)/2:black",
             os.path.join(OUT, "still-%d.png" % i)])
    run(["ffmpeg", "-v", "error", "-y", "-i",
         os.path.join(OUT, "still-%d.png"),
         "-vf", "tile=4x2:padding=4:color=black", "-frames:v", "1",
         "-q:v", "3", os.path.join(OUT, "keyframes.jpg")])
    for i in range(8):
        os.remove(os.path.join(OUT, "still-%d.png" % i))
    print(video_path)
    print(os.path.join(OUT, "keyframes.jpg"))

if __name__ == "__main__":
    main()
