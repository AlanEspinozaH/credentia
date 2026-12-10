# E07-F1 · Introducción narrativa

La fase A presentó tres fichas para **Ruinas astrales y realidad metafísica fragmentada** en una preview a 960 × 540. La fase B lleva la selección del autor a la introducción de cuatro fichas de `main.py`.

## Referencias inspeccionadas

| Grupo | Imágenes | Lectura y selección |
| --- | --- | --- |
| General | `porton_1.jpg`, `porton_2.png`, `R01_portal_columnas.png`, `R02_fondo_astral.png` | Masa ceremonial, fustes erosionados, espejo negro y escala lunar. Las instalaciones de lanzamiento, las inscripciones literales y el detalle fotográfico quedan en las referencias de origen. |
| El despertar | `mundo_flotante_2.jpeg`, `mundo_flotante_5.jpeg`, `R04_una salida_a_lo_lejos.jpeg`, `R09_mundo_sin_gravedad.jpeg` | Islas a distintas alturas, un destino pequeño tras varios planos y caminos interrumpidos. La energía saturada y los enlaces luminosos continuos darían una lectura de paso disponible antes de tiempo. |
| Tres creencias | `R07_tres_personas_transforman.jpeg`, `R10_portales_angeles_almas.jpeg`, `mural_1.jpeg`, `mural_2.jpeg` | Tres figuras diferenciadas alrededor de un foco, luz que converge y color aplicado sobre piedra agrietada. El mural utiliza habitantes de Credentia. Se descartan la iconografía religiosa y las figuras aladas. |
| Dos obstáculos | `R03_piedra_suspendida.png`, `R08_ladrillos suspendidos.jpeg`, `R_12_sello_1.jpeg`, `R_13_sello_2.jpeg`, `R_14_sello_3.jpeg`, `R_15_sello_4.jpeg` | Biseles, piedra erosionada, grosor, segmentación y atención al núcleo de un cierre. Los materiales y las siluetas definitivas de la comparación provienen de las vistas del juego. Se descartan las runas, espirales y ornamentos ajenos. |
| Transversales | `escalera-hacia-el-infinito.jpg`, `mundo_flotante_3.jpeg`, `mundo_flotante_4.jpeg`, `R05_camino_caotico.jpeg`, `R06_puente_flotante_3.jpeg` | Recorrido en zigzag por alturas, creciente detrás del santuario, escala del viajero y salientes de piedra sobre un vacío frío. Se usaron para componer las vistas cinematográficas. |

Las 23 imágenes se inspeccionaron visualmente en hojas de lectura locales. Las ilustraciones de la preview son originales y se generan en Python y Pygame. La preview funciona con los archivos del repositorio y las dependencias actuales.

## Propuestas de la fase A

- **A · Santuario distante.** El Viajero observa un espejo violeta bajo una columnata, recortada contra un cuerpo celeste. El borde erosionado cercano y los escalones quebrados conducen la mirada hacia el destino elevado. El foco es el Portal latente.
- **B · La falla suspendida.** El Viajero ocupa un borde lateral. La pared que cuelga desde arriba y las islas a distintas alturas encuadran el abismo. El Portal aparece al final de una subida discontinua. El foco es la distancia que falta salvar.
- **La ley de las tres creencias.** Tres relieves de habitantes existentes comparten un mural. Los apoyos se encienden a los 0,40, 1,04 y 1,68 s. La luz converge sobre las piedras, y el tercer apoyo habilita el tablero antes de que termine el ensamblaje. El ciclo dura 7,2 s y queda tiempo para leer el puente completo. Las figuras son ilustrativas y carecen de rótulos y acciones de persuasión.
- **Dos obstáculos.** La pareja de filas presenta bloqueo y acceso abierto en paralelo para el Puente y el Sello. La comparación estática permite releer el orden de progresión a cualquier ritmo. `BridgeView` aporta las piedras y el tablero, y `SealView` aporta el núcleo, las hojas, los glifos y el corredor.

## Implementación y comprobación

El arte ahora reside en `game/introduction_art.py`. Se rasteriza a 448 × 192 y conserva las capas estáticas. Las superficies se amplían 2× por vecino más cercano. El cielo usa un gradiente y una matriz de tramado de 2 × 2, y el astro aproxima iluminación difusa sobre la normal esférica con `n_z = √(1 − x² − y²)` y un producto escalar acotado. Los estratos son polígonos y trazos interpolados sobre las caras de cada roca. Las muestras de textura usan semillas fijas y se restringen a la cara superior. La capa translúcida del texto cae con `3u² − 2u³` y preserva la lectura sobre el fondo.

En el mural, las motas evalúan `B(t) = (1 − t)² P₀ + 2t(1 − t) P₁ + t² P₂` para dirigir la luz hacia el mismo punto. La vista reconstruye el estado del puente desde el instante del ciclo y sus tres umbrales, por lo que retroceder y regresar al mismo instante produce la misma imagen. Los personajes, el Puente y el Sello se instancian dentro del experimento. La tipografía de lectura usa Georgia con la fuente de respaldo de Pygame cuando el sistema carece de ella.

En la fase A, una medición local en Windows con un AMD Ryzen 5 7530U y vídeo virtual de SDL, con 240 fotogramas por vista después de 12 de calentamiento, sin limitador y a 960 × 540, dio medianas entre 0,64 y 1,24 ms. El percentil 95 más alto fue de 1,95 ms en el mural. El tiempo inicial medido fue 679 ms. La medición cubrió el dibujo de la preview y la presentación virtual.

```powershell
.\.venv\Scripts\python.exe -m experiments.introduction_preview
.\.venv\Scripts\python.exe -m experiments.introduction_preview --capture .pytest_cache/credentia-e07f1
```

**1–3** selecciona la ficha, **A/B** alterna El despertar, **Espacio** pausa, **Izq/Der** recorre el tiempo y **R** reinicia la fase. **Esc** sale de la preview. Se guardaron ocho capturas y `contacto.png` en la carpeta excluida de Git. Pasaron 147 pruebas sobre `15a2d28` y 150 al terminar. Las corridas completas usaron una carpeta temporal con permisos heredados debido a un error de acceso en la preparación de `tmp_path`.

## Selección del autor e integración de la fase B

- **El despertar** presenta **A · Santuario distante**. B permanece disponible como alternativa experimental en la preview.
- **La ley de las tres creencias** conserva el mural procedural, los tres habitantes y el ciclo de 7,2 s.
- **Dos obstáculos** conserva la comparación aprobada de `BridgeView` y `SealView`. El acabado del Sello tiene aceptación provisional. Su refinamiento artístico queda para E07-F2.
- **Cómo intervenir** usa la misma composición, leyenda, texto y controles. La captura de producción coincide píxel a píxel con la tomada antes de la integración bajo la misma configuración de SDL.

`game/introduction.py` compone las tres láminas con un sombreado y una capa de texto precalculados. El juego las inicializa al mostrar la primera ficha ilustrada. La preview comparte el compositor y proporciona la lámina B desde `experiments/introduction_art.py` al seleccionarla. `View` acumula el tiempo de introducción desde el `dt` del bucle, reinicia la fase al cambiar de ficha y crea `World` cuando se inicia la partida. Las ilustraciones tienen sus propias instancias gráficas. El MP4 registra el mural en ejecución y se guarda como evidencia local.

**Fase B · 10 de diciembre de 2026.** Pasaron 150 pruebas al inicio y 151 al cierre con permisos temporales heredados. Pasaron `compileall` y `git diff --check`. Se recorrieron las cuatro fichas desde `main.py` y se verificó F11 en Windows, con la secuencia 960 × 540 → pantalla completa de 1536 × 960 → 960 × 540. El ensayo de entrada usó el audio virtual de SDL. Las pruebas de interfaz cubren M, navegación, regreso, omisión, inicio del reloj y reinicio.

En el mismo Ryzen 5 7530U, el primer dibujo de la introducción de producción tomó 554 ms con vídeo virtual de SDL. El mural registró una mediana de 2,86 ms y un p95 de 3,75 ms en 204 fotogramas de dibujo tras 12 de calentamiento, a 960 × 540, con `dt` de 1/30 s y tiempos que excluyen captura y presentación. La medición de la fase B usa el menú completo de `View` y queda como referencia local.

Las cuatro capturas y `02-mural-ciclo.mp4` están en `.pytest_cache/credentia-e07f1b/`. Se revisaron a 960 × 540. Queda pendiente observar con jugadores la comprensión del tercer apoyo y el ritmo de lectura.
