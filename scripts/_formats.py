"""Read the selected canvas, falling back to the original IG size for old decks."""
import re


PIXELS = {"feed": (1080, 1350), "story": (1080, 1920), "slide": (1920, 1080)}
HTML_TAG = re.compile(r"^\s*(?:<!doctype[^>]*>\s*)?<html\b[^>]*>", re.I)
LAYOUT = re.compile(r"""\sdata-dz-format\s*=\s*["'](feed|story|slide)["']""", re.I)


def dimensions(raw, width=None, height=None):
    tag = HTML_TAG.match(raw.removeprefix("\ufeff"))
    match = LAYOUT.search(tag[0]) if tag else None
    standard_width, standard_height = PIXELS[match[1].lower() if match else "feed"]
    return (standard_width if width is None else width,
            standard_height if height is None else height)
