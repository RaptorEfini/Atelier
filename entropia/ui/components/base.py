from rich.style import Style
from rich.text import Text
from textual.containers import Vertical
from textual.widget import Widget
from textual.widgets import Static


def fit(value, width, align="left"):
    t = value.copy() if isinstance(value, Text) else Text(str(value))
    t.truncate(max(0, width), overflow="ellipsis")
    t.align(align, max(0, width), character=" ")
    return t


def stack(rows):
    return Text("\n").join(rows)


def hit(label, action, style=""):
    text = Text(label, style)
    text.stylize(Style(meta={"command": action}))
    return text


class Display(Widget):
    """Render from semantic colors at the current size, including after resize."""

    @property
    def p(self):
        p = self.app.palette
        if self.has_class("demo-error"):
            return p.tinted(p.error)
        if self.has_class("demo-warning"):
            return p.tinted(p.focus)
        return p.tinted(p.team) if self.screen.has_class("team") else p

    def render(self):
        w, h = self.content_size
        if w < 1 or h < 1:
            return Text()
        return stack([fit(row, w) for row in self.draw(w, h)][:h])


class InstrumentPanel(Vertical):
    def __init__(self, title, *children, **kwargs):
        super().__init__(Static(title, classes="heading"), *children, **kwargs)


class Annunciator(Display):
    def __init__(self, message="", state="ready", **kwargs):
        super().__init__(**kwargs)
        self.set(message, state)

    def set(self, message, state="ready"):
        self.message = message
        self.state = state
        self.refresh()

    def draw(self, w, h):
        p = self.p
        icon, color = {
            "ready": ("●", p.good),
            "warning": ("▲", p.focus),
            "error": ("×", p.error),
            "loading": ("◌", p.signal),
            "disabled": ("○", p.dim),
        }[self.state]
        return [Text(f" {icon}  {self.message}", f"bold {color}")]


class Timeline(Display):
    def __init__(self, entries=(), **kwargs):
        super().__init__(**kwargs)
        self.entries = entries

    def set(self, entries):
        self.entries = entries
        self.refresh()

    def draw(self, w, h):
        return [
            Text.assemble(
                (f"{stamp} ", self.p.dim),
                ("◆ " if i == 0 else "│ ", self.p.signal),
                (label, self.p.ink),
            )
            for i, (stamp, label) in enumerate(self.entries[:h])
        ]


class EvidenceInspector(Static):
    def __init__(self, content="", **kwargs):
        super().__init__(content, markup=False, **kwargs)
