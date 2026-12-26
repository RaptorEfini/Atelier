from atelier import components
from atelier.components import DiagnosticList
from atelier.showroom import COMPONENTS, ShowroomApp


async def test_showroom_catalog_and_controls():
    assert len(set(COMPONENTS)) == 24
    app = ShowroomApp()
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.press("v", "d", "w", "ctrl+t")
        assert app.theme == "amber"
        listing = app.query_one("#components", DiagnosticList)
        for index, component in enumerate(COMPONENTS):
            assert getattr(components, component.__name__) is component
            listing.choose(index)
            await pilot.pause()
            demos = app.query_one("#sample").children
            assert len(demos) == 2 and all(isinstance(w, component) for w in demos)
        await pilot.press("d", "ctrl+t")
        assert app.theme == "crystal"
        await pilot.resize_terminal(80, 24)
        for state in ("disabled", "focused", "warning", "error", "loading", "enabled"):
            await pilot.press("s")
            assert app.query_one("#sample").has_class(state)
        assert app.query_one("#deck").max_scroll_x == 0
