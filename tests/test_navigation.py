import pytest

from entropia.app import Entropia, Help
from entropia.registry import BY_KEY
from entropia.screens.atelier import COMPONENTS, Atelier
from entropia.screens.catalog import Catalog
from entropia.screens.portal import Portal
from entropia.ui.components.controls import DiagnosticList
from entropia.ui.components.navigation import AppCarousel, CommandRail, ContextRail


@pytest.mark.parametrize("start", [None, *BY_KEY, "atelier"])
async def test_resize_and_theme(start):
    app = Entropia(start)
    async with app.run_test(size=(120, 40)) as pilot:
        for size, theme in (
            ((120, 40), "vacuum"),
            ((80, 24), "amber"),
            ((150, 46), "crystal"),
        ):
            await pilot.resize_terminal(*size)
            await pilot.pause()
            screen = app.screen
            assert app.theme == theme
            assert screen.query_one("#deck").max_scroll_y == 0
            assert screen.query_one("#deck").max_scroll_x == 0
            assert screen.query_one(ContextRail).content_size.height == 2
            assert screen.query_one(CommandRail).content_size.height == 2
            assert app.focused is not None
            await pilot.press("ctrl+t")
        assert app.theme == "vacuum"
        await pilot.press("f1")
        assert isinstance(app.screen, Help)
        await pilot.press("escape")
        assert app.screen is screen


async def test_portal_state_favorites_recent():
    app = Entropia()
    async with app.run_test() as pilot:
        await pilot.press("right", "enter", "down", "f")
        assert "pr" not in app.favorites
        await pilot.press("f", "enter")
        assert app.screen.spec.key == "pr"
        await pilot.press("escape")
        assert isinstance(app.screen, Catalog)
        assert app.focused.choice.endswith("PR Scanner")
        await pilot.press("escape")
        assert isinstance(app.screen, Portal)
        assert app.screen.query_one(AppCarousel).index == 1
        await pilot.press("left", "left", "enter")
        assert {item.key for item in app.screen.items} == {"mocks", "pr"}
        await pilot.press("r")
        assert app.screen.items == [BY_KEY["pr"]]


async def test_global_search_and_empty_result():
    app = Entropia("guard")
    async with app.run_test() as pilot:
        await pilot.press("ctrl+p", "p", "r", "x")
        assert app.screen.items == []
        await pilot.press("backspace", "enter")
        assert app.screen.spec.key == "pr"
        await pilot.press("escape", "escape")
        assert app.screen.spec.key == "guard"


async def test_atelier_all_components():
    app = Entropia()
    async with app.run_test() as pilot:
        await pilot.press("f2", "v", "s", "d", "w")
        assert isinstance(app.screen, Atelier)
        for i, component in enumerate(COMPONENTS):
            app.screen.query_one("#components", DiagnosticList).choose(i)
            await pilot.pause()
            widgets = app.screen.query_one("#sample").children
            assert len(widgets) == 2
            assert all(isinstance(w, component) and w.disabled for w in widgets)
        await pilot.press("s", "s", "s", "s", "s")
        assert app.screen.query_one("#sample").has_class("enabled")


async def test_click_carousel_and_list():
    app = Entropia()
    async with app.run_test(size=(120, 40)) as pilot:
        assert await pilot.click(AppCarousel, offset=(100, 14))
        assert app.focused.index == 1
        await pilot.click(AppCarousel, offset=(60, 14))
        await pilot.click("#tools", offset=(5, 1))
        assert app.screen.spec.key == "pr"


async def test_command_rail_mouse_and_theme():
    app = Entropia()
    async with app.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        await pilot.click(CommandRail, offset=(38, 1))
        assert app.theme == "amber"
        await pilot.click(CommandRail, offset=(35, 0))
        assert isinstance(app.screen, Catalog)
