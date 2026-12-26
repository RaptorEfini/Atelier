PROJECTS = ("Orion", "Kumo")
ENVIRONMENTS = ("Local", "QA", "Stage")
SOURCES = ("Fixtures", "Replay", "Faults", "Fallback")
SCENES = {
    "Clean": (100, 0, 0, 30),
    "Chaos": (60, 80, 90, 0),
    "Replay": (0, 90, 0, 10),
    "User": (40, 0, 20, 10),
}

# Each response is a recorded example. URL, headers and body never leave the editor.
ROUTES = (
    (
        "Orion",
        "GET",
        "/v1/items",
        "{}",
        (
            (200, 42, '{"items": ["lens", "relay"]}'),
            (200, 55, '{"items": []}'),
            (503, 186, '{"error": "busy"}'),
        ),
    ),
    (
        "Orion",
        "POST",
        "/v1/orders",
        '{"sku": "A12", "qty": 1}',
        ((201, 86, '{"order": "O-26"}'), (409, 123, '{"error": "duplicate"}')),
    ),
    (
        "Kumo",
        "GET",
        "/health",
        "{}",
        ((200, 12, '{"status": "ok"}'), (200, 14, '{"status": "ok"}')),
    ),
    (
        "Kumo",
        "PATCH",
        "/settings",
        '{"mode": "night"}',
        ((200, 63, '{"saved": true}'), (422, 48, '{"error": "invalid mode"}')),
    ),
)
METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE")
LATENCIES = (40, 41, 32, 54, 64, 33, 41, 68, 90, 43, 52, 33, 29, 52, 47, 66, 39, 42)
