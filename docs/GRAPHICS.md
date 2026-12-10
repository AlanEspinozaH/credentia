# Gráficos de personajes y puente orbital

## Diseños y procedencia

Las figuras se generan en `game/characters.py` a partir de polígonos, líneas, rectángulos y círculos rasterizados. Son diseños originales. Para el Viajero del Velo se siguió la descripción aprobada por el autor. La revisión se basó en esa descripción escrita, ya que la imagen de referencia no estaba adjunta ni en el repositorio.

| Personaje | Rasgos visibles |
| --- | --- |
| Viajero del Velo | Capucha marfil, rostro oscuro, ojos turquesa, ropa gris azulada, capa asimétrica, broche luminoso y botas |
| A · Erudito | Túnica azul verdosa delgada y manuscrito abierto |
| B · Investigador | Abrigo gris azulado y lente de inspección |
| C · Mediador | Manto ocre simétrico y manos abiertas |
| D · Artesano | Silueta ancha, delantal y pieza circular de calibración |
| E · Testigo | Capucha violeta, rostro parcialmente cubierto y motivo de observación |

Los accesorios de los NPCs son decorativos. Sus diseños son provisionales y están pendientes de revisión por el autor. Las letras A–E y las posturas sobre Puente y Portón se dibujan como rótulos aparte.

## Representación, escala y composición

- **Ráster y RGBA.** Cada pose es una rejilla de 32 × 32 píxeles. RGB codifica el color y A la opacidad. Cada superficie `SRCALPHA` deja transparente el fondo del sprite. Pygame compone cada píxel aplicando `c = α · c_sprite + (1 − α) · c_fondo`, con `α` normalizado entre cero y uno.
- **Precalculado.** `CharacterSprites` prepara 25 superficies al crear la vista. El Viajero tiene 4 poses de reposo y 16 de marcha. Cada NPC usa una pose fija. El bucle reutiliza las superficies y una elipse semitransparente de sombra, de 22 × 8 píxeles a escala nativa.
- **Transformaciones 2D.** La posición de pantalla es el centro lógico del personaje redondeado a píxeles menos el ancla escalada, `(20, 28)` para los sprites de 40 × 40 de la partida. El ancla original es `(16, 22)` en el ráster de 32 × 32. `pygame.transform.scale` aplica vecino más cercano. La hoja temporal de E07-B usa 1× y una ampliación entera de 3×.
- **Orientación.** Las cuatro vistas se dibujaron para sus direcciones. Este y Oeste tienen variantes propias que conservan en qué hombro cae la capa. La vista Norte muestra capucha y capa por detrás y carece de los ojos luminosos de la vista frontal.
- **Orden de profundidad.** Primero se dibujan el escenario y las sombras de contacto. Después se componen los sprites por la coordenada vertical de apoyo, de menor a mayor, con el identificador como desempate. Todos comparten el mismo desplazamiento de apoyo respecto de su centro. La observación y los efectos locales se componen alrededor de los personajes, y los rótulos, contadores y paneles se dibujan encima. El algoritmo del pintor se aplica aquí a personajes.

## Animación y jugabilidad

La vista mide el desplazamiento del jugador entre el inicio y el final de `world.update`. El eje dominante determina la orientación. Si las dos componentes tienen igual magnitud, se conserva el eje de la última orientación y se emplea el signo nuevo de ese eje. Con desplazamiento, se acumula el delta de tiempo y se elige el fotograma con `floor(8 · t) mod 4`. Sin desplazamiento, la fase vuelve a cero y se muestra el reposo de la última orientación. Así, una colisión frontal no activa la marcha. El reinicio restaura la orientación Sur y la fase cero.

El dibujo consume posiciones del mundo. La caja de colisión del jugador sigue siendo de 22 × 22 píxeles y su velocidad es 220 px/s. El sprite y su sombra carecen de efecto sobre colisiones, radios, rutas y temporizador.

## Puente orbital · E07-D2

`BridgeView` reutiliza las ocho piedras de la preview E07-D1 de `b7decb8`, con período de 16 s. Las posiciones recorren elipses cuyos semiejes se contraen con los primeros dos apoyos de P1. El ensamblaje y la retirada interpolan entre esas posiciones y las ocho filas del tablero con `u²(3 − 2u)`. `gate_solid` determina la presencia del tablero continuo independientemente del progreso de interpolación.

La vista compone primero el terreno y el puente orbital. Los dos tramos de muro de P1 se dibujan encima de las piedras que cruzan su silueta. Después se dibujan el Portón, el Portal, los rótulos, los vestigios y los resaltados de interacción. Las sombras, efectos locales, personajes e indicadores de creencia quedan sobre la órbita. El Artesano D puede compartir parte de la silueta con los ladrillos sin quedar cubierto por ellos. Las capas del HUD y de diálogo conservan su orden.

La máquina conserva el conector al puente y la interpolación de su palanca. El color y el glifo `+` o `×` siguen la disponibilidad real, incluso durante el cierre diferido. La rotación individual de las piedras, las trayectorias Bézier y el ensamblaje escalonado siguen como propuestas. [Detalle del puente y la preview](E07_D1_BRIDGE.md)

## Revisión

Se inspeccionaron la hoja de referencia y las capturas nativas de Windows a 960 × 540, incluidas las escenas con diálogo, apoyo, partículas y el cruce del puente. Los archivos temporales están en `.pytest_cache/credentia-e07b/`, una carpeta excluida por Git.

Para E07-D2 se revisó una hoja de contacto de la partida con vídeo virtual de SDL a 960 × 540. Incluye el cruce, el cierre diferido, el desensamblaje y la relación visual con la máquina. Las 118 pruebas iniciales y las 126 de la integración pasaron. Las capturas y el MP4 están en `.pytest_cache/credentia-e07d2/`.

Queda pendiente revisar con el autor la legibilidad de los accesorios a tamaño de juego, la cadencia de la marcha y las siluetas definitivas. Si dos personajes comparten posición, el sprite dibujado al final puede cubrir al otro. Esto se deriva del orden de profundidad y del solapamiento que ya permite el mundo.
