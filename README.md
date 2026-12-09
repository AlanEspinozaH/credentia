# Credentia · E03

Prototipo académico de Computación Gráfica de la UNI, inspirado en «Tres personas hacen un tigre». Consigue tres apoyos para **P1**, que abre el paso hacia la zona intermedia. Investiga allí la pasarela y consigue otros tres apoyos para **P2**, que la estabiliza. Llega físicamente a la salida con ambos consensos vigentes antes de que transcurran 270 segundos. El reloj sigue corriendo durante las conversaciones.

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
