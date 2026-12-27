"""Semantic phosphors shared by TCSS and the Rich displays."""

from dataclasses import dataclass, replace

from textual.theme import Theme


@dataclass(frozen=True)
class Palette:
    base: str
    surface: str
    panel: str
    line: str
    dim: str
    ink: str
    signal: str
    glow: str
    focus: str
    error: str
    good: str
    warning: str

    def tinted(self, color):
        return replace(self, signal=color, glow=color)

    def theme(self, name):
        return Theme(
            name,
            primary=self.signal,
            secondary=self.dim,
            foreground=self.ink,
            background=self.base,
            surface=self.surface,
            panel=self.panel,
            accent=self.focus,
            warning=self.warning,
            error=self.error,
            success=self.good,
            variables={
                "line": self.line,
                "muted": self.dim,
                "glow": self.glow,
            },
        )


PALETTES = {
    "vacuum": Palette(
        "#040f11",
        "#091b1e",
        "#102b2d",
        "#20474a",
        "#79a4a4",
        "#dcf7eb",
        "#46f5ce",
        "#a2ffe4",
        "#ffb552",
        "#ff716b",
        "#a9ec85",
        "#ffb552",
    ),
    "amber": Palette(
        "#140c06",
        "#231407",
        "#38200d",
        "#5e391e",
        "#c58d56",
        "#ffe2b2",
        "#ff912e",
        "#ffc05b",
        "#ffe784",
        "#ff6951",
        "#ffc968",
        "#ffe784",
    ),
    "crystal": Palette(
        "#101d13",
        "#182a1b",
        "#223c25",
        "#38583a",
        "#89ad74",
        "#dcf4ac",
        "#a6de73",
        "#c0f18c",
        "#edffb7",
        "#e1ef72",
        "#91cb61",
        "#edffb7",
    ),
    "neon": Palette(
        "#090d19",
        "#10192c",
        "#151d34",
        "#46577d",
        "#95a4c8",
        "#e1e9ff",
        "#59f7e3",
        "#a0fff2",
        "#ff79ba",
        "#ff717d",
        "#93edaf",
        "#ffca77",
    ),
    "violet": Palette(
        "#0b0812",
        "#15111f",
        "#291e3d",
        "#4a375f",
        "#ad9fbe",
        "#fff6eb",
        "#bb80ff",
        "#e0bcff",
        "#e5aaff",
        "#ff647f",
        "#59ebad",
        "#ffc061",
    ),
}
