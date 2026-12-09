from math import ceil

import pygame

from game.beliefs import CONSENSUS_THRESHOLD, Belief, NPC, Proposition
from game.persuasion import EVIDENCE_NAME, OBSERVATION_RADIUS, PLAN_NAME, PROFILES
from game.player import Box
from game.world import (
    BOUNDS, BRIDGE, DURATION, EVIDENCE, EXIT, GATE, INSPECTION, LOAD_TEST, MECHANISM,
    PLAN, WALLS, Landmark, Result, World,
)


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
        self.bridge_fill = pygame.Surface(screen_rect(BRIDGE).size, pygame.SRCALPHA)
        self.shade = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.shade.fill((*BACKGROUND, 190))
        self.effects = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.panel = pygame.Surface((408, 340), pygame.SRCALPHA)
        self.panel.fill((17, 22, 31, 244))
        self.show_observation_radius = False
        self.gate_opacity = 1.0
        self.bridge_extension = 0.0

    def animate_transformations(self, world: World, dt: float) -> None:
        step = dt / FADE_SECONDS
        self.gate_opacity = min(1.0, max(0.0, self.gate_opacity + (step if world.gate_solid else -step)))
        self.bridge_extension = min(1.0, max(0.0, self.bridge_extension + (-step if world.bridge_solid else step)))

    def draw(self, world: World) -> None:
        self.screen.fill(BACKGROUND)
        pygame.draw.rect(self.screen, FLOOR, screen_rect(BOUNDS))
        middle = Box(GATE.right, BOUNDS.top, BRIDGE.left, BOUNDS.bottom)
        final = Box(BRIDGE.right, BOUNDS.top, BOUNDS.right, BOUNDS.bottom)
        pygame.draw.rect(self.screen, (27, 38, 49), screen_rect(middle))
        pygame.draw.rect(self.screen, (27, 42, 47), screen_rect(final))
        pygame.draw.rect(self.screen, WALL, screen_rect(BOUNDS), width=1)
        for wall in WALLS:
            pygame.draw.rect(self.screen, WALL, screen_rect(wall))
        pygame.draw.rect(self.screen, (36, 65, 65), screen_rect(EXIT), border_radius=8)
        pygame.draw.rect(self.screen, OPEN_COLOR, screen_rect(EXIT), width=2, border_radius=8)
        self.label("SALIDA", EXIT.center, self.small, OPEN_COLOR, center=True)
        self.draw_gate(world.gate_solid)
        self.draw_bridge(world.bridge_solid)
        self.label("Paso P1", (GATE.center[0], GATE.top - 14), self.small, TEXT, center=True)
        self.label("Pasarela P2", (BRIDGE.center[0], BRIDGE.top - 14), self.small, TEXT, center=True)
        if world.persuasion.watching_pass:
            self.label("E mira el paso", (GATE.center[0], GATE.top - 34), self.small, CLUE_COLOR, center=True)
        self.label("RECINTO INICIAL", (32, 106), self.small, MUTED)
        self.label("ZONA INTERMEDIA", (510, 106), self.small, MUTED)
        self.label("ZONA FINAL", (802, 106), self.small, MUTED)

        nearby = world.nearby_target() if world.result is Result.PLAYING and world.dialogue_npc is None else None
        self.draw_landmarks(world, nearby)
        observed = self.draw_observation(world)
        for npc in world.npcs:
            x, y = npc.position
            color, symbol, _ = BELIEF_STYLE[npc.beliefs[Proposition.P1]]
            _, second_symbol, _ = BELIEF_STYLE[npc.beliefs[Proposition.P2]]
            if npc is nearby:
                pygame.draw.circle(self.screen, TEXT, (x, y), 23, width=2)
            pygame.draw.circle(self.screen, color, (x, y), 17)
            self.label(npc.identifier, (x, y), self.medium, BACKGROUND, center=True)
            self.label(f"P1 {symbol}   P2 {second_symbol}", (x, y + 32), self.small, TEXT, center=True)

        pygame.draw.rect(self.screen, (146, 185, 255), screen_rect(world.player.box), border_radius=4)
        self.draw_hud(world)

        self.label("WASD / flechas  Mover    R  Reiniciar    F3  Radio de E    Esc  Salir", (20, 496), self.small, MUTED)
        if isinstance(nearby, NPC):
            prompt = f"E  Interactuar con {nearby.identifier}"
        elif nearby is EVIDENCE:
            prompt = "E  Recoger fragmento"
        elif nearby is MECHANISM:
            if not world.mechanism_available:
                prompt = "E  Revisar bloqueo"
            elif world.persuasion.mechanism_active:
                prompt = "E  Revisar demostración"
            else:
                prompt = "E  Activar mecanismo"
        elif nearby is PLAN:
            prompt = "E  Recoger plano"
        elif nearby is INSPECTION:
            prompt = "E  Inspeccionar soportes"
        elif nearby is LOAD_TEST:
            prompt = "E  Aplicar carga de prueba"
        else:
            prompt = ""
        if prompt:
            self.label(prompt, (940, 491), self.medium, right=True)
        if world.notice:
            self.label(world.notice, (20, 520), self.small, CLUE_COLOR)
        elif nearby is MECHANISM and world.mechanism_available:
            self.label("Al abrirse el Paso P1, el muro bloquea la palanca.", (20, 520), self.small, CLUE_COLOR)
        if observed:
            self.label(observed, (940, 520), self.small, OPEN_COLOR, right=True)
        if world.dialogue_npc is not None:
            self.draw_dialogue(world)
        if world.result is not Result.PLAYING:
            self.draw_result(world.result)

    def draw_hud(self, world: World) -> None:
        self.label("CREDENTIA / E05", (20, 14), self.medium)
        if not world.consensus(Proposition.P1):
            objective = "Consigue tres apoyos para abrir el paso."
        elif not world.persuasion.inspected_bridge:
            objective = "Explora la zona intermedia e inspecciona la pasarela."
        elif not world.consensus(Proposition.P2):
            objective = "Consigue tres apoyos para estabilizar la pasarela."
        else:
            objective = "Cruza la pasarela y alcanza la salida."
        self.label(objective, (20, 44), self.small)
        evidence = []
        if world.persuasion.has_evidence:
            evidence.append(EVIDENCE_NAME)
        if world.persuasion.has_plan:
            evidence.append(PLAN_NAME.lower())
        self.label("Evidencias  ·  " + (", ".join(evidence) or "ninguna"), (20, 68), self.small, CLUE_COLOR)

        for proposition, solid, x in ((Proposition.P1, world.gate_solid, 452), (Proposition.P2, world.bridge_solid, 658)):
            agreed = world.consensus(proposition)
            agreement = "consenso" if agreed else "sin consenso"
            if solid:
                status = "Bloqueado"
            elif agreed:
                status = "Transitable"
            else:
                status = "Transitable · cierre pendiente"
            title = "Paso" if proposition is Proposition.P1 else "Pasarela"
            self.label(f"{proposition.name}  ·  {title}", (x, 14), self.medium)
            self.label(f"{world.accepting(proposition)}/{CONSENSUS_THRESHOLD}  ·  {agreement}", (x, 44), self.small, MUTED)
            self.label(status, (x, 68), self.small, CLOSED_COLOR if solid else OPEN_COLOR)
        minutes, seconds = divmod(ceil(world.time_left), 60)
        self.label(f"{minutes:02d}:{seconds:02d}", (940, 12), self.large, right=True)

    def draw_landmarks(self, world: World, nearby: NPC | Landmark | None) -> None:
        for x in (GATE.left - 10, GATE.right + 10):
            for y in (GATE.top + 12, GATE.bottom - 12):
                pygame.draw.line(self.screen, MUTED, (x - 3, y), (x + 3, y), 2)
        for x in (438, 450, 510, 522):
            pygame.draw.ellipse(self.screen, WALL, (x - 3, 269 if x in (438, 510) else 277, 6, 10))

        x, y = EVIDENCE.position
        if not world.persuasion.has_evidence:
            pygame.draw.polygon(self.screen, CLUE_COLOR, ((x, y - 12), (x + 10, y), (x, y + 12), (x - 10, y)))
            self.label("Exploración", (x, y + 28), self.small, CLUE_COLOR, center=True)

        self.draw_mechanism(world)

        for target, symbol, color in (
            (PLAN, "=", CLUE_COLOR),
            (INSPECTION, "?", OPEN_COLOR if world.persuasion.inspected_bridge else CLUE_COLOR),
            (LOAD_TEST, "+", OPEN_COLOR if world.persuasion.load_test_done else MUTED),
        ):
            if target is PLAN and world.persuasion.has_plan:
                continue
            x, y = target.position
            pygame.draw.rect(self.screen, color, (x - 12, y - 12, 24, 24), width=2, border_radius=4)
            self.label(symbol, (x, y), self.medium, color, center=True)
            self.label(target.identifier, (x, y + 25), self.small, color, center=True)

        if isinstance(nearby, Landmark):
            pygame.draw.circle(self.screen, TEXT, nearby.position, 23, width=2)

    def draw_mechanism(self, world: World) -> None:
        x, y = MECHANISM.position
        available = world.mechanism_available
        color = OPEN_COLOR if available else CLOSED_COLOR
        joint = (GATE.left + 5, GATE.bottom + 24)
        pygame.draw.lines(self.screen, color, False, ((x, y), (x, joint[1]), joint), 3)
        pygame.draw.circle(self.screen, color, joint, 4)
        if world.persuasion.mechanism_active:
            pygame.draw.line(self.screen, CLUE_COLOR, (x, y), (GATE.left - 12, GATE.center[1]), 2)

        base = (x - 15, y - 15, 30, 30)
        pygame.draw.rect(self.screen, FLOOR, base, border_radius=5)
        pygame.draw.rect(self.screen, color, base, width=2, border_radius=5)
        lever_tip = (round(x + 8 - 16 * self.gate_opacity), y - 7)
        pygame.draw.line(self.screen, color, (x, y + 7), lever_tip, 3)
        pygame.draw.circle(self.screen, color, lever_tip, 3)
        status = "Disponible" if available else "Bloqueado por el Paso P1"
        self.label("Mecanismo", (x, y + 27), self.small, TEXT, center=True)
        self.label(status, (x, y + 44), self.small, color, center=True)
        if world.persuasion.mechanism_active:
            self.label("+ Demostración registrada", (x, y + 61), self.small, CLUE_COLOR, center=True)

    def draw_observation(self, world: World) -> str | None:
        observations = (
            ("E presenció la presentación", world.persuasion.witnessed_at),
            ("E presenció la demostración", world.persuasion.witnessed_load_at),
            ("E te vio cruzar el paso", world.persuasion.witnessed_pass_at),
        )
        message, witnessed_at = max(observations, key=lambda observation: (
            float("-inf") if observation[1] is None else observation[1]
        ))
        now = world.finished_at if world.finished_at is not None else world.clock()
        remaining = 0.0 if witnessed_at is None else max(0.0, 1 - (now - witnessed_at) / OBSERVATION_FLASH_SECONDS)
        if not self.show_observation_radius and not remaining:
            return None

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
        return message if remaining > 0 else None

    def draw_dialogue(self, world: World) -> None:
        npc = world.dialogue_npc
        role = PROFILES[npc.identifier][0]
        x, y = 520, 120
        self.screen.blit(self.panel, (x, y))
        pygame.draw.rect(self.screen, WALL, (x, y, *self.panel.get_size()), width=2)
        self.label(f"{npc.identifier}  ·  {role}", (x + 20, y + 18), self.large)
        for proposition in Proposition:
            color, symbol, belief = BELIEF_STYLE[npc.beliefs[proposition]]
            dx = 20 if proposition is Proposition.P1 else 207
            self.label(f"{proposition.name}  {symbol}  {belief}", (x + dx, y + 58), self.small, color)
        topic = world.dialogue_proposition
        self.label(f"{topic.name}  ·  {topic.value}", (x + 20, y + 88), self.medium, CLUE_COLOR)

        line = ""
        line_y = y + 124
        for word in world.dialogue_text.split():
            candidate = f"{line} {word}".strip()
            if self.small.size(candidate)[0] > self.panel.get_width() - 40:
                self.label(line, (x + 20, line_y), self.small)
                line_y += 19
                line = word
            else:
                line = candidate
        self.label(line, (x + 20, line_y), self.small)

        for number, action in enumerate(world.dialogue_actions, start=1):
            self.label(f"{number}   {action.value}", (x + 20, y + 202 + (number - 1) * 24), self.small, OPEN_COLOR)
        self.label("Tab  Cambiar proposición     E / Esc  Cerrar", (x + 20, y + 313), self.small, MUTED)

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

    def draw_bridge(self, solid: bool) -> None:
        rect = screen_rect(BRIDGE)
        pygame.draw.rect(self.screen, BACKGROUND, rect)
        if not solid:
            pygame.draw.rect(self.screen, (35, 78, 72), rect)
            for y in (rect.top + 3, rect.bottom - 4):
                pygame.draw.line(self.screen, OPEN_COLOR, (rect.left, y), (rect.right - 1, y), 2)
        self.bridge_fill.fill((0, 0, 0, 0))
        u = self.bridge_extension
        width = round(6 + (rect.width / 2 - 6) * u * u * (3 - 2 * u))
        for x in (0, rect.width - width):
            pygame.draw.rect(self.bridge_fill, (*OPEN_COLOR, 115), (x, 12, width, rect.height - 24))
        self.screen.blit(self.bridge_fill, rect)
        symbol = "X" if solid else ">"
        self.label(symbol, rect.center, self.medium, CLOSED_COLOR if solid else TEXT, center=True)

    def draw_result(self, result: Result) -> None:
        self.screen.blit(self.shade, (0, 0))
        won = result is Result.WON
        title = "Victoria" if won else "Tiempo agotado"
        detail = "Alcanzaste la salida con ambos consensos vigentes." if won else f"La partida terminó al cumplirse los {DURATION} segundos."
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
        pygame.display.set_caption("Credentia — E05")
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
                    view.bridge_extension = 0.0
                    dt = 0.0
                elif event.key == pygame.K_e:
                    world.interact()
                elif event.key == pygame.K_F3:
                    view.show_observation_radius = not view.show_observation_radius
                elif event.key == pygame.K_TAB:
                    topic = Proposition.P2 if world.dialogue_proposition is Proposition.P1 else Proposition.P1
                    world.select_proposition(topic)
                elif pygame.K_1 <= event.key <= pygame.K_4:
                    index = event.key - pygame.K_1
                    actions = world.dialogue_actions
                    if index < len(actions):
                        world.choose_action(actions[index])

            world.update(movement_direction(pygame.key.get_pressed()), dt)
            if world.result is Result.PLAYING:
                view.animate_transformations(world, dt)
            view.draw(world)
            pygame.display.flip()
    finally:
        pygame.quit()
