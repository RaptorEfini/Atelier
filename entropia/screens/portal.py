from rich.text import Text
from textual.widgets import Static

from ..registry import CATEGORIES
from ..ui.components.base import Display, fit
from ..ui.components.navigation import AppCarousel
from ..ui.patterns.station import Station
from .catalog import Catalog


class Position(Display):
    def draw(self, w, h):
        p = self.p
        idx = self.screen.query_one(AppCarousel).index
        row = Text(f"0{idx + 1}   ", p.focus)
        for i in range(len(CATEGORIES)):
            row.append("━━━ " if i == idx else "─── ", p.signal if i == idx else p.line)
        row.append("  05", p.dim)
        yield fit(row, w, "center")


class Portal(Station):
    caption = "PORTAL"
    code = "01"
    commands = (
        ("←", "Anterior", "left"),
        ("→", "Siguiente", "right"),
        ("Enter", "Catálogo", "enter"),
        ("F2", "Atelier", "f2"),
    )
    help_text = "Elige una categoría con ← → y abre su catálogo con Enter. F2 abre el laboratorio de componentes."

    def body(self):
        yield AppCarousel(CATEGORIES)
        yield Static(CATEGORIES[0].description, id="description")
        yield Position()

    def on_selector_changed(self, event):
        category = event.selector.choice
        self.query_one("#description", Static).update(category.description)
        self.query_one(Position).refresh()
        if event.activated:
            self.app.push_screen(Catalog(category))

    def control(self, key):
        carousel = self.query_one(AppCarousel)
        if key in ("left", "right", "enter"):
            carousel.choose(
                carousel.index + {"left": -1, "right": 1, "enter": 0}[key],
                key == "enter",
            )
        elif key == "f2":
            self.app.action_atelier()
