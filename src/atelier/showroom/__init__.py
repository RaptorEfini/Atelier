from textual.app import App
from textual.binding import Binding

from ..foundations import PALETTES, register_themes
from .screen import COMPONENTS, Showroom


class ShowroomApp(App):
    TITLE = "Atelier"
    ENABLE_COMMAND_PALETTE = False
    BINDINGS = (Binding("ctrl+t", "cycle_theme", show=False, priority=True),)

    def __init__(self):
        super().__init__()
        register_themes(self)
        self.theme = "vacuum"

    def get_default_screen(self):
        return Showroom()

    def action_cycle_theme(self):
        names = list(PALETTES)
        self.theme = names[(names.index(self.theme) + 1) % len(names)]

    def on_command_rail_invoked(self, event):
        if event.action == "ctrl+t":
            self.action_cycle_theme()
        elif event.action == "ctrl+q":
            self.exit()


__all__ = ["COMPONENTS", "Showroom", "ShowroomApp"]
