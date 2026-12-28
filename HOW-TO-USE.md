# How to use TV Unload

## 1. On the TV

This only works if it runs Android TV or Google TV. Some TCLs run Roku or Fire TV.

- Go to Settings > System > About and press OK on the build number (named as
  "Android TV OS Build") seven times.
- In Settings > System > Developer options, turn on USB debugging.
  If the TV only offers Wireless debugging, turn that on instead.
- Find the TV's IP address, as shown below.

### Find the IP address

1. Press Home, then open Settings (the gear icon, top right).
2. Choose Network & Internet.
3. Select the Wi-Fi network that says Connected and press OK.
4. Look for IP address. It usually looks like `192.168.1.25`.

If it is not there, try Settings > System > About > Status. Menu names vary between models.

Type that number when the guide asks for "TV IP address". Normal USB debugging needs no port.
For Wireless debugging, use the address and port shown in Settings > System >
Developer options > Wireless debugging.

The TV and the computer must be on the same Wi-Fi.

## 2. On your Mac: the guided way

Open Terminal, go to this folder, and start the guide:

```bash
cd /path/to/tv-unload
./start.command
```

You can also double-click `start.command` in Finder. If macOS blocks it, use Terminal.

The guide checks for `adb`, connects to the TV and scans it, then shows a menu. It shows what
will change and asks first. Pressing Enter means no. The scan is saved in `tv-report.txt`.

### What each menu option does

| Option | What it does | Changes the TV? |
| --- | --- | --- |
| 1. Scan | Lists known extras, on or off, and saves all app names | No |
| 2. Ads and trackers | Turns off promos, shop demos and log reports | After a yes |
| 3. Choose apps | Turns off apps you pick, such as `4 16 18`. Nothing is deleted | After a yes |
| 4. Home screen | Swaps the Google TV home for a plain grid of your apps | After a yes |
| 5. Check | Finds what a TV update switched back on. Use 2 or 3 to redo it | No |
| 6. Undo | Puts back everything TV Unload changed | After a yes |
| 7. Quit | Closes the guide. Your changes stay | No |

**Restart the TV after turning things off or undoing.** Go to Settings > System > Restart, or
unplug it for 30 seconds. Turning it off with the remote usually only puts it to sleep, and old
app icons may stay on the home screen until a real restart.

Then check the remote, sound, Wi-Fi and HDMI. If an app you turned off still shows, select it. If
it will not open, or offers to install, it is off: hold OK on the icon to look for a way to remove
it. Google TV may also show it as a suggestion, which TV Unload cannot remove.

Option 4 is the riskiest: a TV without a working home screen may not start properly. Its app
must be built first; see [Run locally](docs/run-locally.md). You lose the Google TV
suggestions and search, and switch HDMI with the Input button on the remote.

## 3. Or type the commands yourself

```bash
brew install --cask android-platform-tools
cd /path/to/tv-unload
export PYTHONPATH=src
python3 -m tv_unload connect TV_IP_ADDRESS   # then accept the prompt on the TV
python3 -m tv_unload scan                 # changes nothing
python3 -m tv_unload clean                # shows what would be turned off
python3 -m tv_unload clean --apply        # turns it off
python3 -m tv_unload restore              # undoes it all
```

If the TV shows a 6-digit code, first run `adb pair TV_IP_ADDRESS:PORT`
with the port beside the code.
Then connect with the port on the main Wireless debugging page.

## 4. When you finish

Turn debugging off on the TV. While on, it lets approved computers control the TV. Turn it on
again if you want to undo or check something later.

Problems? See [Run locally](docs/run-locally.md#problems).
