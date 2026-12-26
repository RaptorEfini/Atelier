from argparse import ArgumentParser

from .app import Entropia
from .registry import BY_KEY
from .ui.foundations.themes import PALETTES


def main():
    parser = ArgumentParser(description="Entropía · prototipo TUI local")
    parser.add_argument("instrument", nargs="?", choices=[*BY_KEY, "atelier"])
    parser.add_argument("--theme", choices=PALETTES, default="vacuum")
    args = parser.parse_args()
    Entropia(args.instrument, args.theme).run()


if __name__ == "__main__":
    main()
