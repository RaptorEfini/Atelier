from math import cos, pi, sin

from rich.text import Text

from ..instrumentation import Raster, meter, spark
from .base import Display, fit


class Plot(Display):
    def __init__(self, value, **kwargs):
        super().__init__(**kwargs)
        self.value = value

    def set(self, value):
        self.value = value
        self.refresh()


class Sparkline(Plot):
    def draw(self, w, h):
        return [spark(self.p, self.value, w)]


class SegmentedMeter(Plot):
    def draw(self, w, h):
        return [
            meter(self.p, self.value, max(1, w - 6))
            + Text(f" {self.value:3}%", self.p.ink)
        ]


DIGITS = (
    "╭─╮│ │╰─╯",
    " ╷  │  ╵ ",
    "╶─╮╭─╯╰─╴",
    "╶─╮ ─┤╶─╯",
    "╷ ╷╰─┤  ╵",
    "╭─╴╰─╮╶─╯",
    "╭─╴├─╮╰─╯",
    "╶─╮  │  ╵",
    "╭─╮├─┤╰─╯",
    "╭─╮╰─┤╶─╯",
)


SEGMENTS = {str(i): glyph for i, glyph in enumerate(DIGITS)}
SEGMENTS.update({"-": "   ───   ", ".": "       ▪ "})


class DigitalReadout(Plot):
    DEFAULT_CSS = """
DigitalReadout { height: 3; }
"""

    def __init__(self, value, unit="", **kwargs):
        super().__init__(value, **kwargs)
        self.unit = unit

    def draw(self, w, h):
        digits = str(self.value)
        if (
            not all(d in SEGMENTS for d in digits)
            or h < 3
            or w < len(digits) * 4 + len(self.unit)
        ):
            yield Text(f"{digits} {self.unit}", self.p.signal)
            return
        for y in range(3):
            row = " ".join(SEGMENTS[d][3 * y : 3 * y + 3] for d in digits)
            readout = Text.assemble(
                (row, "bold " + self.p.glow),
                (" " + (self.unit if y == 2 else " " * len(self.unit)), self.p.dim),
            )
            yield fit(readout, w, "center")


class SignalTrace(Plot):
    DEFAULT_CSS = """
SignalTrace { height: 6; }
"""

    def draw(self, w, h):
        if not self.value:
            yield self.empty()
            return
        grid = Raster(w, h)
        for y in range(2, grid.height, 6):
            for x in range(0, grid.width, 4):
                grid.point(x, y, self.p.line)
        high = max(self.value) * 1.15 or 1
        points = [
            (
                i * (grid.width - 2) / max(1, len(self.value) - 1),
                grid.height - 2 - v * (grid.height - 3) / high,
            )
            for i, v in enumerate(self.value)
        ]
        grid.path(points, self.p.signal)
        for x, y in points:
            for a in (-1, 0, 1):
                grid.point(x + a, y, self.p.glow)
        yield from grid.render()


class RadialGauge(Plot):
    DEFAULT_CSS = """
RadialGauge { height: 10; }
"""

    def draw(self, w, h):
        grid = Raster(w, h)
        r = min(w - 2, h * 4 - 3)

        def polar(i, k):
            return (
                w - 1 - cos(i * pi / 100) * r * k,
                h * 4 - 2 - sin(i * pi / 100) * r * k,
            )

        for i in range(0, 101, 2):
            color = self.p.signal if i <= self.value else self.p.line
            grid.line(polar(i, 0.75 if i % 10 == 0 else 0.85), polar(i, 1), color)
            if i >= 80:
                grid.point(*polar(i, 0.68), self.p.focus)
        for offset in (-1, 0, 1):
            grid.line(
                (w + offset - 1, h * 4 - 2), polar(self.value, 0.84), self.p.focus
            )
        yield from grid.render()


class RadarChart(Plot):
    DEFAULT_CSS = """
RadarChart { height: 10; }
"""

    def draw(self, w, h):
        if not self.value or not any(self.value):
            yield self.empty()
            return
        grid = Raster(w, h)
        r = min(w - 2, h * 2 - 1)

        def shape(values):
            n = len(values)
            return [
                (
                    w - 1 + sin(2 * pi * i / n) * r * v / 100,
                    h * 2 - 1 - cos(2 * pi * i / n) * r * v / 100,
                )
                for i, v in enumerate(values)
            ]

        for v in (25, 50, 75, 100):
            outline = shape([v] * len(self.value[0]))
            grid.path(outline + outline[:1], self.p.line)
        for point in outline:
            grid.line((w - 1, h * 2 - 1), point, self.p.line)
        for values, color in zip(
            reversed(self.value), [self.p.focus, self.p.signal][-len(self.value) :]
        ):
            points = shape(values)
            grid.path(points + points[:1], color)
            for x, y in points:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        grid.point(x + dx, y + dy, color)
        yield from grid.render()
