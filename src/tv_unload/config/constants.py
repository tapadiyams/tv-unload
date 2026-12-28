# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""Fixed application values, grouped by domain."""


class AdbConstants:
    BINARY = "adb"
    DEFAULT_PORT = 5555
    TIMEOUT_SECONDS = 30
    USER_ID = "0"


class StateConstants:
    VERSION = 1
    DIRECTORY = ".tv-unload"
    DIRECTORY_MODE = 0o700


class Categories:
    ADS = "ads"
    TELEMETRY = "telemetry"
    APPS = "apps"
    STOCK_HOME = "stock-home"
    SELECTABLE = (ADS, TELEMETRY, APPS)
    DEFAULT = (ADS, TELEMETRY)


class Safety:
    """Packages that are never disabled, whatever the user passes."""

    PROTECTED = frozenset({
        "android",
        "com.android.shell",
        "com.android.systemui",
        "com.android.settings",
        "com.android.tv.settings",
        "com.android.packageinstaller",
        "com.google.android.packageinstaller",
        "com.android.permissioncontroller",
        "com.google.android.permissioncontroller",
        "com.android.bluetooth",
        "com.android.networkstack",
        "com.google.android.networkstack",
        "com.android.vending",
        "com.google.android.gms",
        "com.google.android.gsf",
        "com.google.android.webview",
        "com.google.android.tungsten.setupwraith",
        "com.google.android.tv.remote.service",
        "com.google.android.inputmethod.latin",
        # TCL: power, HDMI inputs, on-screen menus, remote pairing and settings.
        "com.tcl.autopair",
        "com.tcl.dashboard",
        "com.tcl.globalkeyoverlay",
        "com.tcl.providers.config",
        "com.tcl.suspension",
        "com.tcl.systemserver",
        "com.tcl.systemui.plugin",
        "com.tcl.tv",
        "com.tcl.tvinput",
    })
    PROTECTED_PREFIXES = ("com.android.providers.", "com.android.server.", "com.mediatek.")


class GuideConstants:
    PICK_PROMPT = "Type one or more numbers, such as 4 16 18 (Enter for none):"
    RESTART_TIP = (
        "Now restart the TV, or old icons may stay on the home screen:",
        "  Settings > System > Restart, or unplug it for 30 seconds.",
        "  Turning it off with the remote usually only puts it to sleep.",
    )
    REPORT = "tv-report.txt"
    APK = "launcher/build/tv-unload.apk"
    HOME = "tv.unload.home/.HomeActivity"
    ADB_PAGE = "https://developer.android.com/tools/releases/platform-tools"
    BREW_INSTALL = ("brew", "install", "--cask", "android-platform-tools")


class Patterns:
    PACKAGE = r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*"
    COMPONENT = PACKAGE + r"/\.?[A-Za-z][A-Za-z0-9_.$]*"
    PAIRING_CODE = r"[0-9]{6}"
    HOST = r"[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?(?::[0-9]{1,5})?"
