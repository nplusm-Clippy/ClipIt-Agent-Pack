import io
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from scripts import generate_broll, generate_thumbnail


class RecordingClient:
    instances = []

    def __init__(self):
        self.calls = []
        self.__class__.instances.append(self)

    def post(self, path, body):
        self.calls.append((path, body))
        return {"jobId": "job-1"}

    def wait_for_job(self, job_id, timeout):
        self.calls.append(("wait", {"jobId": job_id, "timeout": timeout}))
        return {"status": "completed"}


class MediaGenerationContractTests(unittest.TestCase):
    def setUp(self):
        RecordingClient.instances.clear()

    def test_broll_posts_current_public_request_shape_without_provider_audio(self):
        argv = [
            "generate_broll.py",
            "--clip-id", "clip-1",
            "--start", "2",
            "--end", "8",
            "--prompt", "controlled product reveal",
            "--duration", "6",
        ]
        with patch.object(generate_broll, "ClipperClient", RecordingClient), \
             patch.object(generate_broll, "print_json"), \
             patch("sys.argv", argv):
            generate_broll.main()

        path, body = RecordingClient.instances[-1].calls[0]
        self.assertEqual(path, "/api/v1/clips/clip-1/broll/generate")
        self.assertEqual(body, {
            "clipId": "clip-1",
            "startTimeInClip": 2.0,
            "endTimeInClip": 8.0,
            "mode": "single_image",
            "durationSeconds": 6,
            "resolution": "720p",
            "includeAudio": False,
            "audioSyncMode": "none",
            "promptOverride": "controlled product reveal",
        })
        self.assertNotIn("withAudio", body)
        self.assertNotIn("imageQuality", body)

    def test_broll_supports_reference_to_video_with_audio_alias_and_continue_video(self):
        r2v_argv = [
            "generate_broll.py",
            "--clip-id", "clip-1",
            "--start", "0",
            "--end", "6",
            "--mode", "reference_to_video",
            "--duration", "6",
            "--with-audio",
            "--audio-sync-mode", "copy_exact",
            "--reference-image", "asset_img_1",
            "--reference-image", "/objects/bucket/end.png",
            "--reference-audio", "generation:aud_1",
            "--prompt", "Speaker from @Image1 turns toward @Image2",
        ]
        with patch.object(generate_broll, "ClipperClient", RecordingClient), \
             patch.object(generate_broll, "print_json"), \
             patch("sys.argv", r2v_argv):
            generate_broll.main()

        _, r2v_body = RecordingClient.instances[-1].calls[0]
        self.assertEqual(r2v_body, {
            "clipId": "clip-1",
            "startTimeInClip": 0.0,
            "endTimeInClip": 6.0,
            "mode": "reference_to_video",
            "durationSeconds": 6,
            "resolution": "720p",
            "includeAudio": True,
            "audioSyncMode": "copy_exact",
            "promptOverride": "Speaker from @Image1 turns toward @Image2",
            "referenceImages": [
                {"kind": "image", "role": "image_1", "assetId": "asset_img_1"},
                {"kind": "image", "role": "image_2", "url": "/objects/bucket/end.png"},
            ],
            "referenceAudios": [
                {"kind": "audio", "role": "audio_1", "audioGenerationId": "aud_1"},
            ],
        })

        cont_argv = [
            "generate_broll.py",
            "--clip-id", "clip-1",
            "--start", "10",
            "--end", "15",
            "--mode", "continue_video",
            "--source-pipeline-id", "broll_prev_1",
            "--context-window-sec", "8",
            "--duration", "5",
            "--transition", "hard_cut",
            "--stitch-with-source",
            "--include-audio",
            "--audio-sync-mode", "native",
            "--prompt", "Camera pulls back into the wide room",
        ]
        with patch.object(generate_broll, "ClipperClient", RecordingClient), \
             patch.object(generate_broll, "print_json"), \
             patch("sys.argv", cont_argv):
            generate_broll.main()

        _, cont_body = RecordingClient.instances[-1].calls[0]
        self.assertEqual(cont_body, {
            "clipId": "clip-1",
            "startTimeInClip": 10.0,
            "endTimeInClip": 15.0,
            "mode": "continue_video",
            "durationSeconds": 5,
            "resolution": "720p",
            "includeAudio": True,
            "audioSyncMode": "native",
            "promptOverride": "Camera pulls back into the wide room",
            "sourceVideo": {"kind": "video", "pipelineId": "broll_prev_1"},
            "contextWindowSec": 8,
            "transition": "hard_cut",
            "stitchWithSource": True,
        })

    def test_broll_enforces_duration_placement_and_mode_contracts(self):
        invalid_cases = [
            ["generate_broll.py", "--clip-id", "clip-1", "--start", "0", "--end", "8", "--duration", "6", "--prompt", "x"],
            ["generate_broll.py", "--clip-id", "clip-1", "--start", "0", "--end", "3", "--duration", "3", "--prompt", "x"],
            ["generate_broll.py", "--clip-id", "clip-1", "--start", "0", "--end", "5", "--duration", "5", "--mode", "start_end_frame", "--prompt", "x"],
            ["generate_broll.py", "--clip-id", "clip-1", "--start", "0", "--end", "5", "--duration", "5", "--mode", "continue_video", "--prompt", "x"],
            ["generate_broll.py", "--clip-id", "clip-1", "--start", "0", "--end", "5", "--duration", "5", "--mode", "single_image", "--reference-image", "a1", "--prompt", "x"],
            ["generate_broll.py", "--clip-id", "clip-1", "--start", "0", "--end", "5", "--duration", "5", "--mode", "reference_to_video", "--audio-sync-mode", "copy_exact", "--prompt", "x"],
            ["generate_broll.py", "--clip-id", "clip-1", "--start", "0", "--end", "5", "--duration", "5", "--mode", "continue_video", "--source-pipeline-id", "p1", "--include-audio", "--audio-sync-mode", "copy_exact", "--reference-image", "a1", "--reference-audio", "u1", "--prompt", "x"],
        ]
        for argv in invalid_cases:
            with self.subTest(argv=argv), redirect_stderr(io.StringIO()):
                with patch("sys.argv", argv), self.assertRaises(SystemExit):
                    generate_broll.main()

    def test_thumbnail_posts_quality_reference_choice_and_all_current_ratios(self):
        argv = [
            "generate_thumbnail.py",
            "--clip-id", "clip-1",
            "--prompt", "Change only the background; preserve identity",
            "--aspect-ratio", "3:2",
            "--resolution", "4K",
            "--quality", "high",
            "--no-use-existing-thumbnail",
        ]
        with patch.object(generate_thumbnail, "ClipperClient", RecordingClient), \
             patch.object(generate_thumbnail, "print_json"), \
             patch("sys.argv", argv):
            generate_thumbnail.main()

        path, body = RecordingClient.instances[-1].calls[0]
        self.assertEqual(path, "/api/v1/thumbnails")
        self.assertEqual(body, {
            "prompt": "Change only the background; preserve identity",
            "aspectRatio": "3:2",
            "resolution": "4K",
            "quality": "high",
            "useExistingThumbnail": False,
            "clipId": "clip-1",
        })

    def test_thumbnail_defaults_to_existing_reference_and_omits_optional_quality(self):
        argv = ["generate_thumbnail.py", "--prompt", "Clean editorial still", "--aspect-ratio", "2:3"]
        with patch.object(generate_thumbnail, "ClipperClient", RecordingClient), \
             patch.object(generate_thumbnail, "print_json"), \
             patch("sys.argv", argv):
            generate_thumbnail.main()

        _, body = RecordingClient.instances[-1].calls[0]
        self.assertTrue(body["useExistingThumbnail"])
        self.assertEqual(body["aspectRatio"], "2:3")
        self.assertNotIn("quality", body)
        self.assertNotIn("clipId", body)
        self.assertNotIn("imageSize", body)

    def test_thumbnail_supports_arbitrary_aspect_ratio_and_image_size(self):
        argv = [
            "generate_thumbnail.py",
            "--prompt", "Ultrawide banner with @Image1 subject",
            "--aspect-ratio", "21:9",
            "--width", "1280",
            "--height", "720",
        ]
        with patch.object(generate_thumbnail, "ClipperClient", RecordingClient), \
             patch.object(generate_thumbnail, "print_json"), \
             patch("sys.argv", argv):
            generate_thumbnail.main()

        _, body = RecordingClient.instances[-1].calls[0]
        self.assertEqual(body["aspectRatio"], "21:9")
        self.assertEqual(body["imageSize"], {"width": 1280, "height": 720})

        invalid = [
            ["generate_thumbnail.py", "--prompt", "x", "--aspect-ratio", "5:1"],
            ["generate_thumbnail.py", "--prompt", "x", "--aspect-ratio", "1:5"],
            ["generate_thumbnail.py", "--prompt", "x", "--aspect-ratio", "wide"],
            ["generate_thumbnail.py", "--prompt", "x", "--width", "1280"],
            ["generate_thumbnail.py", "--prompt", "x", "--width", "32", "--height", "720"],
        ]
        for bad in invalid:
            with self.subTest(argv=bad), redirect_stderr(io.StringIO()):
                with patch("sys.argv", bad), self.assertRaises(SystemExit):
                    generate_thumbnail.main()


if __name__ == "__main__":
    unittest.main()
