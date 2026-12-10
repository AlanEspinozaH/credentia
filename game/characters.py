from collections.abc import Mapping
from enum import Enum, auto

import pygame


SPRITE_SIZE = (32, 32)
RENDER_SIZE = (32, 32)
ANCHOR = (16, 22)
WALK_FPS = 8
WALK_FRAMES = 4
POSITION_EPSILON = 1e-6

INK = (34, 44, 54)
IVORY = (229, 231, 220)
HOOD_SHADOW = (178, 193, 199)
CLOTH = (141, 159, 169)
CAPE = (52, 124, 128)
GLOW = (131, 234, 213)

polygon = pygame.draw.polygon
rect = pygame.draw.rect
line = pygame.draw.line


class Facing(Enum):
    NORTH = auto()
    SOUTH = auto()
    EAST = auto()
    WEST = auto()


class TravelAnimation:
    def __init__(self):
        self.reset()

    def reset(self) -> None:
        self.facing = Facing.SOUTH
        self.moving = False
        self.elapsed = 0.0

    def advance(self, before: tuple[float, float], after: tuple[float, float], dt: float) -> None:
        dx, dy = after[0] - before[0], after[1] - before[1]
        horizontal, vertical = abs(dx), abs(dy)
        if max(horizontal, vertical) <= POSITION_EPSILON:
            self.moving = False
            self.elapsed = 0.0
            return

        if abs(horizontal - vertical) <= POSITION_EPSILON:
            use_horizontal = self.facing in (Facing.EAST, Facing.WEST)
        else:
            use_horizontal = horizontal > vertical
        if use_horizontal:
            self.facing = Facing.EAST if dx > 0 else Facing.WEST
        else:
            self.facing = Facing.SOUTH if dy > 0 else Facing.NORTH
        self.moving = True
        self.elapsed += dt

    @property
    def frame(self) -> int:
        return int(self.elapsed * WALK_FPS + POSITION_EPSILON) % WALK_FRAMES


def depth_order(positions: Mapping[str, tuple[float, float]]) -> list[str]:
    return sorted(positions, key=lambda identifier: (positions[identifier][1], identifier))


def _canvas() -> pygame.Surface:
    return pygame.Surface(SPRITE_SIZE, pygame.SRCALPHA)


def _boots(surface, left, right, shade=(87, 100, 113)) -> None:
    for x, y in (left, right):
        rect(surface, INK, (x, y, 6, 5))
        rect(surface, shade, (x + 1, y, 4, 3))


def _traveler(facing: Facing, frame: int | None) -> pygame.Surface:
    surface = _canvas()
    stride = (2, 0, -2, 0)[frame] if frame is not None else 0
    bob = -1 if frame in (1, 3) else 0
    sway = (0, 2, 1, -1)[frame] if frame is not None else 0
    if facing in (Facing.EAST, Facing.WEST):
        return _traveler_profile(surface, facing, stride, bob, sway)

    _boots(surface, (8, 25 + stride), (18, 25 - stride))
    polygon(surface, INK, ((10, 12), (21, 12), (25, 20), (24, 27), (8, 27), (6, 22)))
    polygon(surface, CLOTH, ((11, 14), (20, 14), (23, 20), (22, 25), (9, 25), (8, 21)))
    if facing is Facing.NORTH:
        cape = ((10, 13), (23, 15), (24, 24), (17, 27), (6 + sway, 28), (8, 21))
    else:
        cape = ((17, 13), (24, 15), (26, 22), (26 + sway, 27), (18, 25), (16, 20))
    polygon(surface, INK, cape)
    if facing is Facing.NORTH:
        polygon(surface, CAPE, ((12, 15), (21, 17), (22, 23), (17, 25), (9 + sway, 26)))
        line(surface, (78, 145, 146), (13, 16), (11 + sway, 25))
    else:
        polygon(surface, CAPE, ((18, 15), (23, 17), (24, 22), (24 + sway, 25), (19, 24)))
        rect(surface, (94, 112, 128), (11, 19, 6, 6))
        rect(surface, GLOW, (15, 18, 2, 2))

    outline = ((6, 6), (10, 3), (20, 2), (25, 5), (27, 10), (25, 15), (22, 17), (9, 17), (5, 14), (4, 10))
    polygon(surface, INK, [(x, y + bob) for x, y in outline])
    polygon(surface, IVORY, ((6, 7 + bob), (11, 4 + bob), (20, 3 + bob), (24, 6 + bob),
                              (25, 11 + bob), (22, 15 + bob), (9, 15 + bob), (6, 13 + bob)))
    if facing is Facing.NORTH:
        polygon(surface, HOOD_SHADOW, ((7, 10 + bob), (13, 13 + bob), (22, 12 + bob), (24, 9 + bob),
                                      (22, 15 + bob), (9, 15 + bob)))
        line(surface, (206, 214, 207), (16, 5 + bob), (17, 12 + bob))
    else:
        polygon(surface, HOOD_SHADOW, ((6, 11 + bob), (9, 9 + bob), (22, 9 + bob), (24, 13 + bob), (21, 16 + bob), (9, 15 + bob)))
        polygon(surface, INK, ((10, 9 + bob), (20, 8 + bob), (22, 12 + bob), (20, 15 + bob), (11, 15 + bob), (9, 12 + bob)))
        rect(surface, GLOW, (11, 11 + bob, 2, 1))
        rect(surface, GLOW, (18, 11 + bob, 2, 1))
    return surface


def _traveler_profile(surface, facing, stride, bob, sway) -> pygame.Surface:
    east = facing is Facing.EAST
    front = 1 if east else -1
    _boots(surface, (9 + front * stride, 25), (17 - front * stride, 26 if stride else 25))
    polygon(surface, INK, ((10, 12), (21, 12), (24, 18), (22, 25), (14, 27), (8, 25), (7, 19)))
    polygon(surface, CLOTH, ((11, 14), (20, 14), (22, 18), (20, 24), (13, 25), (9, 23), (9, 19)))
    # Las dos vistas se dibujan por separado para mantener la capa en un hombro.
    if east:
        polygon(surface, INK, ((12, 13), (17, 16), (14, 23), (5 - sway, 28), (6, 18)))
        polygon(surface, CAPE, ((12, 15), (15, 17), (12, 22), (6 - sway, 26), (8, 18)))
        rect(surface, GLOW, (20, 17, 2, 1))
        hood = ((8, 6), (14, 3), (22, 4), (26, 8), (27, 12), (23, 16), (12, 17), (6, 13))
        opening = ((20, 8), (24, 8), (26, 12), (22, 15), (20, 13))
        eye = 23
    else:
        polygon(surface, INK, ((17, 13), (23, 15), (25, 21), (27 + sway, 27), (17, 25), (15, 18)))
        polygon(surface, CAPE, ((18, 15), (21, 16), (23, 21), (25 + sway, 25), (18, 24), (17, 18)))
        rect(surface, GLOW, (10, 17, 2, 1))
        hood = ((24, 6), (18, 3), (10, 4), (6, 8), (5, 12), (9, 16), (20, 17), (26, 13))
        opening = ((12, 8), (8, 8), (6, 12), (10, 15), (12, 13))
        eye = 7
    polygon(surface, IVORY, [(x, y + bob) for x, y in hood])
    polygon(surface, INK, [(x, y + bob) for x, y in hood], 1)
    line(surface, HOOD_SHADOW, (11, 14 + bob), (21, 15 + bob), 2)
    polygon(surface, INK, [(x, y + bob) for x, y in opening])
    rect(surface, GLOW, (eye, 10 + bob, 2, 1))
    return surface


def _scholar() -> pygame.Surface:
    surface = _canvas()
    _boots(surface, (10, 25), (17, 25))
    polygon(surface, INK, ((11, 10), (21, 11), (23, 18), (25, 27), (7, 27), (9, 18)))
    polygon(surface, (68, 104, 111), ((12, 12), (20, 13), (21, 19), (23, 26), (9, 26), (11, 18)))
    line(surface, (105, 145, 143), (15, 13), (13, 25), 2)
    polygon(surface, INK, ((11, 5), (15, 3), (20, 4), (22, 8), (20, 13), (12, 13), (10, 9)))
    polygon(surface, (179, 170, 153), ((12, 7), (20, 6), (20, 10), (18, 13), (13, 12)))
    line(surface, (100, 143, 148), (11, 6), (19, 4), 2)
    rect(surface, INK, (17, 8, 2, 1))
    polygon(surface, INK, ((7, 16), (13, 16), (16, 18), (21, 16), (22, 23), (16, 24), (7, 22)))
    polygon(surface, (201, 184, 144), ((8, 17), (13, 17), (16, 19), (20, 17), (21, 22), (16, 23), (8, 21)))
    line(surface, (126, 102, 90), (16, 19), (16, 22))
    line(surface, (126, 102, 90), (10, 19), (13, 19))
    return surface


def _researcher() -> pygame.Surface:
    surface = _canvas()
    _boots(surface, (8, 25), (19, 25))
    polygon(surface, INK, ((11, 11), (22, 11), (24, 16), (26, 23), (23, 27), (17, 25), (8, 27), (6, 22)))
    polygon(surface, (94, 113, 140), ((12, 12), (21, 13), (22, 17), (24, 23), (22, 25), (17, 23), (9, 25), (8, 22)))
    line(surface, (147, 158, 177), (12, 13), (17, 17), 2)
    line(surface, (147, 158, 177), (19, 14), (17, 17), 2)
    polygon(surface, INK, ((9, 6), (12, 3), (20, 3), (23, 6), (22, 12), (20, 14), (13, 13), (10, 10)))
    polygon(surface, (169, 151, 146), ((12, 7), (20, 6), (21, 10), (19, 12), (14, 12)))
    line(surface, (124, 136, 163), (10, 6), (22, 6), 2)
    pygame.draw.circle(surface, INK, (21, 9), 4)
    pygame.draw.circle(surface, (190, 167, 124), (21, 9), 3)
    rect(surface, (125, 146, 172), (20, 8, 2, 2))
    line(surface, (150, 124, 100), (21, 12), (23, 18), 2)
    rect(surface, (102, 86, 103), (8, 19, 6, 5))
    rect(surface, (176, 157, 132), (9, 19, 4, 1))
    return surface


def _mediator() -> pygame.Surface:
    surface = _canvas()
    _boots(surface, (9, 25), (17, 25))
    polygon(surface, INK, ((11, 11), (20, 11), (25, 15), (30, 20), (27, 23), (23, 20), (22, 26),
                          (9, 26), (8, 20), (4, 23), (1, 20), (6, 15)))
    polygon(surface, (151, 110, 74), ((11, 13), (20, 13), (24, 16), (28, 20), (26, 21), (22, 18), (20, 25),
                                       (11, 25), (9, 18), (5, 21), (3, 20), (7, 16)))
    polygon(surface, (191, 155, 99), ((7, 15), (13, 12), (18, 12), (24, 15), (22, 17), (16, 19), (9, 17)))
    line(surface, (214, 184, 123), (15, 18), (15, 24), 2)
    rect(surface, (191, 156, 126), (3, 19, 3, 2))
    rect(surface, (191, 156, 126), (25, 19, 3, 2))
    polygon(surface, INK, ((10, 7), (13, 3), (18, 3), (21, 7), (20, 12), (17, 14), (13, 13), (11, 11)))
    polygon(surface, (173, 136, 115), ((12, 8), (19, 8), (19, 11), (17, 13), (14, 12)))
    polygon(surface, (168, 139, 94), ((11, 7), (14, 4), (18, 4), (20, 7), (16, 8)))
    rect(surface, INK, (13, 9, 1, 1))
    rect(surface, INK, (18, 9, 1, 1))
    return surface


def _artisan() -> pygame.Surface:
    surface = _canvas()
    _boots(surface, (7, 25), (19, 25))
    polygon(surface, INK, ((8, 12), (23, 11), (28, 16), (28, 23), (24, 26), (7, 27), (3, 23), (4, 17)))
    polygon(surface, (130, 123, 107), ((9, 13), (22, 13), (26, 16), (26, 22), (22, 24), (8, 25), (5, 22), (6, 17)))
    polygon(surface, (115, 80, 71), ((11, 15), (20, 15), (22, 25), (10, 25)))
    line(surface, (173, 132, 93), (11, 16), (9, 13), 2)
    line(surface, (173, 132, 93), (20, 16), (22, 13), 2)
    rect(surface, (159, 113, 90), (12, 21, 8, 3))
    polygon(surface, INK, ((10, 6), (13, 3), (20, 4), (23, 7), (22, 12), (20, 14), (13, 14), (10, 11)))
    polygon(surface, (176, 139, 113), ((12, 7), (20, 7), (21, 10), (19, 12), (13, 12)))
    line(surface, (131, 108, 88), (11, 7), (21, 6), 2)
    line(surface, (104, 89, 83), (13, 12), (20, 12), 2)
    rect(surface, INK, (14, 9, 2, 1))
    rect(surface, INK, (19, 9, 1, 1))
    # Una pieza de calibración circular, sostenida debajo del hombro.
    pygame.draw.circle(surface, INK, (26, 20), 5)
    pygame.draw.circle(surface, (178, 151, 109), (26, 20), 4, 2)
    rect(surface, (178, 151, 109), (25, 19, 2, 2))
    return surface


def _witness() -> pygame.Surface:
    surface = _canvas()
    _boots(surface, (10, 25), (17, 25))
    polygon(surface, INK, ((7, 7), (13, 3), (21, 4), (26, 9), (24, 16), (25, 25), (21, 28), (6, 27), (8, 17), (5, 13)))
    polygon(surface, (104, 84, 132), ((7, 9), (13, 5), (20, 5), (24, 9), (22, 16), (23, 24), (20, 26), (8, 26), (10, 16), (7, 13)))
    polygon(surface, (144, 123, 166), ((8, 9), (13, 5), (20, 5), (23, 9), (19, 8), (12, 10), (9, 14)))
    polygon(surface, INK, ((12, 10), (20, 9), (21, 13), (18, 16), (11, 14)))
    polygon(surface, (163, 138, 146), ((16, 12), (21, 11), (20, 14), (17, 15)))
    rect(surface, INK, (17, 12, 2, 1))
    polygon(surface, (125, 103, 151), ((9, 15), (17, 17), (21, 16), (20, 20), (12, 20)))
    polygon(surface, (194, 171, 216), ((14, 20), (17, 22), (14, 24), (11, 22)), 1)
    rect(surface, (194, 171, 216), (14, 22, 1, 1))
    return surface


class CharacterSprites:
    def __init__(self, render_size: tuple[int, int] = RENDER_SIZE):
        width, height = render_size
        self.anchor = (round(ANCHOR[0] * width / SPRITE_SIZE[0]), round(ANCHOR[1] * height / SPRITE_SIZE[1]))

        def render_frame(surface):
            return surface if render_size == SPRITE_SIZE else pygame.transform.scale(surface, render_size)

        self.idle = {facing: render_frame(_traveler(facing, None)) for facing in Facing}
        self.walk = {facing: tuple(render_frame(_traveler(facing, frame)) for frame in range(WALK_FRAMES))
                     for facing in Facing}
        self.npcs = {identifier: render_frame(draw()) for identifier, draw in (
            ("A", _scholar), ("B", _researcher), ("C", _mediator), ("D", _artisan), ("E", _witness),
        )}
        shadow_size = (max(1, round(22 * width / SPRITE_SIZE[0])), max(1, round(8 * height / SPRITE_SIZE[1])))
        self.shadow = pygame.Surface(shadow_size, pygame.SRCALPHA)
        self.shadow_offset = round(4 * height / SPRITE_SIZE[1])
        pygame.draw.ellipse(self.shadow, (10, 10, 19, 122), self.shadow.get_rect())

    def traveler(self, animation: TravelAnimation) -> pygame.Surface:
        if animation.moving:
            return self.walk[animation.facing][animation.frame]
        return self.idle[animation.facing]

    def blit(self, screen: pygame.Surface, frame: pygame.Surface, position: tuple[float, float]) -> None:
        x, y = position
        screen.blit(frame, (round(x) - self.anchor[0], round(y) - self.anchor[1]))

    def blit_shadow(self, screen: pygame.Surface, position: tuple[float, float]) -> None:
        x, y = position
        screen.blit(self.shadow, (round(x) - self.shadow.get_width() // 2, round(y) + self.shadow_offset))
