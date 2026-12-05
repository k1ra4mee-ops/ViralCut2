"""Слой игры (Split-Screen): фоновые ролики для нижней части вертикальных клипов.

Пользователь может загрузить свои ролики (Minecraft паркур, Subway Surfers, GTA,
satisfying-видео) или использовать встроенные процедурные петли. Ролики хранятся
в `DATA_DIR/game_clips/` и используются как в живом предпросмотре редактора,
так и при финальном FFmpeg-рендере (`vstack`).
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import shutil
import sys
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from . import balls_gen, utils
from .config import ASSETS_DIR, DATA_DIR, ffmpeg

GAME_DIR = DATA_DIR / "game_clips"
META_PATH = GAME_DIR / "clips.json"
MAX_BYTES = 2 * 1024 * 1024 * 1024  # 2 ГБ на фоновый ролик
ALLOWED_SUFFIXES = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}
SPLIT_PRESETS = ("50/50", "55/45", "60/40", "65/35", "70/30")
GROUPS = ("balls", "video", "custom")
GROUP_LABELS = {
    "balls": "Шарики",
    "video": "Видео",
    "custom": "Мои",
}
_LOCK = threading.Lock()

BUILTIN_LOOPS = [
    {
        "id": "builtin_neon_waves",
        "name": "Неоновые волны (встроенный)",
        "file": "builtin_neon_waves.mp4",
        "builtin": True,
        "group": "video",
        "lavfi": "gradients=s=720x540:r=30:d=8:speed=0.9:c0=0x7c3aed:c1=0xec4899:c2=0x06b6d4:c3=0x1e1b4b,format=yuv420p",
    },
    {
        "id": "builtin_plasma_pulse",
        "name": "Космический импульс (встроенный)",
        "file": "builtin_plasma_pulse.mp4",
        "builtin": True,
        "group": "video",
        "lavfi": "life=s=180x135:r=30:mold=10:death_color=#0f0c29:life_color=#c084fc:ratio=0.18,scale=720:540:flags=neighbor,gblur=sigma=1.2,format=yuv420p",
    },
]


def normalize_group(raw: Any, default: str = "custom") -> str:
    g = str(raw or "").strip().lower()
    if g in GROUPS:
        return g
    return default if default in GROUPS else "custom"


def _bundled_dirs() -> List[Path]:
    """Папки с предустановленными видео из релиза (рядом с KrlzCut.exe, в _internal, или assets/game_clips)."""
    candidates: List[Path] = [ASSETS_DIR / "game_clips"]
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        candidates.insert(0, exe_dir / "game_clips")
        candidates.insert(0, exe_dir / "_internal" / "game_clips")
    out: List[Path] = []
    seen = {GAME_DIR.resolve()}
    for d in candidates:
        try:
            resolved = d.resolve()
        except OSError:
            continue
        if resolved in seen or not resolved.is_dir():
            continue
        if (resolved / "clips.json").is_file():
            seen.add(resolved)
            out.append(resolved)
    return out


def _load_meta_from(meta_path: Path) -> List[Dict[str, Any]]:
    try:
        data = json.loads(meta_path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [item for item in data if isinstance(item, dict) and item.get("id")]
    except (OSError, ValueError):
        pass
    return []


def _load_meta() -> List[Dict[str, Any]]:
    return _load_meta_from(META_PATH)


def _save_meta(items: List[Dict[str, Any]]) -> None:
    GAME_DIR.mkdir(parents=True, exist_ok=True)
    tmp = META_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(META_PATH)


def _ensure_builtin(spec: Dict[str, Any]) -> Optional[Path]:
    with _LOCK:
        GAME_DIR.mkdir(parents=True, exist_ok=True)
        path = GAME_DIR / spec["file"]
        if path.is_file() and path.stat().st_size > 8000:
            return path
        tmp = GAME_DIR / f".{spec['id']}.{os.urandom(3).hex()}.tmp.mp4"
        cmd = [
            ffmpeg(), "-y", "-v", "error",
            "-f", "lavfi", "-i", spec["lavfi"],
            "-t", "8", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp),
        ]
        proc = utils.run(cmd, timeout=45)
        if proc.returncode != 0 or not tmp.is_file() or tmp.stat().st_size < 4000:
            # Запасной генератор, если в сборке ffmpeg нет gradients/life
            fallback_cmd = [
                ffmpeg(), "-y", "-v", "error",
                "-f", "lavfi", "-i", "mandelbrot=s=720x540:r=30",
                "-t", "8", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp),
            ]
            proc = utils.run(fallback_cmd, timeout=45)
        if proc.returncode == 0 and tmp.is_file() and tmp.stat().st_size >= 4000:
            os.replace(tmp, path)
            return path
        tmp.unlink(missing_ok=True)
        return None


def _clean_tags(raw: Any) -> List[str]:
    if isinstance(raw, str):
        parts = re.split(r"[,;\s]+", raw)
    elif isinstance(raw, (list, tuple, set)):
        parts = [str(x) for x in raw]
    else:
        return []
    out: List[str] = []
    seen = set()
    for part in parts:
        tag = re.sub(r"[^\w\-А-Яа-яЁё]+", "", str(part or "").strip().lower())[:28]
        if tag and tag not in seen:
            seen.add(tag)
            out.append(tag)
            if len(out) >= 12:
                break
    return out


def _public_item(item: Dict[str, Any], path: Path, *, bundled: bool = False) -> Dict[str, Any]:
    out = {
        "id": item["id"],
        "name": item.get("name") or path.stem,
        "duration": round(float(item.get("duration") or 0), 1),
        "size": path.stat().st_size if path.is_file() else 0,
        "builtin": bundled,
        "bundled": bundled,
        "group": normalize_group(item.get("group"), default="custom"),
        "tags": _clean_tags(item.get("tags")),
        "url": f"/api/game-clips/{item['id']}/video",
    }
    if isinstance(item.get("generator_config"), dict):
        out["generator_config"] = item["generator_config"]
    return out


def list_clips(group: Optional[str] = None) -> List[Dict[str, Any]]:
    """Возвращает ролики слоя игры, опционально отфильтрованные по группе (`balls`/`video`/`custom`)."""
    want_group = normalize_group(group, default="") if group else ""
    out: List[Dict[str, Any]] = []
    seen_ids = set()
    with _LOCK:
        user_items = _load_meta()
    for item in user_items:
        path = GAME_DIR / str(item.get("file") or "")
        if not path.is_file():
            continue
        seen_ids.add(item["id"])
        pub = _public_item(item, path, bundled=False)
        if want_group and pub["group"] != want_group:
            continue
        out.append(pub)
    for bdir in _bundled_dirs():
        for item in _load_meta_from(bdir / "clips.json"):
            if item["id"] in seen_ids:
                continue
            path = bdir / str(item.get("file") or "")
            if not path.is_file():
                continue
            seen_ids.add(item["id"])
            pub = _public_item(item, path, bundled=True)
            if want_group and pub["group"] != want_group:
                continue
            out.append(pub)
    for spec in BUILTIN_LOOPS:
        if spec.get("builtin"):
            continue
        spec_group = normalize_group(spec.get("group"), default="video")
        if want_group and spec_group != want_group:
            continue
        out.append({
            "id": spec["id"],
            "name": spec["name"],
            "duration": 8.0,
            "size": (GAME_DIR / spec["file"]).stat().st_size if (GAME_DIR / spec["file"]).is_file() else 0,
            "builtin": True,
            "bundled": False,
            "group": spec_group,
            "tags": ["builtin"],
            "url": f"/api/game-clips/{spec['id']}/video",
        })
    for bdir in list(_bundled_dirs()) + [GAME_DIR]:
        try:
            scan_files = sorted(bdir.glob("*.mp4"))
        except OSError:
            scan_files = []
        for fpath in scan_files:
            if fpath.name.startswith("builtin_") or fpath.name.startswith("."):
                continue
            fid = fpath.stem
            if fid in seen_ids:
                continue
            seen_ids.add(fid)
            is_balls = any(k in fid.lower() for k in ("zaipal", "ball", "grow", "honey", "bubbl", "runner", "sand", "swarm", "ring", "spiral"))
            fgroup = "balls" if is_balls else "video"
            if want_group and fgroup != want_group:
                continue
            out.append({
                "id": fid,
                "name": fpath.stem.replace("_", " ").title(),
                "duration": 25.0,
                "size": fpath.stat().st_size if fpath.is_file() else 0,
                "builtin": False,
                "bundled": True,
                "group": fgroup,
                "tags": [fgroup, "disk"],
                "url": f"/api/game-clips/{fid}/video",
            })
    return out


def resolve_path(clip_id: Optional[str]) -> Optional[Path]:
    """Возвращает реальный путь на диске к файлу слоя игры (или None)."""
    cid = str(clip_id or "").strip()
    if not cid:
        return None
    for spec in BUILTIN_LOOPS:
        if spec["id"] == cid:
            return _ensure_builtin(spec)
    with _LOCK:
        for item in _load_meta():
            if item.get("id") == cid:
                path = GAME_DIR / str(item.get("file") or "")
                return path if path.is_file() else None
    for bdir in _bundled_dirs():
        for item in _load_meta_from(bdir / "clips.json"):
            if item.get("id") == cid:
                path = bdir / str(item.get("file") or "")
                return path if path.is_file() else None
    return None


def add_clip(filename: str, data_path: Path, tags: Any = None, *,
             group: str = "custom", name: Optional[str] = None,
             generator_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Регистрирует ролик слоя игры в выбранной группе (`balls`, `video`, `custom`)."""
    suffix = Path(filename or "game.mp4").suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise ValueError(f"Формат {suffix or '?'} не поддерживается для слоя игры")
    info = utils.probe(data_path)
    if not info.get("has_video") or not info.get("duration"):
        raise ValueError("Файл не похож на видео")
    raw_name = name if (name and str(name).strip()) else Path(filename or "clip").stem
    clean_name = re.sub(r"[^\w\-. ()А-Яа-яЁё]+", " ", str(raw_name)).strip()[:64] or "Игровой ролик"
    clean_name = re.split(r"\s*[·\u00b7]\s*", clean_name)[0].strip()
    cid = "game_" + hashlib.sha1(f"{clean_name}:{time.time()}:{os.urandom(3).hex()}".encode("utf-8")).hexdigest()[:10]
    GAME_DIR.mkdir(parents=True, exist_ok=True)
    target = GAME_DIR / f"{cid}{suffix}"
    shutil.move(str(data_path), str(target))
    clean_tags = _clean_tags(tags)
    norm_group = normalize_group(group, default="custom")
    entry: Dict[str, Any] = {
        "id": cid,
        "name": clean_name,
        "file": target.name,
        "group": norm_group,
        "duration": round(float(info["duration"]), 2),
        "width": int(info["width"]),
        "height": int(info["height"]),
        "tags": clean_tags,
        "created_at": round(time.time(), 2),
    }
    if isinstance(generator_config, dict):
        entry["generator_config"] = generator_config
    with _LOCK:
        items = _load_meta()
        items.insert(0, entry)
        _save_meta(items)
    return _public_item(entry, target)


def generate_ball_clip(raw_config: Any) -> Dict[str, Any]:
    """Генерирует satisfying-видео «Шарики» и сохраняет его в группу `balls`."""
    cfg = balls_gen.normalize_config(raw_config)
    GAME_DIR.mkdir(parents=True, exist_ok=True)
    tmp = GAME_DIR / f".gen_balls_{os.urandom(4).hex()}.mp4"
    try:
        res = balls_gen.generate_video(cfg, tmp)
        tags = ["balls", cfg["mode"], cfg["palette"]]
        plain_name = str(cfg.get("name") or "").strip() or balls_gen.MODE_LABELS.get(cfg.get("mode"), cfg.get("mode", "rings"))
        return add_clip(
            f"{cfg['mode']}_{cfg['palette']}.mp4",
            tmp,
            tags=tags,
            group="balls",
            name=plain_name,
            generator_config=res["config"],
        )
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


def update_clip(clip_id: str, *, name: Optional[str] = None,
                tags: Optional[Any] = None,
                group: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Обновляет название, теги и/или группу пользовательского ролика слоя игры."""
    cid = str(clip_id or "").strip()
    if not cid or any(spec["id"] == cid for spec in BUILTIN_LOOPS):
        return None
    updated: Optional[Dict[str, Any]] = None
    with _LOCK:
        items = _load_meta()
        for item in items:
            if item.get("id") == cid:
                if name is not None:
                    clean_name = re.sub(r"[^\w\-. ()·А-Яа-яЁё]+", " ", str(name)).strip()[:64]
                    if clean_name:
                        item["name"] = clean_name
                if tags is not None:
                    item["tags"] = _clean_tags(tags)
                if group is not None and str(group).strip().lower() in GROUPS:
                    item["group"] = str(group).strip().lower()
                updated = dict(item)
                break
        if updated is not None:
            _save_meta(items)
    if updated is None:
        return None
    path = GAME_DIR / str(updated.get("file") or "")
    return _public_item(updated, path)


def delete_clip(clip_id: str) -> bool:
    cid = str(clip_id or "").strip()
    if any(spec["id"] == cid for spec in BUILTIN_LOOPS):
        raise ValueError("Встроенный ролик нельзя удалить")
    with _LOCK:
        items = _load_meta()
        found = next((i for i in items if i.get("id") == cid), None)
        if not found:
            return False
        remaining = [i for i in items if i.get("id") != cid]
        _save_meta(remaining)
    path = GAME_DIR / str(found.get("file") or "")
    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass
    return True


def normalize_config(raw: Any) -> Optional[Dict[str, Any]]:
    """Приводит настройки слоя игры к безопасному виду (или None, если выключен)."""
    if not isinstance(raw, dict) or not raw.get("enabled"):
        return None
    clip_id = str(raw.get("clip_id") or "").strip()
    if not clip_id:
        clip_id = BUILTIN_LOOPS[0]["id"]
    split = str(raw.get("split") or "60/40").strip()
    if split not in SPLIT_PRESETS:
        split = "60/40"
    raw_start = raw.get("start") if raw.get("start") is not None else raw.get("start_offset")
    try:
        start = max(0.0, float(raw_start or 0.0))
    except (TypeError, ValueError):
        start = 0.0
    try:
        top_zoom = max(1.0, min(2.5, float(raw.get("top_zoom") or 1.0)))
    except (TypeError, ValueError):
        top_zoom = 1.0
    try:
        game_zoom = max(1.0, min(2.5, float(raw.get("game_zoom") or 1.0)))
    except (TypeError, ValueError):
        game_zoom = 1.0

    def _pan(val: Any) -> List[float]:
        if isinstance(val, (list, tuple)) and len(val) >= 2:
            try:
                return [round(max(-1.0, min(1.0, float(val[0]))), 3),
                        round(max(-1.0, min(1.0, float(val[1]))), 3)]
            except (TypeError, ValueError):
                pass
        return [0.0, 0.0]

    return {
        "enabled": True,
        "clip_id": clip_id,
        "split": split,
        "start": round(start, 1),
        "top_zoom": round(top_zoom, 2),
        "game_zoom": round(game_zoom, 2),
        "top_pan": _pan(raw.get("top_pan")),
        "game_pan": _pan(raw.get("game_pan")),
        "audio": bool(raw.get("audio") or raw.get("game_audio")),
    }


def split_heights(total_h: int, split: str) -> tuple[int, int]:
    """Делит общую высоту кадра на верхнюю (видео) и нижнюю (игра) чётные части."""
    try:
        top_pct = int(str(split).split("/")[0])
    except Exception:
        top_pct = 60
    top_pct = max(45, min(75, top_pct))
    top_h = int(round(total_h * top_pct / 100.0))
    top_h -= top_h % 2
    bot_h = total_h - top_h
    bot_h -= bot_h % 2
    top_h = total_h - bot_h
    return top_h, bot_h


def normalize_pool_config(raw: Any) -> Optional[Dict[str, Any]]:
    """Приводит конфиг пула случайных фонов (Game Pool) к безопасной схеме."""
    if not isinstance(raw, dict) or not raw.get("enabled"):
        return None
    split = str(raw.get("split") or "60/40").strip()
    if split not in SPLIT_PRESETS:
        split = "60/40"
    tag = str(raw.get("tag") or "all").strip().lower()[:28] or "all"
    raw_group = str(raw.get("group") or "all").strip().lower()
    group = raw_group if raw_group in GROUPS else "all"
    raw_ids = raw.get("clip_ids")
    clip_ids: List[str] = []
    if isinstance(raw_ids, (list, tuple)):
        seen = set()
        for item in raw_ids:
            cid = str(item or "").strip()
            if cid and cid not in seen:
                seen.add(cid)
                clip_ids.append(cid)
    try:
        top_zoom = max(1.0, min(2.5, float(raw.get("top_zoom") or 1.0)))
    except (TypeError, ValueError):
        top_zoom = 1.0
    try:
        game_zoom = max(1.0, min(2.5, float(raw.get("game_zoom") or 1.0)))
    except (TypeError, ValueError):
        game_zoom = 1.0
    return {
        "enabled": True,
        "group": group,
        "tag": tag,
        "clip_ids": clip_ids,
        "split": split,
        "top_zoom": round(top_zoom, 2),
        "game_zoom": round(game_zoom, 2),
        "audio": bool(raw.get("audio") or raw.get("game_audio")),
    }


def pick_random_from_pool(pool_cfg: Any, clip_len: float,
                          exclude_ids: Optional[Sequence[str]] = None) -> Optional[Dict[str, Any]]:
    """Выбирает случайный фон и случайное смещение старта для одного клипа."""
    pool = normalize_pool_config(pool_cfg)
    if not pool:
        return None
    all_clips = list_clips()
    if not all_clips:
        return None

    clip_ids = set(pool.get("clip_ids") or [])
    group = str(pool.get("group") or "all").strip().lower()
    tag = str(pool.get("tag") or "all").strip().lower()
    scoped = [c for c in all_clips if c.get("group") == group] if group in GROUPS else list(all_clips)
    if clip_ids:
        candidates = [c for c in scoped if c["id"] in clip_ids]
    elif tag and tag != "all":
        candidates = [c for c in scoped if tag in (c.get("tags") or [])]
    else:
        user_clips = [c for c in scoped if not c.get("builtin")]
        candidates = user_clips if user_clips else list(scoped)

    if not candidates:
        candidates = list(all_clips)

    excl = set(exclude_ids or [])
    if len(candidates) > 1 and excl:
        fresh = [c for c in candidates if c["id"] not in excl]
        if fresh:
            candidates = fresh

    chosen = random.choice(candidates)
    game_dur = max(0.0, float(chosen.get("duration") or 0.0))
    need_len = max(0.0, float(clip_len or 0.0))
    if game_dur > need_len + 1.0:
        max_start = max(0.0, game_dur - need_len)
    else:
        max_start = max(0.0, game_dur - 1.0)
    start_offset = random.uniform(0.0, max_start) if max_start > 0.0 else 0.0

    return normalize_config({
        "enabled": True,
        "clip_id": chosen["id"],
        "split": pool["split"],
        "start": round(start_offset, 1),
        "top_zoom": pool["top_zoom"],
        "game_zoom": pool["game_zoom"],
        "audio": pool["audio"],
    })
