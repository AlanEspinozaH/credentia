# E07-D1 · Puente del Olvido

Prueba gráfica independiente sobre `v0.7.0-alpha.3` (`f551ef6`). La demo usa un mundo aislado para leer la caja y el estado físico de `GATE`. Los apoyos y el marcador se controlan desde el teclado para reproducir cada transición. El juego principal conserva su puente actual. El fondo neutro es provisional.

## Ejecutar

Desde la raíz de Credentia, en PowerShell:

```powershell
.\.venv\Scripts\python.exe -m experiments.bridge_preview
```

| Control | Acción |
| --- | --- |
| **0–5** | Fijar el total de apoyos de P1 en la preview |
| **Espacio** | Poner el marcador sobre el puente transitable o retirarlo |
| **↑ / ↓** | Aumentar o reducir el período orbital en 1 s, entre 2 y 60 s |
| **P** | Pausar o reanudar la animación |
| **R** | Reiniciar apoyos, ocupación y animación, y restaurar el período inicial |
| **Esc** | Salir |

Para reproducir el cierre diferido, pulsa **3**, espera al ensamblaje, pulsa **Espacio** y baja a **2**. La estructura permanece unida y el estado cambia a «Cierre diferido · transitable». Pulsa **Espacio** de nuevo para despejar el paso. El tablero se rompe visualmente en ese instante y las piedras regresan a sus órbitas.

## Material y movimiento

- Los tres ladrillos de 36 × 14 se generan a partir de polígonos y trazos de un píxel. Comparten una cara superior clara, un lateral oscuro y una base en sombra. A tiene un desgaste leve, B una arista mellada y una grieta corta, y C fracturas más marcadas. B queda provisionalmente seleccionado por el volumen y la lectura de su silueta a 1×. La cámara ampliada usa vecino más cercano a 2× y la lámina de muestras compara 1× con 3×.
- Las ocho piedras recorren elipses con posiciones `(cx + rx cos(θ), cy + ry sin(θ))`. La fase avanza con `dt` y la velocidad angular efectiva es `τ / período`, en rad/s. Las flechas ajustan el período de la sesión sin reiniciar la fase ni escribir en el archivo. El período y la velocidad efectiva aparecen en la cabecera. Los ladrillos conservan su orientación mientras orbitan.
- El progreso de ensamblaje recorre `[0, 1]`. La posición interpola entre la elipse y la fila asignada mediante `u²(3 − 2u)`. Al perder el acceso efectivo, el progreso retrocede desde su valor actual a la velocidad de desensamblaje. Con el tablero asentado, pasar de tres a cuatro o cinco apoyos conserva las mismas posiciones.
- El estado físico de `GATE` determina si se dibuja un tablero continuo de 36 × 88. Desde el primer fotograma transitable hay una base debajo de las piedras. Al bloquearse se abre una franja de vacío que separa ambos lados durante la retirada. El borde turquesa indica tránsito con consenso y el dorado indica tránsito en cierre diferido.

Las tres imágenes se examinaron como referencias visuales. El material de esta prueba toma de R03 el prisma largo, la cara erosionada y el contraste entre caras. R01 queda como referencia de escala y piedra para el Portal, y R02 como referencia del cielo astral. Ningún PNG de referencia se usa como recurso en el render.

## Ajustes manuales

Las constantes están al inicio de [game/bridge.py](../game/bridge.py#L10).

| Constante | Valor inicial | Unidad y efecto |
| --- | --- | --- |
| `ORBIT_PERIOD` | 12,0 | Segundos por vuelta. Aumentarlo ralentiza la órbita. Reducirlo la acelera. |
| `ORBIT_DIRECTION` | 1 | Sin unidad. `1` gira en sentido horario y `-1` en antihorario. |
| `ASSEMBLY_DURATION` | 1,0 | Segundos para ensamblar las piezas desde la órbita. Un valor mayor hace más lenta la llegada. |
| `DISASSEMBLY_DURATION` | 1,2 | Segundos para volver a la órbita desde el tablero completo. Un valor menor acelera la retirada. |
| `CONTRACTION_DURATION` | 0,8 | Segundos para alcanzar el radio del nuevo estado de apoyos. Un valor mayor hace más gradual la contracción o la expansión. |
| `ORBIT_SCALE` | 1,0 / 0,86 / 0,72 | Multiplicadores sin unidad para cero, uno y dos apoyos. Un valor menor acerca la elipse al centro. |
| `MIN_ORBIT_PERIOD` / `MAX_ORBIT_PERIOD` | 2,0 / 60,0 | Segundos por vuelta. Acotan el período inicial y el ajuste con las flechas. |

Usa duraciones positivas. Los tiempos de ensamblaje y retirada describen el recorrido completo. Desde un punto intermedio, la transición tarda solo la fracción restante.

## Evidencias y alcance

Las capturas del preview, la comparación de materiales y la secuencia GIF se guardan localmente en `.pytest_cache/credentia-e07d1/`. El GIF se generó con FFmpeg como herramienta de captura disponible en el equipo. La preview se ejecuta con Pygame y las dependencias existentes. La inspección de las capturas es una comprobación visual técnica. La elección artística queda pendiente de revisión por el autor.
