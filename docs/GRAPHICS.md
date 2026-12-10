# Gráficos de personajes y estructuras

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

## Sello de las Certezas · E07-D4 y E07-F2

`game/seal.py` precalcula ambas hojas, el dintel, el pavimento y el medallón en un ráster de 70 × 88. E07-F2 amplía la silueta del núcleo y añade juntas, muescas y relieves escalonados a la piedra azul grisácea. La vista usa vecino más cercano si el destino solicita otro tamaño. Con `bridge_solid`, la espina y el medallón cierran el centro. En el primer fotograma abierto queda libre el carril horizontal y las hojas terminan de retraerse junto al marco. El turquesa continuo señala apertura y el ámbar discontinuo señala cierre diferido. Los tres glifos del dintel siguen contando apoyos de P2.

| Técnica | Fundamento, implementación y lectura |
| --- | --- |
| Simetría y traslación | La geometría de la hoja opuesta se refleja con `y′ = h − 1 − y` en coordenadas locales. Ambas se sombrean con la misma luz superior izquierda y se trasladan en sentidos opuestos mediante `(x, y) → (x, y ± d)`. |
| Interpolación | `u` avanza con `dt / 0,64` al abrirse y retrocede con `dt / 0,45` al cerrarse, acotado a `[0,1]`. `3u² − 2u³` tiene pendiente cero en los extremos y suaviza las traslaciones. La sección central cambia inmediatamente con el estado físico. |
| Rotación alrededor del pivote | El grabado del núcleo usa cuatro vértices `pᵢ = c + 7(cos(θ + iπ/2), sin(θ + iπ/2))`. Equivale a `c + Rθ(pᵢ⁰ − c)`, con filas de `Rθ` dadas por `(cos θ, −sin θ)` y `(sin θ, cos θ)`. `θ` sigue el número de apoyos con una velocidad de un paso cada 0,28 s. La segunda talla y el giro parcial anticipan la transformación mientras el portón bloquea. |
| Material y rasterización | El bisel conecta cada borde con su copia interior `v′ = v + k(c − v)`. El punto medio del borde respecto al centro determina si la cara recibe luz, semisombra o sombra. Los dodecágonos concéntricos y sus juntas radiales forman el medallón. Las muescas y los surcos oscurecidos interrumpen los perfiles rectos. |

## Portal del Velo · E07-E

`game/portal.py` dibuja el marco de piedra y el espejo dentro de `screen_rect(EXIT)`, de 83 × 84. El módulo recibe la conjunción de los consensos de P1 y P2. La pérdida cambia el interior, el borde y el glifo en el mismo fotograma y disipa el reflejo violeta durante 0,9 s. Al activarse, el borde y el rombo son inmediatos y las ondas y motas ganan intensidad durante 0,68 s. La partida conserva el desenlace existente.

| Técnica | Fundamento, implementación y lectura |
| --- | --- |
| Elipse paramétrica y sombreado | `p(θ) = c + (rₓ cos θ, rᵧ sin θ)`. Veinte ángulos generan los sillares entre dos elipses. Se asignan tres valores de piedra con el coseno de la diferencia entre el ángulo de cada sillar y la dirección de luz aparente. Una silueta desplazada cinco píxeles hacia abajo muestra espesor. |
| Gradiente y reflejos | Dos superficies precalculadas usan once bandas elípticas y colores `C(t) = (1 − t)C₀ + tC₁`. Un arco tenue deriva con `sin(2πφ)` y hace visible el espejo en reposo. Con actividad aparecen tres ondas elípticas, cuyo tamaño aumenta mientras baja su opacidad. |
| Máscara y alfa | Una máscara elíptica binaria precalculada multiplica el alfa de la capa de reflejos mediante `BLEND_RGBA_MULT`. Quedan píxeles de efecto solo dentro del espejo. Al componer sobre el gradiente, `C = αCₑ + (1 − α)C_f`. El marco y el aviso luminoso se conservan legibles alrededor. |
| Partículas deterministas | Nueve motas usan ángulos espaciados y radio periódico hacia el centro. `φ = (φ + dt / 12) mod 1` conserva la fase al alternar la disponibilidad. El reinicio recupera la misma distribución. La máscara binaria y la paleta por bandas producen bordes discretos apropiados para la escala lógica. |

## Ejecución y composición

```powershell
.\.venv\Scripts\python.exe -m experiments.seal_preview
.\.venv\Scripts\python.exe -m experiments.portal_preview
.\.venv\Scripts\python.exe main.py
```

En la preview del Sello, **0–5** fija los apoyos y **Espacio** ocupa o despeja el paso. En la preview del Portal, **1** y **2** alternan cada consenso. Ambas ofrecen **R** para reiniciar, **Esc** para salir y vistas de 1× y 3×. La vista principal actualiza las tres estructuras después de `World.update` y antes de presentarlas. Con el desenlace visible, sincroniza la disponibilidad con `dt = 0`.

### Composición final de E07-C con las estructuras

`View` crea un `Scenery` de 960 × 540 al inicializarse. Su terreno precalculado contiene el vacío, las plataformas, los caminos dorados, los muros, los altares y la iluminación. La partida dibuja el Puente orbital sobre ese terreno y repone los dos rectángulos de muro de P1 desde la misma superficie. Las caras superiores, frontales y sus bordes están dentro de esos rectángulos. Las sombras que se proyectan fuera quedan en el plano del suelo y las piedras pueden pasar delante de ellas. El Sello y el Portal completan la capa de estructuras.

Se dibujan después los vestigios y la máquina, las sombras de contacto, los efectos locales y los personajes por profundidad. `Scenery.foreground` aporta los remates de los muros junto al borde superior del mapa. Sus píxeles quedan fuera de las placas de vestigios y de los indicadores de los NPCs. Encima quedan el pulso de borde, las etiquetas de zonas y estructuras, las dos creencias de cada NPC y el HUD, los paneles y el desenlace. `tag_label` mantiene el fondo oscuro de Maurizio. Los altares siguen formando parte del terreno tras recoger un objeto y su glifo y nombre indican cuándo queda algo por encontrar.

La comparación con `5ca1206` muestra el mismo estado de partida sobre el fondo anterior y el nuevo diorama. El anillo y el rombo exteriores pertenecen al santuario de Maurizio. La disponibilidad del Portal se distingue por el rombo interior, las ondas y el rótulo turquesa. Queda pendiente revisar el contraste en juego manual y en ventanas reducidas. [Guía de arte](ART_DIRECTION.md)

## Introducción narrativa · E07-F1B

Santuario distante presenta el Viajero ante un portal latente en tres planos, con iluminación difusa del astro, tramado 2 × 2, textura de semilla fija y rocas facetadas. El mural de los tres habitantes anima glifos y recorridos Bézier cuadráticos antes de asentar las piedras del puente. Ambos cultivan la misma paleta mineral y conservan las siluetas de los personajes de la partida.

`game/introduction_art.py` precalcula las composiciones a 448 × 192. `game/introduction.py` las amplía 2× por vecino más cercano y añade la capa de contraste con caída `3u² − 2u³`, los textos y los rótulos. El tiempo del mural se obtiene del delta de la introducción y la fase se recalcula al volver a su ficha. La comparación usa `BridgeView` y `SealView` independientes de los de la partida. La cuarta ficha conserva su panel original. [Técnicas, pruebas y rendimiento](E07_F1_INTRODUCTION.md)

Dos obstáculos hereda el acabado E07-F2 directamente de `SealView`. Las comparaciones de SDL se guardaron a tamaño lógico y a 3× en `.pytest_cache/credentia-e07f2/`. Las fichas 1, 2 y 4 dieron la misma imagen antes y después con la fase del mural fija.

## Revisión

Se inspeccionaron la hoja de referencia y las capturas nativas de Windows a 960 × 540, incluidas las escenas con diálogo, apoyo, partículas y el cruce del puente. Los archivos temporales están en `.pytest_cache/credentia-e07b/`, una carpeta excluida por Git.

Para E07-D2 se revisó una hoja de contacto de la partida con vídeo virtual de SDL a 960 × 540. Incluye el cruce, el cierre diferido, el desensamblaje y la relación visual con la máquina. Las 118 pruebas iniciales y las 126 de la integración pasaron. Las capturas y el MP4 están en `.pytest_cache/credentia-e07d2/`.

Para E07-D4 y E07-E se revisaron las vistas 1× y 3×, el primer fotograma abierto, el cierre diferido, el Portal latente y activo y la escena conjunta. Las capturas guionadas con SDL, la hoja de coherencia y el MP4 están en `.pytest_cache/credentia-e07-seal-portal/`. Pasaron 141 pruebas con el Sello integrado y 145 con ambas estructuras. Queda pendiente la validación de legibilidad con jugadores.

La integración conjunta pasó 147 pruebas. Las doce capturas de la partida, dos comparaciones con el fondo de `5ca1206` y el MP4 en `.pytest_cache/credentia-e07-complete/` muestran la órbita, el ensamblaje, la apertura del Sello, la activación del Portal, el diálogo con D y la victoria.

Queda pendiente revisar con el autor la legibilidad de los accesorios a tamaño de juego, la cadencia de la marcha y las siluetas definitivas. Si dos personajes comparten posición, el sprite dibujado al final puede cubrir al otro. Esto se deriva del orden de profundidad y del solapamiento que ya permite el mundo.
