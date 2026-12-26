from argparse import ArgumentParser


def main():
    parser = ArgumentParser(
        prog="atelier", description="Atelier · Textual component lab"
    )
    parser.add_argument("command", choices=["showroom"])
    parser.parse_args()
    from .showroom import ShowroomApp

    ShowroomApp().run()


if __name__ == "__main__":
    main()
