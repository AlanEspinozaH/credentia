# E07-C — Arquitectura de ruinas, texturas y profundidad visual

**Módulo:** `game/scenery.py`  
**Pruebas:** `tests/test_e07_scenery.py`  
**Resolución:** `960 × 540`  

## 1. Objetivo y alcance

Transformar el diagrama geométrico inicial en un entorno coherente con la dirección artística de *Credentia* (*pixel art metafísico*: ruinas antiguas suspendidas sobre el vacío), diferenciando visualmente las tres regiones del mapa sin alterar las hitboxes, el temporizador ni las reglas de consenso.

### Zonas representadas
1. **Recinto del Olvido (`x: 20..462`):** Lajas irregulares erosionadas, grietas estáticas, bordes quebrados hacia el abismo y marcas rituales tenues alrededor del punto de aparición (`SPAWN`) y la máquina ancestral.
2. **Templo de las Certezas (`x: 498..720`):** Sillería regular, corredor procesional alineado con el Puente y el Portón, e incrustaciones geométricas en el eje central.
3. **Horizonte desconocido (`x: 790..940`):** Plataforma monolítica aislada con anillos concéntricos y ejes cardinales que enmarcan el **Portal del Velo** (`EXIT`).

## 2. Fundamentos de Computación Gráfica aplicados

- **Precalculación en superficies (`pygame.Surface`):** El terreno base (`terrain`) y los remates superiores (`foreground`) se rasterizan al instanciar `Scenery`. El bucle reutiliza ambas superficies y limita su frecuencia a 60 fotogramas por segundo.
- **Generación procedural determinista:** Uso de `random.Random(seed)` con semilla fija para producir variaciones tonales de mampostería, grietas y polvo astral reproducibles entre ejecuciones.
- **Composición alfa (`SRCALPHA`):** Las sombras proyectadas por los muros (`WALLS`), los fragmentos flotantes en el vacío y los pedestales de los puntos de interés se componen mediante superficies con canal alfa (`RGBA`), preservando el contraste de los indicadores semánticos de `feedback.py`.
- **Proyección 2.5D simplificada:** Extrusión vertical en el borde inferior de cada plataforma y biseles superiores para sugerir espesor y suspensión sobre el abismo sin modificar las cajas de colisión 2D (`Box`).

## 3. Integración y capturas

`View` instancia `Scenery` al iniciar. La introducción usa el terreno como fondo. Durante la partida, el terreno queda debajo de personajes y estructuras, y el primer plano se dibuja antes de los rótulos y paneles. [Orden de dibujo](GRAPHICS.md#composición-final-de-e07-c-con-las-estructuras)

La vista independiente se abre con `.\.venv\Scripts\python.exe -m game.scenery`. **G** alterna las guías y **Esc** sale. Para regenerar capturas sin modificar las evidencias versionadas, indica una ruta de salida local.

```powershell
.\.venv\Scripts\python.exe -m game.scenery --capture .pytest_cache/e07c_scenery.png
```

Capturas de E07-C en la entrega: [vista interactiva](screenshots/e07c_preview.png), [terreno](screenshots/e07c_scenery.png) y [guías de colisión](screenshots/e07c_scenery_guides.png).
