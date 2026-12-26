"""Navigation metadata. Load only the instrument being opened."""

from dataclasses import dataclass
from importlib import import_module


@dataclass(frozen=True)
class Category:
    name: str
    glyph: str
    description: str


CATEGORIES = (
    Category(
        "Laboratory", "flask", "Combina fuentes de mocks y explora peticiones HTTP."
    ),
    Category("Evaluation", "chip", "Compara modelos y examina cambios de código."),
    Category("Observability", "pulse", "Inspecciona señales operativas e incidentes."),
    Category("System", "gear", "Diagnostica y recupera el entorno de trabajo."),
    Category(
        "Favorites", "star", "Accede a los instrumentos que marcaste con una estrella."
    ),
)


@dataclass(frozen=True)
class Instrument:
    key: str
    title: str
    category: str
    code: str
    glyph: str
    kind: str
    description: str
    module: str

    def open(self):
        return import_module(f"entropia.instruments.{self.module}").Instrument(self)


INSTRUMENTS = (
    Instrument(
        "mocks",
        "Mock Composer",
        "Laboratory",
        "LAB-01",
        "mixer",
        "PATCH SYNTH",
        "Mezcla fuentes simuladas, detecta conflictos y guarda escenarios en el banco local.",
        "mocks",
    ),
    Instrument(
        "http",
        "HTTP Laboratory",
        "Laboratory",
        "LAB-02",
        "pulse",
        "DIGITAL SCOPE",
        "Edita una petición y observa la respuesta simulada, sus tiempos y su historial.",
        "http",
    ),
    Instrument(
        "models",
        "Model Evaluator",
        "Evaluation",
        "EVA-01",
        "chip",
        "STAT MATRIX",
        "Compara perfiles de modelos y explora exámenes de dificultad creciente.",
        "models",
    ),
    Instrument(
        "pr",
        "PR Scanner",
        "Evaluation",
        "EVA-02",
        "scan",
        "CODE DIAGNOSTICS",
        "Ajusta la profundidad del escaneo y recorre las evidencias de un pull request.",
        "pull_requests",
    ),
    Instrument(
        "entropy",
        "Entropy Meter",
        "Observability",
        "OBS-01",
        "dial",
        "TRIP COMPUTER",
        "Consulta la carga operativa del sistema y desglosa sus factores por ámbito.",
        "entropy",
    ),
    Instrument(
        "guard",
        "Guard",
        "Observability",
        "OBS-02",
        "shield",
        "SERVICE MONITOR",
        "Correlaciona cambios en los servicios con incidentes y despliegues recientes.",
        "guard",
    ),
    Instrument(
        "doctor",
        "Doctor",
        "System",
        "SYS-01",
        "gear",
        "SERVICE CONSOLE",
        "Inspecciona el entorno y ensaya la reparación o recuperación de sus componentes.",
        "doctor",
    ),
)
BY_KEY = {item.key: item for item in INSTRUMENTS}
