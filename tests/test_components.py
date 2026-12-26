from decimal import Decimal

import pytest
from textual.app import App
from textual.widgets import Input, Static

from atelier.components import (
    AppCarousel,
    BankSelector,
    Branding,
    CarouselItem,
    Command,
    CommandRail,
    ContextRail,
    DepthSelector,
    DigitalReadout,
    InstrumentPanel,
    RadarChart,
    RadialGauge,
    SignalTrace,
)
from atelier.foundations import PALETTES, register_themes
from atelier.instrumentation import Raster, meter
from atelier.patterns import Station


@pytest.mark.parametrize(
    ("value", "mark"), [(Decimal("3.25"), "▪"), (-12, "───"), (-4.75, "▪")]
)
def test_readout(value, mark):
    readout = DigitalReadout(value, "V")
    large = [t.plain for t in readout.draw(32, 3)]
    assert len(large) == 3 and mark in "".join(large)
    assert next(readout.draw(12, 1)).plain == f"{value} V"


@pytest.mark.parametrize(
    "widget", [SignalTrace, RadarChart, AppCarousel, DepthSelector, BankSelector]
)
def test_empty(widget):
    empty = widget([])
    assert [t.plain for t in empty.draw(40, 10)] == ["—"]
    if hasattr(empty, "choose"):
        empty.choose(1, True)
        assert empty.choice is None


@pytest.mark.parametrize("index", [-1, 2, 3.5])
def test_invalid_index(index):
    with pytest.raises(ValueError, match="index"):
        BankSelector(["A", "B"], index=index)
    control = BankSelector(["A"])
    with pytest.raises(ValueError, match="index"):
        control.replace(["B", "C"], index)
    assert control.choice == "A"


@pytest.mark.parametrize("limit", [0, -1])
def test_invalid_meter_limit(limit):
    with pytest.raises(ValueError, match="limit"):
        meter(PALETTES["vacuum"], 30, 10, limit)


def test_braille_cell_and_clipping():
    grid = Raster(1, 1)
    for x in range(-1, 3):
        for y in range(-1, 5):
            grid.point(x, y, "red")
    assert next(grid.render()).plain == "⣿"


class PlainHost(App):
    def compose(self):
        yield Input(id="native")
        yield Static("plain", classes="heading", id="plain")
        yield InstrumentPanel("SAMPLE", RadialGauge(64), DigitalReadout(-3.25, "V"))
        yield ContextRail(Branding("BENCH", "AUDIO", "OK"))
        yield CommandRail([Command("F", "Filter", "filter")])

    def on_command_rail_invoked(self, event):
        self.received = event.action


async def test_plain_app_default_colors_and_scoped_css():
    app = PlainHost()
    original_theme = app.theme
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        assert app.theme == original_theme
        assert app.query_one(DigitalReadout).p == PALETTES["vacuum"]
        assert app.query_one(DigitalReadout).size.height == 3
        assert app.query_one(RadialGauge).size.height == 10
        assert app.query_one(Input).region.height == 3
        assert not app.query_one("#plain").styles.text_style.bold
        assert "BENCH" in app.query_one(ContextRail).render().plain
        await pilot.click(CommandRail, offset=(3, 1))
        assert app.received == "filter"


async def test_opt_in_themes_and_override():
    app = PlainHost()
    register_themes(app)
    async with app.run_test() as pilot:
        gauge = app.query_one(RadialGauge)
        for name, p in PALETTES.items():
            app.theme = name
            await pilot.pause()
            assert gauge.p == p
            gauge.signal_override = "#336699"
            assert gauge.p.signal == "#336699"
            assert (gauge.p.good, gauge.p.warning, gauge.p.error) == (
                p.good,
                p.warning,
                p.error,
            )
            gauge.signal_override = None


async def test_optional_station():
    class Desk(Station):
        branding = Branding("LAB")
        commands = (Command("X", "Example", "x"),)

        def body(self):
            yield AppCarousel([CarouselItem("A", "gear"), CarouselItem("B", "chip")])

        def control(self, key):
            self.received = key

    app = App()
    async with app.run_test() as pilot:
        await app.push_screen(Desk())
        await pilot.press("right", "x")
        assert app.focused.choice.name == "B"
        assert app.screen.received == "x"
