# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""Unit tests for validation, the undo journal and the catalogue."""

import re
import tempfile
import unittest
from pathlib import Path

from tv_unload.adb import Adb, AdbError, require_match
from tv_unload.config.constants import Categories, Patterns
from tv_unload.service import is_protected, load_catalogue
from tv_unload.state import Journal


class ValidationTest(unittest.TestCase):
    def test_hostile_values_are_rejected(self):
        for value in ("", "-s", "a b", "a;b", "$(id)", "a.b\n", "a|b", "`id`"):
            for pattern in (Patterns.PACKAGE, Patterns.COMPONENT, Patterns.HOST):
                with self.subTest(value=value), self.assertRaises(AdbError):
                    require_match(pattern, value, "value")

    def test_normal_values_are_accepted(self):
        require_match(Patterns.PACKAGE, "com.netflix.ninja", "x")
        require_match(Patterns.COMPONENT, "tv.a/.Home", "x")
        require_match(Patterns.COMPONENT, "tv.a/tv.a.Home$Main", "x")
        require_match(Patterns.HOST, "192.168.1.9:5555", "x")

    def test_missing_adb_has_a_helpful_message(self):
        with self.assertRaisesRegex(AdbError, "platform-tools"):
            Adb(binary="/no/such/adb").packages()


class JournalTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_changes_survive_a_restart_without_duplicates(self):
        journal = Journal("10.0.0.5:5555", self.root)
        journal.add("a.b")
        journal.add("a.b")
        self.assertEqual(Journal("10.0.0.5:5555", self.root).disabled, ["a.b"])

    def test_damaged_file_stops_instead_of_losing_the_undo_list(self):
        path = Journal("tv", self.root).path
        for text in ("{", "[]", '{"version": 99, "disabled": []}'):
            path.write_text(text)
            with self.subTest(text=text), self.assertRaisesRegex(AdbError, "damaged"):
                Journal("tv", self.root)

    def test_serial_cannot_escape_the_state_folder(self):
        self.assertEqual(Journal("../../etc/x", self.root).path.parent, self.root)


class CatalogueTest(unittest.TestCase):
    def test_tcl_power_input_and_chip_packages_are_protected(self):
        for name in ("com.tcl.tv", "com.tcl.tvinput", "com.tcl.suspension",
                     "com.mediatek.network"):
            self.assertTrue(is_protected(name), name)
        self.assertFalse(is_protected("com.tcl.tv.tclhome_passive"))

    def test_entries_are_valid_unique_and_never_protected(self):
        entries = load_catalogue()
        names = [entry["package"] for entry in entries]
        self.assertEqual(len(names), len(set(names)))
        for entry in entries:
            self.assertTrue(re.fullmatch(Patterns.PACKAGE, entry["package"]))
            self.assertFalse(is_protected(entry["package"]))
            self.assertIn(entry["category"], (*Categories.SELECTABLE, Categories.STOCK_HOME))


if __name__ == "__main__":
    unittest.main()
