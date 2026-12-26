ENTROPY = (
    (
        38,
        (21, 28, 30, 38, 33, 29, 26, 26, 22, 31, 32, 47, 42, 43, 39, 38),
        (
            ("Cola CI", "3m 12s"),
            ("Cambios simultáneos", "4"),
            ("Rutas degradadas", "1"),
        ),
        (("Espera CI", 46), ("Acoplamiento", 32), ("Reintentos", 22)),
    ),
    (
        72,
        (42, 48, 42, 45, 39, 50, 55, 54, 65, 60, 76, 81, 69, 62, 65, 72),
        (
            ("Cola CI", "8m 47s"),
            ("Cambios simultáneos", "17"),
            ("Rutas degradadas", "3"),
        ),
        (("Reintentos", 54), ("Espera CI", 28), ("Acoplamiento", 18)),
    ),
)

WINDOWS = ("15 min", "1 h", "24 h")
# Availability %, P95 in ms, failures %, sampled latency traces.
SERVICES = (
    (
        "checkout",
        "Datadog",
        (
            ("98.92", 348, "2.40", (51, 48, 56, 62, 65, 128, 265, 340, 368, 348)),
            ("99.73", 213, "0.61", (68, 75, 43, 53, 52, 57, 61, 59, 120, 213)),
            ("99.96", 127, "0.14", (57, 64, 72, 56, 81, 53, 63, 79, 66, 127)),
        ),
    ),
    (
        "catalog",
        "OpenTelemetry",
        (
            ("99.99", 65, "0.02", (64, 57, 63, 71, 62, 74, 69, 71, 60, 65)),
            ("99.98", 72, "0.04", (56, 62, 62, 58, 64, 75, 74, 68, 58, 72)),
            ("99.97", 81, "0.05", (83, 72, 81, 71, 89, 82, 76, 64, 75, 81)),
        ),
    ),
    (
        "gateway",
        "Datadog",
        (
            ("100.0", 24, "0.00", (24, 22, 32, 25, 21, 23, 41, 24, 21, 24)),
            ("99.99", 28, "0.01", (28, 20, 18, 36, 22, 26, 28, 30, 18, 28)),
            ("99.99", 30, "0.01", (31, 28, 22, 32, 25, 23, 25, 36, 26, 30)),
        ),
    ),
    (
        "queue",
        "Prometheus",
        (
            ("99.98", 44, "0.01", (42, 30, 54, 36, 48, 29, 44, 52, 28, 44)),
            ("99.97", 48, "0.02", (54, 65, 37, 55, 38, 45, 53, 44, 49, 48)),
            ("99.98", 56, "0.01", (55, 65, 46, 53, 43, 49, 45, 58, 51, 56)),
        ),
    ),
)
INCIDENTS = (
    ("14:23", "checkout · latencia alta"),
    ("14:19", "deploy checkout 1.8"),
    ("14:17", "deploy gateway 2.4"),
    ("13:51", "queue · resuelto"),
    ("08:15", "deploy catalog 3.2"),
)

MODES = ("Diagnose", "Repair", "Recovery")
SYSTEM = (
    (
        "Runtime",
        "ok",
        "Python 3.12 · Ubuntu WSL",
        "Renovar entorno aislado",
        "Runtime estable",
    ),
    (
        "Configuración",
        "warn",
        "Perfil QA · clave duplicada",
        "Restaurar perfil QA",
        "Perfil íntegro",
    ),
    (
        "Repositorios",
        "ok",
        "Orion / Kumo · disponibles",
        "Regenerar índice",
        "Índice restaurado",
    ),
    (
        "Worktrees",
        "warn",
        "Orion · referencia ausente",
        "Reasociar referencia",
        "Referencias íntegras",
    ),
    (
        "Dependencias",
        "error",
        "relay-kit 1.2 · 1 vulnerabilidad",
        "Aplicar parche simulado",
        "0 vulnerabilidades",
    ),
    (
        "Recovery",
        "ok",
        "Imagen R-04 · disponible",
        "Validar imagen R-04",
        "Imagen verificada",
    ),
)
