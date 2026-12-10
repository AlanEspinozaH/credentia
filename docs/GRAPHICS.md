# Gráficos de personajes · E07-B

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
- **Transformaciones 2D.** La posición de pantalla es el centro lógico del personaje redondeado a píxeles menos el ancla del lienzo, `(16, 22)` en base 32. Las dimensiones de dibujo se configuran por separado y se usan 32 × 32 en el juego. Cuando se requiere escala, `pygame.transform.scale` replica los píxeles sin suavizar. La hoja temporal usa 1× y una ampliación entera de 3×.
- **Orientación.** Las cuatro vistas se dibujaron para sus direcciones. Este y Oeste tienen variantes propias que conservan en qué hombro cae la capa. La vista Norte muestra capucha y capa por detrás y carece de los ojos luminosos de la vista frontal.
- **Orden de profundidad.** Primero se dibujan el escenario y las sombras de contacto. Después se componen los sprites por la coordenada vertical de apoyo, de menor a mayor, con el identificador como desempate. Todos comparten el mismo desplazamiento de apoyo respecto de su centro. La observación y los efectos locales se componen alrededor de los personajes, y los rótulos, contadores y paneles se dibujan encima. El algoritmo del pintor se aplica aquí a personajes.

## Animación y jugabilidad

La vista mide el desplazamiento del jugador entre el inicio y el final de `world.update`. El eje dominante determina la orientación. Si las dos componentes tienen igual magnitud, se conserva el eje de la última orientación y se emplea el signo nuevo de ese eje. Con desplazamiento, se acumula el delta de tiempo y se elige el fotograma con `floor(8 · t) mod 4`. Sin desplazamiento, la fase vuelve a cero y se muestra el reposo de la última orientación. Así, una colisión frontal no activa la marcha. El reinicio restaura la orientación Sur y la fase cero.

El dibujo consume posiciones del mundo. La caja de colisión del jugador sigue siendo de 22 × 22 píxeles y su velocidad es 220 px/s. El sprite y su sombra carecen de efecto sobre colisiones, radios, rutas y temporizador.

## Revisión

Se inspeccionaron la hoja de referencia y las capturas nativas de Windows a 960 × 540, incluidas las escenas con diálogo, apoyo, partículas y el cruce del puente. Los archivos temporales están en `.pytest_cache/credentia-e07b/`, una carpeta excluida por Git.

Queda pendiente revisar con el autor la legibilidad de los accesorios a tamaño de juego, la cadencia de la marcha y las siluetas definitivas. Si dos personajes comparten posición, el sprite dibujado al final puede cubrir al otro. Esto se deriva del orden de profundidad y del solapamiento que ya permite el mundo.
