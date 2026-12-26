"""20 × 20 masks. Half blocks pack two vertical pixels into a terminal cell."""

import itertools
from math import atan2, cos, hypot

from rich.text import Text

Glyph = str | tuple[str, ...]


def sprite(name: Glyph):
    """Resolve a built-in name or a local 20×20 mask, without global registration."""
    if not isinstance(name, str):
        if len(name) != 20 or any(
            len(row) != 20 or set(row) - set("01234") for row in name
        ):
            raise ValueError("expected 20×20 pixels with values 0..4")
        return [list(map(int, row)) for row in name]
    pixels = [[0] * 20 for _ in range(20)]

    def rect(x, y, w, h, c=1):
        for row in pixels[y : y + h]:
            row[x : x + w] = [c] * w

    def stroke(points, c=1, width=1):
        for (x, y), (u, v) in itertools.pairwise(points):
            n = max(abs(u - x), abs(v - y), 1)
            for i in range(n + 1):
                rect(
                    round(x + (u - x) * i / n),
                    round(y + (v - y) * i / n),
                    width,
                    width,
                    c,
                )

    if name == "flask":
        rect(6, 1, 8, 2)
        for y in range(3, 18):
            x = max(1, 7 - max(0, y - 7))
            rect(x, y, 20 - 2 * x, 1, 1)
            rect(x + 2, y, 16 - 2 * x, 1, 2 if y >= 11 else 4)
        rect(2, 18, 16, 1)
        rect(5, 12, 4, 1, 3)
        rect(4, 13, 2, 2, 3)
        rect(12, 14, 2, 2, 4)
        rect(9, 16, 1, 1, 4)
        rect(15, 5, 2, 2, 3)
        rect(17, 2, 1, 1, 3)
        rect(4, 7, 1, 1, 3)
        rect(10, 9, 1, 1, 3)
    elif name == "chip":
        for j in range(4, 17, 3):
            for i in (0, 17):
                rect(i, j, 3, 1, 2)
                rect(j, i, 1, 3, 2)
        rect(2, 2, 16, 16)
        rect(4, 4, 12, 12, 4)
        stroke([(6, 9), (10, 5), (14, 9), (10, 14), (6, 9)], 2)
        rect(9, 8, 3, 3, 3)
    elif name in ("pulse", "scan"):
        rect(0, 2, 20, 15)
        rect(1, 4, 18, 11, 4)
        rect(7, 17, 6, 2, 2)
        if name == "pulse":
            stroke([(1, 10), (5, 10), (8, 5), (11, 14), (14, 8), (16, 10), (18, 10)], 3)
            rect(8, 5, 1, 2, 1)
        else:
            stroke([(5, 5), (5, 12), (8, 15)], 2)
            stroke([(13, 6), (13, 10), (10, 13)], 2)
            for x, y in ((4, 5), (12, 5), (8, 12)):
                rect(x, y, 3, 3, 3)
            rect(1, 9, 18, 1, 1)
    elif name == "mixer":
        for i, y in enumerate((6, 12, 4)):
            x = 2 + i * 6
            rect(x, 1, 4, 18, 4)
            rect(x + 1, 2, 2, 16, 2)
            rect(x - 1, y, 6, 4, 1)
            rect(x, y + 1, 4, 2, 3 if i == 1 else 4)
    elif name == "shield":
        for y in range(1, 19):
            x = 2 + max(0, y - 11) if y > 4 else 2 * (5 - y)
            rect(x, y, 20 - 2 * x, 1)
            if 3 <= y <= 16:
                x = max(4, x + 2)
                rect(x, y, 20 - 2 * x, 1, 4)
        stroke([(5, 9), (8, 12), (13, 6)], 3, 2)
    elif name == "star":
        path = [
            (9, 1),
            (12, 7),
            (19, 7),
            (14, 12),
            (16, 18),
            (9, 15),
            (3, 18),
            (5, 12),
            (0, 7),
            (7, 7),
            (9, 1),
        ]
        stroke(path)
        for y, row in enumerate(pixels):
            if 7 <= y <= 14:
                left = row.index(1)
                rect(left + 1, y, 18 - 2 * left, 1, 2)
        stroke(path, 3)
        stroke([(6, 9), (8, 9), (9, 7)], 1)
    elif name in ("gear", "dial"):
        for y in range(20):
            for x in range(20):
                r = hypot(x - 9.5, y - 9.5)
                a = atan2(y - 9.5, x - 9.5)
                if name == "gear":
                    if 3 < r < (10 if cos(8 * a) > 0.1 else 7.8):
                        pixels[y][x] = 3 if r < 4.6 else 1
                elif y < 14 and 7 < r < 9.7:
                    pixels[y][x] = 3 if x > 14 else 1
        if name == "dial":
            stroke([(9, 10), (14, 4)], 3)
            rect(8, 9, 4, 3)
            rect(5, 16, 10, 2, 2)
    return pixels


def art(name, p, scale=1, muted=False):
    colors = [None, p.glow, p.signal, p.focus, p.line]
    if muted:
        colors = [None, p.dim, p.line, p.dim, p.panel]
    raster = sprite(name)
    if scale == 2:
        raster = [
            [v for v in row for _ in range(2)] for row in raster for _ in range(2)
        ]
    rows = []
    for top, bottom in zip(raster[::2], raster[1::2]):
        line = Text()
        for a, b in zip(top, bottom):
            if a == b:
                line.append("█" if a else " ", colors[a])
            elif not a:
                line.append("▄", colors[b])
            else:
                line.append("▀", colors[a] + (" on " + colors[b] if b else ""))
        rows.append(line)
    return rows
