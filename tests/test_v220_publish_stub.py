"""Тесты модуля публикации (stub)."""
import unittest
from pathlib import Path

from viralcut import publish, settings


class PublishSettingsTest(unittest.TestCase):
    def test_get_publish_settings_keys(self):
        data = publish.get_publish_settings()
        for key in publish.PUBLISH_SETTINGS_KEYS:
            self.assertIn(key, data)

    def test_yt_not_configured_by_default(self):
        self.assertFalse(publish.yt_is_configured())

    def test_yt_upload_without_credentials_returns_instruction(self):
        res = publish.yt_upload("clip.mp4", title="Test")
        self.assertFalse(res["ok"])
        self.assertIn("client_id", res["error"])

    def test_tt_curl_flow_without_key_returns_error(self):
        settings.update({"tt_client_key": "", "tt_client_secret": ""})
        res = publish.tt_curl_flow("clip.mp4", caption="#shorts")
        self.assertFalse(res["ok"])
        self.assertIn("tt_client_key", res["error"])

    def test_tt_curl_flow_with_fake_key_returns_steps(self):
        settings.update({"tt_client_key": "FAKEKEY", "tt_client_secret": "FAKESECRET"})
        res = publish.tt_curl_flow("clip.mp4", caption="#shorts test")
        self.assertTrue(res["ok"])
        self.assertEqual(len(res["steps"]), 5)
        self.assertEqual(res["steps"][0]["action"], "open_browser")
        self.assertEqual(res["steps"][4]["action"], "curl")

    def test_tt_open_browser_auth_with_fake_key(self):
        settings.update({"tt_client_key": "FAKEKEY"})
        res = publish.tt_open_browser_auth()
        self.assertTrue(res["ok"])
        self.assertIn("tiktok.com/auth/authorize", res["url"])


if __name__ == "__main__":
    unittest.main()
