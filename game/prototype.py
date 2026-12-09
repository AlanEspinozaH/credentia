from math import ceil

import pygame

from game.beliefs import CONSENSUS_THRESHOLD, Belief
from game.player import Box
from game.world import BOUNDS, EXIT, GATE, WALLS, Result, World


WINDOW_SIZE = (960, 540)
FADE_SECONDS = 0.28
BACKGROUND = (17, 22, 31)
FLOOR = (25, 32, 43)
WALL = (71, 83, 99)
TEXT = (241, 245, 251)
MUTED = (177, 191, 206)
OPEN_COLOR = (105, 223, 194)
CLOSED_COLOR = (252, 158, 122)
BELIEF_STYLE = {
    Belief.REJECT: (CLOSED_COLOR, "-", "Rechaza"),
    Belief.UNKNOWN: ((248, 211, 125), "?", "Duda"),
    Belief.ACCEPT: (OPEN_COLOR, "+", "Acepta"),
}


def screen_rect(box: Box) -> pygame.Rect:
    return pygame.Rect(
        round(box.left), round(box.top), round(box.right - box.left), round(box.bottom - box.top)
    )


def movement_direction(keys: pygame.key.ScancodeWrapper) -> tuple[int, int]:
    return (
        (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT]),
        (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP]),
    )


class View:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.small = pygame.font.Font(None, 21)
        self.medium = pygame.font.Font(None, 27)
        self.large = pygame.font.Font(None, 40)
        self.gate_fill = pygame.Surface(screen_rect(GATE).size, pygame.SRCALPHA)
        self.shade = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.shade.fill((*BACKGROUND, 190))
        self.gate_opacity = 1.0

    def animate_gate(self, solid: bool, dt: float) -> None:
        step = dt / FADE_SECONDS
        self.gate_opacity = min(1.0, self.gate_opacity + step) if solid else max(
            0.0, self.gate_opacity - step
        )

    def draw(self, world: World) -> None:
        self.screen.fill(BACKGROUND)
        pygame.draw.rect(self.screen, FLOOR, screen_rect(BOUNDS))
        pygame.draw.rect(self.screen, WALL, screen_rect(BOUNDS), width=1)
        for wall in WALLS:
            pygame.draw.rect(self.screen, WALL, screen_rect(wall))
        pygame.draw.rect(self.screen, (36, 65, 65), screen_rect(EXIT), border_radius=8)
        pygame.draw.rect(self.screen, OPEN_COLOR, screen_rect(EXIT), width=2, border_radius=8)
        self.label("SALIDA", EXIT.center, self.small, OPEN_COLOR, center=True)
        self.draw_gate(world.gate_solid)

        nearby = world.nearest_npc() if world.result is Result.PLAYING else None
        for npc in world.npcs:
            x, y = npc.position
            color, symbol, label = BELIEF_STYLE[npc.belief]
            if npc is nearby:
                pygame.draw.circle(self.screen, TEXT, (x, y), 23, width=2)
            pygame.draw.circle(self.screen, color, (x, y), 17)
            self.label(npc.identifier, (x, y), self.medium, BACKGROUND, center=True)
            self.label(f"{symbol} {label}", (x, y + 34), self.small, color, center=True)

        pygame.draw.rect(self.screen, (146, 185, 255), screen_rect(world.player.box), border_radius=4)
        self.label("CREDENTIA / E01", (20, 14), self.medium)
        self.label("Consigue tres creyentes, atraviesa el paso y llega a la salida.", (20, 46), self.small)
        self.label("«Existe un paso transitable»", (20, 68), self.small, MUTED)
        self.label(f"Creyentes  {world.accepting} / {len(world.npcs)}", (584, 16), self.medium)
        agreement = "Consenso alcanzado" if world.consensus else f"Consenso a partir de {CONSENSUS_THRESHOLD}"
        self.label(agreement, (584, 44), self.small, MUTED)
        minutes, seconds = divmod(ceil(world.time_left), 60)
        self.label(f"{minutes:02d}:{seconds:02d}", (940, 12), self.large, right=True)
        if world.gate_solid:
            gate_status = "Barrera sólida"
        elif world.consensus:
            gate_status = "Barrera transitable"
        else:
            gate_status = "Barrera transitable hasta que salgas del paso"
        self.label(gate_status, (584, 68), self.small, CLOSED_COLOR if world.gate_solid else OPEN_COLOR)

        self.label("WASD / flechas  Mover     R  Reiniciar     Esc  Salir", (20, 503), self.small, MUTED)
        if nearby is not None:
            self.label(f"E  Cambiar creencia de {nearby.identifier}", (940, 501), self.medium, right=True)
        if world.result is not Result.PLAYING:
            self.draw_result(world.result)

    def draw_gate(self, solid: bool) -> None:
        rect = screen_rect(GATE)
        u = self.gate_opacity
        alpha = round(224 * u * u * (3 - 2 * u))
        self.gate_fill.fill((*CLOSED_COLOR, alpha))
        self.screen.blit(self.gate_fill, rect)
        if solid:
            pygame.draw.rect(self.screen, CLOSED_COLOR, rect, width=3)
            pygame.draw.line(self.screen, CLOSED_COLOR, rect.topleft, (rect.right - 1, rect.bottom - 1), 3)
            pygame.draw.line(self.screen, CLOSED_COLOR, (rect.right - 1, rect.top), (rect.left, rect.bottom - 1), 3)
        else:
            pygame.draw.line(self.screen, OPEN_COLOR, rect.topleft, (rect.right - 1, rect.top), 3)
            pygame.draw.line(self.screen, OPEN_COLOR, (rect.left, rect.bottom - 1), (rect.right - 1, rect.bottom - 1), 3)
            x, y = rect.center
            pygame.draw.lines(self.screen, OPEN_COLOR, False, ((x - 4, y - 8), (x + 4, y), (x - 4, y + 8)), 3)

    def draw_result(self, result: Result) -> None:
        self.screen.blit(self.shade, (0, 0))
        won = result is Result.WON
        title = "Victoria" if won else "Tiempo agotado"
        detail = "Atravesaste el paso y llegaste a la salida." if won else "La partida terminó al cumplirse los 180 segundos."
        self.label(title, (480, 226), self.large, OPEN_COLOR if won else CLOSED_COLOR, center=True)
        self.label(detail, (480, 268), self.medium, center=True)
        self.label("R  Volver a jugar     Esc  Salir", (480, 310), self.small, center=True)

    def label(self, text, position, font, color=TEXT, *, center=False, right=False) -> None:
        surface = font.render(text, True, color)
        rect = surface.get_rect()
        if center:
            rect.center = position
        elif right:
            rect.topright = position
        else:
            rect.topleft = position
        self.screen.blit(surface, rect)


def run() -> None:
    pygame.init()
    try:
        screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("Credentia — E01")
        pygame.key.set_repeat()
        frame_clock = pygame.time.Clock()
        view = View(screen)
        world = World()

        while True:
            dt = frame_clock.tick(60) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type != pygame.KEYDOWN:
                    continue
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key == pygame.K_r:
                    world.reset()
                    view.gate_opacity = 1.0
                    dt = 0.0
                if event.key == pygame.K_e:
                    world.interact()

            world.update(movement_direction(pygame.key.get_pressed()), dt)
            if world.result is Result.PLAYING:
                view.animate_gate(world.gate_solid, dt)
            view.draw(world)
            pygame.display.flip()
    finally:
        pygame.quit()
