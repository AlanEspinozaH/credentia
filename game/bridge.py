"""Prueba gráfica del Puente del Olvido. Consume el estado físico del mundo."""

from math import cos, sin, tau

import pygame

from game.beliefs import CONSENSUS_THRESHOLD


# Configuración de la animación del puente
ORBIT_PERIOD = 16.0  # Segundos por vuelta. Un valor mayor ralentiza la órbita.
ORBIT_DIRECTION = 1  # 1: horario; -1: antihorario.
ASSEMBLY_DURATION = 1.0  # Segundos de ensamblaje completo.
DISASSEMBLY_DURATION = 1.2  # Segundos para volver del tablero a la órbita.
CONTRACTION_DURATION = 0.8  # Segundos para alcanzar el nuevo radio.
ORBIT_SCALE = (1.0, 0.86, 0.72)  # Escala de los semiejes con 0, 1 y 2 apoyos.
MIN_ORBIT_PERIOD = 2.0
MAX_ORBIT_PERIOD = 60.0

BRICK_SIZE = (36, 14)
VARIANT_NAMES = ("Arista gastada", "Prisma erosionado", "Fractura profunda")
SELECTED_VARIANT = 1
STONE = (100, 108, 120)
LIT_EDGE = (147, 151, 147)
FACET = (62, 68, 84)
SHADOW = (30, 35, 48)
VOID = (15, 18, 29)
BLOCKED = (180, 113, 111)
OPEN = (103, 216, 195)
DEFERRED = (218, 178, 111)


def _brick(variant: int) -> pygame.Surface:
    sprite = pygame.Surface(BRICK_SIZE, pygame.SRCALPHA)
    # Order the faces from the body in shadow to the worn lit edge.
    pygame.draw.polygon(sprite, SHADOW, ((0, 5), (3, 2), (29, 1), (35, 3), (35, 10), (31, 13), (4, 13), (0, 10)))
    pygame.draw.polygon(sprite, FACET, ((3, 6), (8, 7), (32, 6), (35, 3), (35, 9), (30, 11), (6, 12), (2, 9)))
    outlines = (
        ((1, 5), (5, 2), (29, 1), (35, 3), (31, 6), (7, 7), (3, 6)),
        ((1, 5), (4, 2), (12, 2), (14, 1), (24, 1), (26, 2), (30, 1), (35, 3),
         (32, 6), (24, 6), (22, 7), (9, 7), (6, 6), (3, 7)),
        ((1, 5), (4, 2), (10, 2), (12, 4), (16, 1), (26, 1), (28, 3), (31, 1),
         (35, 3), (33, 6), (26, 6), (23, 7), (19, 5), (17, 7), (6, 7), (3, 9)),
    )
    pygame.draw.polygon(sprite, STONE, outlines[variant])
    pygame.draw.line(sprite, LIT_EDGE, (5, 2), (11, 2))
    pygame.draw.line(sprite, LIT_EDGE, (17, 1), (23, 1))
    pygame.draw.line(sprite, LIT_EDGE, (29, 2), (32, 2))
    pygame.draw.line(sprite, (125, 127, 130), (8, 4), (13, 4))
    pygame.draw.line(sprite, (125, 127, 130), (24, 4), (28, 4))
    if variant == 1:
        pygame.draw.lines(sprite, FACET, False, ((23, 2), (21, 3), (22, 5), (20, 6)))
        sprite.set_at((5, 10), STONE)
    elif variant == 2:
        pygame.draw.lines(sprite, SHADOW, False, ((13, 3), (11, 5), (13, 7), (12, 9)))
        pygame.draw.lines(sprite, SHADOW, False, ((28, 3), (25, 5), (25, 8)))
    return sprite


class BridgeView:
    def __init__(self, gate: pygame.Rect):
        self.gate = gate.copy()
        self.bricks = tuple(_brick(index) for index in range(len(VARIANT_NAMES)))
        brick = self.bricks[SELECTED_VARIANT]
        self.bridge_bricks = (brick, pygame.transform.flip(brick, True, False))
        self.reset()

    def reset(self) -> None:
        self.supports = 0
        self.solid = True
        self.phase = 0.0
        self.orbit_period = min(MAX_ORBIT_PERIOD, max(MIN_ORBIT_PERIOD, ORBIT_PERIOD))
        self.assembly = 0.0
        self.orbit_scale = ORBIT_SCALE[0]
        self._radius_start = self.orbit_scale
        self._radius_target = self.orbit_scale
        self._radius_elapsed = CONTRACTION_DURATION

    @property
    def orbit_speed(self) -> float:
        return tau / self.orbit_period

    def adjust_orbit_period(self, seconds: float) -> None:
        self.orbit_period = min(MAX_ORBIT_PERIOD, max(MIN_ORBIT_PERIOD, self.orbit_period + seconds))

    @property
    def deferred(self) -> bool:
        return not self.solid and self.supports < CONSENSUS_THRESHOLD

    def update(self, dt: float, supports: int, solid: bool) -> None:
        self.supports = supports
        self.solid = solid
        self.phase = (self.phase + ORBIT_DIRECTION * self.orbit_speed * dt) % tau
        if solid:
            self.assembly = max(0.0, self.assembly - dt / DISASSEMBLY_DURATION)
        else:
            self.assembly = min(1.0, self.assembly + dt / ASSEMBLY_DURATION)

        target = ORBIT_SCALE[min(supports, CONSENSUS_THRESHOLD - 1)]
        if target != self._radius_target:
            self._radius_start = self.orbit_scale
            self._radius_target = target
            self._radius_elapsed = 0.0
        self._radius_elapsed = min(CONTRACTION_DURATION, self._radius_elapsed + dt)
        fraction = self._radius_elapsed / CONTRACTION_DURATION
        self.orbit_scale = self._radius_start + (target - self._radius_start) * fraction

    def stone_positions(self) -> tuple[tuple[float, float], ...]:
        cx, cy = self.gate.center
        # Smoothstep decouples the eased position from the linear, reversible clock.
        mix = self.assembly ** 2 * (3 - 2 * self.assembly)
        positions = []
        for index in range(8):
            theta = self.phase + index * tau / 8
            rx = (self.gate.width / 2 + 38 + index % 2 * 7) * self.orbit_scale
            ry = (self.gate.height / 2 + 28) * self.orbit_scale
            orbit_x = cx + rx * cos(theta)
            orbit_y = cy + ry * sin(theta)
            row_y = self.gate.top + (index + 0.5) * self.gate.height / 8
            positions.append((orbit_x + (cx - orbit_x) * mix, orbit_y + (row_y - orbit_y) * mix))
        return tuple(positions)

    def draw(self, surface: pygame.Surface) -> None:
        gate = self.gate
        color = BLOCKED if self.solid else DEFERRED if self.deferred else OPEN
        pygame.draw.rect(surface, VOID, gate)
        if not self.solid:
            # The continuous bed follows collisions immediately, even with the stones in flight.
            pygame.draw.rect(surface, FACET, gate)
            pygame.draw.rect(surface, STONE, gate.inflate(0, -4))
            for y in range(gate.top + 11, gate.bottom, 11):
                pygame.draw.line(surface, FACET, (gate.left, y), (gate.right - 1, y))

        previous_clip = surface.get_clip()
        if not self.solid and self.assembly == 1.0:
            surface.set_clip(previous_clip.clip(gate))
        positions = sorted(enumerate(self.stone_positions()), key=lambda item: item[1][1])
        for index, (x, y) in positions:
            brick = self.bridge_bricks[index % 2]
            surface.blit(brick, brick.get_rect(center=(round(x), round(y))))
        surface.set_clip(previous_clip)

        if self.solid:
            # As soon as the bridge blocks, expose a break even while the stones peel away.
            break_in_deck = pygame.Rect(gate.left, gate.centery - 13, gate.width, 26)
            pygame.draw.rect(surface, VOID, break_in_deck)
            pygame.draw.rect(surface, VOID, (gate.centerx - 3, gate.top, 6, gate.height))
            for x in (gate.left, gate.right - 2):
                pygame.draw.rect(surface, color, (x, gate.centery - 9, 2, 18))
        else:
            for y in (gate.top, gate.bottom - 1):
                pygame.draw.line(surface, color, (gate.left, y), (gate.right - 1, y))
