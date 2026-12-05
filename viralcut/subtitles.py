"""Р“РµРЅРµСЂР°С†РёСЏ ASS-СЃСѓР±С‚РёС‚СЂРѕРІ: С€СЂРёС„С‚, СЂР°Р·РјРµСЂ Рё РїРѕР»РѕР¶РµРЅРёРµ РЅР°СЃС‚СЂР°РёРІР°СЋС‚СЃСЏ."""
from __future__ import annotations

import html


def _clean_ass_token(text: str) -> str:
    """РЈР±РёСЂР°РµС‚ Р°СЂС‚РµС„Р°РєС‚С‹ РёР· С‚СЂР°РЅСЃРєСЂРёРїС‚Р°: HTML-СЃСѓС‰РЅРѕСЃС‚Рё (&gt; &nbsp; Рё С‚.Рї.),
    РјР°СЃРєРё-РїРѕРґСЃРєР°Р·РєРё [__]/[&nbsp;__&nbsp;] Рё СЃРєР»РµР№РєСѓ, С‡С‚РѕР±С‹ РІРѕ РІС€РёС‚С‹С… СЃСѓР±С‚РёС‚СЂР°С…
    РЅРµ РІСЃРїР»С‹РІР°Р»Рё В«СЃР»СѓС‡Р°Р№РЅС‹Рµ СЃРёРјРІРѕР»С‹В» Рё РїСѓСЃС‚С‹Рµ РєРІР°РґСЂР°С‚РЅС‹Рµ СЃРєРѕР±РєРё."""
    if not isinstance(text, str):
        return text
    t = html.unescape(text)
    for mask in ("[&nbsp;__&nbsp;]", "[__]", "[]", "&nbsp;__&nbsp;", "__"):
        t = t.replace(mask, "")
    t = t.replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&")
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _clean_ass_body(body: str) -> str:
    return _clean_ass_token(body)

import re
from typing import Any, Dict, List, Optional

from .utils import ass_time


def _ass_time_cs(cs: int) -> str:
    total = max(0, int(cs))
    hours, rem = divmod(total, 360000)
    minutes, rem = divmod(rem, 6000)
    secs, centi = divmod(rem, 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centi:02d}"

PLAY_W, PLAY_H = 1080, 1920

ASPECT_RES = {
    "9:16": (1080, 1920),
    "4:5": (1080, 1350),
    "1:1": (1080, 1080),
    "16:9": (1920, 1080),
    "3:4": (1080, 1440),
    "2:3": (1080, 1620),
    "4:3": (1440, 1080),
    "21:9": (2560, 1080),
}
# РњР°СЃС€С‚Р°Р± С€СЂРёС„С‚Р° РѕС‚РЅРѕСЃРёС‚РµР»СЊРЅРѕ РІРµСЂС‚РёРєР°Р»СЊРЅРѕРіРѕ СЌС‚Р°Р»РѕРЅР° 9:16, С‡С‚РѕР±С‹ СЃСѓР±С‚РёС‚СЂС‹
# РѕСЃС‚Р°РІР°Р»РёСЃСЊ С‡РёС‚Р°РµРјС‹РјРё Рё РїСЂРѕРїРѕСЂС†РёРѕРЅР°Р»СЊРЅС‹РјРё РІ РєРІР°РґСЂР°С‚РЅРѕРј Рё РіРѕСЂРёР·РѕРЅС‚Р°Р»СЊРЅРѕРј РєР°РґСЂРµ.
ASPECT_FONT_SCALE = {
    "9:16": 1.0,
    "2:3": 0.96,
    "3:4": 0.92,
    "4:5": 0.90,
    "1:1": 0.80,
    "4:3": 0.79,
    "16:9": 0.78,
    "21:9": 0.76,
}

ACCENT_PALETTE = {
    "yellow": ("#FFE24A", "&H4AE2FF&"),
    "gold": ("#FFC53D", "&H3DC5FF&"),
    "orange": ("#FF8A3D", "&H3D8AFF&"),
    "coral": ("#FF6B6B", "&H6B6BFF&"),
    "red": ("#FF3D57", "&H573DFF&"),
    "rose": ("#FF5C8A", "&H8A5CFF&"),
    "pink": ("#FF6BD6", "&HD66BFF&"),
    "magenta": ("#E84BFF", "&HFF4BE8&"),
    "violet": ("#B36BFF", "&HFF6BB3&"),
    "purple": ("#8B5CF6", "&HF65C8B&"),
    "indigo": ("#6B7CFF", "&HFF7C6B&"),
    "blue": ("#3D8BFF", "&HFF8B3D&"),
    "sky": ("#3DC8FF", "&HFFC83D&"),
    "cyan": ("#6BE8FF", "&HFFE86B&"),
    "teal": ("#2DE0C8", "&HC8E02D&"),
    "mint": ("#6BFFB0", "&HB0FF6B&"),
    "green": ("#6BFF8C", "&H8CFF6B&"),
    "lime": ("#C6FF4A", "&H4AFFC6&"),
    "peach": ("#FFB38A", "&H8AB3FF&"),
    "lavender": ("#C9B6FF", "&HFFB6C9&"),
    "white": ("#FFFFFF", "&HFFFFFF&"),
}
ACCENTS = {key: value[1] for key, value in ACCENT_PALETTE.items()}
ANIMATIONS = ("pop", "wordpop", "bounce", "slide", "fade", "none")

# Р¦РІРµС‚Р° В«РїРѕ СЃРјРµРЅРµ РіРѕРІРѕСЂСЏС‰РµРіРѕВ» (РїСЂРёР±Р»РёР¶РµРЅРёРµ Р±РµР· РґРёР°СЂРёР·Р°С†РёРё): РЅРѕРІС‹Р№ С†РІРµС‚ РЅР°
# РєР°Р¶РґРѕР№ СЃРјРµРЅРµ СЂРµРїР»РёРєРё (РїР°СѓР·Р° >1.2СЃ РёР»Рё РјР°СЂРєРµСЂ >>). ASS BGR-hex &HBBGGRR&.
TURN_COLORS = ("&H00FFFF&", "&H00FF9A&", "&H9AFF00&", "&HFF99FF&", "&H99FFFF&",
               "&HFFCC00&", "&H00CCFF&", "&HFF6699&")
SUB_STYLES = ("classic", "plate", "neon", "shadow", "minimal")
_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def hex_to_ass_color(value: str, fallback: str = "&H4AE2FF&") -> str:
    """РџСЂРµРѕР±СЂР°Р·СѓРµС‚ РёРјРµРЅРѕРІР°РЅРЅС‹Р№ Р°РєС†РµРЅС‚ РёР»Рё `#RRGGBB` РІ ASS-С„РѕСЂРјР°С‚ `&HBBGGRR&`."""
    raw = str(value or "").strip()
    if raw in ACCENTS:
        return ACCENTS[raw]
    if _HEX_RE.match(raw):
        r, g, b = raw[1:3], raw[3:5], raw[5:7]
        return f"&H{b.upper()}{g.upper()}{r.upper()}&"
    return fallback


def is_valid_color(value: str) -> bool:
    raw = str(value or "").strip()
    return raw in ACCENTS or bool(_HEX_RE.match(raw))

# key -> family РІ TTF, С„Р°Р№Р», РјРµС‚СЂРёРєРё РґР»СЏ РѕРґРёРЅР°РєРѕРІРѕР№ РІРёР·СѓР°Р»СЊРЅРѕР№ РІС‹СЃРѕС‚С‹ Рё РїРµСЂРµРЅРѕСЃРѕРІ
FONTS: Dict[str, Dict[str, Any]] = {
    "montserrat": {
        "label": "Montserrat", "family": "Montserrat ExtraBold",
        "file": "Montserrat-ExtraBold.ttf", "cap": 0.700, "avg": 0.828,
    },
    "russo": {
        "label": "Russo One", "family": "Russo One",
        "file": "RussoOne-Regular.ttf", "cap": 0.700, "avg": 0.759,
    },
    "ptsans": {
        "label": "PT Sans Narrow", "family": "PT Sans Narrow",
        "file": "PT_Sans-Narrow-Web-Bold.ttf", "cap": 0.700, "avg": 0.546,
    },
    "lato": {
        "label": "Lato Black", "family": "Lato Black",
        "file": "Lato-Black.ttf", "cap": 0.726, "avg": 0.766,
    },
    "play": {
        "label": "Play", "family": "Play",
        "file": "Play-Bold.ttf", "cap": 0.649, "avg": 0.727,
    },
    "philosopher": {
        "label": "Philosopher", "family": "Philosopher",
        "file": "Philosopher-Bold.ttf", "cap": 0.660, "avg": 0.715,
    },
    "oswald": {
        "label": "Oswald", "family": "Oswald Bold",
        "file": "Oswald-Bold.ttf", "cap": 0.810, "avg": 0.884,
    },
    "robotocond": {
        "label": "Roboto Condensed", "family": "Roboto Condensed Bold",
        "file": "RobotoCondensed-Bold.ttf", "cap": 0.711, "avg": 0.879,
    },
    "inter": {
        "label": "Inter Black", "family": "Inter Black",
        "file": "Inter-Black.ttf", "cap": 0.728, "avg": 1.080,
    },
    "rubik": {
        "label": "Rubik ExtraBold", "family": "Rubik ExtraBold",
        "file": "Rubik-ExtraBold.ttf", "cap": 0.700, "avg": 1.113,
    },
    "manrope": {
        "label": "Manrope ExtraBold", "family": "Manrope ExtraBold",
        "file": "Manrope-ExtraBold.ttf", "cap": 0.720, "avg": 1.062,
    },
    "unbounded": {
        "label": "Unbounded", "family": "Unbounded Bold",
        "file": "Unbounded-Bold.ttf", "cap": 0.750, "avg": 1.397,
    },
    "caveat": {
        "label": "Caveat", "family": "Caveat Bold",
        "file": "Caveat-Bold.ttf", "cap": 0.610, "avg": 0.764,
    },
    "yeseva": {
        "label": "Yeseva One", "family": "Yeseva One",
        "file": "YesevaOne-Regular.ttf", "cap": 0.700, "avg": 1.090,
    },
    "exo2": {
        "label": "Exo 2", "family": "Exo 2 Bold",
        "file": "Exo2-Bold.ttf", "cap": 0.690, "avg": 1.033,
    },
    "comfortaa": {
        "label": "Comfortaa", "family": "Comfortaa Bold",
        "file": "Comfortaa-Bold.ttf", "cap": 0.781, "avg": 1.166,
    },
    "golos": {
        "label": "Golos Text", "family": "Golos Text Bold",
        "file": "GolosText-Bold.ttf", "cap": 0.700, "avg": 1.048,
    },
    "onest": {
        "label": "Onest", "family": "Onest ExtraBold",
        "file": "Onest-ExtraBold.ttf", "cap": 0.708, "avg": 1.042,
    },
    "marmelad": {
        "label": "Marmelad", "family": "Marmelad",
        "file": "Marmelad-Regular.ttf", "cap": 0.709, "avg": 0.964,
    },
    "badscript": {
        "label": "Bad Script", "family": "Bad Script",
        "file": "BadScript-Regular.ttf", "cap": 0.960, "avg": 0.755,
    },
    "marckscript": {
        "label": "Marck Script", "family": "Marck Script",
        "file": "MarckScript-Regular.ttf", "cap": 0.638, "avg": 0.868,
    },
    "ruslan": {
        "label": "Ruslan Display", "family": "Ruslan Display",
        "file": "RuslanDisplay-Regular.ttf", "cap": 0.500, "avg": 1.268,
    },
    "stalinist": {
        "label": "Stalinist One", "family": "Stalinist One",
        "file": "StalinistOne-Regular.ttf", "cap": 0.700, "avg": 1.926,
    },
    "underdog": {
        "label": "Underdog", "family": "Underdog",
        "file": "Underdog-Regular.ttf", "cap": 0.710, "avg": 0.943,
    },
    "geologica": {
        "label": "Geologica Bold", "family": "Geologica Bold",
        "file": "Geologica-Bold.ttf", "cap": 0.700, "avg": 1.087,
    },
    "ibmplexcond": {
        "label": "IBM Plex Sans Condensed SemiBold", "family": "IBM Plex Sans Cond SmBld",
        "file": "IBMPlexSansCondensed-SemiBold.ttf", "cap": 0.698, "avg": 0.923,
    },
    "rubikmono": {
        "label": "Rubik Mono One", "family": "Rubik Mono One",
        "file": "RubikMonoOne-Regular.ttf", "cap": 0.700, "avg": 1.488,
    },
}

POSITIONS = ("bottom", "middle", "top")

# РўРµРјРї СЃСѓР±С‚РёС‚СЂРѕРІ: СЃРєРѕР»СЊРєРѕ СЃР»РѕРІ РІ СЂРµРїР»РёРєРµ Рё СЃРєРѕР»СЊРєРѕ РѕРЅР° РІРёСЃРёС‚ РїРѕСЃР»Рµ СЂРµС‡Рё.
# В«РЎРїРѕРєРѕР№РЅРѕВ» вЂ” РєРѕСЂРѕС‚РєРёРµ СЂРµРїР»РёРєРё Рё РїР°СѓР·Р° РЅР° С‡С‚РµРЅРёРµ, В«Р‘С‹СЃС‚СЂРѕВ» вЂ” РїР»РѕС‚РЅР°СЏ РЅР°СЂРµР·РєР°.
SPEED_PRESETS = {
    "calm": {"max_words": 8, "max_chars": 30, "max_gap": 1.10, "hold": 0.60, "min_cue": 1.8, "fade": (90, 130)},
    "normal": {"max_words": 6, "max_chars": 24, "max_gap": 0.80, "hold": 0.40, "min_cue": 1.4, "fade": (75, 105)},
    "fast": {"max_words": 4, "max_chars": 18, "max_gap": 0.55, "hold": 0.20, "min_cue": 1.1, "fade": (60, 85)},
}
SPEEDS = tuple(SPEED_PRESETS)

ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {play_w}
PlayResY: {play_h}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{font_family},{sub_size},{sub_primary},{sub_secondary},{outline_color},{sub_back},0,0,0,0,100,100,1,0,{border_style},{outline},{shadow},2,{margin_lr},{margin_lr},{margin_v_sub},1
Style: Hook,{font_family},{hook_size},&H00FFFFFF,&H00FFFFFF,{hook_outline_color},&H50000000,0,0,0,0,100,100,0.5,0,1,{hook_outline},{hook_shadow},8,{margin_lr},{margin_lr},{margin_v_hook},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

_EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF\u2190-\u21FF\u2B00-\u2BFF]+"
)

# СЌРјРїРёСЂРёС‡РµСЃРєРёРµ РєРѕСЌС„С„РёС†РёРµРЅС‚С‹ libass: РєРµРіР»СЊ ~0.45 РѕС‚ РЅРѕРјРёРЅР°Р»Р°, С€РёСЂРёРЅР° СЃРёРјРІРѕР»Р° ~0.62
_RENDER_FACTOR = 0.45
_WIDTH_FACTOR = 0.62
_SAFE_WIDTH = 940.0


def font_exists(key: str) -> bool:
    if key in FONTS:
        return True
    try:
        from . import custom_fonts

        return custom_fonts.get(key) is not None
    except Exception:
        return False


def font_info(key: str) -> Dict[str, Any]:
    if key in FONTS:
        return FONTS[key]
    try:
        from . import custom_fonts

        custom = custom_fonts.get(key)
        if custom:
            return {**FONTS["montserrat"], **custom}
    except Exception:
        pass
    return FONTS["montserrat"]


def fonts_payload() -> List[Dict[str, str]]:
    return [{"key": k, "label": v["label"]} for k, v in FONTS.items()]


def _clean(text: str) -> str:
    text = _EMOJI_RE.sub("", text)
    text = text.replace("{", "(").replace("}", ")").replace("\\", "/")
    return re.sub(r"\s+", " ", text).strip()


# Р—Р°РїР°СЃ РїРѕ С€РёСЂРёРЅРµ: РµСЃР»Рё libass РЅРµ РЅР°Р№РґС‘С‚ РЅР°С€ С€СЂРёС„С‚ Рё РїРѕРґСЃС‚Р°РІРёС‚ СЃРёСЃС‚РµРјРЅС‹Р№,
# РѕРЅ РѕР±С‹С‡РЅРѕ С€РёСЂРµ РЅР° 15вЂ“20%, Рё Р±РµР· Р·Р°РїР°СЃР° СЃС‚СЂРѕРєРё РІС‹Р»РµР·Р°Р»Рё Р·Р° РєР°РґСЂ.
_WIDTH_RESERVE = 1.15
# РћС†РµРЅРєР° С€РёСЂРёРЅС‹ РґР»СЏ Р°РІС‚Рѕ-СѓРјРµРЅСЊС€РµРЅРёСЏ: СЃРёСЃС‚РµРјРЅС‹Р№ С€СЂРёС„С‚-Р·Р°РјРµРЅР° С€РёСЂРµ РЅР°С€РµРіРѕ РЅР°
# 15вЂ“20%, РїРѕСЌС‚РѕРјСѓ СЃС‡РёС‚Р°РµРј СЃ Р·Р°РїР°СЃРѕРј вЂ” РёРЅР°С‡Рµ СѓРјРµРЅСЊС€РµРЅРёРµ РїСЂРѕСЃС‚Рѕ РЅРµ СЃСЂР°Р±Р°С‚С‹РІР°Р»Рѕ.
_SHRINK_RESERVE = 1.18


def _char_advance(font: Dict[str, Any], size: int) -> float:
    """РЎСЂРµРґРЅСЏСЏ С€РёСЂРёРЅР° СЃРёРјРІРѕР»Р° РІ РїРёРєСЃРµР»СЏС… РґР»СЏ СЌС‚РѕРіРѕ С€СЂРёС„С‚Р° Рё СЂР°Р·РјРµСЂР°."""
    return max(0.3, float(font["avg"])) * max(20, size) * _WIDTH_FACTOR


def _chars_per_line(font: Dict[str, Any], size: int, safe_width: float = _SAFE_WIDTH) -> int:
    advance = _char_advance(font, size) * _WIDTH_RESERVE
    cap = 38 if safe_width >= 1400 else 24
    return max(8, min(cap, int(safe_width / advance)))


def _wrap(text: str, max_chars: int, max_lines: int = 2) -> List[str]:
    words = text.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        candidate = (cur + " " + w).strip()
        if len(candidate) <= max_chars or not cur:
            cur = candidate
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:max_lines]


def _cues(words: List[Dict[str, Any]], max_chars: int = 32, max_words: int = 6,
          max_gap: float = 0.55) -> List[List[Dict[str, Any]]]:
    cues: List[List[Dict[str, Any]]] = []
    cur: List[Dict[str, Any]] = []
    for w in words:
        token = (w.get("word") or "").strip()
        if not token:
            continue
        if cur:
            gap = float(w["start"]) - float(cur[-1]["end"])
            length = len(" ".join(x["word"] for x in cur)) + len(token) + 1
            if gap > max_gap or length > max_chars or len(cur) >= max_words:
                cues.append(cur)
                cur = []
        cur.append(w)
        if re.search(r"[.!?вЂ¦]$", token):
            cues.append(cur)
            cur = []
    if cur:
        cues.append(cur)
    return cues


def _merge_short_cues(cues: List[List[Dict[str, Any]]], clip_len: float,
                      max_chars: int, max_words: int) -> List[List[Dict[str, Any]]]:
    """РћР±СЉРµРґРёРЅСЏРµС‚ СЃР»РёС€РєРѕРј РєРѕСЂРѕС‚РєРёРµ СЂРµРїР»РёРєРё, РµСЃР»Рё РІРјРµСЃС‚Рµ РѕРЅРё РїРѕРјРµС‰Р°СЋС‚СЃСЏ РІ РєР°РґСЂ."""
    merged: List[List[Dict[str, Any]]] = []

    def fits(left: List[Dict[str, Any]], right: List[Dict[str, Any]]) -> bool:
        return (len(left) + len(right) <= max_words
                and len(" ".join(word["word"] for word in left + right)) <= max_chars)

    for cue in cues:
        if merged:
            previous = merged[-1]
            available = cue[0]["start"] - previous[0]["start"]
            same_frame = round(cue[0]["start"] * 100) == round(previous[0]["start"] * 100)
            if same_frame or (available < 0.35 and fits(previous, cue)):
                previous.extend(cue)
                continue
        merged.append(list(cue))
    if len(merged) > 1:
        previous, last = merged[-2:]
        if (clip_len - last[0]["start"] < 0.35
                and last[0]["start"] - previous[-1]["end"] < 0.35
                and fits(previous, last)):
            previous.extend(merged.pop())
    return merged


def _pos_tag(position: str, offset: int, free_pos: Optional[List[float]] = None,
             play_w: int = PLAY_W, play_h: int = PLAY_H,
             split_ratio: Optional[float] = None) -> str:
    """Р’РѕР·РІСЂР°С‰Р°РµС‚ override-С‚РµРі РїРѕР»РѕР¶РµРЅРёСЏ. offset > 0 вЂ” РІС‹С€Рµ/РґР°Р»СЊС€Рµ РѕС‚ РєСЂР°СЏ."""
    if free_pos and len(free_pos) == 2:
        try:
            fx = max(0.05, min(0.95, float(free_pos[0])))
            fy = max(0.05, min(0.95, float(free_pos[1])))
            return f"\\an5\\pos({int(round(fx * play_w))},{int(round(fy * play_h))})"
        except (TypeError, ValueError):
            pass
    scaled_offset = int(round(offset * (play_h / 1920.0)))
    cx = play_w // 2
    if position == "top":
        base_y = int(round(play_h * (260.0 / 1920.0)))
        y = max(int(round(play_h * 0.032)), base_y - scaled_offset)
        return f"\\an8\\pos({cx},{y})"
    if position == "middle":
        y = max(int(round(play_h * 0.08)), min(int(round(play_h * 0.92)), play_h // 2 - scaled_offset))
        return f"\\an5\\pos({cx},{y})"
    if split_ratio is not None:
        ratio = max(0.35, min(0.80, float(split_ratio)))
        base_y = int(round(play_h * ratio))
        y = max(int(round(play_h * 0.12)), min(int(round(play_h * 0.90)), base_y - scaled_offset))
        return f"\\an5\\pos({cx},{y})"
    base_y = int(round(play_h * (1580.0 / 1920.0)))
    y = max(int(round(play_h * 0.12)), min(int(round(play_h * 0.958)), base_y - scaled_offset))
    return f"\\an2\\pos({cx},{y})"


def _plain(token: str) -> str:
    return re.sub(r"[^\w]+", "", str(token or "").lower().replace("С‘", "Рµ"))


def to_srt(words: List[Dict[str, Any]], start: float, end: float,
           max_words: int = 6) -> str:
    """SRT РґР»СЏ С‚РµС…, РєС‚Рѕ РјРѕРЅС‚РёСЂСѓРµС‚ СЃР°Рј: СЃР»РѕРІР° СЃРѕР±РёСЂР°СЋС‚СЃСЏ РІ РєРѕСЂРѕС‚РєРёРµ СЂРµРїР»РёРєРё."""
    def stamp(seconds: float) -> str:
        total = max(0, round((float(seconds) - start) * 1000))
        seconds, millis = divmod(total, 1000)
        hours, rest = divmod(seconds, 3600)
        minutes, secs = divmod(rest, 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    cues: List[List[Dict[str, Any]]] = []
    current: List[Dict[str, Any]] = []
    for w in words or []:
        if float(w.get("end", 0)) <= start or float(w.get("start", 0)) >= end:
            continue
        current.append(w)
        text = " ".join(x["word"] for x in current)
        if len(current) >= max_words or text.rstrip().endswith((".", "!", "?", "вЂ¦")):
            cues.append(current)
            current = []
    if current:
        cues.append(current)

    lines: List[str] = []
    for index, cue in enumerate(cues, start=1):
        text = " ".join(w["word"] for w in cue).strip()
        if not text:
            continue
        lines.append(f"{index}\n{stamp(max(start, float(cue[0]['start'])))} --> "
                     f"{stamp(min(end, float(cue[-1]['end'])))}\n{text}\n")
    return "\n".join(lines)


def retime_words(words: List[Dict[str, Any]], text: str) -> List[Dict[str, Any]]:
    """РџРµСЂРµРЅРѕСЃРёС‚ РїСЂР°РІР»РµРЅС‹Р№ С‚РµРєСЃС‚ РѕР±СЂР°С‚РЅРѕ РЅР° С‚Р°Р№РјРёРЅРіРё СЃР»РѕРІ.

    РџРѕР»СЊР·РѕРІР°С‚РµР»СЊ РёСЃРїСЂР°РІР»СЏРµС‚ В«Р±Р°РєВ» РЅР° В«Р±Р°РіВ» РёР»Рё РёРјСЏ Р±СЂРµРЅРґР°, Р° СЃСѓР±С‚РёС‚СЂС‹ РґРѕР»Р¶РЅС‹
    РѕСЃС‚Р°С‚СЊСЃСЏ СЃРёРЅС…СЂРѕРЅРЅС‹РјРё: РЅРµРёР·РјРµРЅС‘РЅРЅС‹Рµ СЃР»РѕРІР° СЃРѕС…СЂР°РЅСЏСЋС‚ СЃРІРѕРё С‚Р°Р№РјРёРЅРіРё, РЅРѕРІС‹Рµ
    СЂР°СЃРїСЂРµРґРµР»СЏСЋС‚СЃСЏ РїРѕ РІСЂРµРјРµРЅРё Р·Р°РјРµРЅС‘РЅРЅРѕРіРѕ РєСѓСЃРєР°. РўР°Рє РїСЂР°РІРєР° С‚РµРєСЃС‚Р° РЅРµ С‚СЂРµР±СѓРµС‚
    СЂСѓС‡РЅРѕР№ СЂР°СЃСЃС‚Р°РЅРѕРІРєРё РІСЂРµРјРµРЅРё РїРѕ СЃР»РѕРІР°Рј.
    """
    import difflib

    clean = (text or "").strip()
    if not clean:
        return []
    original = [dict(w) for w in (words or [])]
    if not original:
        return []
    new_tokens = clean.split()
    ref = [_plain(w.get("word")) for w in original]
    hyp = [_plain(t) for t in new_tokens]

    matcher = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    out: List[Dict[str, Any]] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                item = dict(original[i1 + k])
                item["word"] = new_tokens[j1 + k]
                out.append(item)
            continue
        if tag == "delete":
            continue
        # replace / insert: СЂР°СЃС‚СЏРіРёРІР°РµРј РЅРѕРІС‹Рµ СЃР»РѕРІР° РЅР° РІСЂРµРјСЏ РёСЃС…РѕРґРЅРѕРіРѕ РєСѓСЃРєР°
        if i1 < i2:
            t0 = float(original[i1]["start"])
            t1 = float(original[i2 - 1]["end"])
        else:
            if i1 < len(original):
                t0 = float(original[i1].get("start", 0.0))
                t1 = t0 + 0.4
            else:
                t0 = float(original[-1].get("end", 0.0))
                t1 = t0 + 0.4
        if j2 - j1 == 1 and i2 > i1:
            # РѕРґРЅРѕ СЃР»РѕРІРѕ РІРјРµСЃС‚Рѕ РєСѓСЃРєР° вЂ” РѕСЃС‚Р°РІР»СЏРµРј СЂРѕРІРЅРѕ РёСЃС…РѕРґРЅС‹Р№ РёРЅС‚РµСЂРІР°Р»
            out.append({"word": new_tokens[j1], "start": round(t0, 3), "end": round(t1, 3)})
            continue
        count = max(1, j2 - j1)
        step = max(0.06, (t1 - t0) / count)
        for k in range(j2 - j1):
            start = t0 + k * step
            out.append({"word": new_tokens[j1 + k], "start": round(start, 3),
                        "end": round(start + step * 0.95, 3)})
    out.sort(key=lambda w: float(w.get("start", 0.0)))
    return out


def build_ass(words: List[Dict[str, Any]], clip_start: float, clip_end: float,
              hook: str = "", accent: str = "yellow", uppercase: bool = True,
              show_hook: bool = True, sub_size: int = 118, hook_size: int = 96,
              font: str = "montserrat",
              position: str = "bottom", offset: int = 0,
              free_pos: Optional[List[float]] = None,
              speed: str = "calm",
              aspect: str = "9:16",
              animation: str = "pop",
              sub_style: str = "classic",
              outline_enabled: bool = True,
              outline_width: int = 7,
              outline_color: str = "#000000",
              split_ratio: Optional[float] = None) -> str:
    """РЎРѕР±РёСЂР°РµС‚ ASS-С„Р°Р№Р» РґР»СЏ С„СЂР°РіРјРµРЅС‚Р°. РўР°Р№РјРёРЅРіРё СЃР»РѕРІ Р°Р±СЃРѕР»СЋС‚РЅС‹Рµ (РѕС‚ РЅР°С‡Р°Р»Р° РІРёРґРµРѕ)."""
    play_w, play_h = ASPECT_RES.get(aspect, (PLAY_W, PLAY_H))
    font_scale = ASPECT_FONT_SCALE.get(aspect, 1.0)
    safe_width = round(play_w * (940.0 / 1080.0), 1)
    accent_color = hex_to_ass_color(accent, ACCENTS["yellow"])
    style_primary = accent_color.rstrip("&")
    if style_primary.startswith("&H") and len(style_primary) == 8:
        style_primary = "&H00" + style_primary[2:]
    ass_outline_color = hex_to_ass_color(outline_color, "&H000000&").rstrip("&")
    if ass_outline_color.startswith("&H") and len(ass_outline_color) == 8:
        ass_outline_color = "&H00" + ass_outline_color[2:]
    info = font_info(font)
    scale = (0.700 / float(info["cap"])) * font_scale
    size = max(36, min(240, int(round(sub_size * scale))))
    hook_size_eff = max(28, int(round(hook_size * scale)))
    chars = _chars_per_line(info, size, safe_width=safe_width)
    if position not in POSITIONS:
        position = "bottom"
    anim = str(animation or "pop").strip().lower()
    if anim not in ANIMATIONS:
        anim = "pop"
    style_kind = str(sub_style or "classic").strip().lower()
    if style_kind not in SUB_STYLES:
        style_kind = "classic"

    preset = SPEED_PRESETS.get(str(speed), SPEED_PRESETS["calm"])
    raw_ow = max(0, min(14, int(outline_width))) if outline_enabled else 0
    outline = int(round(raw_ow * font_scale)) if raw_ow > 0 else 0
    hook_outline = max(0, int(round((raw_ow + 1) * font_scale))) if raw_ow > 0 else 0
    shadow = max(2, int(round(4 * font_scale))) if outline_enabled else 2
    hook_shadow = shadow
    border_style = 1
    sub_outline_col = ass_outline_color
    sub_back = "&H78000000"
    style_blur = "\\blur0.5"

    if style_kind == "plate":
        border_style = 3
        outline = max(10, int(round(14 * font_scale)))
        sub_outline_col = "&H520A0A0B"
        sub_back = "&H520A0A0B"
        shadow = 0
        style_blur = ""
    elif style_kind == "neon":
        outline = max(3, int(round(max(4, raw_ow) * font_scale)))
        shadow = 0
        style_blur = "\\blur0.4"
    elif style_kind == "shadow":
        outline = max(1, int(round(2 * font_scale))) if outline_enabled else 0
        shadow = max(4, int(round(6 * font_scale)))
        sub_back = "&H50000000"
        style_blur = "\\blur0.8"
    elif style_kind == "minimal":
        outline = max(1, int(round(2 * font_scale))) if outline_enabled else 0
        shadow = max(1, int(round(2 * font_scale)))
        style_blur = "\\blur0.4"

    margin_lr = int(round(play_w * (70.0 / 1080.0)))
    margin_v_sub = int(round(play_h * (320.0 / 1920.0)))
    margin_v_hook = int(round(play_h * (240.0 / 1920.0)))
    header = ASS_HEADER.format(
        play_w=play_w, play_h=play_h,
        font_family=info["family"], sub_size=size, hook_size=hook_size_eff,
        outline=outline, hook_outline=hook_outline, shadow=shadow, hook_shadow=hook_shadow,
        outline_color=sub_outline_col, hook_outline_color=ass_outline_color,
        sub_back=sub_back, border_style=border_style,
        margin_lr=margin_lr, margin_v_sub=margin_v_sub, margin_v_hook=margin_v_hook,
        sub_primary=style_primary, sub_secondary="&H00FFFFFF",
    )
    events: List[str] = []
    clip_len = max(0.1, clip_end - clip_start)
    pos = _pos_tag(position, int(offset), free_pos, play_w=play_w, play_h=play_h,
                   split_ratio=split_ratio)

    local = []
    for w in words:
        if float(w["end"]) <= clip_start:
            continue
        s = max(0.0, float(w["start"]) - clip_start)
        e = max(s + 0.05, float(w["end"]) - clip_start)
        if s >= clip_len:
            continue
        token = _clean(str(w.get("word") or ""))
        if not token:
            continue
        if uppercase:
            token = token.upper()
        # РќР° С‚РѕС‡РЅРѕСЃС‚Рё ASS РїРѕСЃР»РµРґРЅРµРјСѓ СЃР»РѕРІСѓ РЅСѓР¶РЅР° С…РѕС‚СЏ Р±С‹ РѕРґРЅР° СЃРѕС‚Р°СЏ СЃРµРєСѓРЅРґС‹.
        local.append({"word": token, "start": min(s, round(clip_len, 2) - 0.01),
                      "end": min(e, clip_len)})

    local.sort(key=lambda item: item["start"])

    if show_hook and hook.strip():
        hook_text = _clean(hook).upper() if uppercase else _clean(hook)
        if len(hook_text) > 50:
            hook_text = hook_text[:49].rsplit(" ", 1)[0].rstrip(" ,.-вЂ”") + "вЂ¦"
        hook_lines = _wrap(hook_text, max(10, int(chars * 1.15)), 3)
        body = "\\N".join(hook_lines)
        # РҐСѓРє С‚РѕР¶Рµ РЅРµ РґРѕР»Р¶РµРЅ РІС‹Р»РµР·Р°С‚СЊ Р·Р° РєР°РґСЂ РїСЂРё С€РёСЂРѕРєРѕРј РїРѕРґСЃС‚Р°РІР»РµРЅРЅРѕРј С€СЂРёС„С‚Рµ.
        hook_widest = max((len(line) for line in hook_lines), default=0) * _char_advance(
            info, hook_size_eff)
        hook_shrink = 1.0
        if hook_widest > safe_width:
            hook_shrink = max(0.6, safe_width / (hook_widest * _SHRINK_RESERVE))
        hook_size_tag = (f"\\fs{max(28, int(round(hook_size_eff * hook_shrink)))}"
                         if hook_shrink < 0.995 else "")
        start, end = 0.15, min(clip_len - 0.1, max(1.8, min(4.2, clip_len * 0.3)))
        # РµСЃР»Рё СЃСѓР±С‚РёС‚СЂС‹ СЃРІРµСЂС…Сѓ вЂ” С…СѓРє СѓРІРѕРґРёРј РІРЅРёР·, С‡С‚РѕР±С‹ РЅРµ РїРµСЂРµРєСЂС‹РІР°Р»РёСЃСЊ
        hook_y_bottom = int(round(play_h * (1700.0 / 1920.0)))
        hook_y_top = int(round(play_h * (240.0 / 1920.0)))
        hook_pos = (f"\\an2\\pos({play_w // 2},{hook_y_bottom})" if position == "top"
                    else f"\\an8\\pos({play_w // 2},{hook_y_top})")
        events.append(
            f"Dialogue: 2,{ass_time(start)},{ass_time(end)},Hook,,0,0,0,,"
            f"{{{hook_pos}\\fad(160,220){hook_size_tag}\\blur0.5"
            f"\\fscx88\\fscy88\\t(0,120,\\fscx105\\fscy105)\\t(120,210,\\fscx100\\fscy100)}}"
            f"{body}"
        )

    # РљРѕСЂРѕС‚РєРёРµ СЂРµРїР»РёРєРё + РєР°СЂР°РѕРєРµ-РїРѕРґСЃРІРµС‚РєР°: С‚РµРєСЃС‚ РЅРµ В«РјРёРіР°РµС‚В» РЅР° РєР°Р¶РґРѕРј СЃР»РѕРІРµ,
    # Р° РїР»Р°РІРЅРѕ Р·Р°РєСЂР°С€РёРІР°РµС‚СЃСЏ С†РІРµС‚РѕРј Р°РєС†РµРЅС‚Р° Рё РІРёСЃРёС‚ РµС‰С‘ РЅРµРјРЅРѕРіРѕ РїРѕСЃР»Рµ СЂРµС‡Рё.
    cue_chars = max(12, min(int(chars * 2 - 2), int(preset["max_chars"])))
    max_words = int(preset["max_words"])
    cues = _cues(local, max_chars=cue_chars, max_words=max_words, max_gap=float(preset["max_gap"]))
    cues = _merge_short_cues(cues, clip_len, cue_chars, max_words)
    fade_in, fade_out = preset["fade"]
    clip_end_cs = max(1, int(round(clip_len * 100)))
    last_sub_end_cs = 0
    turn_state = {"last_end": -1.0, "turn": 0}
    for index, cue in enumerate(cues):
        cue0 = cue[0]
        gap = cue0["start"] - turn_state["last_end"] if turn_state["last_end"] >= 0 else 1e9
        cue_text_lc = " ".join(str(w.get("word", "")) for w in cue).lower()
        if gap > 1.2 or cue_text_lc.startswith(">>") or " >> " in cue_text_lc:
            turn_state["turn"] += 1
        turn_color = TURN_COLORS[turn_state["turn"] % len(TURN_COLORS)]
        spoken_end_word = max(float(w["end"]) for w in cue)
        turn_state["last_end"] = max(turn_state["last_end"], spoken_end_word)
        raw_cue_start_cs = int(round(cue0["start"] * 100))
        cue_start_cs = max(last_sub_end_cs, raw_cue_start_cs)
        spoken_end = max(word["end"] for word in cue)
        next_start = cues[index + 1][0]["start"] if index + 1 < len(cues) else clip_len
        next_start_cs = min(clip_end_cs, int(round(next_start * 100)))
        desired_end_cs = int(round(max(
            spoken_end + float(preset["hold"]),
            (cue_start_cs / 100.0) + float(preset["min_cue"]),
        ) * 100))
        cue_end_cs = min(next_start_cs, desired_end_cs)
        if cue_end_cs <= cue_start_cs:
            continue
        cue_start = cue_start_cs / 100.0
        cue_end = cue_end_cs / 100.0
        tokens = [w["word"] for w in cue]
        tokens = [_clean_ass_token(t) for t in tokens]
        # РїРµСЂРµРЅРѕСЃ СЃС‚СЂРѕРє: 1вЂ“2 СЃС‚СЂРѕРєРё, СЃР±Р°Р»Р°РЅСЃРёСЂРѕРІР°РЅРЅС‹Рµ РїРѕ С€РёСЂРёРЅРµ
        line_groups = [[i for i in range(len(tokens))]]
        total_len = sum(len(t) + 1 for t in tokens) - 1
        if total_len > chars and len(tokens) > 1:
            # РџРµСЂРµРЅРѕСЃРёРј РІСЃРµРіРґР°, РєРѕРіРґР° С‚РµРєСЃС‚ РЅРµ РІР»РµР·Р°РµС‚ РІ РѕРґРЅСѓ СЃС‚СЂРѕРєСѓ: СЂР°РЅСЊС€Рµ РїСЂРё
            # РЅРµСѓРґР°С‡РЅРѕРј РїРѕРґР±РѕСЂРµ РІСЃСЏ СЂРµРїР»РёРєР° РѕСЃС‚Р°РІР°Р»Р°СЃСЊ РѕРґРЅРѕР№ РґР»РёРЅРЅРѕР№ СЃС‚СЂРѕРєРѕР№ Рё
            # СѓРµР·Р¶Р°Р»Р° Р·Р° РєСЂР°СЏ РєР°РґСЂР°. РўРµРїРµСЂСЊ РІС‹Р±РёСЂР°РµРј СЂР°Р·Р±РёРµРЅРёРµ СЃ СЃР°РјРѕР№ РєРѕСЂРѕС‚РєРѕР№
            # В«РґР»РёРЅРЅРѕР№В» СЃС‚СЂРѕРєРѕР№.
            best, best_score = None, None
            for split in range(1, len(tokens)):
                left = " ".join(tokens[:split])
                right = " ".join(tokens[split:])
                score = (max(len(left), len(right)), abs(len(left) - len(right)))
                if best_score is None or score < best_score:
                    best, best_score = split, score
            if best:
                line_groups = [list(range(best)), list(range(best, len(tokens)))]

        # РґР»РёС‚РµР»СЊРЅРѕСЃС‚Рё \k: РєР°Р¶РґРѕРµ СЃР»РѕРІРѕ РїРѕРґСЃРІРµС‡РёРІР°РµС‚СЃСЏ СЂРѕРІРЅРѕ РІ СЃРІРѕР№ РјРѕРјРµРЅС‚
        karaoke: List[int] = []
        for wi, word in enumerate(cue):
            nxt = cue[wi + 1]["start"] if wi + 1 < len(cue) else cue_end
            karaoke.append(max(0, round(min(nxt, cue_end) * 100) - round(word["start"] * 100)))

        rendered: List[str] = []
        for group in line_groups:
            seg = " ".join(f"{{\\k{karaoke[ti]}}}{tokens[ti]}" for ti in group)
            if turn_color:
                seg = f"{{\\c{turn_color}}}{seg}{{\\c}}"
            rendered.append(seg)
        karaoke_total = sum(karaoke)
        expected_cs = int(round((cue_end - cue_start) * 100))
        fallback_plain = abs(karaoke_total - expected_cs) > 100 and len(cues) > 1
        if fallback_plain:
            plain_groups = []
            for group in line_groups:
                seg = " ".join(tokens[ti] for ti in group)
                if turn_color:
                    seg = f"{{\\c{turn_color}}}{seg}{{\\c}}"
                plain_groups.append(seg)
            body = _clean_ass_body("\\N".join(plain_groups))
        else:
            body = _clean_ass_body("\\N".join(rendered))
        # Р•СЃР»Рё СЃС‚СЂРѕРєР° С€РёСЂРµ Р±РµР·РѕРїР°СЃРЅРѕР№ РѕР±Р»Р°СЃС‚Рё (РґР»РёРЅРЅРѕРµ СЃР»РѕРІРѕ РёР»Рё РїРѕРґСЃС‚Р°РІР»РµРЅРЅС‹Р№
        # СЃРёСЃС‚РµРјРЅС‹Р№ С€СЂРёС„С‚), СѓРјРµРЅСЊС€Р°РµРј РєРµРіР»СЊ СЌС‚РѕР№ СЂРµРїР»РёРєРё: С‚РµРєСЃС‚ РѕСЃС‚Р°С‘С‚СЃСЏ РІ РєР°РґСЂРµ.
        advance = _char_advance(info, size)
        widest = max((len(" ".join(tokens[i] for i in group)) for group in line_groups),
                     default=0)
        width_px = widest * advance
        # Р”Р»РёРЅРЅРѕРµ СЃР»РѕРІРѕ РїРµСЂРµРЅРµСЃС‚Рё РЅРµР»СЊР·СЏ: РµРіРѕ СЃС‚СЂРѕРєР° РїРѕС‡С‚Рё РЅР°РІРµСЂРЅСЏРєР° РІС‹Р»РµР·РµС‚ Р·Р°
        # РєСЂР°СЏ, РµСЃР»Рё libass РїРѕРґСЃС‚Р°РІРёС‚ Р±РѕР»РµРµ С€РёСЂРѕРєРёР№ СЃРёСЃС‚РµРјРЅС‹Р№ С€СЂРёС„С‚.
        longest_word = max((len(token) for token in tokens), default=0)
        shrink = 1.0
        if width_px > safe_width or longest_word > chars:
            shrink = max(0.6, safe_width / (width_px * _SHRINK_RESERVE))
        size_tag = f"\\fs{max(36, int(round(size * shrink)))}" if shrink < 0.995 else ""
        fade_limit = max(0, round((cue_end - cue_start) * 200))
        pos_eff = pos

        def _emit_line_cs(ev_start_cs: int, ev_end_cs: int, ev_pos: str, ev_tags: str, ev_body: str) -> None:
            if ev_end_cs <= ev_start_cs:
                return
            ts0 = _ass_time_cs(ev_start_cs)
            ts1 = _ass_time_cs(ev_end_cs)
            if style_kind == "neon":
                glow_bord = max(6, outline + 5)
                events.append(
                    f"Dialogue: 0,{ts0},{ts1},Sub,,0,0,0,,"
                    f"{{{ev_pos}{ev_tags}\\1a&HFF&\\3c{accent_color}\\bord{glow_bord}\\blur6\\shad0}}{ev_body}"
                )
                events.append(
                    f"Dialogue: 1,{ts0},{ts1},Sub,,0,0,0,,"
                    f"{{{ev_pos}{ev_tags}}}{ev_body}"
                )
            else:
                events.append(
                    f"Dialogue: 0,{ts0},{ts1},Sub,,0,0,0,,"
                    f"{{{ev_pos}{ev_tags}}}{ev_body}"
                )

        if anim == "wordpop":
            # РџРѕСЃР»РѕРІРЅРѕРµ РґРёРЅР°РјРёС‡РЅРѕРµ РІС‹РґРµР»РµРЅРёРµ СЃРѕ СЃС‚СЂРѕРіРёРј Р·Р°РїСЂРµС‚РѕРј РїРµСЂРµРєСЂС‹С‚РёСЏ РёРЅС‚РµСЂРІР°Р»РѕРІ (РІ СЃР°РЅС‚РёСЃРµРєСѓРЅРґР°С…).
            cur_cs = cue_start_cs
            for wi, word in enumerate(cue):
                if cur_cs >= cue_end_cs:
                    break
                w_start_cs = cur_cs if wi == 0 else max(cur_cs, min(cue_end_cs, int(round(float(word["start"]) * 100))))
                if wi + 1 < len(cue):
                    raw_nxt_cs = int(round(float(cue[wi + 1]["start"]) * 100))
                    w_end_cs = min(cue_end_cs, max(w_start_cs, raw_nxt_cs))
                else:
                    w_end_cs = cue_end_cs
                if w_end_cs <= w_start_cs:
                    continue
                cur_cs = w_end_cs
                wp_lines: List[str] = []
                for group in line_groups:
                    line_parts: List[str] = []
                    for ti in group:
                        tok = tokens[ti]
                        if ti == wi:
                            line_parts.append(
                                f"{{\\1c{accent_color}\\fscx113\\fscy113\\t(0,95,\\fscx106\\fscy106)}}"
                                f"{tok}{{\\fscx100\\fscy100\\1c&H00FFFFFF&}}"
                            )
                        elif ti < wi:
                            line_parts.append(f"{{\\1c&H00FFFFFF&}}{tok}")
                        else:
                            line_parts.append(f"{{\\1c&H00D4D4D8&}}{tok}")
                    wp_lines.append(" ".join(line_parts))
                wp_body = _clean_ass_body("\\N".join(wp_lines))
                dur_s = (w_end_cs - w_start_cs) / 100.0
                fi = min(65, max(0, round(dur_s * 400))) if wi == 0 else 0
                fo = min(90, max(0, round(dur_s * 400))) if wi == len(cue) - 1 else 0
                fad_tag = f"\\fad({fi},{fo})" if (fi or fo) else ""
                intro_scale = "\\fscx90\\fscy90\\t(0,90,\\fscx100\\fscy100)" if wi == 0 else ""
                wp_tags = f"{fad_tag}{size_tag}{style_blur}{intro_scale}"
                _emit_line_cs(w_start_cs, w_end_cs, pos_eff, wp_tags, wp_body)
            last_sub_end_cs = max(last_sub_end_cs, cur_cs)
            continue

        if anim == "none":
            tags = f"{size_tag}{style_blur}"
        elif anim == "fade":
            fi = min(max(140, fade_in), fade_limit)
            fo = min(max(160, fade_out), fade_limit)
            tags = f"\\fad({fi},{fo}){size_tag}{style_blur}"
        elif anim == "slide":
            m_pos = re.search(r"\\pos\((\d+),(\d+)\)", pos)
            if m_pos:
                px, py = int(m_pos.group(1)), int(m_pos.group(2))
                dy = max(18, int(round(play_h * 0.022)))
                move_tag = f"\\move({px},{min(play_h - 10, py + dy)},{px},{py},0,175)"
                pos_eff = re.sub(r"\\pos\(\d+,\d+\)", lambda _m, mt=move_tag: mt, pos)
            tags = f"\\fad({min(120, fade_limit)},{min(fade_out, fade_limit)}){size_tag}{style_blur}"
        elif anim == "bounce":
            tags = (f"\\fad({min(fade_in, fade_limit)},{min(fade_out, fade_limit)})"
                    f"{size_tag}{style_blur}"
                    f"\\fscx80\\fscy80\\t(0,105,\\fscx112\\fscy112)\\t(105,215,\\fscx100\\fscy100)")
        else:  # pop (default) вЂ” СЃРѕС‡РЅС‹Р№ РїСЂСѓР¶РёРЅРёСЃС‚С‹Р№ РІС‹Р»РµС‚ 84% -> 109% -> 100%
            tags = (f"\\fad({min(fade_in, fade_limit)},{min(fade_out, fade_limit)})"
                    f"{size_tag}{style_blur}"
                    f"\\fscx84\\fscy84\\t(0,95,\\fscx109\\fscy109)\\t(95,185,\\fscx100\\fscy100)")
        _emit_line_cs(cue_start_cs, cue_end_cs, pos_eff, tags, body)
        last_sub_end_cs = max(last_sub_end_cs, cue_end_cs)

    return header + "\n".join(events) + "\n"


