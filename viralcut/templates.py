"""Система шаблонов KrlzCut: готовые пресеты, создание своих и обмен (код KRLZ1 / JSON).

Каждый шаблон хранит полный набор настроек оформления и нарезки (формат, кадрирование,
субтитры, авто-раскладку стрима `split_top`, пул Слоя игры, скорость, громкость и др.).
Шаблонами можно делиться между пользователями через компактный код `KRLZ1:...`
или `.json`-файл — все поля проходят строгую валидацию при импорте.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import threading
import time
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from . import db, profiles
from .config import DATA_DIR

TEMPLATES_DIR = DATA_DIR / "templates"
TEMPLATES_PATH = TEMPLATES_DIR / "templates.json"
SHARE_PREFIX = "KRLZ1:"
SCHEMA_VERSION = "krlzcut-template/v1"
CATEGORIES = ("Стримы", "Shorts", "Split-Screen", "Подкасты", "YouTube", "Соцсети", "Свои")

_DEFAULT_BANNER_OPTS = {
    "banner_start": 4.0,
    "banner_hold": 3.0,
    "banner_fade": 0.4,
    "banner_bottom": 150,
}

_LOCK = threading.Lock()

BUILTIN_TEMPLATES: List[Dict[str, Any]] = [
    {
        "id": "tpl_streamer_react",
        "name": "Стример: Вебка сверху",
        "description": "Автопоиск рамки стримера сверху (38%) + основной контент/геймплей снизу (62%) с жёлтыми субтитрами.",
        "category": "Стримы",
        "author": "KrlzCut",
        "tags": ["стрим", "twitch", "youtube", "реакции", "вебка"],
        "builtin": True,
        "config": {
            "aspect": "9:16",
            "mode": "auto",
            "cut_mode": "ai",
            "ai_preset": "emotions",
            "count": 10,
            "min_dur": 20,
            "max_dur": 55,
            "target_dur": 35,
            "subtitles": True,
            "sub_font": "montserrat",
            "sub_size": 122,
            "sub_position": "bottom",
            "sub_anim": "wordpop",
            "sub_style": "shadow",
            "accent": "yellow",
            "uppercase": True,
            "show_hook": True,
            "auto_stream_split": True,
            "pip": {"enabled": True, "layout": "split_top", "split_ratio": 0.38, "content_fit": "cover"},
            "cut_pauses": False,
            "speed": 1.0,
            "loudnorm": True,
        },
    },
    {
        "id": "tpl_streamer_wide_blur",
        "name": "Стример: Вебка + Весь экран",
        "description": "Вебка стримера сверху + широкий экран/браузер целиком снизу на тёмном размытом фоне без обрезки краёв.",
        "category": "Стримы",
        "author": "KrlzCut",
        "tags": ["стрим", "реакции", "браузер", "вебка"],
        "builtin": True,
        "config": {
            "aspect": "9:16",
            "mode": "auto",
            "cut_mode": "ai",
            "ai_preset": "funny",
            "count": 10,
            "min_dur": 20,
            "max_dur": 55,
            "target_dur": 35,
            "subtitles": True,
            "sub_font": "montserrat",
            "sub_size": 118,
            "sub_position": "bottom",
            "sub_anim": "pop",
            "sub_style": "classic",
            "accent": "yellow",
            "uppercase": True,
            "show_hook": True,
            "auto_stream_split": True,
            "pip": {"enabled": True, "layout": "split_top", "split_ratio": 0.38, "content_fit": "blur"},
            "speed": 1.0,
            "loudnorm": True,
        },
    },
    {
        "id": "tpl_viral_shorts",
        "name": "Виральный Shorts / Reels",
        "description": "Динамичная нарезка 9:16: вырезка пауз, ускорение 1.05×, Punch-In зум на хук и активная подсветка слов.",
        "category": "Shorts",
        "author": "KrlzCut",
        "tags": ["shorts", "reels", "tiktok", "виральный"],
        "builtin": True,
        "config": {
            "aspect": "9:16",
            "mode": "auto",
            "cut_mode": "ai",
            "ai_preset": "best",
            "count": 10,
            "min_dur": 18,
            "max_dur": 45,
            "target_dur": 30,
            "subtitles": True,
            "sub_font": "montserrat",
            "sub_size": 124,
            "sub_position": "bottom",
            "sub_anim": "wordpop",
            "sub_style": "classic",
            "accent": "yellow",
            "uppercase": True,
            "show_hook": True,
            "cut_pauses": True,
            "punch_in_zoom": True,
            "speed": 1.05,
            "loudnorm": True,
        },
    },
    {
        "id": "tpl_balls_split",
        "name": "Split-Screen + Шарики",
        "description": "Верх — основное видео, низ — случайный ролик из группы «1. Шарики» с неоновыми субтитрами.",
        "category": "Split-Screen",
        "author": "KrlzCut",
        "tags": ["шарики", "split", "удержание", "tiktok"],
        "builtin": True,
        "config": {
            "aspect": "9:16",
            "mode": "auto",
            "cut_mode": "ai",
            "ai_preset": "story",
            "count": 10,
            "min_dur": 20,
            "max_dur": 55,
            "target_dur": 35,
            "subtitles": True,
            "sub_font": "montserrat",
            "sub_size": 116,
            "sub_position": "bottom",
            "sub_anim": "wordpop",
            "sub_style": "neon",
            "accent": "cyan",
            "uppercase": True,
            "show_hook": True,
            "game_pool": {"enabled": True, "group": "balls", "tag": "all", "split": "55/45"},
            "speed": 1.08,
            "loudnorm": True,
        },
    },
    {
        "id": "tpl_game_parkour",
        "name": "Паркур / Геймплей снизу",
        "description": "Классический Split-Screen 60/40 с роликами из группы «2. Видео» (Minecraft, Subway Surfers, Slime).",
        "category": "Split-Screen",
        "author": "KrlzCut",
        "tags": ["minecraft", "паркур", "split", "геймплей"],
        "builtin": True,
        "config": {
            "aspect": "9:16",
            "mode": "auto",
            "cut_mode": "ai",
            "ai_preset": "best",
            "count": 10,
            "min_dur": 20,
            "max_dur": 55,
            "target_dur": 35,
            "subtitles": True,
            "sub_font": "montserrat",
            "sub_size": 118,
            "sub_position": "bottom",
            "sub_anim": "pop",
            "sub_style": "classic",
            "accent": "yellow",
            "uppercase": True,
            "show_hook": True,
            "cut_pauses": True,
            "game_pool": {"enabled": True, "group": "video", "tag": "all", "split": "60/40"},
            "speed": 1.0,
            "loudnorm": True,
        },
    },
    {
        "id": "tpl_random_game_all",
        "name": "Случайный фон (все группы)",
        "description": "Split-Screen со случайным роликом из всех групп (Шарики / Видео / Мои) для каждого клипа. Идеально для удержания.",
        "category": "Split-Screen",
        "author": "KrlzCut",
        "tags": ["рандом", "случайный", "шарки", "видео", "кастом", "удержание"],
        "builtin": True,
        "config": {
            "aspect": "9:16",
            "mode": "auto",
            "cut_mode": "ai",
            "ai_preset": "best",
            "count": 10,
            "min_dur": 20,
            "max_dur": 55,
            "target_dur": 35,
            "subtitles": True,
            "sub_font": "montserrat",
            "sub_size": 118,
            "sub_position": "bottom",
            "sub_anim": "pop",
            "sub_style": "classic",
            "accent": "yellow",
            "uppercase": True,
            "show_hook": True,
            "cut_pauses": True,
            "randomize_game_layer": True,
            "speed": 1.0,
            "loudnorm": True,
        },
    },
    {
        "id": "tpl_custom_game_split",
        "name": "Свой контент снизу (Мои)",
        "description": "Split-Screen с вашими загруженными роликами из группы «3. Мои». Загрузите видео в библиотеку Слоя игры.",
        "category": "Split-Screen",
        "author": "KrlzCut",
        "tags": ["custom", "мои", "свои", "загруженные", "split"],
        "builtin": True,
        "config": {
            "aspect": "9:16",
            "mode": "auto",
            "cut_mode": "ai",
            "ai_preset": "best",
            "count": 10,
            "min_dur": 20,
            "max_dur": 55,
            "target_dur": 35,
            "subtitles": True,
            "sub_font": "montserrat",
            "sub_size": 118,
            "sub_position": "bottom",
            "sub_anim": "pop",
            "sub_style": "classic",
            "accent": "yellow",
            "uppercase": True,
            "show_hook": True,
            "cut_pauses": True,
            "game_pool": {"enabled": True, "group": "custom", "tag": "all", "split": "60/40"},
            "speed": 1.0,
            "loudnorm": True,
        },
    },
    {
        "id": "tpl_podcast_dual",
        "name": "Подкаст: 2 спикера 50/50",
        "description": "Автоматический 2-спикерный стек 50/50 для интервью и подкастов, аккуратные субтитры на плашке.",
        "category": "Подкасты",
        "author": "KrlzCut",
        "tags": ["подкаст", "интервью", "2спикера", "плашка"],
        "builtin": True,
        "config": {
            "aspect": "9:16",
            "mode": "auto",
            "cut_mode": "ai",
            "ai_preset": "insights",
            "count": 8,
            "min_dur": 25,
            "max_dur": 60,
            "target_dur": 40,
            "subtitles": True,
            "sub_font": "inter",
            "sub_size": 108,
            "sub_position": "bottom",
            "sub_anim": "fade",
            "sub_style": "plate",
            "accent": "white",
            "uppercase": False,
            "show_hook": True,
            "auto_dual_split": True,
            "sub_speed": "calm",
            "speed": 1.0,
            "loudnorm": True,
        },
    },
    {
        "id": "tpl_tg_post_4_5",
        "name": "Пост 4:5 (Telegram / VK)",
        "description": "Формат ленты 4:5 с чистыми субтитрами на полупрозрачной плашке и вырезкой пауз.",
        "category": "Соцсети",
        "author": "KrlzCut",
        "tags": ["telegram", "vk", "4:5", "пост"],
        "builtin": True,
        "config": {
            "aspect": "4:5",
            "mode": "auto",
            "cut_mode": "ai",
            "ai_preset": "quotes",
            "count": 8,
            "min_dur": 20,
            "max_dur": 60,
            "target_dur": 35,
            "subtitles": True,
            "sub_font": "montserrat",
            "sub_size": 112,
            "sub_position": "bottom",
            "sub_anim": "pop",
            "sub_style": "plate",
            "accent": "sky",
            "uppercase": False,
            "show_hook": True,
            "cut_pauses": True,
            "speed": 1.0,
            "loudnorm": True,
        },
    },
    {
        "id": "tpl_cinema_16_9",
        "name": "YouTube 16:9 (Хайлайты)",
        "description": "Горизонтальная нарезка 16:9 без верхнего хука с минималистичными золотыми субтитрами.",
        "category": "YouTube",
        "author": "KrlzCut",
        "tags": ["youtube", "16:9", "хайлайты", "кино"],
        "builtin": True,
        "config": {
            "aspect": "16:9",
            "mode": "crop",
            "cut_mode": "ai",
            "ai_preset": "action",
            "count": 8,
            "min_dur": 25,
            "max_dur": 75,
            "target_dur": 45,
            "subtitles": True,
            "sub_font": "inter",
            "sub_size": 100,
            "sub_position": "bottom",
            "sub_anim": "fade",
            "sub_style": "minimal",
            "accent": "gold",
            "uppercase": False,
            "show_hook": False,
            "speed": 1.0,
            "loudnorm": True,
        },
    },
]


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
        t = re.sub(r"[^\w\-:А-Яа-яЁё]+", "", str(part or "").strip().lower())[:28]
        if t and t not in seen:
            seen.add(t)
            out.append(t)
            if len(out) >= 10:
                break
    return out


def _clamp_float(value: Any, lo: float, hi: float, default: float) -> float:
    try:
        return round(max(lo, min(hi, float(value))), 4)
    except (TypeError, ValueError):
        return default


def _clamp_int(value: Any, lo: int, hi: int, default: int) -> int:
    try:
        return max(lo, min(hi, int(value)))
    except (TypeError, ValueError):
        return default


def _normalize_text_overlays(raw: Any) -> List[Dict[str, Any]]:
    """Приводит text_overlays к строгой схеме; пропускает невалидные записи."""
    out: List[Dict[str, Any]] = []
    if isinstance(raw, (list, tuple)):
        for ov in raw:
            if not isinstance(ov, dict):
                continue
            try:
                x = float(ov.get("x", 0.05))
            except (TypeError, ValueError):
                x = 0.05
            try:
                y = float(ov.get("y", 0.85))
            except (TypeError, ValueError):
                y = 0.85
            try:
                size = int(ov.get("size", 48))
            except (TypeError, ValueError):
                size = 48
            out.append({
                "text": str(ov.get("text") or "")[:200],
                "x": round(max(0.0, min(1.0, x)), 4),
                "y": round(max(0.0, min(1.0, y)), 4),
                "size": max(10, min(200, size)),
                "color": str(ov.get("color") or "#FFFFFF")[:32],
                "font": str(ov.get("font") or "montserrat")[:48],
                "align": str(ov.get("align") or "left")[:16],
                "shadow": bool(ov.get("shadow", True)),
                "animated": bool(ov.get("animated", False)),
                "loop": bool(ov.get("loop", False)),
            })
    return out


def _sanitize_portable_config(raw: Any) -> Dict[str, Any]:
    """Нормализует конфиг шаблона и очищает локальные machine-specific ID файлов."""
    cfg = profiles.normalize_profile_config(raw if isinstance(raw, dict) else {})
    # text_overlays/banner opts всегда существуют после нормализации (даже если вход их не содержал)
    cfg["text_overlays"] = _normalize_text_overlays(cfg.get("text_overlays"))
    cfg["banner_overlay"] = str(cfg.get("banner_overlay") or "").strip()
    for bkey in ("banner_start", "banner_hold", "banner_fade", "banner_bottom"):
        try:
            if bkey == "banner_bottom":
                cfg[bkey] = max(0, int(float(cfg.get(bkey, _DEFAULT_BANNER_OPTS.get(bkey, 150)))))
            else:
                cfg[bkey] = round(max(0.0, float(cfg.get(bkey, _DEFAULT_BANNER_OPTS.get(bkey, 0.0)))), 3)
        except (TypeError, ValueError):
            cfg[bkey] = _DEFAULT_BANNER_OPTS.get(bkey, 0.0 if bkey != "banner_bottom" else 150)
    # При обмене между машинами локальные ID логотипов/интро/пользовательского BGM не перенесутся
    cfg["watermark"] = None
    cfg["intro_asset_id"] = ""
    cfg["outro_asset_id"] = ""
    if isinstance(cfg.get("bgm"), dict):
        tid = str(cfg["bgm"].get("track_id") or "")
        if not tid.startswith("builtin_"):
            cfg["bgm"] = None
    if isinstance(cfg.get("game_pool"), dict):
        cfg["game_pool"] = {**cfg["game_pool"], "clip_ids": []}
    if isinstance(cfg.get("pip"), dict):
        # Пиксельные координаты конкретной камеры с чужого видео не переносим, оставляем угол/раскладку
        pip_clean = dict(cfg["pip"])
        pip_clean.pop("cam", None)
        cfg["pip"] = pip_clean
    return cfg


def _load_user_templates() -> List[Dict[str, Any]]:
    if not TEMPLATES_PATH.is_file():
        return []
    try:
        data = json.loads(TEMPLATES_PATH.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict) and x.get("id")]
    except (OSError, ValueError):
        pass
    return []


def _save_user_templates(items: List[Dict[str, Any]]) -> None:
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
    tmp = TEMPLATES_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(TEMPLATES_PATH)


def _format_item(item: Dict[str, Any], *, builtin: bool = False) -> Dict[str, Any]:
    cfg = _sanitize_portable_config(item.get("config") or {})
    return {
        "id": str(item["id"]),
        "name": str(item.get("name") or "Шаблон")[:80],
        "description": str(item.get("description") or "")[:240],
        "category": str(item.get("category") or "Свои") if str(item.get("category") or "") in CATEGORIES else "Свои",
        "author": str(item.get("author") or ("KrlzCut" if builtin else "Пользователь"))[:48],
        "tags": _clean_tags(item.get("tags")),
        "builtin": builtin,
        "created_at": float(item.get("created_at") or 0),
        "config": cfg,
    }
def list_templates(category: Optional[str] = None, query: Optional[str] = None) -> List[Dict[str, Any]]:
    """Возвращает все шаблоны: пользовательские + встроенные, с фильтрацией по категории/поиску."""
    with _LOCK:
        user_items = _load_user_templates()
    all_items = [_format_item(x, builtin=False) for x in user_items] + [
        _format_item(x, builtin=True) for x in BUILTIN_TEMPLATES
    ]
    cat = str(category or "").strip()
    q = str(query or "").strip().lower()
    out: List[Dict[str, Any]] = []
    for tpl in all_items:
        if cat and cat != "Все" and tpl["category"] != cat:
            continue
        if q:
            hay = f"{tpl['name']} {tpl['description']} {tpl['author']} {' '.join(tpl['tags'])}".lower()
            if q not in hay:
                continue
        out.append(tpl)
    return out


def get_template(template_id: str) -> Optional[Dict[str, Any]]:
    tid = str(template_id or "").strip()
    if not tid:
        return None
    for spec in BUILTIN_TEMPLATES:
        if spec["id"] == tid:
            return _format_item(spec, builtin=True)
    with _LOCK:
        for item in _load_user_templates():
            if item.get("id") == tid:
                return _format_item(item, builtin=False)
    return None


def create_template(
    name: str,
    config: Optional[Dict[str, Any]] = None,
    *,
    description: str = "",
    category: str = "Свои",
    author: str = "",
    tags: Any = None,
) -> Dict[str, Any]:
    clean_name = " ".join(str(name or "").split())[:80]
    if not clean_name:
        raise ValueError("Укажите название шаблона")
    clean_cat = str(category or "Свои").strip()
    if clean_cat not in CATEGORIES:
        clean_cat = "Свои"
    tid = "tpl_" + hashlib.sha1(f"{clean_name}:{time.time()}:{len(clean_name)}".encode("utf-8")).hexdigest()[:10]
    entry = {
        "id": tid,
        "name": clean_name,
        "description": " ".join(str(description or "").split())[:240],
        "category": clean_cat,
        "author": " ".join(str(author or "Пользователь").split())[:48] or "Пользователь",
        "tags": _clean_tags(tags),
        "created_at": round(time.time(), 2),
        "config": _sanitize_portable_config(dict(config or {})),
    }
    with _LOCK:
        items = _load_user_templates()
        items.insert(0, entry)
        _save_user_templates(items)
    return _format_item(entry, builtin=False)


def delete_template(template_id: str) -> bool:
    tid = str(template_id or "").strip()
    if any(spec["id"] == tid for spec in BUILTIN_TEMPLATES):
        raise ValueError("Встроенный шаблон нельзя удалить")
    with _LOCK:
        items = _load_user_templates()
        remaining = [x for x in items if x.get("id") != tid]
        if len(remaining) == len(items):
            return False
        _save_user_templates(remaining)
    return True


def export_payload(template_id: str) -> Dict[str, Any]:
    tpl = get_template(template_id)
    if not tpl:
        raise KeyError("Шаблон не найден")
    return {
        "schema": SCHEMA_VERSION,
        "name": tpl["name"],
        "description": tpl["description"],
        "category": tpl["category"],
        "author": tpl["author"],
        "tags": tpl["tags"],
        "config": _sanitize_portable_config(tpl["config"]),
    }


def encode_share_code(template_id: str) -> Dict[str, Any]:
    """Кодирует шаблон в компактную строку `KRLZ1:...` + чистый JSON для обмена."""
    payload = export_payload(template_id)
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    compressed = zlib.compress(raw, level=9)
    code = SHARE_PREFIX + base64.urlsafe_b64encode(compressed).decode("ascii")
    return {"code": code, "payload": payload}


def decode_share_input(raw: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Разбирает код `KRLZ1:...`, JSON-строку или словарь шаблона."""
    if isinstance(raw, dict):
        data = raw
    else:
        text = str(raw or "").strip()
        if not text:
            raise ValueError("Пустой код или JSON шаблона")
        if text.startswith(SHARE_PREFIX):
            b64 = text[len(SHARE_PREFIX):].strip()
            try:
                raw_bytes = zlib.decompress(base64.urlsafe_b64decode(b64.encode("ascii")))
                data = json.loads(raw_bytes.decode("utf-8"))
            except Exception as exc:
                raise ValueError("Некорректный или повреждённый код шаблона KRLZ1") from exc
        else:
            try:
                data = json.loads(text)
            except Exception as exc:
                raise ValueError("Ожидается код KRLZ1:... или корректный JSON шаблона") from exc
    if not isinstance(data, dict):
        raise ValueError("Некорректный формат шаблона")
    name = " ".join(str(data.get("name") or "").split())[:80]
    if not name:
        raise ValueError("В шаблоне отсутствует поле name")
    cfg = _sanitize_portable_config(data.get("config") if isinstance(data.get("config"), dict) else data)
    return {
        "name": name,
        "description": " ".join(str(data.get("description") or "").split())[:240],
        "category": str(data.get("category") or "Свои"),
        "author": " ".join(str(data.get("author") or "Сообщество").split())[:48] or "Сообщество",
        "tags": _clean_tags(data.get("tags")),
        "config": cfg,
    }


def import_template(raw: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Импортирует шаблон из кода `KRLZ1:...`, JSON-строки или файла и сохраняет локально."""
    parsed = decode_share_input(raw)
    return create_template(
        parsed["name"],
        parsed["config"],
        description=parsed["description"],
        category=parsed["category"],
        author=parsed["author"],
        tags=parsed["tags"],
    )


def apply_to_project(template_id: str, project_id: str, *, rerender: bool = False,
                   extra_opts: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Применяет шаблон к опциям проекта (и при `rerender=True` пересобирает его клипы)."""
    from . import pipeline

    tpl = get_template(template_id)
    if not tpl:
        raise KeyError("Шаблон не найден")
    project = db.get_project(project_id)
    if not project:
        raise KeyError("Проект не найден")
    merged = dict(project.get("options") or {})
    merged.update(tpl["config"])
    # text_overlays/banner opts из CLI (extra_opts) имеют приоритет над шаблоном
    if extra_opts:
        for k, v in extra_opts.items():
            if v is not None:
                merged[k] = v
    merged = pipeline.normalize_options(merged)
    db.update_project(project_id, options=merged)
    queued = 0
    if rerender:
        res = pipeline.apply_style_to_project(project_id, tpl["config"])
        queued = int(res.get("queued") or 0)
    return {"ok": True, "template": tpl, "project_id": project_id, "queued": queued}
