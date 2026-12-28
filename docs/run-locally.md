# Run locally

## What you need

| Tool | Check | Where |
| --- | --- | --- |
| Python 3.10+ | `python3 --version` | python.org |
| adb | `adb version` | developer.android.com/tools/releases/platform-tools |
| Launcher only: JDK 17 | `javac -version` | adoptium.net |
| Launcher only: Android SDK 34 | `ls $ANDROID_HOME/platforms` | Android Studio |

## Prepare the TV

Follow step 1 of [How to use](../HOW-TO-USE.md).

## Install and start

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -e .
tv-unload connect TV_ADDRESS
tv-unload scan
```

On Windows, activate with `.venv\Scripts\activate`.

## Build and use the launcher (optional)

Needs macOS, Linux or WSL.

```bash
export ANDROID_HOME="$HOME/Library/Android/sdk"   # Linux: $HOME/Android/Sdk
./launcher/build.sh
tv-unload install launcher/build/tv-unload.apk
tv-unload home tv.unload.home/.HomeActivity          # preview
tv-unload home tv.unload.home/.HomeActivity --apply
```

Hold OK on an app to move or hide it. Hold OK on TV settings to change colours.
HDMI inputs are not shown; use the Input button on the remote.

## Commands

| Command | What it does |
| --- | --- |
| `guide` | Walks you through everything; `start.command` runs this |
| `scan` | Lists known extras on this TV |
| `packages` | Lists every enabled package |
| `clean` | Previews; `--apply` disables. Options: `--category`, `--package`, `--keep` |
| `check` | Shows what a TV update switched back on |
| `restore` | Undoes everything TV Unload changed |

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -t .
javac -d /tmp/ss launcher/src/tv/unload/home/TileOrder.java \
  launcher/test/TileOrderTest.java && java -cp /tmp/ss tv.unload.home.TileOrderTest
```

The integration tests need macOS, Linux or WSL. Then follow
[manual testing](../manual-testing/README.md), starting with SMOKE-1.

## Redraw the demo GIF

After changing the menu or app list, run `python3 scripts/make_demo.py`. It needs Pillow
(`pip install pillow`) and the DejaVu Sans Mono font.

## Problems

| Message | Fix |
| --- | --- |
| No TV is ready | Wake the TV, accept its prompt, connect again |
| The TV refused to disable | The maker blocks it. Leave that package alone |
| This TV does not allow another home screen | Keep the stock home; `clean` still works |
| Undo file is damaged | Do not delete it: it lists the packages to re-enable |

If the address of the TV changes, its undo file does not follow. Give the TV a fixed address
in your router, or rename the file in `~/.tv-unload`.

## Start over

Run `tv-unload restore` first, then delete `.venv`. Keep `~/.tv-unload` until the TV is
restored.
