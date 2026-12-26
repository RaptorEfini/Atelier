from rich.text import Text
from textual.containers import Horizontal, Vertical
from textual.widgets import Static

from ..fixtures.operations import MODES, SYSTEM
from ..ui.components.base import (
    Annunciator,
    EvidenceInspector,
    InstrumentPanel,
    Timeline,
)
from ..ui.components.controls import BankSelector, DiagnosticList
from ..ui.components.graphics import SegmentedMeter
from ..ui.patterns.station import InstrumentScreen


class Instrument(InstrumentScreen):
    commands = (
        ("M", "Modo", "m"),
        ("Enter", "Simular", "enter"),
        ("↑↓", "Componente", "component"),
    )
    help_text = "M cambia de modo. Enter en un componente reproduce la acción. Repair modifica solo el indicador local. Recovery restaura la captura original R-04 en memoria."

    def body(self):
        yield InstrumentPanel("01   SERVICE MODE", BankSelector(MODES))
        with Horizontal(classes="row"):
            with Vertical(classes="column"):
                yield InstrumentPanel("02   SYSTEM BUS", DiagnosticList([]))
                yield InstrumentPanel("03   LOG   /   SIM", Timeline())
            with Vertical(classes="column"):
                yield InstrumentPanel(
                    "04   INSPECTOR", Annunciator(), EvidenceInspector()
                )
                yield InstrumentPanel(
                    "05   ACTION",
                    Static(id="action", classes="accent"),
                    SegmentedMeter(0),
                    Static(id="report"),
                )

    def setup(self):
        self.fixed = self.memory.setdefault("fixed", set())
        self.records = self.memory.setdefault(
            "log", [("02", "Dependencias · alerta"), ("01", "R-04 disponible")]
        )
        self.query_one(BankSelector).index = self.memory.get("mode", 0)
        self.query_one(DiagnosticList).index = self.memory.get("item", 0)
        self.query_one(DiagnosticList).focus()
        self.timer = None
        self.sync()
        self.app.theme_changed_signal.subscribe(self, self.sync)

    def on_selector_changed(self, event):
        self.sync()
        if event.activated:
            if isinstance(event.selector, BankSelector):
                self.query_one(DiagnosticList).focus()
            else:
                self.run_action()

    def sync(self, *_):
        p = self.app.palette
        mode = self.memory["mode"] = self.query_one(BankSelector).index
        listing = self.query_one(DiagnosticList)
        i = self.memory["item"] = listing.index
        colors = {"ok": p.good, "warn": p.focus, "error": p.error}
        rows = []
        for j, (name, state, *_) in enumerate(SYSTEM):
            status = "ok" if j in self.fixed else state
            rows.append(
                Text.assemble(
                    (f"{name:<20}", p.ink), ("● " + status.upper(), colors[status])
                )
            )
        listing.replace(rows, i)
        name, state, detail, repair, result = SYSTEM[i]
        self.query_one(Annunciator).set(
            name,
            "ready"
            if i in self.fixed
            else {"warn": "warning", "ok": "ready", "error": "error"}[state],
        )
        self.query_one(EvidenceInspector).update(result if i in self.fixed else detail)
        self.query_one("#action", Static).update(
            ("Inspeccionar " + name, repair, "Restaurar imagen R-04")[mode]
        )
        self.query_one(Timeline).set(self.records)

    def run_action(self):
        if self.timer:
            return
        mode, i = self.memory["mode"], self.memory["item"]
        label = MODES[mode] + " · " + (SYSTEM[i][0] if mode != 2 else "R-04")
        report = self.query_one("#report", Static)
        progress = self.query_one(SegmentedMeter)
        progress.set(0)
        report.update("◌ " + label)

        def step():
            progress.set(progress.value + 25)
            if progress.value == 100:
                self.timer.stop()
                self.timer = None
                if mode == 1:
                    self.fixed.add(i)
                elif mode == 2:
                    self.fixed.clear()
                self.records.insert(0, (f"{len(self.records) + 1:02}", label))
                report.update("✓ " + label)
                self.sync()

        self.timer = self.set_interval(0.12, step)

    def control(self, key):
        if key == "enter":
            self.run_action()
        else:
            sel = self.query_one(BankSelector if key == "m" else DiagnosticList)
            sel.choose(sel.index + 1)
