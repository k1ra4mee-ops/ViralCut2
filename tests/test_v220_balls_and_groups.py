"""РўРµСЃС‚С‹ РіРµРЅРµСЂР°С‚РѕСЂР° РІРёРґРµРѕ В«РЁР°СЂРёРєРёВ» Рё 3 РіСЂСѓРїРї РЎР»РѕСЏ РёРіСЂС‹ (`balls`, `video`, `custom`)."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest import mock

from fastapi.testclient import TestClient

from viralcut import balls_gen, game_layer, main, utils


class BallsGeneratorTests(unittest.TestCase):
    def test_normalize_config_clamps_bounds(self) -> None:
        cfg = balls_gen.normalize_config({
            "mode": "unknown_mode",
            "palette": "nope",
            "duration": 999,
            "ring_count": 2,
            "ball_count": 99,
            "ball_size": 100,
            "speed": 9.5,
            "gravity": -2.0,
            "gap_deg": 5,
            "sound": False,
        })
        self.assertEqual(cfg["mode"], "rings")
        self.assertEqual(cfg["palette"], "neon_cyber")
        self.assertEqual(cfg["duration"], 90)
        self.assertEqual(cfg["ring_count"], 5)
        self.assertEqual(cfg["ball_count"], 5)
        self.assertEqual(cfg["ball_size"], 24)
        self.assertEqual(cfg["speed"], 2.0)
        self.assertEqual(cfg["gravity"], 0.3)
        self.assertEqual(cfg["gap_deg"], 30)
        self.assertFalse(cfg["sound"])
        self.assertTrue(bool(cfg["name"]))

    def test_generate_video_all_three_modes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for mode, palette in (
                ("rings", "neon_cyber"),
                ("spiral", "emerald_ice"),
                ("grow", "solar_gold"),
                ("honeycomb", "honey_amber"),
                ("bubbles", "bubble_gum"),
            ):
                out_mp4 = root / f"{mode}.mp4"
                res = balls_gen.generate_video(
                    {
                        "mode": mode,
                        "palette": palette,
                        "duration": 2,
                        "ring_count": 8,
                        "ball_count": 2,
                        "speed": 1.1,
                        "sound": True,
                        "seed": 123,
                    },
                    out_mp4,
                )
                self.assertTrue(out_mp4.is_file(), f"{mode} mp4 missing")
                self.assertGreater(out_mp4.stat().st_size, 5000)
                info = utils.probe(out_mp4)
                self.assertTrue(info["has_video"])
                self.assertTrue(info["has_audio"])
                self.assertEqual(info["width"], balls_gen.WIDTH)
                self.assertEqual(info["height"], balls_gen.HEIGHT)
                self.assertGreaterEqual(info["duration"], 1.8)
                self.assertEqual(res["config"]["mode"], mode)


class GameLayerThreeGroupsTests(unittest.TestCase):
    def test_three_groups_isolation_pool_and_api(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp_dir = Path(td)
            tmp_meta = tmp_dir / "clips.json"
            sample_video = tmp_dir / "sample_custom.mp4"
            balls_gen.generate_video(
                {"mode": "grow", "palette": "mono_white", "duration": 2, "sound": False, "seed": 7},
                sample_video,
            )

            with (
                mock.patch.object(game_layer, "GAME_DIR", tmp_dir),
                mock.patch.object(game_layer, "META_PATH", tmp_meta),
            ):
                # 1. РР·РЅР°С‡Р°Р»СЊРЅРѕ РІСЃС‚СЂРѕРµРЅРЅС‹Рµ СЂРѕР»РёРєРё РЅР°С…РѕРґСЏС‚СЃСЏ РІ РіСЂСѓРїРїРµ `video`
                videos_only = game_layer.list_clips(group="video")
                self.assertGreaterEqual(len(videos_only), 1)
                self.assertTrue(all(c["group"] == "video" for c in videos_only))
                self.assertEqual(game_layer.list_clips(group="balls"), [])
                self.assertEqual(game_layer.list_clips(group="custom"), [])

                client = TestClient(main.app)
                headers = {"X-Krlz-Token": main._SESSION_TOKEN}

                # 2. Р“РµРЅРµСЂР°С†РёСЏ РІ РіСЂСѓРїРїСѓ В«1. РЁР°СЂРёРєРёВ» (`balls`) С‡РµСЂРµР· API
                gen_resp = client.post(
                    "/api/game-clips/generate-balls",
                    json={
                        "name": "РўРµСЃС‚ РљРѕР»СЊС†Р°",
                        "mode": "rings",
                        "palette": "neon_cyber",
                        "duration": 2,
                        "ring_count": 8,
                        "ball_count": 1,
                        "sound": True,
                        "seed": 11,
                    },
                    headers=headers,
                )
                self.assertEqual(gen_resp.status_code, 200, gen_resp.text)
                ball_clip = gen_resp.json()
                self.assertEqual(ball_clip["group"], "balls")
                self.assertTrue(isinstance(ball_clip["name"], str) and len(ball_clip["name"])>2)

                # 3. Р—Р°РіСЂСѓР·РєР° СЃРІРѕРµРіРѕ РІРёРґРµРѕ РІ РіСЂСѓРїРїСѓ В«3. РњРѕРёВ» (`custom`) С‡РµСЂРµР· API
                with sample_video.open("rb") as fh:
                    up_resp = client.post(
                        "/api/game-clips",
                        files={"file": ("my_minecraft.mp4", fh, "video/mp4")},
                        data={"group": "custom", "tags": "minecraft, custom"},
                        headers=headers,
                    )
                self.assertEqual(up_resp.status_code, 200, up_resp.text)
                custom_clip = up_resp.json()
                self.assertEqual(custom_clip["group"], "custom")
                self.assertIn("minecraft", custom_clip["tags"])

                # 4. Р¤РёР»СЊС‚СЂР°С†РёСЏ GET /api/game-clips?group=...
                r_all = client.get("/api/game-clips")
                self.assertEqual(r_all.status_code, 200)
                payload = r_all.json()
                self.assertEqual([g["id"] for g in payload["groups"]], ["balls", "video", "custom"])
                self.assertGreaterEqual(len(payload["ball_presets"]), 3)

                r_balls = client.get("/api/game-clips?group=balls").json()["clips"]
                self.assertEqual([c["id"] for c in r_balls], [ball_clip["id"]])

                r_custom = client.get("/api/game-clips?group=custom").json()["clips"]
                self.assertEqual([c["id"] for c in r_custom], [custom_clip["id"]])

                # 5. Game Pool СѓРІР°Р¶Р°РµС‚ С„РёР»СЊС‚СЂ РїРѕ РіСЂСѓРїРїРµ
                picked_balls = game_layer.pick_random_from_pool(
                    {"enabled": True, "group": "balls", "split": "60/40"},
                    clip_len=10.0,
                )
                self.assertIsNotNone(picked_balls)
                self.assertEqual(picked_balls["clip_id"], ball_clip["id"])

                picked_custom = game_layer.pick_random_from_pool(
                    {"enabled": True, "group": "custom", "split": "50/50"},
                    clip_len=10.0,
                )
                self.assertIsNotNone(picked_custom)
                self.assertEqual(picked_custom["clip_id"], custom_clip["id"])

                # 6. РЈРґР°Р»РµРЅРёРµ СЃРѕР·РґР°РЅРЅРѕРіРѕ СЂРѕР»РёРєР°
                del_resp = client.delete(f"/api/game-clips/{custom_clip['id']}", headers=headers)
                self.assertEqual(del_resp.status_code, 200)
                self.assertEqual(game_layer.list_clips(group="custom"), [])

    def test_bundled_game_clips_pack_auto_discovered(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            data_dir = root / "user_data"
            bundle_dir = root / "bundled_pack"
            data_dir.mkdir()
            bundle_dir.mkdir()
            mp4 = bundle_dir / "game_demo.mp4"
            balls_gen.generate_video(
                {"mode": "rings", "palette": "neon_cyber", "duration": 2, "sound": False, "seed": 3},
                mp4,
            )
            (bundle_dir / "clips.json").write_text(
                '[{"id":"game_demo","name":"Minecraft РџР°СЂРєСѓСЂ","file":"game_demo.mp4","group":"video","duration":2.0,"tags":["minecraft"]}]',
                encoding="utf-8",
            )
            with (
                mock.patch.object(game_layer, "GAME_DIR", data_dir),
                mock.patch.object(game_layer, "META_PATH", data_dir / "clips.json"),
                mock.patch.object(game_layer, "_bundled_dirs", return_value=[bundle_dir]),
            ):
                vids = game_layer.list_clips(group="video")
                found = next((c for c in vids if c["id"] == "game_demo"), None)
                self.assertIsNotNone(found)
                self.assertTrue(found["bundled"])
                self.assertEqual(game_layer.resolve_path("game_demo"), mp4)


if __name__ == "__main__":
    unittest.main()



