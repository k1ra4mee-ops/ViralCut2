"""Процедурный генератор satisfying-видео «Шарики» для Слоя игры (Split-Screen).

Генерирует HD-ролики MP4 (720×540, 30 fps, H.264 + AAC) с физикой отскоков,
неоновым свечением (bloom) и синтезированным музыкальным звуком (пентатоника):
  1. `rings`    — концентрические вращающиеся кольца с проёмом, побег шарика и разрушение колец.
  2. `spiral`   — неоновая спираль с разрушаемыми шестиугольными сотами и ядром в центре.
  3. `grow`     — неоновая арена, где шарики растут при каждом отскоке с нарастающей мелодией.
  4. `honeycomb`— мёдовые соты, которые лопаются при касании шарика со вспышками и частицами.
  5. `bubbles`  — пузыри, всплывающие кверху, отскакивающие со стенок и лопающиеся под музыку.

Опция `sound_reactive` заставляет элементы вспыхивать и пульсировать в такт
синтезированным звуковым событиям (отскоки, лопание, взрывы).

Работает полностью локально на NumPy + OpenCV + FFmpeg без внешних зависимостей.
"""
from __future__ import annotations

import math
import os
import random
import subprocess
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from .config import ffmpeg

WIDTH = 720
HEIGHT = 540
FPS = 30
SAMPLE_RATE = 48000

MODES: Tuple[str, ...] = ("rings", "spiral", "grow", "honeycomb", "bubbles", "runner", "sand", "swarm", "circuit", "boids", "ripple", "firefly")
MODE_LABELS: Dict[str, str] = {
    "rings": "Кольца",
    "spiral": "Спираль",
    "grow": "Растущий",
    "honeycomb": "Соты",
    "bubbles": "Пузыри",
    "runner": "Раннер (дорожки)",
    "sand": "Песок",
    "swarm": "Рой",
    "circuit": "Неоновая схема",
    "boids": "Стая",
    "ripple": "Круги на воде",
    "firefly": "Светлячки",
}

# Палитры в формате BGR (для OpenCV), от внутреннего/начального цвета к внешнему
PALETTES: Dict[str, List[Tuple[int, int, int]]] = {
    "neon_cyber": [
        (255, 228, 45),   # циан
        (255, 160, 40),   # электрик синий
        (240, 92, 165),   # неоновый фиолет
        (205, 65, 255),   # маджента
    ],
    "emerald_ice": [
        (255, 245, 130),  # ледяной циан
        (225, 255, 85),   # мята
        (140, 245, 70),   # изумруд
        (255, 200, 60),   # бирюза
    ],
    "solar_gold": [
        (70, 235, 255),   # золото
        (45, 170, 255),   # янтарь
        (65, 105, 255),   # оранж-коралл
        (135, 75, 255),   # закатный розовый
    ],
    "mono_white": [
        (255, 252, 248),  # тёплый белый
        (245, 235, 215),  # серебро
        (230, 210, 185),  # холодная сталь
        (255, 245, 230),  # ледяной белый
    ],
    "rainbow": [
        (255, 225, 45),   # циан
        (120, 245, 80),   # лайм
        (55, 215, 255),   # жёлтый
        (80, 95, 255),    # коралл
        (225, 70, 255),   # маджента
    ],
    "honey_amber": [
        (35, 165, 250),   # янтарный мёд
        (25, 130, 240),   # тёплый янтарь
        (55, 205, 255),   # светлый мёд
        (15, 95, 220),    # тёмное золото
    ],
    "bubble_gum": [
        (235, 135, 255),  # жвачный розовый
        (225, 110, 245),  # горячий розовый
        (245, 175, 255),  # светлая жвачка
        (210, 85, 225),   # глубокий фуксия
    ],
    "aqua_mint": [
        (235, 225, 140),  # светлая аква
        (195, 235, 115),  # мятный аква
        (155, 215, 90),   # аква-зелёный
        (130, 190, 100),  # морская волна
    ],
    "sunset_glow": [
        (255, 185, 130),  # персик
        (255, 120, 150),  # розовый закат
        (225, 90, 165),   # фуксия
        (120, 95, 210),   # вечерний синий
    ],
    "ghost_blue": [
        (150, 215, 255),  # бледно-голубой
        (95, 175, 245),   # синий призрак
        (60, 120, 235),   # тёмный синий
        (180, 235, 255),  # светлый блик
    ],
    "candy_pop": [
        (250, 180, 230),  # леденец роз
        (165, 245, 205),  # мятный леденец
        (245, 215, 150),  # карамель
        (170, 210, 255),  # голубой леденец
    ],
}

PALETTE_LABELS: Dict[str, str] = {
    "neon_cyber": "Кибер",
    "emerald_ice": "Изумруд",
    "solar_gold": "Золото",
    "mono_white": "Белый",
    "rainbow": "Радуга",
    "honey_amber": "Мёд",
    "bubble_gum": "Жевачка",
    "aqua_mint": "Аква",
    "sunset_glow": "Закат",
    "ghost_blue": "Призрачно-голубой",
    "candy_pop": "Леденцы",
}

PRESETS: List[Dict[str, Any]] = [
    {
        "id": "rings_cyber",
        "name": "Кольца Неон",
        "mode": "rings",
        "palette": "neon_cyber",
        "duration": 30,
        "ring_count": 12,
        "ball_count": 1,
        "ball_size": 12,
        "speed": 1.05,
        "gravity": 1.0,
        "sound": True,
    },
    {
        "id": "spiral_emerald",
        "name": "Спираль Соты",
        "mode": "spiral",
        "palette": "emerald_ice",
        "duration": 30,
        "ring_count": 10,
        "ball_count": 1,
        "ball_size": 12,
        "speed": 1.0,
        "gravity": 1.0,
        "sound": True,
    },
    {
        "id": "grow_solar",
        "name": "Растущий Шар",
        "mode": "grow",
        "palette": "solar_gold",
        "duration": 30,
        "ring_count": 10,
        "ball_count": 2,
        "ball_size": 11,
        "speed": 1.1,
        "gravity": 1.05,
        "sound": True,
    },
    {
        "id": "honeycomb_amber",
        "name": "Соты Мёд",
        "mode": "honeycomb",
        "palette": "honey_amber",
        "duration": 30,
        "ring_count": 14,
        "ball_count": 2,
        "ball_size": 10,
        "speed": 1.0,
        "gravity": 0.9,
        "sound": True,
        "sound_reactive": True,
    },
    {
        "id": "bubbles_gum",
        "name": "Пузыри Жевачка",
        "mode": "bubbles",
        "palette": "bubble_gum",
        "duration": 30,
        "ring_count": 10,
        "ball_count": 4,
        "ball_size": 14,
        "speed": 0.9,
        "gravity": 0.6,
        "sound": True,
        "sound_reactive": True,
    },
]

# Пентатоника (C4 .. E6) — всегда звучит приятно и музыкально при любых отскоках
_PENTATONIC_HZ: Tuple[float, ...] = (
    261.63, 293.66, 329.63, 392.00, 440.00,
    523.25, 587.33, 659.25, 783.99, 880.00,
    1046.50, 1174.66, 1318.51,
)


def normalize_config(raw: Any) -> Dict[str, Any]:
    """Приводит параметры генератора «Шарики» к безопасным диапазонам."""
    src = raw if isinstance(raw, dict) else {}
    mode = str(src.get("mode") or "rings").strip().lower()
    if mode not in MODES:
        mode = "rings"
    palette = str(src.get("palette") or "neon_cyber").strip().lower()
    if palette not in PALETTES:
        palette = "neon_cyber"

    def _int(key: str, default: int, lo: int, hi: int) -> int:
        try:
            return max(lo, min(hi, int(round(float(src.get(key, default))))))
        except (TypeError, ValueError):
            return default

    def _flt(key: str, default: float, lo: float, hi: float) -> float:
        try:
            return round(max(lo, min(hi, float(src.get(key, default)))), 2)
        except (TypeError, ValueError):
            return default

    duration = _int("duration", 30, 2, 90)
    ring_count = _int("ring_count", 12, 5, 20)
    ball_count = _int("ball_count", 1, 1, 5)
    ball_size = _int("ball_size", 12, 8, 24)
    speed = _flt("speed", 1.0, 0.5, 2.0)
    gravity = _flt("gravity", 1.0, 0.3, 2.0)
    gap_deg = _int("gap_deg", 52, 30, 85)
    sound = True if src.get("sound") is None else bool(src.get("sound"))
    sound_reactive = True if src.get("sound_reactive") is None else bool(src.get("sound_reactive"))
    seed = _int("seed", 0, 0, 999999)
    raw_name = str(src.get("name") or "").strip()[:56]
    if not raw_name:
        raw_name = f"{MODE_LABELS[mode]} · {PALETTE_LABELS[palette]}"

    return {
        "name": raw_name,
        "mode": mode,
        "palette": palette,
        "duration": duration,
        "ring_count": ring_count,
        "ball_count": ball_count,
        "ball_size": ball_size,
        "speed": speed,
        "gravity": gravity,
        "gap_deg": gap_deg,
        "sound": sound,
        "sound_reactive": sound_reactive,
        "seed": seed,
    }


def _sample_palette(palette_key: str, t: float) -> Tuple[int, int, int]:
    stops = PALETTES.get(palette_key) or PALETTES["neon_cyber"]
    if len(stops) == 1:
        return stops[0]
    u = max(0.0, min(1.0, float(t))) * (len(stops) - 1)
    idx = min(int(u), len(stops) - 2)
    frac = u - idx
    c0, c1 = stops[idx], stops[idx + 1]
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * frac)),
        int(round(c0[1] + (c1[1] - c0[1]) * frac)),
        int(round(c0[2] + (c1[2] - c0[2]) * frac)),
    )


def _brighten(bgr: Tuple[int, int, int], factor: float = 1.35) -> Tuple[int, int, int]:
    return (
        min(255, int(bgr[0] * factor + 35)),
        min(255, int(bgr[1] * factor + 35)),
        min(255, int(bgr[2] * factor + 35)),
    )


def _angle_diff(a: float, b: float) -> float:
    return (a - b + math.pi) % (2.0 * math.pi) - math.pi


def _draw_arc_poly(img: np.ndarray, cx: float, cy: float, radius: float,
                   start_rad: float, end_rad: float, color: Tuple[int, int, int],
                   thickness: int) -> None:
    span = end_rad - start_rad
    if span <= 0.01 or radius < 4:
        return
    steps = max(24, int(radius * span / 5.0))
    angles = np.linspace(start_rad, end_rad, steps, dtype=np.float32)
    pts = np.stack([
        cx + np.cos(angles) * radius,
        cy + np.sin(angles) * radius,
    ], axis=1).astype(np.int32).reshape((-1, 1, 2))
    cv2.polylines(img, [pts], False, color, thickness, cv2.LINE_AA)


def _draw_hex(img: np.ndarray, cx: float, cy: float, radius: float,
              rot: float, color: Tuple[int, int, int], fill_alpha_bgr: Optional[Tuple[int, int, int]] = None,
              thickness: int = 2) -> None:
    angles = rot + np.arange(6, dtype=np.float32) * (math.pi / 3.0)
    pts = np.stack([
        cx + np.cos(angles) * radius,
        cy + np.sin(angles) * radius,
    ], axis=1).astype(np.int32).reshape((-1, 1, 2))
    if fill_alpha_bgr is not None:
        cv2.fillConvexPoly(img, pts, fill_alpha_bgr, cv2.LINE_AA)
    cv2.polylines(img, [pts], True, color, thickness, cv2.LINE_AA)


def _apply_bloom(base: np.ndarray, glow: np.ndarray) -> np.ndarray:
    small = cv2.resize(glow, (WIDTH // 4, HEIGHT // 4), interpolation=cv2.INTER_AREA)
    blurred = cv2.GaussianBlur(small, (13, 13), 0)
    bloom = cv2.resize(blurred, (WIDTH, HEIGHT), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(base, 1.0, bloom, 0.92, 0.0)


def _synthesize_wav(wav_path: Path, duration: float,
                    events: List[Tuple[float, str, int, float]],
                    sound_enabled: bool) -> None:
    """Синтезирует стерео 48кГц WAV с мягкими калимба/маримба нотами и аккордами."""
    n_samples = max(SAMPLE_RATE, int(round(duration * SAMPLE_RATE)))
    buf = np.zeros((n_samples, 2), dtype=np.float32)

    if sound_enabled and events:
        # Ограничим плотность событий, чтобы не захлёбывалось при 5 шарах
        last_t = -1.0
        for ev_t, kind, note_idx, pan in events:
            if ev_t < 0.0 or ev_t >= duration:
                continue
            if kind == "bounce" and (ev_t - last_t) < 0.032:
                continue
            last_t = ev_t
            start = int(ev_t * SAMPLE_RATE)
            freq = _PENTATONIC_HZ[note_idx % len(_PENTATONIC_HZ)]
            if kind == "break":
                dur_s = 0.34
                amp = 0.30
                harmonics = [(1.0, 1.0), (1.5, 0.45), (2.0, 0.30), (3.0, 0.12)]
            elif kind == "burst":
                dur_s = 0.48
                amp = 0.36
                harmonics = [(1.0, 0.9), (1.25, 0.5), (1.5, 0.55), (2.0, 0.4)]
            else:
                dur_s = 0.19
                amp = 0.24
                harmonics = [(1.0, 1.0), (2.0, 0.32), (3.0, 0.10)]

            length = min(int(dur_s * SAMPLE_RATE), n_samples - start)
            if length <= 16:
                continue
            t_arr = np.arange(length, dtype=np.float32) / float(SAMPLE_RATE)
            attack = np.minimum(1.0, t_arr / 0.003)
            decay = np.exp(-t_arr * (12.0 if kind == "bounce" else 6.5))
            sig = np.zeros(length, dtype=np.float32)
            for mult, w in harmonics:
                sig += w * np.sin(2.0 * math.pi * (freq * mult) * t_arr)
            sig *= attack * decay * amp

            p = max(-0.75, min(0.75, float(pan)))
            gain_l = math.sqrt(0.5 * (1.0 - p))
            gain_r = math.sqrt(0.5 * (1.0 + p))
            buf[start:start + length, 0] += sig * gain_l
            buf[start:start + length, 1] += sig * gain_r

        # Мягкий лимитер tanh — чистый звук без клиппинга
        peak = float(np.max(np.abs(buf)))
        if peak > 0.01:
            buf = np.tanh(buf * 1.15) * 0.82

    pcm = np.clip(buf * 32767.0, -32767.0, 32767.0).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


class _Particle:
    __slots__ = ("x", "y", "vx", "vy", "color", "life", "max_life", "size")

    def __init__(self, x: float, y: float, vx: float, vy: float,
                 color: Tuple[int, int, int], life: float, size: float = 3.0) -> None:
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = max(0.05, life)
        self.size = size


def _step_and_draw_particles(particles: List[_Particle], dt: float,
                             base: np.ndarray, glow: np.ndarray) -> List[_Particle]:
    alive: List[_Particle] = []
    for p in particles:
        p.life -= dt
        if p.life <= 0.0:
            continue
        p.x += p.vx * dt
        p.y += p.vy * dt
        p.vx *= 0.975
        p.vy = p.vy * 0.975 + 140.0 * dt
        alpha = max(0.0, p.life / p.max_life)
        col = (
            int(p.color[0] * alpha),
            int(p.color[1] * alpha),
            int(p.color[2] * alpha),
        )
        ix, iy = int(p.x), int(p.y)
        if 0 <= ix < WIDTH and 0 <= iy < HEIGHT:
            rad = max(1, int(round(p.size * (0.4 + 0.6 * alpha))))
            cv2.circle(base, (ix, iy), rad, col, -1, cv2.LINE_AA)
            cv2.circle(glow, (ix, iy), rad + 2, col, -1, cv2.LINE_AA)
        alive.append(p)
    return alive


def _draw_ball(base: np.ndarray, glow: np.ndarray, x: float, y: float,
               radius: float, trail: List[Tuple[float, float]],
               accent_bgr: Tuple[int, int, int]) -> None:
    n = len(trail)
    if n >= 2:
        for i in range(1, n):
            alpha = (i / float(n)) ** 1.6
            p0 = (int(trail[i - 1][0]), int(trail[i - 1][1]))
            p1 = (int(trail[i][0]), int(trail[i][1]))
            col = (
                int(accent_bgr[0] * alpha * 0.85),
                int(accent_bgr[1] * alpha * 0.85),
                int(accent_bgr[2] * alpha * 0.85),
            )
            th = max(1, int(round(radius * 0.95 * alpha)))
            cv2.line(glow, p0, p1, col, th + 2, cv2.LINE_AA)
            cv2.line(base, p0, p1, col, max(1, th // 2), cv2.LINE_AA)

    ix, iy = int(round(x)), int(round(y))
    ir = max(3, int(round(radius)))
    cv2.circle(glow, (ix, iy), ir + 5, accent_bgr, -1, cv2.LINE_AA)
    cv2.circle(base, (ix, iy), ir, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(base, (ix, iy), ir, accent_bgr, 2, cv2.LINE_AA)


# ---------------------------------------------------------------------------
# Mode 1: Concentric Rotating Rings Escape (@ball_motion_ style)
# ---------------------------------------------------------------------------

def _iter_rings_frames(cfg: Dict[str, Any], rng: random.Random,
                       events: List[Tuple[float, str, int, float]]):
    cx, cy = WIDTH * 0.5, HEIGHT * 0.5
    ring_count = cfg["ring_count"]
    ball_count = cfg["ball_count"]
    ball_r = float(cfg["ball_size"])
    speed = float(cfg["speed"])
    grav = 540.0 * float(cfg["gravity"])
    gap_rad = math.radians(float(cfg["gap_deg"]))
    palette = cfg["palette"]

    total_frames = int(cfg["duration"] * FPS)
    substeps = 6
    sub_dt = 1.0 / (FPS * substeps)

    def _spawn_wave(wave_idx: int) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        r_min = max(56.0, ball_r * 3.4)
        r_max = 248.0
        rings: List[Dict[str, Any]] = []
        for i in range(ring_count):
            frac = i / float(max(1, ring_count - 1))
            rad = r_min + frac * (r_max - r_min)
            # Небольшой сдвиг фазы палитры на каждой волне
            color = _sample_palette(palette, (frac + wave_idx * 0.23) % 1.0)
            direction = 1.0 if (i % 2 == 0) else -1.0
            omega = direction * (0.95 + 0.55 * (1.0 - frac) + rng.uniform(-0.15, 0.15)) * speed
            # Внутренним кольцам даём чуть шире проём, чтобы темп побега был динамичным
            local_gap = gap_rad * (1.18 - 0.25 * frac)
            rings.append({
                "r": rad,
                "angle": rng.uniform(0.0, 2.0 * math.pi),
                "omega": omega,
                "gap": local_gap,
                "color": color,
                "alive": True,
                "flash": 0.0,
            })

        balls: List[Dict[str, Any]] = []
        for b in range(ball_count):
            ang = rng.uniform(-0.9, 0.9) - math.pi * 0.5
            spd = (250.0 + rng.uniform(20.0, 90.0)) * speed
            offset = (b - (ball_count - 1) * 0.5) * (ball_r * 1.6)
            balls.append({
                "x": cx + offset,
                "y": cy - 10.0 + rng.uniform(-8.0, 8.0),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "color": _sample_palette(palette, (b / float(max(1, ball_count)))),
                "trail": [],
            })
        return rings, balls

    wave_idx = 0
    rings, balls = _spawn_wave(wave_idx)
    particles: List[_Particle] = []
    note_step = 0
    respawn_timer = 0.0

    for frame_i in range(total_frames):
        sim_t = frame_i / float(FPS)

        for _ in range(substeps):
            for rg in rings:
                if rg["alive"]:
                    rg["angle"] = (rg["angle"] + rg["omega"] * sub_dt) % (2.0 * math.pi)
                    if rg["flash"] > 0.0:
                        rg["flash"] = max(0.0, rg["flash"] - sub_dt * 4.5)

            active_rings = [rg for rg in rings if rg["alive"]]
            if not active_rings:
                respawn_timer += sub_dt
                if respawn_timer >= 0.45:
                    wave_idx += 1
                    rings, balls = _spawn_wave(wave_idx)
                    respawn_timer = 0.0
                    events.append((sim_t, "burst", note_step, 0.0))
                continue

            min_spd = 240.0 * speed
            max_spd = 620.0 * speed

            for bl in balls:
                bl["vy"] += grav * sub_dt
                bl["x"] += bl["vx"] * sub_dt
                bl["y"] += bl["vy"] * sub_dt

                dx = bl["x"] - cx
                dy = bl["y"] - cy
                dist = math.hypot(dx, dy)
                if dist < 1e-4:
                    continue
                nx, ny = dx / dist, dy / dist
                theta = math.atan2(dy, dx)

                # Находим ближайшее внутреннее живое кольцо, удерживающее шарик
                for rg in active_rings:
                    if not rg["alive"]:
                        continue
                    R = rg["r"]
                    if dist + ball_r >= R - 2.0 and dist - ball_r <= R + 6.0:
                        # Шар подошёл к этому кольцу изнутри
                        vr = bl["vx"] * nx + bl["vy"] * ny
                        if vr <= 0.0:
                            continue
                        diff = abs(_angle_diff(theta, rg["angle"]))
                        if diff <= rg["gap"] * 0.52:
                            # ПОБЕГ! Кольцо взрывается на светящиеся частицы
                            rg["alive"] = False
                            events.append((sim_t, "break", note_step + 2, (bl["x"] - cx) / (WIDTH * 0.5)))
                            note_step += 1
                            n_sparks = 42
                            for k in range(n_sparks):
                                a = (2.0 * math.pi * k / n_sparks) + rng.uniform(-0.08, 0.08)
                                sp = rng.uniform(95.0, 265.0)
                                particles.append(_Particle(
                                    cx + math.cos(a) * R,
                                    cy + math.sin(a) * R,
                                    math.cos(a) * sp,
                                    math.sin(a) * sp - 40.0,
                                    rg["color"],
                                    rng.uniform(0.35, 0.72),
                                    rng.uniform(2.2, 4.2),
                                ))
                            # Лёгкий импульс после прорыва
                            bl["vx"] *= 1.03
                            bl["vy"] *= 1.03
                            break
                        else:
                            # Упругий отскок от дуги кольца + лёгкое подкручивание
                            bl["x"] = cx + nx * (R - ball_r - 2.2)
                            bl["y"] = cy + ny * (R - ball_r - 2.2)
                            tang_kick = rg["omega"] * R * 0.14 + rng.uniform(-22.0, 22.0)
                            tx, ty = -ny, nx
                            bl["vx"] = bl["vx"] - 2.02 * vr * nx + tx * tang_kick * 0.25
                            bl["vy"] = bl["vy"] - 2.02 * vr * ny + ty * tang_kick * 0.25
                            cur_spd = math.hypot(bl["vx"], bl["vy"])
                            if cur_spd < min_spd:
                                k = min_spd / max(1e-3, cur_spd)
                                bl["vx"] *= k
                                bl["vy"] *= k
                            elif cur_spd > max_spd:
                                k = max_spd / cur_spd
                                bl["vx"] *= k
                                bl["vy"] *= k
                            rg["flash"] = 1.0
                            events.append((sim_t, "bounce", note_step, (bl["x"] - cx) / (WIDTH * 0.5)))
                            note_step += 1
                            for _sp in range(8):
                                ang_sp = theta + math.pi + rng.uniform(-1.0, 1.0)
                                spd_sp = rng.uniform(70.0, 190.0)
                                particles.append(_Particle(
                                    cx + nx * R,
                                    cy + ny * R,
                                    math.cos(ang_sp) * spd_sp,
                                    math.sin(ang_sp) * spd_sp,
                                    _brighten(rg["color"], 1.2),
                                    rng.uniform(0.22, 0.45),
                                    2.4,
                                ))
                            break

                # Мягкое ограничение, если шар вылетел к краям кадра в момент респауна
                if bl["x"] < ball_r + 12:
                    bl["x"] = ball_r + 12
                    bl["vx"] = abs(bl["vx"])
                elif bl["x"] > WIDTH - ball_r - 12:
                    bl["x"] = WIDTH - ball_r - 12
                    bl["vx"] = -abs(bl["vx"])
                if bl["y"] < ball_r + 12:
                    bl["y"] = ball_r + 12
                    bl["vy"] = abs(bl["vy"])
                elif bl["y"] > HEIGHT - ball_r - 12:
                    bl["y"] = HEIGHT - ball_r - 12
                    bl["vy"] = -abs(bl["vy"])

        # Обновляем шлейф раз в кадр
        for bl in balls:
            bl["trail"].append((bl["x"], bl["y"]))
            if len(bl["trail"]) > 16:
                bl["trail"].pop(0)

        # Отрисовка кадра
        base = np.full((HEIGHT, WIDTH, 3), (8, 4, 4), dtype=np.uint8)
        glow = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)

        for rg in rings:
            if not rg["alive"]:
                continue
            col = _brighten(rg["color"], 1.0 + 0.6 * rg["flash"]) if rg["flash"] > 0.02 else rg["color"]
            start_a = rg["angle"] + rg["gap"] * 0.5
            end_a = rg["angle"] + 2.0 * math.pi - rg["gap"] * 0.5
            _draw_arc_poly(glow, cx, cy, rg["r"], start_a, end_a, col, 6)
            _draw_arc_poly(base, cx, cy, rg["r"], start_a, end_a, _brighten(col, 1.15), 3)

        particles = _step_and_draw_particles(particles, 1.0 / FPS, base, glow)

        for bl in balls:
            _draw_ball(base, glow, bl["x"], bl["y"], ball_r, bl["trail"], bl["color"])

        yield _apply_bloom(base, glow)


# ---------------------------------------------------------------------------
# Mode 2: Neon Spiral Hex-Breaker (@chaoslab7 style)
# ---------------------------------------------------------------------------

def _iter_spiral_frames(cfg: Dict[str, Any], rng: random.Random,
                        events: List[Tuple[float, str, int, float]]):
    cx, cy = WIDTH * 0.5, HEIGHT * 0.5
    turns = max(3, min(6, int(round(cfg["ring_count"] / 2.2))))
    ball_count = cfg["ball_count"]
    ball_r = float(max(8, min(16, cfg["ball_size"])))
    speed = float(cfg["speed"])
    palette = cfg["palette"]

    r_outer = 236.0
    r_inner = 42.0
    theta_max = turns * 2.0 * math.pi
    channel_w = (r_outer - r_inner) / float(turns)
    half_ch = channel_w * 0.44

    # Предрасчёт координат стенок спирали (внутренняя и внешняя направляющие)
    def _spiral_pt(th: float, r_offset: float = 0.0) -> Tuple[float, float]:
        frac = th / theta_max  # 0 = центр, 1 = край
        r = r_inner + frac * (r_outer - r_inner) + r_offset
        return cx + math.cos(th) * r, cy + math.sin(th) * r

    wall_thetas = np.linspace(0.0, theta_max + 2.0 * math.pi, turns * 90, dtype=np.float32)
    wall_pts: List[Tuple[int, int]] = []
    for th in wall_thetas:
        frac = float(th) / theta_max
        r = r_inner + frac * (r_outer - r_inner) - channel_w * 0.5
        if r >= r_inner - 6.0 and r <= r_outer + channel_w * 0.52:
            wall_pts.append((int(round(cx + math.cos(th) * r)), int(round(cy + math.sin(th) * r))))
    wall_arr = np.array(wall_pts, dtype=np.int32).reshape((-1, 1, 2))

    # Предрасчёт сотовой сетки вдоль спирального канала
    def _build_cells(wave_idx: int) -> List[Dict[str, Any]]:
        cells: List[Dict[str, Any]] = []
        th = theta_max - 0.12
        hex_r = max(8.0, min(14.5, channel_w * 0.29))
        spacing = hex_r * 1.95
        idx = 0
        while th > 0.35:
            frac = th / theta_max
            r = r_inner + frac * (r_outer - r_inner)
            px = cx + math.cos(th) * r
            py = cy + math.sin(th) * r
            col = _sample_palette(palette, (1.0 - frac + wave_idx * 0.27) % 1.0)
            cells.append({
                "th": th,
                "x": px,
                "y": py,
                "r": hex_r,
                "color": col,
                "alive": True,
                "idx": idx,
            })
            dth = spacing / max(28.0, r)
            th -= dth
            idx += 1
        return cells

    def _spawn_balls(wave_idx: int) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for b in range(ball_count):
            start_th = theta_max - 0.05 - b * 1.25
            px, py = _spiral_pt(max(0.4, start_th))
            out.append({
                "th": max(0.4, start_th),
                "wobble_phase": rng.uniform(0.0, 2.0 * math.pi),
                "wobble_freq": 6.5 + rng.uniform(-1.0, 1.5),
                "x": px,
                "y": py,
                "color": _sample_palette(palette, (0.15 + b * 0.25 + wave_idx * 0.2) % 1.0),
                "trail": [],
            })
        return out

    wave_idx = 0
    cells = _build_cells(wave_idx)
    balls = _spawn_balls(wave_idx)
    particles: List[_Particle] = []
    note_step = 0
    core_pulse = 0.0
    rail_flash = 0.0

    total_frames = int(cfg["duration"] * FPS)
    substeps = 4
    sub_dt = 1.0 / (FPS * substeps)
    # Линейная скорость движения по спирали (px/s)
    linear_spd = 175.0 * speed

    for frame_i in range(total_frames):
        sim_t = frame_i / float(FPS)
        core_pulse = max(0.0, core_pulse - 0.07)
        rail_flash = max(0.0, rail_flash - 0.08)

        for _ in range(substeps):
            reset_needed = False
            for bl in balls:
                frac = bl["th"] / theta_max
                r = r_inner + frac * (r_outer - r_inner)
                # Движемся по спирали внутрь с постоянной линейной скоростью + живые отскоки от стенок канала
                dth = (linear_spd / max(36.0, r)) * sub_dt
                bl["th"] -= dth
                bl["wobble_phase"] += bl["wobble_freq"] * speed * sub_dt
                lat = math.sin(bl["wobble_phase"]) * max(2.0, half_ch - ball_r * 0.65)
                px, py = _spiral_pt(max(0.0, bl["th"]), lat)
                bl["x"], bl["y"] = px, py

                # Разрушаем соты по пути шара
                hit_rad_sq = (ball_r + 12.0) ** 2
                for cell in cells:
                    if not cell["alive"]:
                        continue
                    dx = px - cell["x"]
                    dy = py - cell["y"]
                    if dx * dx + dy * dy <= hit_rad_sq:
                        cell["alive"] = False
                        rail_flash = 0.55
                        events.append((sim_t, "bounce", note_step, (px - cx) / (WIDTH * 0.5)))
                        note_step += 1
                        for _k in range(8):
                            a = rng.uniform(0.0, 2.0 * math.pi)
                            sp = rng.uniform(75.0, 200.0)
                            particles.append(_Particle(
                                cell["x"], cell["y"],
                                math.cos(a) * sp, math.sin(a) * sp,
                                _brighten(cell["color"], 1.2),
                                rng.uniform(0.24, 0.50),
                                rng.uniform(2.0, 3.6),
                            ))

                # Достиг ядра в центре!
                if bl["th"] <= 0.25:
                    core_pulse = 1.0
                    events.append((sim_t, "burst", note_step + 4, 0.0))
                    note_step += 2
                    for k in range(56):
                        a = (2.0 * math.pi * k / 56.0) + rng.uniform(-0.08, 0.08)
                        sp = rng.uniform(110.0, 320.0)
                        particles.append(_Particle(
                            cx, cy,
                            math.cos(a) * sp, math.sin(a) * sp,
                            _sample_palette(palette, (k / 56.0 + wave_idx * 0.2) % 1.0),
                            rng.uniform(0.40, 0.85),
                            rng.uniform(2.5, 4.8),
                        ))
                    reset_needed = True
                    break

            if reset_needed:
                wave_idx += 1
                cells = _build_cells(wave_idx)
                balls = _spawn_balls(wave_idx)

        for bl in balls:
            bl["trail"].append((bl["x"], bl["y"]))
            if len(bl["trail"]) > 15:
                bl["trail"].pop(0)

        base = np.full((HEIGHT, WIDTH, 3), (8, 4, 4), dtype=np.uint8)
        glow = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)

        # Спиральный рельс с неоновым свечением
        rail_col = _sample_palette(palette, (0.1 + wave_idx * 0.27) % 1.0)
        rail_draw = _brighten(rail_col, 1.0 + rail_flash * 0.4)
        cv2.polylines(glow, [wall_arr], False, rail_draw, 6, cv2.LINE_AA)
        cv2.polylines(base, [wall_arr], False, _brighten(rail_draw, 1.1), 2, cv2.LINE_AA)

        # Разрушаемые соты
        for cell in cells:
            if not cell["alive"]:
                continue
            c = cell["color"]
            fill_c = (c[0] // 4, c[1] // 4, c[2] // 4)
            _draw_hex(base, cell["x"], cell["y"], cell["r"], cell["th"], c, fill_c, 2)
            _draw_hex(glow, cell["x"], cell["y"], cell["r"], cell["th"], c, None, 2)

        # Вращающийся кристалл-ядро в центре
        gem_r = 22.0 + core_pulse * 12.0 + math.sin(sim_t * 5.0) * 2.5
        gem_rot = sim_t * 2.2 * speed
        gem_col = _sample_palette(palette, (0.85 + wave_idx * 0.27) % 1.0)
        gem_pts = []
        for k in range(4):
            a = gem_rot + k * (math.pi * 0.5)
            rad = gem_r if k % 2 == 0 else gem_r * 0.68
            gem_pts.append([int(round(cx + math.cos(a) * rad)), int(round(cy + math.sin(a) * rad))])
        gem_arr = np.array(gem_pts, dtype=np.int32).reshape((-1, 1, 2))
        cv2.fillConvexPoly(glow, gem_arr, gem_col, cv2.LINE_AA)
        cv2.fillConvexPoly(base, gem_arr, _brighten(gem_col, 1.35), cv2.LINE_AA)
        cv2.polylines(base, [gem_arr], True, (255, 255, 255), 2, cv2.LINE_AA)

        particles = _step_and_draw_particles(particles, 1.0 / FPS, base, glow)
        for bl in balls:
            _draw_ball(base, glow, bl["x"], bl["y"], ball_r, bl["trail"], bl["color"])

        yield _apply_bloom(base, glow)


# ---------------------------------------------------------------------------
# Mode 3: Growing Ball Neon Arena
# ---------------------------------------------------------------------------

def _iter_grow_frames(cfg: Dict[str, Any], rng: random.Random,
                      events: List[Tuple[float, str, int, float]]):
    cx, cy = WIDTH * 0.5, HEIGHT * 0.5
    arena_r = 236.0
    ball_count = cfg["ball_count"]
    base_ball_r = float(cfg["ball_size"])
    speed = float(cfg["speed"])
    grav = 560.0 * float(cfg["gravity"])
    palette = cfg["palette"]
    growth_step = 2.0 + (cfg["ring_count"] - 5) * 0.16
    max_ball_r = arena_r * (0.64 if ball_count == 1 else 0.40)

    def _make_balls(wave_idx: int) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for b in range(ball_count):
            ang = rng.uniform(-0.85, 0.85) - math.pi * 0.5
            spd = (290.0 + rng.uniform(15.0, 80.0)) * speed
            offset = (b - (ball_count - 1) * 0.5) * (base_ball_r * 3.0)
            out.append({
                "x": cx + offset,
                "y": cy - 35.0,
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "r": base_ball_r,
                "color": _sample_palette(palette, (b / float(max(1, ball_count)) + wave_idx * 0.25) % 1.0),
                "trail": [],
            })
        return out

    wave_idx = 0
    balls = _make_balls(wave_idx)
    particles: List[_Particle] = []
    ring_flash = 0.0
    note_step = 0

    total_frames = int(cfg["duration"] * FPS)
    substeps = 6
    sub_dt = 1.0 / (FPS * substeps)

    for frame_i in range(total_frames):
        sim_t = frame_i / float(FPS)
        ring_flash = max(0.0, ring_flash - 0.09)

        for _ in range(substeps):
            min_spd = 260.0 * speed
            max_spd = 660.0 * speed
            for bl in balls:
                bl["vy"] += grav * sub_dt
                bl["x"] += bl["vx"] * sub_dt
                bl["y"] += bl["vy"] * sub_dt
                dx = bl["x"] - cx
                dy = bl["y"] - cy
                dist = math.hypot(dx, dy)
                if dist + bl["r"] >= arena_r - 2.0 and dist > 1e-4:
                    nx, ny = dx / dist, dy / dist
                    bl["x"] = cx + nx * (arena_r - bl["r"] - 2.2)
                    bl["y"] = cy + ny * (arena_r - bl["r"] - 2.2)
                    vr = bl["vx"] * nx + bl["vy"] * ny
                    if vr > 0.0:
                        tx, ty = -ny, nx
                        kick = rng.uniform(-35.0, 35.0)
                        bl["vx"] = bl["vx"] - 2.03 * vr * nx + tx * kick * 0.25
                        bl["vy"] = bl["vy"] - 2.03 * vr * ny + ty * kick * 0.25
                        spd = math.hypot(bl["vx"], bl["vy"])
                        if spd < min_spd:
                            k = min_spd / max(1e-3, spd)
                            bl["vx"] *= k
                            bl["vy"] *= k
                        elif spd > max_spd:
                            k = max_spd / spd
                            bl["vx"] *= k
                            bl["vy"] *= k

                        # Шар растёт и меняет оттенок при каждом отскоке
                        bl["r"] += growth_step
                        ring_flash = 1.0
                        bl["color"] = _sample_palette(palette, (note_step * 0.07) % 1.0)
                        events.append((sim_t, "bounce", note_step, (bl["x"] - cx) / (WIDTH * 0.5)))
                        note_step += 1

                        for _sp in range(12):
                            a = math.atan2(dy, dx) + math.pi + rng.uniform(-1.1, 1.1)
                            sp = rng.uniform(90.0, 240.0)
                            particles.append(_Particle(
                                cx + nx * arena_r, cy + ny * arena_r,
                                math.cos(a) * sp, math.sin(a) * sp,
                                _brighten(bl["color"], 1.2),
                                rng.uniform(0.25, 0.52),
                                rng.uniform(2.2, 4.0),
                            ))

                        # Достиг максимума — салют и новый цикл!
                        if bl["r"] >= max_ball_r:
                            events.append((sim_t, "burst", note_step + 3, 0.0))
                            for k in range(48):
                                a = (2.0 * math.pi * k / 48.0) + rng.uniform(-0.08, 0.08)
                                sp = rng.uniform(110.0, 310.0)
                                particles.append(_Particle(
                                    bl["x"], bl["y"],
                                    math.cos(a) * sp, math.sin(a) * sp,
                                    _sample_palette(palette, (k / 48.0 + wave_idx * 0.2) % 1.0),
                                    rng.uniform(0.4, 0.8),
                                    rng.uniform(2.5, 4.6),
                                ))
                            bl["r"] = base_ball_r
                            bl["x"], bl["y"] = cx, cy - 30.0
                            bl["trail"].clear()
                            wave_idx += 1

        for bl in balls:
            bl["trail"].append((bl["x"], bl["y"]))
            if len(bl["trail"]) > 20:
                bl["trail"].pop(0)

        base = np.full((HEIGHT, WIDTH, 3), (8, 4, 4), dtype=np.uint8)
        glow = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)

        # Неоновая арена с плавным переливом цвета
        arena_col = _sample_palette(palette, (sim_t * 0.12) % 1.0)
        arena_draw = _brighten(arena_col, 1.0 + ring_flash * 0.55)
        cv2.circle(glow, (int(cx), int(cy)), int(arena_r), arena_draw, 8, cv2.LINE_AA)
        cv2.circle(base, (int(cx), int(cy)), int(arena_r), _brighten(arena_draw, 1.15), 3, cv2.LINE_AA)

        particles = _step_and_draw_particles(particles, 1.0 / FPS, base, glow)
        for bl in balls:
            _draw_ball(base, glow, bl["x"], bl["y"], bl["r"], bl["trail"], bl["color"])

        yield _apply_bloom(base, glow)


# ---------------------------------------------------------------------------
# Mode 4: Honeycomb Hive — мёдовые соты, лопающиеся при касании шарика
# ---------------------------------------------------------------------------

def _iter_honeycomb_frames(cfg: Dict[str, Any], rng: random.Random,
                           events: List[Tuple[float, str, int, float]]):
    cx, cy = WIDTH * 0.5, HEIGHT * 0.5
    ball_count = cfg["ball_count"]
    ball_r = float(cfg["ball_size"])
    speed = float(cfg["speed"])
    grav = 430.0 * float(cfg["gravity"])
    sound_reactive = bool(cfg.get("sound_reactive", True))
    palette = cfg["palette"]

    # Чем больше ring_count, тем мельче и чаще соты
    hex_r = max(12.0, 30.0 - (float(cfg["ring_count"]) - 5) * 1.05)
    hit_rad = hex_r + ball_r

    def _build_cells(wave_idx: int) -> List[Dict[str, Any]]:
        cells: List[Dict[str, Any]] = []
        h = math.sqrt(3.0) * hex_r
        px_pitch = 1.5 * hex_r
        py_pitch = h
        cols = int(math.ceil(WIDTH / px_pitch)) + 2
        rows = int(math.ceil(HEIGHT / py_pitch)) + 2
        start_x = cx - (cols * px_pitch) * 0.5
        start_y = cy - (rows * py_pitch) * 0.5
        idx = 0
        for row in range(rows):
            offset_x = (row % 2) * (px_pitch * 0.5)
            for col in range(cols):
                x = start_x + col * px_pitch + offset_x
                y = start_y + row * py_pitch
                frac = (col + row) / float(max(1, cols + rows))
                cells.append({
                    "x": x,
                    "y": y,
                    "r": hex_r,
                    "color": _sample_palette(palette, (frac + wave_idx * 0.18) % 1.0),
                    "alive": True,
                    "idx": idx,
                    "flash": 0.0,
                })
                idx += 1
        return cells

    def _spawn_balls() -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for b in range(ball_count):
            ang = rng.uniform(-0.9, 0.9) - math.pi * 0.5
            spd = (260.0 + rng.uniform(20.0, 90.0)) * speed
            out.append({
                "x": cx + rng.uniform(-70.0, 70.0),
                "y": cy + rng.uniform(-70.0, 70.0),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "color": _sample_palette(palette, b / float(max(1, ball_count))),
                "trail": [],
            })
        return out

    wave_idx = 0
    cells = _build_cells(wave_idx)
    balls = _spawn_balls()
    particles: List[_Particle] = []
    pulse = 0.0
    note_step = 0

    total_frames = int(cfg["duration"] * FPS)
    substeps = 4
    sub_dt = 1.0 / (FPS * substeps)
    min_spd = 210.0 * speed
    max_spd = 540.0 * speed

    for frame_i in range(total_frames):
        sim_t = frame_i / float(FPS)
        pulse = max(0.0, pulse - 0.10)
        events_before = len(events)

        for _ in range(substeps):
            for bl in balls:
                bl["vy"] += grav * sub_dt
                bl["x"] += bl["vx"] * sub_dt
                bl["y"] += bl["vy"] * sub_dt

                if bl["x"] < ball_r:
                    bl["x"] = ball_r
                    bl["vx"] = abs(bl["vx"])
                elif bl["x"] > WIDTH - ball_r:
                    bl["x"] = WIDTH - ball_r
                    bl["vx"] = -abs(bl["vx"])
                if bl["y"] < ball_r:
                    bl["y"] = ball_r
                    bl["vy"] = abs(bl["vy"])
                elif bl["y"] > HEIGHT - ball_r:
                    bl["y"] = HEIGHT - ball_r
                    bl["vy"] = -abs(bl["vy"])

                hit_rad_sq = hit_rad * hit_rad
                for cell in cells:
                    if not cell["alive"]:
                        continue
                    dx = bl["x"] - cell["x"]
                    dy = bl["y"] - cell["y"]
                    if dx * dx + dy * dy <= hit_rad_sq:
                        cell["alive"] = False
                        cell["flash"] = 1.0
                        if sound_reactive:
                            pulse = 1.0
                        events.append((sim_t, "break", note_step,
                                       (cell["x"] - cx) / (WIDTH * 0.5)))
                        note_step += 1
                        for _k in range(10):
                            a = rng.uniform(0.0, 2.0 * math.pi)
                            sp = rng.uniform(60.0, 180.0)
                            particles.append(_Particle(
                                cell["x"], cell["y"],
                                math.cos(a) * sp, math.sin(a) * sp,
                                _brighten(cell["color"], 1.3),
                                rng.uniform(0.25, 0.55),
                                rng.uniform(2.0, 3.8),
                            ))
                        dist = math.hypot(dx, dy) or 1e-4
                        nx, ny = dx / dist, dy / dist
                        bl["vx"] = -nx * min_spd * 0.6 + rng.uniform(-30.0, 30.0)
                        bl["vy"] = -ny * min_spd * 0.6 + rng.uniform(-30.0, 30.0)
                        break

            if not any(cell["alive"] for cell in cells):
                wave_idx += 1
                cells = _build_cells(wave_idx)
                events.append((sim_t, "burst", note_step + 2, 0.0))
                note_step += 1

        for bl in balls:
            bl["trail"].append((bl["x"], bl["y"]))
            if len(bl["trail"]) > 14:
                bl["trail"].pop(0)

        base = np.full((HEIGHT, WIDTH, 3), (8, 4, 4), dtype=np.uint8)
        glow = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)

        for cell in cells:
            if not cell["alive"]:
                continue
            col = cell["color"]
            if pulse > 0.02:
                col = _brighten(col, 1.0 + 0.6 * pulse)
            fill_c = (col[0] // 5, col[1] // 5, col[2] // 5)
            _draw_hex(base, cell["x"], cell["y"], cell["r"], cell["flash"] * 0.4,
                      col, fill_c, 2)
            _draw_hex(glow, cell["x"], cell["y"], cell["r"], cell["flash"] * 0.4,
                      col, None, 2)
            cell["flash"] = max(0.0, cell["flash"] - 0.14)

        particles = _step_and_draw_particles(particles, 1.0 / FPS, base, glow)
        for bl in balls:
            _draw_ball(base, glow, bl["x"], bl["y"], ball_r, bl["trail"], bl["color"])

        yield _apply_bloom(base, glow)


# ---------------------------------------------------------------------------
# Mode 5: Bubbles — пузыри, всплывающие кверху и лопающиеся под музыку
# ---------------------------------------------------------------------------

def _iter_bubbles_frames(cfg: Dict[str, Any], rng: random.Random,
                         events: List[Tuple[float, str, int, float]]):
    cx, cy = WIDTH * 0.5, HEIGHT * 0.5
    ball_count = cfg["ball_count"]
    speed = float(cfg["speed"])
    sound_reactive = bool(cfg.get("sound_reactive", True))
    palette = cfg["palette"]

    def _spawn_bubble() -> Dict[str, Any]:
        r = float(rng.uniform(10.0, 18.0))
        return {
            "x": rng.uniform(r, WIDTH - r),
            "y": HEIGHT + r + rng.uniform(0.0, 70.0),
            "vx": rng.uniform(-40.0, 40.0),
            "vy": -(50.0 + rng.uniform(0.0, 50.0)) * speed,
            "r": r,
            "color": _sample_palette(palette, rng.random()),
            "phase": rng.uniform(0.0, 2.0 * math.pi),
            "phase_freq": 3.0 + rng.uniform(-1.0, 1.0),
            "alive": True,
        }

    bubbles = [_spawn_bubble() for _ in range(ball_count)]
    particles: List[_Particle] = []
    pulse = 0.0
    note_step = 0
    pop_acc = 0.0

    total_frames = int(cfg["duration"] * FPS)
    substeps = 4
    sub_dt = 1.0 / (FPS * substeps)

    for frame_i in range(total_frames):
        sim_t = frame_i / float(FPS)
        pulse = max(0.0, pulse - 0.09)
        events_before = len(events)
        pop_acc += sub_dt * 3.5

        for bl in bubbles:
            if not bl["alive"]:
                continue
            bl["phase"] += bl["phase_freq"] * speed * sub_dt
            bl["x"] += bl["vx"] * sub_dt + math.sin(bl["phase"]) * 24.0 * speed * sub_dt
            bl["y"] += bl["vy"] * sub_dt

            if bl["x"] < bl["r"]:
                bl["x"] = bl["r"]
                bl["vx"] = abs(bl["vx"])
            elif bl["x"] > WIDTH - bl["r"]:
                bl["x"] = WIDTH - bl["r"]
                bl["vx"] = -abs(bl["vx"])

            popped = bl["y"] < -bl["r"]
            if not popped and pop_acc >= 0.15:
                pop_acc = 0.0
                if rng.random() < 0.09:
                    popped = True
            if popped:
                bl["alive"] = False
                if sound_reactive:
                    pulse = 1.0
                events.append((sim_t, "break", note_step,
                               (bl["x"] - cx) / (WIDTH * 0.5)))
                note_step += 1
                for _k in range(14):
                    a = rng.uniform(0.0, 2.0 * math.pi)
                    sp = rng.uniform(50.0, 160.0)
                    particles.append(_Particle(
                        bl["x"], bl["y"],
                        math.cos(a) * sp, math.sin(a) * sp,
                        _brighten(bl["color"], 1.4),
                        rng.uniform(0.3, 0.6),
                        rng.uniform(2.2, 4.0),
                    ))
                newb = _spawn_bubble()
                newb["y"] = HEIGHT + newb["r"]
                bl.update(newb)
                bl["alive"] = True

        for i in range(len(bubbles)):
            a = bubbles[i]
            if not a["alive"]:
                continue
            for j in range(i + 1, len(bubbles)):
                b = bubbles[j]
                if not b["alive"]:
                    continue
                dx = a["x"] - b["x"]
                dy = a["y"] - b["y"]
                min_d = a["r"] + b["r"]
                if dx * dx + dy * dy < min_d * min_d and min_d > 0:
                    dist = math.hypot(dx, dy) or 1e-4
                    nx, ny = dx / dist, dy / dist
                    overlap = min_d - dist
                    a["x"] += nx * overlap * 0.5
                    a["y"] += ny * overlap * 0.5
                    b["x"] -= nx * overlap * 0.5
                    b["y"] -= ny * overlap * 0.5
                    avx, avy = a["vx"], a["vy"]
                    bvx, bvy = b["vx"], b["vy"]
                    kn = 1.1 * ((avx - bvx) * nx + (avy - bvy) * ny) * 0.5
                    a["vx"] = avx - kn * nx
                    a["vy"] = avy - kn * ny
                    b["vx"] = bvx + kn * nx
                    b["vy"] = bvy + kn * ny
                    if sound_reactive:
                        pulse = 1.0
                    events.append((sim_t, "bounce", note_step,
                                   (a["x"] - cx) / (WIDTH * 0.5)))
                    note_step += 1

        base = np.full((HEIGHT, WIDTH, 3), (8, 4, 4), dtype=np.uint8)
        glow = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)

        for bl in bubbles:
            if not bl["alive"]:
                continue
            scale = 1.0 + 0.45 * pulse
            r = max(2.0, bl["r"] * scale)
            col = bl["color"]
            if pulse > 0.02:
                col = _brighten(col, 1.0 + 0.5 * pulse)
            ix = int(round(bl["x"]))
            iy = int(round(bl["y"]))
            ir = int(round(r))
            overlay = base.copy()
            cv2.circle(overlay, (ix, iy), ir, col, -1, cv2.LINE_AA)
            cv2.addWeighted(overlay, 0.30, base, 0.70, 0.0, base)
            cv2.circle(glow, (ix, iy), ir + 5, col, -1, cv2.LINE_AA)
            cv2.circle(base, (ix, iy), ir, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.circle(base, (ix, iy), ir, col, 1, cv2.LINE_AA)
            hl = max(1, int(round(r * 0.28)))
            cv2.circle(base, (int(round(bl["x"] - r * 0.42)),
                              int(round(bl["y"] - r * 0.42))), hl,
                       (255, 255, 255), -1, cv2.LINE_AA)

        particles = _step_and_draw_particles(particles, 1.0 / FPS, base, glow)
        yield _apply_bloom(base, glow)


def _iter_wavefield_frames(cfg: Dict[str, Any], rng: random.Random,
                            events: List[Tuple[float, str, int, float]]):
    """Неоновое волновое поле с одним прыгающим шариком."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    sound_reactive = bool(cfg.get("sound_reactive", True))
    ball_r = 16.0
    bx, by = WIDTH * 0.5, HEIGHT * 0.5
    vx, vy = rng.uniform(-60, 60), rng.uniform(-40, 40)
    t = 0.0
    total_frames = int(cfg["duration"] * FPS)
    for frame_i in range(total_frames):
        sim_t = frame_i / float(FPS)
        frame = np.full((HEIGHT, WIDTH, 3), 10, dtype=np.uint8)
        for i in range(0, WIDTH + 1, 10):
            yy = int(HEIGHT * 0.5 + 40 * math.sin((i / 40.0) + t * 1.2) +
                     20 * math.sin((i / 23.0) + t * 0.7))
            cv2.line(frame, (0, yy), (WIDTH, HEIGHT - yy),
                     _sample_palette(palette, (i / WIDTH + sim_t * 0.1) % 1.0), 2)
        bx += vx / FPS
        by += vy / FPS
        if bx < ball_r: bx = ball_r; vx = abs(vx)
        if bx > WIDTH - ball_r: bx = WIDTH - ball_r; vx = -abs(vx)
        if by < ball_r: by = ball_r; vy = abs(vy); events.append((sim_t, "bounce", 0, 0))
        if by > HEIGHT - ball_r: by = HEIGHT - ball_r; vy = -abs(vy); events.append((sim_t, "bounce", 0, 0))
        cv2.circle(frame, (int(bx), int(by)), int(ball_r), _sample_palette(palette, (sim_t * 0.3) % 1.0), -1)
        if sound_reactive:
            pass
        t += 1.0 / FPS
        yield frame


def _iter_gridfield_frames(cfg: Dict[str, Any], rng: random.Random,
                           events: List[Tuple[float, str, int, float]]):
    """Неоновая сетка, скроллящая вертикально, с прыгающим шариком."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    sound_reactive = bool(cfg.get("sound_reactive", True))
    ball_r = 16.0
    bx, by = WIDTH * 0.5, HEIGHT * 0.5
    vx, vy = rng.uniform(-60, 60), rng.uniform(-40, 40)
    t = 0.0
    total_frames = int(cfg["duration"] * FPS)
    for frame_i in range(total_frames):
        sim_t = frame_i / float(FPS)
        frame = np.full((HEIGHT, WIDTH, 3), 10, dtype=np.uint8)
        # вертикальный скролл сетки
        for i in range(0, WIDTH + 1, 20):
            phase = (i / 40.0) + t * 0.8
            yy = int(HEIGHT * 0.5 + 30 * math.sin(phase) + 15 * math.sin((i / 23.0) + t * 0.5))
            col = _sample_palette(palette, (i / WIDTH + sim_t * 0.1) % 1.0)
            cv2.line(frame, (i, 0), (i, HEIGHT), col, 1)
            cv2.line(frame, (0, yy), (WIDTH, yy), col, 1)
        # шарик
        bx += vx / FPS
        by += vy / FPS
        if bx < ball_r: bx = ball_r; vx = abs(vx)
        if bx > WIDTH - ball_r: bx = WIDTH - ball_r; vx = -abs(vx)
        if by < ball_r: by = ball_r; vy = abs(vy); events.append((sim_t, "bounce", 0, 0))
        if by > HEIGHT - ball_r: by = HEIGHT - ball_r; vy = -abs(vy); events.append((sim_t, "bounce", 0, 0))
        cv2.circle(frame, (int(bx), int(by)), int(ball_r), _sample_palette(palette, (sim_t * 0.3) % 1.0), -1)
        if sound_reactive:
            pass
        t += 1.0 / FPS
        yield frame


def _iter_matrix_frames(cfg: Dict[str, Any], rng: random.Random,
                        events: List[Tuple[float, str, int, float]]):
    """Digital rain: падающие колонки с шариком, палитровые цвета."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    sound_reactive = bool(cfg.get("sound_reactive", True))
    ball_r = 16.0
    bx, by = WIDTH * 0.5, HEIGHT * 0.5
    vx, vy = rng.uniform(-60, 60), rng.uniform(-40, 40)
    t = 0.0
    total_frames = int(cfg["duration"] * FPS)
    # состояние колонок: список (x, y, length, speed, color_index)
    cols = []
    n_cols = max(8, WIDTH // 24)
    for i in range(n_cols):
        cols.append({
            "x": rng.uniform(0, WIDTH),
            "y": rng.uniform(-HEIGHT, 0),
            "len": rng.uniform(40, 140),
            "spd": rng.uniform(20, 60) * speed,
            "ci": rng.randint(0, len(PALETTES[palette]) - 1),
        })
    for frame_i in range(total_frames):
        sim_t = frame_i / float(FPS)
        frame = np.full((HEIGHT, WIDTH, 3), 6, dtype=np.uint8)
        # двигаем и рисуем колонки
        for c in cols:
            c["y"] += c["spd"] / FPS
            if c["y"] - c["len"] > HEIGHT:
                c["y"] = rng.uniform(-80, -20)
                c["len"] = rng.uniform(40, 140)
                c["spd"] = rng.uniform(20, 60) * speed
                c["ci"] = rng.randint(0, len(PALETTES[palette]) - 1)
            col = PALETTES[palette][c["ci"] % len(PALETTES[palette])]
            y_top = int(max(0, c["y"] - c["len"]))
            y_bot = int(min(HEIGHT - 1, c["y"]))
            if y_bot > y_top:
                cv2.line(frame, (int(c["x"]), y_top), (int(c["x"]), y_bot), col, 2)
        # шарик
        bx += vx / FPS
        by += vy / FPS
        if bx < ball_r: bx = ball_r; vx = abs(vx)
        if bx > WIDTH - ball_r: bx = WIDTH - ball_r; vx = -abs(vx)
        if by < ball_r: by = ball_r; vy = abs(vy); events.append((sim_t, "bounce", 0, 0))
        if by > HEIGHT - ball_r: by = HEIGHT - ball_r; vy = -abs(vy); events.append((sim_t, "bounce", 0, 0))
        cv2.circle(frame, (int(bx), int(by)), int(ball_r), (255, 255, 255), -1)
        if sound_reactive:
            pass
        t += 1.0 / FPS
        yield frame


def _iter_neon_waves_frames(cfg: Dict[str, Any], rng: random.Random,
                             events: List[Tuple[float, str, int, float]]):
    """Неоновые волны: бегущие по синусам полосы + шарик."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    ball_r = 14.0
    bx, by = WIDTH / 2, HEIGHT / 2
    vx, vy = rng.uniform(-50, 50), rng.uniform(-30, 30)
    t = 0.0
    total = int(cfg["duration"] * FPS)
    for f in range(total):
        st = f / FPS
        frame = np.full((HEIGHT, WIDTH, 3), 8, dtype=np.uint8)
        for i in range(0, WIDTH + 1, 6):
            off = 40 * math.sin(i / 30.0 + st * 1.4) + 24 * math.sin(i / 15.0 + st * 0.6)
            yy = int(HEIGHT / 2 + off)
            cv2.line(frame, (0, yy), (WIDTH, HEIGHT - yy), _sample_palette(palette, (i / WIDTH + st * 0.08) % 1.0), 2)
        bx += vx / FPS; by += vy / FPS
        if bx < ball_r: bx = ball_r; vx = abs(vx); events.append((st, "bounce", 0, 0))
        if bx > WIDTH - ball_r: bx = WIDTH - ball_r; vx = -abs(vx); events.append((st, "bounce", 0, 0))
        if by < ball_r: by = ball_r; vy = abs(vy); events.append((st, "bounce", 0, 0))
        if by > HEIGHT - ball_r: by = HEIGHT - ball_r; vy = -abs(vy); events.append((st, "bounce", 0, 0))
        cv2.circle(frame, (int(bx), int(by)), int(ball_r), _sample_palette(palette, (st * 0.3) % 1.0), -1)
        t += 1.0 / FPS
        yield frame


def _iter_cosmic_pulse_frames(cfg: Dict[str, Any], rng: random.Random,
                              events: List[Tuple[float, str, int, float]]):
    """Космический импульс: пульсирующий блик в центре + дрейфующие точки."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    t = 0.0
    dots = [{"x": rng.uniform(0, WIDTH), "y": rng.uniform(0, HEIGHT), "vx": rng.uniform(-20, 20), "vy": rng.uniform(-20, 20), "r": rng.uniform(2, 5)} for _ in range(40)]
    total = int(cfg["duration"] * FPS)
    for f in range(total):
        st = f / FPS
        frame = np.full((HEIGHT, WIDTH, 3), 6, dtype=np.uint8)
        glow = int(90 + 60 * math.sin(st * 1.6))
        cv2.circle(frame, (int(WIDTH / 2), int(HEIGHT / 2)), int(70 + 20 * math.sin(st * 1.6)), _sample_palette(palette, 0.5), -1)
        for d in dots:
            d["x"] += d["vx"] * speed / FPS; d["y"] += d["vy"] * speed / FPS
            if d["x"] < 0: d["x"] = WIDTH
            if d["x"] > WIDTH: d["x"] = 0
            if d["y"] < 0: d["y"] = HEIGHT
            if d["y"] > HEIGHT: d["y"] = 0
            cv2.circle(frame, (int(d["x"]), int(d["y"])), max(1, int(d["r"])), _sample_palette(palette, (d["x"] / WIDTH + st * 0.05) % 1.0), -1)
        t += 1.0 / FPS
        yield frame


def _iter_tunnel_frames(cfg: Dict[str, Any], rng: random.Random,
                        events: List[Tuple[float, str, int, float]]):
    """Туннель: сходящиеся к центру кольца (полёт)."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    t = 0.0
    total = int(cfg["duration"] * FPS)
    cx, cy = WIDTH / 2, HEIGHT / 2
    for f in range(total):
        st = f / FPS
        frame = np.full((HEIGHT, WIDTH, 3), 5, dtype=np.uint8)
        for k in range(30):
            zz = ((st * 60.0 + k * 18.0) % 600.0) / 600.0
            r = int(min(WIDTH, HEIGHT) * 0.48 * (1.0 - zz))
            alpha = int(120 * (1.0 - zz) + 30)
            color = _sample_palette(palette, (k / 30.0 + st * 0.1) % 1.0)
            col = tuple(int(c * (alpha / 255.0)) for c in color)
            cv2.circle(frame, (int(cx), int(cy)), r, col, 2)
        t += 1.0 / FPS
        yield frame


def _iter_runner_frames(cfg: Dict[str, Any], rng: random.Random,
                        events: List[Tuple[float, str, int, float]]):
    """Раннер: шарик бежит вправо/прыгает, дорожки препятствий скроллят влево."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    ball_r = 15.0
    bx, by = WIDTH * 0.3, HEIGHT * 0.5
    vy = 0.0; gravity = 2600.0; on_ground = True
    scroll = 0.0
    lanes = [int(HEIGHT * 0.25), int(HEIGHT * 0.55), int(HEIGHT * 0.82)]
    lane_idx = 1
    obstacles: List[Dict[str, Any]] = []
    total = int(cfg["duration"] * FPS)
    for f in range(total):
        st = f / FPS
        frame = np.full((HEIGHT, WIDTH, 3), 9, dtype=np.uint8)
        scroll += 110.0 * speed / FPS
        while len(obstacles) < 6 and rng.random() < 0.35:
            obstacles.append({"x": WIDTH + rng.uniform(0, 120), "w": rng.uniform(14, 26),
                              "lane": rng.randint(0, len(lanes) - 1), "h": rng.uniform(18, 30)})
        for o in obstacles:
            o["x"] -= 110.0 * speed / FPS
            ox, oy = int(o["x"]), lanes[int(o["lane"])]
            cv2.rectangle(frame, (ox, oy), (ox + int(o["w"]), oy + int(o["h"])),
                          _sample_palette(palette, (o["x"] / WIDTH + st * 0.1) % 1.0), -1)
        obstacles[:] = [o for o in obstacles if o["x"] > -60]
        if rng.random() < 0.02:
            lane_idx = (lane_idx + 1) % len(lanes)
        target_y = lanes[lane_idx] - ball_r
        if abs(by - target_y) > 2:
            by += (target_y - by) * 0.12
        cv2.circle(frame, (int(bx), int(by)), int(ball_r), _sample_palette(palette, (st * 0.3) % 1.0), -1)
        if rng.random() < 0.008:
            events.append((st, "bounce", 0, 0))
        yield frame


def _iter_sand_frames(cfg: Dict[str, Any], rng: random.Random,
                      events: List[Tuple[float, str, int, float]]):
    """Песок: падающие крупинки накапливаются горкой (satisfying collapse)."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    surf = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)
    grains: List[Dict[str, Any]] = []
    total = int(cfg["duration"] * FPS)
    for f in range(total):
        st = f / FPS
        frame = np.full((HEIGHT, WIDTH, 3), 10, dtype=np.uint8)
        if rng.random() < 0.7 * speed:
            grains.append({"x": rng.uniform(20, WIDTH - 20), "y": -8.0, "vy": 0.0,
                           "c": _sample_palette(palette, rng.random())})
        g2 = []
        for gr in grains:
            gr["vy"] += 1400.0 * speed / FPS * 0.5
            gr["y"] += gr["vy"] / FPS
            ix, iy = int(gr["x"]), int(gr["y"])
            landed = False
            if iy >= HEIGHT - 1:
                iy = HEIGHT - 1; landed = True
            elif surf[iy + 1, ix] > 0 or surf[iy + 1, min(WIDTH - 1, ix + 1)] > 0 or surf[iy + 1, max(0, ix - 1)] > 0:
                landed = True
            if landed:
                mx, my = ix, iy
                while my > 0 and surf[my - 1, mx] == 0:
                    my -= 1
                if 0 <= my < HEIGHT and 0 <= mx < WIDTH:
                    surf[my, mx] = 1
                    cv2.circle(frame, (mx, my), 1, gr["c"], -1)
            else:
                cv2.circle(frame, (ix, iy), 1, gr["c"], -1)
                g2.append(gr)
        grains = g2
        if rng.random() < 0.02:
            events.append((st, "bounce", 0, 0))
        yield frame


def _iter_swarm_frames(cfg: Dict[str, Any], rng: random.Random,
                       events: List[Tuple[float, str, int, float]]):
    """Рой: десятки мелких шариков дрейфуют и отскакивают, палитровые цвета."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    n = int(cfg.get("ball_count") or 30) or 30
    balls: List[Dict[str, Any]] = [{"x": rng.uniform(10, WIDTH - 10), "y": rng.uniform(10, HEIGHT - 10),
                                    "vx": rng.uniform(-90, 90), "vy": rng.uniform(-90, 90),
                                    "r": rng.uniform(5, 9), "c": _sample_palette(palette, rng.random())}
                                   for _ in range(n)]
    total = int(cfg["duration"] * FPS)
    for f in range(total):
        st = f / FPS
        frame = np.full((HEIGHT, WIDTH, 3), 8, dtype=np.uint8)
        for b in balls:
            b["x"] += b["vx"] * speed / FPS
            b["y"] += b["vy"] * speed / FPS
            if b["x"] < b["r"]: b["x"] = b["r"]; b["vx"] = abs(b["vx"]); events.append((st, "bounce", 0, 0))
            if b["x"] > WIDTH - b["r"]: b["x"] = WIDTH - b["r"]; b["vx"] = -abs(b["vx"])
            if b["y"] < b["r"]: b["y"] = b["r"]; b["vy"] = abs(b["vy"]); events.append((st, "bounce", 0, 0))
            if b["y"] > HEIGHT - b["r"]: b["y"] = HEIGHT - b["r"]; b["vy"] = -abs(b["vy"])
            cv2.circle(frame, (int(b["x"]), int(b["y"])), max(1, int(b["r"])), b["c"], -1)
        yield frame


def _iter_circuit_frames(cfg: Dict[str, Any], rng: random.Random,
                         events: List[Tuple[float, str, int, float]]):
    """Неоновая схема: узлы-соединения, бегущий импульс."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    nodes = [(rng.uniform(40, WIDTH - 40), rng.uniform(40, HEIGHT - 40)) for _ in range(14)]
    idx = 0
    total = int(cfg["duration"] * FPS)
    for f in range(total):
        st = f / FPS
        frame = np.full((HEIGHT, WIDTH, 3), 6, dtype=np.uint8)
        for i in range(len(nodes) - 1):
            a, b = nodes[i], nodes[i + 1]
            cv2.line(frame, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])),
                     _sample_palette(palette, (i / len(nodes) + st * 0.05) % 1.0), 2)
        for i, (nx, ny) in enumerate(nodes):
            on = (i == idx)
            r = 7 if on else 4
            cv2.circle(frame, (int(nx), int(ny)), r, _sample_palette(palette, (i / len(nodes)) % 1.0), -1)
        if rng.random() < 0.08 * speed:
            idx = (idx + 1) % len(nodes)
        yield frame


def _iter_boids_frames(cfg: Dict[str, Any], rng: random.Random,
                       events: List[Tuple[float, str, int, float]]):
    """Стая: 24 шарика со сглаженным рулением, отскоки от краёв."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    n = 24
    fl = [{"x": rng.uniform(40, WIDTH - 40), "y": rng.uniform(40, HEIGHT - 40),
           "vx": rng.uniform(-60, 60), "vy": rng.uniform(-60, 60)} for _ in range(n)]
    total = int(cfg["duration"] * FPS)
    for f in range(total):
        st = f / FPS
        frame = np.full((HEIGHT, WIDTH, 3), 7, dtype=np.uint8)
        for b in fl:
            b["x"] += b["vx"] * speed / FPS
            b["y"] += b["vy"] * speed / FPS
            if b["x"] < 6: b["x"] = 6; b["vx"] = abs(b["vx"]); events.append((st, "bounce", 0, 0))
            if b["x"] > WIDTH - 6: b["x"] = WIDTH - 6; b["vx"] = -abs(b["vx"])
            if b["y"] < 6: b["y"] = 6; b["vy"] = abs(b["vy"])
            if b["y"] > HEIGHT - 6: b["y"] = HEIGHT - 6; b["vy"] = -abs(b["vy"])
            cv2.circle(frame, (int(b["x"]), int(b["y"])), 5, _sample_palette(palette, (b["x"] / WIDTH + st * 0.05) % 1.0), -1)
        yield frame


def _iter_ripple_frames(cfg: Dict[str, Any], rng: random.Random,
                        events: List[Tuple[float, str, int, float]]):
    """Круги на воде: расходящиеся кольца из случайных центров."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    ripples: List[Dict[str, Any]] = []
    total = int(cfg["duration"] * FPS)
    for f in range(total):
        st = f / FPS
        frame = np.full((HEIGHT, WIDTH, 3), 5, dtype=np.uint8)
        if rng.random() < 0.18 * speed:
            ripples.append({"x": rng.uniform(60, WIDTH - 60), "y": rng.uniform(60, HEIGHT - 60), "r": 4.0, "grow": 90.0})
        gone = []
        for rp in ripples:
            rp["r"] += rp["grow"] * speed / FPS
            if rp["r"] > 260:
                gone.append(rp)
                continue
            cv2.circle(frame, (int(rp["x"]), int(rp["y"])), max(1, int(rp["r"])),
                       _sample_palette(palette, (st * 0.2) % 1.0), 2)
            if rng.random() < 0.01:
                events.append((st, "bounce", 0, 0))
        for rp in gone:
            ripples.remove(rp)
        yield frame


def _iter_firefly_frames(cfg: Dict[str, Any], rng: random.Random,
                         events: List[Tuple[float, str, int, float]]):
    """Светлячки: точки вспыхивают и гаснут (случайная фаза), дрейф."""
    palette = cfg["palette"]
    speed = float(cfg["speed"])
    n = 40
    ff = [{"x": rng.uniform(20, WIDTH - 20), "y": rng.uniform(20, HEIGHT - 20),
           "ph": rng.uniform(0, 6.28), "sp": rng.uniform(0.6, 1.4)} for _ in range(n)]
    total = int(cfg["duration"] * FPS)
    for f in range(total):
        st = f / FPS
        frame = np.full((HEIGHT, WIDTH, 3), 4, dtype=np.uint8)
        for e in ff:
            e["x"] += rng.uniform(-10, 10) * speed / FPS
            e["y"] += rng.uniform(-10, 10) * speed / FPS
            bright = 0.5 + 0.5 * math.sin(st * e["sp"] + e["ph"])
            col = _sample_palette(palette, (e["x"] / WIDTH + 0.33) % 1.0)
            col = tuple(int(c * bright) for c in col)
            cv2.circle(frame, (int(e["x"]), int(e["y"])), 3, col, -1)
        yield frame


def generate_video(raw_config: Any, out_path: Path) -> Dict[str, Any]:
    """Генерирует MP4-видео «Шарики» по настройкам и сохраняет в `out_path`."""
    cfg = normalize_config(raw_config)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    seed = cfg["seed"] if cfg["seed"] > 0 else random.SystemRandom().randint(1, 999999)
    rng = random.Random(seed)
    events: List[Tuple[float, str, int, float]] = []

    mode = cfg["mode"]
    if mode == "spiral":
        frame_iter = _iter_spiral_frames(cfg, rng, events)
    elif mode == "grow":
        frame_iter = _iter_grow_frames(cfg, rng, events)
    elif mode == "honeycomb":
        frame_iter = _iter_honeycomb_frames(cfg, rng, events)
    elif mode == "bubbles":
        frame_iter = _iter_bubbles_frames(cfg, rng, events)
    elif mode == "runner":
        frame_iter = _iter_runner_frames(cfg, rng, events)
    elif mode == "sand":
        frame_iter = _iter_sand_frames(cfg, rng, events)
    elif mode == "swarm":
        frame_iter = _iter_swarm_frames(cfg, rng, events)
    elif mode == "circuit":
        frame_iter = _iter_circuit_frames(cfg, rng, events)
    elif mode == "boids":
        frame_iter = _iter_boids_frames(cfg, rng, events)
    elif mode == "ripple":
        frame_iter = _iter_ripple_frames(cfg, rng, events)
    elif mode == "firefly":
        frame_iter = _iter_firefly_frames(cfg, rng, events)
    elif mode == "wavefield":
        frame_iter = _iter_wavefield_frames(cfg, rng, events)
    elif mode == "gridfield":
        frame_iter = _iter_gridfield_frames(cfg, rng, events)
    elif mode == "matrix":
        frame_iter = _iter_matrix_frames(cfg, rng, events)
    elif mode == "neon_waves":
        frame_iter = _iter_neon_waves_frames(cfg, rng, events)
    elif mode == "cosmic_pulse":
        frame_iter = _iter_cosmic_pulse_frames(cfg, rng, events)
    elif mode == "tunnel":
        frame_iter = _iter_tunnel_frames(cfg, rng, events)
    else:
        frame_iter = _iter_rings_frames(cfg, rng, events)

    token = os.urandom(4).hex()
    tmp_video = out_path.parent / f".balls_v_{token}.mp4"
    tmp_wav = out_path.parent / f".balls_a_{token}.wav"
    tmp_final = out_path.parent / f".balls_out_{token}.mp4"

    # Шаг 1: кодируем видеопоток на лету (rawvideo -> libx264) и собираем аудио-события
    v_cmd = [
        ffmpeg(), "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "bgr24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS),
        "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
        "-pix_fmt", "yuv420p", "-an",
        str(tmp_video),
    ]
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    proc = subprocess.Popen(
        v_cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        creationflags=creationflags,
    )
    stderr_bytes = b""
    try:
        assert proc.stdin is not None
        for frame in frame_iter:
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        stderr_bytes = proc.stderr.read() if proc.stderr else b""
        rc = proc.wait(timeout=120)
        if rc != 0 or not tmp_video.is_file():
            err = stderr_bytes.decode("utf-8", errors="ignore").strip()[:220]
            raise RuntimeError(f"FFmpeg не смог закодировать видео шариков: {err or f'code {rc}'}")

        # Шаг 2: синтезируем музыкальную дорожку отскоков и муксим с видео
        _synthesize_wav(tmp_wav, float(cfg["duration"]), events, bool(cfg["sound"]))
        mux_cmd = [
            ffmpeg(), "-y", "-v", "error",
            "-i", str(tmp_video),
            "-i", str(tmp_wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
            "-shortest", "-movflags", "+faststart",
            str(tmp_final),
        ]
        mux = subprocess.run(
            mux_cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=60,
            creationflags=creationflags,
        )
        if mux.returncode != 0 or not tmp_final.is_file():
            err = (mux.stderr or b"").decode("utf-8", errors="ignore").strip()[:220]
            raise RuntimeError(f"FFmpeg не смог добавить звук к видео шариков: {err or f'code {mux.returncode}'}")

        os.replace(tmp_final, out_path)
    finally:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()
        if proc.stderr and not proc.stderr.closed:
            proc.stderr.close()
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        tmp_video.unlink(missing_ok=True)
        tmp_wav.unlink(missing_ok=True)
        tmp_final.unlink(missing_ok=True)

    return {
        "config": {**cfg, "seed": seed},
        "width": WIDTH,
        "height": HEIGHT,
        "duration": float(cfg["duration"]),
        "events": len(events),
    }
