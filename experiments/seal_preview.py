"""Ejecutar con python -m experiments.seal_preview."""

import pygame

from game.beliefs import Belief, Proposition
from game.bridge import SELECTED_VARIANT, BridgeView
from game.ruins import BACKGROUND, MUTED, TEXT, screen_rect
from game.seal import SealView
from game.world import BRIDGE, GATE, SPAWN, World


SIZE = (720, 540)
GATE_RECT = screen_rect(BRIDGE)


class Preview:
    def __init__(self):
        self.world = World(clock=lambda: 0.0)
        self.seal = SealView(pygame.Rect((0, 0), GATE_RECT.size))
        self.tile = pygame.Surface(GATE_RECT.size)
        self.bridge_brick = BridgeView(screen_rect(GATE)).bricks[SELECTED_VARIANT]
        self.font = pygame.font.Font(None, 24)
        self.title = pygame.font.Font(None, 39)
        self.occupied = False

    def set_supports(self, supports):
        for index, npc in enumerate(self.world.npcs):
            npc.beliefs[Proposition.P2] = Belief.ACCEPT if index < supports else Belief.UNKNOWN

    def toggle_occupancy(self):
        self.world.update((0, 0), 0)
        if self.world.bridge_solid:
            return
        self.occupied = not self.occupied
        self.world.player.x, self.world.player.y = BRIDGE.center if self.occupied else SPAWN

    def reset(self):
        self.world.reset()
        self.seal.reset()
        self.occupied = False

    def update(self, dt):
        self.world.update((0, 0), dt)
        self.seal.update(dt, self.world.accepting(Proposition.P2), self.world.bridge_solid)

    def draw(self, screen):
        screen.fill(BACKGROUND)
        self.seal.draw(self.tile)
        if self.occupied:
            pygame.draw.circle(self.tile, TEXT, self.tile.get_rect().center, 5, width=1)
        screen.blit(self.title.render("Sello de las Certezas", True, TEXT), (32, 29))
        state = "Bloqueado" if self.seal.solid else "Cierre diferido" if self.seal.deferred else "Transitable"
        screen.blit(self.font.render(f"P2 · {self.seal.supports} apoyos · {state}", True, TEXT), (32, 82))

        screen.blit(self.tile, (52, 160))
        screen.blit(self.font.render("1×", True, MUTED), (52, 265))
        screen.blit(pygame.transform.scale_by(self.tile, 3), (210, 150))
        screen.blit(self.font.render("3×", True, MUTED), (210, 431))
        screen.blit(self.bridge_brick, (478, 162))
        screen.blit(pygame.transform.scale_by(self.bridge_brick, 3), (478, 196))
        screen.blit(self.font.render("Piedra del Puente", True, MUTED), (478, 255))
        screen.blit(self.font.render("0–5 Apoyos   Espacio Ocupar o despejar   R Reiniciar   Esc Salir", True, MUTED), (32, 484))


def run():
    pygame.init()
    try:
        screen = pygame.display.set_mode(SIZE)
        pygame.display.set_caption("Credentia · Preview del Sello")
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
                    if pygame.K_0 <= event.key <= pygame.K_5:
                        preview.set_supports(event.key - pygame.K_0)
                    elif event.key == pygame.K_SPACE:
                        preview.toggle_occupancy()
                    elif event.key == pygame.K_r:
                        preview.reset()
            preview.update(dt)
            preview.draw(screen)
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    run()
