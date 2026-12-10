from __future__ import annotations

from math import cos, sin, tau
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

# Paleta inspirada en ruinas musgosas, caminos dorados, agua turquesa y vacío nocturno
BACKGROUND = (14, 15, 25)
VOID_TOP = (9, 11, 20)
VOID_BOTTOM = (15, 21, 34)

# Vegetación y piedra musgosa
MOSS_DARK = (34, 66, 56)
MOSS_MID = (52, 98, 76)
MOSS_LIGHT = (82, 138, 98)

# Piedra de ruinas y acantilados
ROCK_DARK = (32, 39, 48)
ROCK_MID = (48, 58, 68)
ROCK_LIGHT = (74, 88, 98)
ROCK_HIGHLIGHT = (114, 130, 140)

# Caminos dorados y arquitectura del templo
GOLD_PATH_DARK = (118, 98, 54)
GOLD_PATH_MID = (128, 108, 62)
GOLD_PATH_LIGHT = (148, 126, 74)

# Agua / energía turquesa y cristales
TURQUOISE_DEEP = (24, 78, 92)
TURQUOISE_MID = (46, 136, 148)
TURQUOISE_GLOW = (104, 214, 212)

# Horizonte místico y braseros cálidos
HORIZON_STONE = (52, 54, 74)
HORIZON_TRIM = (138, 128, 178)
TORCH_AMBER = (242, 178, 86)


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
    """Escenario diorama 2.5D procedural para E07-C (ruinas musgosas, senderos dorados y luz ambiental)."""

    def __init__(self, size: tuple[int, int] = (960, 540), seed: int = 2026):
        self.size = size
        self.seed = seed
        self._rng = Random(seed)

        self.terrain = pygame.Surface(size).convert()
        self.foreground = pygame.Surface(size, pygame.SRCALPHA)

        self._build_void_and_abyss()
        self._build_floating_islets()
        self._build_three_islands()
        self._build_golden_paths()
        self._build_temple_turqoise_basin()
        self._build_ruin_walls_and_ziggurats()
        self._build_landmark_altars()
        self._build_ambient_lighting()
        self._build_foreground_canopy()

    # ------------------------------------------------------------------
    # 1. Vacío nocturno y abismos estratificados
    # ------------------------------------------------------------------
    def _build_void_and_abyss(self) -> None:
        self.terrain.fill(BACKGROUND)
        bounds = screen_rect(BOUNDS)

        for y in range(bounds.top, bounds.bottom):
            t = (y - bounds.top) / max(1, bounds.height - 1)
            col = _clamp_rgb(
                VOID_TOP[0] + (VOID_BOTTOM[0] - VOID_TOP[0]) * t,
                VOID_TOP[1] + (VOID_BOTTOM[1] - VOID_TOP[1]) * t,
                VOID_TOP[2] + (VOID_BOTTOM[2] - VOID_TOP[2]) * t,
            )
            pygame.draw.line(self.terrain, col, (bounds.left, y), (bounds.right - 1, y))

        # Polvo estelar y luciérnagas lejanas en el abismo
        stars = pygame.Surface(self.size, pygame.SRCALPHA)
        for _ in range(130):
            px = self._rng.randint(bounds.left + 4, bounds.right - 4)
            py = self._rng.randint(bounds.top + 4, bounds.bottom - 4)
            alpha = self._rng.randint(25, 95)
            color = TURQUOISE_GLOW if self._rng.random() < 0.35 else (218, 224, 210)
            pygame.draw.circle(stars, (*color, alpha), (px, py), 1 if self._rng.random() < 0.8 else 2)
        self.terrain.blit(stars, (0, 0))

        # Profundidad oscura bajo Puente y Portón
        abyss = pygame.Surface(self.size, pygame.SRCALPHA)
        for chasm in (GATE, BRIDGE):
            r = pygame.Rect(round(chasm.left), round(BOUNDS.top), round(chasm.right - chasm.left), round(BOUNDS.bottom - BOUNDS.top))
            pygame.draw.rect(abyss, (5, 7, 14, 185), r)
            for x in range(r.left + 5, r.right - 4, 7):
                pygame.draw.line(abyss, (*TURQUOISE_MID, 35), (x, r.top + 6), (x, r.bottom - 6), 1)
        self.terrain.blit(abyss, (0, 0))

    def _build_floating_islets(self) -> None:
        """Pequeños peñascos con musgo flotando en los abismos para dar escala y profundidad."""
        layer = pygame.Surface(self.size, pygame.SRCALPHA)
        for chasm in (GATE, BRIDGE):
            cx = round((chasm.left + chasm.right) / 2)
            for y in (128, 188, 386, 444):
                w = self._rng.randint(14, 22)
                h = self._rng.randint(10, 15)
                x = cx - w // 2 + self._rng.randint(-4, 4)
                # Roca inferior
                pygame.draw.polygon(layer, (26, 33, 44, 220), ((x, y + 4), (x + w, y + 4), (x + w - 3, y + h), (x + 3, y + h)))
                # Copa de musgo
                pygame.draw.rect(layer, (*MOSS_MID, 210), (x, y, w, 5), border_radius=2)
                pygame.draw.line(layer, (*MOSS_LIGHT, 180), (x + 2, y + 1), (x + w - 3, y + 1), 1)
        self.terrain.blit(layer, (0, 0))

    # ------------------------------------------------------------------
    # 2. Las 3 islas principales con acantilados estratificados y musgo
    # ------------------------------------------------------------------
    def _build_three_islands(self) -> None:
        recinto = screen_rect(Box(BOUNDS.left, BOUNDS.top, GATE.left, BOUNDS.bottom))
        self._draw_stratified_cliff(recinto, depth=18, mossy=True)
        self._render_recinto_ruins(recinto)

        templo = screen_rect(Box(GATE.right, BOUNDS.top, BRIDGE.left, BOUNDS.bottom))
        self._draw_stratified_cliff(templo, depth=18, mossy=True)
        self._render_templo_sanctuary(templo)

        horizonte = screen_rect(Box(BRIDGE.right, BOUNDS.top, BOUNDS.right, BOUNDS.bottom))
        self._draw_stratified_cliff(horizonte, depth=18, mossy=False)
        self._render_horizonte_monolith(horizonte)

    def _draw_stratified_cliff(self, rect: pygame.Rect, depth: int, mossy: bool) -> None:
        """Acantilado rocoso 2.5D con estrías verticales y musgo colgante."""
        cliff = pygame.Surface((rect.width, depth + 10), pygame.SRCALPHA)
        # Sombra proyectada sobre el vacío
        pygame.draw.rect(cliff, (4, 5, 11, 220), (4, depth, rect.width - 8, 9), border_radius=4)
        # Masa de roca
        pygame.draw.rect(cliff, (*ROCK_DARK, 255), (0, 0, rect.width, depth))
        for x in range(4, rect.width - 4, 10):
            col = ROCK_MID if (x // 10) % 2 == 0 else (26, 32, 40)
            col_h = self._rng.randint(depth - 6, depth)
            pygame.draw.rect(cliff, (*col, 240), (x, 0, 8, col_h))
            if mossy and self._rng.random() < 0.55:
                moss_h = self._rng.randint(3, 8)
                pygame.draw.rect(cliff, (*MOSS_DARK, 230), (x, 0, 8, moss_h))
                pygame.draw.line(cliff, (*MOSS_LIGHT, 200), (x + 1, 1), (x + 6, 1), 1)
        self.terrain.blit(cliff, (rect.left, rect.bottom - 1))

    def _render_recinto_ruins(self, floor: pygame.Rect) -> None:
        pygame.draw.rect(self.terrain, ROCK_MID, floor)
        self.terrain.set_clip(floor)

        # Sillería de piedra antigua con parches de musgo en bordes
        tile_w, tile_h = 44, 30
        for row, y in enumerate(range(floor.top, floor.bottom, tile_h)):
            offset = (row % 2) * (tile_w // 2)
            for x in range(floor.left - offset, floor.right, tile_w):
                delta = self._rng.randint(-4, 5)
                col = _clamp_rgb(ROCK_MID[0] + delta, ROCK_MID[1] + delta + 2, ROCK_MID[2] + delta + 2)
                tile = pygame.Rect(x + 1, y + 1, tile_w - 2, tile_h - 2)
                pygame.draw.rect(self.terrain, col, tile, border_radius=2)
                pygame.draw.line(self.terrain, ROCK_LIGHT, (tile.left + 2, tile.top + 1), (tile.right - 3, tile.top + 1), 1)

                # Parches de musgo cerca de los bordes exteriores de la isla
                near_edge = (
                    tile.top < floor.top + 38
                    or tile.bottom > floor.bottom - 38
                    or tile.left < floor.left + 36
                )
                if near_edge and self._rng.random() < 0.48:
                    mw = self._rng.randint(12, 26)
                    mh = self._rng.randint(6, 14)
                    mx = tile.left + self._rng.randint(2, max(2, tile.width - mw - 2))
                    my = tile.top + self._rng.randint(2, max(2, tile.height - mh - 2))
                    pygame.draw.rect(self.terrain, MOSS_DARK, (mx, my, mw, mh), border_radius=3)
                    pygame.draw.rect(self.terrain, MOSS_MID, (mx + 1, my + 1, mw - 2, max(2, mh - 3)), border_radius=2)

        # Plataforma ritual de inicio (Spawn)
        sx, sy = round(SPAWN[0]), round(SPAWN[1])
        pygame.draw.circle(self.terrain, ROCK_DARK, (sx, sy), 32)
        pygame.draw.circle(self.terrain, GOLD_PATH_MID, (sx, sy), 30, width=2)
        pygame.draw.polygon(self.terrain, MOSS_LIGHT, _diamond_points((sx, sy), 21, 21), width=1)

        self.terrain.set_clip(None)
        self._draw_mossy_rim(floor)

    def _render_templo_sanctuary(self, floor: pygame.Rect) -> None:
        pygame.draw.rect(self.terrain, (44, 55, 66), floor)
        self.terrain.set_clip(floor)

        tile_w, tile_h = 37, 32
        for row, y in enumerate(range(floor.top, floor.bottom, tile_h)):
            for col_i, x in enumerate(range(floor.left, floor.right, tile_w)):
                base = (50, 62, 74) if (row + col_i) % 2 == 0 else (42, 52, 63)
                tile = pygame.Rect(x + 1, y + 1, tile_w - 2, tile_h - 2)
                pygame.draw.rect(self.terrain, base, tile)
                if (row == 0 or row >= 10) and self._rng.random() < 0.45:
                    pygame.draw.rect(self.terrain, MOSS_DARK, (tile.left + 3, tile.top + 3, tile.width - 6, 8), border_radius=2)

        self.terrain.set_clip(None)
        self._draw_mossy_rim(floor)

    def _render_horizonte_monolith(self, floor: pygame.Rect) -> None:
        pygame.draw.rect(self.terrain, HORIZON_STONE, floor)
        self.terrain.set_clip(floor)

        for y in range(floor.top, floor.bottom, 32):
            for x in range(floor.left, floor.right, 32):
                pygame.draw.rect(self.terrain, (58, 60, 82), (x + 1, y + 1, 30, 30))

        # Santuario escalonado del Portal del Velo
        exit_rect = screen_rect(EXIT)
        center = exit_rect.center
        pygame.draw.circle(self.terrain, (40, 42, 60), center, 68)
        pygame.draw.circle(self.terrain, GOLD_PATH_MID, center, 68, width=2)
        pygame.draw.circle(self.terrain, TURQUOISE_MID, center, 55, width=2)
        pygame.draw.polygon(self.terrain, HORIZON_TRIM, _diamond_points(center, 62, 62), width=1)

        self.terrain.set_clip(None)
        pygame.draw.rect(self.terrain, HORIZON_TRIM, floor, width=2)

    def _draw_mossy_rim(self, floor: pygame.Rect) -> None:
        """Borde de plataforma con piedra iluminada y brotes de musgo."""
        pygame.draw.rect(self.terrain, ROCK_HIGHLIGHT, floor, width=2)
        for x in range(floor.left + 8, floor.right - 14, 24):
            if self._rng.random() < 0.65:
                w = self._rng.randint(10, 18)
                pygame.draw.rect(self.terrain, MOSS_MID, (x, floor.top - 1, w, 4), border_radius=1)
                pygame.draw.line(self.terrain, MOSS_LIGHT, (x + 1, floor.top), (x + w - 2, floor.top), 1)
            if self._rng.random() < 0.65:
                w = self._rng.randint(10, 18)
                pygame.draw.rect(self.terrain, MOSS_MID, (x, floor.bottom - 3, w, 4), border_radius=1)

    # ------------------------------------------------------------------
    # 3. Senderos dorados de sillería (como en la referencia)
    # ------------------------------------------------------------------
    def _build_golden_paths(self) -> None:
        """Dibuja caminos dorados empedrados que guían el recorrido natural del jugador."""
        # Camino en el Recinto: desde Spawn hacia el centro y entrada del Puente
        recinto_segments = (
            pygame.Rect(round(SPAWN[0]) + 24, 272, 165, 32),
            pygame.Rect(245, 220, 32, 130),
            pygame.Rect(245, 272, round(GATE.left) - 245, 32),
            # Ramal hacia la Máquina Ancestral
            pygame.Rect(350, 304, 30, round(MECHANISM.position[1]) - 304),
        )
        for seg in recinto_segments:
            self._draw_gold_cobble_strip(seg)

        # Pasarela dorada central en el Templo (Puente -> Portón)
        templo_bridge_walk = pygame.Rect(
            round(GATE.right),
            round(GATE.top) + 18,
            round(BRIDGE.left - GATE.right),
            round(GATE.bottom - GATE.top) - 36,
        )
        self._draw_gold_cobble_strip(templo_bridge_walk)

        # Ramales del Templo hacia Plano, Soportes y Contrapeso
        for target in (PLAN.position, INSPECTION.position, LOAD_TEST.position):
            tx, ty = round(target[0]), round(target[1])
            cy = 288
            top_y, bot_y = min(ty, cy), max(ty, cy)
            self._draw_gold_cobble_strip(pygame.Rect(tx - 11, top_y, 22, bot_y - top_y))

        # Camino de llegada en el Horizonte (Portón -> Portal)
        exit_rect = screen_rect(EXIT)
        horizonte_walk = pygame.Rect(
            round(BRIDGE.right),
            272,
            exit_rect.left - round(BRIDGE.right),
            32,
        )
        self._draw_gold_cobble_strip(horizonte_walk)

    def _draw_gold_cobble_strip(self, rect: pygame.Rect) -> None:
        if rect.width <= 0 or rect.height <= 0:
            return
        pygame.draw.rect(self.terrain, GOLD_PATH_DARK, rect)
        self.terrain.set_clip(rect)
        step = 14
        for y in range(rect.top, rect.bottom, step):
            for x in range(rect.left, rect.right, step):
                tone = GOLD_PATH_MID if ((x + y) // step) % 2 == 0 else GOLD_PATH_LIGHT
                pygame.draw.rect(self.terrain, tone, (x + 1, y + 1, step - 2, step - 2), border_radius=2)
        self.terrain.set_clip(None)
        pygame.draw.rect(self.terrain, (92, 76, 42), rect, width=1)

    # ------------------------------------------------------------------
    # 4. Estanque / foso de energía turquesa en el Templo (inspirado en el centro de la ref.)
    # ------------------------------------------------------------------
    def _build_temple_turqoise_basin(self) -> None:
        """Crea dos estanques luminosos turquesa flanqueando la pasarela del Templo."""
        templo_left = round(GATE.right) + 18
        templo_w = round(BRIDGE.left - GATE.right) - 36

        basins = (
            pygame.Rect(templo_left, round(BOUNDS.top) + 22, templo_w, 96),
            pygame.Rect(templo_left, round(GATE.bottom) + 26, templo_w, 96),
        )
        for basin in basins:
            # Marco de piedra esculpida
            pygame.draw.rect(self.terrain, ROCK_DARK, basin.inflate(6, 6), border_radius=3)
            pygame.draw.rect(self.terrain, TURQUOISE_DEEP, basin)
            inner = basin.inflate(-10, -10)
            pygame.draw.rect(self.terrain, TURQUOISE_MID, inner)
            core = inner.inflate(-16, -16)
            pygame.draw.rect(self.terrain, (64, 168, 174), core)
            # Ondas luminosas en el agua
            for wy in range(core.top + 6, core.bottom - 4, 14):
                pygame.draw.line(self.terrain, TURQUOISE_GLOW, (core.left + 8, wy), (core.right - 8, wy), 1)
            pygame.draw.rect(self.terrain, ROCK_HIGHLIGHT, basin, width=2)

        # Redibujar los caminos dorados del Templo encima de los estanques para que parezcan puentes de piedra sobre el agua
        for target in (PLAN.position, INSPECTION.position, LOAD_TEST.position):
            tx, ty = round(target[0]), round(target[1])
            cy = 288
            top_y, bot_y = min(ty, cy), max(ty, cy)
            self._draw_gold_cobble_strip(pygame.Rect(tx - 12, top_y, 24, bot_y - top_y))

    # ------------------------------------------------------------------
    # 5. Muros escalonados, arcos y zigurats (respetan exactamente WALLS)
    # ------------------------------------------------------------------
    def _build_ruin_walls_and_ziggurats(self) -> None:
        shadows = pygame.Surface(self.size, pygame.SRCALPHA)
        for wall in WALLS:
            r = screen_rect(wall)
            pygame.draw.rect(shadows, (5, 7, 13, 155), (r.left + 6, r.top + 6, r.width + 6, r.height + 5), border_radius=3)
        self.terrain.blit(shadows, (0, 0))

        for wall in WALLS:
            r = screen_rect(wall)
            if round(wall.left) == round(GATE.left):
                self._draw_mossy_stone_wall(r)
            else:
                self._draw_stepped_temple_wall(r)

    def _draw_mossy_stone_wall(self, rect: pygame.Rect) -> None:
        front_h = 14
        top_r = pygame.Rect(rect.left, rect.top, rect.width, max(8, rect.height - front_h))
        front_r = pygame.Rect(rect.left, top_r.bottom, rect.width, rect.bottom - top_r.bottom)

        pygame.draw.rect(self.terrain, ROCK_LIGHT, top_r)
        for y in range(top_r.top + 16, top_r.bottom - 4, 20):
            pygame.draw.line(self.terrain, ROCK_MID, (top_r.left + 2, y), (top_r.right - 3, y), 2)
            if self._rng.random() < 0.6:
                pygame.draw.rect(self.terrain, MOSS_MID, (top_r.left + 4, y - 2, 14, 4))

        pygame.draw.rect(self.terrain, ROCK_DARK, front_r)
        pygame.draw.line(self.terrain, ROCK_HIGHLIGHT, (front_r.left, front_r.top), (front_r.right - 1, front_r.top), 2)
        pygame.draw.rect(self.terrain, ROCK_HIGHLIGHT, rect, width=2)

    def _draw_stepped_temple_wall(self, rect: pygame.Rect) -> None:
        """Muros monumentales tipo pirámide escalonada con canal turquesa y braseros."""
        front_h = 14
        top_r = pygame.Rect(rect.left, rect.top, rect.width, max(8, rect.height - front_h))
        front_r = pygame.Rect(rect.left, top_r.bottom, rect.width, rect.bottom - top_r.bottom)

        pygame.draw.rect(self.terrain, (78, 92, 106), top_r)
        # Canal energético central
        pygame.draw.rect(self.terrain, TURQUOISE_DEEP, (rect.centerx - 5, rect.top + 2, 10, rect.height - 4))
        pygame.draw.line(self.terrain, TURQUOISE_GLOW, (rect.centerx, rect.top + 4), (rect.centerx, rect.bottom - 5), 1)

        # Terrazas escalonadas laterales
        for y in range(top_r.top + 12, top_r.bottom - 8, 24):
            pygame.draw.rect(self.terrain, ROCK_HIGHLIGHT, (rect.left + 5, y - 4, 20, 9), border_radius=1)
            pygame.draw.rect(self.terrain, ROCK_HIGHLIGHT, (rect.right - 25, y - 4, 20, 9), border_radius=1)
            pygame.draw.rect(self.terrain, MOSS_MID, (rect.left + 6, y + 4, 16, 3))
            pygame.draw.rect(self.terrain, MOSS_MID, (rect.right - 22, y + 4, 16, 3))

        pygame.draw.rect(self.terrain, ROCK_DARK, front_r)
        pygame.draw.line(self.terrain, GOLD_PATH_LIGHT, (front_r.left, front_r.top), (front_r.right - 1, front_r.top), 2)
        pygame.draw.rect(self.terrain, ROCK_HIGHLIGHT, rect, width=2)

    # ------------------------------------------------------------------
    # 6. Altares y bases arquitectónicas para objetos clave
    # ------------------------------------------------------------------
    def _build_landmark_altars(self) -> None:
        for landmark, radius, rim_color in (
            (EVIDENCE, 17, GOLD_PATH_LIGHT),
            (MECHANISM, 25, TURQUOISE_GLOW),
            (PLAN, 18, GOLD_PATH_LIGHT),
            (INSPECTION, 19, TURQUOISE_GLOW),
            (LOAD_TEST, 19, GOLD_PATH_LIGHT),
        ):
            cx, cy = round(landmark.position[0]), round(landmark.position[1])
            pygame.draw.circle(self.terrain, ROCK_DARK, (cx, cy + 2), radius + 3)
            pygame.draw.circle(self.terrain, ROCK_MID, (cx, cy), radius)
            pygame.draw.circle(self.terrain, rim_color, (cx, cy), radius, width=2)
            pygame.draw.polygon(self.terrain, rim_color, _diamond_points((cx, cy), radius - 5, radius - 5), width=1)

    # ------------------------------------------------------------------
    # 7. Iluminación ambiental (halos cálidos de braseros y brillo turquesa)
    # ------------------------------------------------------------------
    def _build_ambient_lighting(self) -> None:
        light_layer = pygame.Surface(self.size, pygame.SRCALPHA)

        # Braseros encendidos en las esquinas de los muros de piedra
        torches = [
            (round(GATE.left) + 18, round(GATE.top) - 10),
            (round(GATE.left) + 18, round(GATE.bottom) + 10),
            (round(BRIDGE.left) + 16, round(BRIDGE.top) - 10),
            (round(BRIDGE.right) - 16, round(BRIDGE.top) - 10),
            (round(BRIDGE.left) + 16, round(BRIDGE.bottom) + 10),
            (round(BRIDGE.right) - 16, round(BRIDGE.bottom) + 10),
        ]
        for tx, ty in torches:
            # Halo cálido radial
            for r, alpha in ((28, 18), (18, 34), (10, 65)):
                pygame.draw.circle(light_layer, (*TORCH_AMBER, alpha), (tx, ty), r)
            # Base del brasero y llama
            pygame.draw.rect(self.terrain, ROCK_DARK, (tx - 4, ty - 2, 8, 6))
            pygame.draw.polygon(self.terrain, TORCH_AMBER, ((tx, ty - 7), (tx + 3, ty - 2), (tx - 3, ty - 2)))

        # Brillo ambiental turquesa sobre el estanque del Templo y el santuario del Portal
        exit_center = screen_rect(EXIT).center
        for r, alpha in ((78, 16), (56, 26)):
            pygame.draw.circle(light_layer, (*TURQUOISE_GLOW, alpha), exit_center, r)

        self.terrain.blit(light_layer, (0, 0))

    # ------------------------------------------------------------------
    # 8. Detalles de primer plano (ramas/musgo en marcos superiores)
    # ------------------------------------------------------------------
    def _build_foreground_canopy(self) -> None:
        bounds = screen_rect(BOUNDS)
        for wall in WALLS:
            r = screen_rect(wall)
            if r.top == bounds.top:
                pygame.draw.rect(self.foreground, (*ROCK_HIGHLIGHT, 210), (r.left - 2, r.top - 2, r.width + 4, 6), border_radius=2)
                pygame.draw.rect(self.foreground, (*MOSS_MID, 190), (r.left, r.top - 2, r.width // 2, 4), border_radius=1)


# ----------------------------------------------------------------------
# Preview ejecutable independiente (960 x 540)
# ----------------------------------------------------------------------
def _draw_preview_overlay(screen: pygame.Surface, scenery: Scenery, show_guides: bool) -> None:
    from game.ruins import (
        CLUE_COLOR,
        MEMORY_COLOR,
        OPEN_COLOR,
        TEXT,
        diamond,
        draw_lift_bridge,
        draw_temple_gate,
        draw_veil,
    )

    draw_veil(screen, screen_rect(EXIT), 0.25, active=True)
    draw_lift_bridge(screen, screen_rect(GATE), raised=False, progress=0.0)
    draw_temple_gate(screen, screen_rect(BRIDGE), closed=False, progress=1.0)

    font = pygame.font.Font(None, 21)
    for title, pos in (
        ("Recinto del Olvido", (34, 107)),
        ("Templo de las Certezas", (512, 107)),
        ("Horizonte desconocido", (782, 107)),
    ):
        screen.blit(font.render(title, True, TEXT), pos)

    for pos, color, name in (
        (SPAWN, OPEN_COLOR, "Inicio"),
        (EVIDENCE.position, CLUE_COLOR, "Vestigio"),
        (MECHANISM.position, CLUE_COLOR, "Máquina"),
        (PLAN.position, CLUE_COLOR, "Plano"),
        (INSPECTION.position, OPEN_COLOR, "Soportes"),
        (LOAD_TEST.position, OPEN_COLOR, "Contrapeso"),
    ):
        pt = (round(pos[0]), round(pos[1]))
        diamond(screen, color, pt, 8, 8, 2)
        lbl = font.render(name, True, TEXT)
        screen.blit(lbl, (pt[0] - lbl.get_width() // 2, pt[1] + 15))

    if show_guides:
        guide = pygame.Surface(scenery.size, pygame.SRCALPHA)
        pygame.draw.rect(guide, (112, 225, 206, 180), screen_rect(BOUNDS), width=1)
        for wall in WALLS:
            pygame.draw.rect(guide, (237, 159, 135, 90), screen_rect(wall))
            pygame.draw.rect(guide, (237, 159, 135, 220), screen_rect(wall), width=1)
        pygame.draw.rect(guide, (*MEMORY_COLOR, 180), screen_rect(GATE), width=1)
        pygame.draw.rect(guide, (*MEMORY_COLOR, 180), screen_rect(BRIDGE), width=1)
        screen.blit(guide, (0, 0))

    bar = font.render(
        "Preview E07-C (960x540)  |  G: Mostrar/ocultar hitboxes  |  S: Guardar PNG  |  Esc: Salir",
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

        show_guides = False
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