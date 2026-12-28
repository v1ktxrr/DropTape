#!/usr/bin/env python3
"""Gera e assina o atalho Apple Shortcuts (.shortcut) do DropTape para iPhone."""

from __future__ import annotations

import argparse
import os
import plistlib
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path
from typing import Any

SHORTCUT_VERSION = "1.3.1"
ASHELL_APPSTORE_URL = "https://apps.apple.com/app/a-shell-mini/id1543537943"
GITHUB_RELEASES_API = "https://api.github.com/repos/v1ktxrr/DropTape/releases/latest"
GITHUB_RELEASES_WEB = "https://github.com/v1ktxrr/DropTape/releases/latest"
GITHUB_RELEASES_DOWNLOAD_BASE = "https://github.com/v1ktxrr/DropTape/releases/download"

REPO_ROOT = Path(__file__).resolve().parents[2]
IOS_SHORTCUT_DIR = REPO_ROOT / "ios-shortcut"
DEFAULT_DOWNLOADER_PATH = IOS_SHORTCUT_DIR / "src" / "downloader.py"
DEFAULT_BUILD_DIR = IOS_SHORTCUT_DIR / "build"
DEFAULT_OUTPUT_DIR = IOS_SHORTCUT_DIR / "dist"
PIP_INSTALL_CMD = (
    "pip install -q --upgrade --only-binary=:all: --no-warn-script-location "
    "--disable-pip-version-check yt-dlp yt-dlp-ejs yt-dlp-apple-webkit-jsi mutagen certifi"
)

STRINGS: dict[str, dict[str, str]] = {
    "pt": {
        "import_default": "Perguntar sempre",
        "import_question": (
            "Modo de uso do DropTape:\n"
            "• Deixe como está para escolher vídeo ou áudio sempre\n"
            "• Ou digite 1 para Modo 1-Toque (baixa vídeo na melhor qualidade direto, sem menu)\n\n"
            "Dica: para YouTube e Instagram, instale o app gratuito a-Shell mini na App Store e abra-o 1 vez."
        ),
        "cb_audio_saved": "Áudio salvo: ",
        "cb_photos_saved": "Salvo no Fotos: ",
        "cb_error_title": "{name} — Erro",
        "up_to_date_msg": f"Você já está na versão mais recente do {{name}} (v{SHORTCUT_VERSION}).",
        "update_avail_prompt": "Nova versão disponível no GitHub! Deseja baixar e atualizar agora?",
        "btn_update_now": "Atualizar agora",
        "btn_later": "Agora não",
        "update_check_failed": "Não foi possível verificar atualizações agora. Confira sua conexão com a internet.",
        "home_paste": "📋 Colar link",
        "home_setup": "🛠️ Preparar / Atualizar motor",
        "home_import_cookies": "🍪 Importar cookies.txt",
        "cookies_import_prompt": "Selecione o arquivo cookies.txt (exportado pela extensão DropTape no PC ou navegador).",
        "cookies_import_ok": (
            "cookies.txt importado com sucesso! Reels com restrição de idade/país e perfis privados que você segue "
            "já estão liberados."
        ),
        "home_check_update": "🔄 Verificar atualização",
        "home_install_ashell": "📲 Instalar a-Shell mini (App Store)",
        "home_help": "❓ Como usar",
        "btn_cancel": "Cancelar",
        "paste_prompt": "Cole o link do vídeo ou post (YouTube, Instagram, TikTok, X, Facebook, Reddit):",
        "invalid_pasted_link": "Nenhum link válido (http/https) foi encontrado no texto informado.",
        "help_message": (
            "Como usar o DropTape:\n\n"
            "1. No YouTube, Instagram, TikTok, X, Facebook ou Reddit, toque em Compartilhar e escolha {name}.\n"
            "2. Ou copie o link e toque no {name} no app Atalhos.\n\n"
            "Para YouTube e Instagram:\n"
            "• Instale o app gratuito a-Shell mini na App Store e abra-o 1 vez.\n"
            "• Na 1ª execução, o motor é preparado sozinho (~30s)."
        ),
        "download_prompt": "Baixar com {name}",
        "menu_best": "🎬 Baixar Vídeo (Melhor)",
        "menu_720": "📱 Vídeo Leve (720p)",
        "menu_mp3": "🎵 Só Áudio (MP3)",
        "menu_more": "⚙️ Mais opções...",
        "menu_1080": "🎥 Vídeo Full HD (1080p)",
        "menu_m4a": "🎧 Só Áudio (M4A Apple)",
        "menu_update": "🛠️ Atualizar motor (yt-dlp)",
        "notif_x_video": "Vídeo do X salvo no Fotos.",
        "notif_x_photos": "Foto(s) do X salva(s) no Fotos.",
        "notif_tiktok_video": "Vídeo do TikTok salvo no Fotos.",
        "notif_tiktok_photos": "Foto(s) do TikTok salva(s) no Fotos.",
        "notif_reddit_video": "Vídeo do Reddit salvo no Fotos.",
        "shell_updating": "=== {name}: Atualizando motor (pode levar ~30s)... ===",
        "shell_bootstrapping": "=== {name}: Preparando pela 1a vez (aguarde ~30s)... ===",
        "ashell_missing_prompt": (
            "O app gratuito a-Shell mini precisa estar instalado e aberto 1 vez para baixar deste site.\n\n"
            "Deseja abrir na App Store?"
        ),
    },
    "en": {
        "import_default": "Ask every time",
        "import_question": (
            "DropTape mode:\n"
            "• Keep default to choose video or audio each time\n"
            "• Or type 1 for 1-Tap Mode (saves best-quality video immediately with no menu)\n\n"
            "Tip: For YouTube & Instagram, install the free a-Shell mini app from the App Store and open it once."
        ),
        "cb_audio_saved": "Audio saved: ",
        "cb_photos_saved": "Saved to Photos: ",
        "cb_error_title": "{name} — Error",
        "up_to_date_msg": f"You are already on the latest version of {{name}} (v{SHORTCUT_VERSION}).",
        "update_avail_prompt": "A new version is available on GitHub! Download and update now?",
        "btn_update_now": "Update now",
        "btn_later": "Not now",
        "update_check_failed": "Could not check for updates right now. Please check your internet connection.",
        "home_paste": "📋 Paste link",
        "home_setup": "🛠️ Setup / Update engine",
        "home_import_cookies": "🍪 Import cookies.txt",
        "cookies_import_prompt": "Select your cookies.txt file (exported from the DropTape desktop extension or browser).",
        "cookies_import_ok": (
            "cookies.txt imported successfully! Age/country-restricted Reels and private accounts you follow "
            "are now unlocked."
        ),
        "home_check_update": "🔄 Check for updates",
        "home_install_ashell": "📲 Install a-Shell mini (App Store)",
        "home_help": "❓ How to use",
        "btn_cancel": "Cancel",
        "paste_prompt": "Paste the video or post link (YouTube, Instagram, TikTok, X, Facebook, Reddit):",
        "invalid_pasted_link": "No valid link (http/https) was found in the text you entered.",
        "help_message": (
            "How to use DropTape:\n\n"
            "1. In YouTube, Instagram, TikTok, X, Facebook, or Reddit, tap Share and choose {name}.\n"
            "2. Or copy a link and run {name} from the Shortcuts app.\n\n"
            "For YouTube & Instagram:\n"
            "• Install the free a-Shell mini app from the App Store and open it once.\n"
            "• On your first run, the engine installs automatically (~30s)."
        ),
        "download_prompt": "Download with {name}",
        "menu_best": "🎬 Download Video (Best)",
        "menu_720": "📱 Compact Video (720p)",
        "menu_mp3": "🎵 Audio Only (MP3)",
        "menu_more": "⚙️ More options...",
        "menu_1080": "🎥 Full HD Video (1080p)",
        "menu_m4a": "🎧 Audio Only (M4A Apple)",
        "menu_update": "🛠️ Update engine (yt-dlp)",
        "notif_x_video": "X video saved to Photos.",
        "notif_x_photos": "X photo(s) saved to Photos.",
        "notif_tiktok_video": "TikTok video saved to Photos.",
        "notif_tiktok_photos": "TikTok photo(s) saved to Photos.",
        "notif_reddit_video": "Reddit video saved to Photos.",
        "shell_updating": "=== {name}: Updating engine (~30s)... ===",
        "shell_bootstrapping": "=== {name}: First-time setup (~30s)... ===",
        "ashell_missing_prompt": (
            "The free a-Shell mini app must be installed and opened once to download from this site.\n\n"
            "Open in the App Store?"
        ),
    },
}


def new_uuid() -> str:
    return str(uuid.uuid4()).upper()


def _utf16_len(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def action_output_ref(
    output_uuid: str,
    output_name: str,
    aggrandizements: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    ref: dict[str, Any] = {
        "OutputName": output_name,
        "OutputUUID": output_uuid,
        "Type": "ActionOutput",
    }
    if aggrandizements is not None:
        ref["Aggrandizements"] = aggrandizements
    return ref


def variable_ref(
    variable_name: str,
    aggrandizements: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    ref: dict[str, Any] = {
        "Type": "Variable",
        "VariableName": variable_name,
    }
    if aggrandizements is not None:
        ref["Aggrandizements"] = aggrandizements
    return ref


def extension_input_ref(aggrandizements: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    ref: dict[str, Any] = {"Type": "ExtensionInput"}
    if aggrandizements is not None:
        ref["Aggrandizements"] = aggrandizements
    return ref


def token_attachment(ref: dict[str, Any]) -> dict[str, Any]:
    return {
        "Value": ref,
        "WFSerializationType": "WFTextTokenAttachment",
    }


def make_token_string(parts: list[str | dict[str, Any]]) -> dict[str, Any]:
    """Constrói um WFTextTokenString calculando offsets exatos em unidades UTF-16."""
    buf: list[str] = []
    attachments: dict[str, dict[str, Any]] = {}
    offset = 0

    for part in parts:
        if isinstance(part, str):
            buf.append(part)
            offset += _utf16_len(part)
        else:
            attachments[f"{{{offset}, 1}}"] = part
            buf.append("\ufffc")
            offset += 1

    return {
        "Value": {
            "attachmentsByRange": attachments,
            "string": "".join(buf),
        },
        "WFSerializationType": "WFTextTokenString",
    }


def make_action(identifier: str, params: dict[str, Any]) -> dict[str, Any]:
    return {
        "WFWorkflowActionIdentifier": identifier,
        "WFWorkflowActionParameters": params,
    }


def _coerce_string(ref: dict[str, Any]) -> dict[str, Any]:
    updated = dict(ref)
    updated["Aggrandizements"] = [
        {
            "CoercionItemClass": "WFStringContentItem",
            "Type": "WFCoercionVariableAggrandizement",
        }
    ]
    return updated


def _shell_double_quote_inner(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("$", "\\$")
        .replace("`", "\\`")
    )


def build_shortcut_dict(
    shortcut_name: str = "DropTape",
    downloader_source: str | None = None,
    lang: str = "pt",
    callback_name: str | None = None,
) -> dict[str, Any]:
    """Constrói o dicionário completo do plist para o atalho do iPhone."""
    if lang not in STRINGS:
        raise ValueError(f"Idioma inválido: {lang}. Use 'pt' ou 'en'.")
    S = STRINGS[lang]

    if downloader_source is None:
        downloader_source = DEFAULT_DOWNLOADER_PATH.read_text(encoding="utf-8")

    actions: list[dict[str, Any]] = []
    asset_filename = f"{callback_name or shortcut_name}.shortcut"

    def add(identifier: str, **params: Any) -> str | None:
        actions.append(make_action(identifier, params))
        return params.get("UUID")

    def t(key: str) -> str:
        return S[key].format(name=shortcut_name)

    def set_mode(mode_value: str, is_video: str) -> None:
        m_uuid = new_uuid()
        add("is.workflow.actions.gettext", UUID=m_uuid, WFTextActionText=mode_value)
        add(
            "is.workflow.actions.setvariable",
            WFInput=token_attachment(action_output_ref(m_uuid, "Text", [])),
            WFVariableName="selectedMode",
        )
        v_uuid = new_uuid()
        add("is.workflow.actions.gettext", UUID=v_uuid, WFTextActionText=is_video)
        add(
            "is.workflow.actions.setvariable",
            WFInput=token_attachment(action_output_ref(v_uuid, "Text", [])),
            WFVariableName="isVideoMode",
        )

    def add_open_app_store() -> None:
        url_uuid = new_uuid()
        add(
            "is.workflow.actions.url",
            UUID=url_uuid,
            CustomOutputName="appStoreUrl",
            WFURLActionURL=ASHELL_APPSTORE_URL,
        )
        add(
            "is.workflow.actions.openurl",
            UUID=new_uuid(),
            WFInput=token_attachment(action_output_ref(url_uuid, "appStoreUrl")),
        )
        add("is.workflow.actions.exit", WFResult={})

    def add_import_cookies_flow() -> None:
        ck_dir_raw_uuid = new_uuid()
        add(
            "AsheKube.app.a-Shell-mini.ExecuteCommandIntent",
            UUID=ck_dir_raw_uuid,
            CustomOutputName="cookiesGroupDirRaw",
            ShowWhenRun=False,
            command="pwd",
            keepGoing=True,
            openWindow="close",
        )
        ck_dir_uuid = new_uuid()
        add(
            "is.workflow.actions.text.replace",
            UUID=ck_dir_uuid,
            CustomOutputName="cookiesGroupDir",
            WFInput=make_token_string([action_output_ref(ck_dir_raw_uuid, "cookiesGroupDirRaw", [])]),
            WFReplaceTextCaseSensitive=False,
            WFReplaceTextFind=r"[\r\n]+",
            WFReplaceTextRegularExpression=True,
            WFReplaceTextReplace="",
        )
        has_ashell_ck_group = new_uuid()
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_ashell_ck_group,
            WFControlFlowMode=0,
            WFCondition=100,
            WFInput={
                "Type": "Variable",
                "Variable": token_attachment(
                    _coerce_string(action_output_ref(ck_dir_uuid, "cookiesGroupDir"))
                ),
            },
        )
        add(
            "is.workflow.actions.alert",
            WFAlertActionTitle=shortcut_name,
            WFAlertActionMessage=S["cookies_import_prompt"],
            WFAlertActionCancelButtonShown=True,
        )
        pick_ck_uuid = new_uuid()
        add(
            "is.workflow.actions.file.select",
            UUID=pick_ck_uuid,
            CustomOutputName="pickedCookies",
            SelectMultiple=False,
        )
        has_ck_group = new_uuid()
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_ck_group,
            WFControlFlowMode=0,
            WFCondition=100,
            WFInput={
                "Type": "Variable",
                "Variable": token_attachment(action_output_ref(pick_ck_uuid, "pickedCookies")),
            },
        )
        named_ck_uuid = new_uuid()
        add(
            "is.workflow.actions.setitemname",
            UUID=named_ck_uuid,
            CustomOutputName="cookiesFile",
            WFDontIncludeFileExtension=True,
            WFInput=token_attachment(action_output_ref(pick_ck_uuid, "pickedCookies")),
            WFName="cookies.txt",
        )
        add(
            "AsheKube.app.a-Shell-mini.PutFileIntent",
            UUID=new_uuid(),
            ShowWhenRun=False,
            file=token_attachment(action_output_ref(named_ck_uuid, "cookiesFile")),
            overwrite=True,
        )
        add(
            "AsheKube.app.a-Shell-mini.ExecuteCommandIntent",
            UUID=new_uuid(),
            ShowWhenRun=False,
            command="mkdir -p DropTape && cp cookies.txt DropTape/cookies.txt",
            keepGoing=True,
            openWindow="close",
        )
        add(
            "is.workflow.actions.alert",
            WFAlertActionTitle=shortcut_name,
            WFAlertActionMessage=S["cookies_import_ok"],
            WFAlertActionCancelButtonShown=False,
        )
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_ck_group,
            UUID=new_uuid(),
            WFControlFlowMode=2,
        )
        add("is.workflow.actions.exit", WFResult={})
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_ashell_ck_group,
            WFControlFlowMode=1,
        )
        missing_ck_menu_group = new_uuid()
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=missing_ck_menu_group,
            WFControlFlowMode=0,
            WFMenuPrompt=S["ashell_missing_prompt"],
            WFMenuItems=[S["home_install_ashell"], S["btn_cancel"]],
        )
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=missing_ck_menu_group,
            WFControlFlowMode=1,
            WFMenuItemTitle=S["home_install_ashell"],
        )
        add_open_app_store()
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=missing_ck_menu_group,
            WFControlFlowMode=1,
            WFMenuItemTitle=S["btn_cancel"],
        )
        add("is.workflow.actions.exit", WFResult={})
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=missing_ck_menu_group,
            UUID=new_uuid(),
            WFControlFlowMode=2,
        )
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_ashell_ck_group,
            UUID=new_uuid(),
            WFControlFlowMode=2,
        )

    def add_check_update_flow() -> None:
        gh_resp_uuid = new_uuid()
        add(
            "is.workflow.actions.downloadurl",
            UUID=gh_resp_uuid,
            CustomOutputName="ghReleaseJson",
            ShowHeaders=True,
            WFHTTPHeaders={
                "Value": {
                    "WFDictionaryFieldValueItems": [
                        {
                            "WFItemType": 0,
                            "WFKey": {"Value": {"string": "Accept"}, "WFSerializationType": "WFTextTokenString"},
                            "WFValue": {
                                "Value": {"string": "application/vnd.github+json"},
                                "WFSerializationType": "WFTextTokenString",
                            },
                        },
                        {
                            "WFItemType": 0,
                            "WFKey": {"Value": {"string": "User-Agent"}, "WFSerializationType": "WFTextTokenString"},
                            "WFValue": {
                                "Value": {"string": "DropTape-iOS"},
                                "WFSerializationType": "WFTextTokenString",
                            },
                        },
                    ]
                },
                "WFSerializationType": "WFDictionaryFieldValue",
            },
            WFURL=make_token_string([GITHUB_RELEASES_API]),
        )
        gh_dict_uuid = new_uuid()
        add(
            "is.workflow.actions.detect.dictionary",
            UUID=gh_dict_uuid,
            CustomOutputName="ghReleaseDict",
            WFInput=token_attachment(action_output_ref(gh_resp_uuid, "ghReleaseJson", [])),
        )
        tag_uuid = new_uuid()
        add(
            "is.workflow.actions.getvalueforkey",
            UUID=tag_uuid,
            CustomOutputName="latestTag",
            WFDictionaryKey="tag_name",
            WFGetDictionaryValueType="Value",
            WFInput=token_attachment(action_output_ref(gh_dict_uuid, "ghReleaseDict", [])),
        )
        body_uuid = new_uuid()
        add(
            "is.workflow.actions.getvalueforkey",
            UUID=body_uuid,
            CustomOutputName="releaseBody",
            WFDictionaryKey="body",
            WFGetDictionaryValueType="Value",
            WFInput=token_attachment(action_output_ref(gh_dict_uuid, "ghReleaseDict", [])),
        )
        html_url_uuid = new_uuid()
        add(
            "is.workflow.actions.getvalueforkey",
            UUID=html_url_uuid,
            CustomOutputName="releaseHtmlUrl",
            WFDictionaryKey="html_url",
            WFGetDictionaryValueType="Value",
            WFInput=token_attachment(action_output_ref(gh_dict_uuid, "ghReleaseDict", [])),
        )

        has_tag_group = new_uuid()
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_tag_group,
            WFControlFlowMode=0,
            WFCondition=100,
            WFInput={
                "Type": "Variable",
                "Variable": token_attachment(_coerce_string(action_output_ref(tag_uuid, "latestTag"))),
            },
        )

        same_ver_group = new_uuid()
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=same_ver_group,
            WFControlFlowMode=0,
            WFCondition=4,
            WFConditionalActionString=f"v{SHORTCUT_VERSION}",
            WFInput={
                "Type": "Variable",
                "Variable": token_attachment(_coerce_string(action_output_ref(tag_uuid, "latestTag"))),
            },
        )
        add(
            "is.workflow.actions.alert",
            WFAlertActionTitle=shortcut_name,
            WFAlertActionMessage=t("up_to_date_msg"),
            WFAlertActionCancelButtonShown=False,
        )
        add("is.workflow.actions.exit", WFResult={})

        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=same_ver_group,
            WFControlFlowMode=1,
        )
        ic_match_uuid = new_uuid()
        add(
            "is.workflow.actions.text.match",
            UUID=ic_match_uuid,
            CustomOutputName="icloudMatch",
            WFMatchTextCaseSensitive=False,
            WFMatchTextPattern=r"https://www\.icloud\.com/shortcuts/[A-Za-z0-9]+",
            text=make_token_string([action_output_ref(body_uuid, "releaseBody", [])]),
        )
        ic_url_uuid = new_uuid()
        add(
            "is.workflow.actions.getitemfromlist",
            UUID=ic_url_uuid,
            CustomOutputName="icloudUpdateUrl",
            WFItemSpecifier="First Item",
            WFInput=token_attachment(action_output_ref(ic_match_uuid, "icloudMatch")),
        )

        upd_menu_group = new_uuid()
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=upd_menu_group,
            WFControlFlowMode=0,
            WFMenuPrompt=make_token_string(
                [S["update_avail_prompt"], " (", action_output_ref(tag_uuid, "latestTag", []), ")"]
            ),
            WFMenuItems=[S["btn_update_now"], S["btn_later"]],
        )
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=upd_menu_group,
            WFControlFlowMode=1,
            WFMenuItemTitle=S["btn_update_now"],
        )
        has_ic_group = new_uuid()
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_ic_group,
            WFControlFlowMode=0,
            WFCondition=100,
            WFInput={
                "Type": "Variable",
                "Variable": token_attachment(
                    _coerce_string(action_output_ref(ic_url_uuid, "icloudUpdateUrl"))
                ),
            },
        )
        add(
            "is.workflow.actions.openurl",
            UUID=new_uuid(),
            WFInput=token_attachment(action_output_ref(ic_url_uuid, "icloudUpdateUrl")),
        )
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_ic_group,
            WFControlFlowMode=1,
        )
        dl_shortcut_uuid = new_uuid()
        add(
            "is.workflow.actions.downloadurl",
            UUID=dl_shortcut_uuid,
            CustomOutputName="shortcutUpdateFile",
            ShowHeaders=False,
            WFURL=make_token_string(
                [
                    f"{GITHUB_RELEASES_DOWNLOAD_BASE}/",
                    action_output_ref(tag_uuid, "latestTag", []),
                    f"/{asset_filename}",
                ]
            ),
        )
        has_dl_group = new_uuid()
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_dl_group,
            WFControlFlowMode=0,
            WFCondition=100,
            WFInput={
                "Type": "Variable",
                "Variable": token_attachment(
                    action_output_ref(dl_shortcut_uuid, "shortcutUpdateFile")
                ),
            },
        )
        named_shortcut_uuid = new_uuid()
        add(
            "is.workflow.actions.setitemname",
            UUID=named_shortcut_uuid,
            CustomOutputName="namedShortcutFile",
            WFDontIncludeFileExtension=True,
            WFInput=token_attachment(
                action_output_ref(dl_shortcut_uuid, "shortcutUpdateFile")
            ),
            WFName=asset_filename,
        )
        add(
            "is.workflow.actions.openin",
            UUID=new_uuid(),
            WFOpenInAskWhenRun=False,
            WFInput=token_attachment(
                action_output_ref(named_shortcut_uuid, "namedShortcutFile")
            ),
        )
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_dl_group,
            WFControlFlowMode=1,
        )
        has_html_group = new_uuid()
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_html_group,
            WFControlFlowMode=0,
            WFCondition=100,
            WFInput={
                "Type": "Variable",
                "Variable": token_attachment(
                    _coerce_string(action_output_ref(html_url_uuid, "releaseHtmlUrl"))
                ),
            },
        )
        add(
            "is.workflow.actions.openurl",
            UUID=new_uuid(),
            WFInput=token_attachment(action_output_ref(html_url_uuid, "releaseHtmlUrl")),
        )
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_html_group,
            WFControlFlowMode=1,
        )
        fallback_rel_uuid = new_uuid()
        add(
            "is.workflow.actions.url",
            UUID=fallback_rel_uuid,
            CustomOutputName="fallbackRelUrl",
            WFURLActionURL=GITHUB_RELEASES_WEB,
        )
        add(
            "is.workflow.actions.openurl",
            UUID=new_uuid(),
            WFInput=token_attachment(action_output_ref(fallback_rel_uuid, "fallbackRelUrl")),
        )
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_html_group,
            UUID=new_uuid(),
            WFControlFlowMode=2,
        )
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_dl_group,
            UUID=new_uuid(),
            WFControlFlowMode=2,
        )
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_ic_group,
            UUID=new_uuid(),
            WFControlFlowMode=2,
        )
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=upd_menu_group,
            WFControlFlowMode=1,
            WFMenuItemTitle=S["btn_later"],
        )
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=upd_menu_group,
            UUID=new_uuid(),
            WFControlFlowMode=2,
        )
        add("is.workflow.actions.exit", WFResult={})

        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=same_ver_group,
            UUID=new_uuid(),
            WFControlFlowMode=2,
        )

        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_tag_group,
            WFControlFlowMode=1,
        )
        add(
            "is.workflow.actions.alert",
            WFAlertActionTitle=shortcut_name,
            WFAlertActionMessage=S["update_check_failed"],
            WFAlertActionCancelButtonShown=False,
        )
        add("is.workflow.actions.exit", WFResult={})
        add(
            "is.workflow.actions.conditional",
            GroupingIdentifier=has_tag_group,
            UUID=new_uuid(),
            WFControlFlowMode=2,
        )

    # ActionIndex 0: Preferência de Modo 1-Toque (configurável via WFWorkflowImportQuestions)
    one_tap_pref_uuid = new_uuid()
    add(
        "is.workflow.actions.gettext",
        UUID=one_tap_pref_uuid,
        CustomOutputName="oneTapPref",
        WFTextActionText=S["import_default"],
    )

    # 1. Decodifica entrada para detectar se é um retorno (callback) do a-Shell mini
    decoded_uuid = new_uuid()
    add(
        "is.workflow.actions.urlencode",
        UUID=decoded_uuid,
        CustomOutputName="decodedInput",
        WFEncodeMode="Decode",
        WFInput=make_token_string([extension_input_ref([])]),
    )

    cb_dict_uuid = new_uuid()
    add(
        "is.workflow.actions.detect.dictionary",
        UUID=cb_dict_uuid,
        CustomOutputName="cbDict",
        WFInput=token_attachment(action_output_ref(decoded_uuid, "decodedInput", [])),
    )

    cb_flag_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=cb_flag_uuid,
        CustomOutputName="cbFlag",
        WFDictionaryKey="bt_cb",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(cb_dict_uuid, "cbDict", [])),
    )

    # If cbFlag == "1" -> fluxo de retorno do a-Shell mini
    cb_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=cb_group,
        WFControlFlowMode=0,
        WFCondition=4,
        WFConditionalActionString="1",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(cb_flag_uuid, "cbFlag"))
            ),
        },
    )

    cb_status_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=cb_status_uuid,
        CustomOutputName="cbStatus",
        WFDictionaryKey="status",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(cb_dict_uuid, "cbDict", [])),
    )

    # If cbStatus == "ok"
    status_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=status_group,
        WFControlFlowMode=0,
        WFCondition=4,
        WFConditionalActionString="ok",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(cb_status_uuid, "cbStatus"))
            ),
        },
    )

    cb_file_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=cb_file_uuid,
        CustomOutputName="cbFilePath",
        WFDictionaryKey="file_path",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(cb_dict_uuid, "cbDict", [])),
    )

    cb_files_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=cb_files_uuid,
        CustomOutputName="cbFilePaths",
        WFDictionaryKey="file_paths",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(cb_dict_uuid, "cbDict", [])),
    )

    cb_type_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=cb_type_uuid,
        CustomOutputName="cbMediaType",
        WFDictionaryKey="media_type",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(cb_dict_uuid, "cbDict", [])),
    )

    cb_title_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=cb_title_uuid,
        CustomOutputName="cbTitle",
        WFDictionaryKey="title",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(cb_dict_uuid, "cbDict", [])),
    )

    # If cbMediaType == "audio" -> Arquivos, senão (video/photo/carousel) -> Fotos em loop
    media_type_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=media_type_group,
        WFControlFlowMode=0,
        WFCondition=4,
        WFConditionalActionString="audio",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(cb_type_uuid, "cbMediaType"))
            ),
        },
    )

    downloaded_audio_uuid = new_uuid()
    add(
        "AsheKube.app.a-Shell-mini.GetFileIntent",
        UUID=downloaded_audio_uuid,
        CustomOutputName="downloadedAudio",
        ShowWhenRun=False,
        copyFile=True,
        errorIfNotFound=True,
        fileName=make_token_string([action_output_ref(cb_file_uuid, "cbFilePath")]),
    )
    add(
        "is.workflow.actions.documentpicker.save",
        UUID=new_uuid(),
        WFInput=token_attachment(action_output_ref(downloaded_audio_uuid, "downloadedAudio")),
    )
    add(
        "is.workflow.actions.notification",
        UUID=new_uuid(),
        WFNotificationActionTitle=shortcut_name,
        WFNotificationActionBody=make_token_string(
            [S["cb_audio_saved"], action_output_ref(cb_title_uuid, "cbTitle", [])]
        ),
        WFNotificationActionSound=True,
    )

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=media_type_group,
        WFControlFlowMode=1,
    )

    cb_repeat_group = new_uuid()
    add(
        "is.workflow.actions.repeat.each",
        GroupingIdentifier=cb_repeat_group,
        UUID=new_uuid(),
        WFControlFlowMode=0,
        WFInput=token_attachment(action_output_ref(cb_files_uuid, "cbFilePaths")),
    )
    media_item_uuid = new_uuid()
    add(
        "AsheKube.app.a-Shell-mini.GetFileIntent",
        UUID=media_item_uuid,
        CustomOutputName="mediaItem",
        ShowWhenRun=False,
        copyFile=True,
        errorIfNotFound=True,
        fileName=make_token_string([variable_ref("Repeat Item", [])]),
    )
    add(
        "is.workflow.actions.savetocameraroll",
        UUID=new_uuid(),
        WFInput=token_attachment(action_output_ref(media_item_uuid, "mediaItem")),
    )
    add(
        "is.workflow.actions.repeat.each",
        GroupingIdentifier=cb_repeat_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )
    add(
        "is.workflow.actions.notification",
        UUID=new_uuid(),
        WFNotificationActionTitle=shortcut_name,
        WFNotificationActionBody=make_token_string(
            [S["cb_photos_saved"], action_output_ref(cb_title_uuid, "cbTitle", [])]
        ),
        WFNotificationActionSound=True,
    )

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=media_type_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # Limpeza silenciosa em segundo plano
    add(
        "AsheKube.app.a-Shell-mini.ExecuteCommandIntent",
        UUID=new_uuid(),
        ShowWhenRun=False,
        command="rm -rf DropTape/dl_*",
        keepGoing=True,
        openWindow="close",
    )

    # Otherwise cbStatus != "ok"
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=status_group,
        WFControlFlowMode=1,
    )

    cb_msg_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=cb_msg_uuid,
        CustomOutputName="cbMessage",
        WFDictionaryKey="message",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(cb_dict_uuid, "cbDict", [])),
    )

    updated_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=updated_group,
        WFControlFlowMode=0,
        WFCondition=4,
        WFConditionalActionString="updated",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(cb_status_uuid, "cbStatus"))
            ),
        },
    )
    add(
        "is.workflow.actions.alert",
        WFAlertActionTitle=shortcut_name,
        WFAlertActionMessage=make_token_string([action_output_ref(cb_msg_uuid, "cbMessage", [])]),
        WFAlertActionCancelButtonShown=False,
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=updated_group,
        WFControlFlowMode=1,
    )
    add(
        "is.workflow.actions.alert",
        WFAlertActionTitle=t("cb_error_title"),
        WFAlertActionMessage=make_token_string([action_output_ref(cb_msg_uuid, "cbMessage", [])]),
        WFAlertActionCancelButtonShown=False,
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=updated_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # End If cbStatus
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=status_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    add("is.workflow.actions.exit", WFResult={})

    # End If cbFlag == "1"
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=cb_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # 2. Fluxo normal: extrai link do Share Sheet / Área de Transferência ou exibe Menu Inicial
    detected_urls_uuid = new_uuid()
    add(
        "is.workflow.actions.detect.link",
        UUID=detected_urls_uuid,
        CustomOutputName="detectedUrls",
        WFInput=make_token_string([extension_input_ref([])]),
    )

    initial_url_uuid = new_uuid()
    add(
        "is.workflow.actions.getitemfromlist",
        UUID=initial_url_uuid,
        CustomOutputName="initialUrl",
        WFItemSpecifier="First Item",
        WFInput=token_attachment(action_output_ref(detected_urls_uuid, "detectedUrls")),
    )
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(initial_url_uuid, "initialUrl", [])),
        WFVariableName="targetUrl",
    )

    skip_menu_zero_uuid = new_uuid()
    add("is.workflow.actions.gettext", UUID=skip_menu_zero_uuid, WFTextActionText="0")
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(skip_menu_zero_uuid, "Text", [])),
        WFVariableName="skipUrlMenu",
    )

    has_url_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_url_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(variable_ref("targetUrl"))),
        },
    )

    # Otherwise: nenhum link no Share Sheet ou Clipboard -> Menu inicial amigável
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_url_group,
        WFControlFlowMode=1,
    )

    home_menu_items = [
        S["home_paste"],
        S["home_setup"],
        S["home_import_cookies"],
        S["home_check_update"],
        S["home_install_ashell"],
        S["home_help"],
        S["btn_cancel"],
    ]
    home_menu_group = new_uuid()
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=home_menu_group,
        WFControlFlowMode=0,
        WFMenuPrompt=f"{shortcut_name} v{SHORTCUT_VERSION}",
        WFMenuItems=home_menu_items,
    )

    # 2a. Colar link
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=home_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["home_paste"],
    )
    ask_url_uuid = new_uuid()
    add(
        "is.workflow.actions.ask",
        UUID=ask_url_uuid,
        CustomOutputName="pastedText",
        WFAskActionDefaultAnswer="",
        WFAskActionPrompt=S["paste_prompt"],
        WFInputType="Text",
    )
    pasted_links_uuid = new_uuid()
    add(
        "is.workflow.actions.detect.link",
        UUID=pasted_links_uuid,
        CustomOutputName="pastedLinks",
        WFInput=make_token_string([action_output_ref(ask_url_uuid, "pastedText", [])]),
    )
    pasted_first_uuid = new_uuid()
    add(
        "is.workflow.actions.getitemfromlist",
        UUID=pasted_first_uuid,
        CustomOutputName="pastedUrl",
        WFItemSpecifier="First Item",
        WFInput=token_attachment(action_output_ref(pasted_links_uuid, "pastedLinks")),
    )
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(pasted_first_uuid, "pastedUrl", [])),
        WFVariableName="targetUrl",
    )
    has_pasted_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_pasted_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(variable_ref("targetUrl"))),
        },
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_pasted_group,
        WFControlFlowMode=1,
    )
    add(
        "is.workflow.actions.alert",
        WFAlertActionTitle=shortcut_name,
        WFAlertActionMessage=S["invalid_pasted_link"],
        WFAlertActionCancelButtonShown=False,
    )
    add("is.workflow.actions.exit", WFResult={})
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_pasted_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # 2b. Preparar / Atualizar motor
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=home_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["home_setup"],
    )
    set_mode("update", "0")
    skip_menu_one_uuid = new_uuid()
    add("is.workflow.actions.gettext", UUID=skip_menu_one_uuid, WFTextActionText="1")
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(skip_menu_one_uuid, "Text", [])),
        WFVariableName="skipUrlMenu",
    )

    # 2b-2. Importar cookies.txt
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=home_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["home_import_cookies"],
    )
    add_import_cookies_flow()

    # 2c. Verificar atualização
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=home_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["home_check_update"],
    )
    add_check_update_flow()

    # 2d. Instalar a-Shell mini
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=home_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["home_install_ashell"],
    )
    add_open_app_store()

    # 2e. Como usar
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=home_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["home_help"],
    )
    add(
        "is.workflow.actions.alert",
        WFAlertActionTitle=shortcut_name,
        WFAlertActionMessage=t("help_message"),
        WFAlertActionCancelButtonShown=False,
    )
    add("is.workflow.actions.exit", WFResult={})

    # 2f. Cancelar
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=home_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["btn_cancel"],
    )
    add("is.workflow.actions.exit", WFResult={})

    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=home_menu_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # End If has URL
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_url_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # 3. Seleção de qualidade (respeita Modo 1-Toque ou menu enxuto com Mais opções)
    need_mode_menu_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=need_mode_menu_group,
        WFControlFlowMode=0,
        WFCondition=4,
        WFConditionalActionString="0",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(variable_ref("skipUrlMenu"))),
        },
    )

    one_tap_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=one_tap_group,
        WFControlFlowMode=0,
        WFCondition=4,
        WFConditionalActionString="1",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(one_tap_pref_uuid, "oneTapPref"))
            ),
        },
    )
    set_mode("best", "1")

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=one_tap_group,
        WFControlFlowMode=1,
    )

    main_menu_items = [
        S["menu_best"],
        S["menu_720"],
        S["menu_mp3"],
        S["menu_more"],
    ]
    url_menu_group = new_uuid()
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=url_menu_group,
        WFControlFlowMode=0,
        WFMenuPrompt=t("download_prompt"),
        WFMenuItems=main_menu_items,
    )

    for label, mode_value, is_video in (
        (S["menu_best"], "best", "1"),
        (S["menu_720"], "720p", "1"),
        (S["menu_mp3"], "mp3", "0"),
    ):
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=url_menu_group,
            WFControlFlowMode=1,
            WFMenuItemTitle=label,
        )
        set_mode(mode_value, is_video)

    # Mais opções...
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=url_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["menu_more"],
    )
    more_items = [
        S["menu_1080"],
        S["menu_m4a"],
        S["home_import_cookies"],
        S["menu_update"],
        S["home_check_update"],
        S["home_install_ashell"],
    ]
    more_menu_group = new_uuid()
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=more_menu_group,
        WFControlFlowMode=0,
        WFMenuPrompt=S["menu_more"],
        WFMenuItems=more_items,
    )
    for label, mode_value, is_video in (
        (S["menu_1080"], "1080p", "1"),
        (S["menu_m4a"], "m4a", "0"),
    ):
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=more_menu_group,
            WFControlFlowMode=1,
            WFMenuItemTitle=label,
        )
        set_mode(mode_value, is_video)

    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=more_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["home_import_cookies"],
    )
    add_import_cookies_flow()

    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=more_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["menu_update"],
    )
    set_mode("update", "0")

    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=more_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["home_check_update"],
    )
    add_check_update_flow()

    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=more_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["home_install_ashell"],
    )
    add_open_app_store()

    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=more_menu_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=url_menu_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=one_tap_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=need_mode_menu_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # 4. Codifica URL como texto puro (evita fetch de página pelo Base64 Encode)
    url_enc_uuid = new_uuid()
    add(
        "is.workflow.actions.urlencode",
        UUID=url_enc_uuid,
        CustomOutputName="urlEncoded",
        WFEncodeMode="Encode",
        WFInput=make_token_string([variable_ref("targetUrl", [])]),
    )

    def add_silent_video_save(video_url_ref: dict[str, Any], notif_body: str) -> None:
        dl_uuid = new_uuid()
        add(
            "is.workflow.actions.downloadurl",
            UUID=dl_uuid,
            CustomOutputName="directVideoFile",
            ShowHeaders=False,
            WFURL=make_token_string([video_url_ref]),
        )
        add(
            "is.workflow.actions.savetocameraroll",
            UUID=new_uuid(),
            WFInput=token_attachment(action_output_ref(dl_uuid, "directVideoFile")),
        )
        add(
            "is.workflow.actions.notification",
            UUID=new_uuid(),
            WFNotificationActionTitle=shortcut_name,
            WFNotificationActionBody=notif_body,
            WFNotificationActionSound=True,
        )
        add("is.workflow.actions.exit", WFResult={})

    # 4b. Fast-paths silenciosos nativos (sem abrir a-Shell mini) para X, TikTok e Reddit em vídeo
    fast_path_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=fast_path_group,
        WFControlFlowMode=0,
        WFCondition=4,
        WFConditionalActionString="1",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(variable_ref("isVideoMode"))),
        },
    )

    # X / Twitter via api.fxtwitter.com
    x_match_uuid = new_uuid()
    add(
        "is.workflow.actions.text.match",
        UUID=x_match_uuid,
        CustomOutputName="xMatch",
        WFMatchTextCaseSensitive=False,
        WFMatchTextPattern=r"(?:x|twitter|fxtwitter|vxtwitter)\.com/[^/\s]+/status/(\d+)",
        text=make_token_string([variable_ref("targetUrl", [])]),
    )
    tweet_id_uuid = new_uuid()
    add(
        "is.workflow.actions.text.match.getgroup",
        UUID=tweet_id_uuid,
        CustomOutputName="tweetId",
        WFGetGroupType="Group At Index",
        WFGroupIndex=1,
        matches=token_attachment(action_output_ref(x_match_uuid, "xMatch")),
    )
    has_tweet_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_tweet_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(action_output_ref(tweet_id_uuid, "tweetId"))),
        },
    )
    fx_resp_uuid = new_uuid()
    add(
        "is.workflow.actions.downloadurl",
        UUID=fx_resp_uuid,
        CustomOutputName="fxResp",
        ShowHeaders=False,
        WFURL=make_token_string(
            ["https://api.fxtwitter.com/status/", action_output_ref(tweet_id_uuid, "tweetId", [])]
        ),
    )
    fx_dict_uuid = new_uuid()
    add(
        "is.workflow.actions.detect.dictionary",
        UUID=fx_dict_uuid,
        CustomOutputName="fxDict",
        WFInput=token_attachment(action_output_ref(fx_resp_uuid, "fxResp", [])),
    )
    fx_tweet_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=fx_tweet_uuid,
        CustomOutputName="fxTweet",
        WFDictionaryKey="tweet",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(fx_dict_uuid, "fxDict", [])),
    )
    fx_media_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=fx_media_uuid,
        CustomOutputName="fxMedia",
        WFDictionaryKey="media",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(fx_tweet_uuid, "fxTweet", [])),
    )
    fx_videos_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=fx_videos_uuid,
        CustomOutputName="fxVideos",
        WFDictionaryKey="videos",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(fx_media_uuid, "fxMedia", [])),
    )
    fx_first_vid_uuid = new_uuid()
    add(
        "is.workflow.actions.getitemfromlist",
        UUID=fx_first_vid_uuid,
        CustomOutputName="fxFirstVideo",
        WFItemSpecifier="First Item",
        WFInput=token_attachment(action_output_ref(fx_videos_uuid, "fxVideos")),
    )
    fx_video_url_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=fx_video_url_uuid,
        CustomOutputName="fxVideoUrl",
        WFDictionaryKey="url",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(fx_first_vid_uuid, "fxFirstVideo", [])),
    )
    has_fx_url_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_fx_url_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(fx_video_url_uuid, "fxVideoUrl"))
            ),
        },
    )
    add_silent_video_save(
        action_output_ref(fx_video_url_uuid, "fxVideoUrl", []),
        S["notif_x_video"],
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_fx_url_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )
    fx_photos_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=fx_photos_uuid,
        CustomOutputName="fxPhotos",
        WFDictionaryKey="photos",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(fx_media_uuid, "fxMedia", [])),
    )
    has_fx_photos_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_fx_photos_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(fx_photos_uuid, "fxPhotos"))
            ),
        },
    )
    fx_photo_repeat_group = new_uuid()
    add(
        "is.workflow.actions.repeat.each",
        GroupingIdentifier=fx_photo_repeat_group,
        UUID=new_uuid(),
        WFControlFlowMode=0,
        WFInput=token_attachment(action_output_ref(fx_photos_uuid, "fxPhotos")),
    )
    fx_photo_url_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=fx_photo_url_uuid,
        CustomOutputName="fxPhotoUrl",
        WFDictionaryKey="url",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(variable_ref("Repeat Item", [])),
    )
    fx_photo_file_uuid = new_uuid()
    add(
        "is.workflow.actions.downloadurl",
        UUID=fx_photo_file_uuid,
        CustomOutputName="fxPhotoFile",
        ShowHeaders=False,
        WFURL=make_token_string([action_output_ref(fx_photo_url_uuid, "fxPhotoUrl", [])]),
    )
    add(
        "is.workflow.actions.savetocameraroll",
        UUID=new_uuid(),
        WFInput=token_attachment(action_output_ref(fx_photo_file_uuid, "fxPhotoFile")),
    )
    add(
        "is.workflow.actions.repeat.each",
        GroupingIdentifier=fx_photo_repeat_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )
    add(
        "is.workflow.actions.notification",
        UUID=new_uuid(),
        WFNotificationActionTitle=shortcut_name,
        WFNotificationActionBody=S["notif_x_photos"],
        WFNotificationActionSound=True,
    )
    add("is.workflow.actions.exit", WFResult={})
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_fx_photos_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_tweet_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # TikTok via tikwm.com/api
    is_tiktok_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=is_tiktok_group,
        WFControlFlowMode=0,
        WFCondition=99,
        WFConditionalActionString="tiktok.com",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(variable_ref("targetUrl"))),
        },
    )
    tik_resp_uuid = new_uuid()
    add(
        "is.workflow.actions.downloadurl",
        UUID=tik_resp_uuid,
        CustomOutputName="tikResp",
        ShowHeaders=False,
        WFURL=make_token_string(
            [
                "https://www.tikwm.com/api/?url=",
                action_output_ref(url_enc_uuid, "urlEncoded", []),
                "&hd=1",
            ]
        ),
    )
    tik_dict_uuid = new_uuid()
    add(
        "is.workflow.actions.detect.dictionary",
        UUID=tik_dict_uuid,
        CustomOutputName="tikDict",
        WFInput=token_attachment(action_output_ref(tik_resp_uuid, "tikResp", [])),
    )
    tik_data_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=tik_data_uuid,
        CustomOutputName="tikData",
        WFDictionaryKey="data",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(tik_dict_uuid, "tikDict", [])),
    )
    tik_images_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=tik_images_uuid,
        CustomOutputName="tikImages",
        WFDictionaryKey="images",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(tik_data_uuid, "tikData", [])),
    )
    tik_images_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=tik_images_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(tik_images_uuid, "tikImages"))
            ),
        },
    )
    tik_photo_repeat_group = new_uuid()
    add(
        "is.workflow.actions.repeat.each",
        GroupingIdentifier=tik_photo_repeat_group,
        UUID=new_uuid(),
        WFControlFlowMode=0,
        WFInput=token_attachment(action_output_ref(tik_images_uuid, "tikImages")),
    )
    tik_photo_file_uuid = new_uuid()
    add(
        "is.workflow.actions.downloadurl",
        UUID=tik_photo_file_uuid,
        CustomOutputName="tikPhotoFile",
        ShowHeaders=False,
        WFURL=make_token_string([variable_ref("Repeat Item", [])]),
    )
    add(
        "is.workflow.actions.savetocameraroll",
        UUID=new_uuid(),
        WFInput=token_attachment(action_output_ref(tik_photo_file_uuid, "tikPhotoFile")),
    )
    add(
        "is.workflow.actions.repeat.each",
        GroupingIdentifier=tik_photo_repeat_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )
    add(
        "is.workflow.actions.notification",
        UUID=new_uuid(),
        WFNotificationActionTitle=shortcut_name,
        WFNotificationActionBody=S["notif_tiktok_photos"],
        WFNotificationActionSound=True,
    )
    add("is.workflow.actions.exit", WFResult={})
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=tik_images_group,
        WFControlFlowMode=1,
    )
    tik_hd_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=tik_hd_uuid,
        CustomOutputName="tikHdPlay",
        WFDictionaryKey="hdplay",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(tik_data_uuid, "tikData", [])),
    )
    tik_play_uuid = new_uuid()
    add(
        "is.workflow.actions.getvalueforkey",
        UUID=tik_play_uuid,
        CustomOutputName="tikPlay",
        WFDictionaryKey="play",
        WFGetDictionaryValueType="Value",
        WFInput=token_attachment(action_output_ref(tik_data_uuid, "tikData", [])),
    )
    tik_pick_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=tik_pick_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(action_output_ref(tik_hd_uuid, "tikHdPlay"))),
        },
    )
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(tik_hd_uuid, "tikHdPlay", [])),
        WFVariableName="tikDirectUrl",
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=tik_pick_group,
        WFControlFlowMode=1,
    )
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(tik_play_uuid, "tikPlay", [])),
        WFVariableName="tikDirectUrl",
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=tik_pick_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )
    has_tik_url_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_tik_url_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(variable_ref("tikDirectUrl"))),
        },
    )
    add_silent_video_save(
        variable_ref("tikDirectUrl", []),
        S["notif_tiktok_video"],
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_tik_url_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=tik_images_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=is_tiktok_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # Reddit via vxreddit.com
    is_reddit_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=is_reddit_group,
        WFControlFlowMode=0,
        WFCondition=99,
        WFConditionalActionString="reddit.com",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(variable_ref("targetUrl"))),
        },
    )
    vx_reddit_url_uuid = new_uuid()
    add(
        "is.workflow.actions.text.replace",
        UUID=vx_reddit_url_uuid,
        CustomOutputName="vxRedditUrl",
        WFInput=make_token_string([variable_ref("targetUrl", [])]),
        WFReplaceTextCaseSensitive=False,
        WFReplaceTextFind=r"https?://(?:www\.|old\.|m\.)?reddit\.com",
        WFReplaceTextRegularExpression=True,
        WFReplaceTextReplace="https://vxreddit.com",
    )
    vx_html_uuid = new_uuid()
    add(
        "is.workflow.actions.downloadurl",
        UUID=vx_html_uuid,
        CustomOutputName="vxRedditHtml",
        ShowHeaders=True,
        WFHTTPHeaders={
            "Value": {
                "WFDictionaryFieldValueItems": [
                    {
                        "WFItemType": 0,
                        "WFKey": {"Value": {"string": "User-Agent"}, "WFSerializationType": "WFTextTokenString"},
                        "WFValue": {
                            "Value": {"string": "TelegramBot (like TwitterBot)"},
                            "WFSerializationType": "WFTextTokenString",
                        },
                    }
                ]
            },
            "WFSerializationType": "WFDictionaryFieldValue",
        },
        WFURL=make_token_string([action_output_ref(vx_reddit_url_uuid, "vxRedditUrl", [])]),
    )
    vx_match_uuid = new_uuid()
    add(
        "is.workflow.actions.text.match",
        UUID=vx_match_uuid,
        CustomOutputName="vxMatch",
        WFMatchTextCaseSensitive=False,
        WFMatchTextPattern=r"""<meta[^>]+property=["']og:video["'][^>]+content=["']([^"']+)["']""",
        text=make_token_string([action_output_ref(vx_html_uuid, "vxRedditHtml", [])]),
    )
    vx_video_url_uuid = new_uuid()
    add(
        "is.workflow.actions.text.match.getgroup",
        UUID=vx_video_url_uuid,
        CustomOutputName="vxVideoUrl",
        WFGetGroupType="Group At Index",
        WFGroupIndex=1,
        matches=token_attachment(action_output_ref(vx_match_uuid, "vxMatch")),
    )
    has_vx_url_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_vx_url_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(vx_video_url_uuid, "vxVideoUrl"))
            ),
        },
    )
    add_silent_video_save(
        action_output_ref(vx_video_url_uuid, "vxVideoUrl", []),
        S["notif_reddit_video"],
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_vx_url_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=is_reddit_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # End If isVideoMode == "1"
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=fast_path_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # 5. Verifica a-Shell mini com pwd antes de gravar e executar o motor universal
    group_dir_raw_uuid = new_uuid()
    add(
        "AsheKube.app.a-Shell-mini.ExecuteCommandIntent",
        UUID=group_dir_raw_uuid,
        CustomOutputName="groupDirRaw",
        ShowWhenRun=False,
        command="pwd",
        keepGoing=True,
        openWindow="close",
    )
    group_dir_uuid = new_uuid()
    add(
        "is.workflow.actions.text.replace",
        UUID=group_dir_uuid,
        CustomOutputName="groupDir",
        WFInput=make_token_string([action_output_ref(group_dir_raw_uuid, "groupDirRaw", [])]),
        WFReplaceTextCaseSensitive=False,
        WFReplaceTextFind=r"[\r\n]+",
        WFReplaceTextRegularExpression=True,
        WFReplaceTextReplace="",
    )

    has_ashell_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_ashell_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(action_output_ref(group_dir_uuid, "groupDir"))),
        },
    )

    script_text_uuid = new_uuid()
    add(
        "is.workflow.actions.gettext",
        UUID=script_text_uuid,
        CustomOutputName="scriptText",
        WFTextActionText=downloader_source,
    )

    script_file_uuid = new_uuid()
    add(
        "is.workflow.actions.setitemname",
        UUID=script_file_uuid,
        CustomOutputName="scriptFile",
        WFDontIncludeFileExtension=True,
        WFInput=token_attachment(action_output_ref(script_text_uuid, "scriptText", [])),
        WFName="droptape_ios.py",
    )

    add(
        "AsheKube.app.a-Shell-mini.PutFileIntent",
        UUID=new_uuid(),
        ShowWhenRun=False,
        file=token_attachment(action_output_ref(script_file_uuid, "scriptFile")),
        overwrite=True,
    )

    # Verifica em segundo plano se as dependências já foram instaladas no container
    deps_marker_uuid = new_uuid()
    add(
        "AsheKube.app.a-Shell-mini.ExecuteCommandIntent",
        UUID=deps_marker_uuid,
        CustomOutputName="depsMarker",
        ShowWhenRun=False,
        command="ls DropTape/.deps_ok",
        keepGoing=True,
        openWindow="close",
    )

    escaped_callback_name = _shell_double_quote_inner(callback_name or shortcut_name)
    shell_updating = _shell_double_quote_inner(t("shell_updating"))
    shell_bootstrapping = _shell_double_quote_inner(t("shell_bootstrapping"))

    update_mode_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=update_mode_group,
        WFControlFlowMode=0,
        WFCondition=4,
        WFConditionalActionString="update",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(_coerce_string(variable_ref("selectedMode"))),
        },
    )

    cmd_update_uuid = new_uuid()
    add(
        "is.workflow.actions.gettext",
        UUID=cmd_update_uuid,
        WFTextActionText=make_token_string(
            [
                'clear\nhideKeyboard\ncd ~group\ncd "',
                action_output_ref(group_dir_uuid, "groupDir", []),
                f'"\necho "{shell_updating}"\n{PIP_INSTALL_CMD}\ncd ~group\ncd "',
                action_output_ref(group_dir_uuid, "groupDir", []),
                f'"\npython3 droptape_ios.py --shortcut-name "{escaped_callback_name}" --lang {lang} --mode update --skip-pip',
            ]
        ),
    )
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(cmd_update_uuid, "Text", [])),
        WFVariableName="runCommand",
    )

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=update_mode_group,
        WFControlFlowMode=1,
    )

    deps_ready_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=deps_ready_group,
        WFControlFlowMode=0,
        WFCondition=99,
        WFConditionalActionString=".deps_ok",
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(deps_marker_uuid, "depsMarker"))
            ),
        },
    )

    cmd_fast_uuid = new_uuid()
    add(
        "is.workflow.actions.gettext",
        UUID=cmd_fast_uuid,
        WFTextActionText=make_token_string(
            [
                'clear\nhideKeyboard\ncd ~group\ncd "',
                action_output_ref(group_dir_uuid, "groupDir", []),
                f'"\npython3 droptape_ios.py --shortcut-name "{escaped_callback_name}" --lang {lang} --mode ',
                variable_ref("selectedMode", []),
                ' --url-enc "',
                action_output_ref(url_enc_uuid, "urlEncoded", []),
                '"',
            ]
        ),
    )
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(cmd_fast_uuid, "Text", [])),
        WFVariableName="runCommand",
    )

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=deps_ready_group,
        WFControlFlowMode=1,
    )

    cmd_bootstrap_uuid = new_uuid()
    add(
        "is.workflow.actions.gettext",
        UUID=cmd_bootstrap_uuid,
        WFTextActionText=make_token_string(
            [
                'clear\nhideKeyboard\ncd ~group\ncd "',
                action_output_ref(group_dir_uuid, "groupDir", []),
                f'"\necho "{shell_bootstrapping}"\n{PIP_INSTALL_CMD}\ncd ~group\ncd "',
                action_output_ref(group_dir_uuid, "groupDir", []),
                f'"\npython3 droptape_ios.py --shortcut-name "{escaped_callback_name}" --lang {lang} --mode ',
                variable_ref("selectedMode", []),
                ' --url-enc "',
                action_output_ref(url_enc_uuid, "urlEncoded", []),
                '"',
            ]
        ),
    )
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(cmd_bootstrap_uuid, "Text", [])),
        WFVariableName="runCommand",
    )

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=deps_ready_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=update_mode_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    add(
        "AsheKube.app.a-Shell-mini.ExecuteCommandIntent",
        UUID=new_uuid(),
        ShowWhenRun=False,
        command=token_attachment(variable_ref("runCommand")),
        keepGoing=True,
        openWindow="open",
    )

    # Otherwise: a-Shell mini ausente ou não inicializado
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_ashell_group,
        WFControlFlowMode=1,
    )
    missing_menu_group = new_uuid()
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=missing_menu_group,
        WFControlFlowMode=0,
        WFMenuPrompt=S["ashell_missing_prompt"],
        WFMenuItems=[S["home_install_ashell"], S["btn_cancel"]],
    )
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=missing_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["home_install_ashell"],
    )
    add_open_app_store()
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=missing_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle=S["btn_cancel"],
    )
    add("is.workflow.actions.exit", WFResult={})
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=missing_menu_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_ashell_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    return {
        "WFQuickActionSurfaces": [],
        "WFWorkflowActions": actions,
        "WFWorkflowClientVersion": "3612.0.1.2",
        "WFWorkflowHasOutputFallback": False,
        "WFWorkflowHasShortcutInputVariables": True,
        "WFWorkflowIcon": {
            "WFWorkflowIconGlyphNumber": 59693,
            "WFWorkflowIconStartColor": 3679049983,
        },
        "WFWorkflowImportQuestions": [
            {
                "ActionIndex": 0,
                "Category": "Parameter",
                "DefaultValue": S["import_default"],
                "ParameterKey": "WFTextActionText",
                "Text": S["import_question"],
            }
        ],
        "WFWorkflowInputContentItemClasses": [
            "WFURLContentItem",
            "WFSafariWebPageContentItem",
            "WFStringContentItem",
            "WFRichTextContentItem",
            "WFArticleContentItem",
            "WFAVAssetContentItem",
            "WFGenericFileContentItem",
        ],
        "WFWorkflowMinimumClientVersion": 900,
        "WFWorkflowMinimumClientVersionString": "900",
        "WFWorkflowNoInputBehavior": {
            "Name": "WFWorkflowNoInputBehaviorGetClipboard",
            "Parameters": {},
        },
        "WFWorkflowOutputContentItemClasses": [],
        "WFWorkflowTypes": [
            "ActionExtension",
            "WFWorkflowTypeShowInSearch",
        ],
    }


def build_shortcut(
    shortcut_name: str = "DropTape",
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    build_dir: Path = DEFAULT_BUILD_DIR,
    skip_sign: bool = False,
    downloader_path: Path = DEFAULT_DOWNLOADER_PATH,
    lang: str = "pt",
    output_filename: str | None = None,
) -> Path:
    """Escreve o plist binário e opcionalmente assina o .shortcut no macOS."""
    build_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    stem = (
        Path(output_filename).stem
        if output_filename
        else (shortcut_name if lang == "pt" else f"{shortcut_name}-EN")
    )

    downloader_source = downloader_path.read_text(encoding="utf-8")
    shortcut_dict = build_shortcut_dict(
        shortcut_name=shortcut_name,
        downloader_source=downloader_source,
        lang=lang,
        callback_name=stem,
    )

    unsigned_path = build_dir / f"{stem}.unsigned.shortcut"
    with unsigned_path.open("wb") as fh:
        plistlib.dump(shortcut_dict, fh, fmt=plistlib.FMT_BINARY)

    if skip_sign:
        return unsigned_path

    shortcuts_bin = shutil.which("shortcuts")
    if not shortcuts_bin:
        raise RuntimeError("Utilitário 'shortcuts' não encontrado no macOS.")

    signed_name = output_filename or f"{stem}.shortcut"
    signed_path = output_dir / signed_name
    # O daemon de assinatura do macOS (shortcuts sign) pode falhar ao escrever direto
    # em volumes externos ou /var/folders; assinamos via staging em /tmp e movemos o resultado.
    stage_parent = "/private/tmp" if Path("/private/tmp").is_dir() else ("/tmp" if Path("/tmp").is_dir() else None)
    with tempfile.TemporaryDirectory(dir=stage_parent) as tmp_dir:
        tmp_root = Path(tmp_dir).resolve()
        os.chmod(tmp_root, 0o755)
        tmp_in = tmp_root / f"{stem}.unsigned.shortcut"
        tmp_out = tmp_root / signed_name
        shutil.copyfile(unsigned_path, tmp_in)
        os.chmod(tmp_in, 0o644)
        proc = subprocess.run(
            [
                shortcuts_bin,
                "sign",
                "--mode",
                "anyone",
                "--input",
                str(tmp_in),
                "--output",
                str(tmp_out),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0 or not tmp_out.exists():
            err = (proc.stderr or proc.stdout or "").strip()
            raise RuntimeError(f"Falha ao assinar atalho ({proc.returncode}): {err}")
        shutil.copyfile(tmp_out, signed_path)
    os.chmod(signed_path, 0o644)
    with signed_path.open("rb") as fh:
        if fh.read(4) != b"AEA1":
            raise RuntimeError("O arquivo gerado pelo shortcuts sign não possui cabeçalho AEA1.")
    unsigned_path.unlink(missing_ok=True)
    return signed_path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compila e assina o atalho iOS do DropTape.")
    parser.add_argument("--name", default="DropTape", help="Nome do atalho (padrão: DropTape).")
    parser.add_argument(
        "--lang",
        default="pt",
        choices=["pt", "en"],
        help="Idioma da interface do atalho (pt ou en).",
    )
    parser.add_argument(
        "--all-langs",
        action="store_true",
        help="Gera as duas versões assinadas (PT-BR e EN).",
    )
    parser.add_argument(
        "--skip-sign",
        action="store_true",
        help="Gera apenas o arquivo .unsigned.shortcut sem assinar com o macOS.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(DEFAULT_OUTPUT_DIR),
        help="Pasta de saída do arquivo .shortcut assinado.",
    )
    parser.add_argument(
        "--build-dir",
        default=str(DEFAULT_BUILD_DIR),
        help="Pasta temporária para o arquivo não assinado.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    langs = ["pt", "en"] if args.all_langs else [args.lang]
    for lang in langs:
        result = build_shortcut(
            shortcut_name=args.name,
            output_dir=Path(args.output_dir),
            build_dir=Path(args.build_dir),
            skip_sign=args.skip_sign,
            lang=lang,
        )
        print(f"Atalho gerado ({lang}): {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
