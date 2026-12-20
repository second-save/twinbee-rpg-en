"""Release trailer: title cards + docs/media stills + two captured clips, 1280x720 30 fps, silent.
Clips come from emu.py shot runs of build/twinbee.cue (gitignored, re-make them first):
  work/media/intro  --sav work/blank.mcd --route-str "600 -" --mash 45 --mash-key circle --frames 14000 --shot-every 5
  work/media/prof   --sav work/blank.mcd --route-str "1 -" --frames 6500 --shot-every 6   (title idle: profiles)
Usage: .venv/bin/python tools/trailer.py [OUT.mp4]   (default dist/twinbee-rpg-en-trailer.mp4; needs ffmpeg)"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
MEDIA, WORK = ROOT / "docs/media", ROOT / "work/media"
FONT = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
W, H, FPS, FADE = 1280, 720, 30, 10  # FADE in frames
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist/twinbee-rpg-en-trailer.mp4"


def card(*lines):
    """lines: (text, size, grey) tuples, centred as a block on black."""
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    fonts = [ImageFont.truetype(FONT, s) for _, s, _ in lines]
    hs = [d.textbbox((0, 0), t or " ", font=f)[3] + s // 2 for (t, s, _), f in zip(lines, fonts)]
    y = (H - sum(hs)) // 2
    for (t, s, g), f, h in zip(lines, fonts, hs):
        d.text((W // 2, y), t, font=f, fill=g if isinstance(g, tuple) else (g, g, g), anchor="mt")
        y += h
    return im


def fit(im, zoom=1.0):
    """4:3 frame to 960x720 (the PS1 shots are 320/512 px wide, shown at 4:3), pillarboxed; zoom crops the centre."""
    im = im.convert("RGB").resize((round(960 * zoom), round(720 * zoom)), Image.LANCZOS)
    if zoom > 1: im = im.crop(((im.width - 960) // 2, (im.height - 720) // 2, (im.width + 960) // 2, (im.height + 720) // 2))
    out = Image.new("RGB", (W, H))
    out.paste(im, ((W - 960) // 2, 0))
    return out


def still(name, sec):  # slow push-in so stills are not dead frames
    im = Image.open(MEDIA / f"{name}.png")
    n = int(sec * FPS)
    return [fit(im, 1 + 0.05 * i / n) for i in range(n)]


def clip(d, first, last, step, src_fps):
    """emu.py shots f<first>..f<last> every <step> frames, played at real speed (src_fps = 60/step)."""
    frames = []
    for k, n in enumerate(range(first, last + 1, step)):
        f = fit(Image.open(WORK / d / f"f{n:06d}.png"))
        frames += [f] * (round((k + 1) * FPS / src_fps) - round(k * FPS / src_fps))
    return frames


def hold(im, sec):
    return [im] * int(sec * FPS)


T = lambda t, s=40, g=255: (t, s, g)  # noqa: E731
YEL = (255, 214, 64)
shots = [
    hold(card(T("Konami – PlayStation – 1998", 30, 170), T("TwinBee RPG", 110, YEL),
              T("Now in English", 48)), 3.5),
    still("01_title_options", 2.5),
    hold(card(T("The whole story in English"), T("all 2,491 dialogue messages", 30, 170)), 2.5),
    clip("intro", 2460, 3640, 5, 12),
    still("03_melora", 2.2), still("04_madoka", 2.2), still("05_pastel", 2.2), still("06_warumon_bomb", 2.2),
    still("07_lapis", 2.2), still("12_cinnamon", 2.2), still("13_pastel_worst", 2.2), still("14_melora_smiling", 2.2),
    hold(card(T("Menus, battles, shops and saves too"), T("plus name entry, tutorials and the ending staff roll", 30, 170)), 2.5),
    still("09_battle_menu", 2.2), still("16_shop", 2.2), still("02_memory_card", 2.2), still("15_controls", 2.2),
    hold(card(T("Meet the cast")), 1.8),
    clip("prof", 3600, 5100, 6, 20),  # 2x speed,
    hold(card(T("TwinBee RPG – English patch v1.2", 40, YEL), T("github.com/second-save/twinbee-rpg-en", 32, 220),
              T("", 16), T("Fan translation by second-save", 28, 170),
              T("Patch only: bring your own copy of the game", 24, 140)), 5),
]

OUT.parent.mkdir(exist_ok=True)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT)], stdin=subprocess.PIPE)
black = Image.new("RGB", (W, H))
for frames in shots:
    for i, f in enumerate(frames):  # fade each shot in and out through black
        a = min(1, (i + 1) / FADE, (len(frames) - i) / FADE)
        ff.stdin.write(Image.blend(black, f, a).tobytes())
ff.stdin.close()
assert ff.wait() == 0, "ffmpeg failed"
print(OUT)
