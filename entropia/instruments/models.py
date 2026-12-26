from rich.text import Text
from textual.containers import Horizontal, Vertical
from textual.widgets import Static

from ..fixtures.evaluation import AXES, EXAMS, MODELS, PROFILES, SATURATION
from ..ui.components.base import Annunciator, Display, InstrumentPanel, Timeline
from ..ui.components.controls import BankSelector
from ..ui.components.graphics import RadarChart, SegmentedMeter, meter
from ..ui.patterns.station import InstrumentScreen


class Stats(Display):
    def draw(self, w, h):
        p = self.p
        a, *others = self.screen.query_one(RadarChart).value
        for i, v in enumerate(a):
            row = Text.assemble(
                (f"{i + 1} {AXES[i]:<10}", p.ink),
                meter(p, v, max(1, w - 21)),
                (f" {v:3}", p.signal),
            )
            if others:
                row.append(f" {others[0][i]:3}", p.focus)
            yield row


class Instrument(InstrumentScreen):
    commands = (
        ("←→", "Perfil", "next"),
        ("C", "Comparar", "c"),
        ("V", "Versión", "v"),
        ("A", "Adversarial", "a"),
    )
    help_text = "El radar sigue los ejes numerados en sentido horario desde arriba. C cambia el rival. A muestra la ronda perfecta de Sora. V abre la segunda versión del examen."

    def body(self):
        with Horizontal(classes="row model-controls"):
            yield InstrumentPanel("01   MODEL", BankSelector(MODELS, id="model"))
            yield InstrumentPanel("02   VS", BankSelector(("Off", *MODELS), id="rival"))
        with Horizontal(classes="row model-controls"):
            yield InstrumentPanel(
                "03   EXAM", BankSelector(EXAMS, id="exam"), classes="wide"
            )
            yield InstrumentPanel(
                "04   VERSION", BankSelector(("v1.0", "v2.0"), id="version")
            )
        with Horizontal(classes="row"):
            with Vertical(classes="column"):
                yield InstrumentPanel(
                    "05   RADAR   /   1 ↑",
                    RadarChart([PROFILES[0][0][0]]),
                    Static(id="legend"),
                )
                yield InstrumentPanel("06   HISTORY", Timeline(id="evaluations"))
            with Vertical(classes="column"):
                yield InstrumentPanel("07   ATTRIBUTES", Stats(), Static(id="traits"))
                yield InstrumentPanel(
                    "08   SATURATION",
                    SegmentedMeter(88),
                    Annunciator(),
                    Static(id="evolution", classes="accent"),
                )

    def setup(self):
        for sel, index in zip(self.query(BankSelector), (0, 2, 0, 0)):
            sel.index = self.memory.get(sel.id, index)
        self.sync()
        self.app.theme_changed_signal.subscribe(self, self.sync)

    def on_selector_changed(self, event):
        self.sync()

    def sync(self, *_):
        model, rival, exam, version = (s.index for s in self.query(BankSelector))
        if model == rival - 1:
            rival = 0
            self.query_one("#rival", BankSelector).replace(("Off", *MODELS))
        for s in self.query(BankSelector):
            self.memory[s.id] = s.index
        group = PROFILES[exam][version]
        profile = group[model]
        self.query_one(RadarChart).set(
            [profile] + ([group[rival - 1]] if rival else [])
        )
        self.query_one(Stats).refresh()
        p = self.app.palette
        legend = Text("◆ " + MODELS[model], p.signal)
        if rival:
            legend.append("  ◇ " + MODELS[rival - 1], p.focus)
        self.query_one("#legend", Static).update(legend)
        best = AXES[profile.index(max(profile))]
        worst = AXES[profile.index(min(profile))]
        self.query_one("#traits", Static).update(
            f"+ {best}   − {worst}" if min(profile) < 100 else "★ Dominio total"
        )
        self.query_one(SegmentedMeter).set(SATURATION[exam][version])
        self.query_one(Annunciator).set("Dificultad  " + "◆" * (exam + version + 1))
        self.query_one("#evolution", Static).update(
            ("Sora 100% → v2 desbloqueada" if not version else "v2 · nuevos ataques")
            if exam == 2
            else ""
        )
        self.query_one(Timeline).set(
            [
                (f"v{i + 1}.0", f"{EXAMS[exam]}   {sum(g[model]) / 6:.1f}%")
                for i, g in reversed(list(enumerate(PROFILES[exam])))
            ]
        )

    def control(self, key):
        if key == "a":
            for sel, index in zip(self.query(BankSelector), (1, 1, 2, 0)):
                sel.index = index
                sel.refresh()
            self.sync()
        elif key in ("c", "v", "next"):
            sel = self.query_one(
                {"c": "#rival", "v": "#version", "next": "#model"}[key], BankSelector
            )
            i = sel.index + 1
            if key == "c" and i == self.query_one("#model", BankSelector).index + 1:
                i += 1
            sel.choose(i)
