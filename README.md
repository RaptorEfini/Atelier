# Atelier

Biblioteca de 25 componentes para aplicaciones [Textual](https://textual.textualize.io/). Los indicadores y gráficos se dibujan con Rich, bloques Unicode y celdas Braille. Funciona con Python 3.10 o posterior.

![Showroom con una muestra de RadarChart](examples/showroom.png)

## Instalación y showroom

Desde el directorio del proyecto en Linux o Ubuntu bajo WSL, ejecuta

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
atelier showroom
```

También puedes usar `python -m atelier showroom`. Para ver los colores elige una terminal con color de 24 bits y desactiva `NO_COLOR`. Prueba los tamaños 80×24 y 120×40.

| Teclas | Acción |
| --- | --- |
| ↑ ↓ y Tab | Elegir un componente y mover el foco entre controles |
| V | Alternar datos A, B y C |
| S | Recorrer enabled, disabled, focused, warning, error y loading |
| W / D | Cambiar el ancho de la muestra y alternar entre una y dos instancias |
| Ctrl+T / Ctrl+Q | Cambiar el tema o salir |

Para fijar en otro entorno el commit que tienes en este checkout, tras subirlo al remoto, usa

```bash
REV=$(git rev-parse HEAD)
python -m pip install "atelier-tui @ git+https://github.com/RaptorEfini/Atelier.git@${REV}"
```

## Integración mínima

Ejecuta `python examples/minimal.py` para abrir este [ejemplo](examples/minimal.py).

```python
from textual.app import App
from atelier.components import DigitalReadout, InstrumentPanel, RadialGauge


class Monitor(App):
    def compose(self):
        yield InstrumentPanel("INPUT", RadialGauge(64), DigitalReadout(-12.5, "dB"))


if __name__ == "__main__":
    Monitor().run()
```

Cada componente aporta su propio `DEFAULT_CSS` acotado. La aplicación conserva su tema. Los gráficos usan Vacuum como respaldo si el tema activo es desconocido. Para optar por un tema completo, añade estas líneas al método `on_mount` de tu aplicación.

```python
from atelier.foundations import register_themes

register_themes(self)
self.theme = "amber"  # vacuum, amber, crystal, neon, violet
```

El registro no cambia el tema activo por sí solo. `PALETTES` expone los tokens de `Palette`. Puedes asignar `widget.signal_override = "#70d4ff"` a un `Display` para modificar señal y brillo. Restablece el valor con `None`. Los colores `good`, `warning` y `error` mantienen su significado.

## API pública

Importa los widgets desde `atelier.components`.

| Familia | Componentes |
| --- | --- |
| Navegación | AppCarousel, AppCartridge, PixelGlyph, ContextRail, CommandRail |
| Inspección y mensajes | TreeNavigator, StatusMatrix, MessageBlock |
| Secuencias | PipelineView, Stage (modelo) |
| Paneles y estado | InstrumentPanel, Annunciator, DiagnosticList, Timeline, EvidenceInspector |
| Controles | BankSelector, DepthSelector, ScopeSelector, ModuleSlot, PatchBay |
| Instrumentación | DigitalReadout, SegmentedMeter, RadialGauge, RadarChart, SignalTrace, Sparkline |

- `atelier.instrumentation` incluye `Raster(ancho, alto)`, `meter` y `spark`. Cada celda de Raster contiene 2×4 puntos. Usa `point`, `line`, `path` y `render()` para obtener líneas de Rich.
- `atelier.foundations` ofrece `sprite` y `art` para máscaras de iconos y su composición en medios bloques.
- `CarouselItem(name, glyph)` y `CartridgeItem(title, code, kind, glyph, description)` son modelos opcionales. También puedes pasar objetos con esos atributos. Los selectores emiten `Selector.Changed` con `selector` y `activated`.
- `ContextRail(Branding("LAB", "AUDIO", "OK"), "01", "INPUT")` configura el encabezado. `CommandRail([Command("V", "Vista", "v")])` emite `CommandRail.Invoked` al hacer clic. Recibe `event.action` en `on_command_rail_invoked` y usa los bindings de Textual para el teclado.
- `atelier.patterns.Station` es una pantalla opcional. Define `branding`, `caption`, `code`, `commands` y `common`. Implementa `body()` como generador de widgets. `control(key)` recibe los comandos locales por teclado o clic. La aplicación puede gestionar los comandos comunes con sus bindings y mensajes.
- `atelier.showroom.Showroom` se monta como cualquier `Screen` con `push_screen`. Sus muestras viven en `src/atelier/showroom/`.

## Valores y estados vacíos

| Entrada | Resultado |
| --- | --- |
| DigitalReadout con signo o decimales | Representa el signo y el punto en tres filas. Si falta espacio o el formato es científico, emplea una línea de texto. |
| SignalTrace o RadarChart sin muestras | Muestra `—`. Usa `set(datos)` para actualizar la gráfica. |
| AppCarousel, DepthSelector o BankSelector sin opciones | Muestra `—`, devuelve `None` en `choice` e ignora la activación. |
| Índice inválido al construir o reemplazar opciones | Lanza `ValueError`. Con la lista vacía solo se acepta el índice inicial 0. `choose` permite navegación circular. |
| `meter(palette, value, n, limit)` con límite cero o negativo | Lanza `ValueError`. Con límite positivo la salida se restringe a 0…n segmentos. |

## Desarrollo

```bash
python -m pip install -e '.[test]'
python -m pytest -q
python -m pip wheel --no-deps --wheel-dir dist .
```

El wheel incluye los estilos del patrón y del showroom. La instalación de ejecución solo requiere Textual y Rich como dependencias directas.

[Licencia MIT](LICENSE)

### Inspección y mensajes

En `compose` se pueden combinar estos controles con los de Textual.

```python
from atelier.components import (
    Branch, TreeNavigator, StatusMatrix, MatrixRow, MessageBlock, PixelGlyph,
)

def compose(self):
    yield TreeNavigator([Branch("desk", "Mesa", (Branch("mic", "Voz"),))])
    yield StatusMatrix(["IN", "OUT"], [MatrixRow("Voz", (True, None))])
    yield MessageBlock("Cabina", "Repetir [A]\nNivel estable", stamp="12:04", outgoing=True)
    yield PixelGlyph(tuple("0"*9 + "33" + "0"*9 for _ in range(20)))
```

- En el árbol, ↑/↓ recorren nodos visibles. ← pliega o vuelve al padre y → despliega o entra. Las claves son únicas. `replace(raíces, index)` conserva ramas plegadas por clave. El índice cuenta nodos visibles.
- La matriz compara indicadores de tres valores (● sí, ○ no, ? desconocido). En poco espacio abrevia las columnas a su inicial. Usa iniciales distintas y ofrece detalle para anchos muy pequeños. `replace(filas)` conserva las columnas.
- Ambos selectores emiten `Selector.Changed`. Lee `event.selector.choice` (Branch o MatrixRow) y `event.activated` (Enter, espacio o clic). El foco cambia el color de la selección. En el showroom usa Tab para llegar al control y S para probar estados.
- MessageBlock ajusta texto literal al ancho. Usa un VerticalScroll para agrupar mensajes. La aplicación controla el historial.
- PixelGlyph, CarouselItem y CartridgeItem aceptan una máscara local de 20 cadenas de 20 dígitos. 0 es transparente, 1 brillo, 2 señal, 3 foco y 4 línea. La variante C del showroom ilustra esta API. Ctrl+T recorre también Neon.

## PipelineView

`PipelineView(options=(), index=0, *, compact=False, status="ready")` recibe una secuencia de `Stage(label, progress=0, state="idle", detail="")`. El progreso va de 0 a 100 y el estado admite `idle`, `active`, `done`, `warning` o `error`. La etiqueta y el detalle son texto libre. Cada etapa se dibuja en una columna con su medidor. Con menos de 15 celdas por etapa, menos de cuatro filas o `compact=True`, la vista muestra una lista desplazable centrada en la selección. La vista vacía muestra un guion.

Usa `replace(etapas, index)` para cambiar los datos y `set_status("loading" | "error" | "ready")` para suspender o reanudar la interacción. Las flechas cambian `index` y `choice`. Enter, espacio y clic activan la selección. Escucha `Selector.Changed` y consulta `event.selector.choice` y `event.activated`. La aplicación controla los tiempos y resultados. En el showroom las variantes A, B y C muestran columnas, filas y vacío.
