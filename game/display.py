from math import gcd

import pygame
from pygame._sdl2.video import Window


LETTERBOX_COLOR = (12, 11, 18)


def fit_viewport(window_size: tuple[int, int], logical_size: tuple[int, int]) -> pygame.Rect:
    width, height = window_size
    logical_width, logical_height = logical_size
    units = gcd(logical_width, logical_height)
    aspect_width, aspect_height = logical_width // units, logical_height // units
    available = min(width // aspect_width, height // aspect_height)
    whole = (available // units) * units
    # Usar escala entera si sacrifica como máximo el 5 % del tamaño disponible.
    if whole and whole * 20 >= available * 19:
        available = whole
    fitted_width, fitted_height = aspect_width * available, aspect_height * available
    return pygame.Rect((width - fitted_width) // 2, (height - fitted_height) // 2, fitted_width, fitted_height)


def to_logical(
    point: tuple[int, int], viewport: pygame.Rect, logical_size: tuple[int, int]
) -> tuple[int, int] | None:
    if not viewport.collidepoint(point):
        return None
    x, y = point
    return (
        (x - viewport.x) * logical_size[0] // viewport.width,
        (y - viewport.y) * logical_size[1] // viewport.height,
    )


class GameDisplay:
    def __init__(self, logical_size: tuple[int, int]):
        self.logical_size = logical_size
        self.fullscreen = False
        pygame.display.set_mode(logical_size, pygame.RESIZABLE)
        # Mantener una referencia SDL a la ventana durante toda la sesión.
        self._window = Window.from_display_module()
        self.scene = pygame.Surface(logical_size).convert()
        self._scaled: pygame.Surface | None = None

    def toggle_fullscreen(self) -> None:
        try:
            if self.fullscreen:
                self._window.set_windowed()
            else:
                # SDL conserva el tamaño y la maximización de esta misma ventana.
                self._window.set_fullscreen(desktop=True)
        except pygame.error:
            return
        self.fullscreen = not self.fullscreen

    def present(self) -> None:
        # SDL actualiza esta superficie al redimensionar o maximizar la ventana.
        target = pygame.display.get_surface()
        viewport = fit_viewport(target.get_size(), self.logical_size)
        if viewport.size != target.get_size():
            target.fill(LETTERBOX_COLOR)
        if viewport.size == self.logical_size:
            target.blit(self.scene, viewport.topleft)
        elif viewport.width and viewport.height:
            if self._scaled is None or self._scaled.get_size() != viewport.size:
                self._scaled = pygame.Surface(viewport.size, 0, self.scene)
            pygame.transform.scale(self.scene, viewport.size, self._scaled)
            target.blit(self._scaled, viewport.topleft)
        pygame.display.flip()
