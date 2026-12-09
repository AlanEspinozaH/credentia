# Estado del proyecto

E07-A incorpora retroalimentación audiovisual a **Credentia — El umbral de las certezas**. Los apoyos, los consensos y los descubrimientos se destacan al cambiar efectivamente. La geometría, los 270 segundos, las cuatro fichas y las reglas de consenso y cierre seguro se conservan.

| Parte | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada |
| `game/beliefs.py` | Creencias independientes y recuento de identificadores por proposición |
| `game/player.py` | Posición, cajas de colisión y movimiento por eje |
| `game/persuasion.py` | Persuasión, justificación de B y recuerdos de E sin Pygame |
| `game/world.py` | Reglas del mundo, selección de tema, confirmación de retirada y diario |
| `game/ruins.py` | Dibujo procedural de ruinas, puente levadizo, portón, portal y máquina ancestral |
| `game/introduction.py` | Ilustraciones procedurales de las cuatro fichas |
| `game/prototype.py` | Navegación, HUD, diálogo, diario, interpolaciones y desenlace |
| `game/feedback.py` | Pulsos, halos, partículas, etiquetas y resaltado temporal |
| `game/sound.py` | Síntesis de campanillas, prioridad de reproducción y silencio |
| `tests/test_e01.py` | Regresiones de consenso, movimiento, colisiones y resultado |
| `tests/test_e02.py` | Persuasión, memoria, recorridos de P1 y reinicio |
| `tests/test_e03.py` | Ambos consensos, revisión de B y simulaciones completas |
| `tests/test_e04.py` | Cruces válidos e interrumpidos, memoria de E y dos variantes de la nueva ruta |
| `tests/test_e05.py` | Bloqueo reversible, persistencia y partidas de anticipación, recuperación y autorrefuerzo |
| `tests/test_e06.py` | Inicio del reloj, pestañas, diario, reinicio y transiciones de pantalla |
| `tests/test_e07.py` | Cambios efectivos, expiración, reinicio, audio y arranque sin dispositivo |

## Controles y rutas

**Enter** o **Espacio** avanza o comienza desde la última ficha. La flecha izquierda retrocede y **S** omite la introducción. WASD o flechas mueven al jugador. **E** interactúa, **Tab** alterna «Bajar el puente» y «Abrir el portón» y **1–4** eligen una acción. **Enter** confirma la retirada de un apoyo y **Esc** la cancela. **J** consulta el diario. **M** silencia o reactiva los efectos. **F3** muestra el radio del testigo y **R** reinicia en el recinto. El reloj sigue corriendo durante los diálogos, el diario y la confirmación.

La primera recogida del plano selecciona Portón. Los cambios manuales persisten entre conversaciones. Las rutas de revisión de E03, autorrefuerzo de E04 y anticipación y recuperación de E05 siguen siendo alcanzables. Las secuencias actualizadas están en el [README](../README.md#rutas-comprobadas).

## Verificación

- **Reglas y regresiones.** Pasaron 62 pruebas antes de editar y 66 al finalizar. `compileall` terminó correctamente. Se adaptó el ayudante de diálogo de E02 para cambiar a la pestaña solicitada cuando difiere de la activa. Las simulaciones siguen llegando a la salida mediante las operaciones del mundo.
- **Interfaz automatizada.** Con entradas simuladas y vídeo virtual de SDL se verificaron el menú sin reloj activo, el inicio, Tab, el diario, la derrota, el reinicio y la victoria. La prueba prepara la llegada para comprobar el desenlace.
- **Comprobación gráfica.** El controlador nativo de Windows dibujó menú, mapa, panel de diálogo, diario y victoria a 960 × 540. Se revisó una captura de la presentación.

**E06-R.** El autor completó E06 en 81 segundos y señaló dificultades para distinguir las creencias y leer algunas etiquetas. La revisión explica Tab en el menú, las pestañas y el aviso del plano, y recupera los indicadores individuales en el mapa. Pasaron 67 pruebas y `compileall`. Una prueba mide los rótulos con la fuente real. La revisión gráfica en Windows a 960 × 540 cubrió el menú, ambas pestañas y el escenario tras recoger el plano, con la máquina bloqueada y la demostración registrada.

**E06-R2.** Pasaron las 70 pruebas y `compileall`. Las pruebas abarcan el avance, el retroceso y la omisión de fichas, el inicio del reloj, el reinicio directo y la representación de obstáculos cuando una interpolación está en curso. En Windows a 960 × 540 se revisaron las cuatro fichas, los obstáculos en ambos estados, el portal, el diálogo y el final de victoria. Las rutas de E03–E05 siguen cubiertas por sus simulaciones.

**E06-R3.** Pasaron las 76 pruebas y `compileall`. Se verificaron la cancelación, la confirmación del apoyo seleccionado, los cambios de 3 a 2 y de 4 a 3 apoyos, el vencimiento durante la confirmación y el reinicio. El ayudante de diálogo de E02 y una prueba de E01 confirman ahora la retirada antes de continuar, por lo que las rutas de E05 ejercitan el flujo actualizado. Se revisaron a 960 × 540 las fichas, los indicadores, el diario y los avisos de pérdida y conservación de consenso.

**E07-A.** Pasaron las 84 pruebas y `compileall`. La revisión en Windows a 960 × 540 cubrió el apoyo con diálogo abierto, el resplandor de un hallazgo, el consenso y la advertencia de cierre diferido. El mezclador local reprodujo las cinco señales sintetizadas y se verificó el silencio del canal. La suite también arranca el juego con un controlador de audio inválido y verifica que se siga dibujando la retroalimentación.

## Limitaciones y próximo paso

Queda pendiente una partida con jugadores para comprobar si los pulsos y los tonos ayudan a distinguir el apoyo individual del consenso, y si perciben la pérdida de consenso antes de un cierre diferido. También queda pendiente valorar el volumen y el timbre en el equipo de demostración.
