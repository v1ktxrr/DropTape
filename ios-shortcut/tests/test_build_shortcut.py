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
    def test_share_sheet_and_top_level_metadata(self) -> None:
        plist = build_shortcut.build_shortcut_dict(shortcut_name="DropTape")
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

    def test_balanced_control_flow_and_valid_references(self) -> None:
        plist = build_shortcut.build_shortcut_dict(shortcut_name="DropTape")
        actions = plist["WFWorkflowActions"]

        stack: list[tuple[str, str]] = []
        defined_uuids: set[str] = set()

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
                elif mode == 1:
                    self.assertTrue(stack, "Modo 1 sem bloco aberto")
                    self.assertEqual(stack[-1], (ident, gid))
                elif mode == 2:
                    self.assertTrue(stack, "Modo 2 sem bloco aberto")
                    self.assertEqual(stack.pop(), (ident, gid))

            if "UUID" in params:
                defined_uuids.add(params["UUID"])

        self.assertEqual(stack, [], "Blocos condicionais/menu não fechados")

    def test_ashell_mini_intents_and_embedded_script(self) -> None:
        plist = build_shortcut.build_shortcut_dict(shortcut_name="BaixaTudo")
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
        self.assertEqual(len(put_files), 1)
        self.assertIs(put_files[0]["overwrite"], True)

        execs = by_ident["AsheKube.app.a-Shell-mini.ExecuteCommandIntent"]
        self.assertEqual(len(execs), 4)
        self.assertEqual(execs[0]["openWindow"], "close")
        self.assertEqual(execs[0]["command"], "rm -rf DropTape/dl_*")
        self.assertEqual(execs[1]["openWindow"], "close")
        self.assertEqual(execs[1]["command"], "pwd")
        self.assertEqual(execs[2]["openWindow"], "close")
        self.assertEqual(execs[2]["command"], "ls DropTape/.deps_ok")
        self.assertEqual(execs[3]["openWindow"], "open")
        self.assertEqual(execs[3]["command"]["WFSerializationType"], "WFTextTokenAttachment")
        self.assertEqual(execs[3]["command"]["Value"]["VariableName"], "runCommand")

        downloader_src = (SRC_DIR / "downloader.py").read_text(encoding="utf-8")
        texts = [p["WFTextActionText"] for p in by_ident["is.workflow.actions.gettext"]]
        self.assertIn(downloader_src, texts)

        # Verifica propagação do --name customizado
        menus = by_ident["is.workflow.actions.choosefrommenu"]
        prompts = [m.get("WFMenuPrompt", "") for m in menus if m.get("WFControlFlowMode") == 0]
        self.assertIn("Baixar com BaixaTudo", prompts)

        cmd_tokens = [
            t["Value"]["string"]
            for t in texts
            if isinstance(t, dict)
        ]
        self.assertTrue(
            any(
                "pip install --upgrade --only-binary=:all:" in s and "--mode update --skip-pip" in s
                for s in cmd_tokens
            )
        )
        self.assertTrue(any('--shortcut-name "BaixaTudo"' in s for s in cmd_tokens))
        self.assertTrue(any("--url-enc" in s for s in cmd_tokens))
        self.assertFalse(any("--url-b64" in s for s in cmd_tokens))
        self.assertTrue(
            any(
                "pip install --upgrade --only-binary=:all:" not in s and "python3 droptape_ios.py" in s
                for s in cmd_tokens
            )
        )
        self.assertTrue(
            any(
                "pip install --upgrade --only-binary=:all:" in s and "python3 droptape_ios.py" in s
                for s in cmd_tokens
            )
        )
        run_cmds = [s for s in cmd_tokens if "python3 droptape_ios.py" in s]
        self.assertEqual(len(run_cmds), 3)
        for cmd in run_cmds:
            self.assertIn("cd ~group", cmd)
            self.assertIn('cd "', cmd)
            self.assertLess(cmd.index("cd ~group"), cmd.index("python3 droptape_ios.py"))
            if "pip install --upgrade --only-binary=:all:" in cmd:
                pip_idx = cmd.index("pip install --upgrade --only-binary=:all:")
                self.assertIn("cd ~group", cmd[pip_idx:])

        self.assertNotIn("is.workflow.actions.base64encode", by_ident)
        url_encodes = [
            p
            for p in by_ident["is.workflow.actions.urlencode"]
            if p.get("WFEncodeMode") == "Encode"
        ]
        self.assertEqual(len(url_encodes), 1)
        self.assertEqual(url_encodes[0]["WFInput"]["WFSerializationType"], "WFTextTokenString")

        # Verifica fast-paths silenciosos nativos antes de acionar PutFileIntent (a-Shell mini)
        put_idx = next(
            i for i, a in enumerate(actions) if a["WFWorkflowActionIdentifier"] == "AsheKube.app.a-Shell-mini.PutFileIntent"
        )
        dl_urls_before_ashell = [
            a["WFWorkflowActionParameters"]["WFURL"]["Value"]["string"]
            for a in actions[:put_idx]
            if a["WFWorkflowActionIdentifier"] == "is.workflow.actions.downloadurl"
        ]
        self.assertTrue(any("https://api.fxtwitter.com/status/" in u for u in dl_urls_before_ashell))
        self.assertTrue(any("https://www.tikwm.com/api/?url=" in u for u in dl_urls_before_ashell))
        replaces_before_ashell = [
            a["WFWorkflowActionParameters"].get("WFReplaceTextReplace", "")
            for a in actions[:put_idx]
            if a["WFWorkflowActionIdentifier"] == "is.workflow.actions.text.replace"
        ]
        self.assertIn("https://vxreddit.com", replaces_before_ashell)
        repeats_before_ashell = [
            a
            for a in actions[:put_idx]
            if a["WFWorkflowActionIdentifier"] == "is.workflow.actions.repeat.each"
            and a["WFWorkflowActionParameters"].get("WFControlFlowMode") == 0
        ]
        # 1 no callback (file_paths) + 1 fotos do X + 1 fotos do TikTok
        self.assertEqual(len(repeats_before_ashell), 3)
        saves_before_ashell = [
            a for a in actions[:put_idx] if a["WFWorkflowActionIdentifier"] == "is.workflow.actions.savetocameraroll"
        ]
        # 1 callback + 2 X (vídeo e fotos) + 2 TikTok (fotos e vídeo) + 1 Reddit
        self.assertEqual(len(saves_before_ashell), 6)
        first_menu = next(
            m for m in menus if m.get("WFControlFlowMode") == 0 and "Baixar com" in m.get("WFMenuPrompt", "")
        )
        self.assertEqual(first_menu["WFMenuItems"][0], "Melhor qualidade (Vídeo / Foto)")

    def test_build_and_sign_shortcut_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            unsigned = build_shortcut.build_shortcut(
                shortcut_name="DropTape",
                output_dir=tmp_path / "dist",
                build_dir=tmp_path / "build",
                skip_sign=True,
            )
            self.assertTrue(unsigned.exists())
            parsed = plistlib.loads(unsigned.read_bytes())
            self.assertIn("WFWorkflowActions", parsed)

            if shutil.which("shortcuts"):
                signed = build_shortcut.build_shortcut(
                    shortcut_name="DropTape",
                    output_dir=tmp_path / "dist",
                    build_dir=tmp_path / "build",
                    skip_sign=False,
                )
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
                self.assertFalse((tmp_path / "build" / "DropTape.unsigned.shortcut").exists())


if __name__ == "__main__":
    unittest.main()
