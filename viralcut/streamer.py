"""Трекер стримеров: опрос статуса (онлайн/офлайн) по CSV-списку имён/ссылок.

Поддерживает YouTube (yt-dlp или urllib fallback) и Twitch (по наличию 'twitch.tv/').
Кэширует результат в data_dir/cache/streamer_status.json на 60 секунд.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import DATA_DIR, ffmpeg

CACHE_DIR = DATA_DIR / "cache"
CACHE_FILE = CACHE_DIR / "streamer_status.json"
CACHE_TTL = 60.0


def _cache_read() -> Optional[List[Dict[str, Any]]]:
    try:
        if CACHE_FILE.is_file():
            raw = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
            if isinstance(raw, dict) and float(raw.get("_ts", 0.0)) > time.time() - CACHE_TTL:
                return raw.get("items")
    except (OSError, ValueError):
        pass
    return None


def _cache_write(items: List[Dict[str, Any]]) -> None:
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        CACHE_FILE.write_text(json.dumps({"_ts": time.time(), "items": items}, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def _resolve_platform(name: str) -> str:
    """Возвращает 'yt', 'twitch' или 'none'."""
    n = (name or "").strip().lower()
    if "twitch.tv/" in n:
        return "twitch"
    # YouTube: ссылка содержит youtube.com/@ или /channel/ или /user/ или просто @handle
    if any(k in n for k in ("youtube.com/", "youtu.be/", "@")):
        return "yt"
    # Если похоже на ID канала (начинается с UC) — YouTube
    if n.startswith("uc") and len(n) >= 24:
        return "yt"
    return "none"


def _yt_dlp_path() -> Optional[str]:
    """Путь к yt-dlp: из конфига (рядом с ffmpeg) или shutil.which."""
    try:
        from .ytdlp_bin import binary_path as _bin_path

        p = _bin_path()
        if p.exists():
            return str(p)
    except Exception:
        pass
    import shutil

    return shutil.which("yt-dlp")


def _fetch_yt_via_ytdlp(name: str) -> Dict[str, Any]:
    """Использует yt-dlp --simulate для получения статуса канала."""
    result: Dict[str, Any] = {"name": name, "platform": "yt", "online": False, "title": "", "last_seen": ""}
    ytdlp = _yt_dlp_path()
    if not ytdlp:
        return result
    cmd = [ytdlp, "--simulate", "--no-playlist", "--no-warnings", "--print", "title", name.strip()]
    try:
        env = dict(os.environ)
        ff = ffmpeg()
        if ff:
            env["PATH"] = str(Path(ff).parent) + os.pathsep + env.get("PATH", "")
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env,
                              creationflags=0x08000000 if sys.platform == "win32" else 0)
        title = (proc.stdout or "").strip().splitlines()[0] if proc.returncode == 0 else ""
        if title:
            result["online"] = True
            result["title"] = title[:200]
            result["last_seen"] = time.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        pass
    return result


def _fetch_yt_via_urllib(name: str) -> Dict[str, Any]:
    """Минимальный HTTP-запрос к публичной странице канала."""
    result: Dict[str, Any] = {"name": name, "platform": "yt", "online": False, "title": "", "last_seen": ""}
    n = name.strip()
    if not n.startswith("http"):
        n = f"https://www.youtube.com/@{n.lstrip('@')}"
    try:
        req = urllib.request.Request(n, headers={"User-Agent": "Mozilla/5.0 ViralCut/2.2"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        if "<title>" in html:
            start = html.index("<title>") + len("<title>")
            end = html.index("</title>", start)
            title = html[start:end].strip()
            result["online"] = True
            result["title"] = title[:200]
            result["last_seen"] = time.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        pass
    return result


def _fetch_twitch(name: str) -> Dict[str, Any]:
    """Twitch: без API-ключа всегда офлайн (graceful)."""
    return {"name": name, "platform": "twitch", "online": False, "title": "", "last_seen": ""}


def poll_streamers(names_csv: str) -> List[Dict[str, Any]]:
    """Опрос списка стримеров (CSV: имена/ссылки через запятую/пробел).

    Возвращает список {name, platform, online, title, last_seen}.
    Использует кэш (60 с). При пустом вводе возвращает [].
    """
    if not names_csv or not str(names_csv).strip():
        return []

    cached = _cache_read()
    if cached is not None:
        return cached

    raw = str(names_csv).strip()
    # Разделяем по запятым и/или пробелам
    parts = [p.strip() for p in raw.replace(",", " ").split() if p.strip()]
    if not parts:
        return []

    items: List[Dict[str, Any]] = []
    for name in parts:
        platform = _resolve_platform(name)
        if platform == "twitch":
            item = _fetch_twitch(name)
        elif platform == "yt":
            # Пробуем yt-dlp, при неудаче — urllib
            ytdlp = _yt_dlp_path()
            if ytdlp:
                item = _fetch_yt_via_ytdlp(name)
                if not item["online"]:
                    item = _fetch_yt_via_urllib(name)
            else:
                item = _fetch_yt_via_urllib(name)
        else:
            item = {"name": name, "platform": "none", "online": False, "title": "", "last_seen": ""}
        items.append(item)

    _cache_write(items)
    return items
