from .glyphs import art, sprite
from .themes import PALETTES, Palette


def register_themes(app):
    """Install the built-in themes without changing the active Textual theme."""
    for name, palette in PALETTES.items():
        app.register_theme(palette.theme(name))


__all__ = ["PALETTES", "Palette", "art", "register_themes", "sprite"]
