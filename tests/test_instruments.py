import pytest
from textual.app import App

from atelier.components import (
    AppCarousel,
    AppCartridge,
    Branch,
    CarouselItem,
    CartridgeItem,
    MatrixRow,
    MessageBlock,
    PixelGlyph,
    StatusMatrix,
    TreeNavigator,
)
from atelier.foundations import register_themes, sprite
from atelier.showroom import COMPONENTS, ShowroomApp
from examples.minimal import Monitor


class Bench(App):
    def compose(self):
        yield TreeNavigator(
            (Branch("1", "Port", (Branch("2", "Line"),)), Branch("3", "Out"))
        )
        yield StatusMatrix(
            ["IN", "OUT"], [MatrixRow("A", (True, None)), MatrixRow("B", (False, True))]
        )
        yield MessageBlock("RX", "[red]literal[/red]\nsecond line", outgoing=True)


async def test_selection_and_resize():
    app = Bench()
    register_themes(app)
    async with app.run_test(size=(32, 23)) as pilot:
        tree = app.query_one(TreeNavigator)
        await pilot.press("left")
        assert len(tree.options) == 2 and tree.choice.key == "1"
        await pilot.press("right", "right")
        assert tree.choice.key == "2"
        await pilot.press("left", "tab", "down")
        assert tree.choice.key == "1"
        matrix = app.query_one(StatusMatrix)
        assert matrix.choice.label == "B"
        assert "?" in matrix.render().plain
        assert "[red]literal" in str(app.query_one(MessageBlock).content)
        app.theme = "neon"
        await pilot.resize_terminal(14, 22)
        assert tree.p.signal == "#59f7e3"
        assert "○" in matrix.render().plain
        matrix.replace([])
        tree.replace([])
        await pilot.press("enter")
        assert tree.choice is matrix.choice is None
        assert matrix.render().plain.strip() == "—"


async def test_shapes_and_empty():
    with pytest.raises(ValueError, match="unique"):
        TreeNavigator([Branch("i", "A"), Branch("i", "B")])
    with pytest.raises(ValueError, match="columns"):
        StatusMatrix(["IN"], [MatrixRow("x", ())])
    with pytest.raises(ValueError, match="20"):
        sprite(("11",))
    mask = ("3" * 20,) * 20
    assert sprite(mask)[0] == [3] * 20
    for widget in (
        PixelGlyph(mask),
        AppCarousel([CarouselItem("A", mask)]),
        AppCartridge(CartridgeItem("A", "00", "Test", mask, "Info")),
    ):
        async with App().run_test() as pilot:
            await pilot.app.mount(widget)
            assert "█" * 20 in "".join(t.plain for t in widget.draw(44, 18))


async def test_showroom_new_instruments():
    app = ShowroomApp()
    async with app.run_test(size=(80, 24)) as pilot:
        await pilot.press("ctrl+t", "ctrl+t", "ctrl+t")
        assert app.theme == "neon"
        for cls in (
            TreeNavigator,
            StatusMatrix,
            MessageBlock,
            PixelGlyph,
            AppCartridge,
            AppCarousel,
        ):
            app.query_one("#components").choose(COMPONENTS.index(cls))
            await pilot.press("v", "v", "w", "s", "s", "s", "s", "s", "s", "v")
            assert isinstance(app.query_one("#sample").children[0], cls)
            assert app.query_one("#deck").max_scroll_x == 0


async def test_existing_minimal_example():
    async with Monitor().run_test() as pilot:
        await pilot.resize_terminal(60, 20)
        assert pilot.app.query_one("RadialGauge").value == 64
