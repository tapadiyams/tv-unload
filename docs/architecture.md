# Architecture

```mermaid
flowchart LR
  U[You] -->|command| CLI[cli.py]
  U -->|answers| G[guide.py]
  G -->|request, after a yes| S
  CLI -->|request| S[service.py]
  C[(catalogue.json)] -->|known packages| S
  S -->|package, before each change| J[(Undo file)]
  S -->|disable, enable, set home| A[adb.py]
  A -->|adb command| P[adb program]
  P -->|ADB over Wi-Fi| TV[TV]
  TV -->|package list, current home| S
  S -->|home check failed: re-enable stock home| A
  J -->|list to undo| S
  L[Launcher APK] -->|installed by adb| TV
```

`clean` builds a plan, drops anything protected, and prints it. With `--apply` it writes
each package to the undo file, disables it, then asks the TV whether that worked.
`home` does the same, and rolls back if the new screen does not answer the Home button.

`guide` asks questions, then uses the same planning and undo code as the commands.

## Technology choices

**Google's adb program** talks to Android devices. We run it instead of speaking the
protocol ourselves: pairing and encryption stay Google's job. The cost is one more install.

**Python standard library only.** A Bash script was the alternative, but needs a second
version for Windows and is hard to test. No packages means no lock file and no third-party
licences to track.

**`pm disable-user`, not `pm uninstall`.** Both hide an app. Disabling keeps the app and
its data, so undo is simple.

**Android SDK tools, not Gradle, for the launcher.** Gradle is the usual choice, but this
app has no libraries to fetch. A short script is easier to audit. Move to Gradle if the
launcher ever needs libraries.

## Complexity

Planning is O(c + p) for c catalogue entries and p named packages. The real cost is the
network: about four round trips to plan, then two per package. Notes sit above the code.

## Layout differences

The launcher is a separate Android project, so it lives in `launcher/`, not `src/`. There
is no `.env.example`: the tool reads no secrets. `launcher/build.sh` accepts two optional
settings, `TV_UNLOAD_KEYSTORE` and `TV_UNLOAD_KEY_PASS`.
