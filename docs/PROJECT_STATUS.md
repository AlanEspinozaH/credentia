# Estado del proyecto

E02 conserva el recinto cenital de 960 × 540, cinco NPCs, la barrera reversible y una partida de 180 segundos. El experimento añade conversación, exploración, demostración y memoria social. Los cinco NPCs empiezan sin aceptar la proposición. B parte del rechazo y los demás de la duda.

| Parte | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada |
| `game/beliefs.py` | Estados y recuento por identificador |
| `game/player.py` | Posición, cajas de colisión y movimiento por eje |
| `game/persuasion.py` | Perfiles, respuestas y memoria de observación sin Pygame |
| `game/world.py` | Selección por proximidad, sesión de diálogo, consenso, barrera y reloj |
| `game/prototype.py` | Entrada de Pygame, bucle limitado a 60 FPS y presentación |
| `tests/test_e01.py` | Regresiones de consenso, movimiento, colisiones y resultado |
| `tests/test_e02.py` | Persuasión, memoria, recorridos ganadores y reinicio |

## Controles y reglas de E02

WASD o flechas mueven al jugador. **E** abre o cierra el panel del NPC cercano, recoge el fragmento o activa el mecanismo. **1–3** eligen una acción. **Esc** cierra el panel y, fuera de él, cierra la ventana. **F3** muestra u oculta el radio de E. **R** reinicia la partida. Durante el diálogo se detiene el movimiento y sigue corriendo el reloj monotónico.

- **A + B + E.** Comparar las guías con A, recoger el fragmento al noroeste, mostrárselo a B desde su lado este y conversar con E. En el lado oeste de B el jugador puede mostrar la misma pieza fuera del radio de E.
- **A + D + C.** Comparar las guías con A, activar el mecanismo al sur, mostrarle la señal a D y pedir a C el respaldo de A y D explícitamente.
- El mecanismo revela una señal hacia el paso. Tres apoyos distintos abren la barrera. Retirar un respaldo puede cerrarla, con cierre diferido si el jugador ocupa el paso. Cada convencimiento permanece hasta que se pide retirar ese respaldo.

E compara la distancia euclidiana entre su posición y el lugar desde donde se muestra el fragmento a B. Dentro de 125 píxeles guarda un único registro de la última presentación válida que presenció. La interfaz interpola el tamaño y la opacidad del pulso durante 2,5 segundos y compone el efecto por alfa. La barrera conserva la transición `smoothstep` de E01. Los elementos nuevos se dibujan con primitivas de Pygame.

## Verificación

- Pytest ejecutó 29 casos con `python -m pytest -q tests`. Las pruebas recorren ambas rutas hasta la salida e incluyen posiciones alcanzables dentro y fuera del radio de E. `compileall` terminó correctamente.
- Se adaptaron las pruebas de E01 que dependían del cambio cíclico. Las de proximidad ahora verifican a quién pertenece el panel y las de física preparan un consenso controlado. La suite de E02 comprueba el consenso y su pérdida mediante acciones de persuasión.
- La comprobación de Pygame abrió la ventana nativa de Windows y ejecutó movimiento WASD simulado, presentación desde ambos lados de B, diálogo con E, F3, reinicio y cierre.

## Limitaciones y próximo paso

La observación se basa exclusivamente en distancia. El fragmento, el mecanismo y los diálogos son provisionales. Con fotogramas muy largos, la resolución por ejes puede alterar la trayectoria diagonal cerca de esquinas.

Queda pendiente observar una partida sin explicación previa y registrar si la persona descubre desde dónde presentar el fragmento y cuándo pedir el respaldo a C.
