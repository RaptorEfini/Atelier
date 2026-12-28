from dataclasses import dataclass
from typing import NamedTuple

from rich.text import Text
from textual.message import Message

from ..foundations.glyphs import Glyph, art
from .base import Display, fit, hit
from .controls import Selector


@dataclass(frozen=True)
class Branding:
    title: str = ""
    subtitle: str = ""
    status: str = ""
    mark: str = "◢◤◢◤"


@dataclass(frozen=True)
class CarouselItem:
    name: str
    glyph: Glyph


@dataclass(frozen=True)
class CartridgeItem:
    title: str
    code: str
    kind: str
    glyph: Glyph
    description: str


class Command(NamedTuple):
    key: str
    label: str
    action: str


class PixelGlyph(Display):
    DEFAULT_CSS = """
PixelGlyph { height: 10; }
"""

    def __init__(self, glyph, **kwargs):
        super().__init__(**kwargs)
        self.glyph = glyph

    def draw(self, w, h):
        size = 2 if w >= 40 and h >= 20 else 1
        rows = art(self.glyph, self.p, size)
        for row in rows:
            yield fit(row, w, "center")


class AppCarousel(Selector):
    DEFAULT_CSS = """
AppCarousel { height: 1fr; min-height: 13; }
AppCarousel, AppCarousel:focus { border: none; }
"""

    def draw(self, w, h):
        p = self.p
        if not self.options:
            return [self.empty()]
        size = 2 if w >= 104 and h >= 23 else 1
        middle = w // 2
        step = min(w // 3, 48)
        y0 = max(1, (h - size * 10 - 2) // 2)
        rows = [Text() for _ in range(h)]

        def put(x, y, text, command=None):
            if not 0 <= y < h:
                return
            line = rows[y]
            if x < line.cell_len:
                return
            line.append(" " * (x - line.cell_len))
            if command is not None:
                text.apply_meta({"command": command})
            line.append_text(text)

        for offset in (-1, 0, 1) if w >= 76 else (0,):
            i = (self.index + offset) % len(self.options)
            category = self.options[i]
            selected = offset == 0
            cx = middle + step * offset
            scale = size if selected else 1
            y = y0 + (size - scale) * 5
            radius = scale * 10 + 2
            if selected:
                color = (
                    p.focus
                    if self.has_focus or self.has_class("demo-focus")
                    else p.signal
                )
                for j, corner in ((y - 1, "╭─╴"), (y + scale * 10, "╰─╴")):
                    put(cx - radius - 1, j, Text(corner, color), i)
                for dy in range(-1, 2):
                    put(
                        cx - radius - 3,
                        y + scale * 5 + dy,
                        Text("◀" if dy == 0 else " ", color),
                        i - 1,
                    )
            for j, line in enumerate(art(category.glyph, p, scale, not selected)):
                put(cx - 10 * scale, y + j, line, i)
            if selected:
                for j, corner in ((y - 1, "╶─╮"), (y + scale * 10, "╶─╯")):
                    put(cx + radius - 2, j, Text(corner, color), i)
                put(cx + radius + 1, y + scale * 5, Text("▶", color), i + 1)
            title = (
                " ".join(category.name.upper()) if selected else category.name.upper()
            )
            put(
                cx - len(title) // 2,
                y + scale * 10 + 1,
                Text(title, ("bold " + p.glow) if selected else p.dim),
                i,
            )
        return rows

    def on_click(self, event):
        event.prevent_default()
        self.focus()
        target = event.style.meta.get("command")
        if isinstance(target, int):
            self.choose(target, target == self.index)


class AppCartridge(Display):
    DEFAULT_CSS = """
AppCartridge { height: 1fr; width: 3fr; background: $surface; padding: 1 3; }
"""

    def __init__(self, item=None, **kwargs):
        super().__init__(**kwargs)
        self.item = item

    def draw(self, w, h):
        p = self.p
        if not self.item:
            yield Text("  —  Sin selección", p.dim)
            return
        item = self.item
        yield Text.assemble(
            (f" {item.code} ", f"bold {p.base} on {p.signal}"),
            ("  " + item.kind, p.dim),
        )
        if h >= 17:
            yield Text()
        if h >= 15:
            for row in art(item.glyph, p, 2 if h >= 28 and w >= 42 else 1):
                yield fit(row, w, "center")
        if h >= 17:
            yield Text()
        yield Text(item.title, "bold " + p.glow)
        yield from Text(item.description, p.ink).wrap(self.app.console, w)


class ContextRail(Display):
    DEFAULT_CSS = """
ContextRail { height: 3; background: $surface; padding-top: 1; }
"""

    def __init__(self, branding=Branding(), code="", caption="", **kwargs):
        super().__init__(**kwargs)
        self.branding = branding
        self.code = code
        self.caption = caption
        self.status_color = None

    def draw(self, w, h):
        p = self.p
        brand = Text.assemble(
            (f" {self.branding.mark} ", f"bold {p.base} on {p.signal}"),
            (f"  {self.branding.title}  ", "bold " + p.ink),
        )
        if w >= 98 and self.branding.subtitle:
            brand.append("│  " + self.branding.subtitle, p.dim)
        status = Text.assemble(
            (
                f"● {self.branding.status}   " if self.branding.status else "",
                self.status_color or p.good,
            ),
            ("◩ " + self.app.theme.upper() + "  ", p.signal),
        )
        yield fit(brand, w - status.cell_len) + status
        label = self.caption
        code = self.code
        line = Text.assemble(
            ("  " + code + "  ", p.focus), (label + "  ", "bold " + p.signal)
        )
        yield line + Text("─" * max(0, w - line.cell_len - 8) + "┤▮▮▮▮├─", p.line)


class CommandRail(Display):
    DEFAULT_CSS = """
CommandRail { height: 3; padding-top: 1; background: $surface; }
"""

    class Invoked(Message):
        def __init__(self, action):
            super().__init__()
            self.action = action

    def __init__(self, commands=(), common=(), **kwargs):
        super().__init__(**kwargs)
        self.commands = commands
        self.common = common

    def draw(self, w, h):
        p = self.p
        local = self.commands
        common = self.common
        for commands in (local, common):
            row = Text()
            pad = "  " if w > 92 else " "
            for key, label, action in commands:
                row.append(pad)
                row.append_text(
                    hit(
                        f" {key} ",
                        action,
                        f"bold {p.base} on {p.focus if commands is local else p.dim}",
                    )
                )
                row.append_text(hit(" " + label, action, p.ink))
            yield row

    def on_click(self, event):
        key = event.style.meta.get("command")
        if key:
            self.post_message(self.Invoked(key))
