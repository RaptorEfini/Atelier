import itertools
from math import cos, pi, sin

from rich.text import Text

from .base import Display, fit


class Raster:
    """Two by four dots per cell. Last stroke sets the cell's phosphor."""

    dots = ((1, 8), (2, 16), (4, 32), (64, 128))

    def __init__(self, w, h):
        self.cells = [[[0, None] for _ in range(w)] for _ in range(h)]
        self.width, self.height = w * 2, h * 4

    def point(self, x, y, color):
        x, y = round(x), round(y)
        if 0 <= x < self.width and 0 <= y < self.height:
            cell = self.cells[y // 4][x // 2]
            cell[0] |= self.dots[y % 4][x % 2]
            cell[1] = color

    def line(self, a, b, color):
        x, y = a
        u, v = b
        n = int(max(abs(x - u), abs(y - v))) + 1
        for i in range(n + 1):
            self.point(x + (u - x) * i / n, y + (v - y) * i / n, color)

    def path(self, points, color):
        for a, b in itertools.pairwise(points):
            self.line(a, b, color)

    def render(self):
        for row in self.cells:
            text = Text()
            for dots, color in row:
                text.append(chr(0x2800 + dots) if dots else " ", color)
            yield text


def meter(p, value, n, limit=100):
    count = round(max(0, min(1, value / limit)) * n)
    return Text.assemble(("▮" * count, p.signal), ("▮" * (n - count), p.line))


def spark(p, values, width):
    if not values:
        return Text()
    low = min(values)
    span = max(1, max(values) - low)
    return Text(
        "".join("▁▂▃▄▅▆▇█"[round(7 * (v - low) / span)] for v in values[-width:]),
        p.signal,
    )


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


class DigitalReadout(Plot):
    def __init__(self, value, unit="", **kwargs):
        super().__init__(value, **kwargs)
        self.unit = unit

    def draw(self, w, h):
        digits = str(self.value)
        if h < 3 or w < len(digits) * 4 + len(self.unit):
            yield Text(f"{digits} {self.unit}", self.p.signal)
            return
        for y in range(3):
            row = " ".join(DIGITS[int(d)][3 * y : 3 * y + 3] for d in digits)
            readout = Text.assemble(
                (row, "bold " + self.p.glow),
                (" " + (self.unit if y == 2 else " " * len(self.unit)), self.p.dim),
            )
            yield fit(readout, w, "center")


class SignalTrace(Plot):
    def draw(self, w, h):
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
    def draw(self, w, h):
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
