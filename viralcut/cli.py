"""Полный консольный (CLI / CMD) интерфейс ClipForge Studio.

Позволяет выполнять все операции приложения из командной строки (cmd.exe / PowerShell / bash)
без запуска десктопного окна, а также отдавать структурированный вывод `--json` для скриптов
и внешних ИИ-агентов:
  krlzcut serve | status | cut | projects | clips | balls | games | templates | settings | agent
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from . import (
    agent as agent_mod,
    balls_gen,
    bgm,
    cpu_limit,
    db,
    game_layer,
    gpu_pref,
    pipeline,
    pip as pip_mod,
    publish as publish_mod,
    render,
    resources,
    settings as app_settings,
    subtitles,
    templates,
    transcribe,
)
from ._version import __version__
from .config import DATA_DIR, PROJECTS_DIR, ffmpeg


def _emit(data: Any, as_json: bool, text: Optional[str] = None) -> int:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif text is not None:
        print(text)
    else:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


def _cmd_serve(args: argparse.Namespace) -> int:
    import uvicorn

    uvicorn.run(
        "viralcut.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info",
    )
    return 0


def _cmd_status(args: argparse.Namespace) -> int:
    ok_ff = True
    ff_path = ""
    try:
        ff_path = ffmpeg()
    except Exception:
        ok_ff = False
    info = {
        "ok": ok_ff,
        "version": __version__,
        "ffmpeg": ff_path if ok_ff else None,
        "hw_encoder": render.hw_cached(),
        "whisper_model": transcribe.model_cached(),
        "whisper_cuda": transcribe._cuda_available(),
        "projects": db.count_projects(),
        "templates": len(templates.list_templates()),
        "game_clips": {
            g: len(game_layer.list_clips(group=g)) for g in game_layer.GROUPS
        },
        "bgm_tracks": len(bgm.list_tracks()),
        "data_dir": str(DATA_DIR),
    }
    lines = [
        f"ClipForge Studio v{info['version']} · FFmpeg: {'OK' if ok_ff else 'MISSING'}",
        f"Энкодер: {info['hw_encoder'] or 'auto'} · Whisper: {info['whisper_model']} ({'CUDA' if info['whisper_cuda'] else 'CPU'})",
        f"Проектов: {info['projects']} · Шаблонов: {info['templates']} · BGM: {info['bgm_tracks']}",
        f"Слой игры — Шарики: {info['game_clips']['balls']}, Видео: {info['game_clips']['video']}, Мои: {info['game_clips']['custom']}",
    ]
    return _emit(info, args.json, "\n".join(lines))


def _options_from_cut_args(args: argparse.Namespace) -> Dict[str, Any]:
    opts: Dict[str, Any] = {}
    if getattr(args, "template", None):
        tpl_ref = str(args.template).strip()
        tpl = templates.get_template(tpl_ref)
        if not tpl and Path(tpl_ref).is_file():
            tpl = templates.decode_share_input(Path(tpl_ref).read_text(encoding="utf-8"))
        elif not tpl and tpl_ref.startswith(templates.SHARE_PREFIX):
            tpl = templates.decode_share_input(tpl_ref)
        if not tpl:
            raise ValueError(f"Шаблон не найден: {tpl_ref}")
        opts.update(tpl["config"])

    direct_map = {
        "mode": "cut_mode",
        "count": "count",
        "min_dur": "min_dur",
        "max_dur": "max_dur",
        "target_dur": "target_dur",
        "aspect": "aspect",
        "framing": "mode",
        "language": "language",
        "sub_font": "sub_font",
        "sub_size": "sub_size",
        "sub_pos": "sub_position",
        "sub_anim": "sub_anim",
        "sub_style": "sub_style",
        "accent": "accent",
        "speed": "speed",
        "ai_preset": "ai_preset",
        "ai_prompt": "ai_prompt",
    }
    for cli_k, opt_k in direct_map.items():
        val = getattr(args, cli_k, None)
        if val is not None:
            opts[opt_k] = val

    if getattr(args, "no_subtitles", False):
        opts["subtitles"] = False
    elif getattr(args, "subtitles", False):
        opts["subtitles"] = True
    if getattr(args, "no_loudnorm", False):
        opts["loudnorm"] = False
    if getattr(args, "cut_pauses", False):
        opts["cut_pauses"] = True
    if getattr(args, "pause_tolerance", None) is not None:
        opts["pause_tolerance"] = float(args.pause_tolerance)
    if getattr(args, "audio_highlights", False):
        opts["audio_highlights"] = True
    if getattr(args, "no_audio_highlights", False):
        opts["audio_highlights"] = False
    if getattr(args, "audio_highlight_db", None) is not None:
        opts["audio_highlight_db"] = float(args.audio_highlight_db)
    if getattr(args, "punch_zoom", False):
        opts["punch_in_zoom"] = True
    if getattr(args, "ai_mode", False):
        opts["ai_mode"] = True

    if getattr(args, "stream_split", False) or getattr(args, "cam_corner", None):
        opts["auto_stream_split"] = True
        pip_cfg: Dict[str, Any] = {
            "enabled": True,
            "layout": "split_top",
            "split_ratio": float(getattr(args, "split_ratio", None) or 0.38),
            "content_fit": str(getattr(args, "content_fit", None) or "cover"),
        }
        if getattr(args, "cam_corner", None):
            pip_cfg["cam_corner"] = args.cam_corner
        opts["pip"] = pip_cfg

    if getattr(args, "game_clip", None):
        opts["game_layer"] = {
            "enabled": True,
            "clip_id": args.game_clip,
            "split": getattr(args, "game_split", None) or "60/40",
            "audio": bool(getattr(args, "game_audio", False)),
        }
    elif getattr(args, "game_pool", None):
        opts["game_pool"] = {
            "enabled": True,
            "group": args.game_pool,
            "tag": "all",
            "split": getattr(args, "game_split", None) or "60/40",
            "audio": bool(getattr(args, "game_audio", False)),
        }
    elif getattr(args, "random_game_per_clip", False):
        opts["randomize_game_layer"] = True

    if getattr(args, "auto_gen_per_clip", False):
        opts["auto_generate_per_clip"] = True
    if getattr(args, "generator_mode", None):
        opts["generator_mode"] = args.generator_mode

    if getattr(args, "bgm", None):
        opts["bgm"] = {
            "enabled": True,
            "track_id": args.bgm,
            "volume_db": float(getattr(args, "bgm_vol", None) or -14.0),
            "ducking": True,
            "duck_db": -22.0,
        }

    if getattr(args, "banner_overlay", None):
        opts["banner_overlay"] = str(args.banner_overlay).strip()

    # text_overlays: минимальный CLI — повторяемый --text-overlay "text;x;y;size;color;font;align;shadow;animated;loop"
    raw_overlays = getattr(args, "text_overlay", None) or []
    if isinstance(raw_overlays, str):
        raw_overlays = [raw_overlays]
    parsed_overlays: List[Dict[str, Any]] = []
    for entry in raw_overlays:
        if not isinstance(entry, str) or not entry.strip():
            continue
        parts = [p.strip() for p in entry.split(";")]
        if len(parts) < 2:
            continue
        try:
            ov: Dict[str, Any] = {
                "text": parts[0],
                "x": float(parts[1]) if len(parts) > 1 else 0.05,
                "y": float(parts[2]) if len(parts) > 2 else 0.85,
                "size": int(parts[3]) if len(parts) > 3 else 48,
                "color": parts[4] if len(parts) > 4 else "#FFFFFF",
                "font": parts[5] if len(parts) > 5 else "montserrat",
                "align": parts[6] if len(parts) > 6 else "left",
                "shadow": parts[7].lower() in ("1", "true", "yes") if len(parts) > 7 else True,
                "animated": parts[8].lower() in ("1", "true", "yes") if len(parts) > 8 else False,
                "loop": parts[9].lower() in ("1", "true", "yes") if len(parts) > 9 else False,
            }
        except (TypeError, ValueError):
            continue
        parsed_overlays.append(ov)
    if parsed_overlays:
        opts["text_overlays"] = parsed_overlays

    return pipeline.normalize_options(opts)


def _export_project_clips(pid: str, dest_dir: Path) -> List[str]:
    dest_dir.mkdir(parents=True, exist_ok=True)
    exported: List[str] = []
    for clip in db.list_clips(pid):
        rel = clip.get("file")
        if not rel:
            continue
        src = PROJECTS_DIR / pid / rel
        if src.is_file():
            target = dest_dir / f"{pid}_clip_{clip['idx'] + 1:02d}.mp4"
            shutil.copy2(src, target)
            exported.append(str(target))
    return exported


def _cmd_cut(args: argparse.Namespace) -> int:
    opts = _options_from_cut_args(args)
    source = str(args.source).strip()
    is_url = source.startswith(("http://", "https://"))
    if is_url:
        project = db.create_project(source, opts, title=source[:120])
        pid = project["id"]
        pipeline.run_project(pid)
    else:
        src_path = Path(source).expanduser().resolve()
        if not src_path.is_file():
            raise ValueError(f"Файл не найден: {src_path}")
        project = pipeline.create_local_project(str(src_path), opts)
        pid = project["id"]
        pipeline.process_project(pid)

    final_proj = db.get_project(pid) or project
    clips = db.list_clips(pid)
    exported: List[str] = []
    if args.out_dir:
        exported = _export_project_clips(pid, Path(args.out_dir).expanduser().resolve())

    result = {
        "ok": final_proj.get("status") == "done",
        "project_id": pid,
        "status": final_proj.get("status"),
        "title": final_proj.get("title"),
        "error": final_proj.get("error"),
        "clips_count": len(clips),
        "clips": [
            {
                "id": c["id"],
                "idx": c["idx"] + 1,
                "start": c["start"],
                "end": c["end"],
                "status": c["status"],
                "title": c.get("title"),
                "file": str(PROJECTS_DIR / pid / c["file"]) if c.get("file") else None,
            }
            for c in clips
        ],
        "exported": exported,
    }
    text_lines = [
        f"Проект {pid}: {result['status']} · клипов: {len(clips)}",
        *[f"  #{c['idx']} {c['start']:.1f}–{c['end']:.1f}с [{c['status']}] {c['file'] or ''}" for c in result["clips"]],
    ]
    if exported:
        text_lines.append(f"Экспортировано в {args.out_dir}: {len(exported)} файл(ов)")
    return _emit(result, args.json, "\n".join(text_lines))


def _cmd_projects(args: argparse.Namespace) -> int:
    act = args.action
    if act == "list":
        items = db.list_projects(limit=args.limit)
        lines = [f"{p['id']} | {p.get('status'):10s} | {(p.get('title') or p.get('url') or '')[:60]}" for p in items]
        return _emit({"projects": items}, args.json, "\n".join(lines) or "Проектов нет.")
    if act == "show":
        proj = db.get_project(args.project_id)
        if not proj:
            raise ValueError("Проект не найден")
        clips = db.list_clips(proj["id"])
        lines = [
            f"{proj['id']} · {proj.get('status')} · {proj.get('title')}",
            f"Клипов: {len(clips)}",
            *[f"  #{c['idx'] + 1} ({c['id']}) {c['start']}–{c['end']}с [{c['status']}] {c.get('title') or ''}" for c in clips],
        ]
        return _emit({"project": proj, "clips": clips}, args.json, "\n".join(lines))
    if act == "delete":
        pipeline.delete_project_files(args.project_id)
        db.delete_project(args.project_id)
        return _emit({"ok": True, "deleted": args.project_id}, args.json, f"Удалён проект {args.project_id}")
    if act == "detect-cam":
        res = pipeline.detect_project_pip(args.project_id)
        if res.get("found") and (args.split_ratio or args.content_fit):
            proj = db.get_project(args.project_id)
            if proj:
                opts = dict(proj.get("options") or {})
                p_cfg = dict(opts.get("pip") or {})
                p_cfg["layout"] = "split_top"
                if args.split_ratio:
                    p_cfg["split_ratio"] = round(max(0.28, min(0.55, float(args.split_ratio))), 2)
                if args.content_fit:
                    p_cfg["content_fit"] = args.content_fit
                opts["pip"] = p_cfg
                opts["auto_stream_split"] = True
                db.update_project(args.project_id, options=opts)
                res["pip"] = p_cfg
        msg = f"Камера найдена ({res['cam']['corner']}, {res['cam']['w']}×{res['cam']['h']})" if res.get("found") else "Стационарная вебка стримера не найдена"
        return _emit(res, args.json, msg)
    if act == "export":
        exported = _export_project_clips(args.project_id, Path(args.dir).expanduser().resolve())
        return _emit({"ok": True, "exported": exported}, args.json, f"Скопировано файлов: {len(exported)}")
    raise ValueError(f"Неизвестное действие: {act}")


def _cmd_clips(args: argparse.Namespace) -> int:
    act = args.action
    if act == "list":
        clips = db.list_clips(args.project_id)
        lines = [f"#{c['idx'] + 1} {c['id']} | {c['start']:.1f}–{c['end']:.1f}с | {c['status']} | {c.get('title') or ''}" for c in clips]
        return _emit({"clips": clips}, args.json, "\n".join(lines) or "Клипов нет.")
    if act == "edit":
        clip = db.get_clip(args.clip_id)
        if not clip:
            raise ValueError("Клип не найден")
        patch: Dict[str, Any] = {}
        if args.aspect:
            if args.aspect not in render.ASPECTS:
                raise ValueError(f"Неизвестный формат: {args.aspect}. Доступны: {', '.join(render.ASPECTS)}")
            patch["aspect"] = args.aspect
        if args.framing:
            patch["mode"] = args.framing
        if args.speed is not None:
            patch["speed"] = round(max(0.8, min(1.5, float(args.speed))), 2)
        if args.accent:
            patch["accent"] = args.accent
        if args.sub_anim:
            patch["sub_anim"] = args.sub_anim
        if args.sub_style:
            patch["sub_style"] = args.sub_style
        if args.stream_split is not None:
            if args.stream_split:
                patch["pip"] = pip_mod.normalize_pip_config({
                    "enabled": True,
                    "layout": "split_top",
                    "split_ratio": args.split_ratio or 0.38,
                    "content_fit": args.content_fit or "cover",
                    "cam_corner": args.cam_corner,
                })
            else:
                patch["pip"] = False
        if args.game_clip:
            patch["game_layer"] = game_layer.normalize_config({
                "enabled": True,
                "clip_id": args.game_clip,
                "split": args.game_split or "60/40",
            })
        if args.template:
            tpl = templates.get_template(args.template)
            if not tpl:
                raise ValueError(f"Шаблон не найден: {args.template}")
            patch = {**tpl["config"], **patch}
        if not patch:
            raise ValueError("Не указаны параметры для изменения клипа")
        pipeline.rerender_clip(args.clip_id, patch)
        updated = db.get_clip(args.clip_id)
        return _emit({"ok": True, "clip": updated}, args.json, f"Клип {args.clip_id} перерендерен.")
    if act == "delete":
        pipeline.delete_clip(args.clip_id)
        return _emit({"ok": True, "deleted": args.clip_id}, args.json, f"Клип {args.clip_id} удалён.")
    raise ValueError(f"Неизвестное действие: {act}")


def _cmd_balls(args: argparse.Namespace) -> int:
    cfg = {
        "name": args.name or None,
        "mode": args.mode,
        "palette": args.palette,
        "duration": args.duration,
        "ring_count": args.rings,
        "ball_count": args.balls,
        "ball_size": args.ball_size,
        "speed": args.speed,
        "gravity": args.gravity,
        "gap_deg": args.gap,
        "sound": not args.no_sound,
        "sound_reactive": not args.no_sound_reactive,
        "seed": args.seed,
    }
    if args.out:
        out_path = Path(args.out).expanduser().resolve()
        res = balls_gen.generate_video(cfg, out_path)
        res["file"] = str(out_path)
        return _emit(res, args.json, f"Сгенерировано: {out_path} ({res['duration']} с, режим {res['config']['mode']})")
    item = game_layer.generate_ball_clip(cfg)
    item["file"] = str(game_layer.resolve_path(item["id"]))
    return _emit(item, args.json, f"Добавлено в группу «1. Шарики»: {item['id']} — {item['name']} ({item['duration']} с)")


def _cmd_games(args: argparse.Namespace) -> int:
    act = args.action
    if act == "list":
        clips = game_layer.list_clips(group=args.group)
        lines = [f"[{c['group']:6s}] {c['id']} | {c['name']} ({c['duration']} с)" for c in clips]
        return _emit({"clips": clips}, args.json, "\n".join(lines) or "Роликов нет.")
    if act == "add":
        src = Path(args.file).expanduser().resolve()
        if not src.is_file():
            raise ValueError(f"Файл не найден: {src}")
        game_layer.GAME_DIR.mkdir(parents=True, exist_ok=True)
        staged = game_layer.GAME_DIR / f".cli_import_{os.urandom(4).hex()}{src.suffix.lower()}"
        shutil.copy2(src, staged)
        try:
            item = game_layer.add_clip(src.name, staged, tags=args.tags, group=args.group)
        except Exception:
            staged.unlink(missing_ok=True)
            raise
        return _emit(item, args.json, f"Добавлен ролик [{item['group']}]: {item['id']} — {item['name']}")
    if act == "delete":
        ok = game_layer.delete_clip(args.clip_id)
        if not ok:
            raise ValueError("Ролик не найден")
        return _emit({"ok": True, "deleted": args.clip_id}, args.json, f"Удалён ролик {args.clip_id}")
    raise ValueError(f"Неизвестное действие: {act}")


def _cmd_templates(args: argparse.Namespace) -> int:
    act = args.action
    if act == "list":
        items = templates.list_templates(category=args.category, query=args.query)
        lines = [
            f"{t['id']:24s} | [{t['category']}] {t['name']} ({'встроенный' if t['builtin'] else t['author']})"
            for t in items
        ]
        return _emit({"templates": items}, args.json, "\n".join(lines) or "Шаблонов нет.")
    if act == "show":
        tpl = templates.get_template(args.template_id)
        if not tpl:
            raise ValueError("Шаблон не найден")
        return _emit(tpl, args.json)
    if act == "create":
        cfg: Dict[str, Any] = {}
        if args.from_project:
            proj = db.get_project(args.from_project)
            if not proj:
                raise ValueError("Проект не найден")
            cfg = dict(proj.get("options") or {})
        if args.config_json:
            cfg.update(json.loads(args.config_json))
        if args.aspect:
            cfg["aspect"] = args.aspect
        if args.stream_split:
            cfg["auto_stream_split"] = True
            cfg["pip"] = {"enabled": True, "layout": "split_top", "split_ratio": 0.38, "content_fit": "cover"}
        # text_overlays: переносим из CLI в config шаблона
        raw_overlays = getattr(args, "text_overlay", None) or []
        if isinstance(raw_overlays, str):
            raw_overlays = [raw_overlays]
        parsed_overlays: List[Dict[str, Any]] = []
        for entry in raw_overlays:
            if not isinstance(entry, str) or not entry.strip():
                continue
            parts = [p.strip() for p in entry.split(";")]
            if len(parts) < 2:
                continue
            try:
                ov: Dict[str, Any] = {
                    "text": parts[0],
                    "x": float(parts[1]) if len(parts) > 1 else 0.05,
                    "y": float(parts[2]) if len(parts) > 2 else 0.85,
                    "size": int(parts[3]) if len(parts) > 3 else 48,
                    "color": parts[4] if len(parts) > 4 else "#FFFFFF",
                    "font": parts[5] if len(parts) > 5 else "montserrat",
                    "align": parts[6] if len(parts) > 6 else "left",
                    "shadow": parts[7].lower() in ("1", "true", "yes") if len(parts) > 7 else True,
                    "animated": parts[8].lower() in ("1", "true", "yes") if len(parts) > 8 else False,
                    "loop": parts[9].lower() in ("1", "true", "yes") if len(parts) > 9 else False,
                }
            except (TypeError, ValueError):
                continue
            parsed_overlays.append(ov)
        if parsed_overlays:
            cfg["text_overlays"] = parsed_overlays
        # banner opts: переносим из CLI в config шаблона
        if getattr(args, "banner_overlay", None):
            cfg["banner_overlay"] = str(args.banner_overlay).strip()
        for bkey in ("banner_start", "banner_hold", "banner_fade", "banner_bottom"):
            val = getattr(args, bkey, None)
            if val is not None:
                try:
                    if bkey == "banner_bottom":
                        cfg[bkey] = max(0, int(float(val)))
                    else:
                        cfg[bkey] = round(max(0.0, float(val)), 3)
                except (TypeError, ValueError):
                    pass
        created = templates.create_template(
            args.name,
            cfg,
            description=args.description or "",
            category=args.category or "Свои",
            author=args.author or "Пользователь",
            tags=args.tags,
        )
        share = templates.encode_share_code(created["id"])
        created["share_code"] = share["code"]
        return _emit(created, args.json, f"Создан шаблон {created['id']} ({created['name']})\nКод для обмена:\n{share['code']}")
    if act == "share":
        res = templates.encode_share_code(args.template_id)
        return _emit(res, args.json, res["code"])
    if act == "export":
        payload = templates.export_payload(args.template_id)
        out = Path(args.out).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return _emit({"ok": True, "file": str(out), "template": payload}, args.json, f"Экспортировано в {out}")
    if act == "import":
        raw_src = str(args.source).strip()
        if Path(raw_src).is_file():
            raw_src = Path(raw_src).read_text(encoding="utf-8")
        imported = templates.import_template(raw_src)
        return _emit(imported, args.json, f"Импортирован шаблон {imported['id']} — {imported['name']}")
    if act == "apply":
        # Собираем text_overlays/banner opts из CLI и прокидываем в clip opts через apply_to_project
        extra_apply: Dict[str, Any] = {}
        raw_overlays = getattr(args, "text_overlay", None) or []
        if isinstance(raw_overlays, str):
            raw_overlays = [raw_overlays]
        parsed_overlays: List[Dict[str, Any]] = []
        for entry in raw_overlays:
            if not isinstance(entry, str) or not entry.strip():
                continue
            parts = [p.strip() for p in entry.split(";")]
            if len(parts) < 2:
                continue
            try:
                ov: Dict[str, Any] = {
                    "text": parts[0],
                    "x": float(parts[1]) if len(parts) > 1 else 0.05,
                    "y": float(parts[2]) if len(parts) > 2 else 0.85,
                    "size": int(parts[3]) if len(parts) > 3 else 48,
                    "color": parts[4] if len(parts) > 4 else "#FFFFFF",
                    "font": parts[5] if len(parts) > 5 else "montserrat",
                    "align": parts[6] if len(parts) > 6 else "left",
                    "shadow": parts[7].lower() in ("1", "true", "yes") if len(parts) > 7 else True,
                    "animated": parts[8].lower() in ("1", "true", "yes") if len(parts) > 8 else False,
                    "loop": parts[9].lower() in ("1", "true", "yes") if len(parts) > 9 else False,
                }
            except (TypeError, ValueError):
                continue
            parsed_overlays.append(ov)
        if parsed_overlays:
            extra_apply["text_overlays"] = parsed_overlays
        if getattr(args, "banner_overlay", None):
            extra_apply["banner_overlay"] = str(args.banner_overlay).strip()
        for bkey in ("banner_start", "banner_hold", "banner_fade", "banner_bottom"):
            val = getattr(args, bkey, None)
            if val is not None:
                try:
                    if bkey == "banner_bottom":
                        extra_apply[bkey] = max(0, int(float(val)))
                    else:
                        extra_apply[bkey] = round(max(0.0, float(val)), 3)
                except (TypeError, ValueError):
                    pass
        res = templates.apply_to_project(args.template_id, args.project, rerender=bool(args.rerender), extra_opts=extra_apply)
        return _emit(res, args.json, f"Шаблон «{res['template']['name']}» применён к проекту {args.project} (в очереди рендера: {res['queued']})")
    if act == "delete":
        ok = templates.delete_template(args.template_id)
        if not ok:
            raise ValueError("Шаблон не найден")
        return _emit({"ok": True, "deleted": args.template_id}, args.json, f"Удалён шаблон {args.template_id}")
    raise ValueError(f"Неизвестное действие: {act}")


def _cmd_settings(args: argparse.Namespace) -> int:
    if args.action == "get":
        data = app_settings.public(app_settings.get())
        return _emit(data, args.json)
    patch: Dict[str, Any] = {}
    for key in ("encoder", "power", "cpu_limit", "gpu_preference", "ai_provider", "ai_base", "ai_model", "whisper_model", "render_quality", "perf_mode",
                "yt_client_id", "yt_client_secret", "yt_refresh_token",
                "tt_client_key", "tt_client_secret", "tt_access_token"):
        val = getattr(args, key, None)
        if val is not None:
            patch[key] = val
    if not patch:
        raise ValueError("Укажите хотя бы один параметр настроек")
    app_settings.update(patch)
    resources.invalidate()
    cpu_limit.apply()
    gpu_pref.apply()
    if "encoder" in patch or "gpu_preference" in patch:
        render.reset_hw_encoder()
    return _emit({"ok": True, "applied": patch, "settings": app_settings.public(app_settings.get())}, args.json, "Настройки обновлены: " + ", ".join(f"{k}={v}" for k, v in patch.items()))


def _cmd_agent(args: argparse.Namespace) -> int:
    from . import assistant

    ctx = assistant.collect_context(args.project)
    res = agent_mod.run(args.task, ctx)
    return _emit(res, args.json, str(res.get("answer") or "Готово."))


def _cmd_publish(args: argparse.Namespace) -> int:
    act = args.action
    if act == "youtube":
        if args.auth_url:
            url = publish_mod.yt_oauth_authorize_url()
            return _emit({"ok": True, "url": url}, args.json, url)
        if not args.file:
            raise ValueError("Укажите --file для загрузки")
        res = publish_mod.yt_upload(
            args.file,
            title=args.title or "",
            description=args.description or "",
            privacy=args.privacy or "public",
            tags=[t.strip() for t in (args.tags or "").split(",") if t.strip()],
        )
        if res["ok"]:
            return _emit(res, args.json, f"Загружено: {res['url']}")
        return _emit(res, args.json, f"Ошибка: {res['error']}")
    if act == "tiktok":
        if args.open_auth:
            res = publish_mod.tt_open_browser_auth()
            return _emit(res, args.json, res.get("url") or res.get("error") or "Готово.")
        if not args.file:
            raise ValueError("Укажите --file для TikTok curl-flow")
        res = publish_mod.tt_curl_flow(args.file, caption=args.caption or "")
        if res["ok"]:
            lines = [f"Шаг {s['step']}: {s['action']} — {s.get('note','')}" for s in res["steps"]]
            return _emit(res, args.json, "\n".join(lines))
        return _emit(res, args.json, f"Ошибка: {res['error']}")
    if act == "settings":
        data = publish_mod.get_publish_settings()
        return _emit(data, args.json, json.dumps(data, ensure_ascii=False))
    raise ValueError(f"Неизвестное действие: {act}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="krlzcut",
        description="ClipForge Studio CLI — полный консольный и ИИ-контроль локальной видеостудии.",
    )
    parser.add_argument("--json", action="store_true", help="Выводить результат в JSON")
    sub = parser.add_subparsers(dest="command")

    # serve
    p_serve = sub.add_parser("serve", help="Запустить локальный веб-сервер (по умолчанию)")
    p_serve.add_argument("--host", default=os.environ.get("VIRALCUT_HOST", "127.0.0.1"))
    p_serve.add_argument("--port", type=int, default=int(os.environ.get("VIRALCUT_PORT", "8765")))
    p_serve.add_argument("--reload", action="store_true")
    p_serve.set_defaults(func=_cmd_serve)

    # status
    p_st = sub.add_parser("status", help="Показать статус системы, FFmpeg, GPU и библиотек")
    p_st.set_defaults(func=_cmd_status)

    # cut
    p_cut = sub.add_parser("cut", help="Создать клипы из ссылки (YouTube/Twitch) или локального файла")
    p_cut.add_argument("source", help="URL видео/стрима или путь к локальному файлу")
    p_cut.add_argument("--mode", choices=("ai", "even", "stream"), default=None)
    p_cut.add_argument("--count", type=int, default=None)
    p_cut.add_argument("--min-dur", type=int, default=None)
    p_cut.add_argument("--max-dur", type=int, default=None)
    p_cut.add_argument("--target-dur", type=int, default=None)
    p_cut.add_argument("--aspect", choices=tuple(render.ASPECTS.keys()), default=None, help="Любое из 8 разрешений")
    p_cut.add_argument("--framing", choices=("auto", "crop", "blur"), default=None)
    p_cut.add_argument("--language", choices=("auto", "ru", "en"), default=None)
    p_cut.add_argument("--subtitles", action="store_true")
    p_cut.add_argument("--no-subtitles", action="store_true")
    p_cut.add_argument("--sub-font", default=None)
    p_cut.add_argument("--sub-size", type=int, default=None)
    p_cut.add_argument("--sub-pos", choices=("bottom", "middle", "top"), default=None)
    p_cut.add_argument("--sub-anim", choices=subtitles.ANIMATIONS, default=None)
    p_cut.add_argument("--sub-style", choices=subtitles.SUB_STYLES, default=None)
    p_cut.add_argument("--accent", default=None)
    p_cut.add_argument("--speed", type=float, default=None)
    p_cut.add_argument("--no-loudnorm", action="store_true")
    p_cut.add_argument("--cut-pauses", action="store_true")
    p_cut.add_argument("--pause-tolerance", type=float, default=None, help="Склейка истории через паузы до N секунд (0.3–3.0)")
    p_cut.add_argument("--audio-highlights", action="store_true", help="Добавлять моменты по громким звуковым пикам")
    p_cut.add_argument("--no-audio-highlights", action="store_true", help="Не добавлять аудио-хайлайты")
    p_cut.add_argument("--audio-highlight-db", type=float, default=None, help="Порог звукового пика в дБ выше медианы (3–20)")
    p_cut.add_argument("--punch-zoom", action="store_true")
    p_cut.add_argument("--stream-split", action="store_true", help="Авто-вебка стримера сверху + контент снизу")
    p_cut.add_argument("--cam-corner", choices=pip_mod.CORNERS, default=None)
    p_cut.add_argument("--split-ratio", type=float, default=None)
    p_cut.add_argument("--content-fit", choices=pip_mod.CONTENT_FITS, default=None)
    p_cut.add_argument("--game-clip", default=None)
    p_cut.add_argument("--game-pool", choices=("all", "balls", "video", "custom"), default=None)
    p_cut.add_argument("--random-game-per-clip", action="store_true", help="Случайный фон из всех групп (Шарики/Видео/Мои) для каждого клипа")
    p_cut.add_argument("--auto-gen-per-clip", action="store_true", help="Авто-генерация zaipalki-клипа на каждый клип")
    p_cut.add_argument("--generator-mode", choices=balls_gen.MODES, default=None, help="Режим генератора zaipalki (rings/spiral/grow/honeycomb/bubbles)")
    p_cut.add_argument("--game-split", choices=game_layer.SPLIT_PRESETS, default=None)
    p_cut.add_argument("--game-audio", action="store_true")
    p_cut.add_argument("--bgm", default=None)
    p_cut.add_argument("--bgm-vol", type=float, default=None)
    p_cut.add_argument("--template", default=None, help="ID шаблона, путь к JSON или код KRLZ1:...")
    p_cut.add_argument("--ai-mode", action="store_true")
    p_cut.add_argument("--ai-preset", default=None)
    p_cut.add_argument("--ai-prompt", default=None)
    p_cut.add_argument("--out-dir", default=None, help="Папка для копирования готовых MP4")
    p_cut.add_argument("--banner-overlay", default=None, help="Путь к RGBA PNG баннера (спонсор/реклама) в нижней безопасной зоне")
    p_cut.add_argument("--text-overlay", action="append", default=None, help="Текст-оверлей: 'текст;x;y;size;color;font;align;shadow;animated;loop' (повторяемый)")
    p_cut.set_defaults(func=_cmd_cut)

    # projects
    p_proj = sub.add_parser("projects", help="Управление проектами")
    sp_proj = p_proj.add_subparsers(dest="action", required=True)
    p_pl = sp_proj.add_parser("list")
    p_pl.add_argument("--limit", type=int, default=20)
    p_ps = sp_proj.add_parser("show")
    p_ps.add_argument("project_id")
    p_pd = sp_proj.add_parser("delete")
    p_pd.add_argument("project_id")
    p_pc = sp_proj.add_parser("detect-cam", help="Найти рамку стримера на видео проекта")
    p_pc.add_argument("project_id")
    p_pc.add_argument("--split-ratio", type=float, default=None)
    p_pc.add_argument("--content-fit", choices=pip_mod.CONTENT_FITS, default=None)
    p_pe = sp_proj.add_parser("export")
    p_pe.add_argument("project_id")
    p_pe.add_argument("--dir", required=True)
    p_proj.set_defaults(func=_cmd_projects)

    # clips
    p_cl = sub.add_parser("clips", help="Управление и перерендер клипов")
    sp_cl = p_cl.add_subparsers(dest="action", required=True)
    p_cll = sp_cl.add_parser("list")
    p_cll.add_argument("project_id")
    p_cle = sp_cl.add_parser("edit")
    p_cle.add_argument("clip_id")
    p_cle.add_argument("--aspect", choices=tuple(render.ASPECTS.keys()), default=None)
    p_cle.add_argument("--framing", choices=("auto", "crop", "blur"), default=None)
    p_cle.add_argument("--speed", type=float, default=None)
    p_cle.add_argument("--accent", default=None)
    p_cle.add_argument("--sub-anim", choices=subtitles.ANIMATIONS, default=None)
    p_cle.add_argument("--sub-style", choices=subtitles.SUB_STYLES, default=None)
    p_cle.add_argument("--stream-split", action=argparse.BooleanOptionalAction, default=None)
    p_cle.add_argument("--cam-corner", choices=pip_mod.CORNERS, default=None)
    p_cle.add_argument("--split-ratio", type=float, default=None)
    p_cle.add_argument("--content-fit", choices=pip_mod.CONTENT_FITS, default=None)
    p_cle.add_argument("--game-clip", default=None)
    p_cle.add_argument("--game-split", choices=game_layer.SPLIT_PRESETS, default=None)
    p_cle.add_argument("--template", default=None)
    p_cld = sp_cl.add_parser("delete")
    p_cld.add_argument("clip_id")
    p_cl.set_defaults(func=_cmd_clips)

    # balls
    p_b = sub.add_parser("balls", help="Генератор видео «Шарики»")
    sp_b = p_b.add_subparsers(dest="action", required=True)
    p_bg = sp_b.add_parser("generate")
    p_bg.add_argument("--mode", choices=balls_gen.MODES, default="rings")
    p_bg.add_argument("--palette", choices=tuple(balls_gen.PALETTES.keys()), default="neon_cyber")
    p_bg.add_argument("--duration", type=int, default=25)
    p_bg.add_argument("--rings", type=int, default=12)
    p_bg.add_argument("--balls", type=int, default=1)
    p_bg.add_argument("--ball-size", type=int, default=12)
    p_bg.add_argument("--speed", type=float, default=1.05)
    p_bg.add_argument("--gravity", type=float, default=1.0)
    p_bg.add_argument("--gap", type=int, default=52)
    p_bg.add_argument("--no-sound", action="store_true")
    p_bg.add_argument("--no-sound-reactive", action="store_true")
    p_bg.add_argument("--seed", type=int, default=0)
    p_bg.add_argument("--name", default="")
    p_bg.add_argument("--out", default="", help="Сохранить напрямую в файл (иначе добавить в группу «1. Шарики»)")
    p_b.set_defaults(func=_cmd_balls)

    # games
    p_g = sub.add_parser("games", help="Библиотека Слоя игры (Шарики / Видео / Мои)")
    sp_g = p_g.add_subparsers(dest="action", required=True)
    p_gl = sp_g.add_parser("list")
    p_gl.add_argument("--group", choices=game_layer.GROUPS, default=None)
    p_ga = sp_g.add_parser("add")
    p_ga.add_argument("file")
    p_ga.add_argument("--group", choices=game_layer.GROUPS, default="custom")
    p_ga.add_argument("--tags", default="")
    p_gd = sp_g.add_parser("delete")
    p_gd.add_argument("clip_id")
    p_g.set_defaults(func=_cmd_games)

    # templates
    p_t = sub.add_parser("templates", help="Готовые шаблоны, создание своих, экспорт/импорт и обмен")
    sp_t = p_t.add_subparsers(dest="action", required=True)
    p_tl = sp_t.add_parser("list")
    p_tl.add_argument("--category", default=None)
    p_tl.add_argument("--query", default=None)
    p_ts = sp_t.add_parser("show")
    p_ts.add_argument("template_id")
    p_tc = sp_t.add_parser("create")
    p_tc.add_argument("name")
    p_tc.add_argument("--description", default="")
    p_tc.add_argument("--category", default="Свои")
    p_tc.add_argument("--author", default="Пользователь")
    p_tc.add_argument("--tags", default="")
    p_tc.add_argument("--from-project", default=None)
    p_tc.add_argument("--config-json", default=None)
    p_tc.add_argument("--aspect", choices=tuple(render.ASPECTS.keys()), default=None)
    p_tc.add_argument("--stream-split", action="store_true")
    p_tc.add_argument("--text-overlay", action="append", default=None, help="Текст-оверлей: 'текст;x;y;size;color;font;align;shadow;animated;loop' (повторяемый)")
    p_tsh = sp_t.add_parser("share")
    p_tsh.add_argument("template_id")
    p_te = sp_t.add_parser("export")
    p_te.add_argument("template_id")
    p_te.add_argument("--out", required=True)
    p_ti = sp_t.add_parser("import")
    p_ti.add_argument("source", help="Код KRLZ1:... или путь к JSON-файлу")
    p_ta = sp_t.add_parser("apply")
    p_ta.add_argument("template_id")
    p_ta.add_argument("--project", required=True)
    p_ta.add_argument("--rerender", action="store_true")
    p_ta.add_argument("--text-overlay", action="append", default=None, help="Текст-оверлей: 'текст;x;y;size;color;font;align;shadow;animated;loop' (повторяемый)")
    p_ta.add_argument("--banner-overlay", default=None, help="Путь к RGBA PNG баннера (спонсор/реклама) в нижней безопасной зоне")
    p_td = sp_t.add_parser("delete")
    p_td.add_argument("template_id")
    p_t.set_defaults(func=_cmd_templates)

    # settings
    p_set = sub.add_parser("settings", help="Просмотр и изменение настроек приложения")
    sp_set = p_set.add_subparsers(dest="action", required=True)
    sp_set.add_parser("get")
    p_ss = sp_set.add_parser("set")
    p_ss.add_argument("--encoder", choices=("auto", "gpu", "cpu"), default=None)
    p_ss.add_argument("--power", type=int, default=None)
    p_ss.add_argument("--cpu-limit", dest="cpu_limit", type=int, default=None)
    p_ss.add_argument("--gpu-pref", dest="gpu_preference", choices=("auto", "integrated", "discrete"), default=None)
    p_ss.add_argument("--ai-provider", dest="ai_provider", default=None)
    p_ss.add_argument("--ai-base", dest="ai_base", default=None)
    p_ss.add_argument("--ai-model", dest="ai_model", default=None)
    p_ss.add_argument("--whisper-model", dest="whisper_model", default=None)
    p_ss.add_argument("--render-quality", dest="render_quality", choices=("fast", "balanced", "max"), default=None)
    p_ss.add_argument("--perf-mode", dest="perf_mode", action=argparse.BooleanOptionalAction, default=None, help="Быстрый режим: минимум UI ради экономии RAM/CPU")
    p_ss.add_argument("--yt-client-id", dest="yt_client_id", default=None)
    p_ss.add_argument("--yt-client-secret", dest="yt_client_secret", default=None)
    p_ss.add_argument("--yt-refresh-token", dest="yt_refresh_token", default=None)
    p_ss.add_argument("--tt-client-key", dest="tt_client_key", default=None)
    p_ss.add_argument("--tt-client-secret", dest="tt_client_secret", default=None)
    p_ss.add_argument("--tt-access-token", dest="tt_access_token", default=None)
    p_set.set_defaults(func=_cmd_settings)

    # agent
    p_ag = sub.add_parser("agent", help="Выполнить задание автономным ИИ-агентом из консоли")
    p_ag.add_argument("task", help="Задание на естественном языке")
    p_ag.add_argument("--project", default=None, help="ID активного проекта (опционально)")
    p_ag.set_defaults(func=_cmd_agent)

    # publish
    p_pub = sub.add_parser("publish", help="Публикация клипов на YouTube Shorts / TikTok (stub)")
    sp_pub = p_pub.add_subparsers(dest="action", required=True)
    p_yt = sp_pub.add_parser("youtube", help="Загрузка MP4 на YouTube (OAuth stub)")
    p_yt.add_argument("--file", default=None, help="Путь к MP4")
    p_yt.add_argument("--title", default="", help="Название видео")
    p_yt.add_argument("--description", default="", help="Описание")
    p_yt.add_argument("--privacy", choices=("public", "unlisted", "private"), default="public")
    p_yt.add_argument("--tags", default="", help="Теги через запятую")
    p_yt.add_argument("--auth-url", action="store_true", help="Показать OAuth authorize URL")
    p_yt.set_defaults(func=_cmd_publish)
    p_tt = sp_pub.add_parser("tiktok", help="TikTok curl-flow (документированный)")
    p_tt.add_argument("--file", default=None, help="Путь к MP4")
    p_tt.add_argument("--caption", default="", help="Подпись (caption)")
    p_tt.add_argument("--open-auth", action="store_true", help="Открыть браузер на странице авторизации TikTok")
    p_tt.set_defaults(func=_cmd_publish)
    p_pset = sp_pub.add_parser("settings", help="Показать настройки публикации (без секретов)")
    p_pset.set_defaults(func=_cmd_publish)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args_list = list(sys.argv[1:] if argv is None else argv)
    # Обратная совместимость: `python -m viralcut --port 8765` запускает сервер `serve`
    if not args_list or (args_list[0].startswith("-") and args_list[0] not in ("-h", "--help", "--json")):
        args_list = ["serve"] + args_list
    # Позволяем указывать --json в любом месте команды (до или после подкоманды)
    as_json = False
    cleaned: List[str] = []
    for tok in args_list:
        if tok == "--json":
            as_json = True
        else:
            cleaned.append(tok)
    parser = build_parser()
    parsed = parser.parse_args(cleaned)
    parsed.json = bool(parsed.json or as_json)
    if not hasattr(parsed, "func"):
        parser.print_help()
        return 0
    if parsed.command != "serve":
        db.init_db()
    try:
        return int(parsed.func(parsed) or 0)
    except Exception as exc:  # noqa: BLE001
        if parsed.json:
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        else:
            print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
