# Diario de diseño

## E01 · Una creencia abre un paso

La hipótesis es que una consecuencia física observable permite relacionar el consenso de tres NPCs con el proverbio. Abrir un paso convierte el contador en una condición jugable. El punto de partida de dos aceptaciones permite observar la transformación con una sola interacción con C o D.

El encargo de E01 fija la proposición, los cinco NPCs y el cambio directo de creencias como herramienta experimental. Para probar esas reglas, se eligió un muro que atraviesa el recinto, con un único paso central. El NPC E está cerca de la barrera para poder retirar el consenso desde el paso y observar el cierre diferido.

Las posiciones, la distancia de interacción, los colores y la geometría son parámetros provisionales. La historia, los personajes, la estética, la filosofía aplicada y la mecánica de persuasión quedan abiertos a las decisiones del autor. Las figuras se dibujan con primitivas de Pygame y texto con su fuente predeterminada. E01 se implementó desde cero.

La física de la barrera cambia en cuanto las reglas lo permiten. Su opacidad se aproxima al nuevo estado en 0,28 segundos para un recorrido completo. Con el progreso `u` limitado a `[0, 1]`, `smoothstep(u) = 3u² − 2u³` da una transición con pendiente cero en ambos extremos. El relleno usa composición alfa `C = α · barrera + (1 − α) · fondo`. La cruz o la flecha y la etiqueta se actualizan de inmediato para comunicar si se puede pasar durante la animación.

## E03 · El plano cambia el respaldo de B

La hipótesis del experimento es que obtener evidencia para una segunda transformación hace más interesante decidir cómo sostener la primera. El plano respalda la pasarela y ofrece una procedencia alternativa para el fragmento. Por eso B puede dudar de P1 y aceptar P2 al mismo tiempo. Se implementó una única distinción de justificación para B. El efecto sobre el consenso depende de cuántos apoyos tenía el jugador y de si ya había descrito las marcas del umbral.

Como decisiones provisionales, D quedó al alcance desde ambas bocas del paso para que pueda recuperar su apoyo si el jugador sale por el lado intermedio tras una retirada. E se desplazó para que su radio intersecte tanto la zona de presentación a B como una posición desde la que se puede reproducir la prueba con D. Los recuerdos de E registran acciones observadas y persisten aunque B cambie de opinión.

La pasarela se dibuja con dos plataformas que se extienden hacia el centro. El ancho de cada mitad interpola entre el saliente inicial y medio tramo con el mismo `smoothstep` de la barrera. El relleno se compone por alfa. Las líneas laterales y el símbolo central siguen la transitabilidad efectiva desde el primer fotograma.

Las simulaciones prueban recorridos concretos. Sigue abierta la hipótesis de que la revisión plantea una decisión interesante para quien descubre las reglas durante una partida.

### Usabilidad observada en E03

El jugador no identificó inicialmente qué obstáculo correspondía a P1. La instrucción de **Tab** para cambiar de proposición tampoco fue suficientemente clara. Para una futura iteración conviene usar «Paso» y «Pasarela» junto a los controles y señalar ambos obstáculos en el mapa.

## E04 · El cruce como nueva razón para creer

La hipótesis es que una transformación ya materializada puede dar a un testigo una razón para sostenerla. E mira la abertura cuando el jugador se lo pide y conserva un solo recuerdo del primer cruce válido. La conversación posterior permite añadir su apoyo antes o después de que B revise P1. Los cinco NPCs conservan sus posiciones y el radio de 125 píxeles sigue rigiendo las observaciones del fragmento y la demostración de carga.

El aviso junto a la abertura indica que E está mirando. Tras el cruce se reutiliza el pulso de 2,5 segundos con radio interpolado y opacidad decreciente por composición alfa, junto con el mensaje de confirmación. Queda por observar si alguien descubre y usa esa invitación durante una partida.

## E05 · El paso abierto bloquea la palanca

La hipótesis es que el orden de las acciones cobra importancia si abrir el paso limita una interacción. Se eligió un enlace mecánico entre el muro y la palanca, con una sola regla de disponibilidad basada en el cierre físico. La demostración queda registrada. Así es posible anticipar el bloqueo o volver al recinto inicial y cerrar el paso voluntariamente antes de accionar la palanca.

La línea y la articulación se dibujan con primitivas de Pygame. El extremo de la palanca interpola su posición con el progreso de cierre de la barrera, que conserva su composición alfa. El color y el texto de disponibilidad cambian con el estado físico efectivo. Los rótulos «Paso P1» y «Pasarela P2» se colocan sobre sus respectivos obstáculos.

Dos decisiones restan peso al coste de la palanca. Activarla temprano evita la maniobra de cerrar y reabrir el paso. La ruta con inspección independiente para B y una demostración de carga para D gana sin activar la palanca. Estas alternativas siguen disponibles. Se verificó que las rutas son resolubles y queda pendiente observar si el jugador considera que ofrecen decisiones distintas.
