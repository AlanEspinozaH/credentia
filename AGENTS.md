# AGENTS.md — Credentia

## 1. Contexto

Credentia es un videojuego académico de Computación Gráfica de la UNI, inspirado en el proverbio «Tres personas hacen un tigre».

Repositorio: https://github.com/AlanEspinozaH/credentia

Directorio local: C:\Users\USUARIO\Documents\UNI\credentia

Corriente creativa: un universo metafísico donde las creencias colectivas pueden modificar la realidad. El consenso de tres NPCs distintos puede desencadenar transformaciones del mundo con consecuencias jugables.

El desarrollo es experimental. Historia, personajes, ambientación, estética y leyes metafísicas definitivas permanecen abiertas.

Chrono Trigger es una referencia de principios de diseño, no una fuente de código, personajes ni assets.

## 2. Entorno

- Windows 11, PowerShell y VS Code.
- Python 3.13.5 x64.
- Pygame 2.6.1.
- Pytest 9.2.0.
- Entorno virtual .venv.
- Git y GitHub.
- PyOpenGL opcional, únicamente si se justifica.

Utilizar preferiblemente el intérprete .venv/Scripts/python.exe. No modificar versiones ni instalar dependencias innecesarias.

## 3. Restricciones académicas

El videojuego final debe:

- Utilizar Pygame.
- Durar como máximo cinco minutos por partida, incluidos diálogos y pausas.
- Tener condiciones de victoria y derrota.
- Presentar reglas claras y jugabilidad comprensible.
- Ser accesible a estudiantes universitarios sin preparación previa.
- Demostrar una línea gráfica coherente.
- Relacionar significativamente sus mecánicas con el proverbio.

La exposición dura siete minutos. Los entregables incluyen GitHub y una demo del videojuego siendo jugado.

## 4. Dirección creativa

- Preservar la creatividad y decisiones del autor.
- No definir unilateralmente historia, personajes, estética ni mecánicas centrales.
- Diferenciar hipótesis, experimentos y decisiones definitivas.
- Utilizar elementos provisionales cuando faciliten la experimentación.
- No convertir las conversaciones en un simple examen filosófico.
- Preferir interacciones deterministas y comprobables.
- No depender de APIs de inteligencia artificial durante la ejecución.
- Priorizar decisiones interesantes frente a cantidad de funcionalidades.

## 5. Arquitectura evolutiva

Mantener una arquitectura modular proporcional al alcance.

Principios:

- Separar reglas del juego, estado del mundo, entrada y renderizado.
- Evitar que la lógica metafísica dependa de Pygame.
- Utilizar delta time para el movimiento y las animaciones.
- Utilizar un reloj monotónico para controlar la duración de la partida.
- Normalizar el movimiento diagonal.
- Evitar dependencias circulares y variables globales mutables innecesarias.
- Favorecer funciones y componentes pequeños con responsabilidades claras.
- Añadir módulos únicamente cuando exista una necesidad concreta.
- Evitar sobre-diseño, frameworks innecesarios y abstracciones prematuras.
- Refactorizar cuando las nuevas funcionalidades lo justifiquen.

La estructura de directorios puede evolucionar. No imponer patrones arquitectónicos complejos desde el inicio.

## 6. Computación Gráfica

Aplicar técnicas gráficas cuando aporten valor real al videojuego.

Considerar transformaciones, interpolación, composición alfa, máscaras, partículas, texturas, sistemas L, proyecciones, shaders e iluminación.

No incorporar técnicas únicamente para aumentar la cantidad de temas académicos utilizados.

Explicar su fundamento matemático, implementación y utilidad jugable.

Mantener coherencia entre la representación gráfica y las propiedades físicas del mundo.

## 7. Reutilización de código

Repositorio anterior de referencia:
https://github.com/BiancaMT957/supervivencia-universitaria/tree/dev-alan

Otras referencias:
https://github.com/AlanEspinozaH/Compu-Grafica
https://github.com/cdiazcs/GameJourneyFC

No copiar código ni assets sin verificar previamente su autoría, permisos, licencias y compatibilidad con las reglas académicas.

Evaluar si resulta más conveniente adaptar un componente o implementarlo nuevamente.

Documentar toda reutilización autorizada.

## 8. Pruebas y calidad

Utilizar Pytest para validar las reglas principales.

Priorizar pruebas de consenso, estados, movimiento, colisiones, temporizador, victoria, derrota y reinicio.

No confundir pruebas automatizadas con validación visual o pruebas de jugabilidad.

No inventar resultados ni afirmar que una funcionalidad fue comprobada si no se ejecutaron las verificaciones correspondientes.

Conservar el comportamiento previamente validado durante las refactorizaciones.

## 9. Flujo de trabajo

Antes de implementar:

1. Inspeccionar el código existente.
2. Identificar el objetivo concreto de la iteración.
3. Presentar un plan breve.
4. Identificar riesgos y archivos afectados.

Durante la implementación:

- Realizar cambios pequeños y verificables.
- Respetar las decisiones creativas aprobadas.
- No introducir funcionalidades ajenas a la tarea.
- Mantener el proyecto ejecutable.
- Actualizar las pruebas correspondientes.

Después de implementar:

1. Informar archivos creados y modificados.
2. Explicar decisiones técnicas relevantes.
3. Mostrar comandos de ejecución.
4. Informar resultados reales de pruebas.
5. Identificar limitaciones, errores y pendientes.
6. Proponer una siguiente iteración pequeña.

## 10. Documentación y Git

Mantener progresivamente README.md y los documentos necesarios en docs/.

Registrar decisiones creativas, experimentos, arquitectura, fundamentos gráficos, procedencia de assets y pruebas.

Diferenciar las propuestas del asistente de las decisiones adoptadas por el autor.

No incluir .venv, cachés, credenciales ni archivos temporales en Git.

No realizar commits, push, operaciones destructivas ni cambios en repositorios remotos sin autorización explícita.

Trabajar exclusivamente dentro de Credentia y respetar los cambios existentes.

## 11. Optimización de recursos

Optimizar el consumo de tokens sin perjudicar la calidad.

- Consultar únicamente los archivos relevantes para cada tarea.
- Evitar inspeccionar .venv, cachés y archivos generados.
- No repetir análisis previamente documentados.
- Mantener PROJECT_STATUS.md actualizado y conciso.
- Realizar cambios pequeños y verificables.
- Ejecutar pruebas específicas y, al finalizar, la suite completa cuando corresponda.
- Evitar refactorizaciones ajenas al objetivo.
- No utilizar subagentes ni paralelización innecesariamente.
- Presentar informes finales concisos con cambios, pruebas, limitaciones y pendientes.
- Ampliar el análisis únicamente cuando la complejidad técnica lo justifique.