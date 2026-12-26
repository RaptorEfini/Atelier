from textual.containers import VerticalScroll
from textual.screen import Screen
from textual.widgets import Input, TextArea

from ..components import Branding, CommandRail, ContextRail
from ..styles import stylesheet


class Station(Screen):
    DEFAULT_CSS = stylesheet("station.tcss")
    branding = Branding()
    common = ()
    caption = ""
    code = ""
    commands = ()
    help_text = "Usa las flechas para elegir y Enter para confirmar."

    def compose(self):
        yield ContextRail(self.branding, self.code, self.caption)
        with VerticalScroll(id="deck", can_focus=False):
            yield from self.body()
        yield CommandRail(self.commands, self.common)

    def on_resize(self, event):
        self.set_class(event.size.width < 100 or event.size.height < 39, "tight")

    def on_screen_resume(self):
        self.refresh(repaint=True)
        for widget in self.query("Display"):
            widget.refresh()

    def on_command_rail_invoked(self, event):
        if any(key == event.action for _, _, key in self.commands):
            event.stop()
            self.control(event.action)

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
