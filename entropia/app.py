from typing import ClassVar

from textual.app import App
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Static

from .registry import BY_KEY
from .screens.catalog import Catalog
from .screens.portal import Portal
from .ui.foundations.themes import PALETTES


class Help(ModalScreen):
    def __init__(self, station):
        super().__init__()
        self.station = station

    def compose(self):
        with Vertical():
            yield Static("F1  /  " + self.station.caption, classes="heading")
            yield Static(self.station.help_text)
            yield Static(
                "\n"
                + "   ".join(k + " " + label for k, label, _ in self.station.commands)
            )
            yield Static(
                "\nTab / Mayús+Tab   Mover foco\nRe Pág / Av Pág   Desplazar panel\nCtrl+P   Buscar     Ctrl+T   Tema\nF2       Atelier    Ctrl+Q   Salir\nEsc      Volver\n\nSIM   Datos locales · sesión en memoria"
            )

    def on_click(self):
        self.dismiss()


class Entropia(App):
    TITLE = "Entropía"
    CSS_PATH = "ui/styles/station.tcss"
    ENABLE_COMMAND_PALETTE = False
    BINDINGS: ClassVar = [
        Binding(key, action, show=False, priority=True)
        for key, action in (
            ("ctrl+t", "theme"),
            ("ctrl+p", "search"),
            ("f1", "help"),
            ("f2", "atelier"),
            ("escape", "back"),
        )
    ]

    def __init__(self, start=None, theme="vacuum"):
        super().__init__()
        self.start = start
        self.memory = {}
        self.favorites = {"pr", "mocks"}
        self.recent = []
        for name, palette in PALETTES.items():
            self.register_theme(palette.theme(name))
        self.theme = theme

    @property
    def palette(self):
        return PALETTES[self.theme]

    def get_default_screen(self):
        return Portal()

    def on_mount(self):
        if self.start == "atelier":
            self.action_atelier()
        elif self.start:
            self.launch(BY_KEY[self.start])

    def launch(self, item):
        self.recent = [item] + [i for i in self.recent if i != item]
        self.push_screen(item.open())

    def action_theme(self):
        names = list(PALETTES)
        self.theme = names[(names.index(self.theme) + 1) % len(names)]
        for widget in self.screen.query("Display"):
            widget.refresh()

    def action_search(self):
        if not isinstance(self.screen, Help):
            if isinstance(self.screen, Catalog) and not self.screen.category:
                self.screen.control("slash")
            else:
                self.push_screen(Catalog())

    def action_atelier(self):
        from .screens.atelier import Atelier

        if not isinstance(self.screen, (Atelier, Help)):
            self.push_screen(Atelier())

    def action_help(self):
        if isinstance(self.screen, Help):
            self.pop_screen()
        else:
            self.push_screen(Help(self.screen))

    def action_back(self):
        if len(self.screen_stack) > 1:
            self.pop_screen()
