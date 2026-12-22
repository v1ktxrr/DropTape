#!/usr/bin/env python3
"""DropTape Native Messaging Host for Chrome / Chromium browsers (macOS, Windows, Linux)."""

from __future__ import annotations

import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from typing import Any


def get_extra_paths(platform_name: str | None = None, env: dict[str, str] | None = None) -> list[str]:
    """Return common binary directories where yt-dlp, ffmpeg, and Python tools live per OS."""
    plat = platform_name or sys.platform
    e = env if env is not None else os.environ
    candidates: list[str] = []

    if plat == "darwin":
        candidates.extend(
            [
                "/opt/homebrew/bin",
                "/usr/local/bin",
                "/Library/Frameworks/Python.framework/Versions/3.12/bin",
                os.path.dirname(sys.executable),
                os.path.expanduser("~/.local/bin"),
            ]
        )
    elif plat == "win32":
        py_dir = os.path.dirname(sys.executable)
        if py_dir:
            candidates.extend([py_dir, os.path.join(py_dir, "Scripts")])
        local_app_data = e.get("LOCALAPPDATA", "")
        if local_app_data:
            candidates.append(os.path.join(local_app_data, "Microsoft", "WinGet", "Links"))
        user_profile = e.get("USERPROFILE", "")
        if user_profile:
            candidates.extend(
                [
                    os.path.join(user_profile, "scoop", "shims"),
                    os.path.join(user_profile, ".local", "bin"),
                    os.path.join(user_profile, ".droptape", "bin"),
                ]
            )
        program_data = e.get("ProgramData", "")
        if program_data:
            candidates.append(os.path.join(program_data, "chocolatey", "bin"))
        candidates.append(os.path.expanduser("~/.local/bin"))
    else:
        candidates.extend(
            [
                os.path.expanduser("~/.local/bin"),
                "/usr/local/bin",
                "/usr/bin",
                "/snap/bin",
                "/home/linuxbrew/.linuxbrew/bin",
                os.path.dirname(sys.executable),
            ]
        )

    deduped: list[str] = []
    seen: set[str] = set()
    for path in candidates:
        if path and path not in seen:
            seen.add(path)
            deduped.append(path)
    return deduped


def configure_runtime_path() -> None:
    """Ensure Chrome's minimal PATH still finds package-manager and user binaries."""
    extra = get_extra_paths()
    current_parts = [p for p in os.environ.get("PATH", "").split(os.pathsep) if p]
    merged: list[str] = []
    seen: set[str] = set()
    for part in extra + current_parts:
        if part not in seen:
            seen.add(part)
            merged.append(part)
    os.environ["PATH"] = os.pathsep.join(merged)


configure_runtime_path()


def configure_stdio_binary() -> None:
    """Force binary mode on Windows stdin/stdout so 4-byte framing is not corrupted by CRLF."""
    if sys.platform != "win32":
        return
    try:
        import msvcrt

        msvcrt.setmode(sys.stdin.fileno(), os.O_BINARY)
        msvcrt.setmode(sys.stdout.fileno(), os.O_BINARY)
    except (AttributeError, OSError, ValueError):
        pass


def _subprocess_kwargs() -> dict[str, Any]:
    if sys.platform == "win32":
        return {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}
    return {}


def _child_env() -> dict[str, str]:
    return {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}


def expand_user_path(path_str: str | None, default: str = "~/Downloads") -> str:
    return os.path.normpath(os.path.expanduser(path_str or default))

STDOUT_LOCK = threading.Lock()
PROCESSES_LOCK = threading.Lock()
ACTIVE_PROCESSES: dict[str, subprocess.Popen[str]] = {}
CANCELLED_IDS: set[str] = set()

PRESET_ARGS: dict[str, list[str]] = {
    "max": [
        "-f",
        "bv*[vcodec^=avc1]+ba[acodec^=mp4a]/bv*[vcodec^=hvc1]+ba[acodec^=mp4a]/bv*[vcodec^=hev1]+ba[acodec^=mp4a]/bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b",
        "--merge-output-format",
        "mp4",
    ],
    "edit_1080": [
        "-f",
        "bv*[height<=1080][vcodec^=avc1]+ba[acodec^=mp4a]/bv*[height<=1080][ext=mp4]+ba[ext=m4a]/bv*[height<=1080]+ba/b[height<=1080]/bv*+ba/b",
        "--merge-output-format",
        "mp4",
    ],
    "720": [
        "-f",
        "bv*[height<=720][vcodec^=avc1]+ba[acodec^=mp4a]/bv*[height<=720]+ba/b[height<=720]/b",
        "--merge-output-format",
        "mp4",
    ],
    "audio_mp3": ["-x", "--audio-format", "mp3", "--audio-quality", "0"],
    "audio_m4a": ["-x", "--audio-format", "m4a", "--audio-quality", "0"],
}

PROGRESS_TEMPLATE = (
    "download:DROPTAPE_PROG|%(progress._percent_str)s|%(progress._speed_str)s|"
    "%(progress._eta_str)s|%(progress._total_bytes_estimate_str)s|%(progress.status)s"
)

YOUTUBE_HOSTS = ("youtube.com", "youtu.be", "youtube-nocookie.com")
YOUTUBE_FALLBACK_EXTRACTOR_ARGS = "youtube:player_client=web_embedded,mweb"
AUTH_OR_BOT_ERROR_PATTERNS = (
    "sign in to confirm",
    "not a bot",
    "use --cookies",
    "cookies-from-browser",
    "login_required",
    "login required",
    "sign in to view",
    "confirm your age",
    "private video",
    "members-only",
    "members only",
)


def is_valid_http_url(url: Any) -> bool:
    if not isinstance(url, str):
        return False
    return bool(re.match(r"^https?://\S+", url.strip(), re.IGNORECASE))


def is_youtube_url(url: Any) -> bool:
    if not isinstance(url, str) or not url.strip():
        return False
    try:
        hostname = (urllib.parse.urlparse(url.strip()).hostname or "").lower()
    except ValueError:
        return False
    if not hostname:
        return False
    return any(hostname == host or hostname.endswith("." + host) for host in YOUTUBE_HOSTS)


def is_format_unavailable_error(error_text: str | None) -> bool:
    return "requested format is not available" in (error_text or "").lower()


def is_auth_or_bot_error(error_text: str | None) -> bool:
    lowered = (error_text or "").lower()
    return any(pattern in lowered for pattern in AUTH_OR_BOT_ERROR_PATTERNS)


def find_yt_dlp() -> str | None:
    return shutil.which("yt-dlp")


def find_ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def find_ffprobe() -> str | None:
    return shutil.which("ffprobe")


COMPATIBLE_VIDEO_CODECS = {"h264", "hevc"}
COMPATIBLE_AUDIO_CODECS = {"aac", "alac", "mp3", "ac3", "eac3"}
AUDIO_ONLY_PRESETS = {"audio_mp3", "audio_m4a"}


def probe_media_streams(filepath: str, ffprobe_bin: str) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    proc = subprocess.run(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type,codec_name,codec_tag_string:stream_disposition=attached_pic",
            "-of",
            "json",
            filepath,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=_child_env(),
        timeout=15,
        **_subprocess_kwargs(),
    )
    if proc.returncode != 0:
        return None, None
    data = json.loads(proc.stdout or "{}")
    video_stream = None
    audio_stream = None
    for stream in data.get("streams") or []:
        stype = stream.get("codec_type")
        if stype == "video" and video_stream is None:
            disp = stream.get("disposition") or {}
            if disp.get("attached_pic") == 1:
                continue
            video_stream = stream
        elif stype == "audio" and audio_stream is None:
            audio_stream = stream
    return video_stream, audio_stream


def build_compat_ffmpeg_command(
    ffmpeg_bin: str,
    filepath: str,
    target_path: str,
    tmp_path: str,
    video_stream: dict[str, Any] | None,
    audio_stream: dict[str, Any] | None,
) -> list[str] | None:
    ext = os.path.splitext(filepath)[1].lower()
    needs_container = ext not in (".mp4", ".mov")

    vcodec = (video_stream or {}).get("codec_name", "").lower()
    vtag = (video_stream or {}).get("codec_tag_string", "").lower()
    acodec = (audio_stream or {}).get("codec_name", "").lower()

    needs_video_transcode = bool(video_stream) and vcodec not in COMPATIBLE_VIDEO_CODECS
    needs_hevc_tag = bool(video_stream) and vcodec == "hevc" and vtag != "hvc1"
    needs_audio_transcode = bool(audio_stream) and acodec not in COMPATIBLE_AUDIO_CODECS

    if not (needs_container or needs_video_transcode or needs_hevc_tag or needs_audio_transcode):
        return None

    cmd = [
        ffmpeg_bin,
        "-y",
        "-v",
        "error",
        "-i",
        filepath,
        "-map",
        "0:v:0?",
        "-map",
        "0:a:0?",
    ]

    if video_stream:
        if needs_video_transcode:
            cmd.extend(
                [
                    "-c:v",
                    "libx264",
                    "-preset",
                    "fast",
                    "-crf",
                    "18",
                    "-pix_fmt",
                    "yuv420p",
                    "-vf",
                    "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                ]
            )
        else:
            cmd.extend(["-c:v", "copy"])
            if vcodec == "hevc":
                cmd.extend(["-tag:v", "hvc1"])

    if audio_stream:
        if needs_audio_transcode:
            cmd.extend(["-c:a", "aac", "-b:a", "192k"])
        else:
            cmd.extend(["-c:a", "copy"])

    cmd.extend(["-movflags", "+faststart", tmp_path])
    return cmd


def ensure_quicktime_compatible(dl_id: str, filepath: str, preset: str) -> tuple[str, bool]:
    """Re-encode or remux incompatible video/audio codecs (e.g. VP9/AV1/Opus in MP4) for macOS QuickTime."""
    if preset in AUDIO_ONLY_PRESETS or not filepath or not os.path.exists(filepath):
        return filepath, False

    ffmpeg_bin = find_ffmpeg()
    ffprobe_bin = find_ffprobe()
    if not ffmpeg_bin or not ffprobe_bin:
        return filepath, False

    try:
        video_stream, audio_stream = probe_media_streams(filepath, ffprobe_bin)
    except Exception:
        return filepath, False

    if not video_stream:
        return filepath, False

    base, _ = os.path.splitext(filepath)
    target_path = f"{base}.mp4"
    tmp_path = f"{base}.droptape_compat.mp4"
    cmd = build_compat_ffmpeg_command(
        ffmpeg_bin=ffmpeg_bin,
        filepath=filepath,
        target_path=target_path,
        tmp_path=tmp_path,
        video_stream=video_stream,
        audio_stream=audio_stream,
    )
    if not cmd:
        return filepath, False

    send_message(
        {
            "type": "progress",
            "id": dl_id,
            "percent": 99.0,
            "speed": "",
            "eta": "",
            "size": "",
            "stage": "merging",
        }
    )

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=_child_env(),
        **_subprocess_kwargs(),
    )
    with PROCESSES_LOCK:
        ACTIVE_PROCESSES[dl_id] = proc

    _, _ = proc.communicate()
    return_code = proc.returncode

    with PROCESSES_LOCK:
        ACTIVE_PROCESSES.pop(dl_id, None)
        was_cancelled = dl_id in CANCELLED_IDS
        CANCELLED_IDS.discard(dl_id)

    if was_cancelled:
        cleanup_file(tmp_path)
        return filepath, True

    if return_code == 0 and os.path.exists(tmp_path) and os.path.getsize(tmp_path) > 0:
        os.replace(tmp_path, target_path)
        if target_path != filepath:
            cleanup_file(filepath)
        return target_path, False

    cleanup_file(tmp_path)
    return filepath, False


def read_message() -> dict[str, Any] | None:
    raw_len = sys.stdin.buffer.read(4)
    if not raw_len or len(raw_len) < 4:
        return None
    msg_len = struct.unpack("<I", raw_len)[0]
    if msg_len == 0 or msg_len > 32 * 1024 * 1024:
        return None
    raw_msg = sys.stdin.buffer.read(msg_len)
    if len(raw_msg) < msg_len:
        return None
    return json.loads(raw_msg.decode("utf-8"))


def send_message(payload: dict[str, Any]) -> None:
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    frame = struct.pack("<I", len(encoded)) + encoded
    with STDOUT_LOCK:
        sys.stdout.buffer.write(frame)
        sys.stdout.buffer.flush()


def write_temp_cookies(cookies_text: str | None) -> str | None:
    if not cookies_text or not cookies_text.strip():
        return None
    fd, path = tempfile.mkstemp(prefix="droptape_cookies_", suffix=".txt")
    try:
        if sys.platform != "win32":
            os.chmod(path, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(cookies_text)
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        if os.path.exists(path):
            os.unlink(path)
        raise
    return path


def cleanup_file(path: str | None) -> None:
    if path and os.path.exists(path):
        try:
            os.unlink(path)
        except OSError:
            pass


def build_common_args(
    url: str = "",
    referer: str | None = None,
    user_agent: str | None = None,
    cookies_path: str | None = None,
    extractor_args: str | None = None,
) -> list[str]:
    args: list[str] = ["--no-update", "--no-playlist", "--no-warnings"]
    clean_url = url.strip().rstrip("/")
    clean_ref = referer.strip().rstrip("/") if isinstance(referer, str) else ""
    if clean_ref and is_valid_http_url(clean_ref) and clean_ref != clean_url:
        args.extend(["--referer", referer.strip()])
        if user_agent and isinstance(user_agent, str) and user_agent.strip():
            args.extend(["--user-agent", user_agent.strip()])
    if cookies_path:
        args.extend(["--cookies", cookies_path])
    if extractor_args and isinstance(extractor_args, str) and extractor_args.strip():
        args.extend(["--extractor-args", extractor_args.strip()])
    return args


def build_download_command(
    yt_dlp_bin: str,
    url: str,
    preset: str,
    output_dir: str,
    referer: str | None = None,
    user_agent: str | None = None,
    cookies_path: str | None = None,
    extractor_args: str | None = None,
) -> list[str]:
    preset_flags = PRESET_ARGS.get(preset, PRESET_ARGS["max"])
    expanded_dir = expand_user_path(output_dir)
    return [
        yt_dlp_bin,
        *build_common_args(
            url=url,
            referer=referer,
            user_agent=user_agent,
            cookies_path=cookies_path,
            extractor_args=extractor_args,
        ),
        *preset_flags,
        "--force-overwrites",
        "--newline",
        "--progress",
        "--progress-template",
        PROGRESS_TEMPLATE,
        "--print",
        "after_move:DROPTAPE_FILE|%(filepath)s",
        "-P",
        expanded_dir,
        "-o",
        "%(title).180B [%(id)s].%(ext)s",
        url.strip(),
    ]


def parse_percent(raw_percent: str) -> float | None:
    cleaned = raw_percent.strip().replace("%", "")
    if not cleaned or cleaned == "N/A":
        return None
    try:
        return max(0.0, min(100.0, float(cleaned)))
    except ValueError:
        return None


def handle_ping(msg: dict[str, Any]) -> None:
    req_id = msg.get("id")
    yt_dlp_bin = find_yt_dlp()
    ffmpeg_bin = find_ffmpeg()
    version = None
    if yt_dlp_bin:
        try:
            version = subprocess.check_output(
                [yt_dlp_bin, "--no-update", "--version"],
                text=True,
                encoding="utf-8",
                errors="replace",
                env=_child_env(),
                stderr=subprocess.DEVNULL,
                timeout=8,
                **_subprocess_kwargs(),
            ).strip()
        except Exception:
            version = None

    send_message(
        {
            "type": "pong",
            "id": req_id,
            "yt_dlp_available": bool(yt_dlp_bin),
            "yt_dlp_version": version,
            "yt_dlp_path": yt_dlp_bin,
            "ffmpeg_available": bool(ffmpeg_bin),
            "default_dir": expand_user_path("~/Downloads"),
            "platform": sys.platform,
        }
    )


def _run_probe_once(
    yt_dlp_bin: str,
    url: str,
    referer: str | None = None,
    user_agent: str | None = None,
    cookies_path: str | None = None,
    extractor_args: str | None = None,
    timeout: int = 30,
) -> tuple[int, str, str]:
    cmd = [
        yt_dlp_bin,
        *build_common_args(
            url=url,
            referer=referer,
            user_agent=user_agent,
            cookies_path=cookies_path,
            extractor_args=extractor_args,
        ),
        "--dump-single-json",
        "--skip-download",
        url.strip(),
    ]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=_child_env(),
        timeout=timeout,
        **_subprocess_kwargs(),
    )
    if proc.returncode != 0:
        err_lines = [ln.strip() for ln in proc.stderr.splitlines() if ln.strip()]
        err_msg = err_lines[-1] if err_lines else "Falha ao analisar a URL."
        return proc.returncode, "", err_msg
    return 0, proc.stdout, ""


def handle_probe(msg: dict[str, Any]) -> None:
    req_id = msg.get("id")
    url = msg.get("url", "")
    if not is_valid_http_url(url):
        send_message({"type": "probe_result", "id": req_id, "ok": False, "error": "URL inválida."})
        return

    yt_dlp_bin = find_yt_dlp()
    if not yt_dlp_bin:
        send_message(
            {
                "type": "probe_result",
                "id": req_id,
                "ok": False,
                "error": "yt-dlp não encontrado no PATH.",
            }
        )
        return

    cookies_path = None
    defer_bot_fallback = bool(msg.get("deferBotFallback"))
    referer = msg.get("referer")
    user_agent = msg.get("userAgent")
    try:
        cookies_path = write_temp_cookies(msg.get("cookies"))
        rc, stdout, err_msg = _run_probe_once(
            yt_dlp_bin=yt_dlp_bin,
            url=url,
            referer=referer,
            user_agent=user_agent,
            cookies_path=cookies_path,
        )

        # Fallback A: retry without cookies when authenticated formats break selection
        if rc != 0 and cookies_path and is_format_unavailable_error(err_msg):
            rc, stdout, err_msg = _run_probe_once(
                yt_dlp_bin=yt_dlp_bin,
                url=url,
                referer=referer,
                user_agent=user_agent,
                cookies_path=None,
            )

        # Fallback B: YouTube embedded/mweb clients without cookies for anti-bot/format errors
        if (
            rc != 0
            and is_youtube_url(url)
            and (is_auth_or_bot_error(err_msg) or is_format_unavailable_error(err_msg))
            and (cookies_path is not None or not defer_bot_fallback)
        ):
            primary_err = err_msg
            rc, stdout, fallback_err = _run_probe_once(
                yt_dlp_bin=yt_dlp_bin,
                url=url,
                referer=referer,
                user_agent=user_agent,
                cookies_path=None,
                extractor_args=YOUTUBE_FALLBACK_EXTRACTOR_ARGS,
            )
            if rc != 0:
                err_msg = primary_err or fallback_err

        if rc != 0:
            send_message({"type": "probe_result", "id": req_id, "ok": False, "error": err_msg})
            return

        info = json.loads(stdout)
        formats = info.get("formats") or []
        heights = sorted(
            {
                int(f["height"])
                for f in formats
                if isinstance(f.get("height"), (int, float))
                and f.get("height", 0) > 0
                and f.get("vcodec") not in (None, "none")
            },
            reverse=True,
        )
        send_message(
            {
                "type": "probe_result",
                "id": req_id,
                "ok": True,
                "title": info.get("title") or info.get("fulltitle") or "Vídeo sem título",
                "uploader": info.get("uploader") or info.get("channel") or "",
                "duration": info.get("duration"),
                "thumbnail": info.get("thumbnail") or "",
                "extractor": info.get("extractor_key") or info.get("extractor") or "",
                "resolutions": heights,
            }
        )
    except subprocess.TimeoutExpired:
        send_message(
            {
                "type": "probe_result",
                "id": req_id,
                "ok": False,
                "error": "Tempo limite excedido ao analisar a página.",
            }
        )
    except Exception as exc:
        send_message({"type": "probe_result", "id": req_id, "ok": False, "error": str(exc)})
    finally:
        cleanup_file(cookies_path)


def _run_yt_dlp_download(dl_id: str, cmd: list[str]) -> tuple[int, str, str, bool]:
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=_child_env(),
        bufsize=1,
        **_subprocess_kwargs(),
    )
    with PROCESSES_LOCK:
        ACTIVE_PROCESSES[dl_id] = proc

    final_filepath = ""
    last_error_line = ""
    last_emit = 0.0

    assert proc.stdout is not None
    for raw_line in proc.stdout:
        line = raw_line.strip()
        if not line:
            continue

        if line.startswith("DROPTAPE_FILE|"):
            final_filepath = line.split("|", 1)[1].strip()
            continue

        if line.startswith("DROPTAPE_PROG|"):
            parts = line.split("|")
            if len(parts) >= 6:
                now = time.monotonic()
                pct = parse_percent(parts[1])
                if now - last_emit >= 0.2 or (pct is not None and pct >= 99.9):
                    last_emit = now
                    send_message(
                        {
                            "type": "progress",
                            "id": dl_id,
                            "percent": pct if pct is not None else 0.0,
                            "speed": "" if parts[2].strip() == "N/A" else parts[2].strip(),
                            "eta": "" if parts[3].strip() == "N/A" else parts[3].strip(),
                            "size": "" if parts[4].strip() == "N/A" else parts[4].strip(),
                            "stage": "downloading",
                        }
                    )
            continue

        if line.startswith("[Merger]") or line.startswith("[ExtractAudio]") or line.startswith("[Fixup"):
            send_message(
                {
                    "type": "progress",
                    "id": dl_id,
                    "percent": 99.0,
                    "speed": "",
                    "eta": "",
                    "size": "",
                    "stage": "merging",
                }
            )
            continue

        if "ERROR:" in line:
            last_error_line = line.split("ERROR:", 1)[1].strip()
        else:
            last_error_line = line

    return_code = proc.wait()

    with PROCESSES_LOCK:
        ACTIVE_PROCESSES.pop(dl_id, None)
        was_cancelled = dl_id in CANCELLED_IDS
        CANCELLED_IDS.discard(dl_id)

    return return_code, final_filepath, last_error_line, was_cancelled


def handle_download(msg: dict[str, Any]) -> None:
    dl_id = str(msg.get("id") or "")
    url = msg.get("url", "")
    if not dl_id or not is_valid_http_url(url):
        send_message({"type": "error", "id": dl_id, "error": "URL inválida para download."})
        return

    yt_dlp_bin = find_yt_dlp()
    if not yt_dlp_bin:
        send_message({"type": "error", "id": dl_id, "error": "yt-dlp não encontrado no sistema."})
        return

    output_dir = expand_user_path(str(msg.get("outputDir") or "~/Downloads"))
    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError as exc:
        send_message(
            {"type": "error", "id": dl_id, "error": f"Não foi possível acessar a pasta: {exc}"}
        )
        return

    preset = str(msg.get("preset") or "max")
    defer_bot_fallback = bool(msg.get("deferBotFallback"))
    cookies_path = None

    try:
        cookies_path = write_temp_cookies(msg.get("cookies"))
        cmd = build_download_command(
            yt_dlp_bin=yt_dlp_bin,
            url=url,
            preset=preset,
            output_dir=output_dir,
            referer=msg.get("referer"),
            user_agent=msg.get("userAgent"),
            cookies_path=cookies_path,
        )

        send_message(
            {
                "type": "progress",
                "id": dl_id,
                "percent": 0.0,
                "speed": "",
                "eta": "",
                "size": "",
                "stage": "starting",
            }
        )

        return_code, final_filepath, last_error_line, was_cancelled = _run_yt_dlp_download(dl_id, cmd)

        # Fallback A: retry without cookies when authenticated formats break selection
        if (
            return_code != 0
            and not was_cancelled
            and cookies_path
            and is_format_unavailable_error(last_error_line)
        ):
            send_message(
                {
                    "type": "progress",
                    "id": dl_id,
                    "percent": 0.0,
                    "speed": "",
                    "eta": "",
                    "size": "",
                    "stage": "starting",
                }
            )
            retry_cmd = build_download_command(
                yt_dlp_bin=yt_dlp_bin,
                url=url,
                preset=preset,
                output_dir=output_dir,
                referer=msg.get("referer"),
                user_agent=msg.get("userAgent"),
                cookies_path=None,
            )
            return_code, final_filepath, last_error_line, was_cancelled = _run_yt_dlp_download(
                dl_id, retry_cmd
            )

        # Fallback B: YouTube embedded/mweb clients without cookies for anti-bot/format errors
        if (
            return_code != 0
            and not was_cancelled
            and is_youtube_url(url)
            and (is_auth_or_bot_error(last_error_line) or is_format_unavailable_error(last_error_line))
            and (cookies_path is not None or not defer_bot_fallback)
        ):
            primary_error = last_error_line
            send_message(
                {
                    "type": "progress",
                    "id": dl_id,
                    "percent": 0.0,
                    "speed": "",
                    "eta": "",
                    "size": "",
                    "stage": "starting",
                }
            )
            yt_retry_cmd = build_download_command(
                yt_dlp_bin=yt_dlp_bin,
                url=url,
                preset=preset,
                output_dir=output_dir,
                referer=msg.get("referer"),
                user_agent=msg.get("userAgent"),
                cookies_path=None,
                extractor_args=YOUTUBE_FALLBACK_EXTRACTOR_ARGS,
            )
            return_code, final_filepath, fallback_error, was_cancelled = _run_yt_dlp_download(
                dl_id, yt_retry_cmd
            )
            if return_code != 0 and not was_cancelled:
                last_error_line = primary_error or fallback_error
            else:
                last_error_line = fallback_error

        if was_cancelled:
            send_message({"type": "cancelled", "id": dl_id})
            return

        if return_code != 0:
            send_message(
                {
                    "type": "error",
                    "id": dl_id,
                    "error": last_error_line or f"yt-dlp encerrou com código {return_code}.",
                }
            )
            return

        final_filepath, compat_cancelled = ensure_quicktime_compatible(dl_id, final_filepath, preset)
        if compat_cancelled:
            send_message({"type": "cancelled", "id": dl_id})
            return

        filesize = os.path.getsize(final_filepath) if final_filepath and os.path.exists(final_filepath) else None
        send_message(
            {
                "type": "done",
                "id": dl_id,
                "filepath": final_filepath,
                "filesize": filesize,
            }
        )
    except Exception as exc:
        send_message({"type": "error", "id": dl_id, "error": str(exc)})
    finally:
        with PROCESSES_LOCK:
            ACTIVE_PROCESSES.pop(dl_id, None)
            CANCELLED_IDS.discard(dl_id)
        cleanup_file(cookies_path)


def handle_cancel(msg: dict[str, Any]) -> None:
    dl_id = str(msg.get("id") or "")
    if not dl_id:
        return
    with PROCESSES_LOCK:
        proc = ACTIVE_PROCESSES.get(dl_id)
        if proc and proc.poll() is None:
            CANCELLED_IDS.add(dl_id)
            proc.terminate()
            return
    send_message({"type": "cancelled", "id": dl_id})


def build_reveal_command(filepath: str, platform_name: str | None = None) -> list[str]:
    """Build the OS-specific command to reveal a downloaded file in the system file manager."""
    plat = platform_name or sys.platform
    if plat == "darwin":
        return ["open", "-R", filepath]
    if plat == "win32":
        return ["explorer", "/select,", os.path.normpath(filepath)]
    parent = os.path.dirname(os.path.abspath(filepath)) or filepath
    return ["xdg-open", parent]


def build_open_folder_command(dirpath: str, platform_name: str | None = None) -> list[str]:
    """Build the OS-specific command to open a directory in the system file manager."""
    plat = platform_name or sys.platform
    if plat == "darwin":
        return ["open", dirpath]
    if plat == "win32":
        return ["explorer", os.path.normpath(dirpath)]
    return ["xdg-open", dirpath]


def handle_reveal(msg: dict[str, Any]) -> None:
    filepath = msg.get("filepath")
    if isinstance(filepath, str) and filepath and os.path.exists(filepath):
        try:
            subprocess.Popen(
                build_reveal_command(filepath),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            send_message({"type": "ok", "id": msg.get("id")})
        except OSError as exc:
            send_message(
                {"type": "error", "id": msg.get("id"), "error": f"Falha ao abrir gerenciador de arquivos: {exc}"}
            )
    else:
        send_message({"type": "error", "id": msg.get("id"), "error": "Arquivo não encontrado no disco."})


def handle_open_folder(msg: dict[str, Any]) -> None:
    dirpath = expand_user_path(str(msg.get("path") or "~/Downloads"))
    if os.path.isdir(dirpath):
        try:
            subprocess.Popen(
                build_open_folder_command(dirpath),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            send_message({"type": "ok", "id": msg.get("id")})
        except OSError as exc:
            send_message(
                {"type": "error", "id": msg.get("id"), "error": f"Falha ao abrir pasta: {exc}"}
            )
    else:
        send_message({"type": "error", "id": msg.get("id"), "error": "Pasta não encontrada."})


def dispatch(msg: dict[str, Any]) -> None:
    action = msg.get("action")
    if action == "ping":
        handle_ping(msg)
    elif action == "probe":
        threading.Thread(target=handle_probe, args=(msg,), daemon=True).start()
    elif action == "download":
        threading.Thread(target=handle_download, args=(msg,), daemon=True).start()
    elif action == "cancel":
        handle_cancel(msg)
    elif action == "reveal":
        handle_reveal(msg)
    elif action == "open_folder":
        handle_open_folder(msg)
    else:
        send_message({"type": "error", "id": msg.get("id"), "error": f"Ação desconhecida: {action}"})


def main() -> None:
    configure_stdio_binary()
    while True:
        try:
            msg = read_message()
            if msg is None:
                break
            dispatch(msg)
        except Exception as exc:
            send_message({"type": "error", "error": f"Erro interno no host: {exc}"})


if __name__ == "__main__":
    main()
