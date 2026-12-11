from math import sin, tau
from random import Random

import pygame

from game.player import Box
from game.world import BOUNDS, BRIDGE, GATE, MECHANISM, WALLS


BACKGROUND = (18, 17, 29)
VOID = (12, 11, 22)
STONE = (58, 55, 68)
WALL = (90, 87, 101)
TEXT = (244, 237, 222)
MUTED = (190, 183, 198)
OPEN_COLOR = (112, 225, 206)
CLOSED_COLOR = (237, 159, 135)
CLUE_COLOR = (240, 203, 129)
MEMORY_COLOR = (202, 170, 246)


def screen_rect(box: Box) -> pygame.Rect:
    return pygame.Rect(round(box.left), round(box.top), round(box.right - box.left), round(box.bottom - box.top))


def diamond(surface, color, center, rx, ry, width=0):
    x, y = center
    pygame.draw.polygon(surface, color, ((x, y - ry), (x + rx, y), (x, y + ry), (x - rx, y)), width)


def drawbridge_symbol(surface, color, center):
    x, y = center
    pygame.draw.lines(surface, color, False, ((x - 8, y + 4), (x - 8, y - 5), (x + 7, y + 4), (x - 8, y + 4)), 2)
    pygame.draw.line(surface, color, (x - 8, y - 5), (x + 3, y - 4))


def seal_symbol(surface, color, center):
    x, y = center
    pygame.draw.lines(surface, color, True, ((x - 7, y + 5), (x - 7, y - 2), (x, y - 7), (x + 7, y - 2), (x + 7, y + 5)), 2)
    pygame.draw.line(surface, color, (x, y - 3), (x, y + 4))


def eased(progress):
    return progress * progress * (3 - 2 * progress)


def draw_lift_bridge(screen, rect, raised, progress):
    pygame.draw.rect(screen, VOID, rect)
    color = CLOSED_COLOR if raised else OPEN_COLOR
    # El tramo transitable se dibuja completo desde el cambio físico.
    reach = round(rect.width * (0.48 - 0.18 * eased(progress))) if raised else rect.width
    deck = pygame.Rect(rect.left, rect.top + 4, reach, rect.height - 8)
    pygame.draw.rect(screen, (81, 62, 66) if raised else (106, 79, 68), deck, border_radius=3)
    for y in range(deck.top + 4, deck.bottom - 2, 8):
        pygame.draw.line(screen, (53, 42, 52), (deck.left, y), (deck.right - 1, y), 2)
    for y in (rect.top + 4, rect.bottom - 5):
        # Las cadenas alcanzan las esquinas del tablero, incluso al levantarse.
        anchor = (rect.left + 1, y)
        chain_end = (deck.right - 1, y + (4 if y < rect.centery else -4))
        pygame.draw.line(screen, (114, 93, 74), anchor, chain_end, 2)
        for x in range(anchor[0] + 4, chain_end[0], 6):
            u = (x - anchor[0]) / (chain_end[0] - anchor[0])
            diamond(screen, CLUE_COLOR, (x, round(y + (chain_end[1] - y) * u)), 2, 1, 1)
        pygame.draw.circle(screen, WALL, anchor, 3)
        if raised:
            pygame.draw.circle(screen, WALL, (rect.right - 2, y), 3)
        else:
            pygame.draw.line(screen, color, (rect.left, y), (rect.right - 1, y), 2)
    if raised:
        pygame.draw.line(screen, color, (deck.right - 1, deck.top), (deck.right - 1, deck.bottom - 1), 2)
        pygame.draw.line(screen, color, (rect.right - 8, rect.centery), (rect.right - 2, rect.centery), 2)


def draw_temple_gate(screen, rect, closed, progress):
    # La plataforma y sus juntas se conservan con ambos estados del portón.
    pygame.draw.rect(screen, (53, 50, 65), rect)
    for x in range(rect.left + 4, rect.right - 2, 12):
        pygame.draw.line(screen, STONE, (x, rect.top), (x, rect.bottom - 1))
    color = CLOSED_COLOR if closed else OPEN_COLOR
    height = rect.height // 2 if closed else round(3 + 2 * (1 - eased(progress)))
    width = max(12, rect.width // 2)
    x = rect.centerx - width // 2
    for y in (rect.top, rect.bottom - height):
        leaf = pygame.Rect(x, y, width, height)
        pygame.draw.rect(screen, (102, 89, 115), leaf)
        pygame.draw.rect(screen, WALL, leaf, width=2)
        pygame.draw.line(screen, color, (leaf.left + 2, leaf.top + 2), (leaf.left + 2, leaf.bottom - 3), 2)
    if closed:
        diamond(screen, CLUE_COLOR, rect.center, 9, 13, 2)
        diamond(screen, color, rect.center, 4, 6)
    else:
        for y in (rect.top + 2, rect.bottom - 3):
            pygame.draw.line(screen, OPEN_COLOR, (rect.left + 1, y), (rect.right - 2, y), 2)


def draw_veil(screen, rect, phase, active=False):
    pulse = (1 + sin(phase * tau)) / 2
    rim = OPEN_COLOR if active else MEMORY_COLOR
    pygame.draw.ellipse(screen, (37, 26, 57), rect)
    for inset in range(2, min(rect.width, rect.height) // 2 - 2, 4):
        u = inset / (min(rect.width, rect.height) / 2)
        color = (round(48 + 43 * u + 12 * pulse), round(34 + 23 * u), round(77 + 60 * u + 11 * pulse))
        pygame.draw.ellipse(screen, color, rect.inflate(-2 * inset, -2 * inset))
    pygame.draw.ellipse(screen, rim, rect, 2)
    inset = round(11 + pulse * 5)
    pygame.draw.ellipse(screen, rim, rect.inflate(-2 * inset, -2 * inset), 1)
    diamond(screen, TEXT, rect.center, 8, 13, 1)
    for x in (rect.left + 5, rect.right - 6):
        diamond(screen, rim, (x, rect.centery), 3, 5)


class Ruins:
    def __init__(self, size):
        self.terrain = pygame.Surface(size)
        self.terrain.fill(BACKGROUND)
        rng = Random(6)
        pygame.draw.rect(self.terrain, VOID, screen_rect(BOUNDS))
        for left, right, color in (
            (BOUNDS.left, GATE.left, (42, 39, 50)),
            (GATE.right, BRIDGE.left, (44, 43, 54)),
            (BRIDGE.right, BOUNDS.right, (44, 46, 56)),
        ):
            floor = screen_rect(Box(left, BOUNDS.top, right, BOUNDS.bottom))
            pygame.draw.rect(self.terrain, color, floor)
            self.terrain.set_clip(floor)
            for y in range(floor.top, floor.bottom, 29):
                offset = 19 if (y - floor.top) % 58 else 0
                for x in range(floor.left - offset, floor.right, 42):
                    shade = rng.randint(-3, 6)
                    tile = tuple(channel + shade for channel in color)
                    pygame.draw.rect(self.terrain, tile, (x + 1, y + 1, 40, 27), border_radius=2)
                    if rng.randrange(9) == 0:
                        pygame.draw.lines(self.terrain, color, False, ((x + 7, y + 2), (x + 16, y + 11), (x + 13, y + 17), (x + 28, y + 25)))
            self.terrain.set_clip(None)
            pygame.draw.rect(self.terrain, WALL, floor, width=1)

        for wall in WALLS:
            rect = screen_rect(wall)
            if wall.left == GATE.left:
                pygame.draw.rect(self.terrain, STONE, rect)
                for y in range(rect.top + 3, rect.bottom - 8, 20):
                    pygame.draw.line(self.terrain, WALL, (rect.left + 5, y), (rect.right - 5, y + 4), 2)
                pygame.draw.rect(self.terrain, WALL, rect, width=2)
            else:
                pygame.draw.rect(self.terrain, STONE, rect)
                pygame.draw.rect(self.terrain, WALL, rect, width=2)
                pygame.draw.line(self.terrain, VOID, (rect.centerx, rect.top), (rect.centerx, rect.bottom - 1), 4)
                for y in range(rect.top + 10, rect.bottom - 8, 27):
                    diamond(self.terrain, WALL, (rect.centerx, y), 12, 5, 1)

    @staticmethod
    def draw_machine(screen, color, recorded, gate_progress):
        x, y = MECHANISM.position
        joint = (GATE.left + 5, GATE.bottom + 24)
        pygame.draw.lines(screen, WALL, False, ((x, y), (x, joint[1]), joint), 5)
        diamond(screen, color, joint, 5, 5)
        if recorded:
            pygame.draw.line(screen, MEMORY_COLOR, (x, y), (GATE.left - 12, GATE.center[1]), 1)
        stone = ((x - 9, y - 17), (x + 9, y - 17), (x + 17, y - 9), (x + 17, y + 9),
                 (x + 9, y + 17), (x - 9, y + 17), (x - 17, y + 9), (x - 17, y - 9))
        pygame.draw.polygon(screen, STONE, stone)
        pygame.draw.polygon(screen, color, stone, 2)
        diamond(screen, WALL, (x, y), 9, 9, 1)
        tip = (round(x + 7 - 14 * gate_progress), y - 7)
        pygame.draw.line(screen, color, (x, y + 7), tip, 3)
        diamond(screen, color, tip, 3, 3)
