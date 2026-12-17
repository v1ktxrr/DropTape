#!/usr/bin/env python3
"""Cross-platform Native Messaging installer for DropTape (macOS, Linux, Windows)."""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from typing import Callable

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import droptape_host

EXT_ID_RE = re.compile(r"^[a-p]{32}$")
ORIGIN_RE = re.compile(r"^chrome-extension://([a-p]{32})/$")
HOST_NAME = "com.droptape.host"

WINDOWS_REG_KEYS = [
    rf"Software\Google\Chrome\NativeMessagingHosts\{HOST_NAME}",
    rf"Software\Chromium\NativeMessagingHosts\{HOST_NAME}",
    rf"Software\BraveSoftware\Brave-Browser\NativeMessagingHosts\{HOST_NAME}",
    rf"Software\Microsoft\Edge\NativeMessagingHosts\{HOST_NAME}",
]


def get_browser_scan_roots(
    platform_name: str,
    home: str,
    env: dict[str, str] | None = None,
) -> list[str]:
    """Return Chromium profile directories to scan for DropTape's extension ID."""
    e = env if env is not None else os.environ
    if platform_name == "darwin":
        app_support = os.path.join(home, "Library", "Application Support")
        return [
            os.path.join(app_support, "Google", "Chrome"),
            os.path.join(app_support, "Chromium"),
            os.path.join(app_support, "BraveSoftware", "Brave-Browser"),
            os.path.join(app_support, "Microsoft Edge"),
            os.path.join(app_support, "Arc", "User Data"),
            os.path.join(app_support, "Vivaldi"),
        ]

    if platform_name == "win32":
        local_app = e.get("LOCALAPPDATA") or os.path.join(home, "AppData", "Local")
        roaming_app = e.get("APPDATA") or os.path.join(home, "AppData", "Roaming")
        roots = [
            os.path.join(local_app, "Google", "Chrome", "User Data"),
            os.path.join(local_app, "Chromium", "User Data"),
            os.path.join(local_app, "BraveSoftware", "Brave-Browser", "User Data"),
            os.path.join(local_app, "Microsoft", "Edge", "User Data"),
            os.path.join(local_app, "Arc", "User Data"),
            os.path.join(local_app, "Vivaldi", "User Data"),
            os.path.join(roaming_app, "Opera Software", "Opera Stable"),
            os.path.join(roaming_app, "Opera Software", "Opera GX Stable"),
        ]
        arc_glob = os.path.join(
            local_app, "Packages", "TheBrowserCompany.Arc_*", "LocalCache", "Local", "Arc", "User Data"
        )
        roots.extend(sorted(glob.glob(arc_glob)))
        return roots

    # Linux and other POSIX systems
    xdg_config = e.get("XDG_CONFIG_HOME") or os.path.join(home, ".config")
    return [
        os.path.join(xdg_config, "google-chrome"),
        os.path.join(xdg_config, "google-chrome-beta"),
        os.path.join(xdg_config, "chromium"),
        os.path.join(xdg_config, "BraveSoftware", "Brave-Browser"),
        os.path.join(xdg_config, "microsoft-edge"),
        os.path.join(xdg_config, "vivaldi"),
        os.path.join(xdg_config, "opera"),
    ]


def get_posix_manifest_targets(
    platform_name: str,
    home: str,
    env: dict[str, str] | None = None,
) -> tuple[str, list[str]]:
    """Return (primary_dir, other_dirs) where NativeMessagingHosts manifests live on macOS/Linux."""
    e = env if env is not None else os.environ
    if platform_name == "darwin":
        app_support = os.path.join(home, "Library", "Application Support")
        primary = os.path.join(app_support, "Google", "Chrome", "NativeMessagingHosts")
        others = [
            os.path.join(app_support, "Chromium", "NativeMessagingHosts"),
            os.path.join(app_support, "BraveSoftware", "Brave-Browser", "NativeMessagingHosts"),
            os.path.join(app_support, "Microsoft Edge", "NativeMessagingHosts"),
            os.path.join(app_support, "Arc", "User Data", "NativeMessagingHosts"),
            os.path.join(app_support, "Vivaldi", "NativeMessagingHosts"),
        ]
        return primary, others

    xdg_config = e.get("XDG_CONFIG_HOME") or os.path.join(home, ".config")
    primary = os.path.join(xdg_config, "google-chrome", "NativeMessagingHosts")
    others = [
        os.path.join(xdg_config, "google-chrome-beta", "NativeMessagingHosts"),
        os.path.join(xdg_config, "chromium", "NativeMessagingHosts"),
        os.path.join(xdg_config, "BraveSoftware", "Brave-Browser", "NativeMessagingHosts"),
        os.path.join(xdg_config, "microsoft-edge", "NativeMessagingHosts"),
        os.path.join(xdg_config, "vivaldi", "NativeMessagingHosts"),
        os.path.join(xdg_config, "opera", "NativeMessagingHosts"),
    ]
    return primary, others


def _scan_settings(settings_dict: object, found_ids: set[str]) -> None:
    if not isinstance(settings_dict, dict):
        return
    for eid, info in settings_dict.items():
        if not isinstance(eid, str) or not EXT_ID_RE.fullmatch(eid):
            continue
        if not isinstance(info, dict):
            continue
        path = str(info.get("path", ""))
        manifest = info.get("manifest") or {}
        name = str(manifest.get("name", "")) if isinstance(manifest, dict) else ""
        if "droptape" in path.lower() or name == "DropTape":
            found_ids.add(eid)


def detect_extension_ids(roots: list[str], explicit_id: str = "") -> list[str]:
    """Find installed DropTape extension IDs across Chromium profile Preferences files."""
    ids: set[str] = set()
    cleaned_explicit = explicit_id.strip()
    if cleaned_explicit:
        if not EXT_ID_RE.fullmatch(cleaned_explicit):
            raise ValueError(f"ID de extensão inválido: '{cleaned_explicit}'")
        ids.add(cleaned_explicit)

    for base in roots:
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            rel = os.path.relpath(dirpath, base)
            depth = 0 if rel == "." else rel.count(os.sep) + 1
            if depth > 2:
                dirnames[:] = []
                continue
            for fname in filenames:
                if fname not in ("Preferences", "Secure Preferences"):
                    continue
                fpath = os.path.join(dirpath, fname)
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as handle:
                        data = json.load(handle)
                    _scan_settings(data.get("extensions", {}).get("settings"), ids)
                except Exception:
                    pass

    return sorted(ids)


def read_existing_manifest_ids(manifest_files: list[str]) -> list[str]:
    """Extract previously authorized Chromium extension IDs from existing host manifests."""
    ids: set[str] = set()
    for mpath in manifest_files:
        if not os.path.isfile(mpath):
            continue
        try:
            with open(mpath, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            origins = data.get("allowed_origins") or []
            if not isinstance(origins, list):
                continue
            for origin in origins:
                if isinstance(origin, str):
                    match = ORIGIN_RE.fullmatch(origin.strip())
                    if match:
                        ids.add(match.group(1))
        except Exception:
            pass
    return sorted(ids)


def build_manifest_json(template_path: str, host_path: str, extension_ids: list[str]) -> str:
    """Render com.droptape.host.json from template with target host path and allowed origins."""
    with open(template_path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    data["path"] = host_path
    data["allowed_origins"] = [f"chrome-extension://{eid}/" for eid in extension_ids]
    return json.dumps(data, indent=2) + "\n"


def build_windows_wrapper(python_bin: str) -> str:
    """Build CRLF batch wrapper so Chrome on Windows can invoke the Python host reliably."""
    return f'@echo off\r\n"{python_bin}" -u "%~dp0droptape_host.py" %*\r\n'


def _write_windows_registry_keys(manifest_path: str, reg_keys: list[str]) -> list[str]:
    import winreg

    written: list[str] = []
    for subkey in reg_keys:
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, subkey) as key:
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, manifest_path)
        written.append(f"HKCU\\{subkey}")
    return written


def _rewrite_shebang(host_path: str, python_bin: str) -> None:
    with open(host_path, "r", encoding="utf-8") as handle:
        lines = handle.readlines()
    shebang = f"#!{python_bin}\n"
    if lines and lines[0].startswith("#!"):
        lines[0] = shebang
    else:
        lines.insert(0, shebang)
    with open(host_path, "w", encoding="utf-8") as handle:
        handle.writelines(lines)


def _dependency_install_hint(platform_name: str) -> tuple[str, str]:
    if platform_name == "darwin":
        return "brew install yt-dlp", "brew install ffmpeg"
    if platform_name == "win32":
        return "winget install yt-dlp.yt-dlp", "winget install Gyan.FFmpeg"
    return "sudo apt install yt-dlp  (ou pipx install yt-dlp)", "sudo apt install ffmpeg"


def _find_binary_with_extra_paths(
    name: str,
    platform_name: str,
    env: dict[str, str] | None = None,
) -> str | None:
    extra = droptape_host.get_extra_paths(platform_name=platform_name, env=env)
    e = env if env is not None else os.environ
    current = e.get("PATH", "")
    merged_path = os.pathsep.join(extra + ([current] if current else []))
    return shutil.which(name, path=merged_path)


def install_host(
    *,
    platform_name: str | None = None,
    home: str | None = None,
    env: dict[str, str] | None = None,
    src_host: str | None = None,
    template_path: str | None = None,
    python_bin: str | None = None,
    explicit_id: str = "",
    registry_writer: Callable[[str, list[str]], list[str]] | None = None,
    kill_stale: bool = True,
    quiet: bool = False,
) -> dict[str, object]:
    """Install DropTape native messaging host and browser manifests for the active OS."""
    plat = platform_name or sys.platform
    user_home = home or os.path.expanduser("~")
    e = env if env is not None else os.environ
    py_bin = python_bin or sys.executable
    host_src = src_host or os.path.join(SCRIPT_DIR, "droptape_host.py")
    tpl_path = template_path or os.path.join(SCRIPT_DIR, "host_manifest.template.json")

    if not os.path.isfile(host_src):
        raise FileNotFoundError(f"Host não encontrado: {host_src}")
    if not os.path.isfile(tpl_path):
        raise FileNotFoundError(f"Template não encontrado: {tpl_path}")

    target_dir = os.path.join(user_home, ".droptape")
    target_host = os.path.join(target_dir, "droptape_host.py")
    os.makedirs(target_dir, exist_ok=True)
    shutil.copyfile(host_src, target_host)

    wrapper_path: str | None = None
    if plat == "win32":
        wrapper_path = os.path.join(target_dir, "droptape_host.bat")
        with open(wrapper_path, "w", encoding="utf-8", newline="") as handle:
            handle.write(build_windows_wrapper(py_bin))
        manifest_host_path = wrapper_path
    else:
        _rewrite_shebang(target_host, py_bin)
        os.chmod(target_host, 0o755)
        if plat == "darwin":
            subprocess.run(
                ["xattr", "-c", target_host],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        if kill_stale:
            subprocess.run(
                ["pkill", "-f", r"\.droptape/droptape_host\.py"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        manifest_host_path = target_host

    roots = get_browser_scan_roots(plat, user_home, env=e)
    detected_ids = detect_extension_ids(roots, explicit_id=explicit_id)

    if plat == "win32":
        existing_manifest_candidates = [os.path.join(target_dir, f"{HOST_NAME}.json")]
    else:
        primary_dir, other_dirs = get_posix_manifest_targets(plat, user_home, env=e)
        existing_manifest_candidates = [
            os.path.join(browser_dir, f"{HOST_NAME}.json") for browser_dir in ([primary_dir] + other_dirs)
        ]

    preserved_ids = read_existing_manifest_ids(existing_manifest_candidates)
    extension_ids = sorted(set(detected_ids) | set(preserved_ids))
    if not extension_ids:
        usage_cmd = "install.bat <EXTENSION_ID>" if plat == "win32" else "./install.sh <EXTENSION_ID>"
        raise RuntimeError(
            "Nenhum ID da extensão DropTape encontrado nos perfis do Chrome/Brave/Edge/Arc.\n"
            "Carregue a pasta extension/ em chrome://extensions e rode o instalador novamente,\n"
            f"ou informe o ID manualmente: {usage_cmd}"
        )

    manifest_json = build_manifest_json(tpl_path, manifest_host_path, extension_ids)
    manifest_paths: list[str] = []
    registry_keys: list[str] = []

    if plat == "win32":
        win_manifest_path = os.path.join(target_dir, f"{HOST_NAME}.json")
        with open(win_manifest_path, "w", encoding="utf-8", newline="") as handle:
            handle.write(manifest_json)
        manifest_paths.append(win_manifest_path)
        writer = registry_writer or _write_windows_registry_keys
        registry_keys = writer(win_manifest_path, WINDOWS_REG_KEYS)
    else:
        primary_dir, other_dirs = get_posix_manifest_targets(plat, user_home, env=e)
        existing_others = [d for d in other_dirs if os.path.isdir(os.path.dirname(d))]
        target_dirs: list[str] = []
        if plat == "darwin" or os.path.isdir(os.path.dirname(primary_dir)) or not existing_others:
            target_dirs.append(primary_dir)
        target_dirs.extend(existing_others)

        for target_browser_dir in target_dirs:
            os.makedirs(target_browser_dir, exist_ok=True)
            out_path = os.path.join(target_browser_dir, f"{HOST_NAME}.json")
            with open(out_path, "w", encoding="utf-8") as handle:
                handle.write(manifest_json)
            manifest_paths.append(out_path)

    yt_dlp_bin = _find_binary_with_extra_paths("yt-dlp", plat, env=e)
    ffmpeg_bin = _find_binary_with_extra_paths("ffmpeg", plat, env=e)

    if not quiet:
        print(f"✓ Host copiado para: {target_host}")
        if wrapper_path:
            print(f"✓ Launcher Windows criado em: {wrapper_path}")
        print("✓ IDs autorizados:")
        for eid in extension_ids:
            print(f"  - {eid}")
        for mpath in manifest_paths:
            print(f"✓ Manifesto gravado em: {mpath}")
        for rkey in registry_keys:
            print(f"✓ Registro gravado em: {rkey}")

        print("")
        print("Verificando dependências:")
        yt_hint, ff_hint = _dependency_install_hint(plat)
        if yt_dlp_bin:
            yt_ver = ""
            try:
                yt_ver = subprocess.check_output(
                    [yt_dlp_bin, "--no-update", "--version"],
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    stderr=subprocess.DEVNULL,
                    timeout=8,
                ).strip()
            except Exception:
                yt_ver = ""
            suffix = f" ({yt_ver})" if yt_ver else ""
            print(f"  ✓ yt-dlp: {yt_dlp_bin}{suffix}")
        else:
            print(f"  ! yt-dlp não encontrado no PATH. Instale com: {yt_hint}")

        if ffmpeg_bin:
            print(f"  ✓ ffmpeg: {ffmpeg_bin}")
        else:
            print(f"  ! ffmpeg não encontrado no PATH. Instale com: {ff_hint}")

        print("")
        print("Pronto! Abra o popup do DropTape no navegador.")

    return {
        "target_host": target_host,
        "wrapper_path": wrapper_path,
        "extension_ids": extension_ids,
        "manifest_paths": manifest_paths,
        "registry_keys": registry_keys,
        "yt_dlp_bin": yt_dlp_bin,
        "ffmpeg_bin": ffmpeg_bin,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="DropTape Native Messaging installer")
    sub = parser.add_subparsers(dest="command", required=True)
    install_cmd = sub.add_parser("install", help="Install native messaging host and manifests")
    install_cmd.add_argument("--extension-id", default="", help="Explicit 32-char Chromium extension ID")
    install_cmd.add_argument("--python-bin", default=sys.executable, help="Python executable path")

    args = parser.parse_args(argv)
    if args.command == "install":
        try:
            install_host(
                explicit_id=args.extension_id,
                python_bin=args.python_bin,
            )
        except Exception as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
