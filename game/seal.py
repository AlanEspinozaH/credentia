"""Presentación del Sello P2. La colisión del mundo decide el paso."""

from math import cos, pi, sin

import pygame

from game.beliefs import CONSENSUS_THRESHOLD
from game.bridge import DEFERRED, FACET, LIT_EDGE, SHADOW, STONE
from game.ruins import CLOSED_COLOR, OPEN_COLOR, diamond, eased


OPEN_SECONDS = 0.64
CLOSE_SECONDS = 0.45
ATTUNE_SECONDS = 0.28
BED = (49, 47, 53)
PAVING = (87, 77, 58)
JOINT = (64, 56, 48)
INACTIVE = (111, 103, 106)


class SealView:
    def __init__(self, rect: pygame.Rect):
        self.rect = rect.copy()
        w, h = rect.size
        self._center = (w // 2, h // 2)
        self._sill = pygame.Surface(rect.size, pygame.SRCALPHA)
        self._sill.fill(BED)
        for row, y in enumerate(range(20, h - 20, 12)):
            pygame.draw.rect(self._sill, PAVING, (0, y, w, 11))
            for x in range(9 + 7 * (row % 2), w, 15):
                pygame.draw.line(self._sill, JOINT, (x, y), (x, y + 10))

        x, y = self._center
        self._leaf = pygame.Surface((w, y), pygame.SRCALPHA)
        outline = ((x - 20, 0), (x + 20, 0), (x + 17, y - 9), (x + 8, y - 1),
                   (x - 9, y - 1), (x - 18, y - 9))
        pygame.draw.polygon(self._leaf, SHADOW, outline)
        face = ((x - 19, 0), (x + 16, 0), (x + 13, y - 11), (x + 5, y - 5),
                (x - 10, y - 5), (x - 16, y - 12))
        pygame.draw.polygon(self._leaf, STONE, face)
        pygame.draw.lines(self._leaf, LIT_EDGE, False, ((x - 19, 0), (x - 16, y - 12), (x - 10, y - 5)))
        for offset in (9, 19, 29):
            pygame.draw.lines(self._leaf, FACET, False,
                              ((x - 14, offset - 5), (x - 8, offset), (x + 8, offset), (x + 13, offset - 4)), 2)
        pygame.draw.lines(self._leaf, FACET, False, ((x + 6, 12), (x + 3, 17), (x + 7, 20)))
        self._opposite = pygame.transform.flip(self._leaf, False, True)
        self._frame = pygame.Surface(rect.size, pygame.SRCALPHA)
        for top in (0, h - 13):
            pygame.draw.polygon(self._frame, SHADOW, ((2, top), (w - 3, top), (w - 6, top + 12), (5, top + 12)))
            pygame.draw.polygon(self._frame, FACET, ((4, top), (w - 5, top), (w - 8, top + 9), (7, top + 9)))
            pygame.draw.line(self._frame, LIT_EDGE, (7, top + 1), (w - 9, top + 1))
        self._surface = pygame.Surface(rect.size, pygame.SRCALPHA)
        self.reset()

    def reset(self) -> None:
        self.supports = 0
        self.solid = True
        self.opening = 0.0
        self.attunement = 0.0

    @property
    def deferred(self) -> bool:
        return not self.solid and self.supports < CONSENSUS_THRESHOLD

    def update(self, dt: float, supports: int, solid: bool) -> None:
        self.supports = supports
        self.solid = solid
        if solid:
            self.opening = max(0.0, self.opening - dt / CLOSE_SECONDS)
        else:
            self.opening = min(1.0, self.opening + dt / OPEN_SECONDS)

        target = min(supports, CONSENSUS_THRESHOLD)
        step = dt / ATTUNE_SECONDS
        self.attunement += max(-step, min(step, target - self.attunement))

    def draw(self, surface: pygame.Surface) -> None:
        gate = self._surface
        gate.blit(self._sill, (0, 0))
        x, y = self._center
        h = gate.get_height()
        w = gate.get_width()
        progress = eased(self.opening)
        color = CLOSED_COLOR if self.solid else DEFERRED if self.deferred else OPEN_COLOR

        if self.solid:
            # La espina sella toda la altura al primer cuadro bloqueado.
            pygame.draw.rect(gate, SHADOW, (x - 11, 0, 23, h))
            pygame.draw.line(gate, color, (x, 10), (x, h - 11))
            retreat = round(7 * progress)
        else:
            # Las hojas ya están fuera de la franja de cruce al habilitarla.
            retreat = y - 16 + round(16 * progress)
        gate.blit(self._leaf, (0, -retreat))
        gate.blit(self._opposite, (0, y + retreat))
        gate.blit(self._frame, (0, 0))

        for i, gx in enumerate((x - 16, x, x + 16)):
            rim = OPEN_COLOR if i < self.supports else INACTIVE
            diamond(gate, rim, (gx, 6), 4, 3, 1)
            if i < self.supports:
                gate.set_at((gx, 6), rim)

        if self.solid:
            # El grabado gira por apoyos parciales mientras el núcleo conserva el cierre.
            diamond(gate, SHADOW, (x, y), 15, 13)
            diamond(gate, color, (x, y), 12, 10, 1)
            a = self.attunement * pi / 6
            points = tuple((round(x + 7 * cos(a + i * pi / 2)), round(y + 7 * sin(a + i * pi / 2)))
                           for i in range(4))
            pygame.draw.polygon(gate, LIT_EDGE, points, 1)
            pygame.draw.line(gate, color, (x, y - 4), (x, y + 4), 2)
        else:
            for edge in (16, h - 17):
                if self.deferred:
                    for start in range(4, w - 4, 11):
                        pygame.draw.line(gate, color, (start, edge), (min(start + 5, w - 5), edge))
                else:
                    pygame.draw.line(gate, color, (4, edge), (w - 5, edge))
        surface.blit(gate, self.rect)
