"""Espejo del Portal del Velo. Consume la disponibilidad decidida por la partida."""

from math import cos, pi, sin, tau

import pygame

from game.bridge import FACET, LIT_EDGE, SHADOW, STONE
from game.ruins import OPEN_COLOR, diamond, eased


RISE_SECONDS = 0.68
FADE_SECONDS = 0.9
PERIOD_SECONDS = 12.0
LATENT_EDGE = (95, 80, 131)
LATENT_REFLECTION = (147, 132, 184)
ACTIVE_REFLECTION = (133, 220, 215)


def _ellipse_point(center, rx, ry, angle):
    return round(center[0] + rx * cos(angle)), round(center[1] + ry * sin(angle))


class PortalView:
    def __init__(self, rect: pygame.Rect):
        self.rect = rect.copy()
        self._frame = pygame.Surface(rect.size, pygame.SRCALPHA)
        self._waves = self._frame.copy()
        self._mask = self._frame.copy()
        self._center = (rect.width // 2, rect.height // 2 - 3)
        cx, cy = self._center
        rx, ry = cx - 2, cy - 6
        self._mirror = pygame.Rect(0, 0, 2 * (rx - 8), 2 * (ry - 7))
        self._mirror.center = self._center

        # Espesor visible en el borde inferior y juntas radiales en la cara superior.
        angles = tuple(i * tau / 20 for i in range(20))
        outer = [_ellipse_point(self._center, rx, ry, a) for a in angles]
        inner = [_ellipse_point(self._center, rx - 9, ry - 8, a) for a in angles]
        pygame.draw.polygon(self._frame, SHADOW, [(x, y + 5) for x, y in outer])
        for i, a in enumerate(angles):
            j = (i + 1) % len(outer)
            lit = cos(a + 0.5 - 5 * pi / 4)
            color = LIT_EDGE if lit > 0.72 else STONE if lit > -0.45 else FACET
            pygame.draw.polygon(self._frame, color, (outer[i], outer[j], inner[j], inner[i]))
            pygame.draw.line(self._frame, SHADOW, outer[i], inner[i])
        chipped = outer[13]
        pygame.draw.lines(self._frame, SHADOW, False,
                          (chipped, (chipped[0] + 3, chipped[1] + 3), (chipped[0] + 2, chipped[1] + 6)))

        self._latent = self._surface_gradient((34, 27, 57), (11, 13, 25))
        self._lit = self._surface_gradient((38, 66, 77), (12, 19, 32))
        self._mask.fill((255, 255, 255, 0))
        pygame.draw.ellipse(self._mask, (255, 255, 255, 255), self._mirror.inflate(-2, -2))
        self.reset()

    def _surface_gradient(self, rim, center):
        surface = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        for band in range(11):
            fraction = band / 10
            color = tuple(round(a + (b - a) * fraction) for a, b in zip(rim, center))
            ellipse = self._mirror.inflate(-4 * band, -3 * band)
            if ellipse.width > 0 and ellipse.height > 0:
                pygame.draw.ellipse(surface, color, ellipse)
        return surface

    def reset(self) -> None:
        self.active = False
        self.phase = 0.0
        self.activity = 0.0

    def update(self, dt: float, active: bool) -> None:
        self.active = active
        self.phase = (self.phase + dt / PERIOD_SECONDS) % 1.0
        if active:
            self.activity = min(1.0, self.activity + dt / RISE_SECONDS)
        else:
            self.activity = max(0.0, self.activity - dt / FADE_SECONDS)

    def draw(self, surface: pygame.Surface) -> None:
        pos = self.rect.topleft
        surface.blit(self._frame, pos)
        surface.blit(self._lit if self.active else self._latent, pos)

        cx, cy = self._center
        strength = eased(self.activity)
        tint = ACTIVE_REFLECTION if self.active else LATENT_REFLECTION
        self._waves.fill((0, 0, 0, 0))
        # El reflejo lunar permanece tenue en reposo y vuelve a violeta al perder consenso.
        drift = round(2 * sin(tau * self.phase))
        pygame.draw.arc(self._waves, (*tint, round(61 + 24 * strength)),
                        (cx - 23 + drift, cy - 19, 39, 33), pi / 9, 8 * pi / 9, 2)
        if self.active:
            for i in range(3):
                u = (self.phase * 5 + i / 3) % 1.0
                wave = self._mirror.inflate(round(-46 * (1 - u)), round(-34 * (1 - u)))
                pygame.draw.ellipse(self._waves, (*tint, round(105 * strength * (1 - u))), wave, 1)
            for i in range(9):
                angle = tau * (3 * self.phase + i / 9)
                radius = 0.25 + ((i * 0.29 - self.phase * 4) % 1.0) * 0.68
                point = _ellipse_point(self._center, 29 * radius, 20 * radius, angle)
                pygame.draw.circle(self._waves, (*tint, round(140 * strength)), point, 1)
        else:
            # Una estela violeta amortigua el cambio sin mantener la señal de acceso.
            alpha = round((24 + 50 * strength) * (0.8 + 0.2 * sin(tau * self.phase)))
            pygame.draw.arc(self._waves, (*tint, alpha), (cx - 24, cy - 10, 48, 26), pi, 2 * pi)
        self._waves.blit(self._mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        surface.blit(self._waves, pos)

        mirror = self._mirror.move(pos)
        pygame.draw.ellipse(surface, OPEN_COLOR if self.active else LATENT_EDGE, mirror, 1)
        if self.active:
            center = (self.rect.x + cx, self.rect.y + cy)
            diamond(surface, OPEN_COLOR, center, 7, 11, 1)
            for offset in (-self._mirror.width // 2, self._mirror.width // 2 - 1):
                diamond(surface, OPEN_COLOR, (center[0] + offset, center[1]), 2, 3)
