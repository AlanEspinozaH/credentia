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

## E06 · Realidad fragmentada

El autor eligió la alternativa B y aprobó unas ruinas metafísicas suspendidas sobre el vacío, vistas desde arriba. La introducción usa el proverbio para explicar la ley de tres apoyos. Las denominaciones de los cinco personajes y los diálogos dan voz a perspectivas ya presentes en las reglas. El título y la identidad visual son provisionales.

Las losas desaturadas se generan una vez con una semilla fija. El Paso combina fragmentos de piedra con relleno alfa suavizado. Las dos mitades de la Pasarela se extienden geométricamente sobre el vacío. La máquina ancestral conserva el enlace con el muro. El turquesa señala los consensos vigentes, el dorado la duda y el violeta la memoria. El dibujo usa las dimensiones del mundo y los elementos visuales carecen de colisión propia.

El diario consulta el inventario, las demostraciones y los recuerdos existentes. Las pestañas conservan el último tema elegido y el plano orienta una vez hacia Pasarela. La intención es reducir la desorientación observada en E03. Sigue pendiente comprobarlo con jugadores.

Para E07 quedan los sprites detallados, la iluminación, las partículas avanzadas, las curvas de Bézier y las animaciones complejas. Se registra como posibilidad futura un tigre espectral vinculado al proverbio original, sin incorporarlo a E06.

## E06-R · Dos creencias visibles

El autor terminó E06 en 81 segundos. La principal dificultad fue reconocer que **Tab** cambia la creencia que se defiende, y observó superposiciones cerca del artesano, la máquina y los soportes. Se explicaron los dos objetivos en el menú y se reforzó la selección activa en los diálogos y al descubrir el plano. Los iconos del escenario muestran aceptación, duda o rechazo por separado. Se ajustaron los rótulos con la fuente real y se comprobaron a 960 × 540. Queda pendiente una nueva partida para evaluar si las pistas bastan sin explicación previa.

## E06-R2 · Un puente, un sello y un destino desconocido

La introducción se divide en cuatro fichas para presentar el despertar, la regla de los tres apoyos, el orden de los dos obstáculos y los controles. La victoria plantea si el jugador descubrió la realidad al otro lado del portal o ayudó a crearla.

El Puente del Olvido usa tablas, soportes y cadenas dibujados con primitivas. El Sello de las Certezas conserva una plataforma visible y usa dos hojas con un sello geométrico original. Cada obstáculo muestra de inmediato si es transitable y la interpolación acompaña el movimiento. En el Portal del Velo, las elipses concéntricas producen un gradiente y una onda sinusoidal modula el pulso. Son recursos provisionales, independientes de las colisiones y del temporizador.

El plano y la prueba de carga ahora se refieren a los soportes y al contrapeso del portón. Las condiciones para persuadir, observar y recuperar apoyos se conservan. Queda por probar si los jugadores distinguen los obstáculos y entienden el orden de los objetivos después de leer u omitir las fichas.

## E06-R3 · Prever qué ocurre al retirar un apoyo

Los nombres de los objetos se unificaron entre el escenario, el diálogo y el diario. Los indicadores de cada personaje conservan sus dos iconos y distinguen aceptación (`#4ADE80`, +), duda (`#E18A91`, ?) y rechazo (`#F05260`, −). El HUD muestra el total de apoyos y el mínimo, aparte de la transitabilidad efectiva.

Retirar un apoyo abre una confirmación con el total actual, el nuevo total y la consecuencia prevista. Con cuatro apoyos, retirar uno mantiene la transformación. Con tres, retirar uno pierde el consenso y el obstáculo recupera su estado bloqueado cuando se despeja. **Enter** aplica la acción existente y **Esc** conserva el apoyo. La cuarta ficha advierte de este efecto. Queda por observar si la confirmación ayuda al jugador a anticipar el cierre durante una partida.

## E07-A · Señales de apoyo y consenso

El mundo compara las creencias antes y después de cada acción y registra únicamente cambios efectivos. Se comprueban las dos proposiciones porque mostrar el Plano del templo puede sumar un apoyo al Portón y restarlo al Puente. El aviso de pérdida consulta el estado físico durante la presentación para distinguir un cierre inmediato de uno diferido.

El borde usa franjas con `SRCALPHA`. La opacidad espacial se reduce con el cuadrado de la distancia restante al centro de la banda. Una envolvente temporal suavizada con `smoothstep` controla la intensidad y el delta de tiempo controla el desplazamiento de las etiquetas y las seis partículas. Se conserva una sola intensidad de borde por fotograma. El HUD y el panel mantienen sus textos por encima del efecto.

Las señales sonoras son originales y se generan una vez como PCM de 16 bits. Cada nota suma sinusoides en la frecuencia fundamental y parciales ligeramente desviados, con ataque lineal, decaimiento exponencial y salida hasta cero. El apoyo dura 0,52 s y el consenso asciende durante 1,22 s. Hay señales distintas para hallazgo, pérdida y victoria. El canal único da prioridad al consenso sobre el apoyo cuando coinciden. **M** permite silenciarlo. Queda pendiente evaluar con jugadores si estas señales facilitan el aprendizaje.

## E07-B · Siluetas del Recinto del Olvido

La descripción aprobada del Viajero del Velo guía la capucha marfil, el rostro oscuro, los ojos encendidos y la capa turquesa. El libro, la lente, el manto abierto, la pieza de calibración y la capucha violeta diferencian provisionalmente a los cinco habitantes. Los colores de los retratos pertenecen a su vestimenta y los símbolos separados conservan el significado de cada creencia.

Las vistas laterales del Viajero se dibujaron por separado para mantener la asimetría de la capa. El delta de tiempo determina la marcha y el desplazamiento real determina la orientación y la presencia de movimiento. Una sombra elíptica y el orden vertical sitúan a los personajes en el terreno. Se inspeccionaron vistas nativas y ampliadas. La revisión del autor decidirá si los accesorios requieren más contraste y si las siluetas encajan en el recinto. Los detalles técnicos están en [GRAPHICS.md](GRAPHICS.md).

## E07-B-R2 · Composición y lectura del recinto

Los rótulos completos bajo cada habitante y la ficha fija de la máquina competían con las siluetas. El plano, los soportes y el contrapeso ocupaban más espacio con sus nombres que con sus formas. La revisión toma como referencias conceptuales la lectura de siluetas de Chrono Trigger y Children of Morta, la señalización ambiental de Hyper Light Drifter y la exploración guiada por la proximidad de Tunic. Los símbolos y sprites son propios del proyecto.

El arte original se amplía de 32 × 32 a 40 × 40 por vecino más cercano y conserva su anclaje a los pies. Cada habitante tiene una banda con su letra y sus dos posturas. Los objetos combinan iconos y rótulos breves medidos con la fuente del juego. El foco de proximidad muestra el nombre completo y la acción. En la máquina, + indica disponibilidad, × indica bloqueo y el rombo violeta señala que se registró la demostración. Su explicación queda en el contexto y el diario.

El HUD separa el umbral de tres apoyos del estado físico, de modo que el cierre diferido sigue figurando como transitable. El aviso de consenso aparece junto al objetivo para dejar libre el espacio encima de los personajes. El aviso de descubrimiento de la máquina se dibuja por debajo de su rótulo y los pulsos conservan sus tiempos y colores. La integración con el trabajo de ambientación de Maurizio sigue pasando por `Ruins.terrain` y `Ruins.draw_machine`. Queda por probar con jugadores nuevos si las señales de proximidad bastan para orientar la exploración.

## E07-D4 y E07-E · Ruinas astrales

La propuesta distingue tres transformaciones visibles. El Puente reúne materia, el Sello retrae dos hojas para liberar un carril existente y el Portal cambia de espejo oscuro a umbral activo. Se reutilizó el sombreado mineral de los ladrillos y se reservó el rombo turquesa del Portal para cuando ambos consensos están vigentes. El Sello mantiene el paso con bordes ámbar si hay una pérdida de P2 con el paso ocupado. La disponibilidad del Portal cambia aunque el Sello siga físicamente abierto por ese cierre diferido.

Se compararon `Ruins` y el diorama de Maurizio con las tres estructuras presentes. El espejo se ubicó dentro del santuario de E07-C, que ya tiene círculos concéntricos y un rombo. Queda abierta la coordinación sobre el contraste del círculo turquesa ambiental en reposo. Los acabados se presentan como propuesta para revisión y prueba con jugadores. [Dirección artística](ART_DIRECTION.md)

## E07 · Integración conjunta

El escenario de Maurizio pasa a ser el terreno de la partida. Se incorporan sus altares, texturas, profundidad, remates de muro y etiquetas con fondo. Las vistas dinámicas de Alan siguen representando los estados jugables del Puente, el Sello y el Portal. Las caras opacas del muro tapan los ladrillos orbitales, y los personajes y sus indicadores permanecen legibles sobre las baldosas y los senderos. El santuario conserva su arquitectura y el centro del espejo sigue marcando la disponibilidad del Portal. Las capturas de la partida documentan la composición para revisión. [Estado y verificación](PROJECT_STATUS.md)

## E07-F1B · De la exploración a la introducción definitiva

Alan eligió **Santuario distante** para El despertar, aprobó el mural vivo de las tres creencias y la comparación de los dos obstáculos. El mural ilustra la secuencia de los tres apoyos, sin acciones de persuasión ni una ruta ganadora. Las miniaturas reproducen las vistas reales y el Sello conserva un acabado provisional hasta E07-F2. Cómo intervenir conserva su presentación. La preview mantiene **La falla suspendida** y los controles para recorrer el tiempo del mural. [Registro artístico](E07_F1_INTRODUCTION.md)
