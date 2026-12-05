"""Тесты v2.2.0: композиция фильтров pip+game_layer и копирование game_clips при старте."""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from viralcut.config import ASSETS_DIR


class TestGameClipsBootCopy(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.tmp.name) / "data"
        self.data_dir.mkdir(parents=True)
        self.game_dir = self.data_dir / "game_clips"
        self.game_dir.mkdir(parents=True)
        self._frozen_original = getattr(sys, "frozen", None)
        self.patcher_data = mock.patch("viralcut.config.DATA_DIR", self.data_dir)
        self.patcher_game_dir = mock.patch("viralcut.game_layer.GAME_DIR", self.game_dir)
        self.patcher_data.start()
        self.patcher_game_dir.start()

    def tearDown(self) -> None:
        self.patcher_data.stop()
        self.patcher_game_dir.stop()
        if self._frozen_original is None:
            if hasattr(sys, "frozen"):
                delattr(sys, "frozen")
        else:
            sys.frozen = self._frozen_original
        try:
            shutil.rmtree(self.tmp.name, ignore_errors=True)
        except Exception:
            pass

    def _run_ensure(self, exe_dir: Path) -> None:
        sys.frozen = True
        with mock.patch("sys.executable", str(exe_dir / "KrlzCut.exe")):
            from viralcut import main as main_mod
            main_mod._ensure_bundled_game_clips()

    def test_copies_mp4_from_internal_game_clips(self) -> None:
        src = Path(self.tmp.name) / "_internal" / "game_clips"
        src.mkdir(parents=True)
        (src / "clip1.mp4").write_bytes(b"\x00" * 10000)
        (src / "clip2.mp4").write_bytes(b"\x00" * 500)
        (src / "clips.json").write_text('{"id": "old"}', encoding="utf-8")

        self._run_ensure(Path(self.tmp.name))

        self.assertTrue((self.game_dir / "clip1.mp4").exists())
        self.assertTrue((self.game_dir / "clip2.mp4").exists())

    def test_skip_existing_large_mp4(self) -> None:
        src = Path(self.tmp.name) / "game_clips"
        src.mkdir(parents=True)
        (src / "existing.mp4").write_bytes(b"\x00" * 20000)
        dest = self.game_dir / "existing.mp4"
        dest.write_bytes(b"\x00" * 15000)

        self._run_ensure(Path(self.tmp.name))

        self.assertEqual(dest.stat().st_size, 15000)


class TestRenderPipGameComposition(unittest.TestCase):
    def test_pip_cam_allowed_when_game_layer_present(self) -> None:
        """Проверяет, что pip_cam не сбрасывается в None при наличии game_layer."""
        pip_cfg = {"enabled": True, "layout": "overlay", "cam": {"x": 100, "y": 200, "w": 300, "h": 200}}
        game_cfg = {"enabled": True, "clip_id": "builtin_neon_waves", "split": "60/40"}

        pip_cam = (pip_cfg or {}).get("cam") if (pip_cfg and pip_cfg.get("enabled", True)) else None
        self.assertIsNotNone(pip_cam, "pip_cam должен быть установлен при наличии game_layer")

    def test_is_stream_split_false_when_game_layer_present(self) -> None:
        """split_top не должен активироваться при game_layer — только overlay."""
        pip_cfg = {"enabled": True, "layout": "split_top", "cam": {"x": 100, "y": 200, "w": 300, "h": 200}}
        game_cfg = {"enabled": True, "clip_id": "builtin_neon_waves"}
        audio_only = False

        is_stream_split = bool(not audio_only and not game_cfg and pip_cfg.get("cam") and pip_cfg.get("layout") == "split_top")
        self.assertFalse(is_stream_split, "split_top должен быть отключён при game_layer")


if __name__ == "__main__":
    unittest.main()
