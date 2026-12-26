from typing import ClassVar

from rich.text import Text
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import Static

from ..fixtures.evaluation import CHECKS, DEPTHS, FINDINGS, LIMITS
from ..ui.components.base import Annunciator, EvidenceInspector, InstrumentPanel
from ..ui.components.controls import DepthSelector, DiagnosticList
from ..ui.components.graphics import SegmentedMeter
from ..ui.patterns.station import InstrumentScreen


class Instrument(InstrumentScreen):
    BINDINGS: ClassVar = [
        Binding(key, f"move_selector('{control}', {step})", priority=True, show=False)
        for key, control, step in (
            ("left", "depth", -1),
            ("right", "depth", 1),
            ("up", "findings", -1),
            ("down", "findings", 1),
        )
    ]

    def action_move_selector(self, control, step):
        selector = self.query_one("#" + control)
        selector.focus()
        selector.choose(selector.index + step)

    commands = (
        ("←→", "Alcance", "depth"),
        ("↑↓", "Hallazgo", "finding"),
        ("S", "Escanear", "s"),
    )
    help_text = "← → en el selector de profundidad. Tab pasa a los hallazgos. S o Enter sobre un nivel reproduce el diagnóstico de OR-218. Cada nivel incluye los controles anteriores."

    def body(self):
        yield InstrumentPanel(
            "01   SCAN DEPTH   /   ORION   #184   ·   OR-218   /   retry-orders → main",
            DepthSelector(DEPTHS, counts=LIMITS, id="depth"),
        )
        with Horizontal(classes="row"):
            with Vertical(classes="column"):
                yield InstrumentPanel("02   CHECK MATRIX", Static(id="checks"))
                yield InstrumentPanel(
                    "03   SCAN PROGRESS", SegmentedMeter(100), Annunciator()
                )
            with Vertical(classes="column"):
                yield InstrumentPanel(
                    "04   FINDINGS",
                    Static(id="summary"),
                    DiagnosticList([], id="findings"),
                )
                yield InstrumentPanel(
                    "05   EVIDENCE",
                    Static(id="file", classes="accent"),
                    EvidenceInspector(),
                )

    def setup(self):
        self.timer = None
        self.query_one(DepthSelector).index = self.memory.get("depth", 1)
        self.scope(self.memory.get("finding", 0))
        self.app.theme_changed_signal.subscribe(self, self.paint)

    def scope(self, index=0):
        level = self.query_one(DepthSelector).index
        self.memory["depth"] = level
        self.limit = LIMITS[level]
        self.matches = [f for f in FINDINGS if f[0] < self.limit]
        self.done = self.limit
        if self.timer:
            self.timer.stop()
        self.query_one(DiagnosticList).index = index
        self.paint()

    def paint(self, *_):
        p = self.app.palette
        lines = Text()
        for i, label in enumerate(CHECKS):
            active = i < self.limit
            symbol = "✓" if i < self.done else "◌" if active else "·"
            lines.append(symbol + " ", p.good if i < self.done else p.dim)
            lines.append(
                label + ("\n" if i < len(CHECKS) - 1 else ""),
                p.ink if active else p.dim,
            )
        self.query_one("#checks", Static).update(lines)
        self.query_one(SegmentedMeter).set(round(100 * self.done / self.limit))
        findings = self.query_one(DiagnosticList)
        visible = [f for f in self.matches if f[0] < self.done]
        colors = {"HIGH": p.error, "MED": p.focus, "LOW": p.dim}
        summary = Text()
        for severity, color in colors.items():
            count = sum(f[1] == severity for f in visible)
            summary.append(
                f" {severity} {count:02} ",
                f"bold {p.base} on {color}" if count else p.dim,
            )
            summary.append("  ")
        self.query_one("#summary", Static).update(summary)
        findings.replace(
            [
                Text.assemble((f"{severity:5}", colors[severity]), title)
                for _, severity, title, *_ in visible
            ],
            findings.index,
        )
        running = self.done < self.limit
        self.query_one(Annunciator).set(
            f"{self.done}/{self.limit} controles · {len(visible)} hallazgos",
            "loading" if running else "ready",
        )
        self.evidence()

    def evidence(self):
        items = self.query_one(DiagnosticList)
        self.memory["finding"] = items.index
        path, code, note = (
            self.matches[items.index][3:] if items.options else ("…", "", "")
        )
        self.query_one("#file", Static).update(path)
        self.query_one(EvidenceInspector).update(code + "\n" + note)

    def on_selector_changed(self, event):
        if isinstance(event.selector, DepthSelector):
            self.scope()
            if event.activated:
                self.control("s")
        else:
            self.evidence()

    def tick(self):
        self.done += 1
        if self.done >= self.limit:
            self.timer.stop()
        self.paint()

    def control(self, key):
        if key == "s":
            if self.timer:
                self.timer.stop()
            self.done = 0
            self.paint()
            self.timer = self.set_interval(0.12, self.tick)
        elif key in ("depth", "finding"):
            self.action_move_selector("depth" if key == "depth" else "findings", 1)
