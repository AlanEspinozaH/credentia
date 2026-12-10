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

- **Precalculación en superficies (`pygame.Surface`):** Todo el terreno base (`terrain`) y los remates superiores (`foreground`) se rasterizan una única vez al instanciar `Scenery`, evitando recalcular ruido o geometría en cada fotograma (`60 FPS`).
- **Generación procedural determinista:** Uso de `random.Random(seed)` con semilla fija para producir variaciones tonales de mampostería, grietas y polvo astral reproducibles entre ejecuciones.
- **Composición alfa (`SRCALPHA`):** Las sombras proyectadas por los muros (`WALLS`), los fragmentos flotantes en el vacío y los pedestales de los puntos de interés se componen mediante superficies con canal alfa (`RGBA`), preservando el contraste de los indicadores semánticos de `feedback.py`.
- **Proyección 2.5D simplificada:** Extrusión vertical en el borde inferior de cada plataforma y biseles superiores para sugerir espesor y suspensión sobre el abismo sin modificar las cajas de colisión 2D (`Box`).

## 3. API e integración con `game/prototype.py`

El módulo expone una interfaz compatible con `Ruins`:

```python
from game.scenery import Scenery

# En View.__init__:
self.scenery = Scenery(WINDOW_SIZE)

# En View.draw y View.draw_menu (capa base):
self.screen.blit(self.scenery.terrain, (0, 0))

# Opcional: después de dibujar personajes y obstáculos (sin tapar etiquetas/HUD):
self.screen.blit(self.scenery.foreground, (0, 0))