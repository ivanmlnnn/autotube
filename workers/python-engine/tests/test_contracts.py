import unittest

from pydantic import ValidationError

from app.main import PlanRequest, RenderRequest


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

    def test_render_caps_clip_count(self):
        with self.assertRaises(ValidationError):
            RenderRequest(
                job_id="job_123456",
                clips=[f"/tmp/ivtech-engine/{i}.mp4" for i in range(31)],
            )


if __name__ == "__main__":
    unittest.main()
