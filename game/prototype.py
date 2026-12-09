from math import ceil

import pygame

from game.beliefs import CONSENSUS_THRESHOLD, Belief, NPC
from game.persuasion import EVIDENCE_NAME, OBSERVATION_RADIUS, PROFILES
from game.player import Box
from game.world import BOUNDS, EVIDENCE, EXIT, GATE, MECHANISM, WALLS, Landmark, Result, World


WINDOW_SIZE = (960, 540)
FADE_SECONDS = 0.28
OBSERVATION_FLASH_SECONDS = 2.5
BACKGROUND = (17, 22, 31)
FLOOR = (25, 32, 43)
WALL = (71, 83, 99)
TEXT = (241, 245, 251)
MUTED = (177, 191, 206)
OPEN_COLOR = (105, 223, 194)
CLOSED_COLOR = (252, 158, 122)
CLUE_COLOR = (248, 211, 125)
BELIEF_STYLE = {
    Belief.REJECT: (CLOSED_COLOR, "-", "Rechaza"),
    Belief.UNKNOWN: (CLUE_COLOR, "?", "Duda"),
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
        self.effects = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.panel = pygame.Surface((400, 282), pygame.SRCALPHA)
        self.panel.fill((17, 22, 31, 244))
        self.show_observation_radius = False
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

        nearby = world.nearby_target() if world.result is Result.PLAYING and world.dialogue_npc is None else None
        self.draw_landmarks(world, nearby)
        observed = self.draw_observation(world)
        for npc in world.npcs:
            x, y = npc.position
            color, symbol, label = BELIEF_STYLE[npc.belief]
            if npc is nearby:
                pygame.draw.circle(self.screen, TEXT, (x, y), 23, width=2)
            pygame.draw.circle(self.screen, color, (x, y), 17)
            self.label(npc.identifier, (x, y), self.medium, BACKGROUND, center=True)
            self.label(f"{symbol} {label}", (x, y + 34), self.small, color, center=True)

        pygame.draw.rect(self.screen, (146, 185, 255), screen_rect(world.player.box), border_radius=4)
        self.label("CREDENTIA / E02", (20, 14), self.medium)
        self.label("Consigue tres creyentes, atraviesa el paso y llega a la salida.", (20, 46), self.small)
        self.label("«Existe un paso transitable»", (20, 68), self.small, MUTED)
        evidence = EVIDENCE_NAME if world.persuasion.has_evidence else "Sin evidencias"
        self.label(f"Evidencia  ·  {evidence}", (263, 68), self.small, CLUE_COLOR)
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

        self.label("WASD / flechas  Mover    R  Reiniciar    F3  Radio de E    Esc  Salir", (20, 496), self.small, MUTED)
        if isinstance(nearby, NPC):
            prompt = f"E  Interactuar con {nearby.identifier}"
        elif nearby is EVIDENCE:
            prompt = "E  Recoger fragmento"
        elif nearby is MECHANISM:
            prompt = "E  Revisar mecanismo" if world.persuasion.mechanism_active else "E  Activar mecanismo"
        else:
            prompt = ""
        if prompt:
            self.label(prompt, (940, 491), self.medium, right=True)
        if world.notice:
            self.label(world.notice, (20, 520), self.small, CLUE_COLOR)
        if observed:
            self.label("E presenció la presentación", (940, 520), self.small, OPEN_COLOR, right=True)
        if world.dialogue_npc is not None:
            self.draw_dialogue(world)
        if world.result is not Result.PLAYING:
            self.draw_result(world.result)

    def draw_landmarks(self, world: World, nearby: NPC | Landmark | None) -> None:
        for x in (GATE.left - 10, GATE.right + 10):
            for y in (GATE.top + 12, GATE.bottom - 12):
                pygame.draw.line(self.screen, MUTED, (x - 3, y), (x + 3, y), 2)

        x, y = EVIDENCE.position
        if not world.persuasion.has_evidence:
            pygame.draw.polygon(self.screen, CLUE_COLOR, ((x, y - 12), (x + 10, y), (x, y + 12), (x - 10, y)))
            self.label("Exploración", (x, y + 28), self.small, CLUE_COLOR, center=True)

        x, y = MECHANISM.position
        color = OPEN_COLOR if world.persuasion.mechanism_active else MUTED
        if world.persuasion.mechanism_active:
            pygame.draw.line(self.screen, color, (x, y), (GATE.left - 12, GATE.center[1]), 2)
        pygame.draw.rect(self.screen, FLOOR, (x - 15, y - 15, 30, 30), border_radius=5)
        pygame.draw.rect(self.screen, color, (x - 15, y - 15, 30, 30), width=2, border_radius=5)
        marker = "+" if world.persuasion.mechanism_active else "o"
        self.label(marker, (x, y), self.medium, color, center=True)
        self.label("Mecanismo", (x, y + 30), self.small, color, center=True)

        if nearby is EVIDENCE or nearby is MECHANISM:
            pygame.draw.circle(self.screen, TEXT, nearby.position, 23, width=2)

    def draw_observation(self, world: World) -> bool:
        witnessed_at = world.persuasion.witnessed_at
        now = world.finished_at if world.finished_at is not None else world.clock()
        remaining = 0.0 if witnessed_at is None else max(0.0, 1 - (now - witnessed_at) / OBSERVATION_FLASH_SECONDS)
        if not self.show_observation_radius and not remaining:
            return False

        observer = next(npc for npc in world.npcs if npc.identifier == "E")
        self.effects.fill((0, 0, 0, 0))
        if self.show_observation_radius:
            pygame.draw.circle(self.effects, (*OPEN_COLOR, 32), observer.position, OBSERVATION_RADIUS)
            pygame.draw.circle(self.effects, (*OPEN_COLOR, 145), observer.position, OBSERVATION_RADIUS, width=2)
        if remaining:
            radius = round(24 + (1 - remaining) * 22)
            pygame.draw.circle(self.effects, (*OPEN_COLOR, round(255 * remaining)), observer.position, radius, width=3)
        bounds = screen_rect(BOUNDS)
        self.screen.blit(self.effects, bounds.topleft, area=bounds)
        return remaining > 0

    def draw_dialogue(self, world: World) -> None:
        npc = world.dialogue_npc
        role = PROFILES[npc.identifier][0]
        x, y = 528, 124
        self.screen.blit(self.panel, (x, y))
        pygame.draw.rect(self.screen, WALL, (x, y, *self.panel.get_size()), width=2)
        self.label(f"{npc.identifier}  ·  {role}", (x + 20, y + 18), self.large)

        line = ""
        line_y = y + 65
        for word in world.dialogue_text.split():
            candidate = f"{line} {word}".strip()
            if self.medium.size(candidate)[0] > self.panel.get_width() - 40:
                self.label(line, (x + 20, line_y), self.medium)
                line_y += 24
                line = word
            else:
                line = candidate
        self.label(line, (x + 20, line_y), self.medium)

        for number, action in enumerate(world.dialogue_actions, start=1):
            self.label(f"{number}   {action.value}", (x + 20, y + 141 + (number - 1) * 31), self.medium, OPEN_COLOR)
        self.label("E / Esc   Cerrar conversación", (x + 20, y + 251), self.small, MUTED)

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
        pygame.display.set_caption("Credentia — E02")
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
                    if world.dialogue_npc is None:
                        return
                    world.close_dialogue()
                elif event.key == pygame.K_r:
                    world.reset()
                    view.gate_opacity = 1.0
                    dt = 0.0
                elif event.key == pygame.K_e:
                    world.interact()
                elif event.key == pygame.K_F3:
                    view.show_observation_radius = not view.show_observation_radius
                elif pygame.K_1 <= event.key <= pygame.K_3:
                    index = event.key - pygame.K_1
                    actions = world.dialogue_actions
                    if index < len(actions):
                        world.choose_action(actions[index])

            world.update(movement_direction(pygame.key.get_pressed()), dt)
            if world.result is Result.PLAYING:
                view.animate_gate(world.gate_solid, dt)
            view.draw(world)
            pygame.display.flip()
    finally:
        pygame.quit()
