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

REPO_ROOT = Path(__file__).resolve().parents[2]
IOS_SHORTCUT_DIR = REPO_ROOT / "ios-shortcut"
DEFAULT_DOWNLOADER_PATH = IOS_SHORTCUT_DIR / "src" / "downloader.py"
DEFAULT_BUILD_DIR = IOS_SHORTCUT_DIR / "build"
DEFAULT_OUTPUT_DIR = IOS_SHORTCUT_DIR / "dist"
PIP_INSTALL_CMD = (
    "pip install --upgrade --only-binary=:all: --no-warn-script-location "
    "--disable-pip-version-check yt-dlp yt-dlp-ejs yt-dlp-apple-webkit-jsi mutagen certifi"
)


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
) -> dict[str, Any]:
    """Constrói o dicionário completo do plist para o atalho do iPhone."""
    if downloader_source is None:
        downloader_source = DEFAULT_DOWNLOADER_PATH.read_text(encoding="utf-8")

    actions: list[dict[str, Any]] = []

    def add(identifier: str, **params: Any) -> str | None:
        actions.append(make_action(identifier, params))
        return params.get("UUID")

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
            ["Áudio salvo: ", action_output_ref(cb_title_uuid, "cbTitle", [])]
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
            ["Salvo no Fotos: ", action_output_ref(cb_title_uuid, "cbTitle", [])]
        ),
        WFNotificationActionSound=True,
    )

    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=media_type_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # Limpeza silenciosa em segundo plano (rm faz parte de localCommands do a-Shell mini)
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
        WFAlertActionTitle=f"{shortcut_name} — Erro",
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

    # 2. Fluxo normal: extrai link do Share Sheet ou da Área de Transferência
    detected_urls_uuid = new_uuid()
    add(
        "is.workflow.actions.detect.link",
        UUID=detected_urls_uuid,
        CustomOutputName="detectedUrls",
        WFInput=make_token_string([extension_input_ref([])]),
    )

    target_url_uuid = new_uuid()
    add(
        "is.workflow.actions.getitemfromlist",
        UUID=target_url_uuid,
        CustomOutputName="targetUrl",
        WFItemSpecifier="First Item",
        WFInput=token_attachment(action_output_ref(detected_urls_uuid, "detectedUrls")),
    )

    has_url_group = new_uuid()
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_url_group,
        WFControlFlowMode=0,
        WFCondition=100,
        WFInput={
            "Type": "Variable",
            "Variable": token_attachment(
                _coerce_string(action_output_ref(target_url_uuid, "targetUrl"))
            ),
        },
    )

    url_menu_items = [
        ("Melhor qualidade (Vídeo / Foto)", "best", "1"),
        ("Vídeo — 1080p", "1080p", "1"),
        ("Vídeo — 720p", "720p", "1"),
        ("Só Áudio — M4A", "m4a", "0"),
        ("Só Áudio — MP3", "mp3", "0"),
        ("Atualizar motor (yt-dlp)", "update", "0"),
    ]
    url_menu_group = new_uuid()
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=url_menu_group,
        WFControlFlowMode=0,
        WFMenuPrompt=f"Baixar com {shortcut_name}",
        WFMenuItems=[label for label, _, _ in url_menu_items],
    )
    for label, mode_value, is_video in url_menu_items:
        add(
            "is.workflow.actions.choosefrommenu",
            GroupingIdentifier=url_menu_group,
            WFControlFlowMode=1,
            WFMenuItemTitle=label,
        )
        mode_text_uuid = new_uuid()
        add(
            "is.workflow.actions.gettext",
            UUID=mode_text_uuid,
            WFTextActionText=mode_value,
        )
        add(
            "is.workflow.actions.setvariable",
            WFInput=token_attachment(action_output_ref(mode_text_uuid, "Text", [])),
            WFVariableName="selectedMode",
        )
        is_video_uuid = new_uuid()
        add(
            "is.workflow.actions.gettext",
            UUID=is_video_uuid,
            WFTextActionText=is_video,
        )
        add(
            "is.workflow.actions.setvariable",
            WFInput=token_attachment(action_output_ref(is_video_uuid, "Text", [])),
            WFVariableName="isVideoMode",
        )
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=url_menu_group,
        UUID=new_uuid(),
        WFControlFlowMode=2,
    )

    # Otherwise: nenhum link encontrado
    add(
        "is.workflow.actions.conditional",
        GroupingIdentifier=has_url_group,
        WFControlFlowMode=1,
    )

    nourl_menu_group = new_uuid()
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=nourl_menu_group,
        WFControlFlowMode=0,
        WFMenuPrompt="Nenhum link encontrado. O que deseja fazer?",
        WFMenuItems=["Atualizar / Instalar motor (yt-dlp)", "Cancelar"],
    )
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=nourl_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle="Atualizar / Instalar motor (yt-dlp)",
    )
    update_text_uuid = new_uuid()
    add(
        "is.workflow.actions.gettext",
        UUID=update_text_uuid,
        WFTextActionText="update",
    )
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(update_text_uuid, "Text", [])),
        WFVariableName="selectedMode",
    )
    update_is_video_uuid = new_uuid()
    add(
        "is.workflow.actions.gettext",
        UUID=update_is_video_uuid,
        WFTextActionText="0",
    )
    add(
        "is.workflow.actions.setvariable",
        WFInput=token_attachment(action_output_ref(update_is_video_uuid, "Text", [])),
        WFVariableName="isVideoMode",
    )
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=nourl_menu_group,
        WFControlFlowMode=1,
        WFMenuItemTitle="Cancelar",
    )
    add("is.workflow.actions.exit", WFResult={})
    add(
        "is.workflow.actions.choosefrommenu",
        GroupingIdentifier=nourl_menu_group,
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

    # 3. Codifica URL como texto puro (evita fetch de página pelo Base64 Encode)
    url_enc_uuid = new_uuid()
    add(
        "is.workflow.actions.urlencode",
        UUID=url_enc_uuid,
        CustomOutputName="urlEncoded",
        WFEncodeMode="Encode",
        WFInput=make_token_string([action_output_ref(target_url_uuid, "targetUrl", [])]),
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

    # 3b. Fast-paths silenciosos nativos (sem abrir a-Shell mini) para X, TikTok e Reddit em vídeo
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
        text=make_token_string([action_output_ref(target_url_uuid, "targetUrl", [])]),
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
        "Vídeo do X salvo no Fotos.",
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
        WFNotificationActionBody="Foto(s) do X salva(s) no Fotos.",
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
            "Variable": token_attachment(
                _coerce_string(action_output_ref(target_url_uuid, "targetUrl"))
            ),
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
        WFNotificationActionBody="Foto(s) do TikTok salva(s) no Fotos.",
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
        "Vídeo do TikTok salvo no Fotos.",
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
            "Variable": token_attachment(
                _coerce_string(action_output_ref(target_url_uuid, "targetUrl"))
            ),
        },
    )
    vx_reddit_url_uuid = new_uuid()
    add(
        "is.workflow.actions.text.replace",
        UUID=vx_reddit_url_uuid,
        CustomOutputName="vxRedditUrl",
        WFInput=make_token_string([action_output_ref(target_url_uuid, "targetUrl", [])]),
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
        "Vídeo do Reddit salvo no Fotos.",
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

    # 4. Fallback universal (YouTube, Instagram Reels, etc.): grava downloader.py no a-Shell mini e executa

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

    # Captura o caminho real do App Group (openWindow="close" sempre inicia em groupUrl)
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

    escaped_name = _shell_double_quote_inner(shortcut_name)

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
                f'clear\nhideKeyboard\ncd ~group\ncd "',
                action_output_ref(group_dir_uuid, "groupDir", []),
                f'"\necho "=== {escaped_name}: Atualizando motor ==="\n{PIP_INSTALL_CMD}\ncd ~group\ncd "',
                action_output_ref(group_dir_uuid, "groupDir", []),
                f'"\npython3 droptape_ios.py --shortcut-name "{escaped_name}" --mode update --skip-pip',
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
                f'"\npython3 droptape_ios.py --shortcut-name "{escaped_name}" --mode ',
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
                f'"\necho "=== {escaped_name}: Instalando motor (1a execucao) ==="\n{PIP_INSTALL_CMD}\ncd ~group\ncd "',
                action_output_ref(group_dir_uuid, "groupDir", []),
                f'"\npython3 droptape_ios.py --shortcut-name "{escaped_name}" --mode ',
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
        "WFWorkflowImportQuestions": [],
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
) -> Path:
    """Escreve o plist binário e opcionalmente assina o .shortcut no macOS."""
    build_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    downloader_source = downloader_path.read_text(encoding="utf-8")
    shortcut_dict = build_shortcut_dict(
        shortcut_name=shortcut_name,
        downloader_source=downloader_source,
    )

    unsigned_path = build_dir / f"{shortcut_name}.unsigned.shortcut"
    with unsigned_path.open("wb") as fh:
        plistlib.dump(shortcut_dict, fh, fmt=plistlib.FMT_BINARY)

    if skip_sign:
        return unsigned_path

    shortcuts_bin = shutil.which("shortcuts")
    if not shortcuts_bin:
        raise RuntimeError("Utilitário 'shortcuts' não encontrado no macOS.")

    signed_path = output_dir / f"{shortcut_name}.shortcut"
    # O daemon de assinatura do macOS (shortcuts sign) pode falhar ao escrever direto
    # em volumes externos ou /var/folders; assinamos via staging em /tmp e movemos o resultado.
    stage_parent = "/private/tmp" if Path("/private/tmp").is_dir() else ("/tmp" if Path("/tmp").is_dir() else None)
    with tempfile.TemporaryDirectory(dir=stage_parent) as tmp_dir:
        tmp_root = Path(tmp_dir).resolve()
        os.chmod(tmp_root, 0o755)
        tmp_in = tmp_root / f"{shortcut_name}.unsigned.shortcut"
        tmp_out = tmp_root / f"{shortcut_name}.shortcut"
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
    result = build_shortcut(
        shortcut_name=args.name,
        output_dir=Path(args.output_dir),
        build_dir=Path(args.build_dir),
        skip_sign=args.skip_sign,
    )
    print(f"Atalho gerado: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
