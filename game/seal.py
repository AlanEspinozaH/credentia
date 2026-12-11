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
ART_SIZE = (70, 88)


def _bevel(surface, outline, face, inset):
    cx = sum(x for x, _ in outline) / len(outline)
    cy = sum(y for _, y in outline) / len(outline)
    inner = [(round(x + (cx - x) * inset), round(y + (cy - y) * inset)) for x, y in outline]
    pygame.draw.polygon(surface, SHADOW, outline)
    for i, (x, y) in enumerate(outline):
        j = (i + 1) % len(outline)
        midpoint = (x + outline[j][0]) / 2, (y + outline[j][1]) / 2
        light = (midpoint[0] - cx) + 1.3 * (midpoint[1] - cy)
        edge = LIT_EDGE if light < -1 else FACET if light < 4 else SHADOW
        pygame.draw.polygon(surface, edge, (outline[i], outline[j], inner[j], inner[i]))
    pygame.draw.polygon(surface, face, inner)


def _leaf(mirrored=False):
    w, h = ART_SIZE[0], ART_SIZE[1] // 2
    leaf = pygame.Surface((w, h), pygame.SRCALPHA)

    def points(outline):
        return tuple((x, h - 1 - y if mirrored else y) for x, y in outline)

    _bevel(leaf, points(((9, 0), (62, 0), (62, 9), (57, 14), (57, 28), (51, 37),
                         (46, 37), (43, 43), (27, 43), (22, 38), (17, 38), (12, 30), (12, 15), (9, 11))),
           STONE, .17)
    _bevel(leaf, points(((17, 6), (52, 6), (55, 11), (51, 18), (51, 24), (46, 28),
                         (24, 28), (18, 24), (18, 15), (15, 12))), FACET, .20)
    _bevel(leaf, points(((21, 10), (47, 10), (49, 14), (45, 19), (26, 19), (21, 16))), STONE, .26)
    for x in (19, 49):
        pygame.draw.lines(leaf, SHADOW, False, points(((x, 24), (x, 30), (x + 4, 34), (x + 4, 39))))
        pygame.draw.line(leaf, LIT_EDGE, *points(((x + 1, 29), (x + 4, 32))))
    for crack in (((12, 9), (17, 10), (19, 14)), ((57, 19), (53, 19), (51, 22)),
                  ((23, 17), (27, 16), (28, 19)), ((44, 14), (42, 14), (40, 17)),
                  ((29, 28), (31, 32), (28, 36))):
        pygame.draw.lines(leaf, FACET, False, points(crack))
    for point in points(((13, 5), (17, 19), (25, 12), (28, 14), (36, 15), (38, 12),
                         (46, 15), (51, 22), (54, 24), (26, 32), (43, 35), (50, 33))):
        leaf.set_at(point, FACET)
    return leaf


def _frame():
    w, h = ART_SIZE
    frame = pygame.Surface(ART_SIZE, pygame.SRCALPHA)
    for top in (0, h - 13):
        _bevel(frame, ((3, top), (w - 4, top), (w - 2, top + 5), (w - 7, top + 12),
                       (7, top + 12), (1, top + 6)), FACET, .18)
        pygame.draw.line(frame, STONE, (10, top + 9), (w - 11, top + 9))
        for x in (11, 27, 43, 59):
            pygame.draw.lines(frame, SHADOW, False, ((x - 1, top + 1), (x + 1, top + 4), (x, top + 7)))
    for x in (19, 35, 51):
        diamond(frame, SHADOW, (x, 6), 6, 4)
        pygame.draw.line(frame, STONE, (x - 3, 8), (x + 2, 8))
    return frame


def _medallion():
    medallion = pygame.Surface((49, 47), pygame.SRCALPHA)
    x, y = medallion.get_rect().center

    def ring(radius):
        return tuple((round(x + radius * cos(i * pi / 6)), round(y + radius * sin(i * pi / 6))) for i in range(12))

    pygame.draw.polygon(medallion, SHADOW, [(px + 1, py + 2) for px, py in ring(22)])
    _bevel(medallion, ring(22), STONE, .13)
    for inner, outer in zip(ring(18), ring(21)):
        pygame.draw.line(medallion, FACET, inner, outer)
    pygame.draw.polygon(medallion, FACET, ring(16), 1)
    pygame.draw.polygon(medallion, SHADOW, ring(13))
    pygame.draw.polygon(medallion, CLOSED_COLOR, ring(12), 1)
    for dx, dy in ((-16, 0), (16, 0), (0, -16), (0, 16)):
        diamond(medallion, SHADOW, (x + dx, y + dy), 3, 3)
        diamond(medallion, LIT_EDGE, (x + dx, y + dy - 1), 1, 1)
    pygame.draw.lines(medallion, FACET, False, ((8, 10), (13, 12), (14, 15)))
    pygame.draw.lines(medallion, SHADOW, False, ((38, 32), (35, 34), (35, 37)))
    return medallion


class SealView:
    def __init__(self, rect: pygame.Rect):
        self.rect = rect.copy()
        w, h = ART_SIZE
        self._center = (w // 2, h // 2)
        self._sill = pygame.Surface(ART_SIZE)
        self._sill.fill(BED)
        for row, y in enumerate(range(20, h - 20, 12)):
            pygame.draw.rect(self._sill, PAVING, (0, y, w, 11))
            for x in range(9 + 7 * (row % 2), w, 15):
                pygame.draw.line(self._sill, JOINT, (x, y), (x, y + 10))
        for y in (20, h - 21):
            pygame.draw.line(self._sill, (115, 98, 69), (2, y), (w - 3, y))
        self._leaf = _leaf()
        self._opposite = _leaf(mirrored=True)
        self._frame = _frame()
        self._medallion = _medallion()
        self._surface = self._sill.copy()
        self._scaled = None if rect.size == ART_SIZE else pygame.Surface(rect.size, 0, self._surface)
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
                pygame.draw.line(gate, rim, (gx - 1, 6), (gx + 1, 6))

        if self.solid:
            # El grabado gira por apoyos parciales mientras el núcleo conserva el cierre.
            gate.blit(self._medallion, self._medallion.get_rect(center=(x, y)))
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
                        gate.set_at((start, edge + 1), color)
                else:
                    pygame.draw.line(gate, color, (4, edge), (w - 5, edge))
        if self._scaled is not None:
            gate = pygame.transform.scale(gate, self.rect.size, self._scaled)
        surface.blit(gate, self.rect)
