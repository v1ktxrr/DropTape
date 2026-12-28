import base64
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import downloader  # noqa: E402


class DownloaderTests(unittest.TestCase):
    def test_decode_url_from_enc_b64_and_plain(self) -> None:
        original = "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PL123#t=42s"
        enc = urllib.parse.quote(f"Veja esse vídeo: {original} muito bom", safe="")
        self.assertEqual(downloader.decode_url(url_enc=enc), original)

        b64 = base64.b64encode(original.encode("utf-8")).decode("ascii").rstrip("=")
        self.assertEqual(downloader.decode_url(url_b64=b64), original)
        self.assertEqual(downloader.decode_url(url=f"  {original}  "), original)

        with self.assertRaises(ValueError) as ctx:
            downloader.decode_url(url="not a url")
        self.assertIn("not a url", str(ctx.exception))

        with self.assertRaises(ValueError) as empty_ctx:
            downloader.decode_url(url="")
        self.assertEqual(str(empty_ctx.exception), "Nenhum link HTTP/HTTPS válido foi encontrado.")

        with self.assertRaises(ValueError):
            downloader.decode_url(url_b64="!!!invalid!!!")

    def test_build_ytdlp_options_presets(self) -> None:
        for mode in ("best", "1080p", "720p"):
            opts = downloader.build_ytdlp_options(mode, "/tmp/out.%(ext)s")
            self.assertNotIn("cookiesfrombrowser", opts)
            self.assertTrue(opts["noplaylist"])
            self.assertEqual(opts["merge_output_format"], "mp4")
            self.assertIn("avc1", opts["format"])
            if mode == "1080p":
                self.assertIn("height<=1080", opts["format"])
            elif mode == "720p":
                self.assertIn("height<=720", opts["format"])

        m4a_opts = downloader.build_ytdlp_options("m4a", "/tmp/a.%(ext)s")
        self.assertEqual(m4a_opts["postprocessors"][0]["preferredcodec"], "m4a")

        mp3_opts = downloader.build_ytdlp_options("mp3", "/tmp/a.%(ext)s")
        self.assertEqual(mp3_opts["postprocessors"][0]["preferredcodec"], "mp3")

        with self.assertRaises(ValueError):
            downloader.build_ytdlp_options("update", "/tmp/x")

    def test_ensure_ios_compatible_skips_compatible_h264_aac(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp) / "dl_ok.mp4"
            media.write_bytes(b"fake-mp4")

            probe_json = json.dumps(
                {
                    "streams": [
                        {"codec_type": "video", "codec_name": "h264", "codec_tag_string": "avc1"},
                        {"codec_type": "audio", "codec_name": "aac", "codec_tag_string": "mp4a"},
                    ]
                }
            )
            with mock.patch("downloader.shutil.which", side_effect=lambda x: f"/usr/bin/{x}"), mock.patch(
                "downloader.subprocess.run",
                return_value=mock.Mock(returncode=0, stdout=probe_json, stderr=""),
            ) as run_mock:
                out = downloader.ensure_ios_compatible(media)
                self.assertEqual(out, media)
                # Only ffprobe should be called; ffmpeg should not run.
                self.assertEqual(run_mock.call_count, 1)

    def test_detect_h264_encoder_priority(self) -> None:
        with mock.patch(
            "downloader.subprocess.run",
            return_value=mock.Mock(returncode=0, stdout=" V....D libx264\n V....D h264_videotoolbox\n", stderr=""),
        ):
            self.assertEqual(downloader.detect_h264_encoder("/usr/bin/ffmpeg"), "h264_videotoolbox")

        with mock.patch(
            "downloader.subprocess.run",
            return_value=mock.Mock(returncode=0, stdout=" V....D libopenh264\n V....D libx264\n", stderr=""),
        ):
            self.assertEqual(downloader.detect_h264_encoder("/usr/bin/ffmpeg"), "libx264")

        with mock.patch(
            "downloader.subprocess.run",
            return_value=mock.Mock(returncode=0, stdout=" V....D libopenh264\n", stderr=""),
        ):
            self.assertEqual(downloader.detect_h264_encoder("/usr/bin/ffmpeg"), "libopenh264")

        with mock.patch(
            "downloader.subprocess.run",
            return_value=mock.Mock(returncode=0, stdout=" V....D vp9\n", stderr=""),
        ):
            self.assertIsNone(downloader.detect_h264_encoder("/usr/bin/ffmpeg"))

    def test_ensure_ios_compatible_reencodes_vp9_opus_videotoolbox_and_libx264_fallback(self) -> None:
        for encoder_list, expected_codec in [
            (" V....D h264_videotoolbox\n V....D libx264\n", "h264_videotoolbox"),
            (" V....D libx264\n", "libx264"),
        ]:
            with tempfile.TemporaryDirectory() as tmp:
                media = Path(tmp) / "dl_insta.mp4"
                media.write_bytes(b"fake-vp9")

                probe_json = json.dumps(
                    {
                        "streams": [
                            {"codec_type": "video", "codec_name": "vp9", "codec_tag_string": "vp09"},
                            {"codec_type": "audio", "codec_name": "opus", "codec_tag_string": "Opus"},
                        ]
                    }
                )
                calls: list[list[str]] = []

                def fake_run(cmd, **_kwargs):
                    calls.append(cmd)
                    if "ffprobe" in cmd[0]:
                        return mock.Mock(returncode=0, stdout=probe_json, stderr="")
                    if "-encoders" in cmd:
                        return mock.Mock(returncode=0, stdout=encoder_list, stderr="")
                    Path(cmd[-1]).write_bytes(b"transcoded-h264")
                    return mock.Mock(returncode=0, stdout="", stderr="")

                with mock.patch("downloader.shutil.which", side_effect=lambda x: f"/usr/bin/{x}"), mock.patch(
                    "downloader.subprocess.run", side_effect=fake_run
                ):
                    out = downloader.ensure_ios_compatible(media)
                    self.assertEqual(out, media)
                    self.assertEqual(out.read_bytes(), b"transcoded-h264")
                    ffmpeg_cmd = calls[2]
                    self.assertIn(expected_codec, ffmpeg_cmd)
                    self.assertIn("-threads", ffmpeg_cmd)
                    self.assertIn("2", ffmpeg_cmd)
                    self.assertIn("yuv420p", ffmpeg_cmd)
                    self.assertIn("aac", ffmpeg_cmd)
                    self.assertIn("+faststart", ffmpeg_cmd)
                    if expected_codec == "h264_videotoolbox":
                        self.assertIn("6M", ffmpeg_cmd)

    def test_normalize_url_cookies_and_instagram_fallbacks(self) -> None:
        self.assertEqual(
            downloader.normalize_url("https://www.instagram.com/reels/ABC123/?igsh=1"),
            "https://www.instagram.com/reel/ABC123/?igsh=1",
        )
        self.assertEqual(
            downloader.normalize_url("https://www.instagram.com/share/reel/ABC123/"),
            "https://www.instagram.com/share/reel/ABC123/",
        )

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            work = downloader.get_work_dir(base)
            fake_home = base / "home"
            docs = fake_home / "Documents"
            docs.mkdir(parents=True)
            home_cookies = docs / "cookies.txt"
            home_cookies.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")

            with mock.patch("downloader.Path.home", return_value=fake_home):
                self.assertEqual(downloader.find_cookies_file(work), home_cookies)
                parent_cookies = base / "cookies.txt"
                parent_cookies.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
                self.assertEqual(downloader.find_cookies_file(work), parent_cookies)
                work_cookies = work / "cookies.txt"
                work_cookies.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
                self.assertEqual(downloader.find_cookies_file(work), work_cookies)

        seen_formats: list[str] = []

        class FakeYDL:
            def __init__(self, opts):
                self.opts = opts

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def extract_info(self, _url, download=True):
                seen_formats.append(self.opts["format"])
                if len(seen_formats) == 1:
                    raise RuntimeError("ERROR: Requested format is not available")
                return {"title": "Reel OK"}

        fake_yt_dlp = mock.Mock(YoutubeDL=FakeYDL)
        base_opts = downloader.build_ytdlp_options("best", "/tmp/dl_1.%(ext)s")
        with mock.patch("downloader._fetch_instagram_graphql_product", return_value=None):
            info = downloader._download_with_fallbacks(
                fake_yt_dlp, base_opts, "best", "https://www.instagram.com/reel/XYZ/", None
            )
        self.assertEqual(info["title"], "Reel OK")
        self.assertEqual(seen_formats[1], "bestvideo+bestaudio/best")

        class LoginFailYDL:
            def __init__(self, _opts):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def extract_info(self, _url, download=True):
                raise RuntimeError("ERROR: [Instagram] XYZ: Requested content is not available, rate-limit reached or login required")

        with mock.patch("downloader._fetch_instagram_graphql_product", return_value=None), mock.patch(
            "downloader._check_instagram_oembed_gating", return_value=None
        ):
            with self.assertRaises(RuntimeError) as ctx:
                downloader._download_with_fallbacks(
                    mock.Mock(YoutubeDL=LoginFailYDL),
                    base_opts,
                    "best",
                    "https://www.instagram.com/reel/XYZ/",
                    None,
                )
        self.assertIn("cookies.txt", str(ctx.exception))

    def test_ensure_ios_compatible_retags_hev1_and_remuxes_webm(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            media = Path(tmp) / "dl_hevc.mkv"
            media.write_bytes(b"fake-hevc")

            probe_json = json.dumps(
                {
                    "streams": [
                        {"codec_type": "video", "codec_name": "hevc", "codec_tag_string": "hev1"},
                        {"codec_type": "audio", "codec_name": "aac", "codec_tag_string": "mp4a"},
                    ]
                }
            )
            calls: list[list[str]] = []

            def fake_run(cmd, **_kwargs):
                calls.append(cmd)
                if "ffprobe" in cmd[0]:
                    return mock.Mock(returncode=0, stdout=probe_json, stderr="")
                Path(cmd[-1]).write_bytes(b"remuxed-hvc1")
                return mock.Mock(returncode=0, stdout="", stderr="")

            with mock.patch("downloader.shutil.which", side_effect=lambda x: f"/usr/bin/{x}"), mock.patch(
                "downloader.subprocess.run", side_effect=fake_run
            ):
                out = downloader.ensure_ios_compatible(media)
                self.assertEqual(out, Path(tmp) / "dl_hevc.mp4")
                self.assertFalse(media.exists())
                self.assertEqual(out.read_bytes(), b"remuxed-hvc1")
                ffmpeg_cmd = calls[1]
                self.assertIn("-c:v", ffmpeg_cmd)
                self.assertIn("copy", ffmpeg_cmd)
                self.assertIn("hvc1", ffmpeg_cmd)

    def test_cleanup_downloads(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "dl_old.mp4").write_bytes(b"1")
            (work / "dl_dir").mkdir()
            (work / "dl_dir" / "part.tmp").write_bytes(b"2")
            (work / "dl_keep.mp4").write_bytes(b"3")
            (work / "settings.json").write_text("{}", encoding="utf-8")
            (work / downloader.DEPS_MARKER_NAME).write_text("2026.12.12\n", encoding="utf-8")

            downloader.cleanup_downloads(work, keep_prefix="dl_keep")
            self.assertFalse((work / "dl_old.mp4").exists())
            self.assertFalse((work / "dl_dir").exists())
            self.assertTrue((work / "dl_keep.mp4").exists())
            self.assertTrue((work / "settings.json").exists())
            self.assertTrue((work / downloader.DEPS_MARKER_NAME).exists())

    def test_deps_marker_refresh_and_skip_pip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            work = downloader.get_work_dir(base)

            fake_sp = base / "fake_home" / "Library" / "lib" / "python3.13" / "site-packages"
            fake_sp.mkdir(parents=True)
            (fake_sp / "fake_pkg_for_test.py").write_text("VALUE = 42\n", encoding="utf-8")

            orig_sys_path = list(sys.path)
            try:
                with mock.patch("downloader.Path.home", return_value=base / "fake_home"):
                    downloader.refresh_site_packages()
                import fake_pkg_for_test  # type: ignore

                self.assertEqual(fake_pkg_for_test.VALUE, 42)
            finally:
                sys.path[:] = orig_sys_path
                sys.modules.pop("fake_pkg_for_test", None)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = downloader.main(
                    [
                        "--shortcut-name",
                        "DropTape",
                        "--mode",
                        "update",
                        "--skip-pip",
                        "--base-dir",
                        str(base),
                        "--no-callback",
                    ]
                )
            self.assertEqual(rc, 0)
            marker = work / downloader.DEPS_MARKER_NAME
            self.assertTrue(marker.exists())
            out_json = json.loads(buf.getvalue().strip().splitlines()[-1])
            self.assertEqual(out_json["status"], "updated")

            with mock.patch("downloader._import_yt_dlp", side_effect=ModuleNotFoundError("No module named 'yt_dlp'")):
                err_buf = io.StringIO()
                with redirect_stdout(err_buf):
                    rc_missing = downloader.main(
                        [
                            "--shortcut-name",
                            "DropTape",
                            "--mode",
                            "best",
                            "--url",
                            "https://example.com/video",
                            "--base-dir",
                            str(base),
                            "--no-callback",
                        ]
                    )
                self.assertEqual(rc_missing, 1)
                self.assertFalse(marker.exists())
                err_json = json.loads(err_buf.getvalue().strip().splitlines()[-1])
                self.assertEqual(err_json["status"], "error")
                self.assertIn("yt-dlp não está instalado", err_json["message"])

    def test_real_ffmpeg_vp9_opus_to_ios_mp4(self) -> None:
        ffmpeg_bin = shutil.which("ffmpeg")
        ffprobe_bin = shutil.which("ffprobe")
        if not ffmpeg_bin or not ffprobe_bin:
            self.skipTest("ffmpeg/ffprobe indisponíveis neste ambiente")

        with tempfile.TemporaryDirectory() as tmp:
            src_webm = Path(tmp) / "dl_sample.webm"
            gen = subprocess.run(
                [
                    ffmpeg_bin,
                    "-y",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "testsrc=duration=1:size=160x120:rate=10",
                    "-f",
                    "lavfi",
                    "-i",
                    "sine=frequency=440:duration=1",
                    "-c:v",
                    "libvpx-vp9",
                    "-c:a",
                    "libopus",
                    str(src_webm),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if gen.returncode != 0 or not src_webm.exists():
                self.skipTest(f"libvpx-vp9/libopus indisponíveis no ffmpeg local: {gen.stderr}")

            out_mp4 = downloader.ensure_ios_compatible(src_webm)
            self.assertEqual(out_mp4.suffix, ".mp4")
            self.assertTrue(out_mp4.exists())
            self.assertFalse(src_webm.exists())

            probe = subprocess.run(
                [
                    ffprobe_bin,
                    "-v",
                    "error",
                    "-show_entries",
                    "stream=codec_type,codec_name",
                    "-of",
                    "json",
                    str(out_mp4),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            streams = json.loads(probe.stdout)["streams"]
            by_type = {s["codec_type"]: s["codec_name"] for s in streams}
            self.assertEqual(by_type.get("video"), "h264")
            self.assertEqual(by_type.get("audio"), "aac")

    def test_instagram_photos_and_mixed_carousel(self) -> None:
        self.assertTrue(downloader.is_instagram_post_url("https://www.instagram.com/p/C8abc123/"))
        self.assertTrue(downloader.is_instagram_post_url("https://www.instagram.com/share/p/xyz"))
        self.assertFalse(downloader.is_instagram_post_url("https://www.instagram.com/reel/C8abc123/"))

        best = downloader.pick_best_image_url(
            {
                "thumbnails": [
                    {"url": "https://cdn.example/small.jpg", "width": 320, "height": 320},
                    {"url": "https://cdn.example/large.jpg", "width": 1080, "height": 1350},
                    {"url": "https://cdn.example/medium.jpg", "width": 640, "height": 800},
                ]
            }
        )
        self.assertEqual(best, "https://cdn.example/large.jpg")

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            work = downloader.get_work_dir(base)

            fake_resp = mock.MagicMock()
            fake_resp.__enter__.return_value = fake_resp
            fake_resp.read.return_value = b"FAKEJPEGDATA"
            fake_resp.headers = {"Content-Type": "image/jpeg"}

            with mock.patch("downloader.urllib.request.urlopen", return_value=fake_resp):
                img_path = downloader.download_image_file(
                    "https://cdn.example/pic", work / "dl_test_01"
                )
            self.assertEqual(img_path, work / "dl_test_01.jpg")
            self.assertEqual(img_path.read_bytes(), b"FAKEJPEGDATA")

            fake_webp_resp = mock.MagicMock()
            fake_webp_resp.__enter__.return_value = fake_webp_resp
            fake_webp_resp.read.return_value = b"FAKEWEBPDATA"
            fake_webp_resp.headers = {"Content-Type": "image/webp"}

            def fake_webp_ffmpeg(cmd, **_kwargs):
                Path(cmd[-1]).write_bytes(b"CONVERTEDJPG")
                return mock.Mock(returncode=0, stdout="", stderr="")

            with mock.patch("downloader.urllib.request.urlopen", return_value=fake_webp_resp), mock.patch(
                "downloader.shutil.which", return_value="/usr/bin/ffmpeg"
            ), mock.patch("downloader.subprocess.run", side_effect=fake_webp_ffmpeg):
                converted = downloader.download_image_file(
                    "https://cdn.example/pic.webp", work / "dl_test_02"
                )
            self.assertEqual(converted, work / "dl_test_02.jpg")
            self.assertEqual(converted.read_bytes(), b"CONVERTEDJPG")
            self.assertFalse((work / "dl_test_02.webp").exists())

            # 1) Post de foto única no Instagram (sem formats, apenas thumbnails)
            class PhotoOnlyYDL:
                def __init__(self, _opts):
                    pass

                def __enter__(self):
                    return self

                def __exit__(self, *_args):
                    return False

                def extract_info(self, _url, download=False):
                    return {
                        "title": "Foto do Insta",
                        "formats": [],
                        "thumbnails": [{"url": "https://cdn.example/single.jpg", "width": 1080, "height": 1080}],
                        "http_headers": {"Referer": "https://www.instagram.com/"},
                    }

            with mock.patch("downloader.urllib.request.urlopen", return_value=fake_resp):
                res_photo = downloader._download_media_entries(
                    mock.Mock(YoutubeDL=PhotoOnlyYDL),
                    "https://www.instagram.com/p/SINGLE1/",
                    "best",
                    work,
                    "dl_single",
                    None,
                    base,
                )
            self.assertEqual(res_photo["media_type"], "photo")
            self.assertEqual(res_photo["count"], 1)
            self.assertEqual(res_photo["file_paths"], ["DropTape/dl_single_01.jpg"])

            # 2) Carrossel misto (slide 1 = foto, slide 2 = vídeo)
            class MixedCarouselYDL:
                def __init__(self, opts):
                    self.opts = opts

                def __enter__(self):
                    return self

                def __exit__(self, *_args):
                    return False

                def extract_info(self, _url, download=False):
                    return {
                        "_type": "playlist",
                        "title": "Carrossel Misto",
                        "http_headers": {"Referer": "https://www.instagram.com/"},
                        "entries": [
                            {
                                "id": "slide1",
                                "formats": [],
                                "thumbnails": [{"url": "https://cdn.example/s1.jpg", "width": 1080, "height": 1080}],
                            },
                            {
                                "id": "slide2",
                                "formats": [{"url": "https://cdn.example/s2.mp4", "ext": "mp4"}],
                            },
                        ],
                    }

                def process_ie_result(self, _entry, download=True):
                    out_file = Path(self.opts["outtmpl"].replace("%(ext)s", "mp4"))
                    out_file.write_bytes(b"FAKECAROUSELVIDEO")

            with mock.patch("downloader.urllib.request.urlopen", return_value=fake_resp), mock.patch(
                "downloader.ensure_ios_compatible", side_effect=lambda p: p
            ):
                res_car = downloader._download_media_entries(
                    mock.Mock(YoutubeDL=MixedCarouselYDL),
                    "https://www.instagram.com/p/CAR1/",
                    "best",
                    work,
                    "dl_car",
                    None,
                    base,
                )
            self.assertEqual(res_car["media_type"], "carousel")
            self.assertEqual(res_car["count"], 2)
            self.assertEqual(
                res_car["file_paths"],
                ["DropTape/dl_car_01.jpg", "DropTape/dl_car_02.mp4"],
            )

    def test_facebook_photos_and_url_detection(self) -> None:
        self.assertTrue(downloader.is_facebook_url("https://fb.watch/abc123/"))
        self.assertTrue(downloader.is_facebook_photo_url("https://www.facebook.com/photo.php?fbid=123"))
        self.assertTrue(downloader.is_facebook_photo_url("https://www.facebook.com/share/p/123abc/"))

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            work = downloader.get_work_dir(base)

            def fake_urlopen(req, timeout=30):
                req_url = getattr(req, "full_url", "")
                cm = mock.MagicMock()
                if "scontent.fbcdn" in req_url:
                    cm.__enter__.return_value.read.return_value = b"IMGDATA"
                    cm.__enter__.return_value.headers = {"Content-Type": "image/jpeg"}
                else:
                    html_doc = (
                        '<html><head><meta property="og:image" '
                        'content="https://scontent.fbcdn.net/photo.jpg?a=1&amp;b=2"></head></html>'
                    )
                    cm.__enter__.return_value.read.return_value = html_doc.encode("utf-8")
                return cm

            with mock.patch("downloader.urllib.request.urlopen", side_effect=fake_urlopen) as u_mock:
                res_fb = downloader._download_og_image_fallback(
                    "https://www.facebook.com/photo.php?fbid=123",
                    work,
                    "dl_fb",
                    base,
                )
            self.assertIsNotNone(res_fb)
            assert res_fb is not None
            self.assertEqual(res_fb["media_type"], "photo")
            self.assertEqual(res_fb["file_paths"], ["DropTape/dl_fb_01.jpg"])
            second_req = u_mock.call_args_list[1][0][0]
            self.assertEqual(second_req.full_url, "https://scontent.fbcdn.net/photo.jpg?a=1&b=2")

    def test_build_callback_url_and_main_modes(self) -> None:
        url = downloader.build_callback_url(
            "BaixaTudo",
            {"status": "ok", "file_path": "DropTape/dl_123.mp4", "media_type": "video", "title": "Teste"},
        )
        parsed = urllib.parse.urlparse(url)
        self.assertEqual(parsed.scheme, "shortcuts")
        self.assertEqual(parsed.netloc, "run-shortcut")
        qs = urllib.parse.parse_qs(parsed.query)
        self.assertEqual(qs["name"], ["BaixaTudo"])
        payload = json.loads(qs["text"][0])
        self.assertEqual(payload["bt_cb"], "1")
        self.assertEqual(payload["file_path"], "DropTape/dl_123.mp4")

        buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, mock.patch(
            "downloader.install_or_update_dependencies", return_value="2026.12.01"
        ), redirect_stdout(buf):
            rc = downloader.main(
                ["--shortcut-name", "DropTape", "--mode", "update", "--base-dir", tmp, "--no-callback"]
            )
        self.assertEqual(rc, 0)
        last_line = buf.getvalue().strip().splitlines()[-1]
        out_json = json.loads(last_line)
        self.assertEqual(out_json["bt_cb"], "1")
        self.assertEqual(out_json["status"], "updated")

        err_buf = io.StringIO()
        with redirect_stdout(err_buf):
            rc_err = downloader.main(["--mode", "best", "--url-b64", "", "--no-callback"])
        self.assertEqual(rc_err, 1)
        err_json = json.loads(err_buf.getvalue().strip().splitlines()[-1])
        self.assertEqual(err_json["bt_cb"], "1")
        self.assertEqual(err_json["status"], "error")

    def test_instagram_shortcode_pk_and_share_resolution(self) -> None:
        self.assertEqual(
            downloader.extract_instagram_shortcode("https://www.instagram.com/reel/Chunk8-jurw/?igsh=1"),
            "Chunk8-jurw",
        )
        self.assertEqual(
            downloader.extract_instagram_shortcode("https://www.instagram.com/reels/Cop84x6u7CP/"),
            "Cop84x6u7CP",
        )
        self.assertEqual(
            downloader.extract_instagram_shortcode("https://www.instagram.com/marvelskies.fc/reel/CWqAgUZgCku/"),
            "CWqAgUZgCku",
        )
        self.assertEqual(
            downloader.extract_instagram_shortcode("https://www.instagram.com/p/BQ0eAlwhDrw/"),
            "BQ0eAlwhDrw",
        )
        self.assertEqual(
            downloader.extract_instagram_shortcode("https://www.instagram.com/tv/BkfuX9UB-eK/"),
            "BkfuX9UB-eK",
        )
        self.assertEqual(
            downloader.extract_instagram_shortcode(
                "https://www.instagram.com/accounts/login/?next=%2Freel%2FChunk8-jurw%2F"
            ),
            "Chunk8-jurw",
        )
        self.assertEqual(downloader.instagram_shortcode_to_pk("Chunk8-jurw"), "2913440072144448240")

        # Share link resolving directly to /reel/...
        mock_resp_direct = mock.MagicMock()
        mock_resp_direct.__enter__.return_value = mock_resp_direct
        mock_resp_direct.geturl.return_value = "https://www.instagram.com/reel/Chunk8-jurw/"
        mock_opener = mock.MagicMock()
        mock_opener.open.return_value = mock_resp_direct
        with mock.patch("downloader.urllib.request.build_opener", return_value=mock_opener):
            self.assertEqual(
                downloader.resolve_instagram_url("https://www.instagram.com/share/reel/abc123/"),
                "https://www.instagram.com/reel/Chunk8-jurw/",
            )

        # Share link redirecting to login with next=
        mock_resp_login = mock.MagicMock()
        mock_resp_login.__enter__.return_value = mock_resp_login
        mock_resp_login.geturl.return_value = (
            "https://www.instagram.com/accounts/login/?next=%2Freel%2FCop84x6u7CP%2F"
        )
        mock_opener.open.return_value = mock_resp_login
        with mock.patch("downloader.urllib.request.build_opener", return_value=mock_opener):
            self.assertEqual(
                downloader.resolve_instagram_url("https://www.instagram.com/share/xyz789/"),
                "https://www.instagram.com/reel/Cop84x6u7CP/",
            )

    def test_instagram_mobile_graphql_extraction_and_fallbacks(self) -> None:
        captured_requests: list = []

        class FakeCookie:
            def __init__(self, name: str, value: str) -> None:
                self.name = name
                self.value = value

        class FakeOpener:
            def __init__(self, *handlers):
                for h in handlers:
                    if hasattr(h, "cookiejar"):
                        h.cookiejar._cookies = {}
                        self._cj = h.cookiejar

            def open(self, req, timeout=20):
                captured_requests.append(req)
                cm = mock.MagicMock()
                if req.full_url == "https://www.instagram.com/":
                    cm.__enter__.return_value.read.return_value = (
                        b'<script>["LSD",[],{"token":"TEST_LSD_123"}]</script>'
                    )
                else:
                    body = json.dumps(
                        {
                            "data": {
                                "xig_polaris_media": {
                                    "if_not_gated_logged_out": {
                                        "__typename": "XIGPolarisVideoMedia",
                                        "user": {"username": "creator"},
                                        "video_versions": [{"url": "https://cdn.ig/v.mp4", "type": 101}],
                                    }
                                }
                            }
                        }
                    ).encode("utf-8")
                    cm.__enter__.return_value.read.return_value = body
                return cm

        def fake_build_opener(*handlers):
            return FakeOpener(*handlers)

        class FakeCookieJar:
            def __iter__(self):
                return iter([FakeCookie("csrftoken", "TEST_CSRF_456")])

        with mock.patch("downloader.http.cookiejar.CookieJar", FakeCookieJar), mock.patch(
            "downloader.urllib.request.build_opener", side_effect=fake_build_opener
        ), mock.patch(
            "downloader._get_instagram_graphql_doc_id", return_value="27130156389949648"
        ):
            fetched = downloader._fetch_instagram_graphql_product("https://www.instagram.com/reel/Chunk8-jurw/")

        self.assertIsNotNone(fetched)
        assert fetched is not None
        sc, product = fetched
        self.assertEqual(sc, "Chunk8-jurw")
        self.assertEqual(product["user"]["username"], "creator")
        self.assertEqual(len(captured_requests), 2)
        gql_req = captured_requests[1]
        self.assertEqual(gql_req.full_url, "https://www.instagram.com/api/graphql")
        self.assertEqual(gql_req.get_header("User-agent"), downloader.IOS_SAFARI_UA)
        self.assertEqual(gql_req.get_header("X-ig-app-id"), downloader.IG_WEB_APP_ID)
        self.assertEqual(gql_req.get_header("X-fb-lsd"), "TEST_LSD_123")
        self.assertEqual(gql_req.get_header("X-csrftoken"), "TEST_CSRF_456")

        # Pure-stdlib DASH + video_versions parser
        dash_xml = (
            '<MPD xmlns="urn:mpeg:dash:schema:mpd:2011"><Period>'
            '<AdaptationSet mimeType="video/mp4">'
            '<Representation id="v1" mimeType="video/mp4" codecs="avc1.64001E" width="720" height="1280" bandwidth="2000000">'
            '<BaseURL>https://cdn.ig/video.mp4</BaseURL>'
            '</Representation></AdaptationSet>'
            '<AdaptationSet mimeType="audio/mp4">'
            '<Representation id="a1" mimeType="audio/mp4" codecs="mp4a.40.5" bandwidth="128000">'
            '<BaseURL>https://cdn.ig/audio.m4a</BaseURL>'
            '</Representation></AdaptationSet>'
            '</Period></MPD>'
        )
        single_info = downloader._build_info_from_ig_product_fallback(
            {
                "user": {"username": "demo"},
                "video_versions": [{"url": "https://cdn.ig/prog.mp4", "type": 101}],
                "video_dash_manifest": dash_xml,
                "image_versions2": {"candidates": [{"url": "https://cdn.ig/t.jpg", "width": 720, "height": 1280}]},
            },
            "Chunk8-jurw",
        )
        self.assertEqual(single_info["title"], "Video by demo")
        self.assertEqual(len(single_info["formats"]), 3)
        self.assertTrue(any(f.get("format_id") == "dash-v1" and f.get("width") == 720 for f in single_info["formats"]))
        self.assertTrue(any(f.get("format_id") == "dash-a1" and f.get("vcodec") == "none" for f in single_info["formats"]))

        carousel_info = downloader._build_info_from_ig_product_fallback(
            {
                "user": {"username": "demo"},
                "carousel_media": [
                    {"image_versions2": {"candidates": [{"url": "https://cdn.ig/p1.jpg", "width": 1080, "height": 1080}]}},
                    {"video_versions": [{"url": "https://cdn.ig/v2.mp4", "type": 101}]},
                ],
            },
            "BQ0eAlwhDrw",
        )
        self.assertEqual(carousel_info["_type"], "playlist")
        self.assertEqual(len(carousel_info["entries"]), 2)
        self.assertEqual(carousel_info["entries"][0]["formats"], [])
        self.assertEqual(len(carousel_info["entries"][1]["formats"]), 1)

        # _download_with_fallbacks uses GraphQL proactively when curl_cffi is unavailable
        processed: list[dict] = []

        class ProcessOnlyYDL:
            def __init__(self, _opts):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def extract_info(self, _url, download=True):
                raise AssertionError("extract_info should not run when mobile GraphQL succeeds")

            def process_ie_result(self, info, download=True):
                processed.append(info)

        fake_product = {
            "user": {"username": "creator"},
            "video_versions": [{"url": "https://cdn.ig/v.mp4", "type": 101}],
        }
        base_opts = downloader.build_ytdlp_options("best", "/tmp/dl_gql.%(ext)s")
        with mock.patch("downloader._yt_dlp_can_impersonate", return_value=False), mock.patch(
            "downloader._fetch_instagram_graphql_product", return_value=("Chunk8-jurw", fake_product)
        ):
            info = downloader._download_with_fallbacks(
                mock.Mock(YoutubeDL=ProcessOnlyYDL),
                base_opts,
                "best",
                "https://www.instagram.com/reel/Chunk8-jurw/",
                None,
            )
        self.assertEqual(info["id"], "Chunk8-jurw")
        self.assertEqual(len(processed), 1)

        # _download_with_fallbacks falls back to GraphQL after empty media response when curl_cffi IS available
        processed.clear()

        class EmptyThenProcessYDL:
            def __init__(self, _opts):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def extract_info(self, _url, download=True):
                raise RuntimeError("ERROR: [Instagram] XYZ: Instagram sent an empty media response. rate-limit")

            def process_ie_result(self, info, download=True):
                processed.append(info)

        with mock.patch("downloader._yt_dlp_can_impersonate", return_value=True), mock.patch(
            "downloader._fetch_instagram_graphql_product", return_value=("XYZ", fake_product)
        ):
            info2 = downloader._download_with_fallbacks(
                mock.Mock(YoutubeDL=EmptyThenProcessYDL),
                base_opts,
                "best",
                "https://www.instagram.com/reel/XYZ/",
                None,
            )
        self.assertEqual(info2["id"], "XYZ")
        self.assertEqual(len(processed), 1)

        # _download_media_entries handles mixed photo+video carousel via mobile GraphQL when yt-dlp fails
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            work = downloader.get_work_dir(base)

            class FailingExtractCarouselYDL:
                def __init__(self, opts):
                    self.opts = opts

                def __enter__(self):
                    return self

                def __exit__(self, *_args):
                    return False

                def extract_info(self, _url, download=False):
                    raise RuntimeError("ERROR: [Instagram] CAR1: rate-limit reached or login required")

                def process_ie_result(self, _entry, download=True):
                    out_file = Path(self.opts["outtmpl"].replace("%(ext)s", "mp4"))
                    out_file.write_bytes(b"GQLVIDEO")

            fake_img_resp = mock.MagicMock()
            fake_img_resp.__enter__.return_value = fake_img_resp
            fake_img_resp.read.return_value = b"GQLIMG"
            fake_img_resp.headers = {"Content-Type": "image/jpeg"}

            mixed_product = {
                "user": {"username": "demo"},
                "carousel_media": [
                    {"image_versions2": {"candidates": [{"url": "https://cdn.ig/p1.jpg", "width": 1080, "height": 1080}]}},
                    {"video_versions": [{"url": "https://cdn.ig/v2.mp4", "type": 101}]},
                ],
            }
            with mock.patch("downloader._yt_dlp_can_impersonate", return_value=True), mock.patch(
                "downloader._fetch_instagram_graphql_product", return_value=("CAR1", mixed_product)
            ), mock.patch("downloader.urllib.request.urlopen", return_value=fake_img_resp), mock.patch(
                "downloader.ensure_ios_compatible", side_effect=lambda p: p
            ):
                res_car = downloader._download_media_entries(
                    mock.Mock(YoutubeDL=FailingExtractCarouselYDL),
                    "https://www.instagram.com/p/CAR1/",
                    "best",
                    work,
                    "dl_gqlcar",
                    None,
                    base,
                )
            self.assertEqual(res_car["media_type"], "carousel")
            self.assertEqual(res_car["count"], 2)
            self.assertEqual(res_car["file_paths"], ["DropTape/dl_gqlcar_01.jpg", "DropTape/dl_gqlcar_02.mp4"])

    def test_instagram_geoblock_oembed_detection(self) -> None:
        import urllib.error

        geo_body = (
            b'{"message":"geoblock_required","description":'
            b'"This account has set limits on who can see their profile and content."}'
        )
        http_err = urllib.error.HTTPError(
            url="https://www.instagram.com/api/v1/oembed/",
            code=400,
            msg="Bad Request",
            hdrs=None,  # type: ignore[arg-type]
            fp=io.BytesIO(geo_body),
        )
        mock_opener = mock.MagicMock()
        mock_opener.open.side_effect = http_err
        with mock.patch("downloader.urllib.request.build_opener", return_value=mock_opener):
            self.assertEqual(
                downloader._check_instagram_oembed_gating("https://www.instagram.com/reel/DhgTaw_zJ_0/"),
                "geoblock_required",
            )

        self.assertIsNone(downloader._check_instagram_oembed_gating("https://www.youtube.com/watch?v=abc"))

        class LoginFailYDL:
            def __init__(self, _opts):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def extract_info(self, _url, download=True):
                raise RuntimeError("ERROR: [Instagram] DhgTaw_zJ_0: Instagram sent an empty media response")

        base_opts = downloader.build_ytdlp_options("best", "/tmp/dl_geo.%(ext)s")
        with mock.patch("downloader._fetch_instagram_graphql_product", return_value=None), mock.patch(
            "downloader._check_instagram_oembed_gating", return_value="geoblock_required"
        ):
            with self.assertRaises(RuntimeError) as ctx:
                downloader._download_with_fallbacks(
                    mock.Mock(YoutubeDL=LoginFailYDL),
                    base_opts,
                    "best",
                    "https://www.instagram.com/reel/DhgTaw_zJ_0/",
                    None,
                    lang="pt",
                )
        msg = str(ctx.exception)
        self.assertIn("idade ou país", msg)
        self.assertIn("cookies.txt", msg)

    def test_translate_user_error_and_version_check(self) -> None:
        self.assertIn(
            "privado",
            downloader.translate_user_error(RuntimeError("Private video. Sign in if you've been granted access"), lang="pt").lower(),
        )
        self.assertIn(
            "private",
            downloader.translate_user_error(RuntimeError("This video is private"), lang="en").lower(),
        )
        self.assertIn(
            "conexão",
            downloader.translate_user_error(RuntimeError("<urlopen error [Errno 8] nodename nor servname provided>"), lang="pt").lower(),
        )
        self.assertIn(
            "connection",
            downloader.translate_user_error(RuntimeError("Operation timed out"), lang="en").lower(),
        )
        self.assertIn(
            "indisponível",
            downloader.translate_user_error(RuntimeError("Video unavailable"), lang="pt").lower(),
        )
        self.assertIn(
            "player",
            downloader.translate_user_error(RuntimeError("ERROR: Unable to extract signature"), lang="en").lower(),
        )
        self.assertIn(
            "cookies.txt",
            downloader.translate_user_error(RuntimeError("Use cookies.txt para continuar"), lang="en"),
        )

        # check_latest_shortcut_version: nova versão vs mesma versão vs erro de rede
        cm_newer = mock.MagicMock()
        cm_newer.__enter__.return_value.read.return_value = json.dumps({"tag_name": "v1.2.0"}).encode("utf-8")
        with mock.patch("downloader.urllib.request.urlopen", return_value=cm_newer):
            self.assertEqual(downloader.check_latest_shortcut_version("1.1.0"), "v1.2.0")

        cm_same = mock.MagicMock()
        cm_same.__enter__.return_value.read.return_value = json.dumps({"tag_name": "v1.1.0"}).encode("utf-8")
        with mock.patch("downloader.urllib.request.urlopen", return_value=cm_same):
            self.assertIsNone(downloader.check_latest_shortcut_version("1.1.0"))

        with mock.patch("downloader.urllib.request.urlopen", side_effect=OSError("offline")):
            self.assertIsNone(downloader.check_latest_shortcut_version("1.1.0"))

        # CLI em inglês com aviso de versão nova disponível
        buf_en = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, mock.patch(
            "downloader.install_or_update_dependencies", return_value="2026.12.15"
        ), mock.patch(
            "downloader.check_latest_shortcut_version", return_value="v1.2.0"
        ), redirect_stdout(buf_en):
            rc_en = downloader.main(
                ["--shortcut-name", "DropTape", "--lang", "en", "--mode", "update", "--base-dir", tmp, "--no-callback"]
            )
        self.assertEqual(rc_en, 0)
        out_en = json.loads(buf_en.getvalue().strip().splitlines()[-1])
        self.assertEqual(out_en["status"], "updated")
        self.assertIn("Engine updated successfully", out_en["message"])
        self.assertIn("v1.2.0", out_en["message"])


if __name__ == "__main__":
    unittest.main()
