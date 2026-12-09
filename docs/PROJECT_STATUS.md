# Estado del proyecto

E04 conserva las tres zonas, dos proposiciones, cinco NPCs y 270 segundos de E03. P1 abre el paso hacia la zona intermedia y P2 estabiliza la pasarela a la zona final. Ambos consensos deben seguir vigentes al llegar a la salida. E puede observar un cruce completo del paso tras recibir una invitación y usar ese recuerdo para aceptar P1 al conversar.

| Parte | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada |
| `game/beliefs.py` | Creencias independientes y recuento de identificadores por proposición |
| `game/player.py` | Posición, cajas de colisión y movimiento por eje |
| `game/persuasion.py` | Persuasión, justificación de B y recuerdos de E sin Pygame |
| `game/world.py` | Zonas, proximidad, cruces, estados físicos y reloj |
| `game/prototype.py` | Entrada de Pygame, presentación e interpolaciones independientes |
| `tests/test_e01.py` | Regresiones de consenso, movimiento, colisiones y resultado |
| `tests/test_e02.py` | Persuasión, memoria, recorridos de P1 y reinicio |
| `tests/test_e03.py` | Ambos consensos, revisión de B y simulaciones completas |
| `tests/test_e04.py` | Cruces válidos e interrumpidos, memoria de E y dos variantes de la nueva ruta |

## Controles y rutas

WASD o flechas mueven al jugador. **E** interactúa, **Tab** cambia el tema dentro del panel y **1–4** eligen una acción. **Esc** cierra el panel o la ventana, **F3** muestra el radio de E y **R** reinicia.

La ruta nueva abre P1 con A, B y D. El jugador invita a E a observar y cruza el paso completo con el consenso vigente. Conversar con E antes de mostrar el plano a B mantiene P1 con A, D y E. Conversar después permite recuperar P1 si la revisión de B cerró el paso. Ambas variantes y las rutas de E03 están en el [README](../README.md#rutas-comprobadas).

## Verificación

- **Reglas y regresiones.** Pasaron las 45 pruebas de la rama antes de editar y las 55 al finalizar. `compileall` terminó correctamente.
- **Simulaciones de partidas.** Las dos variantes de E04 y las dos rutas completas de E03 llegan a la salida antes del límite simulado. Se comprobó también que un cruce con cierre diferido no deja recuerdo.
- **Comprobación gráfica.** La ventana nativa de Windows presentó 150 fotogramas a 960 × 540. Con P1 preparado y entradas simuladas se verificaron la invitación, el paso, el aviso con F3 apagado, la conversación posterior y el reinicio.

## Limitaciones y próximo paso

La observación dirigida de E se aplica a una sola abertura fija. El fragmento y la demostración de carga conservan su regla de distancia. La resolución por ejes puede alterar la trayectoria diagonal cerca de esquinas con fotogramas muy largos.

En E03 se observó que el jugador tardó en asociar P1 con su obstáculo y que la instrucción de **Tab** no era suficientemente clara. Una futura mejora de interfaz puede nombrar el paso y la pasarela junto al control y sobre el mapa. Queda pendiente una partida con jugadores para comprobar si descubren la invitación a E y entienden cómo su observación sostiene el consenso.
