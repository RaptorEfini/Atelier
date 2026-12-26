# Snapshot of OR-218, an illustrative change in the Orion checkout flow.
DEPTHS = ("I  Quick", "II  Standard", "III  Deep", "IV  Forensic")
CHECKS = (
    "Análisis estático",
    "Calidad de código",
    "Convenciones · equipo / empresa",
    "Pruebas y regresiones",
    "Dependencias",
    "Impacto arquitectónico",
    "Issue ↔ PR ↔ implementación",
)
LIMITS = (2, 4, 6, 7)
FINDINGS = (
    (
        0,
        "MED",
        "Estado sin comprobar",
        "api/orders.py:48",
        "order = result.data",
        "La respuesta simulada 409 no contiene data.",
    ),
    (
        2,
        "LOW",
        "Nombre no estándar",
        "domain/order.py:26",
        "def processOrder(order):",
        "El equipo usa snake_case para funciones.",
    ),
    (
        3,
        "HIGH",
        "Regresión en reintentos",
        "tests/retry.py:71",
        "assert calls == 1",
        "Falta cubrir el segundo intento tras un timeout.",
    ),
    (
        4,
        "MED",
        "Versión obsoleta",
        "pyproject.toml:18",
        "relay-kit == 1.2",
        "El fixture de seguridad marca 1.2 como retirada.",
    ),
    (
        5,
        "HIGH",
        "Acoplamiento directo",
        "domain/order.py:7",
        "from api import transport",
        "Dominio importa el adaptador de red.",
    ),
    (
        6,
        "HIGH",
        "Alcance incompleto",
        "api/orders.py:94",
        "if method == 'POST':",
        "OR-218 exige idempotencia en POST y PATCH. El PR solo cubre POST.",
    ),
)
MODELS = ("Tsuki 8B", "Sora 32B", "Nami 14B")
AXES = ("Lógica", "Código", "Memoria", "Contexto", "Robustez", "Precisión")
EXAMS = ("Baseline", "Contextual", "Adversarial")
# Profiles in clockwise order. Two immutable rounds per exam, three models per round.
PROFILES = (
    (
        ((94, 91, 72, 66, 78, 85), (88, 75, 94, 96, 72, 80), (77, 93, 85, 63, 93, 90)),
        ((89, 81, 70, 61, 77, 81), (80, 68, 90, 94, 69, 79), (73, 90, 81, 61, 89, 82)),
    ),
    (
        ((86, 86, 64, 55, 70, 81), (90, 79, 94, 98, 79, 88), (81, 89, 81, 74, 91, 80)),
        ((81, 78, 55, 49, 67, 78), (88, 78, 92, 93, 70, 86), (76, 88, 72, 70, 90, 77)),
    ),
    (
        (
            (72, 80, 56, 51, 59, 68),
            (100, 100, 100, 100, 100, 100),
            (70, 84, 67, 61, 88, 69),
        ),
        ((61, 70, 45, 35, 44, 55), (84, 88, 78, 91, 61, 82), (58, 79, 54, 48, 73, 62)),
    ),
)
SATURATION = ((88, 64), (76, 48), (100, 32))
