import json
import os
import tempfile
import unittest

import sys

sys.path.insert(0, os.path.dirname(__file__))
import installer


EXT_ID_A = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
EXT_ID_B = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
EXT_ID_BAD = "zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz"


class DropTapeInstallerTests(unittest.TestCase):
    def _write_prefs(self, path: str, settings: dict) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump({"extensions": {"settings": settings}}, handle)

    def test_detect_extension_ids_across_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            chrome_root = os.path.join(tmp, "Chrome")
            self._write_prefs(
                os.path.join(chrome_root, "Default", "Preferences"),
                {
                    EXT_ID_A: {"path": "/Users/test/DropTape/extension", "manifest": {"name": "DropTape"}},
                    EXT_ID_BAD: {"path": "/Users/test/DropTape/extension", "manifest": {"name": "DropTape"}},
                    "cccccccccccccccccccccccccccccccc": {"path": "/other/ext", "manifest": {"name": "Other"}},
                },
            )
            self._write_prefs(
                os.path.join(chrome_root, "Profile 1", "Secure Preferences"),
                {
                    EXT_ID_B: {"path": "C:\\Users\\test\\droptape\\extension", "manifest": {}},
                },
            )

            ids = installer.detect_extension_ids([chrome_root], explicit_id="")
            self.assertEqual(ids, [EXT_ID_A, EXT_ID_B])

            with self.assertRaises(ValueError):
                installer.detect_extension_ids([chrome_root], explicit_id="invalid")

    def test_install_host_darwin(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = os.path.join(tmp, "home")
            app_support = os.path.join(home, "Library", "Application Support")
            chrome_dir = os.path.join(app_support, "Google", "Chrome")
            brave_dir = os.path.join(app_support, "BraveSoftware", "Brave-Browser")
            self._write_prefs(
                os.path.join(chrome_dir, "Default", "Preferences"),
                {EXT_ID_A: {"path": "/tmp/DropTape/extension", "manifest": {"name": "DropTape"}}},
            )
            os.makedirs(brave_dir, exist_ok=True)

            result = installer.install_host(
                platform_name="darwin",
                home=home,
                env={"PATH": ""},
                python_bin="/usr/local/bin/python3",
                kill_stale=False,
                quiet=True,
            )

            target_host = os.path.join(home, ".droptape", "droptape_host.py")
            self.assertTrue(os.path.isfile(target_host))
            with open(target_host, "r", encoding="utf-8") as handle:
                self.assertEqual(handle.readline(), "#!/usr/local/bin/python3\n")
            self.assertEqual(os.stat(target_host).st_mode & 0o777, 0o755)

            chrome_manifest = os.path.join(chrome_dir, "NativeMessagingHosts", "com.droptape.host.json")
            brave_manifest = os.path.join(brave_dir, "NativeMessagingHosts", "com.droptape.host.json")
            edge_manifest = os.path.join(app_support, "Microsoft Edge", "NativeMessagingHosts", "com.droptape.host.json")
            self.assertIn(chrome_manifest, result["manifest_paths"])
            self.assertIn(brave_manifest, result["manifest_paths"])
            self.assertFalse(os.path.exists(edge_manifest))

            with open(chrome_manifest, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            self.assertEqual(data["path"], target_host)
            self.assertEqual(data["allowed_origins"], [f"chrome-extension://{EXT_ID_A}/"])

    def test_install_host_linux(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = os.path.join(tmp, "home")
            cfg = os.path.join(home, ".config")
            chrome_dir = os.path.join(cfg, "google-chrome")
            brave_dir = os.path.join(cfg, "BraveSoftware", "Brave-Browser")
            self._write_prefs(
                os.path.join(chrome_dir, "Default", "Preferences"),
                {EXT_ID_A: {"path": "/home/victor/DropTape/extension", "manifest": {"name": "DropTape"}}},
            )
            os.makedirs(brave_dir, exist_ok=True)

            result = installer.install_host(
                platform_name="linux",
                home=home,
                env={"PATH": "", "XDG_CONFIG_HOME": cfg},
                python_bin="/usr/bin/python3",
                kill_stale=False,
                quiet=True,
            )

            target_host = os.path.join(home, ".droptape", "droptape_host.py")
            chrome_manifest = os.path.join(chrome_dir, "NativeMessagingHosts", "com.droptape.host.json")
            brave_manifest = os.path.join(brave_dir, "NativeMessagingHosts", "com.droptape.host.json")
            self.assertIn(chrome_manifest, result["manifest_paths"])
            self.assertIn(brave_manifest, result["manifest_paths"])

            with open(chrome_manifest, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            self.assertEqual(data["path"], target_host)
            self.assertEqual(data["allowed_origins"], [f"chrome-extension://{EXT_ID_A}/"])

    def test_install_host_windows(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = os.path.join(tmp, "home")
            local_app = os.path.join(home, "AppData", "Local")
            roaming_app = os.path.join(home, "AppData", "Roaming")
            chrome_ud = os.path.join(local_app, "Google", "Chrome", "User Data")
            self._write_prefs(
                os.path.join(chrome_ud, "Default", "Secure Preferences"),
                {EXT_ID_B: {"path": r"C:\Tools\DropTape\extension", "manifest": {"name": "DropTape"}}},
            )

            recorded_regs: list[tuple[str, str]] = []

            def fake_reg_writer(manifest_path: str, keys: list[str]) -> list[str]:
                for key in keys:
                    recorded_regs.append((key, manifest_path))
                return [f"HKCU\\{k}" for k in keys]

            win_python = r"C:\Python312\python.exe"
            result = installer.install_host(
                platform_name="win32",
                home=home,
                env={"PATH": "", "LOCALAPPDATA": local_app, "APPDATA": roaming_app},
                python_bin=win_python,
                registry_writer=fake_reg_writer,
                kill_stale=False,
                quiet=True,
            )

            bat_path = os.path.join(home, ".droptape", "droptape_host.bat")
            manifest_path = os.path.join(home, ".droptape", "com.droptape.host.json")
            self.assertEqual(result["wrapper_path"], bat_path)
            self.assertEqual(result["manifest_paths"], [manifest_path])

            with open(bat_path, "rb") as handle:
                bat_bytes = handle.read()
            self.assertFalse(bat_bytes.startswith(b"\xef\xbb\xbf"))
            self.assertIn(b"\r\n", bat_bytes)
            self.assertEqual(
                bat_bytes.decode("utf-8"),
                f'@echo off\r\n"{win_python}" -u "%~dp0droptape_host.py" %*\r\n',
            )

            with open(manifest_path, "rb") as handle:
                manifest_bytes = handle.read()
            self.assertFalse(manifest_bytes.startswith(b"\xef\xbb\xbf"))
            manifest_data = json.loads(manifest_bytes.decode("utf-8"))
            self.assertEqual(manifest_data["path"], bat_path)
            self.assertEqual(manifest_data["allowed_origins"], [f"chrome-extension://{EXT_ID_B}/"])

            self.assertEqual(len(recorded_regs), len(installer.WINDOWS_REG_KEYS))
            for key, reg_manifest_path in recorded_regs:
                self.assertIn(key, installer.WINDOWS_REG_KEYS)
                self.assertEqual(reg_manifest_path, manifest_path)

    def test_install_preserves_existing_manifest_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = os.path.join(tmp, "home")
            app_support = os.path.join(home, "Library", "Application Support")
            chrome_manifest_dir = os.path.join(app_support, "Google", "Chrome", "NativeMessagingHosts")
            os.makedirs(chrome_manifest_dir, exist_ok=True)
            manifest_path = os.path.join(chrome_manifest_dir, "com.droptape.host.json")
            with open(manifest_path, "w", encoding="utf-8") as handle:
                json.dump({"allowed_origins": [f"chrome-extension://{EXT_ID_A}/"]}, handle)

            result = installer.install_host(
                platform_name="darwin",
                home=home,
                env={"PATH": ""},
                python_bin="/usr/local/bin/python3",
                kill_stale=False,
                quiet=True,
            )
            self.assertEqual(result["extension_ids"], [EXT_ID_A])
            with open(manifest_path, "r", encoding="utf-8") as handle:
                updated = json.load(handle)
            self.assertEqual(updated["allowed_origins"], [f"chrome-extension://{EXT_ID_A}/"])


if __name__ == "__main__":
    unittest.main()
