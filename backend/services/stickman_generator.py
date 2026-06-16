from moviepy import VideoClip, AudioFileClip
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import math
import os
import random

W, H = 1920, 1080
FPS = 24

# ---------------------------------------------------------------------------
# Palettes
# ---------------------------------------------------------------------------

PALETTES = [
    {"sky": (18, 18, 35),  "horizon": (35, 30, 60),  "ground": (30, 28, 50),  "line": (80, 70, 120),  "accent": (100, 90, 180), "shirt": (50, 70, 160),  "pants": (30, 40, 100)},
    {"sky": (20, 30, 50),  "horizon": (40, 55, 80),  "ground": (30, 45, 60),  "line": (70, 100, 140), "accent": (80, 140, 200), "shirt": (40, 100, 160), "pants": (25, 60, 100)},
    {"sky": (15, 45, 35),  "horizon": (30, 75, 55),  "ground": (25, 60, 40),  "line": (60, 140, 90),  "accent": (80, 190, 120), "shirt": (40, 160, 90),  "pants": (20, 80, 50)},
    {"sky": (50, 45, 15),  "horizon": (80, 70, 25),  "ground": (60, 55, 20),  "line": (150, 130, 50), "accent": (200, 170, 60), "shirt": (180, 140, 40), "pants": (100, 80, 20)},
    {"sky": (60, 30, 10),  "horizon": (100, 55, 20), "ground": (80, 45, 15),  "line": (200, 120, 50), "accent": (230, 150, 60), "shirt": (220, 120, 40), "pants": (120, 60, 20)},
    {"sky": (70, 20, 20),  "horizon": (110, 40, 30), "ground": (90, 35, 25),  "line": (220, 100, 80), "accent": (240, 130, 90), "shirt": (200, 80, 60),  "pants": (120, 40, 30)},
    {"sky": (50, 30, 10),  "horizon": (90, 60, 15),  "ground": (70, 50, 10),  "line": (220, 180, 50), "accent": (240, 200, 60), "shirt": (230, 170, 40), "pants": (120, 90, 20)},
    {"sky": (40, 30, 5),   "horizon": (80, 65, 10),  "ground": (60, 50, 8),   "line": (240, 200, 40), "accent": (255, 215, 0),  "shirt": (240, 200, 30), "pants": (100, 80, 10)},
    {"sky": (20, 15, 50),  "horizon": (40, 30, 90),  "ground": (30, 25, 70),  "line": (180, 160, 255),"accent": (200, 180, 255),"shirt": (180, 150, 255),"pants": (80, 60, 160)},
    {"sky": (10, 10, 30),  "horizon": (20, 20, 60),  "ground": (15, 15, 45),  "line": (255, 215, 0),  "accent": (255, 230, 50), "shirt": (240, 230, 255),"pants": (20, 20, 60)},
]

SKIN = (230, 175, 120)
OUTLINE = (20, 15, 10)


def _pal(rank: int, total: int) -> dict:
    idx = min(int((rank - 1) / max(total - 1, 1) * (len(PALETTES) - 1)), len(PALETTES) - 1)
    return PALETTES[idx]


# ---------------------------------------------------------------------------
# Background
# ---------------------------------------------------------------------------

def _draw_sky(arr: np.ndarray, pal: dict):
    sky = np.array(pal["sky"], dtype=np.float32)
    hor = np.array(pal["horizon"], dtype=np.float32)
    horizon_y = int(H * 0.65)
    for y in range(horizon_y):
        t = y / horizon_y
        arr[y, :] = (sky * (1 - t) + hor * t).astype(np.uint8)


def _draw_ground(arr: np.ndarray, pal: dict):
    g = np.array(pal["ground"], dtype=np.uint8)
    horizon_y = int(H * 0.65)
    arr[horizon_y:, :] = g
    # Bright ground line
    lc = np.clip(np.array(pal["line"]) + 40, 0, 255).astype(np.uint8)
    arr[horizon_y:horizon_y + 4, :] = lc


def _draw_buildings(draw: ImageDraw.Draw, pal: dict, rank: int, total: int, scroll: float):
    progress = (rank - 1) / max(total - 1, 1)
    horizon_y = int(H * 0.65)
    n_buildings = 10
    rng = random.Random(rank * 31)
    bc = tuple(max(0, c - 20) for c in pal["ground"])
    wc = tuple(min(255, c + 60) for c in pal["accent"])

    for i in range(n_buildings):
        bw = rng.randint(80, 160)
        bh = rng.randint(80, 200) + int(progress * 150)
        bx = int((i * 200 + scroll * 0.3) % (W + 200)) - 100
        by = horizon_y - bh
        draw.rectangle([(bx, by), (bx + bw, horizon_y)], fill=bc)
        # Windows
        rows = bh // 40
        cols = bw // 35
        for wr in range(rows):
            for wc2 in range(cols):
                wx = bx + 12 + wc2 * 35
                wy = by + 15 + wr * 40
                lit = rng.random() > 0.3
                draw.rectangle([(wx, wy), (wx + 18, wy + 22)],
                                fill=wc if lit else bc)


# ---------------------------------------------------------------------------
# Particles
# ---------------------------------------------------------------------------

def _draw_particles(draw: ImageDraw.Draw, pal: dict, rank: int, total: int, t: float):
    progress = (rank - 1) / max(total - 1, 1)
    if progress < 0.3:
        return
    rng = random.Random(rank * 13)
    count = int(progress * 25)
    for i in range(count):
        px = rng.randint(50, W - 50)
        base_y = rng.randint(50, int(H * 0.6))
        py = int((base_y - t * (20 + rng.random() * 30)) % (H * 0.65))
        r = rng.randint(4, 10)
        alpha = int(180 + rng.random() * 75)
        c = pal["accent"]
        draw.ellipse([(px - r, py - r), (px + r, py + r)],
                     fill=(c[0], c[1], c[2]))


# ---------------------------------------------------------------------------
# Character
# ---------------------------------------------------------------------------

def _point(origin, angle_deg, length):
    a = math.radians(angle_deg)
    return (int(origin[0] + math.sin(a) * length),
            int(origin[1] + math.cos(a) * length))


def _limb(draw, p1, p2, fill, width, outline=OUTLINE, ow=3):
    draw.line([p1, p2], fill=fill, width=width + ow * 2)
    draw.line([p1, p2], fill=fill, width=width)


def _draw_character(draw: ImageDraw.Draw, pal: dict, rank: int, total: int,
                    phase: float, cx: int, ground_y: int):
    progress = (rank - 1) / max(total - 1, 1)

    # Vertical bob from walk
    bob = int(math.sin(phase * 2) * 5)

    # --- Dimensions ---
    head_r = 65
    neck_len = 22
    torso_len = 155
    upper_arm = 85
    lower_arm = 72
    upper_leg = 105
    lower_leg = 95

    # --- Positions ---
    feet_y = ground_y - 10
    torso_bot = feet_y - upper_leg - lower_leg
    torso_top = torso_bot - torso_len
    head_cy = torso_top - neck_len - head_r + bob

    shoulder_w = 52
    hip_w = 38

    left_shoulder  = (cx - shoulder_w, torso_top + 25)
    right_shoulder = (cx + shoulder_w, torso_top + 25)
    left_hip  = (cx - hip_w, torso_bot)
    right_hip = (cx + hip_w, torso_bot)

    # Walk phase angles
    leg_swing = math.sin(phase) * 30
    arm_swing = -leg_swing * 0.8

    # --- Left leg ---
    lk = _point(left_hip,  leg_swing, upper_leg)
    lf = _point(lk, leg_swing * 0.4, lower_leg)
    _limb(draw, left_hip, lk, pal["pants"], 20)
    _limb(draw, lk, lf, pal["pants"], 18)
    draw.ellipse([(lf[0]-22, lf[1]-12), (lf[0]+28, lf[1]+10)], fill=OUTLINE)

    # --- Right leg ---
    rk = _point(right_hip, -leg_swing, upper_leg)
    rf = _point(rk, -leg_swing * 0.4, lower_leg)
    _limb(draw, right_hip, rk, pal["pants"], 20)
    _limb(draw, rk, rf, pal["pants"], 18)
    draw.ellipse([(rf[0]-22, rf[1]-12), (rf[0]+28, rf[1]+10)], fill=OUTLINE)

    # --- Torso (shirt) ---
    shirt_pts = [
        (cx - shoulder_w - 5, torso_top),
        (cx + shoulder_w + 5, torso_top),
        (cx + hip_w + 5,      torso_bot),
        (cx - hip_w - 5,      torso_bot),
    ]
    draw.polygon(shirt_pts, fill=pal["shirt"])
    draw.polygon(shirt_pts, outline=OUTLINE, width=4)

    # Shirt detail — collar V
    draw.line([(cx, torso_top + 10), (cx - 18, torso_top + 40)], fill=SKIN, width=6)
    draw.line([(cx, torso_top + 10), (cx + 18, torso_top + 40)], fill=SKIN, width=6)

    # Accessories
    if progress >= 0.85:
        # Tie
        tie_pts = [(cx - 8, torso_top + 40), (cx + 8, torso_top + 40),
                   (cx + 14, torso_top + 110), (cx, torso_top + 130),
                   (cx - 14, torso_top + 110)]
        draw.polygon(tie_pts, fill=pal["accent"])
        draw.polygon(tie_pts, outline=OUTLINE, width=2)

    # --- Left arm ---
    le = _point(left_shoulder,  -40 + arm_swing, upper_arm)
    lh = _point(le,             -20 + arm_swing * 0.5, lower_arm)
    _limb(draw, left_shoulder, le, SKIN, 14)
    _limb(draw, le, lh, SKIN, 12)
    draw.ellipse([(lh[0]-10, lh[1]-10), (lh[0]+10, lh[1]+10)], fill=SKIN)

    # Briefcase for high rank
    if progress >= 0.75:
        bx, by2 = lh[0] + 5, lh[1] - 5
        draw.rectangle([(bx, by2), (bx + 55, by2 + 40)], fill=pal["accent"], outline=OUTLINE, width=3)
        draw.rectangle([(bx + 15, by2 - 8), (bx + 40, by2)], outline=OUTLINE, width=3)

    # --- Right arm ---
    re = _point(right_shoulder, 40 - arm_swing, upper_arm)
    rh = _point(re,             20 - arm_swing * 0.5, lower_arm)
    _limb(draw, right_shoulder, re, SKIN, 14)
    _limb(draw, re, rh, SKIN, 12)
    draw.ellipse([(rh[0]-10, rh[1]-10), (rh[0]+10, rh[1]+10)], fill=SKIN)

    # --- Head ---
    draw.ellipse([(cx - head_r, head_cy - head_r),
                  (cx + head_r, head_cy + head_r)],
                 fill=SKIN, outline=OUTLINE, width=5)

    # Face
    eye_y = head_cy - 18
    draw.ellipse([(cx - 26, eye_y - 9), (cx - 8, eye_y + 9)],  fill=OUTLINE)
    draw.ellipse([(cx + 8,  eye_y - 9), (cx + 26, eye_y + 9)], fill=OUTLINE)
    # Pupils
    draw.ellipse([(cx - 21, eye_y - 5), (cx - 13, eye_y + 5)], fill=(255,255,255))
    draw.ellipse([(cx + 13, eye_y - 5), (cx + 21, eye_y + 5)], fill=(255,255,255))

    if progress > 0.6:
        draw.arc([(cx - 28, head_cy + 8), (cx + 28, head_cy + 35)], 0, 180, fill=OUTLINE, width=5)
    elif progress < 0.25:
        draw.arc([(cx - 22, head_cy + 20), (cx + 22, head_cy + 40)], 180, 0, fill=OUTLINE, width=5)
    else:
        draw.line([(cx - 18, head_cy + 25), (cx + 18, head_cy + 25)], fill=OUTLINE, width=5)

    # Hair / hat
    if progress >= 0.8:
        # Top hat
        hx, hy = cx - 58, head_cy - head_r - 85
        draw.rectangle([(hx, hy), (hx + 116, hy + 85)], fill=OUTLINE)
        draw.rectangle([(hx - 20, hy + 83), (hx + 136, hy + 100)], fill=OUTLINE)
        draw.line([(hx + 10, hy + 40), (hx + 106, hy + 40)], fill=(80, 80, 80), width=3)
    elif progress >= 0.45:
        # Cap
        draw.arc([(cx - head_r - 8, head_cy - head_r - 35),
                  (cx + head_r + 8, head_cy - head_r + 30)],
                 180, 0, fill=pal["shirt"], width=head_r + 8)
        draw.line([(cx - head_r - 8, head_cy - head_r - 5),
                   (cx + head_r + 25, head_cy - head_r - 5)],
                  fill=pal["shirt"], width=14)
    else:
        # Simple hair lines
        for hx in range(cx - 40, cx + 50, 18):
            draw.line([(hx, head_cy - head_r), (hx - 5, head_cy - head_r - 20)],
                      fill=OUTLINE, width=5)

    # Shadow on ground
    shadow_w = 90
    shadow_x = cx
    shadow_y = ground_y + 6
    draw.ellipse([(shadow_x - shadow_w, shadow_y - 15),
                  (shadow_x + shadow_w, shadow_y + 15)],
                 fill=(0, 0, 0, 80))


# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------

def _draw_hud(draw: ImageDraw.Draw, pal: dict, section: dict, total: int, t: float):
    rank = section["rank"]
    label = section.get("label", "").upper()

    # Rank badge
    bx, by = 80, 80
    r = 65
    draw.ellipse([(bx - r, by - r), (bx + r, by + r)], fill=pal["accent"], outline=OUTLINE, width=4)
    try:
        f = ImageFont.truetype("arialbd.ttf", 58)
    except Exception:
        try:
            f = ImageFont.truetype("arial.ttf", 58)
        except Exception:
            f = ImageFont.load_default()
    txt = f"#{rank}"
    bb = draw.textbbox((0, 0), txt, font=f)
    draw.text((bx - (bb[2]-bb[0])//2, by - (bb[3]-bb[1])//2), txt, fill=OUTLINE, font=f)

    # Label — slide up in first 0.5s
    slide = min(1.0, t / 0.5)
    label_y = int(H - 160 + (1 - slide) * 80)

    try:
        lf = ImageFont.truetype("arialbd.ttf", 95)
    except Exception:
        try:
            lf = ImageFont.truetype("arial.ttf", 95)
        except Exception:
            lf = ImageFont.load_default()

    bb2 = draw.textbbox((0, 0), label, font=lf)
    lx = (W - (bb2[2] - bb2[0])) // 2

    # Shadow
    draw.text((lx + 5, label_y + 5), label, fill=(0, 0, 0), font=lf)
    draw.text((lx, label_y), label, fill=pal["accent"], font=lf)


# ---------------------------------------------------------------------------
# Main clip builder
# ---------------------------------------------------------------------------

def make_stickman_clip(section: dict, total: int, duration: float) -> VideoClip:
    rank = section.get("rank", 1)
    pal = _pal(rank, total)

    # Pre-render static sky+ground as numpy array
    bg = np.zeros((H, W, 3), dtype=np.uint8)
    _draw_sky(bg, pal)
    _draw_ground(bg, pal)

    ground_y = int(H * 0.65)
    cx = W // 2

    def make_frame(t: float) -> np.ndarray:
        frame = bg.copy()
        img = Image.fromarray(frame)
        draw = ImageDraw.Draw(img)

        scroll = t * 60
        _draw_buildings(draw, pal, rank, total, scroll)
        _draw_particles(draw, pal, rank, total, t)

        phase = t * math.pi * 2.5  # ~1.25 walk cycles per second
        _draw_character(draw, pal, rank, total, phase, cx, ground_y)
        _draw_hud(draw, pal, section, total, t)

        return np.array(img)

    return VideoClip(make_frame, duration=duration).with_fps(FPS)


# ---------------------------------------------------------------------------
# Pipeline entry point
# ---------------------------------------------------------------------------

async def generate_images_for_sections(sections: list, template: str,
                                        job_dir: str,
                                        audio_paths: list = None) -> list:
    paths = []
    for i, section in enumerate(sections):
        clip_path = os.path.join(job_dir, f"clip_{i:03d}.mp4")
        duration = 5.0  # fallback

        if audio_paths and i < len(audio_paths) and os.path.exists(audio_paths[i]):
            try:
                a = AudioFileClip(audio_paths[i])
                duration = a.duration
                a.close()
            except Exception:
                pass

        clip = make_stickman_clip(section, len(sections), duration)
        clip.write_videofile(clip_path, fps=FPS, codec="libx264",
                             audio=False, logger=None,
                             temp_audiofile=None)
        clip.close()
        paths.append(clip_path)

    return paths
