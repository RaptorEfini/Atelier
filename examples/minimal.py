from textual.app import App

from atelier.components import DigitalReadout, InstrumentPanel, RadialGauge


class Monitor(App):
    def compose(self):
        yield InstrumentPanel("INPUT", RadialGauge(64), DigitalReadout(-12.5, "dB"))


if __name__ == "__main__":
    Monitor().run()
