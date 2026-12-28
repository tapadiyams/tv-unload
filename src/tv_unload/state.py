# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""Undo journal: remembers exactly what TV Unload changed on each TV."""

import json
import os
import re
from pathlib import Path

from tv_unload.adb import AdbError
from tv_unload.config.constants import StateConstants


class Journal:
    """One JSON file per TV. Written before each change, so a crash can be undone."""

    def __init__(self, serial, root=None):
        folder = Path(root) if root else Path.home() / StateConstants.DIRECTORY
        folder.mkdir(mode=StateConstants.DIRECTORY_MODE, parents=True, exist_ok=True)
        self.path = folder / (re.sub(r"[^A-Za-z0-9.-]", "_", serial) + ".json")
        self.disabled = []
        self.previous_home = None
        if self.path.exists():
            self._load()

    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if data["version"] != StateConstants.VERSION:
                raise ValueError("unknown version")
            self.disabled = [str(name) for name in data["disabled"]]
            self.previous_home = data.get("previous_home")
        except (ValueError, KeyError, TypeError) as error:
            # Fail closed: starting afresh would lose the undo list.
            raise AdbError(f"The undo file {self.path} is damaged: {error}") from None

    def save(self):
        data = {"version": StateConstants.VERSION, "disabled": self.disabled,
                "previous_home": self.previous_home}
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        os.replace(temporary, self.path)

    def add(self, package):
        if package not in self.disabled:
            self.disabled.append(package)
            self.save()

    def remove(self, package):
        if package in self.disabled:
            self.disabled.remove(package)
            self.save()
