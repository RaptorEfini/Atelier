import pytest
from textual.app import App

from atelier.components import PipelineView, Stage
from atelier.foundations import PALETTES, art
from atelier.showroom.samples import SEQUENCES


def test_states_and_bounds():
    view = PipelineView()
    assert next(view.draw(20, 5)).plain == "—"
    for status in ("loading", "error"):
        view.set_status(status)
        assert status in next(view.draw(20, 5)).plain.lower()
    with pytest.raises(ValueError):
        Stage("sample", 101)
    with pytest.raises(ValueError):
        Stage("sample", state="bad")
    with pytest.raises(ValueError):
        view.set_status("bad")


def test_mask():
    p = PALETTES["violet"]
    assert len(art(("2" * 20,) * 20, p)) == 10
    with pytest.raises(ValueError):
        art(("5" * 20,) * 20, p)


async def test_select_resize_and_suspend():
    class Bench(App):
        def compose(self):
            yield PipelineView(SEQUENCES[0])

        def on_selector_changed(self, event):
            self.received = event.selector.index, event.activated

    app = Bench()
    async with app.run_test(size=(80, 24)) as pilot:
        view = app.query_one(PipelineView)
        assert len(view.render().plain.splitlines()) == 4
        await pilot.press("right", "enter")
        assert app.received == (1, True)
        await pilot.resize_terminal(30, 12)
        assert len(view.render().plain.splitlines()) == 3
        await pilot.click(PipelineView, offset=(4, 2))
        assert app.received == (2, True)
        view.set_status("loading")
        await pilot.press("left")
        assert view.index == 2
        view.set_status("ready")
        view.replace(SEQUENCES[1])
        assert "warning" == view.options[1].state
