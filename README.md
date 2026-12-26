# Entropía · E–07

Estación experimental de ingeniería en Python y Textual. El portal da acceso a siete instrumentos y a **Atelier**, un banco de pruebas para sus 21 componentes.

![Portal de Entropía con el tema Vacuum](docs/portal.png)

**SIM** indica que todos los datos proceden de muestras locales. Los controles modifican la sesión en memoria. Al salir se descartan favoritos, borradores, mezclas e historiales. La aplicación funciona sin credenciales ni conexión. No envía peticiones, ejecuta modelos, inspecciona repositorios ni altera el sistema.

## Ubuntu en WSL

Abre Ubuntu 22.04 o posterior en Windows Terminal. Usa Python 3.10 o posterior y una fuente monoespaciada con bloques Unicode y Braille. El diseño admite 80×24 celdas y aprovecha 120×40 o más. Para ver los colores completos, comprueba que la variable `NO_COLOR` esté desactivada.

Desde la carpeta del proyecto que contiene `pyproject.toml` ejecuta

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
entropia
```

En una terminal nueva, activa de nuevo el entorno con `source .venv/bin/activate`. También puedes lanzar `python -m entropia`.

## Primer recorrido

1. Pulsa **→** para elegir Evaluation y **Enter** para abrir su catálogo.
2. Pulsa **↓** y **Enter** para abrir PR Scanner. Cambia la profundidad con **→** hasta Forensic.
3. Pulsa **S** para reproducir el escaneo. Usa **↑ ↓** para ver la evidencia de cada hallazgo, incluida la diferencia entre el alcance de OR-218 y la implementación.
4. Pulsa **Esc** para volver al catálogo con la selección intacta. **F2** abre Atelier desde cualquier nivel.

![PR Scanner con siete controles y evidencia de OR-218](docs/pr.png)

| Tecla | Acción |
| --- | --- |
| Flechas y Enter | Cambiar la selección y abrir o confirmar |
| Tab / Mayús+Tab | Mover el foco hacia delante o atrás |
| Esc | Regresar un nivel o cerrar la ayuda |
| F1 / F2 | Ayuda contextual / Atelier |
| Ctrl+P | Buscar en todas las categorías |
| Ctrl+T | Alternar Vacuum, Amber y Crystal |
| Ctrl+Q | Salir |
| Re Pág / Av Pág | Desplazar una vista larga |

La barra inferior admite clics. El símbolo `^` representa Ctrl. En Vacuum, la barra ámbar marca el foco y el turquesa identifica selecciones que lo conservan al cambiar de control. En el catálogo pulsa **/** para buscar, **↓** para ir de la búsqueda a los resultados, **F** para alternar favoritos y **R** para consultar los últimos instrumentos de la sesión. Hay dos favoritos iniciales, Mock Composer y PR Scanner.

## Arranque directo

Usa `entropia --help` para consultar las opciones. Puedes combinar un instrumento con un tema, por ejemplo `entropia models --theme amber`.

| Comando | Qué probar |
| --- | --- |
| `entropia mocks` | Elige Chaos para ver el conflicto. En el rack usa ← → para ajustar niveles, Enter para encender o apagar y S para guardar en User. |
| `entropia http` | Selecciona una ruta, edita método, URL, cabeceras y cuerpo. Ctrl+R reproduce la siguiente respuesta grabada de la ruta. Los textos editados no se interpretan. |
| `entropia models` | C cambia el modelo de comparación. A selecciona el examen adversarial perfecto de Sora. V pasa a la segunda versión con nuevas muestras y menor saturación. |
| `entropia pr` | Compara Quick, Standard, Deep y Forensic. Cada profundidad agrega verificaciones y hallazgos simulados. |
| `entropia entropy` | Enter alterna Personal y Team. Los indicadores describen espera, acoplamiento y reintentos del sistema. |
| `entropia doctor` | M recorre Diagnose, Repair y Recovery. Enter sobre una fila simula la acción. Recovery restaura la captura inicial en memoria. |
| `entropia guard` | W cambia la ventana temporal. Selecciona servicios con ↑ ↓ y compara la latencia p95 con el registro de incidentes y despliegues. |
| `entropia atelier` | Explora los controles, sus estados y su comportamiento con distintas dimensiones. |

[Model Evaluator en Amber](docs/models.png) · [Entropy Meter en Crystal](docs/entropy.png) · [Atelier en Vacuum](docs/atelier.png)

## Atelier y desarrollo

Usa **↑ ↓** en la lista de componentes. **V** cambia la muestra entre A, B y C. **S** recorre enabled, disabled, focused, warning, error y loading. **D** alterna una o dos instancias y **W** reduce el ancho al 75 % o al 50 %. Prueba también a cambiar el tamaño de la terminal. Los selectores de la muestra se pueden manejar con Tab, flechas y ratón.

- `entropia/registry.py` declara categorías, nombres, identificadores y módulos de carga diferida. Para añadir un instrumento, registra su ficha y crea una clase `Instrument` derivada de `InstrumentScreen` en el módulo asociado.
- `entropia/ui/foundations/` reúne las paletas semánticas y los iconos. `ui/components/` contiene controles, navegación e instrumentación. `ui/patterns/` comparte navegación, foco y barras. `ui/styles/` contiene TCSS.
- `entropia/screens/` implementa el portal, el catálogo y Atelier. Para mostrar otro widget, añade su clase a `COMPONENTS` y su fábrica a `specimen` en `screens/atelier.py`.
- `entropia/instruments/` contiene un módulo por instrumento. Los datos reproducibles están separados en `entropia/fixtures/`.

Textual gestiona pantallas, eventos y estilos. Rich compone texto multicelda y colores. Las gráficas se trazan sobre una cuadrícula de 2×4 puntos por celda y los iconos usan medios bloques. Las capturas del README solo sirven para documentar la interfaz.

## Pruebas

Con el entorno virtual activo ejecuta

```bash
python -m pip install -e '.[test]'
python -m pytest -q
```

Las pruebas usan `App.run_test()` y Pilot de Textual para verificar navegación, ratón, composición, redimensionamiento, temas, estado de sesión y acciones simuladas.

[Licencia MIT](LICENSE)
