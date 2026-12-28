# Manual testing

Run the smoke test before every release, on a TV you can factory-reset. The automated tests
use a pretend TV and cannot show what real firmware does.

| ID | Steps | Expected |
| --- | --- | --- |
| SMOKE-1 | `connect`, then `scan` | Extras on the TV are listed; nothing changes |
| SMOKE-2 | `clean`, then `clean --apply` | Preview matches what is disabled |
| SMOKE-3 | Restart the TV | It starts; remote, sound and Wi-Fi work |
| SMOKE-4 | `restore`, then restart | The TV is as it was before SMOKE-2 |
| GUIDE-1 | Run `./start.command`, connect, quit | Connects, scans, saves the report |
| GUIDE-2 | Choose 2, answer no, then yes | Only yes changes the TV |
| GUIDE-3 | Choose 6, answer yes | Everything is back |
| GUIDE-4 | Double-click `start.command` in Finder | The guide opens |
| HOME-1 | Build, `install`, `home ... --apply`, press Home | TV Unload opens |
| HOME-2 | Restart the TV | TV Unload opens by itself |
| HOME-3 | Open three apps and TV settings | Each opens; Home returns |
| HOME-4 | Hold OK on an app: move, hide, app info | Each works and survives a restart |
| HOME-5 | Hold OK on TV settings: colours, show hidden | Colours change; apps return |
| HOME-6 | `restore`, press Home | The original home returns |
| HOME-7 | View from the sofa | Focus is clear and text is readable |

| Changed file | Run |
| --- | --- |
| `cli.py`, `service.py`, `adb.py`, `state.py`, `config/constants.py` | SMOKE, HOME-1, HOME-6 |
| `guide.py`, `start.command` | GUIDE |
| `catalogue.json` | SMOKE |
| `launcher/` | HOME |

Copy `run-template.md` into `runs/` for each run.
