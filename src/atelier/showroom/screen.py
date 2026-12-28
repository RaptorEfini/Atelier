"""Component bench. Specimens depend on the UI library, never on instrument screens."""

from textual.containers import Horizontal, Vertical
from textual.widgets import LoadingIndicator, Static

from ..components import (
    Annunciator,
    AppCarousel,
    AppCartridge,
    BankSelector,
    Branch,
    Branding,
    Command,
    CommandRail,
    ContextRail,
    DepthSelector,
    DiagnosticList,
    DigitalReadout,
    Display,
    EvidenceInspector,
    InstrumentPanel,
    MatrixRow,
    MessageBlock,
    ModuleSlot,
    PatchBay,
    PixelGlyph,
    PipelineView,
    RadarChart,
    RadialGauge,
    ScopeSelector,
    SegmentedMeter,
    SignalTrace,
    Sparkline,
    StatusMatrix,
    Timeline,
    TreeNavigator,
)
from ..foundations import PALETTES
from ..patterns import Station
from ..styles import stylesheet
from .samples import GROUPS, ITEMS, SAMPLES, SEQUENCES

STATES = ("enabled", "disabled", "focused", "warning", "error", "loading")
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
    TreeNavigator,
    StatusMatrix,
    MessageBlock,
    PipelineView,
)


def specimen(component, variant, state):
    level = (36, 78, 98)[variant]
    values = SAMPLES[variant:] + SAMPLES[:variant]
    mask = tuple(
        "".join("3" if i == j else "1" if i + j == 19 else "0" for i in range(20))
        for j in range(20)
    )
    glyph = ("flask", "gear", "shield")[variant]
    factories = {
        TreeNavigator: lambda: TreeNavigator(
            (
                Branch("mix", "Studio", (Branch("a", "Voz"), Branch("b", "Piano"))),
                Branch("out", "Salida"),
            ),
            index=variant,
        ),
        StatusMatrix: lambda: StatusMatrix(
            ("IN", "OUT", "FX"),
            [
                MatrixRow("Voz", (True, True, False)),
                MatrixRow("Piano", (True, None, True)),
                MatrixRow("Aux", (False, False, None)),
            ],
            variant,
        ),
        MessageBlock: lambda: MessageBlock(
            ("Estudio", "Cabina", "Mezcla")[variant],
            (
                "Prueba de sonido",
                "Canal 2 en espera.\nRepetir [A] al final.",
                "Nivel estable",
            )[variant],
            outgoing=variant == 1,
            stamp="14:20",
        ),
        PipelineView: lambda: PipelineView(
            SEQUENCES[variant],
            compact=variant == 1,
            status=state if state in ("loading", "error") else "ready",
        ),
        RadialGauge: lambda: RadialGauge(level),
        RadarChart: lambda: RadarChart([values[:6], values[6:12]]),
        SignalTrace: lambda: SignalTrace(values),
        Sparkline: lambda: Sparkline(values),
        DigitalReadout: lambda: DigitalReadout(level, "ms"),
        SegmentedMeter: lambda: SegmentedMeter(level),
        PixelGlyph: lambda: PixelGlyph(mask if variant == 2 else glyph),
        AppCarousel: lambda: AppCarousel(GROUPS, variant),
        AppCartridge: lambda: AppCartridge(ITEMS[variant]),
        InstrumentPanel: lambda: InstrumentPanel(
            "RACK  /  01", Annunciator("ACTIVE"), SegmentedMeter(level)
        ),
        ContextRail: lambda: ContextRail(
            Branding("A T E L I E R", "MONITOR", "DEMO"), "01", glyph.upper()
        ),
        CommandRail: lambda: CommandRail(
            [Command("V", "Variante", "v")], [Command("D", "Densidad", "d")]
        ),
        BankSelector: lambda: BankSelector(("Bank A", "Bank B", "Bank C"), variant),
        DepthSelector: lambda: DepthSelector(("I", "II", "III", "IV"), variant),
        ScopeSelector: lambda: ScopeSelector(("A", "B"), variant % 2),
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


class Showroom(Station):
    DEFAULT_CSS = stylesheet("showroom.tcss")
    branding = Branding("A T E L I E R", "COMPONENT LAB", "DEMO")
    common = (Command("^T", "Tema", "ctrl+t"), Command("^Q", "Salir", "ctrl+q"))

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
                yield Static(f"COMPONENTS   /   {len(COMPONENTS)}", classes="heading")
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
        self.app.theme_changed_signal.subscribe(self, self.tint_samples)

    def tint_samples(self, *_):
        palette = PALETTES.get(self.app.theme, PALETTES["vacuum"])
        state = self.query_one("#states", BankSelector).choice
        color = {"error": palette.error, "warning": palette.warning}.get(state)
        for widget in self.query_one("#sample").query(Display):
            widget.signal_override = color
            widget.refresh()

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
        self.tint_samples()

    def control(self, key):
        if key in ("s", "v", "d", "w"):
            sel = self.query_one(
                "#"
                + {"s": "states", "v": "variants", "d": "density", "w": "widths"}[key],
                BankSelector,
            )
            sel.choose(sel.index + 1)
