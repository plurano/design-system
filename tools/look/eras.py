"""Palettes of real machines and the reader for the character maps."""

from pathlib import Path

SPRITES = Path(__file__).resolve().parent / "sprites"
ERAS = ("4shade", "8bit", "16bit")

# 4 shades: default palette of the bgb handheld emulator, https://lospec.com/palette-list/nintendo-gameboy-bgb
DMG = dict(zip("0123", ("#081820", "#346856", "#88c070", "#e0f8d0"), strict=True))
# 8 bit: 2C02 picture chip, file 2C02G_U_wiki.pal from https://www.nesdev.org/wiki/PPU_palettes
NES_ROWS = (
    "575757 000c8e 0800a6 340096 550061 630015 5a0000 3c0e00 112800 003b00 004200 003a05 002652 000000",
    "a5a5a5 0041d9 2f1eff 6704f2 9400b4 aa0057 a31800 803900 4b5b00 137600 008100 007923 006288 000000",
    "ffffff 4a9fff 797eff af63ff dd55ff f757c2 f76a63 dc8810 aea900 78c400 4ad211 2fcf64 2fbdc4 414141",
    "ffffff b9ddff cad1ff dec6ff f0c0ff fcc0ee fdc6ca f5d0aa e4dd95 d0e892 bdeea2 b2eec0 b0e8e3 b3b3b3",
)
NES = {f"{r}{c:X}": f"#{v}" for r, row in enumerate(NES_ROWS) for c, v in enumerate(row.split())}
NES["0F"] = "#000000"


class LookError(ValueError):
    """A sprite, a project or a finished picture breaks a rule of the kit."""


def snes(colour):
    """16 bit: 5 bits per channel, https://snes.nesdev.org/wiki/Palettes ; every channel is a multiple of 8."""
    if any(int(colour[i : i + 2], 16) % 8 for i in (1, 3, 5)):
        raise LookError(f"{colour} is not a 15 bit colour")
    return colour


class Sprite:
    """One object as rows of letters and a colour for each letter; '.' leaves the cell open."""

    def __init__(self, rows, pal):
        """rows of equal length; pal maps each letter to a colour"""
        self.rows, self.pal, self.w, self.h = rows, pal, len(rows[0]), len(rows)


def palette(head, era):
    """letter to colour, read from the first line of a sprite file"""
    if era == "4shade":
        if head != "pal dmg":
            raise LookError("a 4 shade sprite starts with 'pal dmg'")
        return DMG
    pairs = [t.split("=", 1) for t in head.split()[1:]]
    return {k: NES[v] if era == "8bit" else snes(v) for k, v in pairs}


def load(name, era):
    """Sprite sprites/<name>.<era>.txt: first line 'pal ...', then one row of letters per row of cells."""
    path = SPRITES / f"{name}.{ERAS[era]}.txt"
    head, *lines = path.read_text("utf-8").rstrip("\n").splitlines()
    try:
        pal = palette(head, ERAS[era])
    except (KeyError, ValueError) as exc:
        raise LookError(f"{path}: {exc}") from exc
    width = max(map(len, lines))
    rows = [r.ljust(width, ".") for r in lines]
    unknown = {c for r in rows for c in r} - set(pal) - {"."}
    if unknown:
        raise LookError(f"{path}: no colour for {sorted(unknown)}")
    return Sprite(rows, pal)
