# Credentia — El umbral de las certezas

Credentia es un videojuego académico de Computación Gráfica de la UNI inspirado en «Tres personas hacen un tigre». Despiertas en el **Recinto del Olvido**, suspendido sobre el vacío. Baja el **Puente** para entrar al **Templo de las Certezas**, abre el **Portón** y alcanza el **Portal del Velo** en el **Horizonte Desconocido** con ambos consensos vigentes.

## Instalación y ejecución

Entorno de referencia: Windows 11, PowerShell, Git y Python 3.13.5 de 64 bits con el lanzador `py`. Pygame 2.6.1 es la única dependencia directa para jugar. Cuando la rama de entrega esté disponible en GitHub, clónala con estos comandos.

```powershell
git clone --branch release/final-submission https://github.com/AlanEspinozaH/credentia.git
Set-Location credentia
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

En una copia que ya esté en la rama de entrega, comienza por la creación del entorno. Con las dependencias instaladas, ejecuta `main.py` desde la raíz.

## Cómo jugar

Cada creencia requiere el apoyo de **tres personajes distintos**. Acércate con **WASD** o las flechas y pulsa **E** para conversar o examinar un objeto. Usa **Tab** durante la conversación para elegir qué creencia defender. La partida dura hasta **270 segundos**, incluidos diálogos, diario y confirmaciones. Ganas al alcanzar el Portal con ambos consensos activos antes de que se agote el tiempo.

La ventana se puede maximizar o redimensionar desde sus bordes. **F11** alterna entre la ventana y la pantalla completa de escritorio. La escena conserva su proporción 16:9 y aparece centrada con bandas oscuras cuando queda espacio sobrante.

| Control | Acción |
| --- | --- |
| WASD o flechas | Mover al jugador |
| Enter o Espacio | Avanzar una ficha de la introducción o comenzar desde la última |
| Flecha izquierda | Retroceder una ficha en la introducción |
| S | Omitir la introducción y comenzar la partida |
| E | Abrir o cerrar el panel de un personaje, interactuar con el objeto resaltado |
| Tab | Alternar «Bajar el puente» y «Abrir el portón» en el diálogo |
| 1–4 | Elegir la acción numerada en el panel |
| J | Abrir o cerrar el diario de vestigios, demostraciones y recuerdos |
| M | Activar o silenciar la música y los efectos sonoros |
| F3 | Mostrar u ocultar el radio de observación del testigo |
| F11 | Alternar pantalla completa y modo ventana |
| R | Reiniciar la partida directamente en el recinto |
| Enter | Confirmar una retirada de apoyo |
| Esc | Cancelar una retirada, cerrar el diálogo o el diario, o salir |

Junto a cada personaje, los iconos del Puente y el Portón muestran su postura por separado. **+** verde indica aceptación, **?** rosa duda y **−** rojo intenso rechazo. Consulta las reglas de persuasión, retirada de apoyos y cierre seguro en [GAME_DESIGN.md](docs/GAME_DESIGN.md).

Los apoyos nuevos y perdidos resaltan al personaje, la creencia y su contador. Un consenso nuevo ilumina el obstáculo correspondiente. Si se pierde, el aviso indica si el cierre está diferido. El primer hallazgo de un vestigio o la primera demostración se marca en dorado. La introducción y el diario indican el estado del audio. Con el audio silenciado o sin dispositivo se mantienen las señales visuales.

La banda sonora se carga desde `game/assets/audio/audio-credentia.mp3` y se reproduce una vez desde que arranca el reloj, también si omites la introducción. Sigue avanzando durante el diálogo, el diario, las confirmaciones y el silencio. **R** reinicia la pista y conserva el silencio elegido. La música se desvanece al ganar y se detiene al perder o salir. El ajuste inicial `MUSIC_VOLUME` es 0,35 en `game/sound.py`. Si el MP3 no está disponible o no se puede reproducir, el juego continúa con los efectos cuando el mezclador está disponible.

La pista se editó manualmente en Audacity. Su procedencia y los permisos pendientes se detallan en [Créditos y recursos](docs/PROJECT_STATUS.md#créditos-y-recursos).

## Rutas comprobadas

### E05 · Anticipar o recuperar la demostración

Cada partida empieza con **Puente (P1)** como tema. La primera recogida del **Plano del templo** selecciona **Portón (P2)**. Pulsa **Tab** si la opción pertenece a la otra pestaña.

1. **Apertura común.** Con A, elige **2 «Comparar las guías del puente»**. Recoge el fragmento al noroeste con **E**. Desde el lado este de B, elige **2 «Mostrar el fragmento»** para que E observe la presentación. Luego, con E, elige **1 «Conversar»**. A, B y E bajan el puente.
2. **Anticipación.** Acciona la máquina al sur con **E** antes de obtener el consenso. Cuando baje el puente, elige con D **2 «Señalar el mecanismo activado»**. En el templo, recoge el Plano del templo, inspecciona los Soportes del portón y prueba el Contrapeso del portón con **E**. Regresa al recinto.
3. **Recuperación, como alternativa a la anticipación.** Baja el puente con A, B y E, explora los tres objetos del templo y regresa al recinto antes de accionar la máquina. Con A, cambia a **Puente**, elige **3 «Retirar apoyo al puente»** y confirma con **Enter**. Cuando se alce, acciona la máquina con **E**. Con D, elige **2 «Señalar el mecanismo activado»**. Con A, vuelve a elegir **2 «Comparar las guías del puente»** para sumar un cuarto apoyo.
4. **Final común.** Selecciona **Portón**. Con B, elige **2 «Mostrar el plano del templo»**. A, D y E sostienen P1 cuando B reconsidera el fragmento. Con A, elige **2 «Explicar los soportes del portón»** y con D **2 «Explicar la prueba del contrapeso»**. Cruza el puente y el portón y alcanza el Portal del Velo.

Activar la palanca antes de bajar el puente deja preparada la demostración. La ruta de E03 **Conservar P1** permite ganar prescindiendo de ella, porque D acepta P2 mediante la prueba de carga del templo.

### E04 · El cruce refuerza la creencia del puente

1. En P1, convence a A con las guías y muestra el fragmento a B desde su lado oeste. Acciona la máquina con **E** y elige con D **2 «Señalar el mecanismo activado»**. A, B y D bajan el puente.
2. Con E, elige en **Puente** la opción **2 «Pedir que observe el puente»**. Crúzalo por completo. Recoge el Plano del templo, inspecciona los Soportes del portón y prueba el Contrapeso del portón con **E**. Regresa al recinto.
3. Elige con E **1 «Conversar»** en **Puente** y luego con B **2 «Mostrar el plano del templo»** en **Portón**. B retira su apoyo a P1 y A, D y E lo mantienen. Si inviertes esas visitas, el puente se alza y la conversación posterior con E lo hace descender de nuevo.
4. Completa **Portón** con A **2 «Explicar los soportes del portón»** y D **2 «Explicar la prueba del contrapeso»**. Cruza hacia el Portal del Velo.

### Rutas conservadas de E03

Ambas rutas empiezan en **P1** con A, B y E. Cruza el puente, recoge el Plano del templo, inspecciona los Soportes del portón y prueba el Contrapeso del portón. Regresa al recinto.

- **Perder y recuperar P1.** Muéstrale el plano a B en P2. Al retirarse su apoyo a P1, activa el mecanismo al sur y señala su indicio a D en P1. Después, convence a A con la geometría de los soportes y a D con la prueba de carga, ambos en P2. P1 queda con A, D y E. P2 queda con A, B y D.
- **Conservar P1.** Antes de mostrarle el plano, describe a B las marcas del puente en P1. Muéstrale entonces el plano en P2. Reproduce la prueba de carga con D desde su lado suroeste, dentro del radio de E, y conversa con E en P2. P1 conserva a A, B y E. P2 queda con B, D y E.

Con ambos consensos, cruza el puente y el portón y entra al Portal del Velo. También puedes recuperar el respaldo de B describiendo las marcas después de que revise P1.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q tests
.\.venv\Scripts\python.exe -m compileall -q main.py game tests
```

Las pruebas de reglas y las simulaciones de rutas usan un reloj simulado. El [estado del proyecto](docs/PROJECT_STATUS.md#verificación) recoge los resultados y las validaciones pendientes.

[Estado del proyecto](docs/PROJECT_STATUS.md) · [Reglas del juego](docs/GAME_DESIGN.md) · [Técnicas gráficas](docs/GRAPHICS.md) · [Diario de diseño](docs/DESIGN_JOURNAL.md)
