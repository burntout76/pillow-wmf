"""Control characters that an outline font lacks.

The same as ``missing_accent_cases`` in every name that ``probe-windows-missing-accents.py`` uses. The fonts differ in
what makes Windows look for another: the characters of ``WHOLE_GLYPHS`` and rules for Latin. One has a control character
itself. A stand-in draws most control characters as a box of its own, or has none and a font linked to it has them all.
"""

from functools import cache

import missing_accent_cases as accents
import missing_kana_cases as kana
from kerning_font import WHOLE_GLYPHS, font_bytes

NAME, WINDOWS = "Pillow WMF Code", accents.WINDOWS
CONTROLS = "".join(map(chr, (*range(0x20), *range(0x7F, 0xA0))))
UNLENT = "\x05\x06"  # The stand-in lacks these, too.
OWN = {"own": (0x03, 440, (60, 0, 380, 300))}
OUTLINES = {
    "Bare": ({}, ""),
    "Whole": (WHOLE_GLYPHS, ""),
    "Latin": (accents.JOINED, accents.RULES),
    "Whole Latin": (WHOLE_GLYPHS | accents.JOINED, accents.RULES),
    "Whole Own": (WHOLE_GLYPHS | OWN, ""),
}
# Each has a width and a box of its own, so that a picture tells whether it was drawn and which.
SIGNS = {
    f"control{ord(character)}": (ord(character), 300 + 8 * index, (40, 60 + 8 * index, 240, 140 + 8 * index))
    for index, character in enumerate(CONTROLS)
}
BOXES = "AB"


@cache
def fonts():
    """The family and bytes of each font."""
    letters = {name: accents.LETTERS[name] for name in (".notdef", "space", "A", "B", "ie")}
    options = {"unicode": 0b11 | 1 << 9 | 1 << 31, "pages": accents.LATIN | accents.CYRILLIC}
    return {
        f"{NAME} {name}": font_bytes(f"{NAME} {name}", letters | more, rules, **options)
        for name, (more, rules) in OUTLINES.items()
    }


def stand_ins():
    """Fonts named as Windows' own: with the control characters, and with a link that has them."""
    options = {"unicode": 0b11 | 1 << 9 | 1 << 31, "pages": accents.LATIN | accents.CYRILLIC, "windows": (920, 210)}
    signs = {name: sign for name, sign in SIGNS.items() if chr(sign[0]) not in UNLENT}
    return {
        "signs": font_bytes(WINDOWS, accents.OTHERS | signs, "", **options),
        "linked": font_bytes(WINDOWS, accents.OTHERS, "", **options),
    }


@cache
def linked():
    """A font to link to the last of ``stand_ins``, of another height."""
    return kana.link_bytes(f"{NAME} Link", SIGNS)


TURNS = accents.TURNS
MORE_TURNS = "level advanced", "font 30", "font 90", "world 30", "world 90", "down"
BREAKS = (2, 10)
SOME = "\x01\x05\x07\t\r\x1c\x7f\x81"
EACH = {f"{ord(one):02x} between": (f"BA{one}AB", ()) for one in CONTROLS}
FORMS = {
    f"{ord(character):02x} {name}": value
    for character in SOME
    for name, value in {
        "alone": (character, ()),
        "last": (f"BA{character}", ()),
        "first": (f"{character}BA", ()),
        "given": (f"BA{character}AB", (22, 24, 19, 21, 23)),
        "justified": (f"BA {character}A B", (), BREAKS),
    }.items()
} | {
    "two": ("B\x01\x02A", ()),
    "own": ("B\x03A", ()),
    "own and lacked": ("B\x03\x01A", ()),
    "one unlent": ("B\x01\x05A", ()),
    "with delete": ("B\x01\x7fA", ()),
    "with high": ("B\x01\x81A", ()),
    "high alone": ("B\x81\x82A", ()),
    "with tab": ("B\x01\t\x02A", ()),
    "apart": ("B\x01A\x07B", ()),
    "spaced": ("B \x01 A", ()),
    "cyrillic": ("B\x01\u0438", ()),
    "plain": ("BABA", ()),
}
TEXTS = EACH | FORMS
KANA = {}


def height(family):
    return -40


def cases():
    """Each font, whether it is asked for with an @ for vertical text, turn, text and alignment."""
    turned = [text for text in FORMS if not text.startswith(("05", "0d", "1c"))]
    turned += [f"{ord(one):02x} between" for one in "\x01\x07\t\x7f"]
    result = []
    for family in fonts():
        result += [(family, False, "level", text, 24 | way) for way in (0, 256) for text in TEXTS]
        result += [(family, False, turn, text, 24) for turn in MORE_TURNS for text in turned]
    return result
