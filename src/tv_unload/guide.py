# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""Step-by-step mode. Previews every change, and asks before making it."""

import contextlib
import io
import shutil
import subprocess
from pathlib import Path

from tv_unload import cli, service
from tv_unload.adb import AdbError
from tv_unload.config.constants import Categories, GuideConstants
from tv_unload.state import Journal

TV_STEPS = """
On the TV (Android TV or Google TV only, not Roku or Fire TV):
  1. Go to Settings > System > About and press OK on the build number
     (named as "Android TV OS Build") seven times.
  2. In Settings > System > Developer options, turn on USB debugging.
     If the TV only offers Wireless debugging, turn that on instead.
  3. Find the IP address: press Home, open Settings (the gear icon), then
     Network & Internet, and select the Wi-Fi network that says Connected.
     It looks like 192.168.1.25. Not there? Try System > About > Status.
     For Wireless debugging, use the address and port on its own page.
"""

MENU = """
What would you like to do?

  1. Scan the TV again
     Lists the known extras and whether each is on or off. Changes nothing.

  2. Turn off ads and trackers
     Stops promo messages, promo rows, shop demo tools and log reports.
     Your streaming apps stay on. Shows the list and asks first.

  3. Choose apps to turn off
     Pick one or several apps you never use. They are hidden, not deleted.

  4. Use the TV Unload home screen
     Replaces the Google TV home with a plain grid of your apps, without ads.
     You lose its suggestions and search. Riskiest option: try 2 first.

  5. Check what a TV update switched back on
     TV updates can undo your choices. This finds them. Changes nothing.

  6. Undo everything
     Turns back on all that TV Unload turned off, and the old home screen.

  7. Quit
     Closes this guide. Your changes stay as they are.
"""


def ask(question):
    return input(f"{question} ").strip()


def agreed(question):
    """Only a clear yes counts; pressing Enter means no."""
    return ask(f"{question} [y/N]").lower() in ("y", "yes")


class Guide:
    def __init__(self, adb, args):
        self.adb = adb
        self.state_dir = args.state_dir
        self.report = Path(args.report)
        self.journal = None

    def run(self):
        print("TV Unload guide. Nothing changes on the TV unless you say yes.")
        try:
            if not self._have_adb():
                return 1
            self._connect()
            self.journal = Journal(self.adb.serial, self.state_dir)
            self._scan()
            self._menu()
        except (EOFError, KeyboardInterrupt):
            print("\nStopped. To undo changes later, choose 6 in this guide.")
        return 0

    def _have_adb(self):
        if shutil.which(self.adb.binary):
            return True
        print("This needs Google's adb tool, which is not installed.")
        if shutil.which(GuideConstants.BREW_INSTALL[0]):
            if agreed(f"Run `{' '.join(GuideConstants.BREW_INSTALL)}` now?"):
                subprocess.run(GuideConstants.BREW_INSTALL, check=False)
                if shutil.which(self.adb.binary):
                    return True
        print(f"Install it from {GuideConstants.ADB_PAGE}, then start again.")
        return False

    def _connect(self):
        """Repeat until one TV is ready, explaining each failure."""
        with contextlib.suppress(AdbError):
            self.adb.select_device()
            if agreed(f"{self.adb.serial} is already connected. Is that your TV?"):
                return
        print(TV_STEPS)
        while True:
            self.adb.serial = None
            try:
                if agreed("Does the TV offer a 6-digit pairing code?"):
                    self.adb.pair(ask("IP address and port beside the code:"), ask("Code:"))
                    print("Paired. Now use the port on the main Wireless debugging page.")
                self.adb.serial = self.adb.connect(ask("TV IP address:"))
                ask("If the TV shows a prompt, choose Allow. Then press Enter.")
                self.adb.select_device()
                print(f"Connected to {self.adb.serial}")
                return
            except AdbError as error:
                print(f"That did not work: {error}\nLet's try again. Ctrl+C stops.")

    def _menu(self):
        actions = {"1": self._scan, "2": self._ads, "3": self._apps, "4": self._home,
                   "5": self._check, "6": self._restore}
        while True:
            print(MENU)
            choice = ask("Number:")
            if choice == "7":
                return
            if choice not in actions:
                print("Please type a number from 1 to 7.")
                continue
            try:
                actions[choice]()
            except (AdbError, OSError) as error:
                print(f"That did not work: {error}")

    def _scan(self):
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            cli.COMMANDS["scan"](self.adb, self.journal, None)
        print(text.getvalue(), end="")
        with contextlib.redirect_stdout(text):
            print("\nAll enabled packages:")
            cli.COMMANDS["packages"](self.adb, self.journal, None)
        self.report.write_text(text.getvalue(), encoding="utf-8")
        print(f"Full list saved in {self.report}")

    # Time: O(p) for p chosen packages, each costing about 2 adb round trips.
    def _turn_off(self, categories, extra=()):
        chosen, skipped = service.plan(self.adb, categories, extra)
        for package, reason in skipped.items():
            print(f"  skipping {package} ({reason})")
        if not chosen:
            print("Nothing to turn off.")
            return
        print("These will be turned off, not deleted:")
        for package in chosen:
            print(f"  {package}")
        if not agreed("Go ahead?"):
            print("Nothing was changed.")
            return
        changed = False
        for package in chosen:
            try:
                service.disable(self.adb, self.journal, package)
                changed = True
                print(f"  off: {package}")
            except AdbError as error:
                print(f"  failed: {package}: {error}")
        if changed:
            self._restart_tip()

    @staticmethod
    def _restart_tip():
        print("\n" + "\n".join(GuideConstants.RESTART_TIP))

    def _ads(self):
        self._turn_off(Categories.DEFAULT)

    def _apps(self):
        enabled = self.adb.packages() - self.adb.packages(disabled_only=True)
        apps = [entry for entry in service.load_catalogue()
                if entry["category"] == Categories.APPS and entry["package"] in enabled]
        for number, entry in enumerate(apps, 1):
            print(f"  {number}. {entry['name']} - {entry['effect']}")
        print("Pick several at once by putting a space between the numbers.")
        print(f"You can also type a package name from {self.report}.")
        answer = ask(GuideConstants.PICK_PROMPT)
        extra = []
        for word in answer.replace(",", " ").split():
            if word.isdecimal():
                if not 1 <= int(word) <= len(apps):
                    print(f"There is no number {word}. Nothing was changed.")
                    return
                word = apps[int(word) - 1]["package"]
            extra.append(word)
        self._turn_off((), extra)

    def _home(self):
        package = GuideConstants.HOME.split("/")[0]
        apk = Path(GuideConstants.APK)
        if apk.exists():
            if not agreed("Install the TV Unload home screen on the TV?"):
                return
            self.adb.install(apk)
        elif package not in self.adb.packages():
            print("The home screen app is not built yet. See docs/run-locally.md.")
            return
        print("The stock home may be turned off if the TV insists on it.")
        if agreed("Make TV Unload the home screen?"):
            service.change_home(self.adb, self.journal, GuideConstants.HOME)
            print("Done. Press Home on the remote to see it.")

    def _check(self):
        cli.COMMANDS["check"](self.adb, self.journal, None)

    def _restore(self):
        if agreed("Undo everything TV Unload changed on this TV?"):
            had_changes = bool(self.journal.disabled or self.journal.previous_home)
            cli.COMMANDS["restore"](self.adb, self.journal, None)
            if had_changes:
                self._restart_tip()
