import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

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
        self.assertEqual(resp["platform"], sys.platform)
        self.assertTrue(bool(resp["default_dir"]))

    def test_extra_paths_per_os(self):
        mac_paths = droptape_host.get_extra_paths("darwin", {})
        self.assertIn("/opt/homebrew/bin", mac_paths)
        self.assertIn("/usr/local/bin", mac_paths)

        win_env = {
            "LOCALAPPDATA": r"C:\Users\Victor\AppData\Local",
            "USERPROFILE": r"C:\Users\Victor",
            "ProgramData": r"C:\ProgramData",
        }
        win_paths = droptape_host.get_extra_paths("win32", win_env)
        self.assertIn(os.path.join(win_env["LOCALAPPDATA"], "Microsoft", "WinGet", "Links"), win_paths)
        self.assertIn(os.path.join(win_env["USERPROFILE"], "scoop", "shims"), win_paths)
        self.assertIn(os.path.join(win_env["ProgramData"], "chocolatey", "bin"), win_paths)

        linux_paths = droptape_host.get_extra_paths("linux", {})
        self.assertIn("/usr/local/bin", linux_paths)
        self.assertIn("/snap/bin", linux_paths)

    def test_reveal_and_open_folder_commands_per_os(self):
        self.assertEqual(
            droptape_host.build_reveal_command("/tmp/video.mp4", "darwin"),
            ["open", "-R", "/tmp/video.mp4"],
        )
        self.assertEqual(
            droptape_host.build_open_folder_command("/tmp", "darwin"),
            ["open", "/tmp"],
        )

        win_file = r"C:\Users\Victor\Downloads\meu video.mp4"
        self.assertEqual(
            droptape_host.build_reveal_command(win_file, "win32"),
            ["explorer", "/select,", os.path.normpath(win_file)],
        )
        win_dir = r"C:\Users\Victor\Downloads"
        self.assertEqual(
            droptape_host.build_open_folder_command(win_dir, "win32"),
            ["explorer", os.path.normpath(win_dir)],
        )

        self.assertEqual(
            droptape_host.build_reveal_command("/home/victor/Downloads/clip.mp4", "linux"),
            ["xdg-open", "/home/victor/Downloads"],
        )
        self.assertEqual(
            droptape_host.build_open_folder_command("/home/victor/Downloads", "linux"),
            ["xdg-open", "/home/victor/Downloads"],
        )

    def test_youtube_url_and_error_helpers(self):
        self.assertTrue(droptape_host.is_youtube_url("https://www.youtube.com/watch?v=VIDIWyLEFIE"))
        self.assertTrue(droptape_host.is_youtube_url("https://m.youtube.com/watch?v=VIDIWyLEFIE"))
        self.assertTrue(droptape_host.is_youtube_url("https://youtu.be/VIDIWyLEFIE"))
        self.assertTrue(droptape_host.is_youtube_url("https://www.youtube-nocookie.com/embed/VIDIWyLEFIE"))
        self.assertFalse(droptape_host.is_youtube_url("https://vimeo.com/123456"))
        self.assertFalse(droptape_host.is_youtube_url("https://notyoutube.com/watch?v=123"))

        self.assertTrue(
            droptape_host.is_auth_or_bot_error(
                "[youtube] VIDIWyLEFIE: Sign in to confirm you\u2019re not a bot. Use --cookies-from-browser"
            )
        )
        self.assertTrue(
            droptape_host.is_auth_or_bot_error(
                "[youtube] VIDIWyLEFIE: Sign in to confirm you're not a bot."
            )
        )
        self.assertTrue(droptape_host.is_auth_or_bot_error("LOGIN_REQUIRED"))
        self.assertFalse(droptape_host.is_auth_or_bot_error("Video unavailable"))

        self.assertTrue(droptape_host.is_format_unavailable_error("ERROR: Requested format is not available."))
        self.assertFalse(droptape_host.is_format_unavailable_error("Sign in to confirm you're not a bot"))

    def test_extractor_args_in_command_generation(self):
        cmd = droptape_host.build_download_command(
            "/opt/homebrew/bin/yt-dlp",
            "https://www.youtube.com/watch?v=VIDIWyLEFIE",
            "max",
            "~/Downloads",
            extractor_args=droptape_host.YOUTUBE_FALLBACK_EXTRACTOR_ARGS,
        )
        self.assertIn("--extractor-args", cmd)
        idx = cmd.index("--extractor-args") + 1
        self.assertEqual(cmd[idx], droptape_host.YOUTUBE_FALLBACK_EXTRACTOR_ARGS)

    def test_handle_download_youtube_bot_fallbacks(self):
        bot_err = "[youtube] VIDIWyLEFIE: Sign in to confirm you\u2019re not a bot."

        # 1. deferBotFallback=False -> falls back to web_embedded,mweb and succeeds
        messages = []
        calls = []

        def fake_run(dl_id, cmd):
            calls.append(cmd)
            if len(calls) == 1:
                return 1, "", bot_err, False
            return 0, "/tmp/out.mp4", "", False

        with tempfile.TemporaryDirectory() as tmpdir:
            with (
                mock.patch.object(droptape_host, "find_yt_dlp", return_value="/opt/homebrew/bin/yt-dlp"),
                mock.patch.object(droptape_host, "_run_yt_dlp_download", side_effect=fake_run),
                mock.patch.object(
                    droptape_host, "ensure_quicktime_compatible", side_effect=lambda _id, fp, _p: (fp, False)
                ),
                mock.patch.object(droptape_host, "send_message", side_effect=messages.append),
            ):
                droptape_host.handle_download(
                    {
                        "id": "dl-1",
                        "url": "https://www.youtube.com/watch?v=VIDIWyLEFIE",
                        "preset": "max",
                        "outputDir": tmpdir,
                        "cookies": "",
                        "deferBotFallback": False,
                    }
                )
        self.assertEqual(len(calls), 2)
        self.assertNotIn("--extractor-args", calls[0])
        self.assertIn("--extractor-args", calls[1])
        self.assertNotIn("--cookies", calls[1])
        self.assertEqual(messages[-1]["type"], "done")

        # 2. deferBotFallback=True without cookies -> returns error immediately so extension can try cookies
        messages = []
        calls = []

        with tempfile.TemporaryDirectory() as tmpdir:
            with (
                mock.patch.object(droptape_host, "find_yt_dlp", return_value="/opt/homebrew/bin/yt-dlp"),
                mock.patch.object(droptape_host, "_run_yt_dlp_download", side_effect=fake_run),
                mock.patch.object(droptape_host, "send_message", side_effect=messages.append),
            ):
                droptape_host.handle_download(
                    {
                        "id": "dl-2",
                        "url": "https://www.youtube.com/watch?v=VIDIWyLEFIE",
                        "preset": "max",
                        "outputDir": tmpdir,
                        "cookies": "",
                        "deferBotFallback": True,
                    }
                )
        self.assertEqual(len(calls), 1)
        self.assertEqual(messages[-1]["type"], "error")
        self.assertEqual(messages[-1]["error"], bot_err)

        # 3. Format unavailable with cookies -> retry without cookies -> bot check -> web_embedded,mweb -> done
        messages = []
        calls = []

        def fake_chain(dl_id, cmd):
            calls.append(cmd)
            if len(calls) == 1:
                return 1, "", "Requested format is not available.", False
            if len(calls) == 2:
                return 1, "", bot_err, False
            return 0, "/tmp/out.mp4", "", False

        with tempfile.TemporaryDirectory() as tmpdir:
            with (
                mock.patch.object(droptape_host, "find_yt_dlp", return_value="/opt/homebrew/bin/yt-dlp"),
                mock.patch.object(droptape_host, "_run_yt_dlp_download", side_effect=fake_chain),
                mock.patch.object(
                    droptape_host, "ensure_quicktime_compatible", side_effect=lambda _id, fp, _p: (fp, False)
                ),
                mock.patch.object(droptape_host, "send_message", side_effect=messages.append),
            ):
                droptape_host.handle_download(
                    {
                        "id": "dl-3",
                        "url": "https://www.youtube.com/watch?v=VIDIWyLEFIE",
                        "preset": "max",
                        "outputDir": tmpdir,
                        "cookies": "# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tSID\tx\n",
                        "deferBotFallback": False,
                    }
                )
        self.assertEqual(len(calls), 3)
        self.assertIn("--cookies", calls[0])
        self.assertNotIn("--cookies", calls[1])
        self.assertNotIn("--cookies", calls[2])
        self.assertIn("--extractor-args", calls[2])
        self.assertEqual(messages[-1]["type"], "done")

        # 4. If fallback also fails -> preserve original primary error
        messages = []
        calls = []

        def fake_both_fail(dl_id, cmd):
            calls.append(cmd)
            if len(calls) == 1:
                return 1, "", "Private video. Sign in if you've been granted access", False
            return 1, "", "Fallback client error", False

        with tempfile.TemporaryDirectory() as tmpdir:
            with (
                mock.patch.object(droptape_host, "find_yt_dlp", return_value="/opt/homebrew/bin/yt-dlp"),
                mock.patch.object(droptape_host, "_run_yt_dlp_download", side_effect=fake_both_fail),
                mock.patch.object(droptape_host, "send_message", side_effect=messages.append),
            ):
                droptape_host.handle_download(
                    {
                        "id": "dl-4",
                        "url": "https://www.youtube.com/watch?v=VIDIWyLEFIE",
                        "preset": "max",
                        "outputDir": tmpdir,
                        "cookies": "",
                        "deferBotFallback": False,
                    }
                )
        self.assertEqual(len(calls), 2)
        self.assertEqual(messages[-1]["type"], "error")
        self.assertEqual(messages[-1]["error"], "Private video. Sign in if you've been granted access")

    def test_handle_probe_youtube_bot_fallback(self):
        bot_err = "[youtube] VIDIWyLEFIE: Sign in to confirm you\u2019re not a bot."
        sample_info = json.dumps(
            {
                "title": "Test Video",
                "uploader": "Channel",
                "duration": 120,
                "thumbnail": "https://example.com/t.jpg",
                "extractor_key": "Youtube",
                "formats": [
                    {"height": 1080, "vcodec": "avc1"},
                    {"height": 720, "vcodec": "avc1"},
                    {"height": None, "vcodec": "none"},
                ],
            }
        )
        messages = []
        calls = []

        def fake_probe(**kwargs):
            calls.append(kwargs)
            if len(calls) == 1:
                return 1, "", bot_err
            return 0, sample_info, ""

        with (
            mock.patch.object(droptape_host, "find_yt_dlp", return_value="/opt/homebrew/bin/yt-dlp"),
            mock.patch.object(droptape_host, "_run_probe_once", side_effect=fake_probe),
            mock.patch.object(droptape_host, "send_message", side_effect=messages.append),
        ):
            droptape_host.handle_probe(
                {
                    "id": "probe-1",
                    "url": "https://www.youtube.com/watch?v=VIDIWyLEFIE",
                    "cookies": "",
                    "deferBotFallback": False,
                }
            )

        self.assertEqual(len(calls), 2)
        self.assertIsNone(calls[0].get("extractor_args"))
        self.assertEqual(calls[1].get("extractor_args"), droptape_host.YOUTUBE_FALLBACK_EXTRACTOR_ARGS)
        self.assertIsNone(calls[1].get("cookies_path"))
        self.assertEqual(len(messages), 1)
        self.assertTrue(messages[0]["ok"])
        self.assertEqual(messages[0]["resolutions"], [1080, 720])


if __name__ == "__main__":
    unittest.main()
