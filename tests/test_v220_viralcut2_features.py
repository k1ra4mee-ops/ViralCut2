"""Регрессионные тесты для KrlzCut v2.2.0 (функции из ViralCut2: скорость, loudnorm, 8 форматов, волна, бенчмарк, встроенный BGM)."""
from __future__ import annotations

import array
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from fastapi.testclient import TestClient

from viralcut import bgm, db, live, main, pipeline, profiles, render, subtitles


class TestAspectsSpeedAndLoudnormV220(unittest.TestCase):
    def test_all_8_aspects_supported_across_render_subtitles_and_clip_edit(self) -> None:
        expected = {"9:16", "4:5", "1:1", "16:9", "3:4", "2:3", "4:3", "21:9"}
        self.assertEqual(set(render.ASPECTS.keys()), expected)
        self.assertEqual(set(subtitles.ASPECT_RES.keys()), expected)
        for asp in expected:
            cleaned = main._clean_clip_edit(main.ClipEdit(aspect=asp, speed=1.25, loudnorm=False))
            self.assertEqual(cleaned["aspect"], asp)
            self.assertEqual(cleaned["speed"], 1.25)
            self.assertFalse(cleaned["loudnorm"])

    def test_render_speed_and_loudnorm_toggle_in_filtergraph(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src.mp4"
            bgm_file = root / "bg.m4a"
            out = root / "out.mp4"
            src.write_bytes(b"0" * 64)
            bgm_file.write_bytes(b"0" * 64)

            captured = []

            def _fake_encode(cmd, dur, on_progress=None):
                captured.append((cmd, dur))
                Path(cmd[-1]).write_bytes(b"0" * 20000)
                return 0, [], None

            # 1) speed=1.25 + loudnorm=True + BGM -> setpts, atempo, loudnorm и out_duration = 12 / 1.25 = 9.6с
            with mock.patch.object(render, "probe", return_value={"width": 1920, "height": 1080, "duration": 30.0, "has_video": True, "has_audio": True}), \
                 mock.patch.object(render, "_measure_loudness", return_value=None) as loud_mock, \
                 mock.patch.object(render, "_run_encode", side_effect=_fake_encode), \
                 mock.patch.object(render, "hw_encoder", return_value=None), \
                 mock.patch.object(bgm, "resolve_path", return_value=bgm_file):
                res = render.render_clip(
                    src, 0.0, 12.0, out, aspect="3:4", mode="crop",
                    speed=1.25, loudnorm=True,
                    bgm={"enabled": True, "track_id": "builtin_ambient_pad", "volume_db": -14.0, "ducking": True, "duck_db": -22.0},
                )
            loud_mock.assert_called_once()
            cmd1, dur1 = captured[0]
            fc1 = cmd1[cmd1.index("-filter_complex") + 1]
            self.assertIn("setpts=PTS/1.2500[_vspd]", fc1)
            self.assertIn("atempo=1.2500", fc1)
            self.assertIn("loudnorm=I=-14:TP=-1.5:LRA=11", fc1)
            self.assertAlmostEqual(dur1, 9.6, places=2)
            self.assertAlmostEqual(res["duration"], 9.6, places=2)
            self.assertEqual((res["width"], res["height"]), (1080, 1440))

            # 2) loudnorm=False -> _measure_loudness не вызывается, loudnorm отсутствует в аудио-фильтре
            captured.clear()
            with mock.patch.object(render, "probe", return_value={"width": 1920, "height": 1080, "duration": 30.0, "has_video": True, "has_audio": True}), \
                 mock.patch.object(render, "_measure_loudness") as loud_mock2, \
                 mock.patch.object(render, "_run_encode", side_effect=_fake_encode), \
                 mock.patch.object(render, "hw_encoder", return_value=None):
                render.render_clip(src, 0.0, 10.0, out, aspect="21:9", mode="crop", speed=1.0, loudnorm=False)
            loud_mock2.assert_not_called()
            cmd2, _ = captured[0]
            af_val = cmd2[cmd2.index("-af") + 1]
            self.assertNotIn("loudnorm", af_val)
            self.assertIn("afade=t=in", af_val)

    def test_subtitle_timeline_and_srt_scale_with_speed(self) -> None:
        clip = {
            "start": 10.0,
            "end": 20.0,
            "words": [
                {"word": "Привет", "start": 10.0, "end": 12.5},
                {"word": "мир", "start": 12.5, "end": 15.0},
            ],
            "settings": {"speed": 1.25, "cut_pauses": False},
        }
        words, sub_start, sub_end = pipeline._subtitle_timeline(clip, [], speed=1.25)
        self.assertEqual(sub_start, 0.0)
        self.assertAlmostEqual(sub_end, 8.0, places=2)
        self.assertAlmostEqual(words[0]["start"], 0.0, places=2)
        self.assertAlmostEqual(words[0]["end"], 2.0, places=2)
        self.assertAlmostEqual(words[1]["start"], 2.0, places=2)
        self.assertAlmostEqual(words[1]["end"], 4.0, places=2)
        srt_text = pipeline.clip_srt(clip)
        self.assertIn("00:00:00,000 --> 00:00:04,000", srt_text)

    def test_subtitle_visual_animations_and_styles_ass(self) -> None:
        words = [
            {"word": "Новый", "start": 0.2, "end": 0.6},
            {"word": "визуал", "start": 0.65, "end": 1.1},
            {"word": "субтитров", "start": 1.15, "end": 1.7},
        ]
        # 1. Пружинистый pop
        ass_pop = subtitles.build_ass(words, 0.0, 2.5, animation="pop", sub_style="classic")
        self.assertIn("\\fscx84\\fscy84\\t(0,95,\\fscx109\\fscy109)\\t(95,185,\\fscx100\\fscy100)", ass_pop)
        # 2. Пословный wordpop (отдельные кадры с увеличением активного слова)
        ass_wp = subtitles.build_ass(words, 0.0, 2.5, animation="wordpop", sub_style="classic")
        self.assertIn("\\fscx113\\fscy113\\t(0,95,\\fscx106\\fscy106)", ass_wp)
        self.assertGreaterEqual(ass_wp.count("Dialogue: 0,"), 3)
        # 3. Плашка plate (BorderStyle=3)
        ass_plate = subtitles.build_ass(words, 0.0, 2.5, animation="pop", sub_style="plate")
        self.assertIn(",1,0,3,", ass_plate)
        # 4. Неон (два слоя: glow Layer 0 + текст Layer 1)
        ass_neon = subtitles.build_ass(words, 0.0, 2.5, animation="pop", sub_style="neon")
        self.assertIn("Dialogue: 0,", ass_neon)
        self.assertIn("Dialogue: 1,", ass_neon)
        self.assertIn("\\1a&HFF&\\3c", ass_neon)
        self.assertIn("\\blur6\\shad0", ass_neon)


class TestWaveformBenchmarkBuiltinBgmAndEndpointsV220(unittest.TestCase):
    def test_h264_mf_args_and_benchmark_encoders(self) -> None:
        args = render._hw_args("h264_mf", 21, "high")
        self.assertEqual(args[:2], ["-c:v", "h264_mf"])
        self.assertIn("12M", args)

        def _fake_run(cmd, timeout=None):
            # Создаём выходной mp4 файл (последний аргумент) для имитации кодирования
            out_arg = Path(cmd[-1])
            if out_arg.suffix == ".mp4":
                out_arg.write_bytes(b"0" * 16384)
            return mock.Mock(returncode=0, stdout=" V..... h264_mf ", stderr="")

        with mock.patch.object(render, "run", side_effect=_fake_run), \
             mock.patch.object(render, "_hw_works", return_value=True), \
             mock.patch.object(render.sys, "platform", "win32"):
            render.reset_hw_encoder()
            res = render.benchmark_encoders()
        self.assertEqual(res["cpu_encoder"], "libx264")
        self.assertGreaterEqual(res["cpu_ms"], 1)
        self.assertEqual(res["gpu_encoder"], "h264_mf")
        self.assertGreaterEqual(res["gpu_ms"], 1)
        self.assertIsNotNone(res["ratio"])

    def test_extract_waveform_normalizes_rms_samples(self) -> None:
        # Создаём 4800 сэмплов: первая половина тишина (0), вторая — громкий сигнал (16000)
        pcm = array.array("h", [0] * 2400 + [16000] * 2400)
        fake_proc = mock.Mock(returncode=0, stdout=pcm.tobytes(), stderr=b"")
        with mock.patch.object(render.subprocess, "run", return_value=fake_proc):
            samples = render.extract_waveform(Path("dummy.mp4"), 0.0, 4.0, buckets=48)
        self.assertEqual(len(samples), 48)
        self.assertTrue(all(0.0 <= v <= 1.0 for v in samples))
        self.assertEqual(samples[0], 0.0)
        self.assertGreater(samples[-1], 0.8)

    def test_builtin_bgm_tracks_listed_and_protected_from_delete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bgm_dir = Path(tmp) / "bgm"
            with mock.patch.object(bgm, "BGM_DIR", bgm_dir), \
                 mock.patch.object(bgm, "META_PATH", bgm_dir / "tracks.json"):
                tracks = bgm.list_tracks()
                builtins = [t for t in tracks if t.get("builtin")]
                self.assertEqual(len(builtins), 3)
                self.assertFalse(bgm.delete_track("builtin_ambient_pad"))

    def test_profiles_and_live_settings_preserve_speed_and_loudnorm(self) -> None:
        cfg = profiles.normalize_profile_config({"speed": 1.35, "loudnorm": False, "aspect": "2:3"})
        self.assertEqual(cfg["speed"], 1.35)
        self.assertFalse(cfg["loudnorm"])
        self.assertEqual(cfg["aspect"], "2:3")

        ls = live._settings({"speed": 1.1, "loudnorm": False})
        self.assertEqual(ls["speed"], 1.1)
        self.assertFalse(ls["loudnorm"])

    def test_waveform_cover_and_benchmark_endpoints(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db_path = root / "test.db"
            proj_dir = root / "projects"
            src = root / "video.mp4"
            src.write_bytes(b"0" * 2048)

            with mock.patch.object(db, "DB_PATH", db_path), \
                 mock.patch.object(main, "PROJECTS_DIR", proj_dir):
                db.init_db()
                proj = db.create_project("local:source", {})
                db.update_project(proj["id"], source=str(src), duration=60.0)
                thumb_file = proj_dir / proj["id"] / "thumbs" / "c1.jpg"
                thumb_file.parent.mkdir(parents=True, exist_ok=True)
                thumb_file.write_bytes(b"\xff\xd8\xff\xe0FAKEJPEG")
                clip = db.add_clip(proj["id"], 0, 5.0, 25.0, 0.9, "My Hook", "My Hook", "", [], {}, status="ready")
                db.update_clip(clip["id"], thumb=str(thumb_file))

                client = TestClient(main.app)
                hdr = {"X-Krlz-Token": main._SESSION_TOKEN}

                # Waveform endpoint
                with mock.patch.object(render, "extract_waveform", return_value=[0.5] * 48):
                    r_wave = client.get(f"/api/projects/{proj['id']}/clips/{clip['id']}/waveform?buckets=48")
                self.assertEqual(r_wave.status_code, 200)
                self.assertEqual(len(r_wave.json()["samples"]), 48)

                # Cover download endpoint
                r_cov = client.get(f"/api/clips/{clip['id']}/cover.jpg")
                self.assertEqual(r_cov.status_code, 200)
                self.assertIn("attachment", r_cov.headers.get("content-disposition", ""))
                self.assertIn("My%20Hook.jpg", r_cov.headers.get("content-disposition", ""))

                # Benchmark endpoint requires session token
                r_no_tok = client.post("/api/system/benchmark")
                self.assertEqual(r_no_tok.status_code, 403)
                with mock.patch.object(render, "benchmark_encoders", return_value={
                    "cpu_encoder": "libx264", "cpu_ms": 2000,
                    "gpu_encoder": "h264_nvenc", "gpu_ms": 400, "ratio": 5.0, "available_gpu": ["h264_nvenc"],
                }):
                    r_bench = client.post("/api/system/benchmark", headers=hdr)
                self.assertEqual(r_bench.status_code, 200)
                self.assertEqual(r_bench.json()["ratio"], 5.0)


if __name__ == "__main__":
    unittest.main()
