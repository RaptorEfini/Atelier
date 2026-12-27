"""A passive, selectable sequence of measured stages."""

from dataclasses import dataclass

from rich.text import Text

from ..instrumentation import meter
from .base import fit
from .controls import Selector


@dataclass(frozen=True)
class Stage:
    label: str
    progress: int = 0
    state: str = "idle"
    detail: str = ""

    def __post_init__(self):
        if self.state not in ("idle", "active", "done", "warning", "error"):
            raise ValueError("unknown stage state")
        if not 0 <= self.progress <= 100:
            raise ValueError("progress must be in 0..100")


class PipelineView(Selector):
    """Select Stage objects. Emits Selector.Changed without advancing any stage."""

    DEFAULT_CSS = """
    PipelineView { height: 5; background: $surface; }
    """

    def __init__(self, options=(), index=0, *, compact=False, status="ready", **kwargs):
        self.compact = compact
        super().__init__(options, index, **kwargs)
        self.set_status(status)

    def set_status(self, status):
        if status not in ("ready", "loading", "error"):
            raise ValueError("invalid view status")
        self.status = status
        self.refresh()

    def choose(self, index, activated=False):
        if self.status == "ready":
            super().choose(index, activated)

    def draw(self, w, h):
        p = self.p
        if self.status != "ready":
            yield (
                Text("◌ Loading", p.signal)
                if self.status == "loading"
                else Text("× Error", p.error)
            )
            return
        if not self.options:
            yield self.empty()
            return
        colors = {
            "idle": p.dim,
            "active": p.signal,
            "done": p.good,
            "warning": p.warning,
            "error": p.error,
        }
        icons = {"idle": "○", "active": "◉", "done": "✓", "warning": "▲", "error": "×"}
        n = len(self.options)
        vertical = self.compact or w < 15 * n or h < 4
        rows = [Text() for _ in range(4)]
        start = max(0, min(self.index - h // 2, n - h)) if vertical else 0
        for i, stage in enumerate(
            self.options[start : start + h] if vertical else self.options, start
        ):
            color = colors[stage.state]
            cursor = (
                p.focus if self.has_focus or self.has_class("demo-focus") else p.signal
            )
            title = Text.assemble(
                ("▸" if i == self.index else " ", cursor),
                (icons[stage.state] + " ", color),
                (stage.label, "bold " + cursor if i == self.index else p.ink),
            )
            percent = Text(f"{stage.progress:3}%", color)
            detail = Text(stage.detail, p.dim)
            if vertical:
                if w >= 12:
                    tail = fit(detail, 12) if w >= 40 else Text()
                    width = min(w - 5 - tail.cell_len, 20)
                    title = (
                        fit(title, width)
                        + meter(
                            p.tinted(color),
                            stage.progress,
                            w - width - tail.cell_len - 5,
                        )
                        + percent
                        + Text(" ")
                        + tail
                    )
                line = fit(title, w)
                line.apply_meta({"command": i})
                yield line
            else:
                width = (i + 1) * w // n - i * w // n
                bar = meter(p.tinted(color), stage.progress, width - 2)
                parts = (
                    title,
                    bar,
                    percent + Text("  ") + detail,
                    Text("━" * (width - 2), cursor if i == self.index else p.line),
                )
                for row, part in zip(rows, parts):
                    cell = fit(part, width, "center")
                    cell.apply_meta({"command": i})
                    row.append_text(cell)
        if not vertical:
            yield from rows
