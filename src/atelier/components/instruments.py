"""Small, domain-independent instruments for drill-down views."""

from dataclasses import dataclass

from rich.text import Text
from textual.widgets import Static

from .base import fit
from .controls import Selector


@dataclass(frozen=True)
class Branch:
    key: str
    label: str
    children: tuple["Branch", ...] = ()


class TreeNavigator(Selector):
    """A compact selector over the visible branches of a forest."""

    DEFAULT_CSS = "TreeNavigator { height: 8; }"

    def __init__(self, roots, **kwargs):
        self.collapsed = set()
        super().__init__(roots, **kwargs)

    def replace(self, options, index=0):
        roots = tuple(options)
        keys = set()

        def check(branch):
            if branch.key in keys:
                raise ValueError("branch keys must be unique")
            keys.add(branch.key)
            for child in branch.children:
                check(child)

        for root in roots:
            check(root)
        visible, levels = [], []

        def walk(nodes, level):
            for branch in nodes:
                levels.append(level)
                visible.append(branch)
                if branch.key not in self.collapsed:
                    walk(branch.children, level + 1)

        walk(roots, 0)
        super().replace(visible, index)
        self.roots, self.levels = roots, levels
        self.collapsed.intersection_update(keys)

    def on_key(self, event):
        if event.key not in ("left", "right") or not self.options:
            return
        event.stop()
        event.prevent_default()
        node = self.choice
        if event.key == "left":
            if not node.children or node.key in self.collapsed:
                for i in reversed(range(self.index)):
                    if self.levels[i] < self.levels[self.index]:
                        self.choose(i)
                        break
                return
            self.collapsed.add(node.key)
        elif node.key in self.collapsed:
            self.collapsed.remove(node.key)
        elif node.children:
            self.choose(self.index + 1)
            return
        else:
            return
        self.replace(self.roots, self.index)

    def draw(self, w, h):
        if not self.options:
            yield self.empty()
        start = max(0, min(self.index - h // 2, len(self.options) - h))
        for i, node in enumerate(self.options[start : start + h], start):
            p = self.p
            selected = i == self.index
            color = (
                p.focus if self.has_focus or self.has_class("demo-focus") else p.signal
            )
            marker = (
                "▸" if node.key in self.collapsed else "▾" if node.children else "─"
            )
            indent = "│ " * min(self.levels[i], max(0, (w - 9) // 2))
            row = fit(indent + marker + " " + node.label, w)
            row.stylize(f"bold {color} on {p.panel}" if selected else p.ink)
            row.apply_meta({"command": i})
            yield row


@dataclass(frozen=True)
class MatrixRow:
    label: str
    values: tuple[bool | None, ...]


class StatusMatrix(Selector):
    """Aligned yes/no/unknown flags with a fixed heading and a moving cursor."""

    DEFAULT_CSS = "StatusMatrix { height: 7; }"

    def __init__(self, columns, rows, index=0, **kwargs):
        self.columns = tuple(columns)
        if not self.columns or not all(self.columns):
            raise ValueError("expected named columns")
        super().__init__(rows, index, **kwargs)

    def replace(self, options, index=0):
        rows = tuple(options)
        if any(len(row.values) != len(self.columns) for row in rows):
            raise ValueError("values must match columns")
        super().replace(rows, index)

    def draw(self, w, h):
        if not self.options:
            yield self.empty()
            return
        p = self.p
        n = len(self.columns)
        cell = min(max(len(c) for c in self.columns) + 2, max(1, (w - 9) // n))
        left = max(0, w - cell * n)
        if h > 1:
            heading = Text(" " * left, p.dim)
            for name in self.columns:
                heading.append_text(
                    fit(name if len(name) <= cell else name[0], cell, "center")
                )
            yield heading
            h -= 1
        start = max(0, min(self.index - h // 2, len(self.options) - h))
        for i, entry in enumerate(self.options[start : start + h], start):
            active = self.index == i
            row = fit(("▸ " if active else "  ") + entry.label, left)
            row.stylize(
                (
                    p.focus
                    if self.has_focus or self.has_class("demo-focus")
                    else p.signal
                )
                if active
                else p.ink
            )
            for value in entry.values:
                mark, color = {
                    True: ("●", p.good),
                    False: ("○", p.dim),
                    None: ("?", p.warning),
                }[value]
                row.append(mark.center(cell), color)
            if active:
                row.stylize("bold on " + p.panel)
            row.apply_meta({"command": i})
            yield row


class MessageBlock(Static):
    """A literal, wrapping message. The host owns order, scrolling and history."""

    DEFAULT_CSS = """
    MessageBlock {
        height: auto; padding: 0 1; border-left: thick $primary;
        background: $surface; margin-bottom: 1;
    }
    MessageBlock.outgoing { border-left: thick $accent; background: $panel; }
    """

    def __init__(self, author: str, body: str, *, stamp="", outgoing=False, **kwargs):
        content = Text(author, style="bold")
        if stamp:
            content.append("  /  " + stamp, "dim")
        content.append("\n" + body, "not bold")
        super().__init__(content, markup=False, **kwargs)
        self.set_class(outgoing, "outgoing")
