import unittest

from backend.hf_space import SpaceError, _parse_sse

class HuggingFaceEventTests(unittest.TestCase):
    def test_parses_completed_video_url(self):
        raw = "event: complete\\ndata: [{\\\"video\\\": {\\\"url\\\": \\\"https://example.test/preview.mp4\\\"}}]\\n\\n"
        self.assertEqual(_parse_sse(raw), "https://example.test/preview.mp4")

    def test_reports_space_error_event_without_details(self):
        with self.assertRaisesRegex(SpaceError, "error event"):
            _parse_sse("event: error\\ndata: null\\n\\n")

if __name__ == "__main__":
    unittest.main()