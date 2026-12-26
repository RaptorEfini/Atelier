from importlib.resources import files


def stylesheet(name: str) -> str:
    return files(__package__).joinpath(name).read_text(encoding="utf-8")
