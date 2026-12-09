# Estado del proyecto

E01 tiene un recinto cenital de 960 × 540, cinco NPCs, un paso que depende del consenso, una salida y un límite de 180 segundos.

| Parte | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada |
| `game/beliefs.py` | Estados y recuento por identificador |
| `game/player.py` | Posición, cajas de colisión y movimiento por eje |
| `game/world.py` | Consenso, interacciones, barrera, reloj y resultado |
| `game/prototype.py` | Entrada de Pygame, bucle limitado a 60 FPS y presentación |
| `tests/test_e01.py` | Pruebas de las reglas, el movimiento y el reloj |

El desplazamiento se calcula a partir de la dirección, la velocidad y el delta de tiempo. La normalización mantiene la misma velocidad para las direcciones cardinales y diagonales. Las colisiones recortan el recorrido en la primera cara sólida de cada eje. El tiempo de la partida usa un reloj monotónico inyectable.

## Verificación

- Pytest ejecutó 19 casos sobre el núcleo de E01 con `python -m pytest -q tests`. `compileall` terminó correctamente.
- La prueba de arranque en Windows abrió la ventana de 960 × 540 y presentó seis fotogramas. Con eventos simulados de **E**, **R** y **Esc** se comprobó el cambio de creencias, el cierre diferido, el reinicio y el cierre de Pygame.
- Queda pendiente una revisión visual y una partida manual para comprobar legibilidad, controles y comprensión de la relación entre creencias y barrera. Ante fotogramas muy largos, el orden de resolución de ejes puede alterar la trayectoria diagonal cerca de una esquina.

## Siguiente experimento propuesto

Observar a una persona jugando sin explicación previa y registrar si identifica qué abre el paso y por qué se cierra. Con esa observación, ajustar una señal visual o un texto de ayuda antes de ensayar variantes de persuasión.
