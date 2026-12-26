"""Component bench. Specimens depend on the UI library, never on instrument screens."""

from textual.containers import Horizontal, Vertical
from textual.widgets import LoadingIndicator, Static

from ..registry import CATEGORIES, INSTRUMENTS
from ..ui.components.base import (
    Annunciator,
    EvidenceInspector,
    InstrumentPanel,
    Timeline,
)
from ..ui.components.controls import (
    BankSelector,
    DepthSelector,
    DiagnosticList,
    ModuleSlot,
    PatchBay,
    ScopeSelector,
)
from ..ui.components.graphics import (
    DigitalReadout,
    RadarChart,
    RadialGauge,
    SegmentedMeter,
    SignalTrace,
    Sparkline,
)
from ..ui.components.navigation import (
    AppCarousel,
    AppCartridge,
    CommandRail,
    ContextRail,
    PixelGlyph,
)
from ..ui.patterns.station import Station

STATES = ("enabled", "disabled", "focused", "warning", "error", "loading")
SAMPLES = (24, 50, 35, 60, 38, 28, 74, 55, 76, 40, 45, 27, 32, 48, 60)
COMPONENTS = (
    RadialGauge,
    RadarChart,
    SignalTrace,
    Sparkline,
    DigitalReadout,
    SegmentedMeter,
    PixelGlyph,
    AppCarousel,
    AppCartridge,
    InstrumentPanel,
    ContextRail,
    CommandRail,
    BankSelector,
    DepthSelector,
    ScopeSelector,
    ModuleSlot,
    PatchBay,
    Annunciator,
    DiagnosticList,
    Timeline,
    EvidenceInspector,
)


def specimen(component, variant, state):
    level = (36, 78, 98)[variant]
    values = SAMPLES[variant:] + SAMPLES[:variant]
    glyph = ("flask", "gear", "shield")[variant]
    factories = {
        RadialGauge: lambda: RadialGauge(level),
        RadarChart: lambda: RadarChart([values[:6], values[6:12]]),
        SignalTrace: lambda: SignalTrace(values),
        Sparkline: lambda: Sparkline(values),
        DigitalReadout: lambda: DigitalReadout(level, "ms"),
        SegmentedMeter: lambda: SegmentedMeter(level),
        PixelGlyph: lambda: PixelGlyph(glyph),
        AppCarousel: lambda: AppCarousel(CATEGORIES, variant),
        AppCartridge: lambda: AppCartridge(INSTRUMENTS[variant]),
        InstrumentPanel: lambda: InstrumentPanel(
            "RACK  /  01", Annunciator("ACTIVE"), SegmentedMeter(level)
        ),
        ContextRail: ContextRail,
        CommandRail: CommandRail,
        BankSelector: lambda: BankSelector(("Bank A", "Bank B", "Bank C"), variant),
        DepthSelector: lambda: DepthSelector(("I", "II", "III", "IV"), variant),
        ScopeSelector: lambda: ScopeSelector(("Local", "Team"), variant % 2),
        ModuleSlot: lambda: ModuleSlot("Signal", level),
        PatchBay: lambda: PatchBay([level, 0, level, variant * 30]),
        Annunciator: lambda: Annunciator(
            f"Channel 0{variant + 1}", state if state in STATES[3:] else "ready"
        ),
        DiagnosticList: lambda: DiagnosticList(
            ["System", "Runtime", "Recovery"], variant
        ),
        Timeline: lambda: Timeline([("14:20", glyph), ("14:18", "initialization")]),
        EvidenceInspector: lambda: EvidenceInspector(
            f"src/{glyph}.py:24\nreturn {level}"
        ),
    }
    return factories[component]()


class Atelier(Station):
    code = "UI"
    caption = "ATELIER   /   COMPONENT LAB"
    commands = (
        ("V", "Variante", "v"),
        ("S", "Estado", "s"),
        ("D", "Densidad", "d"),
        ("W", "Ancho", "w"),
    )
    help_text = "↑ ↓ recorre las muestras. V cambia sus datos, S el estado, W el ancho y D la densidad. Usa Tab para interactuar con los controles de la muestra. Ctrl+T cambia el tema."

    def body(self):
        with Horizontal(classes="bench"):
            with Vertical(id="inventory"):
                yield Static("COMPONENTS   /   21", classes="heading")
                yield DiagnosticList([c.__name__ for c in COMPONENTS], id="components")
            with Vertical(id="desk"):
                yield BankSelector(STATES, id="states", classes="gap")
                with Horizontal(classes="row gap"):
                    yield BankSelector(("A", "B", "C"), id="variants")
                    yield BankSelector(("1×", "2×"), id="density")
                    yield BankSelector(("100%", "75%", "50%"), id="widths")
                yield Static(id="sample-title", classes="heading")
                yield Vertical(id="sample")

    async def on_mount(self):
        self.query_one("#components").focus()
        await self.rebuild()

    async def on_selector_changed(self, event):
        if event.selector.id:
            await self.rebuild()

    async def rebuild(self):
        sample = self.query_one("#sample", Vertical)
        component = COMPONENTS[self.query_one("#components", DiagnosticList).index]
        state, variant, density, width = (
            self.query_one("#" + name, BankSelector).index
            for name in ("states", "variants", "density", "widths")
        )
        await sample.remove_children()
        sample.styles.width = ("100%", "75%", "50%")[width]
        sample.classes = STATES[state]
        self.query_one("#sample-title", Static).update(
            f"{component.__name__}   /   {STATES[state]}   /   {'ABC'[variant]}"
        )
        widgets = []
        for i in range(density + 1):
            demo = specimen(component, (variant + i) % 3, STATES[state])
            demo.disabled = state == 1
            demo.add_class("demo-" + ("focus" if state == 2 else STATES[state]))
            widgets.append(demo)
        if STATES[state] == "loading":
            widgets.insert(0, LoadingIndicator())
        await sample.mount(*widgets)

    def control(self, key):
        if key in ("s", "v", "d", "w"):
            sel = self.query_one(
                "#"
                + {"s": "states", "v": "variants", "d": "density", "w": "widths"}[key],
                BankSelector,
            )
            sel.choose(sel.index + 1)
