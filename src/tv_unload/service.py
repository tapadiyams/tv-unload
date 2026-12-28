# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""The decisions: what may be disabled, and how every change is undone."""

import json
from importlib import resources

from tv_unload.adb import AdbError, require_match
from tv_unload.config.constants import Categories, Patterns, Safety


def load_catalogue():
    text = resources.files("tv_unload").joinpath("catalogue.json").read_text("utf-8")
    return json.loads(text)


def is_protected(package):
    return package in Safety.PROTECTED or package.startswith(Safety.PROTECTED_PREFIXES)


# Time: O(c + p) set lookups for c catalogue entries and p requested packages.
# Space: O(c + p) for the result. Network: 4 adb round trips.
def plan(adb, categories, extra=(), keep=()):
    """Return (packages to disable, {package: reason it was skipped})."""
    for package in (*extra, *keep):
        require_match(Patterns.PACKAGE, package, "package name")
    listed = [e["package"] for e in load_catalogue() if e["category"] in categories]
    installed = adb.packages()
    already = adb.packages(disabled_only=True)
    home = adb.home()
    home_package = home.split("/")[0] if home else None
    keyboard = adb.keyboard_package()
    chosen, skipped = [], {}
    for package in dict.fromkeys([*listed, *extra]):
        if package in keep:
            skipped[package] = "you asked to keep it"
        elif is_protected(package):
            skipped[package] = "the TV needs it"
        elif package == home_package:
            skipped[package] = "it is the current home screen"
        elif package == keyboard:
            skipped[package] = "it is the current keyboard"
        elif package not in installed:
            if package in extra:
                skipped[package] = "not installed"
        elif package in already:
            skipped[package] = "already disabled"
        else:
            chosen.append(package)
    return chosen, skipped


def disable(adb, journal, package):
    """Journal first, then disable, so an interruption never loses the undo."""
    journal.add(package)
    try:
        adb.disable(package)
    except AdbError:
        # Forget it only once we know the TV still has it enabled.
        if package not in adb.packages(disabled_only=True):
            journal.remove(package)
        raise


def change_home(adb, journal, component):
    """Make component the home screen, or put everything back and explain."""
    require_match(Patterns.COMPONENT, component, "home component")
    package = component.split("/")[0]
    if package not in adb.packages() - adb.packages(disabled_only=True):
        raise AdbError(f"{package} is not installed and enabled on the TV")
    before = adb.home()
    if _is_home(before, package):
        return
    if journal.previous_home is None and before:
        journal.previous_home = before
        journal.save()
    disabled = None
    try:
        adb.set_home(component)
        if _is_home(adb.home(), package):
            return
        # Some sets ignore the setting until the stock home is out of the way.
        stock = {e["package"] for e in load_catalogue()
                 if e["category"] == Categories.STOCK_HOME}
        current = (adb.home() or "").split("/")[0]
        if current in stock:
            disabled = current
            disable(adb, journal, current)
            adb.set_home(component)
            if _is_home(adb.home(), package):
                return
        raise AdbError("This TV does not allow another home screen")
    except AdbError as error:
        _undo_home(adb, journal, disabled, before)
        raise AdbError(f"{error}. The original home screen was kept.") from None


def _is_home(component, package):
    return bool(component) and component.split("/")[0] == package


def _undo_home(adb, journal, disabled, before):
    if disabled in journal.disabled:
        adb.enable(disabled)
        journal.remove(disabled)
    if before:
        adb.set_home(before)
    if journal.previous_home == before:
        journal.previous_home = None
        journal.save()


# Time: O(d) for d journalled packages, each costing 2 adb round trips.
def restore(adb, journal):
    """Undo our changes only. Returns {package: error} for what would not undo."""
    failed = {}
    installed = adb.packages()
    for package in list(journal.disabled):
        try:
            if package in installed:
                adb.enable(package)
            journal.remove(package)
        except AdbError as error:
            failed[package] = str(error)
    previous = journal.previous_home
    if previous and previous.split("/")[0] not in failed:
        try:
            adb.set_home(previous)
            journal.previous_home = None
            journal.save()
        except AdbError as error:
            failed[previous] = str(error)
    return failed


def drifted(adb, journal):
    """Packages we disabled that are enabled again, e.g. after an update."""
    enabled = adb.packages() - adb.packages(disabled_only=True)
    return [package for package in journal.disabled if package in enabled]
