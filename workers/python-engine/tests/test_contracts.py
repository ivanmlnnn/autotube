import shutil
import tempfile
import unittest
import wave
from unittest.mock import patch
from pathlib import Path

from fastapi.testclient import TestClient
from pydantic import ValidationError

import app.main as engine
from app.main import BlenderRenderRequest, PlanRequest, RenderRequest, StoryboardRenderRequest, _concat_manifest
from app.visual_render import create_storyboard_frames
from app.visual_director import direct_visuals, validate_scene_contract


class RequestContractTests(unittest.TestCase):
    def test_plan_rejects_short_topic(self):
        with self.assertRaises(ValidationError):
            PlanRequest(topic="short")

    def test_plan_accepts_supported_duration(self):
        request = PlanRequest(topic="A documented historical event", duration_seconds=45)
        self.assertEqual(request.duration_seconds, 45)

    def test_render_accepts_mp4_filename(self):
        request = RenderRequest(job_id="job_123456", clips=["/tmp/ivtech-engine/a.mp4"])
        self.assertEqual(request.output_name, "short.mp4")

    def test_render_rejects_path_traversal_filename(self):
        with self.assertRaises(ValidationError):
            RenderRequest(
                job_id="job_123456",
                clips=["/tmp/ivtech-engine/a.mp4"],
                output_name="../outside.mp4",
            )

    def test_render_rejects_non_mp4_filename(self):
        with self.assertRaises(ValidationError):
            RenderRequest(
                job_id="job_123456",
                clips=["/tmp/ivtech-engine/a.mp4"],
                output_name="final.mov",
            )

    def test_concat_manifest_uses_real_line_breaks(self):
        manifest = _concat_manifest(
            [Path("/tmp/scene one.png"), Path("/tmp/scene two.png")],
            [7.5, 7.5],
        )
        self.assertEqual(manifest.count(chr(10)), 5)
        self.assertNotIn(chr(92) + "n", manifest)
        self.assertIn("duration 7.5000", manifest)

    def test_storyboard_request_accepts_local_voice_choice(self):
        request = StoryboardRenderRequest(
            job_id="job_123456",
            title="A short story",
            scenes=[{"caption": f"Scene {i}", "narration": f"Line {i}"} for i in range(4)],
            voice="en-gb",
        )
        self.assertEqual(request.voice, "en-gb")
        self.assertEqual(request.scenes[0].narration, "Line 0")

    def test_storyboard_request_accepts_indonesian_voice(self):
        request = StoryboardRenderRequest(
            job_id="job_123456",
            title="Cerita pendek",
            scenes=[{"caption": f"Adegan {i}", "narration": f"Narasi adegan {i}"} for i in range(4)],
            voice="id",
        )
        self.assertEqual(request.voice, "id")

    def test_storyboard_request_rejects_unlisted_voice(self):
        with self.assertRaises(ValidationError):
            StoryboardRenderRequest(
                job_id="job_123456",
                title="A short story",
                scenes=[{"caption": f"Scene {i}"} for i in range(4)],
                voice="custom-shell-command",
            )

    def test_storyboard_request_requires_four_scenes(self):
        with self.assertRaises(ValidationError):
            StoryboardRenderRequest(
                job_id="job_123456",
                title="A short story",
                scenes=[{"caption": "Only one scene"}],
            )

    def test_storyboard_request_accepts_six_scenes(self):
        request = StoryboardRenderRequest(
            job_id="job_123456",
            title="The forgotten clue",
            scenes=[{"caption": f"Scene {i}"} for i in range(6)],
        )
        self.assertEqual(len(request.scenes), 6)
        self.assertEqual(request.duration_seconds, 45)

    def test_native_visual_renderer_creates_vertical_pngs(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            frames = create_storyboard_frames(
                Path(temp_dir),
                "The forgotten clue",
                [{"caption": f"Scene {i}"} for i in range(6)],
            )
            self.assertEqual(len(frames), 6)
            self.assertTrue(all(frame.is_file() for frame in frames))
            from PIL import Image
            with Image.open(frames[0]) as image:
                self.assertEqual(image.size, (720, 1280))


    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("espeak-ng"), "FFmpeg and espeak-ng are required")
    def test_authenticated_storyboard_renders_and_downloads_mp4(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(engine, "API_TOKEN", "test-secret"), patch.object(engine, "WORK_DIR", Path(temp_dir)):
                client = TestClient(engine.app)
                payload = {
                    "job_id": "integration_123",
                    "title": "The clue in the old letter",
                    "duration_seconds": 15,
                    "scenes": [
                        {"caption": f"Scene {i}", "narration": f"This is narration for scene number {i}."}
                        for i in range(1, 5)
                    ],
                }
                response = client.post(
                    "/v1/render/storyboard",
                    json=payload,
                    headers={"X-Engine-Token": "test-secret"},
                )
                self.assertEqual(response.status_code, 202, response.text)
                queued = response.json()
                self.assertEqual(queued["status"], "queued")

                status = client.get(
                    "/v1/jobs/integration_123",
                    headers={"X-Engine-Token": "test-secret"},
                )
                self.assertEqual(status.status_code, 200, status.text)
                result = status.json()
                self.assertEqual(result["status"], "completed")
                self.assertEqual(result["audio"], "local_espeak_ng_tts")
                self.assertGreater(result["bytes"], 1000)
                with wave.open(str(Path(temp_dir) / "integration_123" / "voiceover.wav"), "rb") as audio:
                    self.assertGreaterEqual(audio.getnframes() / audio.getframerate(), 14.5)

                download = client.get(
                    "/v1/jobs/integration_123/storyboard",
                    headers={"X-Engine-Token": "test-secret"},
                )
                self.assertEqual(download.status_code, 200)
                self.assertEqual(download.headers["content-type"], "video/mp4")
                self.assertGreater(len(download.content), 1000)


    def test_visual_director_uses_cinematic_3d_for_tragedy(self):
        profile = direct_visuals(
            topic="A documented coastal disaster",
            category="nature_disaster",
            mode="tragedy",
            region="Papua, Indonesia",
            era="1940s",
        )
        self.assertEqual(profile["visual_mode"], "cinematic_3d")
        self.assertIn("Papua", profile["region"])
        self.assertTrue(profile["non_graphic"])

    def test_visual_director_keeps_stickman_for_social_experiment(self):
        profile = direct_visuals(
            topic="A kindness social experiment",
            category="open_topic",
            mode="inspired",
            pillar="social_experiment",
        )
        self.assertEqual(profile["visual_mode"], "stickman_3d")

    def test_visual_director_recognizes_mont_saint_michel_environment(self):
        profile = direct_visuals(
            topic="The giant stone creature moves Mont Saint-Michel",
            category="world_mythology",
            mode="inspired",
        )
        self.assertEqual(profile["visual_mode"], "cinematic_3d")
        self.assertIn("tidal bay", profile["environment"])

    def test_scene_qc_flags_idle_pose_only(self):
        issues = validate_scene_contract({"action": "The character stands and looks."})
        self.assertIn("idle_pose_only", issues)
        self.assertIn("missing_visual_prompt", issues)

    def test_blender_request_contract(self):
        request = BlenderRenderRequest(
            job_id="blender_123",
            title="The Lost Key",
            duration_seconds=45,
            visual_mode="cinematic_3d",
            category="nature_disaster",
            story_mode="tragedy",
            region="Papua, Indonesia",
            era="1940s",
            scenes=[{"action": "A character runs toward the river", "action_sequence": ["run", "reach the river"]}],
        )
        self.assertEqual(request.duration_seconds, 45)
        self.assertEqual(request.fps, 24)
        self.assertEqual(request.visual_mode, "cinematic_3d")
        self.assertEqual(request.scenes[0].action_sequence[0], "run")

    def test_blender_request_rejects_unsafe_job_id(self):
        with self.assertRaises(ValidationError):
            BlenderRenderRequest(job_id="../outside", title="The Lost Key")

    def test_3d_render_endpoint_fails_closed_when_blender_missing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(engine, "API_TOKEN", "test-secret"), \
                 patch.object(engine, "WORK_DIR", Path(temp_dir)), \
                 patch.object(engine.shutil, "which", return_value=None):
                client = TestClient(engine.app)
                response = client.post(
                    "/v1/render/3d",
                    json={"job_id": "blender_123", "title": "The Lost Key", "duration_seconds": 5},
                    headers={"X-Engine-Token": "test-secret"},
                )
                self.assertEqual(response.status_code, 202, response.text)
                status = client.get("/v1/jobs/blender_123", headers={"X-Engine-Token": "test-secret"})
                self.assertEqual(status.status_code, 200)
                self.assertEqual(status.json()["status"], "failed")
                self.assertIn("Blender is not installed", status.json()["error"])

    def test_render_endpoint_rejects_missing_auth(self):
        with patch.object(engine, "API_TOKEN", "test-secret"):
            client = TestClient(engine.app)
            response = client.post(
                "/v1/render/storyboard",
                json={
                    "job_id": "job_123456",
                    "title": "A short story",
                    "scenes": [{"caption": f"Scene {i}"} for i in range(4)],
                },
            )
            self.assertEqual(response.status_code, 401)

    def test_render_caps_clip_count(self):
        with self.assertRaises(ValidationError):
            RenderRequest(
                job_id="job_123456",
                clips=[f"/tmp/ivtech-engine/{i}.mp4" for i in range(31)],
            )


if __name__ == "__main__":
    unittest.main()
