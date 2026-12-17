import json
import os
import struct
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import droptape_host


class DropTapeHostTests(unittest.TestCase):
    def test_valid_http_urls(self):
        self.assertTrue(droptape_host.is_valid_http_url("https://www.youtube.com/watch?v=6yNnbF-5480"))
        self.assertTrue(droptape_host.is_valid_http_url("http://example.com/video.mp4"))
        self.assertFalse(droptape_host.is_valid_http_url("javascript:alert(1)"))
        self.assertFalse(droptape_host.is_valid_http_url("file:///etc/passwd"))
        self.assertFalse(droptape_host.is_valid_http_url(""))
        self.assertFalse(droptape_host.is_valid_http_url(None))

    def test_preset_command_generation(self):
        cmd_max = droptape_host.build_download_command(
            "/usr/local/bin/yt-dlp",
            "https://www.youtube.com/watch?v=123",
            "max",
            "~/Downloads",
        )
        self.assertIn("--merge-output-format", cmd_max)
        self.assertIn("--force-overwrites", cmd_max)
        self.assertIn("mp4", cmd_max)
        fmt_idx = cmd_max.index("-f") + 1
        self.assertIn("vcodec^=avc1", cmd_max[fmt_idx])
        self.assertIn("acodec^=mp4a", cmd_max[fmt_idx])

        cmd_mp3 = droptape_host.build_download_command(
            "/usr/local/bin/yt-dlp",
            "https://www.youtube.com/watch?v=123",
            "audio_mp3",
            "~/Downloads",
        )
        self.assertIn("-x", cmd_mp3)
        self.assertIn("mp3", cmd_mp3)

        cmd_edit = droptape_host.build_download_command(
            "/usr/local/bin/yt-dlp",
            "https://instagram.com/reel/abc",
            "edit_1080",
            "~/Downloads",
            referer="https://www.instagram.com/",
            cookies_path="/tmp/fake_cookies.txt",
        )
        self.assertIn("--referer", cmd_edit)
        self.assertIn("--cookies", cmd_edit)
        self.assertIn("/tmp/fake_cookies.txt", cmd_edit)

        cmd_same_ref = droptape_host.build_download_command(
            "/usr/local/bin/yt-dlp",
            "https://www.youtube.com/watch?v=6xO6xxMWYVs",
            "max",
            "~/Downloads",
            referer="https://www.youtube.com/watch?v=6xO6xxMWYVs",
            user_agent="Mozilla/5.0",
        )
        self.assertNotIn("--referer", cmd_same_ref)
        self.assertNotIn("--user-agent", cmd_same_ref)

        cmd_diff_ref = droptape_host.build_download_command(
            "/usr/local/bin/yt-dlp",
            "https://cdn.example.com/stream.m3u8",
            "max",
            "~/Downloads",
            referer="https://example.com/watch",
            user_agent="Mozilla/5.0",
        )
        self.assertIn("--referer", cmd_diff_ref)
        self.assertIn("--user-agent", cmd_diff_ref)

    def test_temp_cookies_permissions_and_cleanup(self):
        path = droptape_host.write_temp_cookies("# Netscape HTTP Cookie File\n.example.com\tTRUE\t/\tTRUE\t0\ta\tb\n")
        self.assertIsNotNone(path)
        assert path is not None
        self.assertTrue(os.path.exists(path))
        mode = os.stat(path).st_mode & 0o777
        self.assertEqual(mode, 0o600)
        droptape_host.cleanup_file(path)
        self.assertFalse(os.path.exists(path))

    def test_parse_percent(self):
        self.assertAlmostEqual(droptape_host.parse_percent(" 42.5% "), 42.5)
        self.assertAlmostEqual(droptape_host.parse_percent("105%"), 100.0)
        self.assertIsNone(droptape_host.parse_percent("N/A"))

    def test_compat_ffmpeg_command(self):
        # Already QuickTime-compatible H.264 + AAC in MP4 -> no conversion
        self.assertIsNone(
            droptape_host.build_compat_ffmpeg_command(
                "/opt/homebrew/bin/ffmpeg",
                "/tmp/video.mp4",
                "/tmp/video.mp4",
                "/tmp/video.droptape_compat.mp4",
                {"codec_name": "h264", "codec_tag_string": "avc1"},
                {"codec_name": "aac", "codec_tag_string": "mp4a"},
            )
        )

        # Instagram VP9 + AAC in MP4 -> transcode video to H.264, copy audio
        cmd_vp9 = droptape_host.build_compat_ffmpeg_command(
            "/opt/homebrew/bin/ffmpeg",
            "/tmp/ig.mp4",
            "/tmp/ig.mp4",
            "/tmp/ig.droptape_compat.mp4",
            {"codec_name": "vp9", "codec_tag_string": "vp09"},
            {"codec_name": "aac", "codec_tag_string": "mp4a"},
        )
        self.assertIsNotNone(cmd_vp9)
        assert cmd_vp9 is not None
        self.assertIn("libx264", cmd_vp9)
        self.assertIn("yuv420p", cmd_vp9)
        self.assertIn("-c:a", cmd_vp9)
        self.assertEqual(cmd_vp9[cmd_vp9.index("-c:a") + 1], "copy")

        # HEVC with hev1 tag -> remux with hvc1 tag without re-encoding
        cmd_hevc = droptape_host.build_compat_ffmpeg_command(
            "/opt/homebrew/bin/ffmpeg",
            "/tmp/hevc.mp4",
            "/tmp/hevc.mp4",
            "/tmp/hevc.droptape_compat.mp4",
            {"codec_name": "hevc", "codec_tag_string": "hev1"},
            {"codec_name": "aac", "codec_tag_string": "mp4a"},
        )
        self.assertIsNotNone(cmd_hevc)
        assert cmd_hevc is not None
        self.assertEqual(cmd_hevc[cmd_hevc.index("-c:v") + 1], "copy")
        self.assertEqual(cmd_hevc[cmd_hevc.index("-tag:v") + 1], "hvc1")

        # AV1 + Opus in WebM -> transcode both to H.264 + AAC
        cmd_av1 = droptape_host.build_compat_ffmpeg_command(
            "/opt/homebrew/bin/ffmpeg",
            "/tmp/yt.webm",
            "/tmp/yt.mp4",
            "/tmp/yt.droptape_compat.mp4",
            {"codec_name": "av1", "codec_tag_string": "av01"},
            {"codec_name": "opus", "codec_tag_string": ""},
        )
        self.assertIsNotNone(cmd_av1)
        assert cmd_av1 is not None
        self.assertIn("libx264", cmd_av1)
        self.assertEqual(cmd_av1[cmd_av1.index("-c:a") + 1], "aac")

    def test_live_ping_framing_with_restricted_path(self):
        host_script = os.path.join(os.path.dirname(__file__), "droptape_host.py")
        payload = json.dumps({"action": "ping", "id": "test-1"}).encode("utf-8")
        frame = struct.pack("<I", len(payload)) + payload

        # Simulate Chrome's minimal PATH environment
        env = {"PATH": "/usr/bin:/bin", "HOME": os.path.expanduser("~")}
        proc = subprocess.run(
            [sys.executable, host_script],
            input=frame,
            capture_output=True,
            env=env,
            timeout=15,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr.decode("utf-8", errors="ignore"))
        self.assertGreaterEqual(len(proc.stdout), 4)
        resp_len = struct.unpack("<I", proc.stdout[:4])[0]
        resp = json.loads(proc.stdout[4 : 4 + resp_len].decode("utf-8"))
        self.assertEqual(resp["type"], "pong")
        self.assertEqual(resp["id"], "test-1")
        self.assertTrue(resp["yt_dlp_available"])
        self.assertTrue(resp["ffmpeg_available"])
        self.assertTrue(bool(resp["yt_dlp_version"]))


if __name__ == "__main__":
    unittest.main()
