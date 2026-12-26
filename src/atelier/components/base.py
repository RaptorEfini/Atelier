from rich.style import Style
from rich.text import Text
from textual.containers import Vertical
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Static

from ..foundations import PALETTES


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

    DEFAULT_CSS = """
Display { height: 1; width: 1fr; }
"""

    @property
    def p(self):
        name = self.app.theme if self.is_mounted else "vacuum"
        palette = PALETTES.get(name, PALETTES["vacuum"])
        return palette.tinted(self.signal_override) if self.signal_override else palette

    signal_override: reactive[str | None] = reactive(None)

    def on_mount(self):
        self.app.theme_changed_signal.subscribe(self, self._refresh_palette)

    def _refresh_palette(self, theme):
        self.refresh()

    def empty(self):
        return Text("—", self.p.dim)

    def render(self):
        w, h = self.content_size
        if w < 1 or h < 1:
            return Text()
        return stack([fit(row, w) for row in self.draw(w, h)][:h])


class InstrumentPanel(Vertical):
    DEFAULT_CSS = """
InstrumentPanel {
    width: 1fr; height: auto; background: $surface;
    padding: 1 2; margin: 0 1 1 0;
}
InstrumentPanel > .heading {
    color: $primary; text-style: bold; background: $panel;
    padding: 0 1; height: 1; margin-bottom: 1;
}
"""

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
            "warning": ("▲", p.warning),
            "error": ("×", p.error),
            "loading": ("◌", p.signal),
            "disabled": ("○", p.dim),
        }[self.state]
        return [Text(f" {icon}  {self.message}", f"bold {color}")]


class Timeline(Display):
    DEFAULT_CSS = """
Timeline { height: 3; }
"""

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
