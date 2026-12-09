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
