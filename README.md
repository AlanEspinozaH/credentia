# Credentia · E02

Prototipo académico de Computación Gráfica de la UNI, inspirado en «Tres personas hacen un tigre». Los cinco NPCs empiezan sin aceptar la proposición «Existe un paso transitable». Consigue el respaldo de tres, cruza la barrera y alcanza la salida en menos de 180 segundos. El tiempo sigue corriendo durante las conversaciones.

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
| E | Abrir o cerrar el panel de un NPC, recoger el fragmento o usar el mecanismo resaltado |
| 1–3 | Elegir la acción numerada en el panel |
| F3 | Mostrar u ocultar el radio de observación de E |
| R | Reiniciar desde el estado inicial |
| Esc | Cerrar el panel. Con el panel cerrado, salir del prototipo |

## Rutas para probar

- **A + B + E.** En el panel de A, compara las guías del muro. Recoge el fragmento de la zona de exploración al noroeste. Desde el lado derecho (este) de B, muéstrale el fragmento dentro del radio de E. Después, conversa con E. Si muestras el fragmento desde el lado izquierdo de B, puedes convencer a B y repetir la presentación desde el este para que E la vea.
- **A + D + C.** Compara las guías con A. Activa el mecanismo al sur y muéstrale a D la señal que dejó hacia el paso. Después, pide a C el respaldo conjunto de A y D desde su panel.

Con tres apoyos, atraviesa el paso central y llega a la salida a la derecha. Puedes pedir a un NPC convencido que retire su respaldo. Si quedan menos de tres, la barrera se cierra en cuanto el jugador queda fuera del paso. La observación de E usa distancia al punto de presentación y la memoria dura hasta el reinicio. El fragmento se puede mostrar varias veces.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q tests
.\.venv\Scripts\python.exe -m compileall -q main.py game tests
```

Las pruebas de reglas y movimiento usan un reloj simulado y pueden ejecutarse sin abrir una ventana. La comprensión de los diálogos y las señales está pendiente de una partida manual.

[Estado del proyecto](docs/PROJECT_STATUS.md) · [Reglas históricas de E01](docs/GAME_DESIGN.md) · [Diario de diseño de E01](docs/DESIGN_JOURNAL.md)
