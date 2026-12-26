from typing import ClassVar

from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import Input, Static, TextArea

from ..fixtures.laboratory import LATENCIES, METHODS, ROUTES
from ..ui.components.base import (
    Annunciator,
    EvidenceInspector,
    InstrumentPanel,
    Timeline,
)
from ..ui.components.controls import BankSelector, DiagnosticList
from ..ui.components.graphics import DigitalReadout, SignalTrace
from ..ui.patterns.station import InstrumentScreen


class Instrument(InstrumentScreen):
    BINDINGS: ClassVar = [Binding("ctrl+r", "send_mock", priority=True, show=False)]
    commands = (("^R", "Enviar SIM", "ctrl+r"), ("Tab", "Editor", "tab"))
    help_text = "Elige una ruta y edita sus campos. Ctrl+R reproduce la siguiente respuesta grabada de esa ruta. El contenido del editor nunca se envía ni se evalúa."

    def body(self):
        with Horizontal(classes="row"):
            with Vertical(classes="column wide"):
                yield InstrumentPanel(
                    "01   ROUTE TREE",
                    DiagnosticList(
                        [
                            ("┌ " if i % 2 == 0 else "└ ")
                            + f"{project}  {method:5}  {path}"
                            for i, (project, method, path, *_) in enumerate(ROUTES)
                        ],
                        id="routes",
                    ),
                )
                yield InstrumentPanel(
                    "02   REQUEST",
                    BankSelector(METHODS, id="method"),
                    Static("URL", classes="muted"),
                    Input(compact=True, id="url"),
                    Static("HEADERS", classes="muted"),
                    TextArea(id="headers", compact=True),
                    Static("PAYLOAD", classes="muted"),
                    TextArea(id="payload", compact=True),
                )
            with Vertical(classes="column narrow"):
                yield InstrumentPanel(
                    "03   RESPONSE",
                    Annunciator(),
                    DigitalReadout(42, "ms"),
                    EvidenceInspector(),
                )
                yield InstrumentPanel("04   LATENCY   /   ms", SignalTrace(LATENCIES))
                yield InstrumentPanel("05   HISTORY", Timeline())

    def setup(self):
        self.history = self.memory.setdefault(
            "history", [("200", "GET /v1/items · 42 ms")]
        )
        self.times = self.memory.setdefault("times", list(LATENCIES))
        self.indices = self.memory.setdefault("indices", [0] * len(ROUTES))
        self.drafts = self.memory.setdefault("drafts", {})
        self.route = self.memory.get("route", 0)
        self.query_one(DiagnosticList).index = self.route
        self.select_route()

    def remember(self):
        self.drafts[self.route] = (
            self.query_one(BankSelector).index,
            self.query_one(Input).value,
            self.query_one("#headers", TextArea).text,
            self.query_one("#payload", TextArea).text,
        )

    def on_screen_suspend(self):
        if hasattr(self, "route"):
            self.remember()

    def on_selector_changed(self, event):
        if event.selector.id == "routes":
            self.remember()
            self.route = self.memory["route"] = event.selector.index
            self.select_route()

    def select_route(self):
        project, method, path, body, _ = ROUTES[self.route]
        idx, url, headers, payload = self.drafts.get(
            self.route,
            (
                METHODS.index(method),
                f"https://{project.lower()}.invalid{path}",
                "Accept: application/json",
                body,
            ),
        )
        self.query_one(BankSelector).replace(METHODS, idx)
        self.query_one(Input).value = url
        self.query_one("#headers", TextArea).load_text(headers)
        self.query_one("#payload", TextArea).load_text(payload)
        self.inspect_response()

    def inspect_response(self):
        code, delay, body = ROUTES[self.route][-1][self.indices[self.route]]
        self.query_one(Annunciator).set(
            f"HTTP {code}   /   SIM", "ready" if code < 400 else "error"
        )
        self.query_one(DigitalReadout).set(delay)
        self.query_one(EvidenceInspector).update(body)
        self.query_one(SignalTrace).set(self.times[-24:])
        self.query_one(Timeline).set(self.history)

    def action_send_mock(self):
        self.remember()
        position = self.indices[self.route]
        self.indices[self.route] = (position + 1) % len(ROUTES[self.route][-1])
        code, delay, _ = ROUTES[self.route][-1][self.indices[self.route]]
        path = self.query_one(Input).value.split("/")[-1][:9]
        self.times.append(delay)
        self.history.insert(
            0, (str(code), f"{self.query_one(BankSelector).choice} {path} · {delay} ms")
        )
        self.inspect_response()

    def control(self, key):
        if key == "ctrl+r":
            self.action_send_mock()
        elif key == "tab":
            self.focus_next()
