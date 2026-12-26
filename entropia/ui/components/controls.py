from rich.text import Text
from textual.message import Message

from .base import Display, fit, hit
from .graphics import meter


class Selector(Display, can_focus=True):
    class Changed(Message):
        def __init__(self, control, activated):
            super().__init__()
            self.selector = control
            self.activated = activated

    def __init__(self, options, index=0, **kwargs):
        super().__init__(**kwargs)
        self.options = options
        self.index = index

    @property
    def choice(self):
        return self.options[self.index] if self.options else None

    def replace(self, options, index=0):
        self.options = options
        self.index = max(0, min(len(options) - 1, index))
        self.refresh()

    def choose(self, index, activated=False):
        if self.options:
            self.index = index % len(self.options)
            self.refresh()
            self.post_message(self.Changed(self, activated))

    def on_key(self, event):
        if event.key in ("left", "right", "up", "down", "enter", "space"):
            event.stop()
            event.prevent_default()
            activate = event.key in ("enter", "space")
            delta = 0 if activate else (1 if event.key in ("right", "down") else -1)
            self.choose(self.index + delta, activate)

    def on_click(self, event):
        self.focus()
        index = event.style.meta.get("command")
        if isinstance(index, int):
            self.choose(index, True)

    def on_focus(self):
        self.refresh()

    def on_blur(self):
        self.refresh()


class BankSelector(Selector):
    def draw(self, w, h):
        if not self.options:
            return
        p = self.p
        row = Text()
        n = len(self.options)
        for i, option in enumerate(self.options):
            size = w * (i + 1) // n - w * i // n
            active = i == self.index
            style = (
                f"bold {p.base} on {p.signal}" if active else f"{p.dim} on {p.panel}"
            )
            if active and (self.has_focus or self.has_class("demo-focus")):
                style = f"bold {p.base} on {p.focus}"
            label = fit(option, size, "center").plain
            row.append_text(hit(label, i, style))
        yield row


class ScopeSelector(BankSelector):
    def on_key(self, event):
        if event.key in ("enter", "space"):
            event.prevent_default()
            event.stop()
            self.choose(self.index + 1, True)


class DepthSelector(BankSelector):
    def __init__(self, options, counts=(), **kwargs):
        super().__init__(options, **kwargs)
        self.counts = counts

    def draw(self, w, h):
        yield from super().draw(w, h)
        p = self.p
        n = len(self.options)
        if h > 2 and self.counts:
            detail = Text()
            for i, count in enumerate(self.counts):
                size = w * (i + 1) // n - w * i // n
                label = f"{count:02} CHECKS"
                detail.append_text(
                    hit(
                        fit(label, size, "center").plain,
                        i,
                        p.glow if i == self.index else p.dim,
                    )
                )
            yield detail
        if h > 1:
            bar = meter(p, self.index + 1, w, n)
            for i in range(n):
                bar.apply_meta({"command": i}, w * i // n, w * (i + 1) // n)
            yield bar


class DiagnosticList(Selector):
    def draw(self, w, h):
        p = self.p
        start = max(0, min(self.index - h // 2, len(self.options) - h))
        for i, entry in enumerate(self.options[start : start + h], start):
            selected = i == self.index
            color = (
                p.focus
                if selected and (self.has_focus or self.has_class("demo-focus"))
                else p.signal
                if selected
                else p.dim
            )
            row = Text("▸ " if selected else "  ", color)
            row.append_text(fit(entry, max(0, w - 2)))
            if selected:
                row.stylize("bold on " + p.panel)
                if isinstance(entry, str):
                    row.stylize(color)
            row.apply_meta({"command": i})
            yield row


class ModuleSlot(Display, can_focus=True):
    def __init__(self, label, level, **kwargs):
        super().__init__(**kwargs)
        self.label = label
        self.level = level

    def draw(self, w, h):
        color = self.p.focus if self.has_focus else self.p.signal
        yield Text.assemble(
            ("◉ " if self.level else "○ ", color),
            (self.label.ljust(10), color if self.level else self.p.dim),
            meter(self.p, self.level, max(1, w - 17)),
            (f"{self.level:4}", color),
        )

    def set(self, level):
        self.level = max(0, min(100, level))
        self.refresh()
        self.post_message(Selector.Changed(self, True))

    def on_click(self, event):
        self.focus()
        x = event.get_content_offset(self)
        if x and x.x >= 12:
            self.set(round(10 * (x.x - 11) / max(1, self.content_size.width - 17)) * 10)
        else:
            self.set(0 if self.level else 100)

    def on_key(self, event):
        if event.key in ("enter", "space", "left", "right", "up", "down"):
            event.stop()
            if event.key in ("up", "down"):
                (
                    self.screen.focus_next
                    if event.key == "down"
                    else self.screen.focus_previous
                )()
            elif event.key in ("enter", "space"):
                self.set(0 if self.level else 100)
            else:
                self.set(self.level + (10 if event.key == "right" else -10))


class PatchBay(Display):
    def __init__(self, levels, **kwargs):
        super().__init__(**kwargs)
        self.levels = levels

    def draw(self, w, h):
        p = self.p
        for i, level in enumerate(self.levels):
            color = p.signal if level else p.line
            wire = "─" * max(1, w - 16)
            join = "┐" if not i else "┴" if i == len(self.levels) - 1 else "┤"
            yield Text.assemble(
                (f" {i + 1:02} " + ("◉" if level else "○") + wire + join, color),
                ("──▶ MIX " if i == len(self.levels) - 1 else "", p.focus),
            )
