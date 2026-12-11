# Estado del proyecto

## Banda sonora principal

`SoundFeedback` carga el MP3 local con `pygame.mixer.music`. El mezclador solicita estéreo a 44,1 kHz para conservar los dos canales de la pista. Los efectos de E07-A mantienen sus muestras, duplicadas en ambos canales con esa configuración. El reloj de `World` marca el inicio y el reinicio de la reproducción y gobierna el fundido de victoria de 1,5 s. El silencio baja el volumen a cero y deja avanzar el audio. El archivo dura aproximadamente 269,73 s según `ffprobe`, frente a los 270 s del temporizador.

Pasaron 156 pruebas con un directorio temporal de permisos heredados, además de `compileall` y `git diff --check`. Con SDL virtual y el MP3 real se comprobó la carga desde otro directorio, el avance en silencio, el reinicio y la parada. Queda pendiente escuchar la mezcla, el fundido y el sonido de victoria en el equipo de exposición, y documentar las fuentes, los créditos y las licencias o permisos de la música.

## E07-F2 · Refinamiento final del Sello

La iteración parte de `0b808d3` en `integration/e07-complete`, en coincidencia con la referencia local de seguimiento. `SealView` incorpora un medallón ceremonial más ancho, hojas de sillería biselada y tres glifos sobre el dintel. El corredor abierto y el cierre diferido mantienen su lectura y su sincronización con P2. La ficha 3 hereda los nuevos recursos y las fichas 1, 2 y 4 coinciden píxel a píxel con las anteriores.

Pasaron 12 pruebas específicas y de integración, y 151 en la suite completa. Las comparaciones a tamaño real, a 3×, dentro de la partida y en Dos obstáculos están en `.pytest_cache/credentia-e07f2/`. Se revisaron con SDL virtual. Queda pendiente la validación visual del autor durante una partida en el equipo de exposición. [Técnicas gráficas](GRAPHICS.md)

## E07-F1 · Introducción narrativa

La fase A partió de `15a2d28` en `integration/e07-complete`. Pasaron 147 pruebas en la base y 150 con la preview. Sus ocho capturas se guardaron en `.pytest_cache/credentia-e07f1/`.

La fase B integra la elección del autor en `main.py`. El despertar presenta **Santuario distante**. El mural conserva su animación procedural de 7,2 s. Dos obstáculos mantiene la comparación de Puente y Sello. Cómo intervenir se comprobó píxel a píxel con la ficha anterior. La alternativa **La falla suspendida** sigue en la preview. [Propuestas, referencias y ejecución](E07_F1_INTRODUCTION.md)

Pasaron 150 pruebas al comenzar la fase B y 151 al terminar. Las cuatro capturas de producción y el MP4 de un ciclo del mural están en `.pytest_cache/credentia-e07f1b/`. Se comprobó la navegación en ventana nativa y la restauración con F11. Queda pendiente una prueba de lectura y comprensión con jugadores.

## Integración conjunta E07-C, E07-D y E07-E

| Referencia al iniciar | Commit y procedencia |
| --- | --- |
| `integration/e07-complete` y `experiment/e07-seal-portal` | `5ca1206`, checkpoint de Alan con el Sello, el Portal y sus pruebas y previews. |
| `integration/e07` | `f10fb63`, integración del Puente orbital de Alan. Incluye la base de E07-C de `0f49b1f` mediante `8e4d77e`. |
| `origin/collab/maurizio-scenery` | `787f159`, con el diorama, las etiquetas de contraste de `2f77a0a` y los indicadores compactos restaurados por Maurizio. |

La integración quedó publicada en `15a2d28`, con `5ca1206` y `787f159` como padres. El conflicto histórico de `game/prototype.py` se resolvió combinando el escenario de Maurizio y las estructuras dinámicas de Alan. Las tres capturas de E07-C se incorporaron en ese merge.

`View` utiliza el diorama de Maurizio en la introducción y en la partida, junto con las tres estructuras de Alan y su sincronización con `World`. Las etiquetas oscuras acompañan los altares, y los indicadores compactos conservan A–E y ambas proposiciones. Se reutiliza el dibujo de la máquina de `Ruins` y su conexión con P1. El Puente orbital reaplica los recortes de muro de `Scenery.terrain`. Las caras de esos muros 2.5D caben en los rectángulos existentes. [Composición gráfica](GRAPHICS.md)

`tests/test_e06.py`, `PROJECT_STATUS.md`, `GRAPHICS.md` y `DESIGN_JOURNAL.md` llegaron sin conflictos abiertos. La prueba del bucle de E06 conserva la comprobación del Puente y ahora verifica el Sello y el Portal durante el reinicio, la derrota y la victoria. La prueba de oclusión usa píxeles del terreno activo. Las dos pruebas nuevas de E07-C cubren la convivencia de las estructuras, la reutilización de superficies y la separación del primer plano y la interfaz.

## Estado local al iniciar E07-D4 y E07-E

| Dato | Valor |
| --- | --- |
| Rama activa y HEAD | `integration/e07` · `f10fb63554554bc4198ef3b7e7f1b64c69dd6d34` |
| Referencia local de seguimiento | `origin/integration/e07` apunta a `f10fb63` |
| Árbol de trabajo inicial | Git no reportó cambios y avisó de dos directorios de caché de Pytest sin permiso de lectura. |
| Escenario E07-C | `game/scenery.py` llegó en el merge `8e4d77e`. La partida en `View` usa `Ruins.terrain`. |

La edición se conserva en la rama activa, según la restricción de Git de esta iteración. `experiment/e07-seal-portal` era la rama propuesta.

## Histórico al iniciar E07-D2

| Dato | Valor |
| --- | --- |
| Rama | `experiment/e06-narrative` |
| Rama prevista | `integration/e07-graphics`, ausente en las referencias locales consultadas |
| Commit base y HEAD | `b7decb8` · `feat: add configurable orbital bridge animation preview` |
| Checkpoint anterior | `v0.7.0-alpha.3` apunta a `f551ef6`, el padre de `b7decb8` |
| Referencia de seguimiento | `origin/experiment/e06-narrative` coincidía con HEAD en las referencias locales |
| Árbol de trabajo | `git status --short` sin cambios reportados. Git avisó de dos directorios de caché de Pytest sin permiso de lectura. |

## Funcionalidades implementadas

E07-A incorpora retroalimentación audiovisual a **Credentia — El umbral de las certezas**. Hay señales para apoyos nuevos o perdidos, consensos y primeros descubrimientos, y un sonido de victoria. Los efectos siguen visibles durante el diálogo, y el aviso de pérdida distingue el cierre inmediato del diferido. Las señales visuales funcionan cuando el audio está silenciado o el dispositivo no está disponible.

El prototipo incluye las cuatro fichas introductorias, creencias independientes para el Puente y el Portón, un diario y la confirmación de retirada de apoyos. Los [controles y rutas comprobadas](../README.md) están en el README. Las [reglas y las condiciones de persuasión](GAME_DESIGN.md) se detallan en el documento de diseño.

E07-B incorpora seis sprites procedurales, marcha direccional del Viajero del Velo y sombras de contacto. La animación responde al desplazamiento efectivo. El orden de profundidad se aplica a los personajes y conserva los indicadores y la retroalimentación de E07-A. Los fundamentos, dimensiones y diseños se detallan en la [documentación gráfica](GRAPHICS.md).

E07-B-R presenta toda la escena lógica de 960 × 540 en una ventana redimensionable. El escalado por vecino más cercano mantiene 16:9, centra el lienzo y da prioridad a una escala entera cuando reduce como máximo un 5 % el tamaño disponible. F11 usa pantalla completa de escritorio con la misma ventana de SDL, que conserva el tamaño y la maximización previos.

E07-B-R2 da prioridad al objetivo, los apoyos y el reloj. Los contadores del Puente y el Portón muestran tres segmentos para el umbral, el total de apoyos y el estado físico por separado. Los personajes se dibujan a 40 × 40 a partir de los rásteres originales de 32 × 32. Sus letras y sus dos creencias quedan visibles. El nombre completo y la acción con E aparecen al acercarse a un personaje u objeto. Las instrucciones de F11 y el estado del audio se consultan en la introducción y el diario.

E07-D1, publicado en `b7decb8`, proporciona la preview orbital independiente. E07-D2 quedó integrado en `f10fb63` sobre el escenario de `v0.7.0-alpha.3`. La vista recibe los apoyos reales de P1 y el estado de `GATE` después de actualizar el mundo. El tablero continuo aparece en el primer fotograma transitable y permanece durante el cierre diferido. La máquina conserva su palanca, el indicador de disponibilidad y el registro de la señal. [Puente orbital](E07_D1_BRIDGE.md)

E07-D4 integra tres glifos que cuentan hasta el umbral, un núcleo grabado y dos hojas de piedra para el Sello P2. El paso visual responde de inmediato a `bridge_solid`. El cierre diferido conserva el carril y presenta bordes ámbar discontinuos. E07-E integra el espejo elíptico del Portal del Velo, con reflejo latente y ondas turquesa cuando ambos consensos están vigentes. Las dos previews permiten reproducir las transiciones. [Dirección artística](ART_DIRECTION.md) · [Técnicas gráficas](GRAPHICS.md)

E07-C está activo en `View` y conserva su preview independiente. Maurizio aporta el terreno, los abismos, los caminos, los muros, los altares y el santuario. El anillo y el rombo exteriores conservan su luz ambiental. El rombo turquesa del espejo interior y su rótulo distinguen el Portal activo.

| Parte | Responsabilidad |
| --- | --- |
| `main.py` | Punto de entrada |
| `game/beliefs.py` | Creencias independientes y recuento de identificadores por proposición |
| `game/player.py` | Posición, cajas de colisión y movimiento por eje |
| `game/persuasion.py` | Persuasión, justificación de B y recuerdos de E sin Pygame |
| `game/world.py` | Reglas del mundo, selección de tema, confirmación de retirada y diario |
| `game/ruins.py` | Máquina ancestral, primitivas compartidas y dibujo histórico de las estructuras para la preview de E07-C |
| `game/bridge.py` | Ladrillos orbitales, ensamblaje y representación del estado físico del Puente P1 |
| `game/seal.py` | Sillería, glifos y representación del estado físico del Sello P2 |
| `game/portal.py` | Marco ceremonial, espejo enmascarado y señal de ambos consensos |
| `game/scenery.py` | Terreno y primer plano activos de E07-C y su preview independiente |
| `game/introduction.py` y `game/introduction_art.py` | Composición y recursos procedurales de la introducción, compartidos con la preview |
| `game/prototype.py` | Navegación, HUD, diálogo, diario, interpolaciones y desenlace |
| `game/display.py` | Lienzo lógico, ventana SDL, ajuste a 16:9 y conversión de coordenadas |
| `game/feedback.py` | Pulsos, halos, partículas, etiquetas y resaltado temporal |
| `game/sound.py` | Banda sonora, síntesis de campanillas, prioridad de efectos y silencio |
| `game/characters.py` | Sprites RGBA, orientación, marcha, sombras y orden de dibujo |
| `tests/test_e01.py` | Regresiones de consenso, movimiento, colisiones y resultado |
| `tests/test_e02.py` | Persuasión, memoria, recorridos de P1 y reinicio |
| `tests/test_e03.py` | Ambos consensos, revisión de B y simulaciones completas |
| `tests/test_e04.py` | Cruces válidos e interrumpidos, memoria de E y dos variantes de la nueva ruta |
| `tests/test_e05.py` | Bloqueo reversible, persistencia y partidas de anticipación, recuperación y autorrefuerzo |
| `tests/test_e06.py` | Inicio del reloj, pestañas, diario, reinicio y transiciones de pantalla |
| `tests/test_e07.py` | Cambios efectivos, expiración, reinicio, audio y arranque sin dispositivo |
| `tests/test_e07_characters.py` | Ráster, caché, orientación, marcha, profundidad e integración con SDL |
| `tests/test_display.py` | Ventana, área de dibujo, coordenadas y regresiones al cambiar de modo |
| `tests/test_bridge.py` y `tests/test_bridge_integration.py` | Preview orbital e integración con la vista principal |
| `tests/test_seal.py` y `tests/test_portal.py` | Estados, temporización, máscaras, cierre seguro e integración con SDL |
| `tests/test_e07_scenery.py` | Determinismo, geometría, captura y composición de las cuatro contribuciones con SDL |

## Verificación

**Histórico del 9 de diciembre de 2026**, con el intérprete de `.venv`:

- `python -m pytest -q tests` → **84 pruebas aprobadas**. Incluye las simulaciones de las rutas de E03 a E05, las transiciones de interfaz con vídeo virtual de SDL y el arranque sin dispositivo de audio.
- `python -m compileall -q main.py game tests` → **código de salida 0**.

**Evidencia previa.** El autor completó una partida de E06 en 81 segundos y señaló dificultades para distinguir las creencias y leer algunas etiquetas. Las suites de E06, E06-R, E06-R2 y E06-R3 registraron 66, 67, 70 y 76 pruebas aprobadas, respectivamente. Las comprobaciones gráficas de esas iteraciones cubrieron la introducción, los obstáculos, el portal, el diario, el diálogo, la confirmación de retirada y el desenlace.

En E07-A se revisaron en Windows a 960 × 540 el apoyo con el diálogo abierto, el resplandor de un hallazgo, el consenso y el aviso de cierre diferido. El mezclador local reprodujo las cinco señales sintetizadas y se verificó el silencio del canal.

**E07-B.** Pasaron 84 pruebas antes de editar y 96 tras la integración. `compileall` y `git diff --check` terminaron correctamente. El vídeo virtual de SDL verificó sprites, diálogo y efecto de apoyo. Se inspeccionaron la hoja y las capturas nativas de Windows a 960 × 540 en `.pytest_cache/credentia-e07b/`. No se midió el rendimiento.

**E07-B-R.** Pasaron 107 pruebas y `compileall`. En Windows se comprobaron el inicio a 960 × 540, los tamaños 1280 × 720 y 1366 × 768, la maximización nativa y la entrada y salida con F11 desde una ventana normal y otra maximizada. El escritorio de prueba era de 1536 × 960. El área de dibujo de 1920 × 1080 se verificó mediante pruebas automatizadas. También se comprobó la conservación del diálogo, el efecto de apoyo, el movimiento, la colisión y el reloj al alternar o reiniciar.

**E07-B-R2.** Pasaron 107 pruebas antes de editar y 111 con la revisión. `compileall` y `git diff --check` terminaron con código 0. Se compararon capturas de inicio, puente descendido, ambos consensos, diálogo, hallazgo y maximización nativa en Windows, con un área de 1536 × 889 para la ventana maximizada. Las partidas de las capturas se reprodujeron mediante guiones. Las imágenes locales están en `.pytest_cache/credentia-e07b-r2/`.

**E07-D2 · 10 de diciembre de 2026.** Pasaron 118 pruebas al inicio sobre `b7decb8` y 126 tras la integración. Pasaron `compileall` para `main.py`, `game`, `tests` y `experiments`, y `git diff --check`. Se revisaron capturas de la partida guionada a 960 × 540 con vídeo virtual de SDL, guardadas junto al MP4 en `.pytest_cache/credentia-e07d2/`. El canal de audio se comprobó con el controlador virtual de SDL.

**E07-D4 y E07-E · 10 de diciembre de 2026.** El comando directo de Pytest encontró un error de permisos en `tmp_path` para la captura de E07-C. Las corridas completas usaron un directorio temporal nuevo en `.pytest_cache` con permisos heredados y ejecutaron todos los casos. Pasaron 131 pruebas en la base, 140 con la preview y el Sello aislado, 141 con E07-D4 integrado y 145 con E07-E integrado. `compileall` y `git diff --check` pasaron en ambas etapas integradas. Se revisaron capturas de SDL y se generó un MP4 sin pista de audio, una hoja 1×/3× y la comparación de escenarios en `.pytest_cache/credentia-e07-seal-portal/`. La captura del cierre diferido prepara al jugador dentro del Portón y ejecuta una retirada mediante el modelo. No se midieron FPS.

**Integración conjunta · 10 de diciembre de 2026.** Pasaron 147 pruebas con vídeo virtual de SDL y un directorio temporal local con permisos heredados. El comando directo registró 146 aprobadas y un error de permisos en el `tmp_path` de la captura de E07-C. Pasó `compileall`. La partida guionada recorrió ambos consensos y terminó en victoria. Las doce capturas, la hoja de contacto, las comparaciones con `5ca1206` y el MP4 de las tres transformaciones están en `.pytest_cache/credentia-e07-complete/`.

## Validaciones pendientes

Queda pendiente una partida con jugadores para comprobar si los pulsos y tonos ayudan a distinguir un apoyo individual del consenso y a anticipar un cierre diferido. También queda pendiente valorar el volumen y el timbre en el equipo de demostración.

En E07-B falta la revisión del autor sobre las siluetas y los accesorios de los NPCs. Una partida manual permitirá valorar si los cuatro rumbos y los ciclos de marcha se leen bien en movimiento y si las superposiciones ocasionales dificultan el reconocimiento.

En E07-B-R2 queda pendiente observar si un jugador nuevo identifica los vestigios y comprende el indicador de la máquina durante una partida, incluidos tamaños de ventana reducidos.

En E07-D2 queda una partida manual en ventana nativa para valorar la lectura del puente junto al Artesano D, el borde dorado del cierre diferido y la relación entre la máquina y el paso. La escucha en el equipo de exposición sigue pendiente.

En el diorama integrado quedan por validar con jugadores la lectura de los glifos, el cierre diferido, el contraste entre Portal latente y activo y la legibilidad en ventanas reducidas. También queda la revisión conjunta del anillo ambiental del santuario y del acabado de la unión entre el sendero dorado y la plataforma del Sello.

## Propuestas

El [diario de diseño](DESIGN_JOURNAL.md) conserva como posibilidad futura un tigre espectral asociado al proverbio. Las restricciones del proyecto se mantienen en [AGENTS.md](../AGENTS.md).
