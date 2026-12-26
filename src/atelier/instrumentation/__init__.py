import itertools

from rich.text import Text

__all__ = ["Raster", "meter", "spark"]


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
    if limit <= 0:
        raise ValueError("meter limit must be positive")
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
