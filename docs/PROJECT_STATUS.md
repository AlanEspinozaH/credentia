# Estado del proyecto

E03 tiene tres zonas, dos proposiciones y cinco NPCs en un recinto cenital de 960 × 540. P1 abre el paso a la zona intermedia y P2 estabiliza la pasarela a la zona final. Ambos consensos deben seguir vigentes al llegar a la salida. El reloj global dura 270 segundos y continúa durante el diálogo y al cambiar de zona.

| Parte | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada |
| `game/beliefs.py` | Creencias independientes y recuento de identificadores por proposición |
| `game/player.py` | Posición, cajas de colisión y movimiento por eje |
| `game/persuasion.py` | Persuasión, justificación de B y dos recuerdos de E sin Pygame |
| `game/world.py` | Zonas, proximidad, tema de diálogo, estados físicos y reloj |
| `game/prototype.py` | Entrada de Pygame, presentación e interpolaciones independientes |
| `tests/test_e01.py` | Regresiones de consenso, movimiento, colisiones y resultado |
| `tests/test_e02.py` | Persuasión, memoria, recorridos de P1 y reinicio |
| `tests/test_e03.py` | Ambos consensos, revisión de B y simulaciones completas |

## Controles y rutas

WASD o flechas mueven al jugador. **E** interactúa, **Tab** cambia el tema dentro del panel y **1–4** eligen una acción. **Esc** cierra el panel o la ventana, **F3** muestra el radio de E y **R** reinicia.

Las dos simulaciones empiezan con A, B y E en P1, y exploran el plano, los soportes y la prueba de carga. La primera muestra el plano, pierde P1 y lo recupera con D. La segunda describe primero las marcas del umbral a B en P1, de modo que el examen del plano conserva su apoyo. Las secuencias completas están en el [README](../README.md#rutas-comprobadas).

## Verificación

- **Reglas y regresiones.** Pasaron las 29 pruebas de E02 antes de los cambios, 36 al verificar la fase A y 45 al finalizar. `compileall` terminó correctamente. Las pruebas de E01 y E02 indican ahora la proposición explícitamente. La victoria de E01 necesita ambos consensos y los recorridos de E02 comprueban la llegada a la nueva zona intermedia.
- **Simulaciones de partidas.** Las dos estrategias cruzaron el paso y la pasarela y llegaron físicamente a la salida antes del límite simulado. Se comprobó que el mecanismo sigue accesible tras la revisión de B y que D puede recuperar su apoyo desde la boca intermedia si retiró su respaldo mientras el jugador ocupaba el paso.
- **Comprobación gráfica.** La ventana nativa de Windows presentó 29 fotogramas a 960 × 540. Se verificaron el panel, el cambio de tema, una acción numérica, F3, ambas interpolaciones, el reinicio y el cierre.

## Limitaciones y próximo paso

La observación se basa exclusivamente en distancia. La resolución por ejes puede alterar la trayectoria diagonal cerca de esquinas con fotogramas muy largos. Las rutas diseñadas tienen verificaciones de recuperación específicas.

Queda pendiente probar con jugadores si descubren la justificación independiente, entienden por qué B revisa P1 y distinguen un cierre pendiente de un consenso vigente. La hipótesis de que esa decisión mejora la partida sigue abierta.
