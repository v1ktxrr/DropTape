"""Motor de download universal para o atalho DropTape no iPhone (a-Shell mini)."""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import importlib
import importlib.util
import json
import os
import re
import shutil
import site
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

WORK_SUBDIR = "DropTape"
DEPS_MARKER_NAME = ".deps_ok"
DEPENDENCIES = ["yt-dlp", "yt-dlp-ejs", "yt-dlp-apple-webkit-jsi", "mutagen", "certifi"]
VIDEO_MODES = {"best", "1080p", "720p"}
AUDIO_MODES = {"m4a", "mp3"}
COMPATIBLE_VIDEO_CODECS = {"h264", "hevc"}
COMPATIBLE_AUDIO_CODECS = {"aac", "alac", "mp3"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif"}
MAX_ERROR_CHARS = 350

H264_ENCODER_FLAGS: list[tuple[str, list[str]]] = [
    (
        "h264_videotoolbox",
        [
            "-c:v",
            "h264_videotoolbox",
            "-b:v",
            "6M",
            "-pix_fmt",
            "yuv420p",
            "-vf",
            "scale=trunc(iw/2)*2:trunc(ih/2)*2",
        ],
    ),
    (
        "libx264",
        [
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "veryfast",
            "-crf",
            "22",
            "-vf",
            "scale=trunc(iw/2)*2:trunc(ih/2)*2",
        ],
    ),
    (
        "libopenh264",
        [
            "-c:v",
            "libopenh264",
            "-b:v",
            "6M",
            "-pix_fmt",
            "yuv420p",
            "-vf",
            "scale=trunc(iw/2)*2:trunc(ih/2)*2",
        ],
    ),
]


def get_work_dir(base_dir: Path | None = None) -> Path:
    """Retorna e garante a existência da pasta de trabalho relativa ao container do a-Shell mini."""
    root = Path(base_dir) if base_dir is not None else Path.cwd()
    work_dir = root / WORK_SUBDIR
    work_dir.mkdir(parents=True, exist_ok=True)
    return work_dir


def decode_url(
    url: str | None = None,
    url_b64: str | None = None,
    url_enc: str | None = None,
) -> str:
    """Decodifica a URL recebida (percent-encoded, base64 ou texto puro) e extrai HTTP(S)."""
    raw = ""
    if url_enc is not None and url_enc.strip():
        raw = urllib.parse.unquote(url_enc.strip()).strip()
    elif url_b64 is not None and url_b64.strip():
        compact = "".join(url_b64.strip().split())
        padding = "=" * (-len(compact) % 4)
        try:
            raw = base64.b64decode(compact + padding).decode("utf-8").strip()
        except Exception as exc:
            raise ValueError("URL recebida pelo atalho está inválida.") from exc
    elif url is not None:
        raw = url.strip()

    match = re.search(r"https?://\S+", raw, re.IGNORECASE) if raw else None
    if match:
        return match.group(0)

    preview = " ".join(raw.split())[:60]
    if preview:
        raise ValueError(f"Nenhum link HTTP/HTTPS válido foi encontrado (recebido: {preview}).")
    raise ValueError("Nenhum link HTTP/HTTPS válido foi encontrado.")


def cleanup_downloads(work_dir: Path, keep_prefix: str | None = None) -> None:
    """Remove arquivos e subpastas temporárias prefixadas com dl_ dentro de work_dir."""
    if not work_dir.exists():
        return
    for entry in work_dir.iterdir():
        if not entry.name.startswith("dl_"):
            continue
        if keep_prefix and entry.name.startswith(keep_prefix):
            continue
        if entry.is_dir():
            shutil.rmtree(entry, ignore_errors=True)
        else:
            entry.unlink(missing_ok=True)


def mark_deps_ready(work_dir: Path, version: str) -> Path:
    """Grava o marcador de dependências prontas dentro do container compartilhado."""
    work_dir.mkdir(parents=True, exist_ok=True)
    marker = work_dir / DEPS_MARKER_NAME
    marker.write_text(f"{version}\n", encoding="utf-8")
    return marker


def clear_deps_marker(work_dir: Path) -> None:
    """Remove o marcador de dependências para forçar reinstalação na próxima execução."""
    (work_dir / DEPS_MARKER_NAME).unlink(missing_ok=True)


def refresh_site_packages() -> None:
    """Garante que diretórios site-packages criados em tempo de execução estejam no sys.path."""
    candidates: list[Path] = []
    try:
        user_site = site.getusersitepackages()
        if user_site:
            candidates.append(Path(user_site))
    except Exception:
        pass

    try:
        for sp in site.getsitepackages():
            candidates.append(Path(sp))
    except Exception:
        pass

    lib_dir = Path.home() / "Library" / "lib"
    if lib_dir.is_dir():
        for py_dir in sorted(lib_dir.glob("python*")):
            candidates.append(py_dir / "site-packages")

    existing_sys_paths = {os.path.abspath(p) for p in sys.path if p}
    for cand in candidates:
        if not cand.is_dir():
            continue
        resolved = os.path.abspath(str(cand))
        if resolved not in existing_sys_paths:
            site.addsitedir(resolved)
            existing_sys_paths.add(resolved)

    importlib.invalidate_caches()


def _import_yt_dlp() -> Any:
    refresh_site_packages()
    if "yt_dlp" in sys.modules:
        return importlib.reload(sys.modules["yt_dlp"])
    return importlib.import_module("yt_dlp")


def install_or_update_dependencies() -> str:
    """Instala ou atualiza yt-dlp, plugins WebKit/JS, mutagen e certifi via pip."""
    pip_args = [
        "install",
        "--upgrade",
        "--only-binary=:all:",
        "--no-warn-script-location",
        "--disable-pip-version-check",
        *DEPENDENCIES,
    ]
    commands: list[list[str]] = []
    pip_bin = shutil.which("pip")
    if pip_bin:
        commands.append([pip_bin, *pip_args])
    commands.append([sys.executable, "-m", "pip", *pip_args])

    last_error = ""
    installed = False
    for cmd in commands:
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        except OSError as exc:
            last_error = str(exc)
            continue
        if proc.returncode == 0:
            installed = True
            break
        last_error = (proc.stderr or proc.stdout or "").strip()

    if not installed:
        raise RuntimeError(f"Falha ao instalar dependências: {last_error or 'erro desconhecido'}")

    yt_dlp = _import_yt_dlp()
    return str(getattr(yt_dlp.version, "__version__", "desconhecida"))


def build_ytdlp_options(
    mode: str,
    outtmpl: str,
    progress_hook: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """Monta o dicionário de opções do yt-dlp para cada preset de vídeo ou áudio."""
    if mode not in VIDEO_MODES | AUDIO_MODES:
        raise ValueError(f"Modo inválido para download: {mode}")

    opts: dict[str, Any] = {
        "noplaylist": True,
        "playlist_items": "1-1",
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "retries": 3,
        "fragment_retries": 3,
        "outtmpl": outtmpl,
    }
    if progress_hook is not None:
        opts["progress_hooks"] = [progress_hook]

    if mode == "best":
        opts["format"] = (
            "bestvideo[vcodec^=avc1][ext=mp4]+bestaudio[acodec^=mp4a]/"
            "bestvideo[vcodec^=hvc1][ext=mp4]+bestaudio[acodec^=mp4a]/"
            "best[ext=mp4]/bestvideo+bestaudio/best"
        )
        opts["merge_output_format"] = "mp4"
        opts["format_sort"] = ["res", "ext:mp4:m4a", "codec:avc:m4a"]
    elif mode == "1080p":
        opts["format"] = (
            "bestvideo[height<=1080][vcodec^=avc1][ext=mp4]+bestaudio[acodec^=mp4a]/"
            "bestvideo[height<=1080][vcodec^=hvc1][ext=mp4]+bestaudio[acodec^=mp4a]/"
            "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
        )
        opts["merge_output_format"] = "mp4"
        opts["format_sort"] = ["res", "ext:mp4:m4a", "codec:avc:m4a"]
    elif mode == "720p":
        opts["format"] = (
            "bestvideo[height<=720][vcodec^=avc1][ext=mp4]+bestaudio[acodec^=mp4a]/"
            "bestvideo[height<=720][vcodec^=hvc1][ext=mp4]+bestaudio[acodec^=mp4a]/"
            "bestvideo[height<=720]+bestaudio/best[height<=720]/best"
        )
        opts["merge_output_format"] = "mp4"
        opts["format_sort"] = ["res", "ext:mp4:m4a", "codec:avc:m4a"]
    elif mode == "m4a":
        opts["format"] = "bestaudio[ext=m4a]/bestaudio/best"
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": "m4a", "preferredquality": "0"}
        ]
    elif mode == "mp3":
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}
        ]

    return opts


def _probe_streams(media_path: Path, ffprobe_bin: str) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Inspeciona o primeiro stream de vídeo real e o primeiro stream de áudio via ffprobe."""
    proc = subprocess.run(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type,codec_name,codec_tag_string:stream_disposition=attached_pic",
            "-of",
            "json",
            str(media_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return None, None

    data = json.loads(proc.stdout or "{}")
    video_stream: dict[str, Any] | None = None
    audio_stream: dict[str, Any] | None = None
    for stream in data.get("streams") or []:
        stype = stream.get("codec_type")
        if stype == "video" and video_stream is None:
            if (stream.get("disposition") or {}).get("attached_pic") == 1:
                continue
            video_stream = stream
        elif stype == "audio" and audio_stream is None:
            audio_stream = stream
    return video_stream, audio_stream


def normalize_url(url: str) -> str:
    """Normaliza variações de URL (ex.: /reels/ do Instagram para /reel/)."""
    return re.sub(r"(instagram\.com)/reels/", r"\1/reel/", url.strip(), flags=re.IGNORECASE)


def find_cookies_file(work_dir: Path) -> Path | None:
    """Procura cookies.txt opcional na pasta do DropTape ou em Documents do a-Shell mini."""
    candidates = [
        work_dir / "cookies.txt",
        Path.home() / "Documents" / "cookies.txt",
    ]
    for cand in candidates:
        if cand.is_file() and cand.stat().st_size > 0:
            return cand
    return None


def detect_h264_encoder(ffmpeg_bin: str) -> str | None:
    """Detecta o melhor encoder H.264 disponível no ffmpeg (prioriza hardware VideoToolbox)."""
    proc = subprocess.run(
        [ffmpeg_bin, "-hide_banner", "-encoders"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return None
    output = proc.stdout or ""
    for encoder_name, _ in H264_ENCODER_FLAGS:
        if re.search(rf"(?:^|\s){re.escape(encoder_name)}(?:\s|$)", output, re.MULTILINE):
            return encoder_name
    return None


def ensure_ios_compatible(media_path: Path) -> Path:
    """Garante container MP4 e codecs compatíveis com o app Fotos do iPhone (H.264/HEVC hvc1 + AAC)."""
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    if (
        not ffmpeg_bin
        or not ffprobe_bin
        or not media_path.exists()
        or media_path.suffix.lower() in IMAGE_EXTENSIONS
    ):
        return media_path

    video_stream, audio_stream = _probe_streams(media_path, ffprobe_bin)
    if video_stream is None and audio_stream is None:
        return media_path

    vcodec = str((video_stream or {}).get("codec_name") or "").lower()
    vtag = str((video_stream or {}).get("codec_tag_string") or "").lower()
    acodec = str((audio_stream or {}).get("codec_name") or "").lower()

    needs_container = media_path.suffix.lower() != ".mp4"
    video_is_h264 = vcodec == "h264"
    needs_hevc_tag = bool(video_stream) and vcodec == "hevc" and vtag != "hvc1"
    needs_video_reencode = bool(video_stream) and not (video_is_h264 or vcodec == "hevc")
    needs_audio_reencode = bool(audio_stream) and acodec not in COMPATIBLE_AUDIO_CODECS

    if not (needs_container or needs_hevc_tag or needs_video_reencode or needs_audio_reencode):
        return media_path

    encoder_flags: list[str] | None = None
    if needs_video_reencode:
        encoder_name = detect_h264_encoder(ffmpeg_bin)
        if encoder_name is None:
            return media_path
        encoder_flags = dict(H264_ENCODER_FLAGS)[encoder_name]

    target_path = media_path.with_suffix(".mp4")
    fd, tmp_name = tempfile.mkstemp(prefix=".ios_", suffix=".mp4", dir=str(media_path.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)

    cmd = [
        ffmpeg_bin,
        "-y",
        "-v",
        "error",
        "-i",
        str(media_path),
        "-map",
        "0:v:0?",
        "-map",
        "0:a:0?",
    ]

    if video_stream:
        if encoder_flags is not None:
            cmd.extend(["-threads", "2", *encoder_flags])
        else:
            cmd.extend(["-c:v", "copy"])
            if vcodec == "hevc":
                cmd.extend(["-tag:v", "hvc1"])

    if audio_stream:
        if needs_audio_reencode:
            cmd.extend(["-c:a", "aac", "-b:a", "192k"])
        else:
            cmd.extend(["-c:a", "copy"])

    cmd.extend(["-movflags", "+faststart", str(tmp_path)])

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0 or not tmp_path.exists() or tmp_path.stat().st_size == 0:
            tmp_path.unlink(missing_ok=True)
            return media_path
        os.replace(tmp_path, target_path)
        if media_path != target_path and media_path.exists():
            media_path.unlink(missing_ok=True)
        return target_path
    except Exception:
        tmp_path.unlink(missing_ok=True)
        return media_path


def build_callback_url(shortcut_name: str, payload: dict[str, Any]) -> str:
    """Constrói a URL shortcuts:// para devolver o controle e os metadados ao Atalhos."""
    full_payload = {"bt_cb": "1", **payload}
    encoded_name = urllib.parse.quote(shortcut_name, safe="")
    encoded_text = urllib.parse.quote(json.dumps(full_payload, ensure_ascii=False), safe="")
    return f"shortcuts://run-shortcut?name={encoded_name}&input=text&text={encoded_text}"


def invoke_callback(url: str) -> None:
    """Abre a URL de retorno usando openurl (a-Shell mini) ou open (macOS)."""
    opener = shutil.which("openurl") or shutil.which("open")
    if not opener:
        raise RuntimeError("Comando openurl/open não encontrado para retornar ao Atalhos.")
    subprocess.run([opener, url], check=False)


def _clear_terminal_if_available() -> None:
    for tool in ("clear", "hideKeyboard"):
        bin_path = shutil.which(tool)
        if bin_path:
            subprocess.run([bin_path], check=False)


def _sanitize_error(exc: Exception) -> str:
    msg = re.sub(r"\x1b\[[0-9;]*m", "", str(exc) or exc.__class__.__name__)
    msg = " ".join(msg.split())
    if len(msg) > MAX_ERROR_CHARS:
        return msg[: MAX_ERROR_CHARS - 3] + "..."
    return msg


def _make_progress_hook() -> Callable[[dict[str, Any]], None]:
    last_pct = {"value": ""}

    def hook(data: dict[str, Any]) -> None:
        status = data.get("status")
        if status == "downloading":
            pct = str(data.get("_percent_str") or "").strip()
            if pct and pct != last_pct["value"]:
                last_pct["value"] = pct
                print(f"\rBaixando: {pct}   ", end="", flush=True)
        elif status == "finished":
            print("\rDownload concluído. Finalizando...   ", flush=True)

    return hook


def _find_downloaded_file(work_dir: Path, prefix: str) -> Path:
    candidates = [
        p
        for p in sorted(work_dir.iterdir())
        if p.is_file() and p.name.startswith(prefix) and not p.name.endswith((".part", ".ytdl"))
    ]
    if not candidates:
        raise FileNotFoundError("Nenhum arquivo de mídia foi gerado pelo yt-dlp.")
    return max(candidates, key=lambda p: p.stat().st_mtime)


def is_instagram_post_url(url: str) -> bool:
    """Retorna True para links de posts do Instagram (/p/ ou /share/p/) que podem ser fotos ou carrosséis."""
    return bool(re.search(r"instagram\.com/(?:share/)?p/", url, re.IGNORECASE))


def is_facebook_url(url: str) -> bool:
    """Retorna True para links do Facebook (facebook.com, fb.watch, fb.com)."""
    return bool(re.search(r"(?:^|://|\.)(?:facebook\.com|fb\.watch|fb\.com)(?:/|$|\?)", url, re.IGNORECASE))


def is_facebook_photo_url(url: str) -> bool:
    """Retorna True para links típicos de fotos do Facebook."""
    return bool(
        re.search(
            r"facebook\.com/(?:share/p/|photo(?:\.php|s/)|[^/]+/photos/)",
            url,
            re.IGNORECASE,
        )
    )


def _is_facebook_login_error(url: str, exc: Exception) -> bool:
    if not is_facebook_url(url):
        return False
    msg = str(exc).lower()
    return any(
        kw in msg
        for kw in (
            "log in",
            "login required",
            "cannot parse data",
            "private",
            "http error 401",
            "http error 403",
        )
    )


def pick_best_image_url(entry: dict[str, Any]) -> str | None:
    """Seleciona a URL de imagem de maior resolução dentre thumbnails ou thumbnail."""
    thumbs = entry.get("thumbnails") or []
    best_url: str | None = None
    best_area = -1
    for thumb in thumbs:
        if not isinstance(thumb, dict):
            continue
        url = str(thumb.get("url") or "").strip()
        if not url:
            continue
        area = int(thumb.get("width") or 0) * int(thumb.get("height") or 0)
        if area >= best_area:
            best_area = area
            best_url = url
    if best_url:
        return best_url
    fallback = str(entry.get("thumbnail") or "").strip()
    return fallback or None


def download_image_file(
    image_url: str,
    dest_stem: Path,
    headers: dict[str, str] | None = None,
) -> Path:
    """Baixa uma imagem e converte .webp para .jpg via ffmpeg quando disponível."""
    req_headers = {"User-Agent": "Mozilla/5.0"}
    if headers:
        for k, v in headers.items():
            if v:
                req_headers[str(k)] = str(v)

    req = urllib.request.Request(image_url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
        content_type = str(resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()

    ext_map = {
        "image/jpeg": ".jpg",
        "image/jpg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "image/heic": ".heic",
    }
    ext = ext_map.get(content_type)
    if not ext:
        url_ext = Path(urllib.parse.urlparse(image_url).path).suffix.lower()
        ext = url_ext if url_ext in {".jpg", ".jpeg", ".png", ".webp", ".heic"} else ".jpg"

    dest_path = dest_stem.with_suffix(ext)
    dest_path.write_bytes(data)

    if ext == ".webp":
        ffmpeg_bin = shutil.which("ffmpeg")
        if ffmpeg_bin:
            jpg_path = dest_stem.with_suffix(".jpg")
            proc = subprocess.run(
                [ffmpeg_bin, "-y", "-v", "error", "-i", str(dest_path), "-q:v", "2", str(jpg_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode == 0 and jpg_path.exists() and jpg_path.stat().st_size > 0:
                dest_path.unlink(missing_ok=True)
                return jpg_path
    return dest_path


def _is_format_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "requested format is not available" in msg or ("format" in msg and "not available" in msg)


def _is_no_video_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(
        kw in msg
        for kw in (
            "there is no video in this post",
            "no video formats found",
            "no video",
        )
    )


def _is_instagram_login_error(url: str, exc: Exception) -> bool:
    lower_url = url.lower()
    if "instagram.com" not in lower_url and "instagr.am" not in lower_url:
        return False
    msg = str(exc).lower()
    return any(
        kw in msg
        for kw in (
            "login required",
            "rate-limit",
            "empty media",
            "not granting access",
            "http error 401",
            "http error 403",
        )
    )


def _download_with_fallbacks(
    yt_dlp: Any,
    base_opts: dict[str, Any],
    mode: str,
    url: str,
    cookies_path: Path | None,
) -> dict[str, Any]:
    attempts: list[dict[str, Any]] = []
    primary = dict(base_opts)
    if cookies_path is not None:
        primary["cookiefile"] = str(cookies_path)
    attempts.append(primary)

    fallback_fmt = "bestvideo+bestaudio/best" if mode in VIDEO_MODES else "bestaudio/best"
    fallback_opts = dict(primary)
    fallback_opts["format"] = fallback_fmt
    attempts.append(fallback_opts)

    if cookies_path is not None:
        no_cookies_fallback = dict(base_opts)
        no_cookies_fallback["format"] = fallback_fmt
        attempts.append(no_cookies_fallback)

    last_exc: Exception | None = None
    for idx, opts in enumerate(attempts):
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                return ydl.extract_info(url, download=True) or {}
        except Exception as exc:
            last_exc = exc
            if idx == 0 and not _is_format_error(exc) and cookies_path is None:
                break

    assert last_exc is not None
    if cookies_path is None and _is_instagram_login_error(url, last_exc):
        raise RuntimeError(
            "O Instagram bloqueou o download anônimo deste Reel. Para liberar, salve seus cookies em "
            "Arquivos → No Meu iPhone → a-Shell mini → cookies.txt."
        ) from last_exc
    raise last_exc


def _download_media_entries(
    yt_dlp: Any,
    url: str,
    mode: str,
    work_dir: Path,
    prefix: str,
    cookies_path: Path | None,
    base_dir: Path,
) -> dict[str, Any]:
    """Baixa foto única, carrossel (fotos e vídeos mistos) ou post sem vídeo via metadados."""
    info_opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "noplaylist": False,
        "ignore_no_formats_error": True,
        "retries": 3,
    }
    if cookies_path is not None:
        info_opts["cookiefile"] = str(cookies_path)

    print("Obtendo mídias do post...")
    try:
        with yt_dlp.YoutubeDL(info_opts) as ydl:
            info = ydl.extract_info(url, download=False) or {}
    except Exception as exc:
        if cookies_path is not None:
            info_opts.pop("cookiefile", None)
            try:
                with yt_dlp.YoutubeDL(info_opts) as ydl:
                    info = ydl.extract_info(url, download=False) or {}
            except Exception as exc2:
                if _is_instagram_login_error(url, exc2):
                    raise RuntimeError(
                        "O Instagram bloqueou este post. Verifique/atualize o cookies.txt em "
                        "Arquivos → No Meu iPhone → a-Shell mini → cookies.txt."
                    ) from exc2
                raise exc2
        elif _is_instagram_login_error(url, exc):
            raise RuntimeError(
                "O Instagram bloqueou o download anônimo deste post. Para liberar, salve seus cookies em "
                "Arquivos → No Meu iPhone → a-Shell mini → cookies.txt."
            ) from exc
        else:
            raise

    title = str(info.get("title") or "midia").strip()
    entries = list(info.get("entries") or [])[:20] if info.get("_type") == "playlist" else [info]

    saved_paths: list[str] = []
    has_video = False
    has_photo = False

    for idx, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            continue
        slide_prefix = f"{prefix}_{idx:02d}"
        if entry.get("formats") and mode in VIDEO_MODES:
            slide_outtmpl = str(work_dir / f"{slide_prefix}.%(ext)s")
            slide_opts = build_ytdlp_options(mode, slide_outtmpl, progress_hook=_make_progress_hook())
            if cookies_path is not None:
                slide_opts["cookiefile"] = str(cookies_path)
            try:
                with yt_dlp.YoutubeDL(slide_opts) as slide_ydl:
                    slide_ydl.process_ie_result(dict(entry), download=True)
            except Exception as exc:
                if _is_format_error(exc):
                    slide_opts["format"] = "bestvideo+bestaudio/best"
                    with yt_dlp.YoutubeDL(slide_opts) as slide_ydl:
                        slide_ydl.process_ie_result(dict(entry), download=True)
                else:
                    raise
            downloaded = _find_downloaded_file(work_dir, slide_prefix)
            downloaded = ensure_ios_compatible(downloaded)
            saved_paths.append(downloaded.relative_to(base_dir).as_posix())
            has_video = True
        else:
            img_url = pick_best_image_url(entry)
            if not img_url:
                continue
            headers = entry.get("http_headers") or info.get("http_headers")
            img_path = download_image_file(img_url, work_dir / slide_prefix, headers=headers)
            saved_paths.append(img_path.relative_to(base_dir).as_posix())
            has_photo = True

    if not saved_paths:
        raise FileNotFoundError("Nenhuma foto ou vídeo foi encontrado neste post.")

    if len(saved_paths) > 1:
        media_type = "carousel"
    elif has_photo and not has_video:
        media_type = "photo"
    else:
        media_type = "video"

    print("Concluído! Voltando para o Atalhos...")
    return {
        "status": "ok",
        "file_path": saved_paths[0],
        "file_paths": saved_paths,
        "media_type": media_type,
        "count": len(saved_paths),
        "title": title,
    }


def _download_og_image_fallback(
    url: str,
    work_dir: Path,
    prefix: str,
    base_dir: Path,
) -> dict[str, Any] | None:
    """Extrai og:image de posts de foto (ex.: Facebook) quando não há stream de vídeo."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36"
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            page_html = resp.read().decode("utf-8", "replace")
    except Exception:
        return None

    patterns = [
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
    ]
    img_url: str | None = None
    for pat in patterns:
        match = re.search(pat, page_html, re.IGNORECASE)
        if match:
            cand = html.unescape(match.group(1).strip())
            if cand and "rsrc.php" not in cand and "fb_icon" not in cand:
                img_url = cand
                break
    if not img_url:
        return None

    img_path = download_image_file(img_url, work_dir / f"{prefix}_01")
    rel_path = img_path.relative_to(base_dir).as_posix()
    print("Concluído! Voltando para o Atalhos...")
    return {
        "status": "ok",
        "file_path": rel_path,
        "file_paths": [rel_path],
        "media_type": "photo",
        "count": 1,
        "title": "Foto",
    }


def _run_download(mode: str, url: str, base_dir: Path) -> dict[str, Any]:
    work_dir = get_work_dir(base_dir)
    try:
        yt_dlp = _import_yt_dlp()
    except ModuleNotFoundError as exc:
        clear_deps_marker(work_dir)
        raise RuntimeError(
            "yt-dlp não está instalado no a-Shell mini. Toque novamente no atalho para instalar automaticamente."
        ) from exc

    version = str(getattr(yt_dlp.version, "__version__", "desconhecida"))
    mark_deps_ready(work_dir, version)

    normalized_url = normalize_url(url)
    cookies_path = find_cookies_file(work_dir)

    digest = hashlib.md5(f"{mode}:{normalized_url}".encode("utf-8")).hexdigest()[:12]
    prefix = f"dl_{digest}"
    cleanup_downloads(work_dir)

    if mode in VIDEO_MODES and is_instagram_post_url(normalized_url):
        return _download_media_entries(yt_dlp, normalized_url, mode, work_dir, prefix, cookies_path, base_dir)

    if mode in VIDEO_MODES and is_facebook_photo_url(normalized_url):
        fb_photo = _download_og_image_fallback(normalized_url, work_dir, prefix, base_dir)
        if fb_photo is not None:
            return fb_photo

    outtmpl = str(work_dir / f"{prefix}.%(ext)s")
    opts = build_ytdlp_options(mode, outtmpl, progress_hook=_make_progress_hook())

    print("Obtendo informações do vídeo...")
    try:
        info = _download_with_fallbacks(yt_dlp, opts, mode, normalized_url, cookies_path)
    except Exception as exc:
        msg = str(exc).lower()
        if mode in VIDEO_MODES and _is_no_video_error(exc):
            return _download_media_entries(
                yt_dlp, normalized_url, mode, work_dir, prefix, cookies_path, base_dir
            )
        if mode in VIDEO_MODES and is_facebook_url(normalized_url):
            if "unsupported url" in msg or "no video" in msg:
                fb_photo = _download_og_image_fallback(normalized_url, work_dir, prefix, base_dir)
                if fb_photo is not None:
                    return fb_photo
            if cookies_path is None and _is_facebook_login_error(normalized_url, exc):
                raise RuntimeError(
                    "O Facebook exigiu login para esta mídia. Para liberar, salve seus cookies em "
                    "Arquivos → No Meu iPhone → a-Shell mini → cookies.txt."
                ) from exc
        raise

    title = str(info.get("title") or "midia").strip()
    downloaded = _find_downloaded_file(work_dir, prefix)

    if mode in VIDEO_MODES:
        print("Verificando compatibilidade com o app Fotos do iPhone...")
        downloaded = ensure_ios_compatible(downloaded)
        media_type = "video"
    else:
        media_type = "audio"

    rel_path = downloaded.relative_to(base_dir).as_posix()
    print("Concluído! Voltando para o Atalhos...")
    return {
        "status": "ok",
        "file_path": rel_path,
        "file_paths": [rel_path],
        "media_type": media_type,
        "count": 1,
        "title": title,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Motor iOS (a-Shell mini) para baixar vídeos e áudios.")
    parser.add_argument("--shortcut-name", default="DropTape", help="Nome exato do atalho no iPhone.")
    parser.add_argument(
        "--mode",
        required=True,
        choices=["best", "1080p", "720p", "m4a", "mp3", "update"],
        help="Modo de execução.",
    )
    parser.add_argument("--url", default=None, help="URL direta (opcional).")
    parser.add_argument("--url-b64", default=None, help="URL codificada em base64 (opcional).")
    parser.add_argument("--url-enc", default=None, help="URL percent-encoded (opcional).")
    parser.add_argument(
        "--base-dir",
        default=None,
        help="Diretório base do container (padrão: diretório atual).",
    )
    parser.add_argument(
        "--skip-pip",
        action="store_true",
        help="Pula o pip install interno (usado quando o shell externo já instalou os pacotes).",
    )
    parser.add_argument(
        "--no-callback",
        action="store_true",
        help="Imprime o JSON de retorno no stdout em vez de abrir shortcuts://.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    base_dir = Path(args.base_dir).resolve() if args.base_dir else Path.cwd()
    _clear_terminal_if_available()
    print(f"=== {args.shortcut_name} ===")

    try:
        if args.mode == "update":
            work_dir = get_work_dir(base_dir)
            if args.skip_pip:
                print("Validando pacotes instalados...")
                try:
                    yt_dlp = _import_yt_dlp()
                except ModuleNotFoundError as exc:
                    clear_deps_marker(work_dir)
                    raise RuntimeError(
                        "Falha ao importar yt-dlp após instalação. Verifique a conexão e tente novamente."
                    ) from exc
                version = str(getattr(yt_dlp.version, "__version__", "desconhecida"))
            else:
                print("Atualizando yt-dlp e plugins WebKit/JS...")
                version = install_or_update_dependencies()
            mark_deps_ready(work_dir, version)
            payload: dict[str, Any] = {
                "status": "updated",
                "message": f"Motor atualizado com sucesso (yt-dlp {version}).",
            }
        else:
            url = decode_url(url=args.url, url_b64=args.url_b64, url_enc=args.url_enc)
            payload = _run_download(args.mode, url, base_dir)
    except Exception as exc:
        payload = {
            "status": "error",
            "message": _sanitize_error(exc),
        }

    full_payload = {"bt_cb": "1", **payload}
    if args.no_callback:
        print(json.dumps(full_payload, ensure_ascii=False))
    else:
        cb_url = build_callback_url(args.shortcut_name, payload)
        invoke_callback(cb_url)

    return 0 if payload.get("status") != "error" else 1


if __name__ == "__main__":
    raise SystemExit(main())
