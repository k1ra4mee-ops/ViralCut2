"""Окно стримера (facecam): поиск камеры в кадре и параметры вставки.

Стримы и записи игр почти всегда устроены одинаково: большой кадр игры/экрана и
маленькое окно с лицом стримера в углу. Нарезка в вертикаль теряет это окно,
поэтому мы находим его и вставляем отдельной картинкой поверх готового клипа.

Поиск без ручной разметки: смотрим лица по кадрам и ищем устойчивое маленькое
лицо в одном и том же углу (в отличие от обычного разговора, где лицо занимает
большую часть кадра и гуляет по центру).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import utils
from .config import ASSETS_DIR

_MODEL = ASSETS_DIR / "models" / "yunet.onnx"
_MAX_CAM_SHARE = 0.36  # окно камеры не больше ~трети ширины кадра
LAYOUTS = ("split_top", "overlay")
CONTENT_FITS = ("cover", "blur")
SPLIT_PRESETS = (0.34, 0.38, 0.42, 0.48)
CORNERS = ("top-left", "top-right", "bottom-left", "bottom-right")


def _detector():
    import cv2

    if _MODEL.exists():
        try:
            return cv2.FaceDetectorYN.create(str(_MODEL), "", (320, 320), 0.6, 0.3, 5000), "yunet"
        except Exception:  # noqa: BLE001
            pass
    if hasattr(cv2, "CascadeClassifier") and hasattr(cv2, "data"):
        try:
            return cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"), "haar"
        except Exception:  # noqa: BLE001
            pass
    return None, "none"


def _faces(det, kind: str, frame) -> List[Tuple[float, float, float, float]]:
    import cv2

    h, w = frame.shape[:2]
    out: List[Tuple[float, float, float, float]] = []
    if kind == "yunet" and det is not None:
        try:
            det.setInputSize((w, h))
            _, found = det.detect(frame)
        except Exception:  # noqa: BLE001
            found = None
        for f in (found if found is not None else []):
            x, y, fw, fh = float(f[0]), float(f[1]), float(f[2]), float(f[3])
            if float(f[-1]) > 0.5 and fw > 12:
                out.append((x, y, fw, fh))
        return out
    if kind == "none" or det is None:
        return out
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    for (x, y, fw, fh) in det.detectMultiScale(gray, 1.1, 5, minSize=(18, 18)):
        out.append((float(x), float(y), float(fw), float(fh)))
    return out


def _corner(cx: float, cy: float, w: int, h: int) -> str:
    vertical = "top" if cy < h / 2 else "bottom"
    horizontal = "left" if cx < w / 2 else "right"
    return f"{vertical}-{horizontal}"


def detect_facecam(source: Path, start: float = 0.0, end: Optional[float] = None,
                   moments: int = 12) -> Optional[Dict[str, Any]]:
    """Возвращает координаты окна стримера в пикселях исходника или None.

    Ключевое отличие камеры стримера от лица в игре: она **не двигается**.
    Поэтому лица кластеризуются по позиции, и побеждает кластер, который
    встречается чаще всего и при этом стоит на месте.
    """
    try:
        import cv2
    except Exception:  # noqa: BLE001
        return None

    info = utils.probe(source)
    duration = float(info["duration"] or 0)
    end = duration if end is None else min(end, duration)
    if duration < 3 or end - start < 2:
        return None

    cap = cv2.VideoCapture(str(source))
    if not cap.isOpened():
        return None
    det, kind = _detector()
    moments_now = max(4, int(moments))
    rng = random.Random(int.from_bytes(os.urandom(4), "little") & 0x7FFFFFFF)
    duration_span = max(1e-6, end - start)
    timestamps = [start + duration_span * (i + 0.5 + rng.uniform(-0.14, 0.14)) / moments_now for i in range(moments_now)]
    extra = rng.randint(3, 6)
    timestamps += [start + duration_span * rng.uniform(0.02, 0.98) for _ in range(extra)]
    timestamps = sorted(set(round(t, 3) for t in timestamps))
    width, height = int(info["width"]), int(info["height"])
    boxes: List[Tuple[float, float, float, float]] = []
    try:
        for ts in timestamps:
            cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, ts) * 1000.0)
            ok, frame = cap.read()
            if not ok:
                continue
            h, w = frame.shape[:2]
            scale = min(1.0, 720 / max(1, w))
            small = cv2.resize(frame, (int(w * scale), int(h * scale))) if scale < 1 else frame
            for (x, y, fw, fh) in _faces(det, kind, small):
                fx, fy, fw, fh = x / scale, y / scale, fw / scale, fh / scale
                if fw > width * _MAX_CAM_SHARE or fw < width * 0.03:
                    continue  # крупный план или слишком мелко для окна камеры
                boxes.append((fx, fy, fw, fh))
    finally:
        cap.release()

    min_boxes = max(2, int(moments * 0.35))
    if len(boxes) < min_boxes:
        return None

    # кластеризация по центру: камера стоит на месте, лица в игре гуляют
    clusters: List[Dict[str, Any]] = []
    tolerance = width * 0.06
    for (fx, fy, fw, fh) in boxes:
        cx, cy = fx + fw / 2, fy + fh / 2
        for cluster in clusters:
            if abs(cx - cluster["cx"]) < tolerance and abs(cy - cluster["cy"]) < tolerance:
                cluster["items"].append((fx, fy, fw, fh))
                cluster["cx"] = sum(b[0] + b[2] / 2 for b in cluster["items"]) / len(cluster["items"])
                cluster["cy"] = sum(b[1] + b[3] / 2 for b in cluster["items"]) / len(cluster["items"])
                break
        else:
            clusters.append({"cx": cx, "cy": cy, "items": [(fx, fy, fw, fh)]})

    best = None
    best_score = 0.0
    for cluster in clusters:
        items = cluster["items"]
        if len(items) < max(2, moments * 0.3):
            continue
        xs = [b[0] + b[2] / 2 for b in items]
        ys = [b[1] + b[3] / 2 for b in items]
        mean_x = sum(xs) / len(xs)
        mean_y = sum(ys) / len(ys)
        spread = max(max(xs) - min(xs), max(ys) - min(ys)) / max(1.0, width)
        if spread > 0.12:  # лицо гуляет по всему кадру — это не окно камеры
            continue
        ws = [b[2] for b in items]
        mean_w = sum(ws) / len(ws)
        std_w = (sum((x - mean_w) ** 2 for x in ws) / len(ws)) ** 0.5 / max(1.0, width)
        coverage = len(items) / len(timestamps)
        # окно камеры: лицо одного размера и стоит на месте
        score = coverage * (1.0 - spread / 0.12) * (1.0 - min(1.0, std_w / 0.06))
        if score > best_score:
            best_score = score
            best = (cluster, coverage, spread)

    moved = best is None or coverage < 0.45
    moments_rects: List[Dict[str, Any]] = []
    if best is not None and not moved:
        for (fx, fy, fw, fh) in best[0]["items"]:
            moments_rects.append({"x": max(0, int(fx)), "y": max(0, int(fy)), "w": int(fw), "h": int(fh)})
    else:
        moved = True
        min_x = min(b[0] for b in boxes)
        min_y = min(b[1] for b in boxes)
        max_x = max(b[0] + b[2] for b in boxes)
        max_y = max(b[1] + b[3] for b in boxes)
        bw = max(40, int(max_x - min_x))
        bh = max(40, int(max_y - min_y))
        pad_x = int(bw * 0.12)
        pad_y = int(bh * 0.12)
        union = (max(0, min_x - pad_x), max(0, min_y - pad_y), min(width, bw + 2 * pad_x), min(height, bh + 2 * pad_y))
        best = ({"cx": min_x + bw / 2, "cy": min_y + bh / 2, "items": [union]}, len(boxes) / len(timestamps), 0.5)
        moments_rects = [{"x": union[0], "y": union[1], "w": union[2], "h": union[3]}]

    cluster, coverage, spread = best
    items = cluster["items"]
    widths = sorted(b[2] for b in items)
    heights = sorted(b[3] for b in items)
    xs = sorted(b[0] for b in items)
    ys = sorted(b[1] for b in items)
    mid = len(items) // 2
    fw, fh = widths[mid], heights[mid]
    fx, fy = xs[mid], ys[mid]
    # Широкоформатная рамка стримера (голова + плечи + фон камеры ~16:10)
    cam_w = min(max(int(fw * 2.55), 140), int(width * _MAX_CAM_SHARE))
    cam_h = min(max(int(fh * 1.95), 100), int(height * _MAX_CAM_SHARE))
    # Держим приятное горизонтальное соотношение для верхней полосы split_top
    if cam_w < int(cam_h * 1.25):
        cam_w = min(int(cam_h * 1.35), int(width * _MAX_CAM_SHARE))
    cx = fx + fw / 2
    cy = fy + fh * 0.56  # чуть ниже центра лица, чтобы плечи попадали в кадр
    x = max(0, min(int(cx - cam_w / 2), width - cam_w))
    y = max(0, min(int(cy - cam_h / 2), height - cam_h))
    # Если рамка почти касается края экрана (< 5%), аккуратно прижимаем к краю
    if x < int(width * 0.05):
        x = 0
    elif width - (x + cam_w) < int(width * 0.05):
        x = max(0, width - cam_w)
    if y < int(height * 0.05):
        y = 0
    elif height - (y + cam_h) < int(height * 0.05):
        y = max(0, height - cam_h)
    return {
        "x": x, "y": y, "w": cam_w, "h": cam_h,
        "corner": _corner(cx, cy, width, height),
        "coverage": round(coverage, 2),
        "drift": round(spread * 100, 1),
        "moved": moved,
        "moments": moments_rects,
    }


def normalize_pip_config(raw: Any) -> Optional[Dict[str, Any]]:
    """Приводит настройки окна стримера (`pip` / `split_top`) к безопасному виду."""
    if not isinstance(raw, dict) or not raw.get("enabled"):
        return None
    layout = str(raw.get("layout") or "split_top").strip().lower()
    if layout not in LAYOUTS:
        layout = "split_top"
    content_fit = str(raw.get("content_fit") or "cover").strip().lower()
    if content_fit not in CONTENT_FITS:
        content_fit = "cover"
    try:
        split_ratio = round(max(0.28, min(0.55, float(raw.get("split_ratio") or 0.38))), 2)
    except (TypeError, ValueError):
        split_ratio = 0.38
    cam_in = raw.get("cam")
    cam: Optional[Dict[str, Any]] = None
    if isinstance(cam_in, dict):
        try:
            cw = int(cam_in.get("w") or 0)
            ch = int(cam_in.get("h") or 0)
            cx = max(0, int(cam_in.get("x") or 0))
            cy = max(0, int(cam_in.get("y") or 0))
            if cw >= 32 and ch >= 32:
                cam = {"x": cx, "y": cy, "w": cw, "h": ch}
                if isinstance(cam_in.get("source"), (list, tuple)) and len(cam_in["source"]) >= 2:
                    cam["source"] = [int(cam_in["source"][0]), int(cam_in["source"][1])]
                if cam_in.get("corner") in CORNERS:
                    cam["corner"] = str(cam_in["corner"])
        except (TypeError, ValueError):
            cam = None
    corner = str(raw.get("cam_corner") or "").strip().lower()
    if corner not in CORNERS:
        corner = cam.get("corner") if cam and cam.get("corner") in CORNERS else None
    try:
        cam_share = round(max(0.15, min(0.45, float(raw.get("cam_share") or 0.28))), 2)
    except (TypeError, ValueError):
        cam_share = 0.28
    pos_in = raw.get("pos")
    if isinstance(pos_in, (list, tuple)) and len(pos_in) >= 2:
        try:
            pos = [max(0.0, min(1.0, float(pos_in[0]))), max(0.0, min(1.0, float(pos_in[1])))]
        except (TypeError, ValueError):
            pos = [0.72, 0.78]
    else:
        pos = [0.72, 0.78]
    try:
        size = round(max(0.12, min(0.45, float(raw.get("size") or 0.28))), 2)
    except (TypeError, ValueError):
        size = 0.28
    raw_radius = raw.get("radius")
    try:
        radius = 20 if raw_radius is None else max(0, min(60, int(raw_radius)))
    except (TypeError, ValueError):
        radius = 20
    return {
        "enabled": True,
        "layout": layout,
        "split_ratio": split_ratio,
        "content_fit": content_fit,
        "cam": cam,
        "cam_corner": corner,
        "cam_share": cam_share,
        "pos": pos,
        "size": size,
        "radius": radius,
    }


def corner_cam_box(source_w: int, source_h: int, corner: str, share: float = 0.28) -> Dict[str, int]:
    """Строит прямоугольник вебки в выбранном углу исходника (соотношение 16:10)."""
    sw = max(64, int(source_w or 1920))
    sh = max(64, int(source_h or 1080))
    cw = max(64, int(round(sw * max(0.15, min(0.45, float(share))))))
    ch = max(64, int(round(cw * 0.62)))
    ch = min(ch, int(sh * 0.45))
    margin_x = int(round(sw * 0.015))
    margin_y = int(round(sh * 0.015))
    cx = margin_x if "left" in str(corner) else max(0, sw - cw - margin_x)
    cy = margin_y if "top" in str(corner) else max(0, sh - ch - margin_y)
    return {"x": cx, "y": cy, "w": cw, "h": ch}


def build_stream_split_filters(
    cam: Dict[str, Any],
    w: int,
    h: int,
    *,
    split_ratio: float = 0.38,
    content_fit: str = "cover",
    src: str = "[0:v]",
    source_w: int = 1920,
    source_h: int = 1080,
) -> str:
    """Раскладка стрима: рамка стримера (вебка) сверху, основной контент/геймплей снизу.

    Возвращает граф фильтров FFmpeg, заканчивающийся меткой `[base]`.
    """
    ratio = max(0.28, min(0.55, float(split_ratio or 0.38)))
    top_h = int(round(h * ratio))
    top_h -= top_h % 2
    bot_h = h - top_h
    bot_h -= bot_h % 2
    top_h = h - bot_h

    cw = max(32, min(int(cam["w"]), max(64, source_w)))
    ch = max(32, min(int(cam["h"]), max(64, source_h)))
    cx = max(0, min(int(cam["x"]), max(0, source_w - cw)))
    cy = max(0, min(int(cam["y"]), max(0, source_h - ch)))

    top_chain = (
        f"[_st_cam]crop={cw}:{ch}:{cx}:{cy},"
        f"scale={w}:{top_h}:force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop={w}:{top_h},unsharp=5:5:0.6:5:5:0.0,fps=30,setsar=1,setpts=PTS-STARTPTS[_st_top]"
    )

    if content_fit == "blur":
        # Показывает весь широкий экран/браузер целиком поверх тёмного размытого фона
        bot_chain = (
            f"[_st_main]split=2[_stb_bg][_stb_fg];"
            f"[_stb_bg]scale={w}:{bot_h}:force_original_aspect_ratio=increase,crop={w}:{bot_h},"
            f"boxblur=20:2,eq=brightness=-0.16,setsar=1[_stb_b];"
            f"[_stb_fg]scale={w}:{bot_h}:force_original_aspect_ratio=decrease:flags=lanczos,setsar=1[_stb_f];"
            f"[_stb_b][_stb_f]overlay=(W-w)/2:(H-h)/2,"
            f"drawbox=x=0:y=0:w=iw:h=3:color=#141418@0.95:t=fill,fps=30,setsar=1,setpts=PTS-STARTPTS[_st_bot]"
        )
    else:
        # Заполняем нижнюю панель основным контентом по центру (как в топовых нарезках стримов)
        bot_chain = (
            f"[_st_main]scale={w}:{bot_h}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={w}:{bot_h}:(iw-{w})/2:(ih-{bot_h})/2,"
            f"drawbox=x=0:y=0:w=iw:h=3:color=#141418@0.95:t=fill,fps=30,setsar=1,setpts=PTS-STARTPTS[_st_bot]"
        )

    return f"{src}split=2[_st_cam][_st_main];{top_chain};{bot_chain};[_st_top][_st_bot]vstack=inputs=2[base]"


# --- маска со скруглёнными углами -------------------------------------------

def ensure_mask(size: int, radius: int = 20) -> Optional[Path]:
    """PNG-маска со скруглённым квадратом (кэшируется по размеру и радиусу)."""
    from .config import DATA_DIR

    cache = DATA_DIR / "cache" / "pip"
    cache.mkdir(parents=True, exist_ok=True)
    radius = max(0, min(int(radius), size // 2))
    path = cache / f"mask_{size}_{radius}.png"
    if path.exists() and path.stat().st_size > 0:
        return path
    inner = size / 2.0 - radius
    centre = size / 2.0 - 0.5
    expr = (f"if(lte(hypot(max(0\\,abs(X-{centre:.1f})-{inner:.1f})"
            f"\\,max(0\\,abs(Y-{centre:.1f})-{inner:.1f}))\\,{radius}),255,0)")
    cmd = [utils.ffmpeg(), "-y", "-v", "error", "-f", "lavfi",
           "-i", f"color=c=black:s={size}x{size},format=gray",
           "-vf", f"geq=lum='{expr}'", "-frames:v", "1", str(path)]
    try:
        proc = utils.run(cmd, timeout=30)
        if proc.returncode != 0 or not path.exists():
            print(f"[pip] маска не создалась: {(proc.stderr or '')[-200:]}", file=__import__("sys").stderr)
            return None
    except Exception as exc:  # noqa: BLE001
        print(f"[pip] маска не создалась: {exc}", file=__import__("sys").stderr)
        return None
    return path


def build_filters(cam: Dict[str, Any], size: int, x: int, y: int, mask: Path,
                  main_step: str, src: str = "[0:v]") -> str:
    """Собирает фильтры: основной кадр + окно камеры со скруглением.

    main_step — готовая цепочка основной картинки, оканчивающаяся меткой
    `[_basem]`. Результат заканчивается меткой `[base]`.
    src — метка входного видеопотока: при вырезании пауз это результат
    trim+concat `[vsrc]`, а не исходный `[0:v]`. Координаты окна камеры при этом
    остаются абсолютными — кадр до кропа не масштабируется.
    """
    cw, ch = int(cam["w"]), int(cam["h"])
    cx, cy = int(cam["x"]), int(cam["y"])
    step = main_step.replace(src, "[_main]", 1)
    return (
        f"{src}split=2[_main][_cam];"
        f"{step};"
        f"[_cam]crop={cw}:{ch}:{cx}:{cy},scale={size}:{size}:flags=lanczos,setsar=1,format=rgba[_camr];"
        f"[1:v]format=gray,scale={size}:{size}[_mask];"
        f"[_camr][_mask]alphamerge[_pip];"
        f"[_basem][_pip]overlay={x}:{y}:format=auto:shortest=1[base]"
    )

def moments_overlay_chain(cam: Dict[str, Any], size: int, x: int, y: int, mask: Path,
                          main_step: str, out_duration: float, src: str = "[0:v]") -> str:
    """Вебка СЛЕДУЕТ за лицом по времени: по одному overlay на каждый момент
    (rect из detect_facecam["moments"]), каждый включён только в своём отрезке
    (enable='between(t,...)'). При <2 моментов/ошибке — один статичный оверлей
    (прежний путь)."""
    ms = cam.get("moments") or []
    try:
        if len(ms) < 2 or out_duration <= 0:
            return build_filters(cam, size, x, y, mask, main_step, src)
        ms = list(ms)[:16]
        n = len(ms)
        seg = out_duration / n
        cw, ch = int(cam["w"]), int(cam["h"])
        cx, cy = int(cam["x"]), int(cam["y"])
        webcam_prep = (
            f"{src}split=2[_mx][_wcm];"
            f"[_wcm]crop={cw}:{ch}:{cx}:{cy},setsar=1[_wcmc];"
        )
        out: List[str] = [main_step.rstrip(";"), webcam_prep]
        prev = "[_basem]"
        for i, m in enumerate(ms):
            mx = int(m.get("x") or x or 0)
            my = int(m.get("y") or y or 0)
            s = max(110, min(440, int((m.get("w") or 192))))
            px = int(m.get("w") or 192)
            s = max(110, min(440, px))
            a = round(i * seg, 3)
            b = round(min((i + 1) * seg, out_duration), 3)
            if b <= a + 0.02:
                b = round(min(a + 0.05, out_duration), 3)
            lbl_prev = prev if i > 0 else "[_basem]"
            lbl_out = f"[_w{i}]"
            out.append(f"[_wcmc]scale={s}:{s}:flags=lanczos,setsar=1[_sm{i}];")
            out.append(f"{lbl_prev}[_sm{i}]overlay={mx}:{my}:format=auto:shortest=1:enable='between(t,{a},{b})'{lbl_out};")
            prev = lbl_out
        out.append(f"{prev}copy=1[base]")
        return ";".join(out)
    except Exception:
        return build_filters(cam, size, x, y, mask, main_step, src)


import random
