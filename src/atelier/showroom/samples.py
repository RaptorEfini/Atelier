from ..components import CarouselItem, CartridgeItem

SAMPLES = (24, 50, 35, 60, 38, 28, 74, 55, 76, 40, 45, 27, 32, 48, 60)
GROUPS = (
    CarouselItem("Wave", "pulse"),
    CarouselItem("Mix", "mixer"),
    CarouselItem("Level", "dial"),
)
ITEMS = (
    CartridgeItem("Onda", "A01", "TRACE", "pulse", "Traza de una señal de ejemplo."),
    CartridgeItem(
        "Canales", "B02", "MIX", "mixer", "Tres niveles de entrada independientes."
    ),
    CartridgeItem(
        "Escala", "C03", "LEVEL", "dial", "Indicador circular con escala de 0 a 100."
    ),
)
