# Authored by: Shubham Tapadiya
# Created: 2026-12-28
# Updated: 2026-12-28
"""Draw docs/images/demo.gif. Needs Pillow; the tool itself does not.

Retells a real run on a TCL Google TV, shortened, with an example address.
Menu and app texts come from the code, so rerun this after changing them.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tv_unload.config.constants import GuideConstants  # noqa: E402
from tv_unload.guide import MENU  # noqa: E402
from tv_unload.service import load_catalogue  # noqa: E402

OUTPUT = ROOT / "docs/images/demo.gif"
FONT_FILE = "DejaVuSansMono.ttf"
SIZE = (900, 640)
MARGIN, LINE, TOP, ROWS = 28, 21, 52, 25
BACK, BAR, FOOT = "#0E1D22", "#1B3138", "#14323A"
TEXT, DIM, INPUT, ON, OFF = "#C3D2D1", "#7F9A9C", "#FFFFFF", "#F2B66D", "#6FD0B5"
STEPS = ("Connect", "Scan", "Turn off ads", "Choose apps", "Done")
ABSENT = ("Spotify",)  # Known to the tool, but not on the TV in this run.
PICKED = ("ESPN", "AMC+", "Crunchyroll")
COLOURS = 32


class Film:
    def __init__(self):
        self.font = ImageFont.truetype(FONT_FILE, 15)
        self.small = ImageFont.truetype(FONT_FILE, 14)
        self.big = ImageFont.truetype(FONT_FILE, 30)
        self.lines, self.frames, self.times = [], [], []
        self.step = 0

    def base(self):
        image = Image.new("RGB", SIZE, BACK)
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, SIZE[0], 38), fill=BAR)
        for index, colour in enumerate((ON, TEXT, OFF)):
            draw.ellipse((MARGIN + index * 22, 13, MARGIN + 12 + index * 22, 25), fill=colour)
        draw.text((SIZE[0] / 2, 19), "tv-unload", DIM, self.small, "mm")
        draw.rectangle((0, SIZE[1] - 58, *SIZE), fill=FOOT)
        width = (SIZE[0] - 2 * MARGIN) / len(STEPS)
        for index, name in enumerate(STEPS):
            left = MARGIN + index * width
            reached = index <= self.step
            draw.rectangle((left, SIZE[1] - 44, left + width - 10, SIZE[1] - 40),
                           fill=ON if reached else "#2D4F57")
            draw.text((left, SIZE[1] - 32), name, INPUT if index == self.step else DIM,
                      self.small)
        return image, draw

    def keep(self, image, milliseconds):
        self.frames.append(image)
        self.times.append(milliseconds)

    def shoot(self, milliseconds, cursor=False):
        image, draw = self.base()
        for row, parts in enumerate(self.lines[-ROWS:]):
            x, y = MARGIN, TOP + row * LINE
            for text, colour in parts:
                draw.text((x, y), text, colour, self.font)
                x += self.font.getlength(text)
            if cursor and row == len(self.lines[-ROWS:]) - 1:
                draw.rectangle((x + 2, y, x + 10, y + 17), fill=ON)
        self.keep(image, milliseconds)

    def say(self, *parts, pause=0):
        self.lines.append(parts)
        if pause:
            self.shoot(pause)

    def type(self, prompt, answer, wait=700, after=500):
        self.lines.append(((prompt, TEXT),))
        self.shoot(wait, cursor=True)
        for end in range(1, len(answer) + 1):
            self.lines[-1] = ((prompt, TEXT), (answer[:end], INPUT))
            self.shoot(90, cursor=True)
        self.shoot(after)

    def menu(self, choice, wait):
        self.lines.clear()
        for line in MENU.strip("\n").splitlines():
            title = line[:4].strip().rstrip(".").isdigit()
            chosen = line.strip().startswith(f"{choice}.")
            self.say((line, ON if chosen else TEXT if title else DIM))
        self.type("Number: ", choice, wait)
        self.lines.clear()

    def restart_tip(self):
        self.say(("", TEXT))
        for line in GuideConstants.RESTART_TIP:
            self.say((line, ON if line == GuideConstants.RESTART_TIP[0] else TEXT))
        self.shoot(3500)

    def card(self, milliseconds):
        image, draw = self.base()
        middle = SIZE[0] / 2
        draw.text((middle, 220), "10 things off. Nothing deleted.", INPUT, self.big, "mm")
        draw.text((middle, 280), "7 ad and tracking extras, 3 unused apps", OFF, self.font, "mm")
        draw.text((middle, 330), "Option 6 is there to undo it all.", TEXT, self.font, "mm")
        self.keep(image, milliseconds)

    def save(self):
        # One shared palette stops colours from flickering between frames.
        sample = Image.new("RGB", (SIZE[0], SIZE[1] * 3))
        for index, frame in enumerate((0, len(self.frames) // 2, -1)):
            sample.paste(self.frames[frame], (0, SIZE[1] * index))
        palette = sample.quantize(COLOURS)
        small = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in self.frames]
        small[0].save(OUTPUT, save_all=True, append_images=small[1:], duration=self.times,
                      loop=0, optimize=False)


# Time and space: O(f) for f frames, each a fixed-size picture.
def main():
    entries = load_catalogue()
    extras = [e for e in entries if e["category"] in ("ads", "telemetry")
              and e["package"].startswith(("com.tcl.", "com.google.android.feedback"))]
    apps = [e for e in entries if e["category"] == "apps" and e["name"] not in ABSENT]
    film = Film()

    film.type("$ ", "./start.command", 600)
    film.say(("TV Unload guide. Nothing changes on the TV unless you say yes.", TEXT), pause=900)
    film.type("192.168.1.25:5555 is already connected. Is that your TV? [y/N] ", "y")

    film.step = 1
    for entry in extras:
        film.say(("[ on] ", ON), (f"{entry['category']:<10} {entry['name']}", TEXT))
        film.say((f"      {entry['package']} - {entry['effect']}", DIM), pause=170)
    film.say(("      ... and the streaming apps", DIM))
    film.say(("Full list saved in tv-report.txt", TEXT), pause=2200)

    film.step = 2
    film.menu("2", 3200)
    film.say(("These will be turned off, not deleted:", TEXT))
    for entry in extras:
        film.say((f"  {entry['package']}", TEXT))
    film.type("Go ahead? [y/N] ", "y", 1500)
    for entry in extras:
        film.say(("  off: ", OFF), (entry["package"], TEXT), pause=260)
    film.say(("", TEXT))
    for line in GuideConstants.RESTART_TIP:
        film.say((line, TEXT))
    film.shoot(1500)

    film.step = 3
    film.menu("3", 1500)
    numbers = []
    for number, entry in enumerate(apps, 1):
        picked = entry["name"] in PICKED
        if picked:
            numbers.append(str(number))
        film.say((f"  {number}. {entry['name']}", INPUT if picked else TEXT),
                 (f" - {entry['effect']}", DIM))
    film.type(f"{GuideConstants.PICK_PROMPT} ",
              " ".join(numbers), 1900)
    film.lines.clear()
    chosen = [e["package"] for e in apps if e["name"] in PICKED]
    film.say(("These will be turned off, not deleted:", TEXT))
    for package in chosen:
        film.say((f"  {package}", TEXT))
    film.type("Go ahead? [y/N] ", "y", 1100)
    for package in chosen:
        film.say(("  off: ", OFF), (package, TEXT), pause=350)
    film.restart_tip()

    film.step = 4
    film.card(4500)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    film.save()
    print(f"{OUTPUT.name}: {len(film.frames)} frames, {sum(film.times) / 1000:.0f} s, "
          f"{OUTPUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
