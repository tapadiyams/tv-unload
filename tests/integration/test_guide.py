# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""Answer the guide's questions through the real start script."""

import os
import subprocess
import unittest

from tests.integration import test_cli
from tests.integration.test_cli import ADS, NETFLIX, OURS, ROOT, STOCK


class GuideTest(unittest.TestCase):
    setUp = test_cli.CliTest.setUp
    set_tv = test_cli.CliTest.set_tv
    tv = test_cli.CliTest.tv

    def answer(self, *lines, adb=None):
        return subprocess.run(
            [str(ROOT / "start.command"), "--adb", adb or str(self.adb),
             "--state-dir", str(self.folder / "state"),
             "--report", str(self.folder / "report.txt")],
            input="\n".join(lines) + "\n", capture_output=True, text=True,
            env={**os.environ, "FAKE_TV": str(self.tv_file)}, check=False)

    def test_scan_is_saved_without_changing_the_tv(self):
        before = self.tv()
        self.answer("y", "7")
        self.assertIn(NETFLIX, (self.folder / "report.txt").read_text())
        self.assertEqual(self.tv(), before)

    def test_only_yes_changes_the_tv(self):
        done = self.answer("y", "2", "", "7")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Nothing was changed", done.stdout)
        self.assertEqual(self.tv()["disabled"], ["com.user.off"])
        self.answer("y", "2", "y", "7")
        self.assertEqual(self.tv()["disabled"], ["com.user.off", ADS])

    def test_undo_restores_only_our_changes(self):
        self.answer("y", "2", "y", "6", "y", "7")
        self.assertEqual(self.tv()["disabled"], ["com.user.off"])

    def test_restart_tip_appears_only_after_a_change(self):
        tip = "restart the TV"
        self.assertNotIn(tip, self.answer("y", "2", "", "6", "y", "7").stdout)
        self.assertEqual(self.answer("y", "2", "y", "7").stdout.count(tip), 1)
        self.assertEqual(self.answer("y", "6", "y", "7").stdout.count(tip), 1)
        self.set_tv(refuse=[ADS])
        self.assertNotIn(tip, self.answer("y", "2", "y", "7").stdout)

    def test_app_is_chosen_by_number(self):
        self.answer("y", "3", "1", "y", "7")
        self.assertEqual(self.tv()["disabled"], ["com.user.off", NETFLIX])

    def test_several_apps_are_chosen_at_once(self):
        youtube = "com.google.android.youtube.tv"
        for answer in ("1 2", "1, 2", "1,2"):
            self.set_tv(installed=[STOCK, NETFLIX, youtube])
            with self.subTest(answer=answer):
                self.answer("y", "3", answer, "y", "6", "n", "7")
                self.assertEqual(self.tv()["disabled"], ["com.user.off", NETFLIX, youtube])

    def test_one_wrong_number_in_a_list_changes_nothing(self):
        self.answer("y", "3", "1 99", "7")
        self.assertEqual(self.tv()["disabled"], ["com.user.off"])

    def test_wrong_numbers_and_hostile_names_change_nothing(self):
        done = self.answer("y", "3", "0", "3", "99", "3", "a;reboot", "9", "7")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("not a valid package name", done.stdout)
        self.assertEqual(self.tv()["disabled"], ["com.user.off"])

    def test_pairing_and_a_bad_address_can_be_retried(self):
        done = self.answer("n", "y", "10.0.0.5:4000", "12", "y", "10.0.0.5:4000", "123456",
                           "10.0.0.5", "", "7")
        self.assertIn("not a valid 6-digit pairing code", done.stdout)
        self.assertIn("Connected to 10.0.0.5:5555", done.stdout)

    def test_running_out_of_answers_stops_cleanly(self):
        done = self.answer("y", "2")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.tv()["disabled"], ["com.user.off"])

    def test_missing_adb_is_explained(self):
        done = self.answer("n", adb="/no/such/adb")
        self.assertEqual(done.returncode, 1)
        self.assertIn("platform-tools", done.stdout)

    def test_home_screen_needs_a_yes(self):
        built = (ROOT / "launcher/build/tv-unload.apk").exists()
        yes = ["y"] if built else []
        self.answer("y", "4", *yes, "n", "7")
        self.assertEqual(self.tv()["home"], STOCK + "/.Home")
        self.answer("y", "4", *yes, "y", "7")
        self.assertEqual(self.tv()["home"], OURS)


if __name__ == "__main__":
    unittest.main()
