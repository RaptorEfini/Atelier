from ..components import CarouselItem, CartridgeItem, Stage

SEQUENCES = (
    (Stage("A", 100, "done", "4 s"), Stage("B", 42, "active", "2 s"), Stage("C")),
    (Stage("I", 100, "done"), Stage("II", 70, "warning"), Stage("III", 20, "error")),
    (),
)
SAMPLES = (24, 50, 35, 60, 38, 28, 74, 55, 76, 40, 45, 27, 32, 48, 60)
MASK = tuple(
    "0" * i + "3" * (20 - 2 * i) + "0" * i
    for i in list(range(9, -1, -1)) + list(range(10))
)
GROUPS = (
    CarouselItem("Wave", "pulse"),
    CarouselItem("Mix", "mixer"),
    CarouselItem("Level", MASK),
)
ITEMS = (
    CartridgeItem("Onda", "A01", "TRACE", "pulse", "Traza de una señal de ejemplo."),
    CartridgeItem(
        "Canales", "B02", "MIX", "mixer", "Tres niveles de entrada independientes."
    ),
    CartridgeItem(
        "Escala", "C03", "LEVEL", MASK, "Máscara local de diamante."
    ),
)
