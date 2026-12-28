# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""Thin, validated wrapper around the official adb program."""

import re
import subprocess

from tv_unload.config.constants import AdbConstants, Patterns


class AdbError(Exception):
    """A problem worth showing to the user in plain words."""


def require_match(pattern, value, what):
    """Reject anything that could be read as an option or a shell command."""
    if not re.fullmatch(pattern, value):
        raise AdbError(f"That is not a valid {what}: {value!r}")
    return value


class Adb:
    """Runs adb for one device. Each public method costs 1 or 2 round trips."""

    def __init__(self, serial=None, binary=AdbConstants.BINARY):
        self.serial = serial
        self.binary = binary

    def _run(self, *args):
        command = [self.binary]
        if self.serial:
            command += ["-s", self.serial]
        try:
            done = subprocess.run(
                command + list(args), capture_output=True, text=True,
                timeout=AdbConstants.TIMEOUT_SECONDS, check=False)
        except FileNotFoundError:
            raise AdbError("adb was not found. Install Android platform-tools.") from None
        except subprocess.TimeoutExpired:
            raise AdbError("The TV did not answer in time. Is it awake?") from None
        if done.returncode != 0:
            detail = (done.stderr or done.stdout).strip()
            raise AdbError(detail or "adb failed without a message")
        return done.stdout.strip()

    def connect(self, host):
        require_match(Patterns.HOST, host, "TV IP address")
        if ":" not in host:
            host = f"{host}:{AdbConstants.DEFAULT_PORT}"
        output = self._run("connect", host)
        # Some adb versions report a failed connection with exit code 0.
        if "connected to" not in output:
            raise AdbError(output)
        return host

    def pair(self, host, code):
        """Approve this computer with the code from the Wireless debugging page."""
        require_match(Patterns.HOST, host, "TV IP address")
        require_match(Patterns.PAIRING_CODE, code, "6-digit pairing code")
        output = self._run("pair", host, code)
        if "Successfully paired" not in output:
            raise AdbError(output or "Pairing failed")

    def select_device(self):
        """Use the only ready device, or explain why there is no clear choice."""
        lines = [line.split() for line in self._run("devices").splitlines()[1:]]
        states = {parts[0]: parts[1] for parts in lines if len(parts) >= 2}
        ready = [serial for serial, state in states.items() if state == "device"]
        if self.serial:
            if self.serial not in ready:
                raise AdbError(f"{self.serial} is {states.get(self.serial, 'not connected')}.")
            return
        if len(ready) > 1:
            raise AdbError("Several devices are connected. Choose one with --device.")
        if not ready:
            hint = " Accept the prompt on the TV." if "unauthorized" in states.values() else ""
            raise AdbError(f"No TV is ready.{hint} Run: tv-unload connect TV_IP_ADDRESS")
        self.serial = ready[0]

    def packages(self, disabled_only=False):
        """Return installed (or only disabled) package names."""
        args = ["shell", "pm", "list", "packages", "--user", AdbConstants.USER_ID]
        if disabled_only:
            args.append("-d")
        prefix = "package:"
        lines = self._run(*args).splitlines()
        return {line.strip()[len(prefix):] for line in lines if line.startswith(prefix)}

    def _set_enabled(self, package, enabled):
        require_match(Patterns.PACKAGE, package, "package name")
        verb = "enable" if enabled else "disable-user"
        self._run("shell", "pm", verb, "--user", AdbConstants.USER_ID, package)
        # Some firmware prints success and ignores the request, so look again.
        if (package in self.packages(disabled_only=True)) == enabled:
            raise AdbError(f"The TV refused to {verb} {package}")

    def disable(self, package):
        self._set_enabled(package, False)

    def enable(self, package):
        self._set_enabled(package, True)

    def home(self):
        """Return the component that answers the Home button, or None."""
        output = self._run(
            "shell", "cmd", "package", "resolve-activity", "--brief", "--user",
            AdbConstants.USER_ID, "-a", "android.intent.action.MAIN",
            "-c", "android.intent.category.HOME")
        last = output.splitlines()[-1].strip() if output else ""
        return last if re.fullmatch(Patterns.COMPONENT, last) else None

    def set_home(self, component):
        require_match(Patterns.COMPONENT, component, "home component")
        # `$` is legal in class names but special to the TV's shell.
        self._run("shell", "cmd", "package", "set-home-activity", "--user",
                  AdbConstants.USER_ID, component.replace("$", "\\$"))

    def keyboard_package(self):
        value = self._run("shell", "settings", "get", "secure", "default_input_method")
        return value.split("/")[0] if "/" in value else None

    def install(self, apk):
        self._run("install", "-r", str(apk))
