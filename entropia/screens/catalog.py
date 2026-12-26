from textual.containers import Horizontal, Vertical
from textual.widgets import Input, Static

from ..registry import INSTRUMENTS
from ..ui.components.controls import BankSelector, DiagnosticList
from ..ui.components.navigation import AppCartridge
from ..ui.patterns.station import Station


class Catalog(Station):
    code = "02"
    commands = (
        ("Enter", "Abrir", "enter"),
        ("F", "Favorito", "f"),
        ("/", "Buscar", "slash"),
        ("R", "Recientes", "r"),
    )
    help_text = "Filtra con / y pulsa ↓ para pasar a la lista. F alterna la estrella. R muestra el historial global de esta sesión."

    def __init__(self, category=None):
        super().__init__()
        self.category = category
        self.caption = "CATÁLOGO   /   " + (
            category.name.upper() if category else "BÚSQUEDA GLOBAL"
        )
        self.items = []

    def body(self):
        with Horizontal(classes="catalog"):
            with Vertical(classes="library"):
                yield Input(
                    placeholder="Buscar instrumento…", compact=True, id="search"
                )
                yield BankSelector(["Todos", "★", "Recientes"], id="filters")
                yield Static("INSTRUMENTOS", classes="heading", id="count")
                yield DiagnosticList([], id="tools")
            yield AppCartridge()

    def on_mount(self):
        self.reload()
        self.query_one("#tools" if self.category else "#search").focus()

    def on_screen_resume(self):
        if self.query("#tools"):
            self.reload()

    def reload(self):
        query = self.query_one(Input).value.casefold().strip()
        mode = self.query_one(BankSelector).index
        tools = self.query_one(DiagnosticList)
        favorite = self.app.favorites
        old = self.items[tools.index] if self.items else None
        items = INSTRUMENTS
        if mode == 2:
            items = self.app.recent
        elif self.category and self.category.name != "Favorites":
            items = [i for i in items if i.category == self.category.name]
        if mode == 1 or (
            mode == 0 and self.category and self.category.name == "Favorites"
        ):
            items = [i for i in items if i.key in favorite]
        self.items = [
            i
            for i in items
            if query in f"{i.title} {i.key} {i.category} {i.kind}".casefold()
        ]
        tools.replace(
            [("★ " if i.key in favorite else "· ") + i.title for i in self.items],
            self.items.index(old) if old in self.items else 0,
        )
        self.query_one("#count", Static).update(
            f"INSTRUMENTOS   /   {len(self.items):02}"
            if self.items
            else "Sin resultados"
        )
        self.show_item()

    def show_item(self):
        cartridge = self.query_one(AppCartridge)
        cartridge.item = (
            self.items[self.query_one(DiagnosticList).index] if self.items else None
        )
        cartridge.refresh()

    def on_input_changed(self):
        self.reload()

    def on_input_submitted(self):
        self.control("enter")

    def on_key(self, event):
        if isinstance(self.focused, Input) and event.key == "down":
            self.query_one(DiagnosticList).focus()

    def on_selector_changed(self, event):
        if isinstance(event.selector, BankSelector):
            self.reload()
            if event.activated:
                self.query_one(DiagnosticList).focus()
        else:
            self.show_item()
            if event.activated:
                self.control("enter")

    def control(self, key):
        if key == "slash":
            self.query_one(Input).focus()
        if key == "r":
            filters = self.query_one(BankSelector)
            filters.choose(0 if filters.index == 2 else 2, True)
        if self.items:
            item = self.items[self.query_one(DiagnosticList).index]
            if key == "f":
                self.app.favorites.symmetric_difference_update({item.key})
                self.reload()
            elif key == "enter":
                self.app.launch(item)
