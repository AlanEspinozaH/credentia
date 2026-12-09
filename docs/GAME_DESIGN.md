# Reglas provisionales de E01

El jugador empieza a la izquierda de un muro que divide el escenario. La barrera en el centro controla el único paso a la salida, a la derecha. La partida dura hasta 180 segundos desde el inicio o el último reinicio.

| NPC | Creencia inicial |
| --- | --- |
| A y B | Acepta (`ACCEPT`) |
| C y D | Duda (`UNKNOWN`) |
| E | Rechaza (`REJECT`) |

- La proposición es «Existe un paso transitable». A 68 píxeles o menos del centro del NPC más próximo, una pulsación de **E** cambia su estado en el ciclo rechaza → duda → acepta → rechaza. En un empate se elige el primer identificador en orden alfabético. Los NPCs permanecen en su lugar y el jugador puede pasar por sus posiciones.
- Tres identificadores distintos en `ACCEPT` bastan para abrir la barrera. Si quedan menos de tres mientras el jugador ocupa el paso, la barrera sigue siendo transitable hasta que su cuerpo sale por completo. Si recupera el consenso antes de salir, el paso sigue abierto.
- El cruce se registra cuando el jugador queda completamente a la derecha del paso. Al tocar la zona de salida después de cruzar, gana si el reloj todavía marca tiempo disponible. Si la llegada coincide con los 180 segundos, prevalece la derrota.
- Al terminar, la partida y su temporizador quedan congelados. **R** reinicia las posiciones, las creencias, la barrera, el cruce, el resultado y el temporizador. **Esc** cierra la ventana en cualquier momento.
