from textual.containers import VerticalScroll
from textual.screen import Screen
from textual.widgets import Input, TextArea

from ..components.navigation import CommandRail, ContextRail


class Station(Screen):
    caption = ""
    code = ""
    commands = ()
    help_text = "Usa las flechas para elegir y Enter para confirmar."

    def compose(self):
        yield ContextRail()
        with VerticalScroll(id="deck", can_focus=False):
            yield from self.body()
        yield CommandRail()

    def on_resize(self, event):
        self.set_class(event.size.width < 100 or event.size.height < 39, "tight")

    def on_screen_resume(self):
        self.refresh(repaint=True)
        for widget in self.query("Display"):
            widget.refresh()

    def command(self, key):
        if key == "escape":
            self.app.action_back()
        elif key == "f1":
            self.app.action_help()
        elif key == "ctrl+p":
            self.app.action_search()
        elif key == "ctrl+t":
            self.app.action_theme()
        elif key == "ctrl+q":
            self.app.exit()
        else:
            self.control(key)

    def on_key(self, event):
        if event.key in ("pageup", "pagedown"):
            deck = self.query_one("#deck")
            (deck.scroll_page_down if event.key == "pagedown" else deck.scroll_page_up)(
                animate=False
            )
        elif not isinstance(self.focused, (Input, TextArea)):
            for _, _, key in self.commands:
                if event.key == key:
                    self.control(key)
                    event.stop()
                    return

    def control(self, key):
        pass


class InstrumentScreen(Station):
    def __init__(self, spec):
        super().__init__()
        self.spec = spec
        self.caption = spec.title.upper() + "   /   " + spec.kind
        self.code = spec.code
        self.memory = None

    def on_mount(self):
        self.memory = self.app.memory.setdefault(self.spec.key, {})
        self.setup()

    def setup(self):
        pass
