# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""Run the real command line against a real process: the stand-in adb."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FAKE = Path(__file__).with_name("fake_adb.py")
STOCK = "com.google.android.apps.tv.launcherx"
OURS = "tv.unload.home/.HomeActivity"
ADS = "com.google.android.tvrecommendations"
NETFLIX = "com.netflix.ninja"


class CliTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.tv_file = self.folder / "tv.json"
        self.adb = self.folder / "adb"
        self.adb.write_text(FAKE.read_text().replace(
            "#!/usr/bin/env python3", f"#!{sys.executable}", 1))
        self.adb.chmod(0o755)
        self.set_tv()

    def set_tv(self, **changes):
        tv = {"devices": [["10.0.0.5:5555", "device"]], "disabled": ["com.user.off"],
              "installed": [STOCK, "tv.unload.home", ADS, NETFLIX, "com.user.off",
                            "com.example.keys", "com.google.android.gms"],
              "home": STOCK + "/.Home", "homes": [STOCK + "/.Home", OURS],
              "keyboard": "com.example.keys/.Ime"}
        tv.update(changes)
        self.tv_file.write_text(json.dumps(tv))

    def tv(self):
        return json.loads(self.tv_file.read_text())

    def run_cli(self, *args):
        env = {**os.environ, "FAKE_TV": str(self.tv_file), "PYTHONPATH": str(ROOT / "src")}
        return subprocess.run(
            [sys.executable, "-m", "tv_unload", "--adb", str(self.adb),
             "--state-dir", str(self.folder / "state"), *args],
            capture_output=True, text=True, env=env, check=False)

    def test_preview_changes_nothing(self):
        done = self.run_cli("clean")
        self.assertIn(f"would disable {ADS}", done.stdout)
        self.assertEqual(self.tv()["disabled"], ["com.user.off"])

    def test_clean_then_restore_leaves_users_own_choices_alone(self):
        self.assertEqual(self.run_cli("clean", "--apply").returncode, 0)
        self.assertEqual(self.tv()["disabled"], ["com.user.off", ADS])
        self.assertEqual(self.run_cli("restore").returncode, 0)
        self.assertEqual(self.tv()["disabled"], ["com.user.off"])

    def test_streaming_apps_are_untouched_unless_asked_for(self):
        self.run_cli("clean", "--apply")
        self.assertNotIn(NETFLIX, self.tv()["disabled"])
        self.run_cli("clean", "--category", "apps", "--apply")
        self.assertIn(NETFLIX, self.tv()["disabled"])

    def test_naming_a_package_disables_only_that_package(self):
        self.run_cli("clean", "--package", NETFLIX, "--apply")
        self.assertEqual(self.tv()["disabled"], ["com.user.off", NETFLIX])

    def test_essential_home_and_keyboard_packages_are_refused(self):
        names = ["com.google.android.gms", STOCK, "com.example.keys"]
        args = [part for name in names for part in ("--package", name)]
        done = self.run_cli("clean", *args, "--apply")
        self.assertEqual(done.stdout.count("skip "), 3)
        self.assertEqual(self.tv()["disabled"], ["com.user.off"])

    def test_shell_injection_in_package_name_is_rejected(self):
        done = self.run_cli("clean", "--package", "a.b;reboot", "--apply")
        self.assertEqual(done.returncode, 1)
        self.assertIn("not a valid package name", done.stderr)

    def test_one_refusal_does_not_stop_the_rest(self):
        self.set_tv(refuse=[ADS])
        done = self.run_cli("clean", "--package", NETFLIX, "--category", "ads", "--apply")
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.tv()["disabled"], ["com.user.off", NETFLIX])

    def test_silently_ignored_disable_is_reported(self):
        self.set_tv(ignore=[ADS])
        done = self.run_cli("clean", "--apply")
        self.assertEqual(done.returncode, 1)
        self.assertIn("refused", done.stderr)

    def test_home_changes_without_disabling_stock_when_tv_cooperates(self):
        self.assertEqual(self.run_cli("home", OURS, "--apply").returncode, 0)
        self.assertEqual(self.tv()["home"], OURS)
        self.assertNotIn(STOCK, self.tv()["disabled"])
        self.run_cli("restore")
        self.assertEqual(self.tv()["home"], STOCK + "/.Home")

    def test_stubborn_tv_gets_stock_home_disabled_then_restored(self):
        self.set_tv(stubborn=True)
        self.assertEqual(self.run_cli("home", OURS, "--apply").returncode, 0)
        self.assertIn(STOCK, self.tv()["disabled"])
        self.run_cli("restore")
        self.assertNotIn(STOCK, self.tv()["disabled"])

    def test_home_rolls_back_when_another_screen_takes_over(self):
        self.set_tv(stubborn=True,
                    homes=[STOCK + "/.Home", "com.android.tv.settings/.Fallback", OURS])
        done = self.run_cli("home", OURS, "--apply")
        self.assertEqual(done.returncode, 1)
        self.assertIn("original home screen was kept", done.stderr)
        self.assertEqual(self.tv()["disabled"], ["com.user.off"])
        self.assertEqual(self.tv()["home"], STOCK + "/.Home")

    def test_home_refuses_a_launcher_that_is_not_installed(self):
        done = self.run_cli("home", "com.missing/.Main", "--apply")
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.tv()["home"], STOCK + "/.Home")

    def test_check_finds_packages_an_update_switched_back_on(self):
        self.run_cli("clean", "--apply")
        self.assertEqual(self.run_cli("check").returncode, 0)
        self.set_tv()
        done = self.run_cli("check")
        self.assertEqual(done.returncode, 1)
        self.assertIn(ADS, done.stdout)

    def test_check_says_when_nothing_is_turned_off(self):
        self.run_cli("clean", "--apply")
        self.assertIn("as you left it", self.run_cli("check").stdout)
        self.run_cli("restore")
        done = self.run_cli("check")
        self.assertEqual(done.returncode, 0)
        self.assertIn("nothing turned off", done.stdout)

    def test_unauthorized_and_multiple_devices_are_explained(self):
        self.set_tv(devices=[["a", "unauthorized"]])
        self.assertIn("Accept the prompt", self.run_cli("scan").stderr)
        self.set_tv(devices=[["a", "device"], ["b", "device"]])
        self.assertIn("--device", self.run_cli("scan").stderr)

    def test_failed_connect_with_exit_code_zero_is_an_error(self):
        self.set_tv(connect="failed to connect: No route to host")
        self.assertEqual(self.run_cli("connect", "10.0.0.9").returncode, 1)

    def test_scan_lists_installed_extras(self):
        done = self.run_cli("scan")
        self.assertIn("Netflix", done.stdout)
        self.assertNotIn("Hulu", done.stdout)


if __name__ == "__main__":
    unittest.main()
