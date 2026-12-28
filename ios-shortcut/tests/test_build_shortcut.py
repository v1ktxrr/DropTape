import plistlib
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_shortcut  # noqa: E402


def _iter_token_strings(obj):
    if isinstance(obj, dict):
        if obj.get("WFSerializationType") == "WFTextTokenString":
            yield obj
        for val in obj.values():
            yield from _iter_token_strings(val)
    elif isinstance(obj, list):
        for item in obj:
            yield from _iter_token_strings(item)


def _iter_action_output_refs(obj):
    if isinstance(obj, dict):
        if obj.get("Type") == "ActionOutput" and "OutputUUID" in obj:
            yield obj["OutputUUID"]
        for val in obj.values():
            yield from _iter_action_output_refs(val)
    elif isinstance(obj, list):
        for item in obj:
            yield from _iter_action_output_refs(item)


class BuildShortcutTests(unittest.TestCase):
    def _assert_structural_invariants(self, plist: dict) -> None:
        actions = plist["WFWorkflowActions"]

        stack: list[tuple[str, str]] = []
        defined_uuids: set[str] = set()
        menu_expected: dict[str, list[str]] = {}
        menu_branches: dict[str, list[str]] = {}

        for action in actions:
            ident = action["WFWorkflowActionIdentifier"]
            params = action["WFWorkflowActionParameters"]

            for ref_uuid in _iter_action_output_refs(params):
                self.assertIn(ref_uuid, defined_uuids, f"Referência a UUID desconhecido: {ref_uuid}")

            for tok in _iter_token_strings(params):
                val = tok["Value"]
                text = val["string"]
                attachments = val.get("attachmentsByRange", {})
                utf16 = text.encode("utf-16-le")
                positions = []
                for idx in range(0, len(utf16), 2):
                    if utf16[idx : idx + 2] == b"\xfc\xff":
                        positions.append(f"{{{idx // 2}, 1}}")
                self.assertEqual(sorted(attachments.keys()), sorted(positions))

            if ident in (
                "is.workflow.actions.conditional",
                "is.workflow.actions.choosefrommenu",
                "is.workflow.actions.repeat.each",
            ):
                mode = params["WFControlFlowMode"]
                gid = params["GroupingIdentifier"]
                if mode == 0:
                    stack.append((ident, gid))
                    if ident == "is.workflow.actions.choosefrommenu":
                        menu_expected[gid] = list(params["WFMenuItems"])
                        menu_branches[gid] = []
                elif mode == 1:
                    self.assertTrue(stack, "Modo 1 sem bloco aberto")
                    self.assertEqual(stack[-1], (ident, gid))
                    if ident == "is.workflow.actions.choosefrommenu":
                        menu_branches[gid].append(params.get("WFMenuItemTitle"))
                elif mode == 2:
                    self.assertTrue(stack, "Modo 2 sem bloco aberto")
                    self.assertEqual(stack.pop(), (ident, gid))
                    if ident == "is.workflow.actions.choosefrommenu":
                        self.assertEqual(menu_branches[gid], menu_expected[gid])

            if "UUID" in params:
                defined_uuids.add(params["UUID"])

        self.assertEqual(stack, [], "Blocos condicionais/menu não fechados")

    def test_share_sheet_and_top_level_metadata(self) -> None:
        for lang in ("pt", "en"):
            plist = build_shortcut.build_shortcut_dict(shortcut_name="DropTape", lang=lang)
            self.assertIn("ActionExtension", plist["WFWorkflowTypes"])
            self.assertTrue(plist["WFWorkflowHasShortcutInputVariables"])
            self.assertEqual(
                plist["WFWorkflowNoInputBehavior"]["Name"],
                "WFWorkflowNoInputBehaviorGetClipboard",
            )
            for cls in (
                "WFURLContentItem",
                "WFSafariWebPageContentItem",
                "WFStringContentItem",
                "WFAVAssetContentItem",
            ):
                self.assertIn(cls, plist["WFWorkflowInputContentItemClasses"])

            # Import Question aponta para a ação 0 (oneTapPref)
            questions = plist["WFWorkflowImportQuestions"]
            self.assertEqual(len(questions), 1)
            q = questions[0]
            self.assertEqual(q["ActionIndex"], 0)
            self.assertEqual(q["ParameterKey"], "WFTextActionText")
            self.assertTrue(q["Text"].strip())
            self.assertTrue(q["DefaultValue"].strip())
            first_action = plist["WFWorkflowActions"][0]
            self.assertEqual(first_action["WFWorkflowActionIdentifier"], "is.workflow.actions.gettext")
            self.assertEqual(
                first_action["WFWorkflowActionParameters"]["WFTextActionText"],
                q["DefaultValue"],
            )

    def test_balanced_control_flow_and_valid_references(self) -> None:
        for lang in ("pt", "en"):
            plist = build_shortcut.build_shortcut_dict(shortcut_name="DropTape", lang=lang)
            self._assert_structural_invariants(plist)

    def test_ashell_mini_intents_ux_menus_and_autoupdate(self) -> None:
        for lang in ("pt", "en"):
            plist = build_shortcut.build_shortcut_dict(shortcut_name="BaixaTudo", lang=lang)
            actions = plist["WFWorkflowActions"]
            by_ident: dict[str, list[dict]] = {}
            for a in actions:
                by_ident.setdefault(a["WFWorkflowActionIdentifier"], []).append(
                    a["WFWorkflowActionParameters"]
                )

            get_files = by_ident["AsheKube.app.a-Shell-mini.GetFileIntent"]
            self.assertEqual(len(get_files), 2)
            self.assertTrue(all(g["copyFile"] is True for g in get_files))
            self.assertTrue(all(g["errorIfNotFound"] is True for g in get_files))

            put_files = by_ident["AsheKube.app.a-Shell-mini.PutFileIntent"]
            self.assertEqual(len(put_files), 3)
            self.assertTrue(all(p["overwrite"] is True for p in put_files))

            file_selects = by_ident["is.workflow.actions.file.select"]
            self.assertEqual(len(file_selects), 2)
            self.assertTrue(all(fs.get("SelectMultiple") is False for fs in file_selects))

            execs = by_ident["AsheKube.app.a-Shell-mini.ExecuteCommandIntent"]
            copy_cookie_cmds = [
                e for e in execs if e["command"] == "mkdir -p DropTape && cp cookies.txt DropTape/cookies.txt"
            ]
            self.assertEqual(len(copy_cookie_cmds), 2)
            self.assertTrue(all(e["openWindow"] == "close" for e in copy_cookie_cmds))

            self.assertTrue(any(e["command"] == "rm -rf DropTape/dl_*" and e["openWindow"] == "close" for e in execs))
            self.assertTrue(any(e["command"] == "ls DropTape/.deps_ok" and e["openWindow"] == "close" for e in execs))
            self.assertEqual(execs[-1]["openWindow"], "open")
            self.assertEqual(execs[-1]["command"]["WFSerializationType"], "WFTextTokenAttachment")
            self.assertEqual(execs[-1]["command"]["Value"]["VariableName"], "runCommand")

            # pwd do fluxo principal precisa rodar ANTES do último PutFileIntent (droptape_ios.py)
            put_indices = [
                i
                for i, a in enumerate(actions)
                if a["WFWorkflowActionIdentifier"] == "AsheKube.app.a-Shell-mini.PutFileIntent"
            ]
            put_idx = put_indices[-1]
            pwd_indices_before_put = [
                i
                for i, a in enumerate(actions[:put_idx])
                if a["WFWorkflowActionIdentifier"] == "AsheKube.app.a-Shell-mini.ExecuteCommandIntent"
                and a["WFWorkflowActionParameters"].get("command") == "pwd"
            ]
            self.assertTrue(pwd_indices_before_put)
            pwd_idx = pwd_indices_before_put[-1]
            self.assertLess(pwd_idx, put_idx)

            # Link de fallback da App Store presente
            urls = [p.get("WFURLActionURL", "") for p in by_ident["is.workflow.actions.url"]]
            self.assertIn(build_shortcut.ASHELL_APPSTORE_URL, urls)

            # Home Menu tem Ask for Input para colar link
            asks = by_ident["is.workflow.actions.ask"]
            self.assertEqual(len(asks), 1)

            # Checagem automática de atualização via GitHub Releases
            dl_urls = [
                p["WFURL"]["Value"]["string"]
                for p in by_ident["is.workflow.actions.downloadurl"]
            ]
            self.assertTrue(any(build_shortcut.GITHUB_RELEASES_API in u for u in dl_urls))
            self.assertTrue(
                any(
                    f"{build_shortcut.GITHUB_RELEASES_DOWNLOAD_BASE}/" in u
                    and "/BaixaTudo.shortcut" in u
                    for u in dl_urls
                )
            )
            open_ins = by_ident["is.workflow.actions.openin"]
            self.assertEqual(len(open_ins), 2)
            self.assertTrue(all(o.get("WFOpenInAskWhenRun") is False for o in open_ins))

            matches = [p.get("WFMatchTextPattern", "") for p in by_ident["is.workflow.actions.text.match"]]
            self.assertTrue(any("icloud\\.com/shortcuts" in pat for pat in matches))

            # Menu principal enxuto (4 itens) + Mais opções
            menus = by_ident["is.workflow.actions.choosefrommenu"]
            expected_prompt = (
                "Baixar com BaixaTudo" if lang == "pt" else "Download with BaixaTudo"
            )
            main_menu = next(
                m for m in menus if m.get("WFControlFlowMode") == 0 and m.get("WFMenuPrompt") == expected_prompt
            )
            self.assertEqual(len(main_menu["WFMenuItems"]), 4)
            expected_first = "🎬 Baixar Vídeo (Melhor)" if lang == "pt" else "🎬 Download Video (Best)"
            self.assertEqual(main_menu["WFMenuItems"][0], expected_first)

            downloader_src = (SRC_DIR / "downloader.py").read_text(encoding="utf-8")
            texts = [p["WFTextActionText"] for p in by_ident["is.workflow.actions.gettext"]]
            self.assertIn(downloader_src, texts)

            cmd_tokens = [t["Value"]["string"] for t in texts if isinstance(t, dict)]
            self.assertTrue(
                any(
                    "pip install -q --upgrade --only-binary=:all:" in s and "--mode update --skip-pip" in s
                    for s in cmd_tokens
                )
            )
            self.assertTrue(any('--shortcut-name "BaixaTudo"' in s for s in cmd_tokens))
            self.assertTrue(any(f"--lang {lang}" in s for s in cmd_tokens))
            self.assertTrue(any("--url-enc" in s for s in cmd_tokens))
            self.assertFalse(any("--url-b64" in s for s in cmd_tokens))

            run_cmds = [s for s in cmd_tokens if "python3 droptape_ios.py" in s]
            self.assertEqual(len(run_cmds), 3)
            for cmd in run_cmds:
                self.assertIn("cd ~group", cmd)
                self.assertIn('cd "', cmd)
                self.assertIn(f"--lang {lang}", cmd)
                self.assertLess(cmd.index("cd ~group"), cmd.index("python3 droptape_ios.py"))
                if "pip install -q --upgrade --only-binary=:all:" in cmd:
                    pip_idx = cmd.index("pip install -q --upgrade --only-binary=:all:")
                    self.assertIn("cd ~group", cmd[pip_idx:])

            self.assertNotIn("is.workflow.actions.base64encode", by_ident)
            url_encodes = [
                p
                for p in by_ident["is.workflow.actions.urlencode"]
                if p.get("WFEncodeMode") == "Encode"
            ]
            self.assertEqual(len(url_encodes), 1)
            self.assertEqual(url_encodes[0]["WFInput"]["WFSerializationType"], "WFTextTokenString")

            # Fast-paths silenciosos antes do a-Shell mini
            dl_urls_before_ashell = [
                a["WFWorkflowActionParameters"]["WFURL"]["Value"]["string"]
                for a in actions[:pwd_idx]
                if a["WFWorkflowActionIdentifier"] == "is.workflow.actions.downloadurl"
            ]
            self.assertTrue(any("https://api.fxtwitter.com/status/" in u for u in dl_urls_before_ashell))
            self.assertTrue(any("https://www.tikwm.com/api/?url=" in u for u in dl_urls_before_ashell))

    def test_build_and_sign_shortcut_cli_both_langs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for lang, expected_name in (("pt", "DropTape.shortcut"), ("en", "DropTape-EN.shortcut")):
                unsigned = build_shortcut.build_shortcut(
                    shortcut_name="DropTape",
                    output_dir=tmp_path / "dist",
                    build_dir=tmp_path / "build",
                    skip_sign=True,
                    lang=lang,
                )
                self.assertTrue(unsigned.exists())
                parsed = plistlib.loads(unsigned.read_bytes())
                self.assertIn("WFWorkflowActions", parsed)
                self.assertTrue(parsed["WFWorkflowImportQuestions"])
                expected_cb = "DropTape" if lang == "pt" else "DropTape-EN"
                cmd_strings = [
                    a["WFWorkflowActionParameters"]["WFTextActionText"]["Value"]["string"]
                    for a in parsed["WFWorkflowActions"]
                    if a["WFWorkflowActionIdentifier"] == "is.workflow.actions.gettext"
                    and isinstance(a["WFWorkflowActionParameters"].get("WFTextActionText"), dict)
                ]
                self.assertTrue(
                    any(f'--shortcut-name "{expected_cb}"' in s for s in cmd_strings)
                )
                dl_url_strings = [
                    a["WFWorkflowActionParameters"]["WFURL"]["Value"]["string"]
                    for a in parsed["WFWorkflowActions"]
                    if a["WFWorkflowActionIdentifier"] == "is.workflow.actions.downloadurl"
                ]
                self.assertTrue(
                    any(f"/{expected_cb}.shortcut" in u for u in dl_url_strings)
                )

                if shutil.which("shortcuts"):
                    signed = build_shortcut.build_shortcut(
                        shortcut_name="DropTape",
                        output_dir=tmp_path / "dist",
                        build_dir=tmp_path / "build",
                        skip_sign=False,
                        lang=lang,
                    )
                    self.assertEqual(signed.name, expected_name)
                    self.assertTrue(signed.exists())
                    self.assertGreater(signed.stat().st_size, 1000)
                    raw = signed.read_bytes()
                    self.assertEqual(raw[:4], b"AEA1")
                    auth_len = struct.unpack("<I", raw[8:12])[0]
                    auth = plistlib.loads(raw[12 : 12 + auth_len])
                    chain = auth.get("SigningCertificateChain")
                    self.assertIsInstance(chain, list)
                    self.assertTrue(chain)
                    self.assertTrue(all(isinstance(item, bytes) for item in chain))
                    self.assertEqual(signed.stat().st_mode & 0o777, 0o644)
                    self.assertFalse((tmp_path / "build" / f"{signed.stem}.unsigned.shortcut").exists())


if __name__ == "__main__":
    unittest.main()
