from rich.text import Text
from textual.containers import Horizontal, Vertical
from textual.widgets import Static

from ..fixtures.operations import INCIDENTS, SERVICES, WINDOWS
from ..ui.components.base import Annunciator, InstrumentPanel, Timeline
from ..ui.components.controls import BankSelector, DiagnosticList
from ..ui.components.graphics import SignalTrace, spark
from ..ui.patterns.station import InstrumentScreen


class Instrument(InstrumentScreen):
    commands = (("W", "Ventana", "w"), ("↑↓", "Servicio", "service"))
    help_text = "W cambia el horizonte de las muestras. Mueve la selección entre servicios para inspeccionar su latencia p95. Hora de la captura 14:30 UTC."

    def body(self):
        with Horizontal(classes="row gap"):
            yield Annunciator(
                "checkout · P95 alto desde 14:23 UTC", "warning", classes="narrow"
            )
            yield BankSelector(WINDOWS, id="window")
        yield InstrumentPanel(
            "01   LIVE SNAPSHOT   /   14:30 UTC",
            Static(
                "    SERVICE        UPTIME     P95      ERROR       LATENCY",
                classes="muted",
            ),
            DiagnosticList([], id="services"),
        )
        with Horizontal(classes="row"):
            yield InstrumentPanel(
                "02   P95   /   ms",
                Static(id="source", classes="accent"),
                SignalTrace([1, 2]),
            )
            with Vertical(classes="column"):
                yield InstrumentPanel("03   INCIDENTS + DEPLOYS", Timeline())
                yield InstrumentPanel("04   STATUS", Annunciator(id="health"))

    def setup(self):
        self.query_one(BankSelector).index = self.memory.get("window", 0)
        self.query_one(DiagnosticList).index = self.memory.get("service", 0)
        self.query_one(DiagnosticList).focus()
        self.sync()
        self.app.theme_changed_signal.subscribe(self, self.sync)

    def on_selector_changed(self, event):
        self.sync()

    def sync(self, *_):
        p = self.app.palette
        win = self.memory["window"] = self.query_one(BankSelector).index
        listing = self.query_one(DiagnosticList)
        i = self.memory["service"] = listing.index
        rows = []
        for name, _, samples in SERVICES:
            uptime, latency, errors, trace = samples[win]
            color = p.focus if name == "checkout" else p.good
            rows.append(
                Text.assemble(
                    ("● ", color),
                    (
                        f"{name:<14}{uptime:>5}%   {latency:>4} ms    {errors}%       ",
                        p.ink,
                    ),
                    spark(p, trace, 10),
                )
            )
        listing.replace(rows, i)
        name, source, samples = SERVICES[i]
        self.query_one("#source", Static).update(
            f"{name} · {source} · {samples[win][1]} ms"
        )
        self.query_one(SignalTrace).set(samples[win][-1])
        timeline = self.query_one(Timeline)
        timeline.set(INCIDENTS[: 3 + win])
        timeline.styles.height = 3 + win
        self.query_one("#health", Annunciator).set(
            "1 degradado   /   3 estables", "warning"
        )

    def control(self, key):
        sel = self.query_one(BankSelector if key == "w" else DiagnosticList)
        sel.choose(sel.index + 1)
