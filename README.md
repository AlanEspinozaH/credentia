# Credentia · E05

Prototipo académico de Computación Gráfica de la UNI, inspirado en «Tres personas hacen un tigre». Consigue tres apoyos para **P1**, que abre el paso hacia la zona intermedia y bloquea la palanca del mecanismo de D. Investiga allí la pasarela y consigue otros tres apoyos para **P2**, que la estabiliza. Llega físicamente a la salida con ambos consensos vigentes antes de que transcurran 270 segundos. El reloj sigue corriendo durante las conversaciones.

## Instalación y ejecución

En PowerShell, desde la raíz del proyecto, usa Python 3.13.5. Si `.venv` ya tiene las dependencias, ejecuta directamente el último comando.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

| Control | Acción |
| --- | --- |
| WASD o flechas | Mover al jugador |
| E | Abrir o cerrar el panel de un NPC, interactuar con el objeto resaltado |
| Tab | Cambiar entre P1 y P2 dentro del panel |
| 1–4 | Elegir la acción numerada en el panel |
| F3 | Mostrar u ocultar el radio de observación de E |
| R | Reiniciar desde el estado inicial |
| Esc | Cerrar el panel. Con el panel cerrado, salir del prototipo |

## Rutas comprobadas

### E05 · Anticipar o recuperar la demostración

Abre los paneles con **E** y ciérralos con **E** o **Esc**. El tema inicial de cada panel es P1. Para una acción de P2, pulsa **Tab** antes del número.

1. **Apertura común.** Con A, elige **2 «Comparar las guías del muro»**. Recoge el fragmento al noroeste con **E**. Desde el lado este de B, elige **2 «Mostrar el fragmento»** para que E observe la presentación. Luego, con E, elige **1 «Conversar»**. A, B y E abren el Paso P1.
2. **Anticipación.** Antes de la apertura común, activa con **E** el mecanismo al sur. Después de abrir el paso, elige con D **2 «Señalar el mecanismo activado»**. D acepta a partir de la demostración guardada aunque ahora la palanca esté bloqueada. Cruza, recoge el plano, inspecciona los soportes y aplica la carga de prueba con **E**. Regresa al recinto inicial.
3. **Recuperación, como alternativa al paso 2.** Haz la apertura común sin activar el mecanismo. Cruza, recoge el plano, inspecciona los soportes y aplica la carga con **E**. Regresa completamente al recinto inicial. Con A, elige **3 «Pedir que retire su respaldo»** en P1. Al cerrarse el paso, activa el mecanismo con **E**. Con D, elige **2 «Señalar el mecanismo activado»** para recuperar P1. Con A, vuelve a elegir **2 «Comparar las guías del muro»** para sumar un cuarto apoyo.
4. **Final común.** Con B, elige **Tab → 2 «Mostrar el plano actualizado»**. A, D y E sostienen P1 cuando B reconsidera el fragmento. Con A, elige **Tab → 2 «Explicar la geometría de los soportes»** y con D **Tab → 2 «Reproducir la prueba de carga»**. Con los dos consensos vigentes, cruza el paso y la pasarela y llega a la salida.

La palanca siempre se bloquea al abrir P1, pero su bloqueo puede no costarte ninguna acción adicional. Activarla antes de abrir el paso deja preparada la demostración. La ruta de E03 **Conservar P1** permite ganar sin usarla, porque D acepta P2 mediante la prueba de carga de la zona intermedia.

### E04 · El cruce refuerza el paso

Abre cada diálogo con **E** y ciérralo con **E** o **Esc** antes de moverte. El panel abre en P1. Para una acción de P2, pulsa **Tab** al abrirlo.

1. En P1, elige con A **2 «Comparar las guías del muro»**. Recoge el fragmento al noroeste con **E** y elige con B **2 «Mostrar el fragmento»** desde su lado oeste. Así E no presencia la presentación. Antes de completar el consenso, activa el mecanismo al sur con **E** y elige con D **2 «Señalar el mecanismo activado»**. A, B y D abren el paso.
2. Con E, elige en P1 **2 «Pedir que observe el paso»**. Cruza completamente hacia la zona intermedia por la abertura del muro. El aviso «E te vio cruzar el paso» aparece con F3 apagado. Recoge el plano, inspecciona los soportes y aplica la carga de prueba, pulsando **E** en cada objeto. Regresa al recinto inicial.
3. Para conservar P1, elige con E **1 «Conversar»** en P1 y luego con B **Tab → 2 «Mostrar el plano actualizado»**. B retira su apoyo a P1 y A, D y E lo mantienen. Para probar la recuperación, invierte esas dos visitas. La revisión de B cierra el paso y la conversación posterior con E lo reabre.
4. Completa P2 con A **Tab → 2 «Explicar la geometría de los soportes»** y D **Tab → 2 «Reproducir la prueba de carga»**. Cruza el paso y la pasarela hasta la salida.

### Rutas conservadas de E03

Ambas rutas empiezan en **P1**. Compara las guías con A, recoge el fragmento al noroeste, muéstraselo a B desde su lado este dentro del radio de E y luego conversa con E. Cruza el paso, recoge el plano, inspecciona los soportes y aplica la carga de prueba. Regresa al recinto inicial.

- **Perder y recuperar P1.** Muéstrale el plano a B en P2. Al retirarse su apoyo a P1, activa el mecanismo al sur y señala su indicio a D en P1. Después, convence a A con la geometría de los soportes y a D con la prueba de carga, ambos en P2. P1 queda con A, D y E. P2 queda con A, B y D.
- **Conservar P1.** Antes de mostrarle el plano, describe a B las marcas del umbral en P1. Muéstrale entonces el plano en P2. Reproduce la prueba de carga con D desde el lado suroeste de D, dentro del radio de E, y conversa con E en P2. P1 conserva a A, B y E. P2 queda con B, D y E.

Con ambos consensos, cruza el paso y la pasarela hasta la salida. También puedes recuperar el respaldo de B describiendo las marcas después de que revise P1.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q tests
.\.venv\Scripts\python.exe -m compileall -q main.py game tests
```

Las pruebas de reglas y las simulaciones completas usan un reloj simulado y se ejecutan sin abrir una ventana. Queda pendiente comprobar con jugadores si las pistas permiten descubrir las rutas sin ayuda.

[Estado del proyecto](docs/PROJECT_STATUS.md) · [Reglas provisionales](docs/GAME_DESIGN.md) · [Diario de diseño](docs/DESIGN_JOURNAL.md)
