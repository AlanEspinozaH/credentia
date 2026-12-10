from __future__ import annotations

from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import pygame

from game.player import Box
from game.world import (
    BOUNDS,
    BRIDGE,
    EVIDENCE,
    EXIT,
    GATE,
    INSPECTION,
    LOAD_TEST,
    MECHANISM,
    PLAN,
    SPAWN,
    WALLS,
)

# Paleta base compatible con ruins.py y feedback.py (sin invadir colores semánticos)
BACKGROUND = (18, 17, 29)
VOID_TOP = (10, 12, 22)
VOID_BOTTOM = (16, 22, 34)
STONE_DARK = (38, 41, 52)
STONE_MID = (56, 61, 74)
STONE_LIGHT = (78, 84, 98)
IVORY_TRIM = (176, 174, 168)
TEAL_VEIN = (54, 108, 114)
GOLD_INLAY = (146, 126, 86)
VIOLET_MIST = (88, 72, 126)
SHADOW_RGBA = (7, 8, 15, 118)
EDGE_HIGHLIGHT_RGBA = (158, 166, 182, 55)


def screen_rect(box: Box) -> pygame.Rect:
    return pygame.Rect(
        round(box.left),
        round(box.top),
        round(box.right - box.left),
        round(box.bottom - box.top),
    )


def _clamp_rgb(r: float, g: float, b: float) -> tuple[int, int, int]:
    return (
        max(0, min(255, round(r))),
        max(0, min(255, round(g))),
        max(0, min(255, round(b))),
    )


def _diamond_points(center: tuple[float, float], rx: float, ry: float) -> tuple[tuple[int, int], ...]:
    x, y = center
    return (
        (round(x), round(y - ry)),
        (round(x + rx), round(y)),
        (round(x), round(y + ry)),
        (round(x - rx), round(y)),
    )


class Scenery:
    """Capa de escenario procedural precalculada para E07-C (Credentia).

    Expone `.terrain` (Surface opaca 960x540) y `.foreground` (Surface SRCALPHA)
    manteniendo compatibilidad directa con la API de `Ruins` sin alterar hitboxes.
    """

    def __init__(self, size: tuple[int, int] = (960, 540), seed: int = 2026):
        self.size = size
        self.seed = seed
        self._rng = Random(seed)

        self.terrain = pygame.Surface(size).convert()
        self.foreground = pygame.Surface(size, pygame.SRCALPHA)

        self._build_void_backdrop()
        self._build_floating_fragments()
        self._build_platforms()
        self._build_ruin_walls()
        self._build_landmark_pedestals()
        self._build_foreground_details()

    # ------------------------------------------------------------------
    # 1. Vacío profundo y atmósfera metafísica
    # ------------------------------------------------------------------
    def _build_void_backdrop(self) -> None:
        w, h = self.size
        self.terrain.fill(BACKGROUND)

        # Gradiente vertical dentro de BOUNDS para sugerir abismo profundo
        bounds_rect = screen_rect(BOUNDS)
        for y in range(bounds_rect.top, bounds_rect.bottom):
            t = (y - bounds_rect.top) / max(1, bounds_rect.height - 1)
            color = _clamp_rgb(
                VOID_TOP[0] + (VOID_BOTTOM[0] - VOID_TOP[0]) * t,
                VOID_TOP[1] + (VOID_BOTTOM[1] - VOID_TOP[1]) * t,
                VOID_TOP[2] + (VOID_BOTTOM[2] - VOID_TOP[2]) * t,
            )
            pygame.draw.line(self.terrain, color, (bounds_rect.left, y), (bounds_rect.right - 1, y))

        # Polvo astral estático y grietas dimensionales tenues en el vacío
        void_layer = pygame.Surface(self.size, pygame.SRCALPHA)
        for _ in range(95):
            px = self._rng.randint(bounds_rect.left + 8, bounds_rect.right - 8)
            py = self._rng.randint(bounds_rect.top + 8, bounds_rect.bottom - 8)
            alpha = self._rng.randint(18, 65)
            tint = TEAL_VEIN if self._rng.random() < 0.35 else IVORY_TRIM
            radius = 1 if self._rng.random() < 0.8 else 2
            pygame.draw.circle(void_layer, (*tint, alpha), (px, py), radius)

        # Ondas/grietas sutiles debajo de los abismos del Puente y del Portón
        for chasm_box in (GATE, BRIDGE):
            cx = round((chasm_box.left + chasm_box.right) / 2)
            for idx in range(5):
                y = bounds_rect.top + 36 + idx * 82
                span = 18 + (idx % 3) * 7
                pygame.draw.line(
                    void_layer,
                    (*TEAL_VEIN, 34),
                    (cx - span, y),
                    (cx + span, y + 6),
                    1,
                )

        self.terrain.blit(void_layer, (0, 0))
        pygame.draw.rect(self.terrain, STONE_MID, bounds_rect, width=1)

    def _build_floating_fragments(self) -> None:
        """Dibuja bloques de piedra suspendidos en los abismos para dar profundidad."""
        frag_layer = pygame.Surface(self.size, pygame.SRCALPHA)
        abyss_zones = (
            pygame.Rect(round(GATE.left) + 3, round(BOUNDS.top) + 12, round(GATE.right - GATE.left) - 6, round(BOUNDS.bottom - BOUNDS.top) - 24),
            pygame.Rect(round(BRIDGE.left) + 6, round(BOUNDS.top) + 12, round(BRIDGE.right - BRIDGE.left) - 12, round(BOUNDS.bottom - BOUNDS.top) - 24),
        )
        for zone in abyss_zones:
            for _ in range(7):
                fw = self._rng.randint(8, 16)
                fh = self._rng.randint(6, 12)
                fx = self._rng.randint(zone.left, max(zone.left, zone.right - fw))
                fy = self._rng.randint(zone.top, max(zone.top, zone.bottom - fh))
                # Evitar dibujar justo sobre el eje central de cruce para no confundir con suelo
                if abs((fy + fh / 2) - 288) < 42:
                    continue
                pygame.draw.rect(frag_layer, (24, 29, 42, 165), (fx, fy, fw, fh), border_radius=2)
                pygame.draw.line(frag_layer, (*STONE_LIGHT, 55), (fx + 1, fy + 1), (fx + fw - 2, fy + 1), 1)
        self.terrain.blit(frag_layer, (0, 0))

    # ------------------------------------------------------------------
    # 2. Plataformas transitables (3 zonas con identidad visual propia)
    # ------------------------------------------------------------------
    def _build_platforms(self) -> None:
        # Zona 1: Recinto del Olvido (piedra antigua erosionada)
        recinto = screen_rect(Box(BOUNDS.left, BOUNDS.top, GATE.left, BOUNDS.bottom))
        self._draw_platform_extrusion(recinto, depth=12)
        self._render_recinto_floor(recinto)

        # Zona 2: Templo de las Certezas (sillería geométrica y simetría)
        templo = screen_rect(Box(GATE.right, BOUNDS.top, BRIDGE.left, BOUNDS.bottom))
        self._draw_platform_extrusion(templo, depth=14)
        self._render_templo_floor(templo)

        # Zona 3: Horizonte desconocido (plataforma monolítica aislada)
        horizonte = screen_rect(Box(BRIDGE.right, BOUNDS.top, BOUNDS.right, BOUNDS.bottom))
        self._draw_platform_extrusion(horizonte, depth=16)
        self._render_horizonte_floor(horizonte)

    def _draw_platform_extrusion(self, rect: pygame.Rect, depth: int = 12) -> None:
        """Borde inferior en perspectiva 2.5D que separa la plataforma del vacío."""
        ext = pygame.Surface((rect.width, depth + 6), pygame.SRCALPHA)
        # Sombra proyectada al abismo
        pygame.draw.rect(ext, (6, 7, 13, 190), (2, depth, rect.width - 4, 6), border_radius=2)
        # Cara frontal de piedra cortada
        pygame.draw.rect(ext, (29, 32, 43, 245), (0, 0, rect.width, depth))
        for x in range(6, rect.width - 4, 18):
            h_crack = self._rng.randint(4, depth - 2)
            pygame.draw.line(ext, (20, 22, 31, 220), (x, 1), (x + self._rng.randint(-2, 2), h_crack), 1)
        pygame.draw.line(ext, (*STONE_LIGHT, 95), (0, 0), (rect.width - 1, 0), 1)
        self.terrain.blit(ext, (rect.left, rect.bottom - 2))

    def _render_recinto_floor(self, floor: pygame.Rect) -> None:
        base = (41, 42, 53)
        pygame.draw.rect(self.terrain, base, floor)
        self.terrain.set_clip(floor)

        tile_w, tile_h = 44, 30
        for row, y in enumerate(range(floor.top, floor.bottom, tile_h)):
            offset = (row % 2) * (tile_w // 2)
            for x in range(floor.left - offset, floor.right, tile_w):
                delta = self._rng.randint(-4, 5)
                tone = _clamp_rgb(base[0] + delta, base[1] + delta, base[2] + delta + 1)
                tile = pygame.Rect(x + 1, y + 1, tile_w - 2, tile_h - 2)
                pygame.draw.rect(self.terrain, tone, tile, border_radius=2)
                # Bisel superior sutil
                pygame.draw.line(
                    self.terrain,
                    _clamp_rgb(tone[0] + 8, tone[1] + 8, tone[2] + 9),
                    (tile.left + 2, tile.top + 1),
                    (tile.right - 3, tile.top + 1),
                    1,
                )
                # Grietas orgánicas ocasionales
                if self._rng.random() < 0.22:
                    cx = tile.left + self._rng.randint(8, tile.width - 10)
                    cy = tile.top + self._rng.randint(6, tile.height - 8)
                    pts = [
                        (cx, cy),
                        (cx + self._rng.randint(-6, 7), cy + self._rng.randint(4, 9)),
                        (cx + self._rng.randint(-8, 8), cy + self._rng.randint(10, 16)),
                    ]
                    pygame.draw.lines(self.terrain, (31, 32, 41), False, pts, 1)

        # Círculo ritual tenue alrededor del punto de aparición (SPAWN)
        spawn_pt = (round(SPAWN[0]), round(SPAWN[1]))
        pygame.draw.circle(self.terrain, (49, 53, 66), spawn_pt, 34, width=1)
        pygame.draw.polygon(self.terrain, (52, 57, 71), _diamond_points(spawn_pt, 24, 24), width=1)

        # Hendidura energética sutil entre la Máquina Ancestral y el borde del Puente
        mech_pt = (round(MECHANISM.position[0]), round(MECHANISM.position[1]))
        joint_pt = (round(GATE.left) - 4, round(GATE.bottom) + 18)
        pygame.draw.lines(self.terrain, (32, 36, 46), False, (mech_pt, (mech_pt[0], joint_pt[1]), joint_pt), 4)

        self.terrain.set_clip(None)
        self._draw_platform_border(floor, broken_edges=True)

    def _render_templo_floor(self, floor: pygame.Rect) -> None:
        base = (44, 47, 59)
        pygame.draw.rect(self.terrain, base, floor)
        self.terrain.set_clip(floor)

        # Sillería regular más refinada que el Recinto
        tile_w, tile_h = 36, 36
        for y in range(floor.top, floor.bottom, tile_h):
            for x in range(floor.left, floor.right, tile_w):
                delta = self._rng.randint(-2, 3)
                tone = _clamp_rgb(base[0] + delta, base[1] + delta + 1, base[2] + delta + 2)
                tile = pygame.Rect(x + 1, y + 1, tile_w - 2, tile_h - 2)
                pygame.draw.rect(self.terrain, tone, tile)
                pygame.draw.rect(self.terrain, (51, 55, 68), tile, width=1)

        # Pasillo procesional central alineado con Puente (y=244..332) y Portón
        corridor = pygame.Rect(floor.left, round(GATE.top), floor.width, round(GATE.bottom - GATE.top))
        pygame.draw.rect(self.terrain, (49, 53, 66), corridor)
        pygame.draw.line(self.terrain, (66, 73, 88), (corridor.left, corridor.top), (corridor.right, corridor.top), 1)
        pygame.draw.line(self.terrain, (66, 73, 88), (corridor.left, corridor.bottom - 1), (corridor.right, corridor.bottom - 1), 1)

        # Motivos geométricos incrustados en el eje central del Templo
        cx = floor.centerx
        cy = corridor.centery
        pygame.draw.polygon(self.terrain, (63, 74, 86), _diamond_points((cx, cy), 44, 34), width=1)
        pygame.draw.polygon(self.terrain, (58, 82, 89), _diamond_points((cx, cy), 26, 20), width=1)
        pygame.draw.line(self.terrain, (58, 76, 84), (floor.left + 12, cy), (floor.right - 12, cy), 1)

        self.terrain.set_clip(None)
        self._draw_platform_border(floor, broken_edges=False)

    def _render_horizonte_floor(self, floor: pygame.Rect) -> None:
        base = (43, 47, 60)
        pygame.draw.rect(self.terrain, base, floor)
        self.terrain.set_clip(floor)

        # Lajas radiales / concéntricas en torno al Portal del Velo (EXIT)
        exit_rect = screen_rect(EXIT)
        center = exit_rect.center

        for y in range(floor.top, floor.bottom, 32):
            for x in range(floor.left, floor.right, 32):
                delta = self._rng.randint(-2, 3)
                tone = _clamp_rgb(base[0] + delta, base[1] + delta, base[2] + delta + 2)
                pygame.draw.rect(self.terrain, tone, (x + 1, y + 1, 30, 30))

        # Anillos rituales y líneas cardinales que enmarcan el Portal sin competir con su brillo
        for radius, width in ((68, 1), (54, 2)):
            pygame.draw.circle(self.terrain, (62, 68, 86), center, radius, width=width)
        pygame.draw.polygon(self.terrain, (68, 72, 92), _diamond_points(center, 62, 62), width=1)

        # Ejes de enfoque hacia el portal
        pygame.draw.line(self.terrain, (64, 72, 90), (floor.left, center[1]), (exit_rect.left - 8, center[1]), 1)
        pygame.draw.line(self.terrain, (64, 72, 90), (center[0], floor.top + 14), (center[0], exit_rect.top - 10), 1)
        pygame.draw.line(self.terrain, (64, 72, 90), (center[0], exit_rect.bottom + 10), (center[0], floor.bottom - 14), 1)

        self.terrain.set_clip(None)
        self._draw_platform_border(floor, broken_edges=False)

    def _draw_platform_border(self, floor: pygame.Rect, *, broken_edges: bool) -> None:
        pygame.draw.rect(self.terrain, STONE_LIGHT, floor, width=1)
        # Borde luminoso superior para lectura clara del límite con el vacío
        pygame.draw.line(self.terrain, (108, 114, 128), (floor.left + 1, floor.top), (floor.right - 2, floor.top), 1)
        if broken_edges:
            # Muescas discretas en los bordes exteriores que no alteran la colisión
            for _ in range(10):
                ny = self._rng.randint(floor.top + 18, floor.bottom - 18)
                pygame.draw.line(self.terrain, VOID_BOTTOM, (floor.right - 1, ny), (floor.right - 3, ny + 2), 2)

    # ------------------------------------------------------------------
    # 3. Muros arquitectónicos y ruinas (respetan exactamente WALLS)
    # ------------------------------------------------------------------
    def _build_ruin_walls(self) -> None:
        shadow_layer = pygame.Surface(self.size, pygame.SRCALPHA)

        for wall in WALLS:
            rect = screen_rect(wall)
            # Sombra proyectada hacia la derecha y abajo
            shadow_rect = pygame.Rect(rect.left + 4, rect.top + 4, rect.width + 4, rect.height + 3)
            pygame.draw.rect(shadow_layer, SHADOW_RGBA, shadow_rect, border_radius=2)

            is_gate_wall = round(wall.left) == round(GATE.left)
            if is_gate_wall:
                self._draw_broken_pillar_wall(rect)
            else:
                self._draw_temple_buttress_wall(rect)

        self.terrain.blit(shadow_layer, (0, 0))

    def _draw_broken_pillar_wall(self, rect: pygame.Rect) -> None:
        """Muros estrechos junto al Puente: mampostería quebrada y refuerzos de piedra."""
        pygame.draw.rect(self.terrain, STONE_MID, rect)
        block_h = 22
        for idx, y in enumerate(range(rect.top, rect.bottom, block_h)):
            h = min(block_h, rect.bottom - y)
            shade = 4 if idx % 2 == 0 else -4
            col = _clamp_rgb(STONE_MID[0] + shade, STONE_MID[1] + shade, STONE_MID[2] + shade)
            pygame.draw.rect(self.terrain, col, (rect.left + 1, y + 1, rect.width - 2, max(1, h - 2)))
            pygame.draw.line(self.terrain, STONE_DARK, (rect.left, y), (rect.right - 1, y), 1)
            # Detalle de talla diagonal
            if h >= 14:
                pygame.draw.line(
                    self.terrain,
                    STONE_LIGHT,
                    (rect.left + 5, y + 5),
                    (rect.right - 6, y + h - 6),
                    1,
                )
        pygame.draw.rect(self.terrain, STONE_LIGHT, rect, width=2)
        # Remate en el extremo que da al paso del puente
        cap_y = rect.bottom - 8 if rect.bottom <= GATE.top + 2 else rect.top
        pygame.draw.rect(self.terrain, (96, 102, 118), (rect.left - 1, cap_y, rect.width + 2, 8))

    def _draw_temple_buttress_wall(self, rect: pygame.Rect) -> None:
        """Muros anchos junto al Portón: contrafuertes monumentales con canal central."""
        pygame.draw.rect(self.terrain, (52, 56, 69), rect)
        # Canal arquitectónico central (mantiene la lectura del doble muro del Templo)
        channel = pygame.Rect(rect.centerx - 4, rect.top + 2, 8, rect.height - 4)
        pygame.draw.rect(self.terrain, (26, 29, 40), channel)

        for y in range(rect.top + 12, rect.bottom - 10, 26):
            # Ménsulas laterales
            pygame.draw.rect(self.terrain, STONE_MID, (rect.left + 4, y - 5, 16, 10), border_radius=1)
            pygame.draw.rect(self.terrain, STONE_MID, (rect.right - 20, y - 5, 16, 10), border_radius=1)
            # Rombo grabado sobre el canal
            pygame.draw.polygon(self.terrain, STONE_LIGHT, _diamond_points((rect.centerx, y), 11, 5), width=1)

        pygame.draw.rect(self.terrain, STONE_LIGHT, rect, width=2)

    # ------------------------------------------------------------------
    # 4. Pedestales y marcos sutiles bajo los puntos de interés
    # ------------------------------------------------------------------
    def _build_landmark_pedestals(self) -> None:
        """Añade zócalos discretos bajo objetos fijos sin parecer objetos extra."""
        pedestal_layer = pygame.Surface(self.size, pygame.SRCALPHA)
        for landmark, radius in (
            (EVIDENCE, 16),
            (MECHANISM, 24),
            (PLAN, 18),
            (INSPECTION, 19),
            (LOAD_TEST, 19),
        ):
            cx, cy = round(landmark.position[0]), round(landmark.position[1])
            pygame.draw.circle(pedestal_layer, (24, 27, 36, 130), (cx, cy + 3), radius)
            pygame.draw.polygon(
                pedestal_layer,
                (*STONE_LIGHT, 75),
                _diamond_points((cx, cy), radius, radius),
                width=1,
            )
        self.terrain.blit(pedestal_layer, (0, 0))

    # ------------------------------------------------------------------
    # 5. Capa opcional de primer plano (no obstruye personaje ni etiquetas)
    # ------------------------------------------------------------------
    def _build_foreground_details(self) -> None:
        """Viñeta sutil y remates de columnas en bordes superiores/inferiores."""
        # Cornisas en los bordes externos de BOUNDS que enmarcan el escenario
        bounds_rect = screen_rect(BOUNDS)
        for wall in WALLS:
            rect = screen_rect(wall)
            if rect.top == bounds_rect.top:
                pygame.draw.rect(
                    self.foreground,
                    (74, 80, 96, 175),
                    (rect.left - 2, rect.top - 2, rect.width + 4, 6),
                    border_radius=1,
                )


# ----------------------------------------------------------------------
# Preview ejecutable independiente (960 x 540)
# ----------------------------------------------------------------------
def _draw_preview_overlay(screen: pygame.Surface, scenery: Scenery, show_guides: bool) -> None:
    """Dibuja referencias de comprobación visual únicamente en modo preview."""
    from game.ruins import (
        CLUE_COLOR,
        MEMORY_COLOR,
        MUTED,
        OPEN_COLOR,
        TEXT,
        diamond,
        draw_lift_bridge,
        draw_temple_gate,
        draw_veil,
    )

    # Obstáculos y portal en estado abierto para inspeccionar continuidad visual
    draw_veil(screen, screen_rect(EXIT), 0.25, active=True)
    draw_lift_bridge(screen, screen_rect(GATE), raised=False, progress=0.0)
    draw_temple_gate(screen, screen_rect(BRIDGE), closed=False, progress=1.0)

    font = pygame.font.Font(None, 20)
    zones = (
        ("Recinto del Olvido", (34, 107)),
        ("Templo de las Certezas", (512, 107)),
        ("Horizonte desconocido", (780, 107)),
    )
    for title, pos in zones:
        surf = font.render(title, True, MUTED)
        screen.blit(surf, pos)

    # Puntos de interés referenciales
    markers = (
        (SPAWN, OPEN_COLOR, "Spawn"),
        (EVIDENCE.position, CLUE_COLOR, "Vestigio"),
        (MECHANISM.position, CLUE_COLOR, "Máquina"),
        (PLAN.position, CLUE_COLOR, "Plano"),
        (INSPECTION.position, OPEN_COLOR, "Soportes"),
        (LOAD_TEST.position, OPEN_COLOR, "Contrapeso"),
    )
    for pos, color, name in markers:
        pt = (round(pos[0]), round(pos[1]))
        diamond(screen, color, pt, 8, 8, 2)
        lbl = font.render(name, True, TEXT)
        screen.blit(lbl, (pt[0] - lbl.get_width() // 2, pt[1] + 12))

    if show_guides:
        guide = pygame.Surface(scenery.size, pygame.SRCALPHA)
        pygame.draw.rect(guide, (112, 225, 206, 180), screen_rect(BOUNDS), width=1)
        for wall in WALLS:
            pygame.draw.rect(guide, (237, 159, 135, 95), screen_rect(wall))
            pygame.draw.rect(guide, (237, 159, 135, 220), screen_rect(wall), width=1)
        pygame.draw.rect(guide, (*MEMORY_COLOR, 180), screen_rect(GATE), width=1)
        pygame.draw.rect(guide, (*MEMORY_COLOR, 180), screen_rect(BRIDGE), width=1)
        screen.blit(guide, (0, 0))

    bar = font.render(
        "Preview E07-C (960x540)  |  G: Hitboxes/Guías  |  S: Guardar captura PNG  |  Esc: Salir",
        True,
        TEXT,
    )
    screen.blit(bar, (20, 505))


def run_preview(capture_path: Path | None = None) -> None:
    pygame.init()
    try:
        screen = pygame.display.set_mode((960, 540))
        pygame.display.set_caption("Credentia — Preview Escenario E07-C")
        scenery = Scenery((960, 540))

        if capture_path is not None:
            capture_path.parent.mkdir(parents=True, exist_ok=True)
            screen.blit(scenery.terrain, (0, 0))
            screen.blit(scenery.foreground, (0, 0))
            pygame.image.save(screen, str(capture_path))

            guides_path = capture_path.with_name(f"{capture_path.stem}_guides{capture_path.suffix}")
            _draw_preview_overlay(screen, scenery, show_guides=True)
            pygame.image.save(screen, str(guides_path))
            return

        show_guides = True
        clock = pygame.time.Clock()
        while True:
            clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    if event.key == pygame.K_g:
                        show_guides = not show_guides
                    if event.key == pygame.K_s:
                        out = Path("docs/screenshots/e07c_preview.png")
                        out.parent.mkdir(parents=True, exist_ok=True)
                        pygame.image.save(screen, str(out))

            screen.blit(scenery.terrain, (0, 0))
            screen.blit(scenery.foreground, (0, 0))
            _draw_preview_overlay(screen, scenery, show_guides=show_guides)
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    if "--capture" in sys.argv:
        idx = sys.argv.index("--capture")
        target = Path(sys.argv[idx + 1]) if idx + 1 < len(sys.argv) else Path("docs/screenshots/e07c_scenery.png")
        run_preview(capture_path=target)
    else:
        run_preview()