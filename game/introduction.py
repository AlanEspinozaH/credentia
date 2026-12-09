import pygame

from game.ruins import (
    BACKGROUND, CLUE_COLOR, MEMORY_COLOR, OPEN_COLOR, STONE, TEXT, VOID, WALL,
    diamond, draw_lift_bridge, draw_temple_gate, draw_veil,
)


TITLES = ("El despertar", "La ley de las tres creencias", "Dos obstáculos", "Cómo intervenir")
ART_BOX = (515, 110, 360, 320)


def draw_wake(screen):
    island = ((544, 302), (589, 264), (701, 264), (744, 303), (714, 342), (570, 342))
    pygame.draw.polygon(screen, (44, 37, 56), ((544, 302), (570, 342), (714, 342), (685, 384), (598, 371)))
    pygame.draw.polygon(screen, STONE, island)
    pygame.draw.polygon(screen, WALL, island, 1)
    for y in (284, 301, 319):
        pygame.draw.line(screen, WALL, (585, y), (707, y), 1)
    for x, y, rx in ((541, 212, 18), (813, 334, 23), (779, 237, 18), (735, 384, 12)):
        diamond(screen, WALL, (x, y), rx, 6, 1)
    pygame.draw.line(screen, CLUE_COLOR, (703, 277), (752, 239), 1)
    draw_veil(screen, pygame.Rect(752, 147, 91, 104), 0.3)
    diamond(screen, TEXT, (620, 305), 9, 11)
    diamond(screen, MEMORY_COLOR, (620, 305), 4, 5)


def draw_consensus(screen):
    centers = ((590, 190), (695, 168), (800, 190))
    for center in centers:
        pygame.draw.line(screen, WALL, (695, 263), center, 2)
    for center, color in zip(centers, (OPEN_COLOR, CLUE_COLOR, MEMORY_COLOR)):
        pygame.draw.circle(screen, STONE, center, 25)
        diamond(screen, color, center, 14, 17, 2)
        pygame.draw.circle(screen, OPEN_COLOR, (center[0] + 17, center[1] - 15), 5)
    diamond(screen, OPEN_COLOR, (695, 263), 17, 17, 2)
    for x in (553, 751):
        pygame.draw.rect(screen, STONE, (x, 303, 85, 66), border_radius=4)
        pygame.draw.rect(screen, WALL, (x, 303, 85, 66), width=1, border_radius=4)
    draw_lift_bridge(screen, pygame.Rect(638, 313, 113, 46), False, 0)


def draw_obstacles(screen):
    for top in (128, 270):
        pygame.draw.rect(screen, BACKGROUND, (533, top, 324, 126), border_radius=6)
        pygame.draw.rect(screen, WALL, (533, top, 324, 126), width=1, border_radius=6)
        for x in (555, 755):
            pygame.draw.rect(screen, STONE, (x, top + 49, 80, 52), border_radius=3)
    draw_lift_bridge(screen, pygame.Rect(635, 177, 120, 52), True, 1)
    draw_temple_gate(screen, pygame.Rect(635, 319, 120, 52), True, 0)


def draw_dialogue_card(screen):
    pygame.draw.rect(screen, BACKGROUND, (534, 143, 322, 231), border_radius=8)
    pygame.draw.rect(screen, WALL, (534, 143, 322, 231), width=1, border_radius=8)
    pygame.draw.rect(screen, (42, 43, 53), (550, 193, 143, 51), border_radius=5)
    pygame.draw.rect(screen, TEXT, (550, 193, 143, 51), width=2, border_radius=5)
    pygame.draw.rect(screen, WALL, (701, 193, 140, 51), width=1, border_radius=5)


ILLUSTRATIONS = (draw_wake, draw_consensus, draw_obstacles, draw_dialogue_card)


def draw_illustration(screen, page):
    pygame.draw.rect(screen, VOID, ART_BOX, border_radius=8)
    pygame.draw.rect(screen, WALL, ART_BOX, width=1, border_radius=8)
    ILLUSTRATIONS[page](screen)
