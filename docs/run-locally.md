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
tv-unload connect TV_IP_ADDRESS
tv-unload scan
```

On Windows, activate with `.venv\Scripts\activate`.

## Build and use the launcher (optional)

Needs macOS, Linux or WSL. On a Mac with Homebrew, install the tools once. The last command
shows Google's licence terms and asks you to accept them:

```bash
brew install openjdk@17 && brew install --cask android-commandlinetools
export ANDROID_HOME="$(brew --prefix)/share/android-commandlinetools"
export JAVA_HOME="$(brew --prefix openjdk@17)" PATH="$(brew --prefix openjdk@17)/bin:$PATH"
sdkmanager --sdk_root="$ANDROID_HOME" "platforms;android-34" "build-tools;34.0.0"
```

With Android Studio, install the same two parts in its SDK Manager instead, and set
`ANDROID_HOME` to `$HOME/Library/Android/sdk` (Linux: `$HOME/Android/Sdk`). Then build:

```bash
./launcher/build.sh
```

Start `./start.command` and choose 4. Say yes to installing, but **no** to making it the home
screen. Open TV Unload from your apps and try it first. When it works, choose 4 again and say
yes to both. To go back, choose 6.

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
