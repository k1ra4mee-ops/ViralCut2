"""Сквозные тесты: авто-раскладка стрима (вебка сверху), CLI/CMD, ИИ-агент и система шаблонов."""
from __future__ import annotations

import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import cv2
import numpy as np
from fastapi.testclient import TestClient

from viralcut import assistant_actions, cli, game_layer, main, pip, render, templates, utils
from viralcut.config import ffmpeg


class StreamSplitLayoutTests(unittest.TestCase):
    def test_build_stream_split_filters_cover_and_blur(self) -> None:
        cam = {"x": 20, "y": 20, "w": 420, "h": 260}
        fg_cover = pip.build_stream_split_filters(
            cam, 1080, 1920, split_ratio=0.38, content_fit="cover", source_w=1920, source_h=1080
        )
        self.assertIn("crop=420:260:20:20", fg_cover)
        self.assertIn("vstack=inputs=2[base]", fg_cover)
        self.assertIn("drawbox=", fg_cover)

        fg_blur = pip.build_stream_split_filters(
            cam, 1080, 1920, split_ratio=0.40, content_fit="blur", source_w=1920, source_h=1080
        )
        self.assertIn("boxblur=", fg_blur)
        self.assertIn("vstack=inputs=2[base]", fg_blur)

    def test_real_render_stream_split_places_webcam_on_top_and_content_on_bottom(self) -> None:
        """Реальный FFmpeg-рендер: красная рамка вебки в левом верхнем углу → оказывается СВЕРХУ,
        синий основной контент → оказывается СНИЗУ."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / "stream_src.mp4"
            out = root / "stream_out.mp4"

            # Создаём 1280×720 синтетический стрим: синий экран + ярко-красная зона вебки (top-left)
            frame = np.full((720, 1280, 3), (220, 60, 20), dtype=np.uint8)  # BGR синий
            frame[10:250, 10:390] = (20, 30, 235)  # BGR красный (вебка)
            cmd = [
                ffmpeg(), "-y", "-v", "error",
                "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1280x720", "-r", "30", "-i", "pipe:0",
                "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                "-t", "1.5", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest", str(src),
            ]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            assert proc.stdin is not None
            raw = frame.tobytes()
            for _ in range(45):
                proc.stdin.write(raw)
            proc.stdin.close()
            if proc.stderr:
                proc.stderr.close()
            proc.wait(timeout=30)
            self.assertTrue(src.is_file())

            render.render_clip(
                src, 0.0, 1.2, out,
                aspect="9:16", mode="crop",
                pip={
                    "enabled": True,
                    "layout": "split_top",
                    "split_ratio": 0.38,
                    "content_fit": "cover",
                    "cam": {"x": 10, "y": 10, "w": 380, "h": 240},
                },
                loudnorm=False,
            )
            self.assertTrue(out.is_file())
            info = utils.probe(out)
            self.assertEqual((info["width"], info["height"]), (1080, 1920))

            cap = cv2.VideoCapture(str(out))
            ok, rendered = cap.read()
            cap.release()
            self.assertTrue(ok and rendered is not None)
            # Верхняя область (~18% высоты) должна быть красной (вебка: R >> B)
            top_bgr = rendered[300, 540]
            self.assertGreater(int(top_bgr[2]), int(top_bgr[0]) + 100)
            # Нижняя область (~75% высоты) должна быть синей (основной контент: B >> R)
            bot_bgr = rendered[1450, 540]
            self.assertGreater(int(bot_bgr[0]), int(bot_bgr[2]) + 100)


class TemplatesShareAndApiTests(unittest.TestCase):
    def test_templates_crud_share_code_roundtrip_and_api(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp_dir = Path(td)
            tmp_path = tmp_dir / "templates.json"
            with (
                mock.patch.object(templates, "TEMPLATES_DIR", tmp_dir),
                mock.patch.object(templates, "TEMPLATES_PATH", tmp_path),
            ):
                builtins = templates.list_templates()
                self.assertGreaterEqual(len(builtins), 8)
                self.assertTrue(any(t["id"] == "tpl_streamer_react" for t in builtins))
                with self.assertRaises(ValueError):
                    templates.delete_template("tpl_streamer_react")

                client = TestClient(main.app)
                headers = {"X-Krlz-Token": main._SESSION_TOKEN}

                # Создание пользовательского шаблона через API
                r_create = client.post(
                    "/api/templates",
                    json={
                        "name": "Мой Twitch Топ",
                        "description": "Вебка 40% сверху + быстрый ритм",
                        "category": "Стримы",
                        "author": "milan",
                        "tags": "twitch, stream",
                        "config": {
                            "aspect": "9:16",
                            "speed": 1.1,
                            "sub_anim": "wordpop",
                            "auto_stream_split": True,
                            "pip": {"enabled": True, "layout": "split_top", "split_ratio": 0.40, "content_fit": "blur"},
                            "intro_asset_id": "local_only_id_should_be_stripped_on_share",
                        },
                    },
                    headers=headers,
                )
                self.assertEqual(r_create.status_code, 200, r_create.text)
                created = r_create.json()
                self.assertTrue(created["share_code"].startswith("KRLZ1:"))

                # Получение share-кода и импорт обратно как нового шаблона (обмен между пользователями)
                r_share = client.get(f"/api/templates/{created['id']}/share")
                self.assertEqual(r_share.status_code, 200)
                code = r_share.json()["code"]
                self.assertTrue(code.startswith("KRLZ1:"))

                r_imp = client.post("/api/templates/import", json={"code": code}, headers=headers)
                self.assertEqual(r_imp.status_code, 200, r_imp.text)
                imported = r_imp.json()
                self.assertEqual(imported["name"], "Мой Twitch Топ")
                self.assertTrue(imported["config"]["auto_stream_split"])
                self.assertEqual(imported["config"]["pip"]["layout"], "split_top")
                self.assertEqual(imported["config"]["pip"]["content_fit"], "blur")
                # Локальный ID интро очищен для безопасного переноса
                self.assertEqual(imported["config"]["intro_asset_id"], "")

                r_del = client.delete(f"/api/templates/{imported['id']}", headers=headers)
                self.assertEqual(r_del.status_code, 200)


class CliAndAutonomousAgentTests(unittest.TestCase):
    def test_cli_commands_return_clean_json(self) -> None:
        for argv in (
            ["status", "--json"],
            ["templates", "list", "--json"],
            ["templates", "share", "tpl_streamer_react", "--json"],
            ["games", "list", "--json"],
            ["settings", "get", "--json"],
        ):
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli.main(argv)
            self.assertEqual(rc, 0, f"CLI failed for {argv}: {buf.getvalue()}")
            parsed = json.loads(buf.getvalue())
            self.assertIsInstance(parsed, dict)

    def test_ai_agent_full_control_actions_validate_and_execute(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp_dir = Path(td)
            tmp_path = tmp_dir / "templates.json"
            with (
                mock.patch.object(templates, "TEMPLATES_DIR", tmp_dir),
                mock.patch.object(templates, "TEMPLATES_PATH", tmp_path),
            ):
                # Валидация новых команд + всех 8 разрешений + стрим-раскладки + шаблонов
                validated = assistant_actions.validate([
                    {"type": "start_cut", "url": "https://twitch.tv/demo", "aspect": "21:9", "speed": 1.15, "auto_stream_split": True, "cam_corner": "top-left"},
                    {"type": "list_templates", "category": "Стримы"},
                    {"type": "create_template", "name": "ИИ Шаблон", "aspect": "3:4", "auto_stream_split": True},
                    {"type": "list_game_clips", "group": "balls"},
                    {"type": "apply_to_all_clips", "project_id": "abc123456789", "aspect": "4:5", "speed": 1.1},
                ])
                self.assertEqual(len(validated), 5)
                self.assertEqual(validated[0]["aspect"], "21:9")
                self.assertTrue(validated[0]["auto_stream_split"])
                self.assertEqual(validated[4]["aspect"], "4:5")

                # Исполнение list_templates и create_template автономным агентом
                res_list = assistant_actions.execute(validated[1], {})
                self.assertTrue(res_list["ok"])
                self.assertGreaterEqual(len(res_list["templates"]), 2)

                res_create = assistant_actions.execute(validated[2], {})
                self.assertTrue(res_create["ok"])
                self.assertTrue(res_create["share_code"].startswith("KRLZ1:"))

                # Локальный разбор русских фраз
                local_tpl = assistant_actions.parse_local("покажи список шаблонов")
                self.assertEqual(local_tpl[0]["type"], "list_templates")
                local_cam = assistant_actions.parse_local("найди вебку стримера сверху")
                self.assertEqual(local_cam[0]["type"], "detect_facecam")


if __name__ == "__main__":
    unittest.main()
