#!/usr/bin/env python3
# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""A stand-in adb program that keeps a pretend TV in a JSON file."""

import json
import os
import sys
from pathlib import Path

path = Path(os.environ["FAKE_TV"])
tv = json.loads(path.read_text())
args = sys.argv[1:]
if args[:1] == ["-s"]:
    args = args[2:]


def finish(text="", code=0):
    path.write_text(json.dumps(tv))
    print(text)
    sys.exit(code)


def home():
    order = [tv["home"], *tv["homes"]]
    if tv.get("stubborn"):
        order = [*tv["homes"], tv["home"]]
    alive = [c for c in order if c.split("/")[0] not in tv["disabled"]]
    return alive[0] if alive else "No activity found"


if args[0] == "devices":
    finish("List of devices attached\n" + "\n".join(f"{s}\t{v}" for s, v in tv["devices"]))
if args[0] == "connect":
    finish(tv.get("connect", f"connected to {args[1]}"))
if args[0] == "pair":
    finish(tv.get("pair", f"Successfully paired to {args[1]}"))
if args[0] == "install":
    finish("Success")
command = args[1:]
if command[:3] == ["pm", "list", "packages"]:
    names = tv["disabled"] if "-d" in command else tv["installed"]
    finish("\n".join("package:" + n for n in names))
if command[:2] == ["pm", "disable-user"]:
    if command[-1] in tv.get("refuse", []):
        finish("SecurityException", 255)
    if command[-1] not in tv.get("ignore", []):
        tv["disabled"].append(command[-1])
    finish()
if command[:2] == ["pm", "enable"]:
    tv["disabled"] = [n for n in tv["disabled"] if n != command[-1]]
    finish()
if command[:3] == ["cmd", "package", "resolve-activity"]:
    finish("priority=0 preferredOrder=0\n" + home())
if command[:3] == ["cmd", "package", "set-home-activity"]:
    tv["home"] = command[-1]
    finish("Success")
if command[:2] == ["settings", "get"]:
    finish(tv["keyboard"])
finish("unknown command", 1)
