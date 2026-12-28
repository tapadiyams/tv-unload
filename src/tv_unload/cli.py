# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""Command line. Nothing changes on the TV without --apply."""

import argparse
import sys

from tv_unload import __version__, service
from tv_unload.adb import Adb, AdbError
from tv_unload.config.constants import AdbConstants, Categories, GuideConstants
from tv_unload.state import Journal


def build_parser():
    parser = argparse.ArgumentParser(
        prog="tv-unload", description="Quieten an Android TV over ADB, reversibly.")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--device", help="which TV, as shown by `adb devices`")
    parser.add_argument("--adb", default=AdbConstants.BINARY, help="path to adb")
    parser.add_argument("--state-dir", help="where undo files live (default ~/.tv-unload)")
    parser.add_argument("--report", default=GuideConstants.REPORT,
                        help="where the guide saves its scan")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("guide", help="be walked through everything, step by step")
    connect = commands.add_parser("connect", help="connect to a TV on your network")
    connect.add_argument("host")
    commands.add_parser("scan", help="show known extras on this TV")
    commands.add_parser("packages", help="list every enabled package")
    clean = commands.add_parser("clean", help="disable extras (preview unless --apply)")
    clean.add_argument("--category", action="append", choices=Categories.SELECTABLE)
    clean.add_argument("--package", action="append", default=[], help="also disable this")
    clean.add_argument("--keep", action="append", default=[], help="never disable this")
    clean.add_argument("--apply", action="store_true")
    install = commands.add_parser("install", help="install an APK on the TV")
    install.add_argument("apk")
    home = commands.add_parser("home", help="set the home screen (preview unless --apply)")
    home.add_argument("component", help="for example tv.unload.home/.HomeActivity")
    home.add_argument("--apply", action="store_true")
    commands.add_parser("check", help="find changes an update has reverted")
    commands.add_parser("restore", help="undo everything TV Unload changed")
    return parser


def _scan(adb, _journal, _args):
    installed, off = adb.packages(), adb.packages(disabled_only=True)
    for entry in service.load_catalogue():
        if entry["package"] in installed:
            state = "off" if entry["package"] in off else "on"
            print(f"[{state:>3}] {entry['category']:<10} {entry['name']}")
            print(f"      {entry['package']} - {entry['effect']}")
    print(f"Home screen: {adb.home() or 'unknown'}")
    return 0


def _packages(adb, _journal, _args):
    print("\n".join(sorted(adb.packages() - adb.packages(disabled_only=True))))
    return 0


def _clean(adb, journal, args):
    # Naming only packages must not switch on the default categories as well.
    categories = args.category or (() if args.package else Categories.DEFAULT)
    chosen, skipped = service.plan(adb, categories, args.package, args.keep)
    for package, reason in skipped.items():
        print(f"skip     {package} ({reason})")
    failures = 0
    for package in chosen:
        if not args.apply:
            print(f"would disable {package}")
            continue
        try:
            service.disable(adb, journal, package)
            print(f"disabled {package}")
        except AdbError as error:
            failures += 1
            print(f"failed   {package}: {error}", file=sys.stderr)
    if not chosen:
        print("Nothing to disable.")
    elif not args.apply:
        print("Preview only. Add --apply to make these changes.")
    return 1 if failures else 0


def _install(adb, _journal, args):
    adb.install(args.apk)
    print("Installed.")
    return 0


def _home(adb, journal, args):
    if not args.apply:
        print(f"Would change home from {adb.home() or 'unknown'} to {args.component}.")
        print("The stock home may be disabled if needed. Add --apply to do it.")
        return 0
    service.change_home(adb, journal, args.component)
    print(f"Home is now {adb.home()}")
    return 0


def _check(adb, journal, _args):
    if not journal.disabled:
        print("TV Unload has nothing turned off on this TV right now.")
        return 0
    back = service.drifted(adb, journal)
    for package in back:
        print(f"enabled again: {package}")
    if not back:
        print("Everything is still as you left it.")
    return 1 if back else 0


def _restore(adb, journal, _args):
    failed = service.restore(adb, journal)
    for package, error in failed.items():
        print(f"not restored: {package}: {error}", file=sys.stderr)
    if not failed:
        print("Everything TV Unload changed is back to how it was.")
    return 1 if failed else 0


COMMANDS = {"scan": _scan, "packages": _packages, "clean": _clean, "install": _install,
            "home": _home, "check": _check, "restore": _restore}


def main(argv=None):
    """Exit codes: 0 done, 1 something failed or drifted, 2 wrong usage."""
    args = build_parser().parse_args(argv)
    adb = Adb(args.device, args.adb)
    try:
        if args.command == "guide":
            # Imported here because the guide itself reuses this module.
            from tv_unload.guide import Guide
            return Guide(adb, args).run()
        if args.command == "connect":
            adb.serial = None
            print(f"Connected to {adb.connect(args.host)}")
            return 0
        adb.select_device()
        return COMMANDS[args.command](adb, Journal(adb.serial, args.state_dir), args)
    except (AdbError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
