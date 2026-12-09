# Estado del proyecto

E05 conserva las tres zonas, dos proposiciones, cinco NPCs y 270 segundos. P1 abre el paso hacia la zona intermedia y bloquea la palanca del mecanismo de D hasta que se complete un cierre seguro. La demostración previa persiste. La pasarela de P2 y los recuerdos de E siguen sus reglas anteriores. Ambos consensos deben estar vigentes al llegar a la salida.

| Parte | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada |
| `game/beliefs.py` | Creencias independientes y recuento de identificadores por proposición |
| `game/player.py` | Posición, cajas de colisión y movimiento por eje |
| `game/persuasion.py` | Persuasión, justificación de B y recuerdos de E sin Pygame |
| `game/world.py` | Zonas, cruces, estados físicos y disponibilidad del mecanismo |
| `game/prototype.py` | Entrada de Pygame, presentación e interpolaciones independientes |
| `tests/test_e01.py` | Regresiones de consenso, movimiento, colisiones y resultado |
| `tests/test_e02.py` | Persuasión, memoria, recorridos de P1 y reinicio |
| `tests/test_e03.py` | Ambos consensos, revisión de B y simulaciones completas |
| `tests/test_e04.py` | Cruces válidos e interrumpidos, memoria de E y dos variantes de la nueva ruta |
| `tests/test_e05.py` | Bloqueo reversible, persistencia y partidas de anticipación, recuperación y autorrefuerzo |

## Controles y rutas

WASD o flechas mueven al jugador. **E** interactúa, **Tab** cambia el tema dentro del panel y **1–4** eligen una acción. **Esc** cierra el panel o la ventana, **F3** muestra el radio de E y **R** reinicia.

La partida de anticipación activa la palanca antes de abrir el paso y convence a D después del bloqueo. La de recuperación vuelve al recinto inicial, retira el apoyo de A, activa la palanca cuando se cierra el paso y recupera el consenso con D. El autorrefuerzo de E04 sigue permitiendo conservar P1 tras la revisión de B. La ruta de E03 con justificación independiente para B sigue ganando sin usar la palanca. Los controles y las secuencias exactas están en el [README](../README.md#rutas-comprobadas).

## Verificación

- **Reglas y regresiones.** Pasaron 55 pruebas antes de editar y 62 al finalizar. `compileall` terminó correctamente. Dos pruebas de E03 adelantan la activación a antes de P1, para conservar su propósito de comprobar un apoyo real de D y un reinicio con demostración registrada. La ruta de E03 que prescinde de la palanca ahora verifica expresamente esa condición.
- **Simulaciones de partidas.** Anticipación, recuperación y autorrefuerzo llegaron físicamente a la salida con movimiento, diálogos y reloj simulado. Se verificó también el bloqueo durante el cierre diferido y su liberación tras salir del paso. Las partidas anteriores conservaron sus resultados.
- **Comprobación gráfica.** La ventana nativa de Windows presentó 30 fotogramas a 960 × 540. Con estados preparados y entradas simuladas se comprobaron los rótulos, la pista, el aviso de bloqueo, la persistencia de la demostración y el reinicio.

## Limitaciones y próximo paso

El bloqueo afecta a la palanca y su interacción. La prueba de carga de P2 sigue operativa. La dificultad de la recuperación depende de que el jugador identifique qué apoyos retirar y regrese primero al recinto inicial.

Queda pendiente observar sin ayuda si las personas anticipan el bloqueo por la pista, comprenden cómo liberar la palanca o prefieren una ruta que prescinda de ella. Las simulaciones verifican que se puede ganar por esas rutas. El interés y la diversión de esas decisiones siguen pendientes de playtesting.
