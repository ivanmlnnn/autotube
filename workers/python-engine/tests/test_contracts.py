import tempfile
import unittest
from pathlib import Path

from pydantic import ValidationError

from app.main import PlanRequest, RenderRequest, StoryboardRenderRequest
from app.visual_render import create_storyboard_frames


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

    def test_render_caps_clip_count(self):
        with self.assertRaises(ValidationError):
            RenderRequest(
                job_id="job_123456",
                clips=[f"/tmp/ivtech-engine/{i}.mp4" for i in range(31)],
            )


if __name__ == "__main__":
    unittest.main()
