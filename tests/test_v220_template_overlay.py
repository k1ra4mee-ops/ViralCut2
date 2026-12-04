"""v2.2.0: text_overlays + banner opts в KRLZ1 кодеке шаблонов (build→share→import roundtrip).

Проверяет:
- create/build сохраняет text_overlays и banner_* в config
- encode_share_code (KRLZ1) не теряет эти поля
- decode_share_input/import_template восстанавливают их строго (типы/границы)
- apply_to_project прокидывает text_overlays/banner opts в options проекта (и CLI extra_opts)
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path
from unittest import mock

from viralcut import templates


def _make_overlay(text: str = "Смотри до конца", *, x: float = 0.05, y: float = 0.85,
                  size: int = 48, color: str = "#FFFF00", font: str = "montserrat",
                  align: str = "left", shadow: bool = True, animated: bool = True,
                  loop: bool = False) -> dict:
    return {
        "text": text, "x": x, "y": y, "size": size, "color": color, "font": font,
        "align": align, "shadow": shadow, "animated": animated, "loop": loop,
    }


def test_create_template_preserves_text_overlays_and_banner_opts() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        tmp_path = tmp_dir / "templates.json"
        with mock.patch.object(templates, "TEMPLATES_DIR", tmp_dir), \
             mock.patch.object(templates, "TEMPLATES_PATH", tmp_path):
            cfg = {
                "aspect": "9:16",
                "text_overlays": [_make_overlay("Верх", y=0.10, size=60, color="#FF00FF", animated=True, loop=True)],
                "banner_overlay": "sponsor.png",
                "banner_start": 2.5,
                "banner_hold": 4.0,
                "banner_fade": 0.35,
                "banner_bottom": 210,
            }
            created = templates.create_template("Оверлей-тест", cfg, category="Свои")
            assert created["config"]["text_overlays"], "text_overlays потерялись при create"
            ov = created["config"]["text_overlays"][0]
            assert ov["text"] == "Верх"
            assert ov["y"] == 0.10
            assert ov["size"] == 60
            assert ov["color"] == "#FF00FF"
            assert ov["animated"] is True
            assert ov["loop"] is True
            assert created["config"]["banner_overlay"] == "sponsor.png"
            assert created["config"]["banner_start"] == 2.5
            assert created["config"]["banner_bottom"] == 210


def test_share_code_roundtrip_preserves_overlays_and_banner() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        tmp_path = tmp_dir / "templates.json"
        with mock.patch.object(templates, "TEMPLATES_DIR", tmp_dir), \
             mock.patch.object(templates, "TEMPLATES_PATH", tmp_path):
            cfg = {
                "text_overlays": [
                    _make_overlay("A", x=0.1, y=0.2, size=40, color="#00FF00", align="center", shadow=False),
                    _make_overlay("B", x=0.9, y=0.9, size=24, color="#0000FF", align="right", animated=False, loop=True),
                ],
                "banner_overlay": "brand.png",
                "banner_start": 1.2,
                "banner_hold": 2.5,
                "banner_fade": 0.25,
                "banner_bottom": 96,
            }
            created = templates.create_template("Roundtrip", cfg)
            code = templates.encode_share_code(created["id"])["code"]
            assert code.startswith("KRLZ1:")

            decoded = templates.decode_share_input(code)
            assert decoded["config"]["text_overlays"], "text_overlays не пережили decode"
            ov0 = decoded["config"]["text_overlays"][0]
            assert ov0["text"] == "A"
            assert ov0["x"] == 0.1
            assert ov0["y"] == 0.2
            assert ov0["size"] == 40
            assert ov0["color"] == "#00FF00"
            assert ov0["align"] == "center"
            assert ov0["shadow"] is False
            assert decoded["config"]["banner_overlay"] == "brand.png"
            assert decoded["config"]["banner_start"] == 1.2
            assert decoded["config"]["banner_bottom"] == 96

            imported = templates.import_template(code)
            assert imported["config"]["text_overlays"], "text_overlays потерялись при import"
            assert imported["config"]["banner_overlay"] == "brand.png"


def test_apply_to_project_merges_overlays_and_banner_into_project_options() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        tmp_path = tmp_dir / "templates.json"
        with mock.patch.object(templates, "TEMPLATES_DIR", tmp_dir), \
             mock.patch.object(templates, "TEMPLATES_PATH", tmp_path):
            cfg = {
                "text_overlays": [_make_overlay("Кликни", y=0.75, size=52)],
                "banner_overlay": "promo.png",
                "banner_bottom": 120,
            }
            created = templates.create_template("Apply", cfg)

            # Имитация проекта в БД: используем реальный db-модуль через monkeypatch get/update
            from viralcut import db

            class FakeProj(dict):
                pass

            fake_project = {"id": "proj_test_overlay", "options": {"aspect": "9:16"}}

            def fake_get_project(pid: str):
                return fake_project if pid == "proj_test_overlay" else None

            captured: dict = {}

            def fake_update_project(pid: str, **kw):
                captured["options"] = kw.get("options")
                return fake_project

            with mock.patch.object(db, "get_project", side_effect=fake_get_project), \
                 mock.patch.object(db, "update_project", side_effect=fake_update_project):
                res = templates.apply_to_project(
                    created["id"], "proj_test_overlay",
                    extra_opts={"text_overlays": [_make_overlay("CLI-оверлей", size=70)], "banner_bottom": 300},
                )
            assert res["ok"] is True
            opts = captured["options"]
            assert isinstance(opts, dict)
            # CLI extra_opts приоритетнее шаблона
            assert any(o.get("text") == "CLI-оверлей" for o in (opts.get("text_overlays") or []))
            assert opts.get("banner_bottom") == 300
            # поле из шаблона тоже доехало
            assert opts.get("banner_overlay") == "promo.png"


def test_cli_text_overlay_flag_parses_into_opts() -> None:
    from viralcut import cli

    ns = cli.build_parser().parse_args([
        "cut", "https://example.com/video", "--text-overlay", "Привет;0.1;0.2;56;#FF0000;inter;center;1;0;1",
    ])
    # _options_from_cut_args требует template/прочие поля; проверим парсер не падает и флаг есть
    assert getattr(ns, "text_overlay") is not None
    assert ns.text_overlay == ["Привет;0.1;0.2;56;#FF0000;inter;center;1;0;1"]


if __name__ == "__main__":
    import unittest
    unittest.main()