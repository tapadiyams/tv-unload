# TV Unload

> Turn off ads and extras on an Android TV over Wi-Fi, and undo it any time.

![Terminal demo: the guide connects to a TV, scans it, turns off seven ad and tracking extras
and three unused apps, asking before each change](docs/images/demo.gif)

*A real run on a TCL Google TV, shortened. The address is an example.*

## What this project does

TV Unload switches off suggestion rows, viewing trackers and unwanted apps on an
Android TV or Google TV. It can also replace the home screen with a plain grid of your
apps. It deletes nothing, and one command puts back everything it changed.

It does not work on Samsung, LG or Roku TVs. Scanning,
turning things off and undo have worked on a TCL Google TV. The optional home screen has not
been built or tried on a real TV yet.

## How to run it

You need Python 3.10+ and a Mac or Linux computer on the TV's Wi-Fi. In
Terminal:

```bash
git clone https://github.com/tapadiyams/tv-unload.git
cd tv-unload
./start.command
```

It walks you through each step and asks before changing anything. The TV setup and the
single commands are in [How to use](HOW-TO-USE.md).

Streaming apps stay on unless you choose them.

**Restart the TV after turning things off or undoing.** Go to Settings > System > Restart, or
unplug it for 30 seconds. Turning it off with the remote usually only puts it to sleep, and old
app icons may stay on the home screen until a real restart.

## Guides

| Guide | What is in it |
| --- | --- |
| [How to use](HOW-TO-USE.md) | TV setup, the guided script, single commands |
| [Run locally](docs/run-locally.md) | Launcher build, tests, problems |
| [Architecture](docs/architecture.md) | Flowchart, design choices, complexity |
| [Licensing](docs/licensing.md) | Who owns what, and your licence options |
| [GitHub token](docs/github-token.md) | How to push this to GitHub |
| [Manual testing](manual-testing/README.md) | What to check on a real TV |

## Architecture

A Python tool drives Google's `adb` program, and writes an undo file before each change.
The launcher is a separate Android app with no permissions. See
[the flowchart](docs/architecture.md), which also covers technology choices and complexity.

## Testing

`PYTHONPATH=src python3 -m unittest discover -s tests -t .` runs the unit and integration
tests. They use a stand-in for the TV, so also do the
[manual checks](manual-testing/README.md).

## Compatibility policy

Commands, exit codes and the undo file format stay backward compatible. New versions
will always read version 1 undo files.

## License

MIT. Use, change and share it freely, but keep the copyright notice. See [LICENSE](LICENSE).
