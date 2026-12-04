"""Действия помощника: он не только объясняет, но и делает.

Помощник возвращает список команд, а этот модуль их проверяет и исполняет.
Ничего опасного сюда не попадает: только белый список, никаких удалений,
никаких ключей. Всё, что меняет состояние, выполняется на сервере — поэтому
работает и без открытого интерфейса.

Команды:
  * `set_settings` — мощность, лимит процессора, выбор видеокарты;
  * `start_cut` — запустить нарезку по ссылке или уже загруженному проекту
    (с ИИ-режимом, количеством клипов и форматом);
  * `advice` — совет ИИ по проекту;
  * `open_settings`, `open_project`, `set_ai_mode` — подсказки интерфейсу.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from . import (balls_gen, bgm, db, game_layer, jobs, pip as pip_mod, pipeline,
               render, resources, subtitles, templates)

# Что снимаем с модели: строгая схема, лишнее отбрасываем.
ACTIONS_SPEC = """Доступные действия (полный контроль студии, только из этого списка):
{"type":"set_settings","power":0-100,"cpu_limit":25-100,"gpu_preference":"auto|integrated|discrete","encoder":"auto|gpu|cpu","render_quality":"fast|balanced|max"}
{"type":"set_ai_mode","enabled":true|false,"prompt":"текст задания"}
{"type":"start_cut","url":"ссылка","local_path":"путь к локальному файлу","project_id":"id","count":1-50,"min_dur":3-120,"max_dur":5-180,
 "aspect":"9:16|4:5|1:1|16:9|3:4|2:3|4:3|21:9","mode":"auto|blur|crop","cut_mode":"ai|even|stream","subtitles":true|false,
 "accent":"yellow|gold|orange|coral|red|rose|pink|magenta|violet|purple|indigo|blue|sky|cyan|teal|mint|green|lime|peach|lavender|white|#HEX",
 "sub_size":70-180,"sub_font":"montserrat|geologica|ibmplexcond|rubikmono|inter|manrope|lato|play|ptsans|oswald|unbounded|caveat|golos|onest|marmelad|stalinist|underdog|russo|rubik|exo2|philosopher|yeseva|comfortaa|badscript|marckscript|ruslan|robotocond",
 "sub_position":"bottom|middle|top","sub_anim":"pop|wordpop|fade|slide|bounce|none","sub_style":"classic|plate|neon|shadow|minimal",
 "cut_pauses":true|false,"speed":0.8-1.5,"loudnorm":true|false,"punch_in_zoom":true|false,"auto_dual_split":true|false,
 "auto_stream_split":true|false,"cam_corner":"top-left|top-right|bottom-left|bottom-right","split_ratio":0.28-0.55,"content_fit":"cover|blur",
 "game_pool_group":"all|balls|video|custom","game_clip_id":"id","game_split":"60/40|50/50|55/45|65/35|70/30",
 "template_id":"id шаблона","language":"auto|ru|en","ai_mode":true|false,"ai_preset":"best|funny|emotions|drama|insights|action|quotes|story","ai_prompt":"текст"}
{"type":"rerender_clip","clip_id":"id или clip_number","clip_number":1-50,"mode":"auto|blur|crop","aspect":"9:16|4:5|1:1|16:9|3:4|2:3|4:3|21:9",
 "accent":"...","sub_size":70-180,"sub_font":"...","sub_position":"...","sub_anim":"...","sub_style":"...","cut_pauses":true|false,
 "speed":0.8-1.5,"loudnorm":true|false,"punch_in_zoom":true|false,"sub_speed":"calm|normal|fast","text":"полный исправленный текст субтитров клипа",
 "stream_split":true|false,"cam_corner":"top-left|top-right|bottom-left|bottom-right","split_ratio":0.28-0.55,"content_fit":"cover|blur",
 "game_clip_id":"id","game_split":"60/40|50/50|55/45|65/35|70/30","game_enabled":true|false}
{"type":"apply_to_all_clips","project_id":"id","aspect":"9:16|4:5|1:1|16:9|3:4|2:3|4:3|21:9","mode":"auto|blur|crop","speed":0.8-1.5,
 "accent":"...","sub_size":70-180,"sub_font":"...","sub_anim":"...","sub_style":"...","cut_pauses":true|false,"loudnorm":true|false,"stream_split":true|false}
{"type":"detect_facecam","project_id":"id","split_ratio":0.28-0.55,"content_fit":"cover|blur"}
{"type":"set_stream_layout","project_id":"id","enabled":true|false,"layout":"split_top|overlay","split_ratio":0.28-0.55,"cam_corner":"top-left|top-right|bottom-left|bottom-right","content_fit":"cover|blur","rerender":true|false}
{"type":"generate_balls","mode":"rings|spiral|grow|honeycomb|bubbles","palette":"neon_cyber|emerald_ice|solar_gold|mono_white|rainbow|honey_amber|bubble_gum|aqua_mint","duration":10-60,"ring_count":5-20,"ball_count":1-5,"speed":0.5-2.0,"gravity":0.3-2.0,"sound":true|false,"sound_reactive":true|false,"name":"название"}
{"type":"set_game_layer","project_id":"id","clip_number":1-50,"enabled":true|false,"game_clip_id":"id","group":"balls|video|custom|all","split":"60/40|50/50|55/45|65/35|70/30","audio":true|false}
{"type":"list_game_clips","group":"balls|video|custom"}
{"type":"list_templates","category":"Стримы|Shorts|Split-Screen|Подкасты|YouTube|Соцсети|Свои"}
{"type":"apply_template","template_id":"id","project_id":"id","rerender":true|false}
{"type":"create_template","name":"название","description":"описание","category":"Свои|Стримы|Shorts|Split-Screen|Подкасты|YouTube|Соцсети","project_id":"id (взять настройки из проекта)","aspect":"...","auto_stream_split":true|false}
{"type":"get_clip","clip_number":1-50}
{"type":"undo_clip","clip_number":1-50}
{"type":"list_current_clips"}
Перед правкой текста вызови get_clip. Для «первого клипа» используй clip_number=1.
{"type":"update_project","project_id":"id","aspect":"9:16|4:5|1:1|16:9|3:4|2:3|4:3|21:9","mode":"...","subtitles":true|false,
 "accent":"...","sub_size":70-180,"sub_font":"...","sub_anim":"...","sub_style":"...","speed":0.8-1.5,"loudnorm":true|false,"cut_pauses":true|false,"auto_stream_split":true|false}
{"type":"list_projects"}
{"type":"get_project","project_id":"id"}
{"type":"advice","project_id":"id"}
{"type":"open_settings"}
{"type":"open_project","project_id":"id"}
Если пользователь просит что-то сделать — выполни самостоятельно без лишних вопросов и коротко подтверди результат.
Если действие не нужно — не добавляй его. В конце ответа добавь ОДИН блок:
```json
{"actions":[{"type":"...", ...}]}
```"""

_ALLOWED = {
    "set_settings", "set_ai_mode", "start_cut", "rerender_clip", "apply_to_all_clips",
    "update_project", "list_projects", "get_project", "advice", "open_settings",
    "open_project", "get_clip", "undo_clip", "list_current_clips",
    "detect_facecam", "set_stream_layout", "generate_balls", "set_game_layer",
    "list_game_clips", "list_templates", "apply_template", "create_template",
}
_ACCENTS = set(subtitles.ACCENTS)
_FONTS = set(subtitles.FONTS)
_ASPECTS = set(render.ASPECTS)
_MODES = {"auto", "blur", "crop"}
_POSITIONS = {"bottom", "middle", "top"}
_UI_ONLY = {"open_settings", "open_project", "set_ai_mode"}

# Локальный разбор без модели: цифры и числительные в разных падежах.
_WORD_PATTERNS = [
    (r"\bдевяност\w*", 90),
    (r"\bвос[ье]м[иь]десят\w*", 80),
    (r"\bсем[иь]десят\w*", 70),
    (r"\bшест[иь]десят\w*", 60),
    (r"\bпят[иь]десят\w*", 50),
    (r"\bсорок\w*", 40),
    (r"\bтридцат\w*", 30),
    (r"\bдвадцат\w*", 20),
    (r"\bпятнадцат\w*", 15),
    (r"\bдесят\w*", 10),
    (r"\bсто\b", 100),
]


def _number(text: str) -> Optional[int]:
    match = re.search(r"(\d{1,3})", text)
    if match:
        return int(match.group(1))
    for pattern, value in _WORD_PATTERNS:
        if re.search(pattern, text):
            return value
    return None


def _style_fields(item: Dict[str, Any]) -> Dict[str, Any]:
    """Общие поля оформления: и для нарезки, и для пересборки, и для проекта."""
    out: Dict[str, Any] = {}
    if str(item.get("aspect") or "") in _ASPECTS:
        out["aspect"] = item["aspect"]
    if str(item.get("mode") or "") in _MODES:
        out["mode"] = item["mode"]
    if item.get("accent") and subtitles.is_valid_color(str(item["accent"])):
        out["accent"] = str(item["accent"]).strip()
    font_key = str(item.get("sub_font") or "")
    if font_key and subtitles.font_exists(font_key):
        out["sub_font"] = font_key
    pos_val = "middle" if str(item.get("sub_position") or "") == "center" else str(item.get("sub_position") or "")
    if pos_val in _POSITIONS:
        out["sub_position"] = pos_val
    if isinstance(item.get("sub_size"), (int, float)):
        out["sub_size"] = max(70, min(180, int(item["sub_size"])))
    if str(item.get("sub_anim") or "") in subtitles.ANIMATIONS:
        out["sub_anim"] = str(item["sub_anim"])
    if str(item.get("sub_style") or "") in subtitles.SUB_STYLES:
        out["sub_style"] = str(item["sub_style"])
    if "sub_outline" in item:
        out["sub_outline"] = bool(item["sub_outline"])
    if isinstance(item.get("sub_outline_width"), (int, float)):
        out["sub_outline_width"] = max(0, min(14, int(item["sub_outline_width"])))
    if item.get("sub_outline_color") and subtitles.is_valid_color(str(item["sub_outline_color"])):
        out["sub_outline_color"] = str(item["sub_outline_color"]).strip()
    if str(item.get("cut_mode") or "") in ("ai", "even", "stream"):
        out["cut_mode"] = str(item["cut_mode"])
    if str(item.get("ai_preset") or "") in pipeline.AI_PRESET_PROMPTS:
        out["ai_preset"] = str(item["ai_preset"])
    if "subtitles" in item:
        out["subtitles"] = bool(item["subtitles"])
    if "cut_pauses" in item:
        out["cut_pauses"] = bool(item["cut_pauses"])
    if isinstance(item.get("pause_tolerance"), (int, float)):
        out["pause_tolerance"] = round(max(0.3, min(3.0, float(item["pause_tolerance"]))), 2)
    if "audio_highlights" in item:
        out["audio_highlights"] = bool(item["audio_highlights"])
    if isinstance(item.get("audio_highlight_db"), (int, float)):
        out["audio_highlight_db"] = round(max(3.0, min(20.0, float(item["audio_highlight_db"]))), 1)
    if isinstance(item.get("speed"), (int, float)):
        out["speed"] = round(max(0.8, min(1.5, float(item["speed"]))), 2)
    if "loudnorm" in item:
        out["loudnorm"] = bool(item["loudnorm"])
    if "punch_in_zoom" in item:
        out["punch_in_zoom"] = bool(item["punch_in_zoom"])
    if "auto_dual_split" in item:
        out["auto_dual_split"] = bool(item["auto_dual_split"])
    if "auto_stream_split" in item or "stream_split" in item:
        flag = bool(item.get("auto_stream_split") if "auto_stream_split" in item else item.get("stream_split"))
        out["auto_stream_split"] = flag
        if flag:
            out["pip"] = pip_mod.normalize_pip_config({
                "enabled": True,
                "layout": "split_top",
                "split_ratio": item.get("split_ratio") or 0.38,
                "content_fit": item.get("content_fit") or "cover",
                "cam_corner": item.get("cam_corner"),
            })
        elif "stream_split" in item:
            out["pip"] = False
    if item.get("game_clip_id") or "game_enabled" in item:
        if item.get("game_enabled") is False:
            out["game_layer"] = None
        elif item.get("game_clip_id"):
            out["game_layer"] = game_layer.normalize_config({
                "enabled": True,
                "clip_id": str(item["game_clip_id"]),
                "split": str(item.get("game_split") or "60/40"),
                "audio": bool(item.get("game_audio", False)),
            })
    if str(item.get("game_pool_group") or "").strip().lower() in ("all", "balls", "video", "custom"):
        out["game_pool"] = game_layer.normalize_pool_config({
            "enabled": True,
            "group": str(item["game_pool_group"]).strip().lower(),
            "split": str(item.get("game_split") or "60/40"),
        })
    if str(item.get("language") or "") in ("auto", "ru", "en"):
        out["language"] = item["language"]
    return out


def validate(raw: Any) -> List[Dict[str, Any]]:
    """Оставляет только известные команды с допустимыми значениями."""
    if not isinstance(raw, list):
        return []
    result: List[Dict[str, Any]] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        kind = str(item.get("type") or "").strip()
        if kind not in _ALLOWED:
            continue
        action: Dict[str, Any] = {"type": kind}
        if kind == "set_settings":
            if isinstance(item.get("power"), (int, float)):
                action["power"] = max(0, min(100, int(item["power"])))
            if isinstance(item.get("cpu_limit"), (int, float)):
                action["cpu_limit"] = max(25, min(100, int(item["cpu_limit"])))
            pref = str(item.get("gpu_preference") or "")
            if pref in ("auto", "integrated", "discrete"):
                action["gpu_preference"] = pref
            if str(item.get("encoder") or "") in ("auto", "gpu", "cpu"):
                action["encoder"] = item["encoder"]
            if str(item.get("render_quality") or "") in ("fast", "balanced", "max"):
                action["render_quality"] = item["render_quality"]
            if len(action) > 1:
                result.append(action)
        elif kind == "set_ai_mode":
            action["enabled"] = bool(item.get("enabled", True))
            action["prompt"] = str(item.get("prompt") or "")[:600]
            result.append(action)
        elif kind == "start_cut":
            for key in ("url", "local_path", "project_id", "ai_prompt", "template_id"):
                value = str(item.get(key) or "").strip()
                if value:
                    action[key] = value[:600]
            for key, low, high in (("count", 1, 50), ("min_dur", 3, 120), ("max_dur", 5, 180)):
                if isinstance(item.get(key), (int, float)):
                    action[key] = max(low, min(high, int(item[key])))
            action.update(_style_fields(item))
            if "ai_mode" in item:
                action["ai_mode"] = bool(item["ai_mode"])
            result.append(action)
        elif kind == "apply_to_all_clips":
            pid = str(item.get("project_id") or "").strip()
            if pid:
                action["project_id"] = pid
            action.update(_style_fields(item))
            if len(action) > (2 if pid else 1):
                result.append(action)
        elif kind == "detect_facecam":
            pid = str(item.get("project_id") or "").strip()
            if pid:
                action["project_id"] = pid
            if isinstance(item.get("split_ratio"), (int, float)):
                action["split_ratio"] = round(max(0.28, min(0.55, float(item["split_ratio"]))), 2)
            if str(item.get("content_fit") or "") in pip_mod.CONTENT_FITS:
                action["content_fit"] = str(item["content_fit"])
            result.append(action)
        elif kind == "set_stream_layout":
            pid = str(item.get("project_id") or "").strip()
            if pid:
                action["project_id"] = pid
            action["enabled"] = bool(item.get("enabled", True))
            if str(item.get("layout") or "") in pip_mod.LAYOUTS:
                action["layout"] = str(item["layout"])
            if isinstance(item.get("split_ratio"), (int, float)):
                action["split_ratio"] = round(max(0.28, min(0.55, float(item["split_ratio"]))), 2)
            if str(item.get("cam_corner") or "") in pip_mod.CORNERS:
                action["cam_corner"] = str(item["cam_corner"])
            if str(item.get("content_fit") or "") in pip_mod.CONTENT_FITS:
                action["content_fit"] = str(item["content_fit"])
            action["rerender"] = bool(item.get("rerender", False))
            result.append(action)
        elif kind == "generate_balls":
            action["config"] = balls_gen.normalize_config(item)
            result.append(action)
        elif kind == "set_game_layer":
            for key in ("project_id", "clip_id", "game_clip_id", "group", "split"):
                val = str(item.get(key) or "").strip()
                if val:
                    action[key] = val[:120]
            num = item.get("clip_number")
            if isinstance(num, int) and not isinstance(num, bool) and 1 <= num <= 50:
                action["clip_number"] = num
            action["enabled"] = bool(item.get("enabled", True))
            if "audio" in item:
                action["audio"] = bool(item["audio"])
            result.append(action)
        elif kind == "list_game_clips":
            grp = str(item.get("group") or "").strip().lower()
            if grp in game_layer.GROUPS:
                action["group"] = grp
            result.append(action)
        elif kind == "list_templates":
            cat = str(item.get("category") or "").strip()
            if cat:
                action["category"] = cat[:40]
            result.append(action)
        elif kind == "apply_template":
            tid = str(item.get("template_id") or "").strip()
            if tid:
                action["template_id"] = tid[:80]
                if item.get("project_id"):
                    action["project_id"] = str(item["project_id"]).strip()
                action["rerender"] = bool(item.get("rerender", False))
                result.append(action)
        elif kind == "create_template":
            name = str(item.get("name") or "").strip()
            if name:
                action["name"] = name[:80]
                action["description"] = str(item.get("description") or "").strip()[:240]
                action["category"] = str(item.get("category") or "Свои").strip()[:40]
                if item.get("project_id"):
                    action["project_id"] = str(item["project_id"]).strip()
                action["config"] = _style_fields(item)
                result.append(action)
        elif kind in ("rerender_clip", "get_clip"):
            cid = str(item.get("clip_id") or "").strip()
            if cid:
                action["clip_id"] = cid
            number = item.get("clip_number")
            if isinstance(number, int) and not isinstance(number, bool) and 1 <= number <= 50:
                action["clip_number"] = number
            if not (cid or action.get("clip_number")):
                continue
            if kind == "rerender_clip":
                action.update(_style_fields(item))
                if item.get("sub_speed") in ("calm", "normal", "fast"):
                    action["sub_speed"] = item["sub_speed"]
                if isinstance(item.get("text"), str) and item["text"].strip():
                    action["text"] = item["text"].strip()[:5000]
            result.append(action)
        elif kind == "update_project":
            pid = str(item.get("project_id") or "").strip()
            if pid:
                action["project_id"] = pid
                action.update(_style_fields(item))
                if len(action) > 2:
                    result.append(action)
        elif kind == "undo_clip":
            cid = str(item.get("clip_id") or "").strip()
            if cid:
                action["clip_id"] = cid
            number = item.get("clip_number")
            if isinstance(number, int) and not isinstance(number, bool) and 1 <= number <= 50:
                action["clip_number"] = number
            result.append(action)
        elif kind == "list_current_clips":
            result.append(action)
        elif kind == "list_projects":
            result.append(action)
        elif kind == "get_project":
            pid = str(item.get("project_id") or "").strip()
            if pid:
                action["project_id"] = pid
                result.append(action)
        elif kind == "advice":
            pid = str(item.get("project_id") or "").strip()
            if pid:
                action["project_id"] = pid
                result.append(action)
        elif kind == "open_project":
            pid = str(item.get("project_id") or "").strip()
            if pid:
                action["project_id"] = pid
                result.append(action)
        elif kind == "open_settings":
            result.append(action)
    return result


def parse_from_text(text: str) -> List[Dict[str, Any]]:
    """Вытаскивает JSON-блок с командами из ответа модели."""
    cleaned = (text or "").strip()
    start = cleaned.rfind("{")
    while start != -1:
        fragment = cleaned[start:]
        end = fragment.find("}")
        while end != -1:
            candidate = fragment[: end + 1]
            try:
                import json

                data = json.loads(candidate)
            except ValueError:
                end = fragment.find("}", end + 1)
                continue
            if isinstance(data, dict) and isinstance(data.get("actions"), list):
                return validate(data["actions"])
            end = fragment.find("}", end + 1)
        start = cleaned.rfind("{", 0, start)
    return []


def strip_actions(text: str) -> str:
    """Убирает JSON-блок с командами из текста ответа."""
    cleaned = text or ""
    match = re.search(r"```(?:json)?\s*\{\s*\"actions\".*?\}\s*```", cleaned, re.S)
    if match:
        cleaned = cleaned[: match.start()] + cleaned[match.end():]
    else:
        start = cleaned.rfind("{\"actions\"")
        if start != -1:
            cleaned = cleaned[:start]
    return cleaned.strip()


_CLIP_ORDINALS = {
    "перв": 1, "втор": 2, "трет": 3, "четверт": 4, "пят": 5,
    "шест": 6, "седьм": 7, "восьм": 8, "девят": 9, "десят": 10,
}
_CLIP_NUMBER = r"(?:№\s*)?(\d{1,2})|(" + "|".join(_CLIP_ORDINALS) + r")[а-яё]+"
_CLIP_LABEL = r"клип(?:а|е|у|ом)?"
_STYLE_KEYS = (
    "mode", "aspect", "accent", "sub_size", "sub_font", "sub_position",
    "sub_anim", "sub_style", "sub_outline", "sub_outline_width", "sub_outline_color",
    "cut_pauses", "subtitles", "speed", "loudnorm", "punch_in_zoom",
    "auto_dual_split", "auto_stream_split", "pip", "game_layer", "game_pool",
    "randomize_game_layer",
)
_CLIP_EDIT_FIELDS = _STYLE_KEYS + ("sub_speed", "text")


def _clip_number(text: str) -> Optional[int]:
    for pattern in (rf"\b(?:{_CLIP_NUMBER})\s+{_CLIP_LABEL}\b",
                    rf"\b{_CLIP_LABEL}\s+(?:{_CLIP_NUMBER})\b"):
        match = re.search(pattern, text.lower().replace("ё", "е"))
        if match:
            digits, ordinal = match.groups()
            return int(digits) if digits else _CLIP_ORDINALS[ordinal]
    return None


def parse_undo(text: str) -> Optional[Dict[str, Any]]:
    clean = text.lower().strip()
    command = re.match(r"^(?:отмени(?:ть)?|откати(?:ть)?|undo)\b", clean)
    if not command:
        return None
    tail = clean[command.end():].strip(" .!?")
    if tail and not re.search(r"правк|изменен|клип|последн|^это$|^last$", tail):
        return None
    action: Dict[str, Any] = {"type": "undo_clip"}
    number = _clip_number(clean)
    if number is not None:
        action["clip_number"] = number
    return action


def parse_local(question: str) -> List[Dict[str, Any]]:
    """Разбирает просьбу без модели: частые формулировки на русском."""
    text = (question or "").lower()
    if not text.strip():
        return []
    undo = parse_undo(text)
    if undo:
        return [undo]
    if re.search(r"^(?:покажи|выведи|назови) .*?(?:таймкод|клип)|^список клипов", text):
        return [{"type": "list_current_clips"}]
    number = _clip_number(text)
    has_url = bool(re.search(r"https?://", text))
    # «сделай 3 клипа https://...» — это запуск нарезки (количество клипов), а не правка клипа №3!
    is_count_cut = bool(
        re.search(r"\b(?:сделай|нарежь|порежь|собери)\s+\d{1,2}\s+клип(?:а|ов)?\b", text)
        and not re.search(r"№|перв|втор|трет|четверт|пят|шест|седьм|восьм|девят|десят", text)
    )
    if number is not None and not has_url and not is_count_cut and re.search(
            r"поправ|исправ|измени|пересобер|сделай|убери", text):
        edit: Dict[str, Any] = {"type": "rerender_clip", "clip_number": number}
        for stem, accent in (
            ("ж[её]лт", "yellow"), ("золот", "gold"), ("оранжев", "orange"),
            ("коралл", "coral"), ("красн", "red"), ("розов", "pink"), ("роз[аоу]", "rose"),
            ("маджент", "magenta"), ("фиолетов", "violet"), ("пурпур", "purple"),
            ("индиго", "indigo"), ("небесн", "sky"), ("голуб|циан", "cyan"),
            ("син[ияе]", "blue"), ("бирюз", "teal"), ("мятн", "mint"),
            ("зел[её]н", "green"), ("лайм", "lime"), ("персик", "peach"),
            ("лаванд", "lavender"), ("бел[ыоа]", "white"),
        ):
            if re.search(stem, text):
                edit["accent"] = accent
                break
        aspect = re.search(r"(9:16|4:5|1:1|16:9|3:4|2:3|4:3|21:9)", text)
        if aspect:
            edit["aspect"] = aspect[1]
        if re.search(r"убери пауз|вырежи пауз", text):
            edit["cut_pauses"] = True
        if re.search(r"замедл|спокойнее|медленнее", text) and "субтитр" in text:
            edit["sub_speed"] = "calm"
        return [edit]
    actions: List[Dict[str, Any]] = []
    settings_action: Dict[str, Any] = {"type": "set_settings"}

    number = _number(text)
    mentions_cpu = bool(re.search(r"(процессор|cpu|ядер|процент|%)", text))
    mentions_limit = bool(re.search(r"(лимит|потолок|не более|огранич)", text))
    if re.search(r"(убери|сними|отключи|без)\s+лимит", text) and mentions_cpu:
        settings_action["cpu_limit"] = 100
    elif mentions_limit and number is not None and (mentions_cpu or "процент" in text):
        settings_action["cpu_limit"] = max(25, min(100, number))
    if "мощност" in text and number is not None:
        settings_action["power"] = max(0, min(100, number))
    if re.search(r"(кодир\w*|рендер\w*|считай|переключи).*(процессор|cpu)", text):
        settings_action["encoder"] = "cpu"
    elif re.search(r"(кодир\w*|рендер\w*|считай|переключи).*(видеокарт|gpu)", text):
        settings_action["encoder"] = "gpu"
    if "дискретн" in text:
        settings_action["gpu_preference"] = "discrete"
    elif "встроенн" in text and "карт" in text:
        settings_action["gpu_preference"] = "integrated"
    elif "авто" in text and "карт" in text:
        settings_action["gpu_preference"] = "auto"
    if len(settings_action) > 1:
        actions.append(settings_action)

    if re.search(r"(включ|вруб).*(ии|ии-режим|иишк)", text):
        prompt = ""
        match = re.search(r"задани[ея][:\s]+(.+)", question, re.I)
        if match:
            prompt = match.group(1).strip()[:600]
        actions.append({"type": "set_ai_mode", "enabled": True, "prompt": prompt})

    cut = re.search(r"(нарежь|нарез|сделай .*клип|порежь|собери клип)", text)
    if cut:
        action: Dict[str, Any] = {"type": "start_cut"}
        if re.search(r"(ии|ии-режим|иишк|модел)", text):
            action["ai_mode"] = True
        count = re.search(r"(\d{1,2})\s*(клип|нарез|штук)", text)
        if count:
            action["count"] = max(1, min(50, int(count.group(1))))
        aspect = re.search(r"(9:16|4:5|1:1|16:9|3:4|2:3|4:3|21:9)", text)
        if aspect:
            action["aspect"] = aspect.group(1)
        if re.search(r"вебк|рамк\w*\s+стрим|стример\w*\s+сверх", text):
            action["auto_stream_split"] = True
            action["pip"] = {"enabled": True, "layout": "split_top", "split_ratio": 0.38, "content_fit": "cover"}
        pid = re.search(r"([0-9a-f]{12})", text)
        if pid:
            action["project_id"] = pid.group(1)
        link = re.search(r"https?://\S+", question or "")
        if link:
            action["url"] = link.group(0).rstrip(".,)")
        actions.append(action)

    if re.search(r"(открой|покажи).*(настройк)", text):
        actions.append({"type": "open_settings"})
    if not actions and re.search(r"(список|покажи).*(шаблон)", text):
        actions.append({"type": "list_templates"})
    if not actions and re.search(r"(сгенерир\w*|создай|сделай).*(шарик)", text):
        mode = "spiral" if "спирал" in text else ("grow" if "растущ" in text else "rings")
        actions.append({"type": "generate_balls", "config": balls_gen.normalize_config({"mode": mode, "duration": 20})})
    if not actions and re.search(r"(вебк\w*|рамк\w*\s+стрим|найди\s+камер)", text):
        actions.append({"type": "detect_facecam"})
    return actions


def execute(action: Dict[str, Any],
            context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Выполняет одну команду. Возвращает результат для интерфейса."""
    kind = action.get("type")
    if kind == "set_settings":
        from . import ai as ai_module  # noqa: F401 — ключи не трогаем
        from . import cpu_limit, gpu_pref, settings

        patch = {key: action[key] for key in ("power", "cpu_limit", "gpu_preference", "encoder", "render_quality")
                 if key in action}
        settings.update(patch)
        resources.invalidate()
        cpu_limit.apply()
        gpu_pref.apply()
        if "encoder" in patch or "gpu_preference" in patch:
            render.reset_hw_encoder()
        summary = resources.summary()
        return {"ok": True, "type": kind, "applied": patch,
                "summary": {key: summary.get(key) for key in
                            ("power", "cpu_limit", "render_workers", "ffmpeg_threads")},
                "message": "Настройки применены: " + ", ".join(
                    f"{key}={value}" for key, value in patch.items())}

    if kind == "set_ai_mode":
        # режим живёт в интерфейсе, но запоминаем задание в настройках проекта
        return {"ok": True, "type": kind, "ui": {"ai_mode": bool(action.get("enabled")),
                                                 "prompt": action.get("prompt") or ""},
                "message": ("ИИ-режим включён" if action.get("enabled")
                            else "ИИ-режим выключен")}

    if kind == "start_cut":
        return _start_cut(action, context or {})

    if kind == "list_current_clips":
        clips = ((context or {}).get("project") or {}).get("clip_index") or []
        def timestamp(seconds):
            minutes, seconds = divmod(int(seconds), 60)
            return f"{minutes:02d}:{seconds:02d}"
        lines = [f"№{clip['number']} · {timestamp(clip['start'])}–{timestamp(clip['end'])} · {clip['title']}"
                 for clip in clips]
        return {"ok": bool(lines), "type": kind,
                "message": "\n".join(lines) if lines else "В открытом проекте пока нет клипов."}

    if kind in ("rerender_clip", "undo_clip", "get_clip"):
        project_id = ((context or {}).get("project") or {}).get("id")
        number = action.get("clip_number")
        cid = action.get("clip_id")
        try:
            if number is not None:
                if not project_id:
                    return {"ok": False, "type": kind, "message": "Сначала откройте проект."}
                cid = next((clip["id"] for clip in db.list_clips(project_id)
                            if clip["idx"] + 1 == number), None)
                if not cid:
                    return {"ok": False, "type": kind, "message": f"Клип №{number} не найден."}
            clip = db.get_clip(cid) if cid else None
        except Exception:  # noqa: BLE001
            return {"ok": False, "type": kind, "message": "База проектов сейчас недоступна."}
        if cid and (not clip or (project_id and clip["project_id"] != project_id)):
            return {"ok": False, "type": kind, "message": "Клип не найден в открытом проекте."}
        if kind == "undo_clip":
            if not project_id:
                return {"ok": False, "type": kind, "message": "Сначала откройте проект."}
            ok, message = jobs.undo_agent_edit(project_id, cid)
            return {"ok": ok, "type": kind, "message": message}
        if not clip:
            return {"ok": False, "type": kind, "message": "Клип не найден."}
        if kind == "get_clip":
            text = " ".join(str(word.get("word") or "") for word in clip.get("words") or [])
            if len(text) > 5000:
                return {"ok": False, "type": kind, "message": "Субтитры слишком длинные для правки одной командой."}
            return {"ok": True, "type": kind, "clip_id": clip["id"],
                    "message": f"Клип №{clip['idx'] + 1}, {clip['start']}–{clip['end']} с.",
                    "transcript": text}
        patch = {key: action[key] for key in _CLIP_EDIT_FIELDS if key in action}
        if not patch:
            return {"ok": False, "type": kind,
                    "message": f"Что поменять в клипе №{clip['idx'] + 1}? Например, цвет или темп субтитров."}
        if clip["status"] != "ready" or not jobs.submit_rerender(clip["id"], patch, agent_edit=True):
            return {"ok": False, "type": kind, "message": "Дождитесь готовности клипа."}
        return {"ok": True, "type": kind, "clip_id": clip["id"],
                "message": f"Правка клипа №{clip['idx'] + 1} поставлена в очередь."}

    if kind == "update_project":
        from . import pipeline as pipeline_module

        try:
            project = db.get_project(action.get("project_id") or "")
        except Exception:  # noqa: BLE001
            return {"ok": False, "type": kind, "message": "База проектов сейчас недоступна."}
        if not project:
            return {"ok": False, "type": kind, "message": "Проект не найден."}
        patch = {key: action[key] for key in _STYLE_KEYS if key in action}
        if not patch:
            return {"ok": False, "type": kind, "message": "Не указано, что поменять."}
        merged = pipeline_module.normalize_options({**(project.get("options") or {}), **patch})
        db.update_project(project["id"], options=merged)
        return {"ok": True, "type": kind, "project_id": project["id"],
                "message": "Настройки проекта обновлены: " + ", ".join(
                    f"{k}={v}" for k, v in patch.items())}

    if kind == "list_projects":
        try:
            items = db.list_projects(limit=10)
        except Exception:  # noqa: BLE001 — база недоступна: не роняем помощника
            return {"ok": False, "type": kind, "message": "База проектов сейчас недоступна."}
        lines = [f"{p['id']} · {p.get('status')} · {(p.get('title') or '')[:40]}"
                 for p in items]
        return {"ok": True, "type": kind, "projects": items,
                "message": "Проекты: " + "; ".join(lines) if lines else "Проектов пока нет."}

    if kind == "get_project":
        try:
            project = db.get_project(action.get("project_id") or "")
            clips = db.list_clips(project["id"]) if project else []
        except Exception:  # noqa: BLE001
            return {"ok": False, "type": kind, "message": "База проектов сейчас недоступна."}
        if not project:
            return {"ok": False, "type": kind, "message": "Проект не найден."}
        return {"ok": True, "type": kind, "project": project, "clips": clips,
                "message": (f"Статус {project.get('status')}, клипов {len(clips)}, "
                            f"язык {project.get('language') or '—'}")}

    if kind == "advice":
        from . import ai as ai_module

        try:
            project = db.get_project(action.get("project_id") or "")
        except Exception:  # noqa: BLE001
            return {"ok": False, "type": kind, "message": "База проектов сейчас недоступна."}
        if not project:
            return {"ok": False, "type": kind,
                    "message": "Проект не найден — сначала запустите нарезку."}
        clips = db.list_clips(project["id"])
        clip = max(clips, key=lambda item: float(item.get("score") or 0.0)) if clips else None
        payload = {"title": project.get("title"), "language": project.get("language"),
                   "duration": project.get("duration"), "clips": clips}
        try:
            result = ai_module.advice(payload, clip)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "type": kind, "message": str(exc)[:300]}
        return {"ok": True, "type": kind, "advice": result.get("advice"),
                "model": result.get("model"), "message": "Совет готов"}

    if kind == "open_settings":
        return {"ok": True, "type": kind, "ui": {"open_settings": True},
                "message": "Открываю настройки"}

    if kind == "open_project":
        pid = action.get("project_id") or ""
        try:
            exists = bool(db.get_project(pid))
        except Exception:  # noqa: BLE001
            exists = False
        if not exists:
            return {"ok": False, "type": kind, "message": "Проект не найден"}
        return {"ok": True, "type": kind, "ui": {"open_project": pid},
                "message": "Открываю проект"}

    if kind == "apply_to_all_clips":
        pid = str(action.get("project_id") or ((context or {}).get("project") or {}).get("id") or "").strip()
        if not pid:
            return {"ok": False, "type": kind, "message": "Сначала откройте или укажите проект."}
        patch = {key: action[key] for key in _STYLE_KEYS if key in action}
        if not patch:
            return {"ok": False, "type": kind, "message": "Укажите, какие параметры применить ко всем клипам."}
        try:
            res = pipeline.apply_style_to_project(pid, patch)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "type": kind, "message": str(exc)[:220]}
        return {"ok": True, "type": kind, "project_id": pid, "queued": res.get("queued", 0),
                "message": f"Стиль применён ко всем клипам проекта (в очереди рендера: {res.get('queued', 0)})."}

    if kind == "detect_facecam":
        pid = str(action.get("project_id") or ((context or {}).get("project") or {}).get("id") or "").strip()
        if not pid:
            return {"ok": False, "type": kind, "message": "Сначала откройте или укажите проект."}
        try:
            res = pipeline.detect_project_pip(pid)
            if res.get("found"):
                proj = db.get_project(pid)
                if proj:
                    opts = dict(proj.get("options") or {})
                    p_cfg = dict(opts.get("pip") or {})
                    p_cfg["layout"] = "split_top"
                    if "split_ratio" in action:
                        p_cfg["split_ratio"] = action["split_ratio"]
                    if "content_fit" in action:
                        p_cfg["content_fit"] = action["content_fit"]
                    opts["pip"] = p_cfg
                    opts["auto_stream_split"] = True
                    db.update_project(pid, options=opts)
                    res["pip"] = p_cfg
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "type": kind, "message": str(exc)[:220]}
        if not res.get("found"):
            return {"ok": False, "type": kind, "project_id": pid,
                    "message": "Рамка стримера не обнаружена автоматически — можно указать угол вручную (top-left/bottom-left/top-right/bottom-right)."}
        cam = res["cam"]
        return {"ok": True, "type": kind, "project_id": pid, "cam": cam,
                "message": f"Найдена вебка стримера ({cam['corner']}, {cam['w']}×{cam['h']}). Включена раскладка: вебка сверху + контент снизу."}

    if kind == "set_stream_layout":
        pid = str(action.get("project_id") or ((context or {}).get("project") or {}).get("id") or "").strip()
        if not pid:
            return {"ok": False, "type": kind, "message": "Сначала откройте или укажите проект."}
        proj = db.get_project(pid)
        if not proj:
            return {"ok": False, "type": kind, "message": "Проект не найден."}
        opts = dict(proj.get("options") or {})
        enabled = bool(action.get("enabled", True))
        if enabled:
            cur = dict(opts.get("pip") or {})
            cur["enabled"] = True
            cur["layout"] = action.get("layout") or cur.get("layout") or "split_top"
            if "split_ratio" in action:
                cur["split_ratio"] = action["split_ratio"]
            if "content_fit" in action:
                cur["content_fit"] = action["content_fit"]
            if "cam_corner" in action:
                cur["cam_corner"] = action["cam_corner"]
                cur.pop("cam", None)
            opts["pip"] = pip_mod.normalize_pip_config(cur)
            opts["auto_stream_split"] = cur["layout"] == "split_top"
        else:
            opts["pip"] = None
            opts["auto_stream_split"] = False
        db.update_project(pid, options=opts)
        queued = 0
        if action.get("rerender"):
            res = pipeline.apply_style_to_project(pid, {"pip": opts["pip"] if enabled else False, "auto_stream_split": opts["auto_stream_split"]})
            queued = int(res.get("queued") or 0)
        return {"ok": True, "type": kind, "project_id": pid, "queued": queued,
                "message": f"Раскладка стрима {'включена (вебка сверху + контент снизу)' if enabled else 'отключена'}"
                           + (f", перерендер клипов: {queued}." if queued else ".")}

    if kind == "generate_balls":
        try:
            item = game_layer.generate_ball_clip(action.get("config") or {})
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "type": kind, "message": f"Не удалось сгенерировать шарики: {str(exc)[:200]}"}
        return {"ok": True, "type": kind, "game_clip_id": item["id"], "clip": item,
                "message": f"Сгенерировано видео «{item['name']}» ({item['duration']} с) и добавлено в группу «1. Шарики»."}

    if kind == "set_game_layer":
        pid = str(action.get("project_id") or ((context or {}).get("project") or {}).get("id") or "").strip()
        enabled = bool(action.get("enabled", True))
        if action.get("clip_number") or action.get("clip_id"):
            cid = action.get("clip_id")
            if not cid and pid:
                num = action.get("clip_number")
                cid = next((c["id"] for c in db.list_clips(pid) if c["idx"] + 1 == num), None)
            if not cid:
                return {"ok": False, "type": kind, "message": "Клип не найден."}
            if not enabled:
                gl_cfg = None
            else:
                gid = action.get("game_clip_id")
                if not gid:
                    grp = action.get("group") if action.get("group") in game_layer.GROUPS else None
                    avail = game_layer.list_clips(group=grp)
                    gid = avail[0]["id"] if avail else "builtin_neon_waves"
                gl_cfg = game_layer.normalize_config({
                    "enabled": True,
                    "clip_id": gid,
                    "split": action.get("split") or "60/40",
                    "audio": bool(action.get("audio", False)),
                })
            if not jobs.submit_rerender(cid, {"game_layer": gl_cfg}, agent_edit=True):
                return {"ok": False, "type": kind, "message": "Дождитесь готовности клипа."}
            return {"ok": True, "type": kind, "clip_id": cid, "message": "Слой игры обновлён и клип отправлен на перерендер."}
        if not pid:
            return {"ok": False, "type": kind, "message": "Укажите проект или номер клипа."}
        proj = db.get_project(pid)
        if not proj:
            return {"ok": False, "type": kind, "message": "Проект не найден."}
        opts = dict(proj.get("options") or {})
        if not enabled:
            opts["game_layer"] = None
            opts["game_pool"] = None
        elif action.get("game_clip_id"):
            opts["game_layer"] = game_layer.normalize_config({
                "enabled": True, "clip_id": action["game_clip_id"],
                "split": action.get("split") or "60/40", "audio": bool(action.get("audio", False)),
            })
        else:
            opts["game_pool"] = game_layer.normalize_pool_config({
                "enabled": True, "group": action.get("group") or "all",
                "split": action.get("split") or "60/40", "audio": bool(action.get("audio", False)),
            })
        db.update_project(pid, options=opts)
        return {"ok": True, "type": kind, "project_id": pid, "message": "Настройки Слоя игры проекта обновлены."}

    if kind == "list_game_clips":
        items = game_layer.list_clips(group=action.get("group"))
        summary = [f"{c['id']} [{c['group']}] {c['name']} ({c['duration']} с)" for c in items[:15]]
        return {"ok": True, "type": kind, "game_clips": items,
                "message": "Ролики Слоя игры: " + "; ".join(summary) if summary else "Роликов Слоя игры нет."}

    if kind == "list_templates":
        items = templates.list_templates(category=action.get("category"))
        summary = [f"{t['id']} [{t['category']}] {t['name']}" for t in items[:15]]
        return {"ok": True, "type": kind, "templates": items,
                "message": "Шаблоны: " + "; ".join(summary) if summary else "Шаблонов нет."}

    if kind == "apply_template":
        tid = action.get("template_id") or ""
        pid = str(action.get("project_id") or ((context or {}).get("project") or {}).get("id") or "").strip()
        if not pid:
            tpl = templates.get_template(tid)
            if not tpl:
                return {"ok": False, "type": kind, "message": "Шаблон не найден."}
            return {"ok": True, "type": kind, "template_id": tid, "ui": {"apply_template": tid},
                    "message": f"Шаблон «{tpl['name']}» выбран для нового проекта."}
        try:
            res = templates.apply_to_project(tid, pid, rerender=bool(action.get("rerender")))
        except KeyError as exc:
            return {"ok": False, "type": kind, "message": str(exc)}
        return {"ok": True, "type": kind, "template_id": tid, "project_id": pid, "queued": res.get("queued", 0),
                "message": f"Шаблон «{res['template']['name']}» применён к проекту {pid}"
                           + (f" (перерендер клипов: {res['queued']})." if res.get("queued") else ".")}

    if kind == "create_template":
        cfg = dict(action.get("config") or {})
        pid = str(action.get("project_id") or ((context or {}).get("project") or {}).get("id") or "").strip()
        if pid and not cfg:
            proj = db.get_project(pid)
            if proj:
                cfg = dict(proj.get("options") or {})
        try:
            created = templates.create_template(
                action["name"],
                cfg,
                description=action.get("description") or "",
                category=action.get("category") or "Свои",
            )
            share = templates.encode_share_code(created["id"])
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "type": kind, "message": str(exc)[:200]}
        return {"ok": True, "type": kind, "template_id": created["id"], "share_code": share["code"],
                "message": f"Создан шаблон «{created['name']}» (id: {created['id']}). Код для обмена: {share['code']}"}

    return {"ok": False, "type": str(kind), "message": "Неизвестное действие"}


def _start_cut(action: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
    """Запускает нарезку: по ссылке, по локальному файлу или по уже загруженному проекту."""
    options: Dict[str, Any] = {}
    if action.get("template_id"):
        tpl = templates.get_template(str(action["template_id"]))
        if tpl:
            options.update(tpl["config"])
    for key in ("count", "min_dur", "max_dur", "cut_mode", "ai_preset", "language") + _STYLE_KEYS:
        if key in action:
            options[key] = action[key]
    if action.get("ai_mode"):
        options["ai_mode"] = True
        options["autostart"] = True
        options["ai_prompt"] = action.get("ai_prompt") or ""
    project_id = str(action.get("project_id") or "").strip()
    url = str(action.get("url") or "").strip()
    local_path = str(action.get("local_path") or "").strip()

    if local_path:
        try:
            project = pipeline.create_local_project(local_path, pipeline.normalize_options(options))
            jobs.submit_process(project["id"])
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "type": "start_cut", "message": f"Не удалось открыть файл: {str(exc)[:200]}"}
        return {"ok": True, "type": "start_cut", "project_id": project["id"],
                "ui": {"open_project": project["id"]},
                "message": f"Открыл локальный файл и запустил нарезку (проект {project['id']})."}

    if not project_id and not url:
        current = (context.get("project") or {})
        if current.get("id"):
            project_id = str(current["id"])
        else:
            return {"ok": False, "type": "start_cut",
                    "message": "Сначала пришлите ссылку или укажите путь к видеофайлу."}

    if project_id:
        project = db.get_project(project_id)
        if not project:
            return {"ok": False, "type": "start_cut", "message": "Проект не найден."}
        status = str(project.get("status") or "")
        if status in ("queued", "preparing", "processing", "running"):
            return {"ok": True, "type": "start_cut", "project_id": project_id,
                    "message": "Нарезка уже идёт — подождите результат."}
        pipeline.clear_cancel(project_id)
        db.update_project(project_id, options=pipeline.normalize_options(
            {**(project.get("options") or {}), **options}))
        if status in ("new", "", "error", "cancelled"):
            db.clear_clips(project_id)
            db.update_project(project_id, status="queued", stage="В очереди", progress=0, error=None)
            jobs.submit_project(project_id)
        else:
            if status != "review":
                db.clear_clips(project_id)
            db.update_project(project_id, status="queued", stage="В очереди", progress=0, error=None)
            jobs.submit_process(project_id)
        return {"ok": True, "type": "start_cut", "project_id": project_id,
                "ui": {"open_project": project_id},
                "message": "Запустил нарезку проекта — клипы появятся сами."}

    if not url.startswith(("http://", "https://")):
        return {"ok": False, "type": "start_cut",
                "message": "Укажите полную ссылку (начинается с http:// или https://)."}
    normalized = pipeline.normalize_options(options)
    project = db.create_project("pending", normalized, title=url[:120] or "Новый проект")
    db.update_project(project["id"], url=url)
    if normalized.get("cut_mode") == "stream":
        jobs.submit_stream(project["id"], normalized)
    else:
        jobs.submit_project(project["id"])
    return {"ok": True, "type": "start_cut", "project_id": project["id"],
            "ui": {"open_project": project["id"]},
            "message": "Принял ссылку — скачиваю и нарезаю."}
