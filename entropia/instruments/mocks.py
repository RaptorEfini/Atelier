from textual.containers import Horizontal, Vertical
from textual.widgets import Static

from ..fixtures.laboratory import ENVIRONMENTS, PROJECTS, SCENES, SOURCES
from ..ui.components.base import Annunciator, EvidenceInspector, InstrumentPanel
from ..ui.components.controls import BankSelector, ModuleSlot, PatchBay
from ..ui.patterns.station import InstrumentScreen


class Instrument(InstrumentScreen):
    commands = (
        ("←→", "Nivel", "adjust"),
        ("Enter", "On/off", "toggle"),
        ("S", "Guardar en User", "s"),
    )
    help_text = "Elige un banco para cargarlo. En el rack, ← → ajusta la mezcla en pasos de 10. Enter apaga o enciende la fuente. S guarda la mezcla en User."

    def body(self):
        with Horizontal(classes="row"):
            yield InstrumentPanel(
                "01 PROJECT", BankSelector(PROJECTS, id="project"), id="projects"
            )
            yield InstrumentPanel(
                "02 ENV", BankSelector(ENVIRONMENTS, id="env"), id="environment"
            )
            yield InstrumentPanel(
                "03   SCENE BANK", BankSelector(list(SCENES), id="bank"), id="scenes"
            )
        with Horizontal(classes="row"):
            with Vertical(classes="column"):
                yield InstrumentPanel(
                    "A    SOURCE RACK   /   %",
                    *[
                        ModuleSlot(label, 0, id=f"src{i}")
                        for i, label in enumerate(SOURCES)
                    ],
                )
                yield InstrumentPanel("B    PATCH BAY", PatchBay([]))
            with Vertical(classes="column"):
                yield InstrumentPanel("C    ACTIVE CONFIG", EvidenceInspector())
                yield InstrumentPanel(
                    "D    MIX STATUS",
                    Annunciator(),
                    Static("", id="conflict", classes="muted"),
                )

    def setup(self):
        self.scenes = self.memory.setdefault("banks", dict(SCENES))
        for sel in self.query(BankSelector):
            sel.index = self.memory.get(sel.id, 0)
        self.load(self.memory.get("levels", self.scenes["Clean"]))
        self.sync()

    def load(self, levels):
        for module, level in zip(self.query(ModuleSlot), levels):
            module.level = level
            module.refresh()

    def on_selector_changed(self, event):
        if event.selector.id == "bank":
            self.load(self.scenes[event.selector.choice])
        self.sync()

    def sync(self):
        for sel in self.query(BankSelector):
            self.memory[sel.id] = sel.index
        project, env, bank = (x.choice for x in self.query(BankSelector))
        levels = tuple(x.level for x in self.query(ModuleSlot))
        self.memory["levels"] = levels
        patch = self.query_one(PatchBay)
        patch.levels = levels
        patch.refresh()
        config = [
            f"{project} / {env}",
            f"{bank}" + ("  • editado" if self.scenes[bank] != levels else ""),
            "",
        ]
        config += [
            f"{i:02}  {label:<12} {level:3}%"
            for i, (label, level) in enumerate(zip(SOURCES, levels), 1)
            if level
        ]
        self.query_one(EvidenceInspector).update("\n".join(config))
        conflict = levels[0] and levels[1]
        message, state = (
            ("Rutas duplicadas", "warning")
            if conflict
            else ("Sin fuentes", "disabled")
            if not any(levels)
            else ("Mezcla disponible", "ready")
        )
        self.query_one(Annunciator).set(message, state)
        self.query_one("#conflict", Static).update(
            "01 + 02  /v1/items"
            if conflict
            else f"{sum(bool(v) for v in levels)} canales activos"
        )

    def control(self, key):
        if key == "s":
            self.scenes["User"] = self.memory["levels"]
            self.query_one("#bank", BankSelector).choose(3)
            self.notify("Escenario guardado · User")
        elif key in ("toggle", "adjust"):
            slot = (
                self.focused
                if isinstance(self.focused, ModuleSlot)
                else self.query_one(ModuleSlot)
            )
            slot.focus()
            slot.set(
                (0 if slot.level else 100)
                if key == "toggle"
                else (slot.level + 10) % 110
            )
