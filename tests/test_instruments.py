from textual.widgets import Input

from entropia.app import Entropia
from entropia.ui.components.base import Annunciator
from entropia.ui.components.controls import DiagnosticList, ModuleSlot
from entropia.ui.components.graphics import (
    RadarChart,
    RadialGauge,
    SegmentedMeter,
    SignalTrace,
)


async def test_mixer_and_bank():
    app = Entropia("mocks")
    async with app.run_test() as pilot:
        await pilot.press("tab", "tab", "right")
        assert app.screen.query_one(Annunciator).state == "warning"
        await pilot.press("tab", "left", "s")
        assert app.screen.query_one(ModuleSlot).level == 50
        assert app.memory["mocks"]["banks"]["User"][0] == 50
        await pilot.press("shift+tab", "right")
        assert app.screen.query_one(Annunciator).state == "ready"


async def test_mock_http_and_drafts():
    app = Entropia("http")
    async with app.run_test() as pilot:
        editor = app.screen.query_one(Input)
        editor.value = "https://example.invalid/test"
        await pilot.press("ctrl+r", "ctrl+r")
        assert app.screen.history[0][0] == "503"
        assert app.screen.times[-1] == 186
        await pilot.press("down", "up")
        assert editor.value.endswith("/test")
        await pilot.press("escape", "ctrl+p", "h", "t", "t", "p", "enter")
        assert app.screen.query_one(Input).value.endswith("/test")


async def test_pr_all_depths_and_moving_during_scan():
    app = Entropia("pr")
    async with app.run_test() as pilot:
        await pilot.press("left")
        for checks, findings in ((2, 1), (4, 3), (6, 5), (7, 6)):
            assert app.screen.limit == checks
            assert len(app.screen.query_one(DiagnosticList).options) == findings
            await pilot.press("right")
        await pilot.press("s", "left")
        await pilot.pause(0.35)
        assert app.screen.done == 7
        assert app.screen.query_one(SegmentedMeter).value == 100
        await pilot.press("tab", "up")
        assert app.memory["pr"]["finding"] == 5


async def test_model_rounds():
    app = Entropia("models")
    async with app.run_test() as pilot:
        await pilot.press("a")
        assert app.screen.query_one(RadarChart).value[0] == (100,) * 6
        await pilot.press("v")
        assert min(app.screen.query_one(RadarChart).value[0]) < 100
        assert app.screen.query_one(SegmentedMeter).value == 32


async def test_scope_and_signal():
    app = Entropia("entropy")
    async with app.run_test() as pilot:
        gauge = app.screen.query_one(RadialGauge)
        color = gauge.p.signal
        await pilot.press("right")
        assert gauge.value == 72 and gauge.p.signal != color
        await pilot.press("enter")
        assert gauge.value == 38 and gauge.p.signal == color


async def test_guard():
    app = Entropia("guard")
    async with app.run_test() as pilot:
        await pilot.press("w", "down")
        assert app.screen.query_one(SignalTrace).value[-1] == 72


async def test_doctor_recovery():
    app = Entropia("doctor")
    async with app.run_test() as pilot:
        await pilot.press("down", "m", "enter")
        await pilot.pause(0.6)
        assert app.screen.fixed == {1}
        await pilot.press("m", "enter")
        await pilot.pause(0.6)
        assert not app.screen.fixed


async def test_scan_progress_and_shortcuts():
    app = Entropia("pr")
    async with app.run_test() as pilot:
        await pilot.press("down")
        assert app.memory["pr"]["finding"] == 1
        await pilot.press("right", "s")
        assert app.screen.limit == 6
        progress = app.screen.query_one(SegmentedMeter)
        assert progress.value < 100
        await pilot.pause(0.9)
        assert progress.value == 100
