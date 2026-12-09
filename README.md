# Credentia · E01

Prototipo académico de Computación Gráfica de la UNI, inspirado en «Tres personas hacen un tigre». El objetivo es conseguir que tres NPCs distintos acepten la proposición «Existe un paso transitable», cruzar la barrera y llegar a la salida en menos de tres minutos.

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
| E | Cambiar la creencia del NPC resaltado |
| R | Reiniciar desde el estado inicial |
| Esc | Cerrar el prototipo |

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q main.py game tests
```

Las pruebas de reglas y movimiento usan un reloj simulado y pueden ejecutarse sin abrir una ventana.

[Reglas de E01](docs/GAME_DESIGN.md) · [Diario de diseño](docs/DESIGN_JOURNAL.md) · [Estado del proyecto](docs/PROJECT_STATUS.md)
