"""Ejecutar con python -m experiments.portal_preview."""

import pygame

from game.portal import PortalView
from game.ruins import BACKGROUND, MUTED, OPEN_COLOR, TEXT, screen_rect
from game.world import EXIT


SIZE = (720, 540)


class Preview:
    def __init__(self):
        self.tile = pygame.Surface(screen_rect(EXIT).size)
        self.portal = PortalView(self.tile.get_rect())
        self.title = pygame.font.Font(None, 39)
        self.font = pygame.font.Font(None, 24)
        self.reset()

    def reset(self):
        self.p1 = self.p2 = False
        self.portal.reset()

    def update(self, dt):
        self.portal.update(dt, self.p1 and self.p2)

    def draw(self, screen):
        screen.fill(BACKGROUND)
        self.tile.fill(BACKGROUND)
        self.portal.draw(self.tile)
        screen.blit(self.title.render("Portal del Velo", True, TEXT), (32, 29))
        for label, available, y in (("Consenso P1", self.p1, 85), ("Consenso P2", self.p2, 112)):
            state = "vigente" if available else "ausente"
            screen.blit(self.font.render(f"{label} · {state}", True, OPEN_COLOR if available else MUTED), (32, y))
        state = "Activo" if self.portal.active else "Latente"
        screen.blit(self.font.render(state, True, OPEN_COLOR if self.portal.active else TEXT), (32, 152))
        screen.blit(self.tile, (62, 223))
        screen.blit(self.font.render("1×", True, MUTED), (62, 321))
        screen.blit(pygame.transform.scale_by(self.tile, 3), (220, 155))
        screen.blit(self.font.render("3×", True, MUTED), (220, 425))
        screen.blit(self.font.render("1 Alternar P1   2 Alternar P2   R Reiniciar   Esc Salir", True, MUTED), (32, 484))


def run():
    pygame.init()
    try:
        screen = pygame.display.set_mode(SIZE)
        pygame.display.set_caption("Credentia · Preview del Portal")
        clock = pygame.time.Clock()
        preview = Preview()
        while True:
            dt = clock.tick(60) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    if event.key == pygame.K_1:
                        preview.p1 = not preview.p1
                    elif event.key == pygame.K_2:
                        preview.p2 = not preview.p2
                    elif event.key == pygame.K_r:
                        preview.reset()
            preview.update(dt)
            preview.draw(screen)
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    run()
