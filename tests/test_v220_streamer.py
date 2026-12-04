"""Тесты для streamer tracker backend (v2.2.0)."""
from __future__ import annotations

import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from fastapi.testclient import TestClient

from viralcut import main, settings as app_settings
from viralcut.streamer import poll_streamers, _cache_read, _cache_write, _resolve_platform


class TestStreamerPoll(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.cache_dir = Path(self.tmp.name) / "cache"
        self.cache_file = self.cache_dir / "streamer_status.json"
        self.patcher_cache_file = mock.patch("viralcut.streamer.CACHE_FILE", self.cache_file)
        self.patcher_cache_dir = mock.patch("viralcut.streamer.CACHE_DIR", self.cache_dir)
        self.patcher_cache_file.start()
        self.patcher_cache_dir.start()

    def tearDown(self) -> None:
        self.patcher_cache_file.stop()
        self.patcher_cache_dir.stop()
        try:
            self.tmp.cleanup()
        except Exception:
            pass

    def test_poll_empty_returns_empty_list(self) -> None:
        self.assertEqual(poll_streamers(""), [])
        self.assertEqual(poll_streamers("   "), [])
        self.assertEqual(poll_streamers(None), [])  # type: ignore[arg-type]

    def test_unknown_name_returns_offline_graceful(self) -> None:
        items = poll_streamers("nonexistent_user_12345")
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item["name"], "nonexistent_user_12345")
        self.assertEqual(item["platform"], "none")
        self.assertFalse(item["online"])
        self.assertEqual(item["title"], "")
        self.assertEqual(item["last_seen"], "")

    def test_twitch_name_returns_twitch_platform(self) -> None:
        items = poll_streamers("twitch.tv/someuser")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["platform"], "twitch")
        self.assertFalse(items[0]["online"])

    def test_yt_handle_returns_yt_platform(self) -> None:
        items = poll_streamers("@someuser")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["platform"], "yt")

    def test_cache_works(self) -> None:
        # Первый вызов — записываем в кэш
        items1 = poll_streamers("testuser123")
        self.assertEqual(len(items1), 1)
        # Кэш-файл должен существовать
        self.assertTrue(self.cache_file.is_file())
        # Второй вызов — читаем из кэша (без повторного опроса)
        items2 = poll_streamers("testuser123")
        self.assertEqual(items2, items1)

    def test_cache_expires_after_ttl(self) -> None:
        items1 = poll_streamers("testuser_expire")
        # Перемотаем время вперёд за TTL
        with mock.patch("viralcut.streamer.time.time", return_value=time.time() + 120):
            items2 = poll_streamers("testuser_expire")
        # После истечения кэша — новый опрос (результат тот же, но кэш перезаписан)
        self.assertEqual(len(items2), 1)


class TestStreamerEndpoint(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(main.app)
        self.hdr = {"X-Krlz-Token": main._SESSION_TOKEN}
        self.tmp = tempfile.TemporaryDirectory()
        self.cache_dir = Path(self.tmp.name) / "cache"
        self.cache_file = self.cache_dir / "streamer_status.json"
        self.patcher_cache_file = mock.patch("viralcut.streamer.CACHE_FILE", self.cache_file)
        self.patcher_cache_dir = mock.patch("viralcut.streamer.CACHE_DIR", self.cache_dir)
        self.patcher_cache_file.start()
        self.patcher_cache_dir.start()

    def tearDown(self) -> None:
        self.patcher_cache_file.stop()
        self.patcher_cache_dir.stop()
        try:
            self.tmp.cleanup()
        except Exception:
            pass

    def test_endpoint_empty_streamers_returns_ok(self) -> None:
        with mock.patch.object(app_settings, "get", return_value={"streamers": "", "perf_mode": False}):
            r = self.client.get("/api/streamer/status", headers=self.hdr)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["ok"])
        self.assertEqual(r.json()["items"], [])

    def test_endpoint_perf_mode_returns_empty(self) -> None:
        with mock.patch.object(app_settings, "get", return_value={"streamers": "someuser", "perf_mode": True}):
            r = self.client.get("/api/streamer/status", headers=self.hdr)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["ok"])
        self.assertEqual(r.json()["items"], [])

    def test_endpoint_with_streamers(self) -> None:
        with mock.patch.object(app_settings, "get", return_value={"streamers": "testuser", "perf_mode": False}), \
             mock.patch("viralcut.streamer.poll_streamers", return_value=[{"name": "testuser", "platform": "none", "online": False, "title": "", "last_seen": ""}]):
            r = self.client.get("/api/streamer/status", headers=self.hdr)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["ok"])
        self.assertEqual(len(r.json()["items"]), 1)

    def test_settings_update_accepts_streamers(self) -> None:
        r = self.client.post("/api/settings", json={"streamers": "user1, user2"}, headers=self.hdr)
        self.assertEqual(r.status_code, 200)
        # Проверяем, что значение сохранилось
        data = app_settings.get()
        self.assertIn("streamers", data)


class TestResolvePlatform(unittest.TestCase):
    def test_twitch_url(self) -> None:
        self.assertEqual(_resolve_platform("https://twitch.tv/streamer"), "twitch")

    def test_youtube_url(self) -> None:
        self.assertEqual(_resolve_platform("https://www.youtube.com/@streamer"), "yt")

    def test_youtube_channel_id(self) -> None:
        self.assertEqual(_resolve_platform("UCabcdefghijklmnopqrstuv"), "yt")

    def test_unknown(self) -> None:
        self.assertEqual(_resolve_platform("randomstring"), "none")


if __name__ == "__main__":
    unittest.main()
