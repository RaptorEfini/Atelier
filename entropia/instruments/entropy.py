from textual.containers import Horizontal, Vertical
from textual.widgets import Static

from ..fixtures.operations import ENTROPY
from ..ui.components.base import Display, InstrumentPanel
from ..ui.components.controls import ScopeSelector
from ..ui.components.graphics import DigitalReadout, RadialGauge, SignalTrace, meter
from ..ui.patterns.station import InstrumentScreen


class Factors(Display):
    def draw(self, w, h):
        for label, v in ENTROPY[self.screen.query_one(ScopeSelector).index][3]:
            yield meter(self.p, v, w - 20) + f"  {v:2}%  {label}"


class Instrument(InstrumentScreen):
    commands = (("←→", "Ámbito", "scope"), ("Enter", "Alternar", "enter"))
    help_text = "El indicador resume condiciones del sistema, como espera y reintentos. No mide el rendimiento de las personas. Team utiliza otra señal cromática."

    def body(self):
        yield ScopeSelector(("Personal", "Team"), classes="gap")
        with Horizontal(classes="row"):
            yield InstrumentPanel(
                "01   OPERATIONAL ENTROPY",
                RadialGauge(38),
                DigitalReadout(38, "/ 100"),
                Static(id="load", classes="muted"),
            )
            with Vertical(classes="column"):
                yield InstrumentPanel("02   OPERATIONS", Static(id="metrics"))
                yield InstrumentPanel("03   CONTRIBUTION", Factors())
                yield InstrumentPanel(
                    "04   TREND   /   16 h", SignalTrace(ENTROPY[0][1])
                )

    def setup(self):
        self.query_one(ScopeSelector).index = self.memory.get("scope", 0)
        self.sync()

    def on_selector_changed(self, event):
        self.sync()

    def sync(self):
        index = self.memory["scope"] = self.query_one(ScopeSelector).index
        self.set_class(bool(index), "team")
        value, trace, metrics, _ = ENTROPY[index]
        self.query_one(RadialGauge).set(value)
        self.query_one(DigitalReadout).set(value)
        self.query_one(SignalTrace).set(trace)
        self.query_one("#metrics", Static).update(
            "\n".join(f"{k:<22}{v}" for k, v in metrics)
        )
        self.query_one("#load", Static).update(
            "    CARGA ALTA" if index else "    CARGA NOMINAL"
        )
        for widget in self.query(Display):
            widget.refresh()

    def control(self, key):
        self.query_one(ScopeSelector).choose(1 - self.memory["scope"])
