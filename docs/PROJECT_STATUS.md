# Estado de la entrega

La rama `release/final-submission` parte de `d85b8dc`, que integra la banda sonora sobre la versión E07 completa. Credentia incluye cuatro fichas introductorias, dos creencias independientes, diálogo, diario, retirada de apoyos, victoria y derrota. El [README](../README.md) reúne instalación, controles y rutas. El [diseño del juego](GAME_DESIGN.md) documenta la persuasión, el consenso y el cierre seguro.

## Arquitectura

| Componentes | Responsabilidad |
| --- | --- |
| `main.py`, `game/prototype.py` | Punto de entrada, bucle de Pygame, entrada y presentación de la partida |
| `game/world.py`, `game/beliefs.py`, `game/persuasion.py`, `game/player.py` | Estado, reloj monotónico, creencias, memoria, movimiento y colisiones sin depender de Pygame |
| `game/display.py` | Lienzo de 960 × 540, ajuste a 16:9 y pantalla completa de escritorio |
| `game/scenery.py`, `game/ruins.py`, `game/characters.py` | Diorama precalculado, primitivas compartidas, máquina, sprites y profundidad |
| `game/bridge.py`, `game/seal.py`, `game/portal.py` | Representación del estado físico de los pasos y de la disponibilidad del Portal |
| `game/introduction.py`, `game/introduction_art.py` | Fichas introductorias y recursos procedurales compartidos con la vista experimental |
| `game/feedback.py`, `game/sound.py` | Señales de apoyo, consenso, hallazgo y desenlace, síntesis de efectos y banda sonora |
| `tests/`, `experiments/` | Regresiones automatizadas y vistas aisladas para examinar las transiciones gráficas |

La vista lee el estado de `World` después de cada actualización. El paso aparece desde el primer fotograma transitable y permanece durante un cierre diferido. `Scenery` aporta terreno y primer plano. Los recortes de los muros de P1 ocultan los ladrillos orbitales detrás de sus caras. El [documento de gráficos](GRAPHICS.md) recoge el orden de composición, las transformaciones y sus fundamentos matemáticos.

`pygame.mixer.music` reproduce la pista una vez. El mezclador solicita estéreo a 44,1 kHz y distribuye las muestras de cada efecto en ambos canales. El inicio y el reinicio coinciden con el reloj de la partida, y el tiempo de `World` gobierna el fundido de victoria de 1,5 s. El silencio deja avanzar la pista a volumen cero. La duración medida con `ffprobe` fue de 269,73 s.

## Créditos y recursos

- **AlanEspinozaH** desarrolló las estructuras dinámicas del Puente orbital, el Sello y el Portal. **Maurizio Berdiales** aportó el diorama de E07-C, sus texturas y profundidad, los altares, el santuario, las etiquetas de contraste y los indicadores compactos. La integración de ambas contribuciones quedó en `15a2d28`, con `5ca1206` y `787f159` como padres.
- Los gráficos del juego y los efectos sonoros se generan en código. Las [referencias artísticas](ART_DIRECTION.md) se consultaron para orientar el diseño y permanecen fuera de los recursos distribuidos. Sus licencias no se verificaron. La introducción usa Georgia cuando está disponible en el sistema y la fuente de respaldo de Pygame en su ausencia. El repositorio no incluye archivos de fuentes.
- La banda sonora `game/assets/audio/audio-credentia.mp3` se editó manualmente en Audacity. El archivo carece de metadatos de atribución y el historial consultado identifica el commit de integración, sin identificar las pistas de origen. Antes de distribuir la entrega, falta registrar por cada pista su título, autoría, fuente y licencia o permiso aplicable a la edición y distribución, así como confirmar el crédito de edición de la mezcla.
- [Pygame 2.6.1](https://pypi.org/project/pygame/2.6.1/) declara LGPL y [Pytest 9.2.0](https://pypi.org/project/pytest/9.2.0/) declara MIT. Las dependencias se instalan por separado con `pip`. El repositorio no contiene una licencia general para el código y los recursos propios.
- FFmpeg se utilizó para generar evidencia audiovisual de las pruebas gráficas y `ffprobe` para inspeccionar el MP3. Codex asistió en la integración de audio y en la revisión de entrega. La ejecución del juego no requiere ninguno de ellos.

## Verificación

El checkpoint `d85b8dc` registró **156 pruebas aprobadas**, `compileall` y `git diff --check` satisfactorios. Con SDL virtual y el MP3 real se comprobaron la carga desde otro directorio, el avance en silencio, el reinicio y la parada.

La auditoría de entrega mantuvo las **156 pruebas aprobadas** al usar permisos heredados en el directorio temporal. La ejecución directa registró 155 aprobadas y un error de permisos al preparar `tmp_path`. Pasaron `compileall` y `git diff --check`. En una exportación limpia de Git se instalaron las dependencias en un entorno nuevo a partir de las distribuciones de PyPI. Con SDL virtual se comprobaron la introducción, el inicio con música y la salida.

| Etapa | Resultados registrados |
| --- | --- |
| E06 y revisiones | 66, 67, 70 y 76 pruebas. El autor completó E06 en 81 s y señaló dificultades para distinguir las creencias y leer algunas etiquetas. |
| E07-A y E07-B | 84 y 96 pruebas. Se revisaron señales de apoyo, consenso y hallazgo y se reprodujeron los cinco efectos sintetizados. |
| E07-B-R y E07-B-R2 | 107 y 111 pruebas. Se comprobó la ventana nativa a 960 × 540, 1280 × 720 y 1366 × 768, la restauración con F11 y la conservación del estado de partida. La resolución 1920 × 1080 se comprobó mediante pruebas automatizadas. |
| E07-D1 y E07-D2 | 118 y 126 pruebas. Una partida guionada mostró ensamblaje, cruce y cierre diferido. [Puente orbital](E07_D1_BRIDGE.md) |
| E07-D4, E07-E e integración | 141, 145 y 147 pruebas. Las capturas guionadas mostraron las transiciones de las estructuras, los dos consensos y la victoria. [Composición gráfica](GRAPHICS.md#composición-final-de-e07-c-con-las-estructuras) |
| E07-F1 y E07-F2 | 150 pruebas con la vista experimental y 151 tras integrar la introducción y el refinamiento del Sello. El cambio del Sello afectó la ficha 3. Las fichas 1, 2 y 4 coincidieron píxel a píxel con la fase fijada. [Introducción narrativa](E07_F1_INTRODUCTION.md) |

Las capturas versionadas de E07-C están en [`docs/screenshots/`](screenshots/). Las capturas, hojas comparativas y vídeos de otras iteraciones se generaron como evidencia local en `.pytest_cache/`. Las ejecuciones completas que encontraron errores de permisos de Windows en `tmp_path` usaron un directorio temporal con permisos heredados.

Para la entrega quedan pendientes los créditos y permisos de la banda sonora y una partida en el equipo de exposición para comprobar la legibilidad y la mezcla, incluido el fundido y el sonido de victoria.
