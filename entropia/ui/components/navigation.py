from rich.text import Text

from ..foundations.glyphs import art
from .base import Display, fit, hit
from .controls import Selector


class PixelGlyph(Display):
    def __init__(self, glyph, **kwargs):
        super().__init__(**kwargs)
        self.glyph = glyph

    def draw(self, w, h):
        size = 2 if w >= 40 and h >= 20 else 1
        rows = art(self.glyph, self.p, size)
        for row in rows:
            yield fit(row, w, "center")


class AppCarousel(Selector):
    def draw(self, w, h):
        p = self.p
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
    def draw(self, w, h):
        p = self.p
        brand = Text.assemble(
            (" ◢◤◢◤ ", f"bold {p.base} on {p.signal}"),
            ("  E N T R O P Í A  ", "bold " + p.ink),
        )
        if w >= 98:
            brand.append("│  ENGINEERING WORKSTATION    E–07", p.dim)
        status = Text.assemble(
            ("● SIM   ", p.good), ("◩ " + self.app.theme.upper() + "  ", p.signal)
        )
        yield fit(brand, w - status.cell_len) + status
        label = self.screen.caption
        code = self.screen.code
        line = Text.assemble(
            ("  " + code + "  ", p.focus), (label + "  ", "bold " + p.signal)
        )
        yield line + Text("─" * max(0, w - line.cell_len - 8) + "┤▮▮▮▮├─", p.line)


class CommandRail(Display):
    def draw(self, w, h):
        p = self.p
        local = self.screen.commands
        common = [
            ("Esc", "Atrás", "escape"),
            ("F1", "Ayuda", "f1"),
            ("^P", "Buscar", "ctrl+p"),
            ("^T", "Tema", "ctrl+t"),
            ("^Q", "Salir", "ctrl+q"),
        ]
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
            self.screen.command(key)
