"""Motor de download universal para o atalho DropTape no iPhone (a-Shell mini)."""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import http.cookiejar
import importlib
import importlib.util
import inspect
import json
import os
import re
import shutil
import site
import ssl
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Callable

SHORTCUT_VERSION = "1.3.0"
GITHUB_LATEST_RELEASE_API = "https://api.github.com/repos/v1ktxrr/DropTape/releases/latest"
WORK_SUBDIR = "DropTape"
DEPS_MARKER_NAME = ".deps_ok"
DEPENDENCIES = ["yt-dlp", "yt-dlp-ejs", "yt-dlp-apple-webkit-jsi", "mutagen", "certifi"]
VIDEO_MODES = {"best", "1080p", "720p"}
AUDIO_MODES = {"m4a", "mp3"}
COMPATIBLE_VIDEO_CODECS = {"h264", "hevc"}
COMPATIBLE_AUDIO_CODECS = {"aac", "alac", "mp3"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif"}
MAX_ERROR_CHARS = 350
IOS_SAFARI_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_2 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.2 Mobile/15E148 Safari/604.1"
)
IG_WEB_APP_ID = "936619743392459"
IG_GRAPHQL_DOC_ID_DEFAULT = "27130156389949648"
IG_GRAPHQL_FRIENDLY_NAME = "PolarisLoggedOutDesktopWWWPostRootContentQuery"
IG_SHORTCODE_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"

MESSAGES: dict[str, dict[str, str]] = {
    "pt": {
        "downloading": "\rBaixando: {pct}   ",
        "download_done": "\rDownload concluído. Finalizando...   ",
        "fetching_video": "Conectando ao vídeo...",
        "fetching_post": "Obtendo mídias do post...",
        "optimizing_ios": "Ajustando vídeo para o app Fotos...",
        "done_returning": "Concluído! Voltando para o Atalhos...",
        "validating_pkgs": "Validando pacotes instalados...",
        "updating_engine": "Atualizando yt-dlp e plugins WebKit/JS...",
        "updated_ok": "Motor atualizado com sucesso (yt-dlp {version}).",
        "update_avail_suffix": "\n\nNova versão do atalho disponível no GitHub: {tag}. Use 'Verificar atualização' em Mais opções.",
        "missing_ytdlp": "yt-dlp não está instalado no a-Shell mini. Toque em 'Preparar / Atualizar motor' para instalar.",
        "import_fail": "Falha ao importar yt-dlp após instalação. Verifique a conexão e tente novamente.",
        "no_media_generated": "Nenhum arquivo de mídia foi gerado pelo yt-dlp.",
        "no_media_found": "Nenhuma foto ou vídeo foi encontrado neste post.",
        "ig_geoblocked": (
            "Esta conta do Instagram restringiu este vídeo por idade ou país, exigindo login. "
            "Abra o DropTape → 🍪 Importar cookies.txt (exporte na extensão DropTape no PC) para liberar."
        ),
        "ig_anon_blocked": (
            "O Instagram bloqueou o download anônimo deste Reel. Para liberar, abra o DropTape → "
            "🍪 Importar cookies.txt (exporte na extensão DropTape no PC) ou salve em "
            "Arquivos → No Meu iPhone → a-Shell mini → cookies.txt."
        ),
        "ig_post_blocked_cookies": (
            "O Instagram bloqueou este post. Verifique/atualize o cookies.txt em "
            "Arquivos → No Meu iPhone → a-Shell mini → cookies.txt."
        ),
        "ig_post_blocked": (
            "O Instagram bloqueou o download anônimo deste post. Para liberar, abra o DropTape → "
            "🍪 Importar cookies.txt (exporte na extensão DropTape no PC) ou salve em "
            "Arquivos → No Meu iPhone → a-Shell mini → cookies.txt."
        ),
        "fb_login": (
            "O Facebook exigiu login para esta mídia. Para liberar, salve seus cookies em "
            "Arquivos → No Meu iPhone → a-Shell mini → cookies.txt."
        ),
        "err_private": (
            "Este conteúdo é privado ou exige login. Se for Instagram/Facebook, salve cookies.txt em "
            "Arquivos → No Meu iPhone → a-Shell mini."
        ),
        "err_network": "Falha de conexão com a internet. Verifique o Wi-Fi/4G e tente novamente.",
        "err_unavailable": "Este vídeo está indisponível, foi removido ou bloqueado na sua região.",
        "err_unsupported": "Nenhum vídeo ou mídia baixável foi encontrado neste link.",
        "err_player": (
            "O site mudou o player recentemente. Abra o DropTape → Mais opções → Atualizar motor (yt-dlp) e tente de novo."
        ),
    },
    "en": {
        "downloading": "\rDownloading: {pct}   ",
        "download_done": "\rDownload complete. Finishing up...   ",
        "fetching_video": "Fetching video info...",
        "fetching_post": "Fetching post media...",
        "optimizing_ios": "Optimizing video for Apple Photos...",
        "done_returning": "Done! Returning to Shortcuts...",
        "validating_pkgs": "Validating installed packages...",
        "updating_engine": "Updating yt-dlp and WebKit/JS plugins...",
        "updated_ok": "Engine updated successfully (yt-dlp {version}).",
        "update_avail_suffix": "\n\nNew shortcut version available on GitHub: {tag}. Use 'Check for updates' in More options.",
        "missing_ytdlp": "yt-dlp is not installed in a-Shell mini. Tap 'Setup / Update engine' to install.",
        "import_fail": "Failed to import yt-dlp after installation. Check your internet and try again.",
        "no_media_generated": "No media file was generated by yt-dlp.",
        "no_media_found": "No photo or video was found in this post.",
        "ig_geoblocked": (
            "This Instagram account restricted this video by age or country, requiring login. "
            "Open DropTape → 🍪 Import cookies.txt (export from the DropTape desktop extension) to unlock."
        ),
        "ig_anon_blocked": (
            "Instagram blocked anonymous download for this Reel. Open DropTape → "
            "🍪 Import cookies.txt (export from the DropTape desktop extension) or save to "
            "Files → On My iPhone → a-Shell mini → cookies.txt."
        ),
        "ig_post_blocked_cookies": (
            "Instagram blocked this post. Check or update cookies.txt in "
            "Files → On My iPhone → a-Shell mini → cookies.txt."
        ),
        "ig_post_blocked": (
            "Instagram blocked anonymous download for this post. Open DropTape → "
            "🍪 Import cookies.txt (export from the DropTape desktop extension) or save to "
            "Files → On My iPhone → a-Shell mini → cookies.txt."
        ),
        "fb_login": (
            "Facebook requires login for this media. Save your cookies to "
            "Files → On My iPhone → a-Shell mini → cookies.txt."
        ),
        "err_private": (
            "This content is private or requires login. For Instagram/Facebook, save cookies.txt in "
            "Files → On My iPhone → a-Shell mini."
        ),
        "err_network": "Internet connection error. Check your Wi-Fi or cellular data and try again.",
        "err_unavailable": "This video is unavailable, removed, or blocked in your region.",
        "err_unsupported": "No downloadable video or media was found at this link.",
        "err_player": (
            "This site recently changed its player. Open DropTape → More options → Update engine (yt-dlp) and try again."
        ),
    },
}


def _msg(lang: str, key: str, **kwargs: Any) -> str:
    table = MESSAGES.get(lang) or MESSAGES["pt"]
    tpl = table[key]
    return tpl.format(**kwargs) if kwargs else tpl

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
    """Procura cookies.txt opcional na pasta do DropTape, no container ou em Documents do a-Shell mini."""
    candidates = [
        work_dir / "cookies.txt",
        work_dir.parent / "cookies.txt",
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


def translate_user_error(exc: Exception, url: str = "", lang: str = "pt") -> str:
    """Converte erros técnicos comuns do yt-dlp/rede em orientações claras para usuários comuns."""
    raw = str(exc) or ""
    lower = raw.lower()
    if any(marker in lower for marker in ("cookies.txt", "a-shell mini", "http/https")):
        return _sanitize_error(exc)

    if any(
        kw in lower
        for kw in (
            "private video",
            "sign in to confirm",
            "login required",
            "members-only",
            "this video is private",
            "age-restricted",
            "cookies are needed",
        )
    ):
        return _msg(lang, "err_private")

    if any(
        kw in lower
        for kw in (
            "urlopen error",
            "nodename nor servname",
            "temporary failure in name resolution",
            "timed out",
            "connection reset",
            "network is unreachable",
            "failed to resolve",
        )
    ):
        return _msg(lang, "err_network")

    if any(
        kw in lower
        for kw in (
            "video unavailable",
            "has been removed",
            "not available in your country",
            "account associated with this video",
            "copyright",
        )
    ):
        return _msg(lang, "err_unavailable")

    if "unsupported url" in lower:
        return _msg(lang, "err_unsupported")

    if any(
        kw in lower
        for kw in (
            "unable to extract",
            "requested format is not available",
            "signature extraction failed",
            "nsig extraction failed",
            "http error 403",
        )
    ):
        return _msg(lang, "err_player")

    _ = url
    return _sanitize_error(exc)


def _parse_version_tuple(tag: str) -> tuple[int, ...] | None:
    cleaned = tag.strip().lstrip("vV")
    match = re.match(r"^(\d+(?:\.\d+)*)", cleaned)
    if not match:
        return None
    return tuple(int(part) for part in match.group(1).split("."))


def check_latest_shortcut_version(
    current_version: str = SHORTCUT_VERSION,
    timeout: int = 4,
) -> str | None:
    """Consulta a última release no GitHub e retorna a tag apenas se for mais nova."""
    req = urllib.request.Request(
        GITHUB_LATEST_RELEASE_API,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "DropTape-iOS",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
    except Exception:
        return None

    tag = str(data.get("tag_name") or "").strip()
    latest_tuple = _parse_version_tuple(tag)
    current_tuple = _parse_version_tuple(current_version)
    if not latest_tuple or not current_tuple:
        return None
    max_len = max(len(latest_tuple), len(current_tuple))
    latest_padded = latest_tuple + (0,) * (max_len - len(latest_tuple))
    current_padded = current_tuple + (0,) * (max_len - len(current_tuple))
    if latest_padded > current_padded:
        return tag
    return None


def _make_progress_hook(lang: str = "pt") -> Callable[[dict[str, Any]], None]:
    last_pct = {"value": ""}

    def hook(data: dict[str, Any]) -> None:
        status = data.get("status")
        if status == "downloading":
            pct = str(data.get("_percent_str") or "").strip()
            if pct and pct != last_pct["value"]:
                last_pct["value"] = pct
                print(_msg(lang, "downloading", pct=pct), end="", flush=True)
        elif status == "finished":
            print(_msg(lang, "download_done"), flush=True)

    return hook


def _find_downloaded_file(work_dir: Path, prefix: str, lang: str = "pt") -> Path:
    candidates = [
        p
        for p in sorted(work_dir.iterdir())
        if p.is_file() and p.name.startswith(prefix) and not p.name.endswith((".part", ".ytdl"))
    ]
    if not candidates:
        raise FileNotFoundError(_msg(lang, "no_media_generated"))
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


def _make_ssl_context() -> ssl.SSLContext:
    """Cria contexto SSL usando certificados do certifi quando disponíveis."""
    try:
        import certifi  # type: ignore

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _configure_ssl_certs() -> None:
    """Define SSL_CERT_FILE com o bundle do certifi se ainda não estiver configurado."""
    if os.environ.get("SSL_CERT_FILE"):
        return
    try:
        import certifi  # type: ignore

        cafile = certifi.where()
        if cafile and Path(cafile).is_file():
            os.environ.setdefault("SSL_CERT_FILE", cafile)
    except Exception:
        pass


def is_instagram_url(url: str) -> bool:
    """Retorna True para links do Instagram (instagram.com ou instagr.am)."""
    lower_url = url.lower()
    return "instagram.com" in lower_url or "instagr.am" in lower_url


def extract_instagram_shortcode(url: str) -> str | None:
    """Extrai o shortcode de um link de post/reel/tv do Instagram (inclusive via next= do login)."""
    try:
        parsed = urllib.parse.urlparse(url.strip())
    except Exception:
        return None
    path = parsed.path or ""
    if path.startswith("/accounts/login"):
        qs = urllib.parse.parse_qs(parsed.query)
        next_urls = qs.get("next") or []
        if next_urls:
            next_target = urllib.parse.unquote(next_urls[0])
            if not next_target.startswith(("http://", "https://")):
                next_target = urllib.parse.urljoin("https://www.instagram.com/", next_target)
            return extract_instagram_shortcode(next_target)
        return None
    match = re.search(r"/(?:(?!share/)[^/?#]+/)?(?:p|tv|reels?(?!/audio/))/([A-Za-z0-9_-]+)", path, re.IGNORECASE)
    return match.group(1) if match else None


def instagram_shortcode_to_pk(shortcode: str) -> str:
    """Converte o shortcode do Instagram para o media_id numérico (PK)."""
    if len(shortcode) > 28:
        shortcode = shortcode[:-28]
    pk = 0
    for ch in shortcode:
        pk = pk * 64 + IG_SHORTCODE_ALPHABET.index(ch)
    return str(pk)


def resolve_instagram_url(url: str, timeout: int = 15) -> str:
    """Resolve redirecionamentos de links /share/ ou instagr.am para a URL canônica."""
    cleaned = normalize_url(url)
    if not is_instagram_url(cleaned):
        return cleaned
    try:
        path = (urllib.parse.urlparse(cleaned).path or "").lower()
    except Exception:
        path = ""
    if "/share/" not in path and extract_instagram_shortcode(cleaned):
        return cleaned

    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=_make_ssl_context()))
    req = urllib.request.Request(
        cleaned,
        headers={
            "User-Agent": IOS_SAFARI_UA,
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    try:
        with opener.open(req, timeout=timeout) as resp:
            final_url = str(resp.geturl() or cleaned)
        parsed = urllib.parse.urlparse(final_url)
        if parsed.path.startswith("/accounts/login"):
            qs = urllib.parse.parse_qs(parsed.query)
            next_urls = qs.get("next") or []
            if next_urls:
                next_target = urllib.parse.unquote(next_urls[0])
                if not next_target.startswith(("http://", "https://")):
                    next_target = urllib.parse.urljoin("https://www.instagram.com/", next_target)
                final_url = next_target
        final_url = normalize_url(final_url)
        if extract_instagram_shortcode(final_url):
            return final_url
    except Exception:
        pass
    return cleaned


def _yt_dlp_can_impersonate(_yt_dlp: Any) -> bool:
    """Retorna True se curl_cffi estiver instalado para impersonação TLS no yt-dlp."""
    try:
        return importlib.util.find_spec("curl_cffi") is not None
    except Exception:
        return False


def _get_instagram_graphql_doc_id(yt_dlp: Any | None) -> str:
    """Obtém o doc_id do GraphQL diretamente do yt-dlp instalado ou usa o valor padrão."""
    if yt_dlp is not None:
        try:
            ig_mod = importlib.import_module("yt_dlp.extractor.instagram")
            ig_cls = getattr(ig_mod, "InstagramIE", None)
            if ig_cls is not None:
                src = inspect.getsource(ig_cls._real_extract)
                match = re.search(r"""['"]doc_id['"]\s*:\s*['"](\d+)['"]""", src)
                if match:
                    return match.group(1)
        except Exception:
            pass
    return IG_GRAPHQL_DOC_ID_DEFAULT


def _fetch_instagram_graphql_product(
    url: str,
    yt_dlp: Any | None = None,
    timeout: int = 20,
) -> tuple[str, dict[str, Any]] | None:
    """Busca metadados públicos de Reel/post/carrossel via /api/graphql usando UA móvel Safari."""
    resolved = resolve_instagram_url(url, timeout=timeout)
    shortcode = extract_instagram_shortcode(resolved)
    if not shortcode:
        return None
    try:
        media_id = instagram_shortcode_to_pk(shortcode)
    except ValueError:
        return None

    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cj),
        urllib.request.HTTPSHandler(context=_make_ssl_context()),
    )
    try:
        init_req = urllib.request.Request(
            "https://www.instagram.com/",
            headers={
                "User-Agent": IOS_SAFARI_UA,
                "Accept-Language": "en-US,en;q=0.9",
            },
        )
        with opener.open(init_req, timeout=timeout) as init_resp:
            page = init_resp.read().decode("utf-8", "replace")

        m_lsd = re.search(r'"LSD",\[\],\{"token":"([^"]+)"', page) or re.search(r'"l":"([^"]+)"', page)
        lsd = m_lsd.group(1) if m_lsd else "AVqbxe3J_YA"
        csrf = next((c.value for c in cj if c.name == "csrftoken"), "")

        doc_id = _get_instagram_graphql_doc_id(yt_dlp)
        body_data = urllib.parse.urlencode(
            {
                "lsd": lsd,
                "fb_api_caller_class": "RelayModern",
                "fb_api_req_friendly_name": IG_GRAPHQL_FRIENDLY_NAME,
                "server_timestamps": "true",
                "variables": json.dumps({"media_id": media_id}, separators=(",", ":")),
                "doc_id": doc_id,
            }
        ).encode("utf-8")
        headers = {
            "User-Agent": IOS_SAFARI_UA,
            "Content-Type": "application/x-www-form-urlencoded",
            "X-IG-App-ID": IG_WEB_APP_ID,
            "X-FB-LSD": lsd,
            "X-FB-Friendly-Name": IG_GRAPHQL_FRIENDLY_NAME,
            "X-Requested-With": "XMLHttpRequest",
            "Referer": f"https://www.instagram.com/p/{shortcode}/",
        }
        if csrf:
            headers["X-CSRFToken"] = csrf

        gql_req = urllib.request.Request(
            "https://www.instagram.com/api/graphql",
            data=body_data,
            headers=headers,
        )
        with opener.open(gql_req, timeout=timeout) as gql_resp:
            raw_text = gql_resp.read().decode("utf-8", "replace").lstrip()

        if not raw_text.startswith("{"):
            return None
        payload = json.loads(raw_text)
        media = (payload.get("data") or {}).get("xig_polaris_media") or {}
        product = media.get("if_not_gated_logged_out")
        if isinstance(product, dict) and product:
            return shortcode, product
    except Exception:
        return None
    return None


def _parse_dash_manifest_formats(dash_xml: str) -> list[dict[str, Any]]:
    """Converte representações DASH XML do Instagram em formatos compatíveis com yt-dlp."""
    if not dash_xml or not dash_xml.strip():
        return []
    formats: list[dict[str, Any]] = []
    try:
        root = ET.fromstring(dash_xml)
    except ET.ParseError:
        return formats

    def _local_tag(elem: ET.Element) -> str:
        return elem.tag.split("}", 1)[-1] if "}" in elem.tag else elem.tag

    for elem in root.iter():
        if _local_tag(elem) != "Representation":
            continue
        base_url = ""
        for child in elem:
            if _local_tag(child) == "BaseURL" and child.text:
                base_url = child.text.strip()
                break
        if not base_url:
            continue
        mime_type = str(elem.attrib.get("mimeType") or "").lower()
        codecs = str(elem.attrib.get("codecs") or "").strip()
        is_audio = mime_type.startswith("audio/")
        is_video = mime_type.startswith("video/")
        rep_id = str(elem.attrib.get("id") or "").strip()
        fmt: dict[str, Any] = {
            "format_id": f"dash-{rep_id}" if rep_id else "dash",
            "url": base_url,
            "ext": "m4a" if is_audio else "mp4",
            "vcodec": "none" if is_audio else (codecs or None),
            "acodec": (codecs or "mp4a") if is_audio else "none",
        }
        if is_video:
            try:
                if elem.attrib.get("width"):
                    fmt["width"] = int(elem.attrib["width"])
                if elem.attrib.get("height"):
                    fmt["height"] = int(elem.attrib["height"])
            except ValueError:
                pass
        try:
            if elem.attrib.get("bandwidth"):
                fmt["tbr"] = int(elem.attrib["bandwidth"]) / 1000.0
        except ValueError:
            pass
        formats.append(fmt)
    return formats


def _extract_single_product_media(media_obj: dict[str, Any], fallback_id: str) -> dict[str, Any]:
    """Extrai formatos de vídeo e thumbnails de um item de mídia do GraphQL."""
    formats: list[dict[str, Any]] = []
    has_audio = media_obj.get("has_audio")
    vcodec = media_obj.get("video_codec")
    for vv in media_obj.get("video_versions") or []:
        if not isinstance(vv, dict):
            continue
        vurl = str(vv.get("url") or "").strip()
        if not vurl:
            continue
        fmt: dict[str, Any] = {
            "url": vurl,
            "format_id": str(vv.get("id") or vv.get("type") or "video"),
            "ext": "mp4",
        }
        if vv.get("width"):
            fmt["width"] = int(vv["width"])
        if vv.get("height"):
            fmt["height"] = int(vv["height"])
        if vcodec:
            fmt["vcodec"] = str(vcodec)
        if has_audio is False:
            fmt["acodec"] = "none"
        formats.append(fmt)

    dash_xml = str(media_obj.get("video_dash_manifest") or "")
    if dash_xml:
        formats.extend(_parse_dash_manifest_formats(dash_xml))

    thumbnails: list[dict[str, Any]] = []
    candidates = ((media_obj.get("image_versions2") or {}).get("candidates")) or []
    for cand in reversed(candidates):
        if not isinstance(cand, dict):
            continue
        curl = str(cand.get("url") or "").strip()
        if not curl:
            continue
        thumb: dict[str, Any] = {"url": curl}
        if cand.get("width") is not None:
            thumb["width"] = int(cand["width"])
        if cand.get("height") is not None:
            thumb["height"] = int(cand["height"])
        thumbnails.append(thumb)

    return {
        "id": str(media_obj.get("code") or media_obj.get("pk") or fallback_id),
        "formats": formats,
        "thumbnails": thumbnails,
        "duration": media_obj.get("video_duration"),
    }


def _build_info_from_ig_product_fallback(product_info: dict[str, Any], shortcode: str) -> dict[str, Any]:
    """Constrói info_dict compatível com yt-dlp sem depender da API interna do InstagramIE."""
    user = product_info.get("user") if isinstance(product_info.get("user"), dict) else {}
    username = str(user.get("username") or "").strip()
    title = str(product_info.get("title") or "").strip()
    if not title:
        title = f"Post by {username}" if product_info.get("carousel_media") and username else (
            f"Video by {username}" if username else shortcode
        )
    headers = {
        "Referer": "https://www.instagram.com/",
        "User-Agent": IOS_SAFARI_UA,
    }
    base_info: dict[str, Any] = {
        "id": shortcode,
        "title": title,
        "http_headers": headers,
    }
    carousel_media = product_info.get("carousel_media")
    if isinstance(carousel_media, list) and carousel_media:
        entries: list[dict[str, Any]] = []
        for idx, item in enumerate(carousel_media, start=1):
            if not isinstance(item, dict):
                continue
            entries.append(
                {
                    **base_info,
                    **_extract_single_product_media(item, f"{shortcode}_{idx}"),
                }
            )
        return {
            "_type": "playlist",
            **base_info,
            "entries": entries,
        }
    return {
        **base_info,
        **_extract_single_product_media(product_info, shortcode),
    }


def _build_info_from_ig_product(
    yt_dlp: Any,
    ydl: Any,
    product_info: dict[str, Any],
    shortcode: str,
) -> dict[str, Any]:
    """Tenta usar InstagramIE._extract_product e faz fallback para parser stdlib próprio."""
    try:
        ig_mod = importlib.import_module("yt_dlp.extractor.instagram")
        ig_cls = getattr(ig_mod, "InstagramIE", None)
        if ig_cls is not None:
            ie = ig_cls(ydl)
            info = ie._extract_product(product_info, video_id=shortcode, get_comments=False)
            if isinstance(info, dict):
                if not info.get("id"):
                    info["id"] = shortcode
                return info
    except Exception:
        pass
    _ = yt_dlp
    return _build_info_from_ig_product_fallback(product_info, shortcode)


def _download_instagram_via_graphql(
    yt_dlp: Any,
    base_opts: dict[str, Any],
    mode: str,
    url: str,
) -> dict[str, Any] | None:
    """Baixa Reel/vídeo do Instagram via GraphQL anônimo com UA móvel e process_ie_result."""
    fetched = _fetch_instagram_graphql_product(url, yt_dlp=yt_dlp)
    if fetched is None:
        return None
    shortcode, product_info = fetched

    fallback_fmt = "bestvideo+bestaudio/best" if mode in VIDEO_MODES else "bestaudio/best"
    attempts = [dict(base_opts)]
    if base_opts.get("format") != fallback_fmt:
        alt_opts = dict(base_opts)
        alt_opts["format"] = fallback_fmt
        attempts.append(alt_opts)

    last_exc: Exception | None = None
    for idx, opts in enumerate(attempts):
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = _build_info_from_ig_product(yt_dlp, ydl, product_info, shortcode)
                if info.get("_type") != "playlist" and not info.get("formats"):
                    raise RuntimeError("There is no video in this post")
                ydl.process_ie_result(info, download=True)
                return info
        except Exception as exc:
            last_exc = exc
            if _is_no_video_error(exc):
                raise
            if idx == 0 and not _is_format_error(exc):
                break
    if last_exc is not None:
        raise last_exc
    return None


def _check_instagram_oembed_gating(url: str, timeout: int = 10) -> str | None:
    """Verifica via endpoint oembed do Instagram se a conta restringiu o vídeo por idade/país."""
    if not is_instagram_url(url):
        return None
    oembed_url = f"https://www.instagram.com/api/v1/oembed/?url={urllib.parse.quote(url, safe='')}"
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=_make_ssl_context()))
    req = urllib.request.Request(
        oembed_url,
        headers={
            "User-Agent": IOS_SAFARI_UA,
            "X-IG-App-ID": IG_WEB_APP_ID,
        },
    )
    body = ""
    try:
        with opener.open(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        try:
            body = err.read().decode("utf-8", "replace")
        except Exception:
            return None
    except Exception:
        return None

    lowered = body.lower()
    if any(
        marker in lowered
        for marker in ("geoblock_required", "gating_type", "set limits on who can see")
    ):
        return "geoblock_required"
    return None


def _is_instagram_login_error(url: str, exc: Exception) -> bool:
    if not is_instagram_url(url):
        return False
    msg = str(exc).lower()
    return any(
        kw in msg
        for kw in (
            "login required",
            "rate-limit",
            "empty media",
            "not granting access",
            "restricted video",
            "redirected to the login",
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
    lang: str = "pt",
) -> dict[str, Any]:
    tried_graphql = False
    if is_instagram_url(url) and cookies_path is None and not _yt_dlp_can_impersonate(yt_dlp):
        tried_graphql = True
        try:
            gql_info = _download_instagram_via_graphql(yt_dlp, base_opts, mode, url)
            if gql_info is not None:
                return gql_info
        except Exception as exc:
            if _is_no_video_error(exc):
                raise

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
    if is_instagram_url(url) and not tried_graphql and _is_instagram_login_error(url, last_exc):
        try:
            gql_info = _download_instagram_via_graphql(yt_dlp, base_opts, mode, url)
            if gql_info is not None:
                return gql_info
        except Exception as exc:
            if _is_no_video_error(exc):
                raise

    if cookies_path is None and _is_instagram_login_error(url, last_exc):
        if _check_instagram_oembed_gating(url) == "geoblock_required":
            raise RuntimeError(_msg(lang, "ig_geoblocked")) from last_exc
        raise RuntimeError(_msg(lang, "ig_anon_blocked")) from last_exc
    raise last_exc


def _download_media_entries(
    yt_dlp: Any,
    url: str,
    mode: str,
    work_dir: Path,
    prefix: str,
    cookies_path: Path | None,
    base_dir: Path,
    lang: str = "pt",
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

    print(_msg(lang, "fetching_post"))
    tried_graphql = False
    info: dict[str, Any] | None = None

    if is_instagram_url(url) and cookies_path is None and not _yt_dlp_can_impersonate(yt_dlp):
        tried_graphql = True
        fetched = _fetch_instagram_graphql_product(url, yt_dlp=yt_dlp)
        if fetched is not None:
            shortcode, product_info = fetched
            with yt_dlp.YoutubeDL(info_opts) as ydl:
                info = _build_info_from_ig_product(yt_dlp, ydl, product_info, shortcode)

    if info is None:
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
                    if is_instagram_url(url) and not tried_graphql and _is_instagram_login_error(url, exc2):
                        fetched = _fetch_instagram_graphql_product(url, yt_dlp=yt_dlp)
                        if fetched is not None:
                            shortcode, product_info = fetched
                            with yt_dlp.YoutubeDL(info_opts) as ydl:
                                info = _build_info_from_ig_product(yt_dlp, ydl, product_info, shortcode)
                    if info is None:
                        if _is_instagram_login_error(url, exc2):
                            raise RuntimeError(_msg(lang, "ig_post_blocked_cookies")) from exc2
                        raise exc2
            elif _is_instagram_login_error(url, exc):
                if not tried_graphql:
                    fetched = _fetch_instagram_graphql_product(url, yt_dlp=yt_dlp)
                    if fetched is not None:
                        shortcode, product_info = fetched
                        with yt_dlp.YoutubeDL(info_opts) as ydl:
                            info = _build_info_from_ig_product(yt_dlp, ydl, product_info, shortcode)
                if info is None:
                    if _check_instagram_oembed_gating(url) == "geoblock_required":
                        raise RuntimeError(_msg(lang, "ig_geoblocked")) from exc
                    raise RuntimeError(_msg(lang, "ig_post_blocked")) from exc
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
            slide_opts = build_ytdlp_options(mode, slide_outtmpl, progress_hook=_make_progress_hook(lang))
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
            downloaded = _find_downloaded_file(work_dir, slide_prefix, lang=lang)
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
        raise FileNotFoundError(_msg(lang, "no_media_found"))

    if len(saved_paths) > 1:
        media_type = "carousel"
    elif has_photo and not has_video:
        media_type = "photo"
    else:
        media_type = "video"

    print(_msg(lang, "done_returning"))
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
    lang: str = "pt",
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
    print(_msg(lang, "done_returning"))
    return {
        "status": "ok",
        "file_path": rel_path,
        "file_paths": [rel_path],
        "media_type": "photo",
        "count": 1,
        "title": "Photo" if lang == "en" else "Foto",
    }


def _run_download(mode: str, url: str, base_dir: Path, lang: str = "pt") -> dict[str, Any]:
    _configure_ssl_certs()
    work_dir = get_work_dir(base_dir)
    try:
        yt_dlp = _import_yt_dlp()
    except ModuleNotFoundError as exc:
        clear_deps_marker(work_dir)
        raise RuntimeError(_msg(lang, "missing_ytdlp")) from exc

    version = str(getattr(yt_dlp.version, "__version__", "unknown"))
    mark_deps_ready(work_dir, version)

    normalized_url = normalize_url(url)
    if is_instagram_url(normalized_url) and "/share/" in normalized_url.lower():
        normalized_url = resolve_instagram_url(normalized_url)
    cookies_path = find_cookies_file(work_dir)

    digest = hashlib.md5(f"{mode}:{normalized_url}".encode("utf-8")).hexdigest()[:12]
    prefix = f"dl_{digest}"
    cleanup_downloads(work_dir)

    if mode in VIDEO_MODES and is_instagram_post_url(normalized_url):
        return _download_media_entries(
            yt_dlp, normalized_url, mode, work_dir, prefix, cookies_path, base_dir, lang=lang
        )

    if mode in VIDEO_MODES and is_facebook_photo_url(normalized_url):
        fb_photo = _download_og_image_fallback(normalized_url, work_dir, prefix, base_dir, lang=lang)
        if fb_photo is not None:
            return fb_photo

    outtmpl = str(work_dir / f"{prefix}.%(ext)s")
    opts = build_ytdlp_options(mode, outtmpl, progress_hook=_make_progress_hook(lang))

    print(_msg(lang, "fetching_video"))
    try:
        info = _download_with_fallbacks(yt_dlp, opts, mode, normalized_url, cookies_path, lang=lang)
    except Exception as exc:
        msg = str(exc).lower()
        if mode in VIDEO_MODES and _is_no_video_error(exc):
            return _download_media_entries(
                yt_dlp, normalized_url, mode, work_dir, prefix, cookies_path, base_dir, lang=lang
            )
        if mode in VIDEO_MODES and is_facebook_url(normalized_url):
            if "unsupported url" in msg or "no video" in msg:
                fb_photo = _download_og_image_fallback(normalized_url, work_dir, prefix, base_dir, lang=lang)
                if fb_photo is not None:
                    return fb_photo
            if cookies_path is None and _is_facebook_login_error(normalized_url, exc):
                raise RuntimeError(_msg(lang, "fb_login")) from exc
        raise

    title = str(info.get("title") or ("media" if lang == "en" else "midia")).strip()
    downloaded = _find_downloaded_file(work_dir, prefix, lang=lang)

    if mode in VIDEO_MODES:
        print(_msg(lang, "optimizing_ios"))
        downloaded = ensure_ios_compatible(downloaded)
        media_type = "video"
    else:
        media_type = "audio"

    rel_path = downloaded.relative_to(base_dir).as_posix()
    print(_msg(lang, "done_returning"))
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
        "--lang",
        default="pt",
        choices=["pt", "en"],
        help="Idioma das mensagens (pt ou en).",
    )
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
    lang = args.lang
    base_dir = Path(args.base_dir).resolve() if args.base_dir else Path.cwd()
    _clear_terminal_if_available()
    print(f"=== {args.shortcut_name} ===")

    target_url = ""
    try:
        if args.mode == "update":
            work_dir = get_work_dir(base_dir)
            if args.skip_pip:
                print(_msg(lang, "validating_pkgs"))
                try:
                    yt_dlp = _import_yt_dlp()
                except ModuleNotFoundError as exc:
                    clear_deps_marker(work_dir)
                    raise RuntimeError(_msg(lang, "import_fail")) from exc
                version = str(getattr(yt_dlp.version, "__version__", "unknown"))
            else:
                print(_msg(lang, "updating_engine"))
                version = install_or_update_dependencies()
            mark_deps_ready(work_dir, version)
            msg = _msg(lang, "updated_ok", version=version)
            newer_tag = check_latest_shortcut_version()
            if newer_tag:
                msg += _msg(lang, "update_avail_suffix", tag=newer_tag)
            payload: dict[str, Any] = {
                "status": "updated",
                "message": msg,
            }
        else:
            target_url = decode_url(url=args.url, url_b64=args.url_b64, url_enc=args.url_enc)
            payload = _run_download(args.mode, target_url, base_dir, lang=lang)
    except Exception as exc:
        payload = {
            "status": "error",
            "message": translate_user_error(exc, url=target_url, lang=lang),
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
