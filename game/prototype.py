from math import ceil

import pygame

from game.beliefs import CONSENSUS_THRESHOLD, Belief, NPC, Proposition
from game.bridge import BridgeView
from game.characters import CharacterSprites, TravelAnimation, depth_order
from game.display import GameDisplay
from game.feedback import Feedback, LOSS_COLOR, SUPPORT_COLOR
from game.introduction import TITLES as INTRO_TITLES, draw_illustration
from game.persuasion import EVIDENCE_NAME, OBSERVATION_RADIUS, PLAN_NAME, PROFILES, Action
from game.portal import PortalView
from game.ruins import (
    BACKGROUND, CLUE_COLOR, CLOSED_COLOR, MEMORY_COLOR, MUTED, OPEN_COLOR, STONE,
    TEXT, WALL, Ruins, diamond,
    drawbridge_symbol, screen_rect, seal_symbol,
)
from game.scenery import Scenery
from game.seal import SealView
from game.world import (
    BOUNDS, BRIDGE, DURATION, EVIDENCE, EXIT, GATE, INSPECTION, LOAD_TEST, MECHANISM,
    PLAN, WALLS, FeedbackKind, Landmark, Result, World,
)


WINDOW_SIZE = (960, 540)
SCENE_SPRITE_SIZE = (40, 40)
TITLE = "Credentia — El umbral de las certezas"
FADE_SECONDS = 0.28
OBSERVATION_FLASH_SECONDS = 2.5
BELIEF_STYLE = {
    Belief.REJECT: (LOSS_COLOR, "−", "Rechaza"),
    Belief.UNKNOWN: ((225, 138, 145), "?", "Duda"),
    Belief.ACCEPT: (SUPPORT_COLOR, "+", "Acepta"),
}
NPC_COLORS = {"A": (158, 203, 202), "B": (190, 193, 216), "C": (205, 172, 153),
              "D": (192, 173, 126), "E": MEMORY_COLOR}
TOPIC_SYMBOLS = {Proposition.P1: drawbridge_symbol, Proposition.P2: seal_symbol}
TOPIC_CHOICES = {Proposition.P1: "Bajar el puente", Proposition.P2: "Abrir el portón"}
MACHINE_NAME = "Máquina ancestral"


def movement_direction(keys: pygame.key.ScancodeWrapper) -> tuple[int, int]:
    return (
        (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT]),
        (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP]),
    )


class View:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.small = pygame.font.Font(None, 21)
        self.tab_font = pygame.font.Font(None, 19)
        self.medium = pygame.font.Font(None, 27)
        self.large = pygame.font.Font(None, 40)
        self.scenery = Scenery(WINDOW_SIZE)
        self.bridge = BridgeView(screen_rect(GATE))
        self.bridge_walls = tuple(screen_rect(wall) for wall in WALLS if wall.left == GATE.left)
        self.seal = SealView(screen_rect(BRIDGE))
        self.portal = PortalView(screen_rect(EXIT))
        self.characters = CharacterSprites(SCENE_SPRITE_SIZE)
        self.travel = TravelAnimation()
        self.shade = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.shade.fill((*BACKGROUND, 220))
        self.effects = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.panel = pygame.Surface((408, 340), pygame.SRCALPHA)
        self.panel.fill((*BACKGROUND, 249))
        self.feedback = Feedback(WINDOW_SIZE, self.small)
        self.show_observation_radius = False
        self.reset_animation()

    def reset_animation(self) -> None:
        self.bridge.reset()
        self.bridge_raise = 1.0
        self.seal.reset()
        self.portal.reset()
        self.travel.reset()
        self.feedback.reset()

    def animate_transformations(self, world: World, dt: float) -> None:
        self.bridge.update(dt, world.accepting(Proposition.P1), solid=world.gate_solid)
        step = dt / FADE_SECONDS
        self.bridge_raise = min(1.0, max(0.0, self.bridge_raise + (step if world.gate_solid else -step)))
        self.seal.update(dt, world.accepting(Proposition.P2), solid=world.bridge_solid)
        self.portal.update(dt, world.consensus(Proposition.P1) and world.consensus(Proposition.P2))

    def draw(self, world: World) -> None:
        terrain = self.scenery.terrain
        self.screen.blit(terrain, (0, 0))
        self.bridge.draw(self.screen)
        # Restaurar las caras opacas de P1 por delante de las piedras orbitales.
        for wall in self.bridge_walls:
            self.screen.blit(terrain, wall, wall)
        self.seal.draw(self.screen)
        self.portal.draw(self.screen)

        can_interact = world.result is Result.PLAYING and world.dialogue_npc is None and not world.journal_open
        nearby = world.nearby_target() if can_interact else None
        self.draw_landmarks(world, nearby)
        observed = self.draw_observation(world)
        self.draw_characters(world, nearby)
        self.screen.blit(self.scenery.foreground, (0, 0))
        self.feedback.draw_edges(self.screen)
        self.draw_map_labels(world)
        for npc in world.npcs:
            self.draw_npc_labels(npc)
        self.draw_hud(world)
        self.draw_context(world, nearby, observed)
        if world.dialogue_npc is not None:
            self.draw_dialogue(world)
        if world.journal_open:
            self.draw_journal(world)
        if world.result is not Result.PLAYING:
            self.draw_result(world)

    def draw_map_labels(self, world: World) -> None:
        portal_color = OPEN_COLOR if self.portal.active else MEMORY_COLOR
        self.tag_label("Portal del Velo", (EXIT.center[0], EXIT.bottom + 14), self.small, portal_color, center=True)
        self.tag_label("Recinto del olvido", (34, 107), self.small, MUTED)
        self.tag_label("Templo de las certezas", (512, 107), self.small, MUTED)
        self.tag_label("Horizonte desconocido", (928, 107), self.small, MUTED, right=True)
        for topic, box in ((Proposition.P1, GATE), (Proposition.P2, BRIDGE)):
            self.map_caption(topic.title, (round(box.center[0]), box.top - 16), CLUE_COLOR)
        if world.persuasion.watching_pass:
            self.tag_label("El testigo mira el puente", (GATE.center[0], GATE.top - 39), self.small, MEMORY_COLOR, center=True)

    def draw_characters(self, world: World, nearby: NPC | Landmark | None) -> None:
        positions = {npc.identifier: npc.position for npc in world.npcs}
        positions["V"] = (world.player.x, world.player.y)
        for position in positions.values():
            self.characters.blit_shadow(self.screen, position)
        if isinstance(nearby, NPC):
            x, y = nearby.position
            pygame.draw.ellipse(self.screen, TEXT, (x - 15, y + 3, 30, 12), width=1)
        self.feedback.draw_world(self.screen)
        for identifier in depth_order(positions):
            frame = self.characters.traveler(self.travel) if identifier == "V" else self.characters.npcs[identifier]
            self.characters.blit(self.screen, frame, positions[identifier])

    def draw_consensus_notice(self, world: World) -> None:
        effect = self.feedback.consensus_notice()
        if effect is None:
            return
        bridge = effect.event.proposition is Proposition.P1
        if effect.event.kind is FeedbackKind.CONSENSUS:
            message = "¡Consenso alcanzado! El puente desciende" if bridge else "¡Consenso alcanzado! El portón se abre"
        elif bridge:
            detail = "El puente vuelve a elevarse" if world.gate_solid else "El puente se elevará al despejarse"
            message = f"Consenso perdido. {detail}"
        else:
            detail = "El portón vuelve a cerrarse" if world.bridge_solid else "El portón se cerrará al despejarse"
            message = f"Consenso perdido. {detail}"
        self.label(message, (20, 66), self.tab_font, effect.color)

    def draw_npc_labels(self, npc: NPC) -> None:
        x, y = npc.position
        center = (x - 45, y + 24) if npc.identifier == "D" else (x, y + 24)
        badge = pygame.Rect(0, 0, 95, 21)
        badge.center = center
        pygame.draw.rect(self.screen, BACKGROUND, badge, border_radius=5)
        pygame.draw.rect(self.screen, WALL, badge, width=1, border_radius=5)
        self.label(npc.identifier, (badge.left + 11, badge.centery), self.small, NPC_COLORS[npc.identifier], center=True)
        for index, proposition in enumerate(Proposition):
            left = badge.left + 23 + index * 35
            color, symbol, _ = BELIEF_STYLE[npc.beliefs[proposition]]
            pygame.draw.line(self.screen, WALL, (left, badge.top + 4), (left, badge.bottom - 5))
            TOPIC_SYMBOLS[proposition](self.screen, color, (left + 11, badge.centery))
            self.label(symbol, (left + 26, badge.centery), self.small, color, center=True)

    def draw_hud(self, world: World) -> None:
        if not world.consensus(Proposition.P1):
            objective = "Baja el puente con tres apoyos"
        elif not world.persuasion.inspected_bridge:
            objective = f"Inspecciona los {INSPECTION.identifier.lower()}"
        elif not world.consensus(Proposition.P2):
            objective = "Abre el portón con tres apoyos"
        else:
            objective = "Alcanza el Portal del Velo"
        pygame.draw.line(self.screen, WALL, (20, 88), (939, 88))
        self.label("Objetivo actual", (20, 20), self.tab_font, CLUE_COLOR)
        self.label(objective, (20, 40), self.medium)
        self.draw_consensus_notice(world)

        for proposition, solid, x in ((Proposition.P1, world.gate_solid, 394), (Proposition.P2, world.bridge_solid, 611)):
            count = world.accepting(proposition)
            agreed = world.consensus(proposition)
            consensus_color = SUPPORT_COLOR if agreed else BELIEF_STYLE[Belief.UNKNOWN][0]
            if solid:
                status, status_color = "Bloqueado", LOSS_COLOR
            elif agreed:
                status, status_color = "Transitable", OPEN_COLOR
            else:
                status, status_color = "Cierre diferido · transitable", CLUE_COLOR
            card = (x, 12, 210, 66)
            pygame.draw.rect(self.screen, BACKGROUND, card, border_radius=6)
            pygame.draw.rect(self.screen, WALL, card, width=1, border_radius=6)
            TOPIC_SYMBOLS[proposition](self.screen, consensus_color, (x + 16, 25))
            self.label(proposition.title, (x + 31, 17), self.small)
            self.feedback.draw_counter(self.screen, proposition, (x + 6, 34))
            for index in range(CONSENSUS_THRESHOLD):
                color = consensus_color if index < count else WALL
                pygame.draw.rect(self.screen, color, (x + 12 + index * 17, 42, 13, 6), border_radius=2)
            noun = "apoyo" if count == 1 else "apoyos"
            self.label(f"{count} {noun} · mín. {CONSENSUS_THRESHOLD}", (x + 66, 37), self.tab_font, consensus_color)
            self.label(status, (x + 12, 58), self.tab_font, status_color)

        minutes, seconds = divmod(ceil(world.time_left), 60)
        self.label("Tiempo restante", (940, 19), self.tab_font, MUTED, right=True)
        self.label(f"{minutes:02d}:{seconds:02d}", (940, 36), self.large, right=True)

    def draw_landmarks(self, world: World, nearby: NPC | Landmark | None) -> None:
        for x in (GATE.left - 10, GATE.right + 10):
            for y in (GATE.top + 12, GATE.bottom - 12):
                pygame.draw.line(self.screen, MUTED, (x - 3, y), (x + 3, y), 2)
        for x in (438, 450, 510, 522):
            pygame.draw.ellipse(self.screen, WALL, (x - 3, 269 if x in (438, 510) else 277, 6, 10))

        x, y = EVIDENCE.position
        if not world.persuasion.has_evidence:
            diamond(self.screen, CLUE_COLOR, (x, y), 11, 14)
            diamond(self.screen, STONE, (x, y - 1), 4, 6, 1)
            self.tag_label("Vestigio", (x, y + 25), self.small, CLUE_COLOR, center=True)

        self.draw_mechanism(world)

        for target, symbol, title, color in (
            (PLAN, "=", "Plano", CLUE_COLOR),
            (INSPECTION, "?", "Soportes", OPEN_COLOR if world.persuasion.inspected_bridge else CLUE_COLOR),
            (LOAD_TEST, "+", "Contrapeso", OPEN_COLOR if world.persuasion.load_test_done else CLUE_COLOR),
        ):
            if target is PLAN and world.persuasion.has_plan:
                continue
            x, y = target.position
            diamond(self.screen, STONE, (x, y), 15, 17)
            diamond(self.screen, color, (x, y), 15, 17, 2)
            self.label(symbol, (x, y), self.medium, color, center=True)
            if target is INSPECTION:
                self.tag_label(title, (x - 23, y - 7), self.small, color, right=True)
            elif target is PLAN:
                self.tag_label(title, (x, y + 21), self.small, color, center=True)
            else:
                self.tag_label(title, (x, y + 25), self.small, color, center=True)

        if isinstance(nearby, Landmark):
            pygame.draw.circle(self.screen, TEXT, nearby.position, 23, width=1)

    def map_caption(self, label, center, color) -> None:
        width, height = self.tab_font.size(label)
        rect = pygame.Rect(0, 0, width + 12, height + 4)
        rect.center = center
        pygame.draw.rect(self.screen, BACKGROUND, rect, border_radius=4)
        self.label(label, center, self.tab_font, color, center=True)

    def draw_mechanism(self, world: World) -> None:
        x, y = MECHANISM.position
        available = world.mechanism_available
        color = OPEN_COLOR if available else CLOSED_COLOR
        recorded = world.persuasion.mechanism_active
        Ruins.draw_machine(self.screen, color, recorded, self.bridge_raise)
        self.map_caption("Máquina", (x, y + 27), MUTED)
        status = "+" if available else "×"
        self.map_caption(status, (x + 25, y - 10), color)
        if recorded:
            pygame.draw.circle(self.screen, BACKGROUND, (x + 25, y + 7), 7)
            diamond(self.screen, MEMORY_COLOR, (x + 25, y + 7), 4, 5)

    def draw_context(self, world: World, nearby: NPC | Landmark | None, observed: str | None) -> None:
        pygame.draw.line(self.screen, WALL, (20, 480), (939, 480))
        self.label("WASD / flechas  Mover    J  Diario y controles    R  Reiniciar    Esc  Cerrar / salir",
                   (20, 488), self.tab_font, MUTED)
        for index, line in enumerate(world.notice.splitlines()):
            self.label(line, (20, 507 + index * 15), self.tab_font, CLUE_COLOR if index == 0 else MUTED)

        if isinstance(nearby, NPC):
            name = f"{nearby.identifier} · {PROFILES[nearby.identifier][0]}"
            action = "E  Conversar · Tab para cambiar de creencia"
        elif nearby is MECHANISM:
            name = MACHINE_NAME
            recorded = world.persuasion.mechanism_active
            if not world.mechanism_available:
                action = "E  Revisar · bloqueada por el puente"
            elif recorded:
                action = "E  Revisar · disponible"
            else:
                action = "E  Accionar · el puente alzado libera la máquina"
            if recorded:
                action += " · señal registrada"
        elif nearby is not None:
            name = nearby.identifier
            if nearby is INSPECTION:
                action = "E  Inspeccionar"
            elif nearby is LOAD_TEST:
                action = ("E  Probar" if world.persuasion.inspected_bridge
                          else "E  Revisar · inspecciona los soportes primero")
            else:
                action = "E  Recoger"
        else:
            name = ""
            action = "E  Interactuar al acercarte" if world.dialogue_npc is None and not world.journal_open else ""

        if name:
            self.label(name, (940, 487), self.medium, right=True)
        if action:
            self.label(action, (940, 514), self.small, CLUE_COLOR if name else MUTED, right=True)
        if observed:
            self.map_caption(observed, (740, 469), MEMORY_COLOR)

    def draw_observation(self, world: World) -> str | None:
        observations = (
            ("El testigo vio el fragmento", world.persuasion.witnessed_at),
            ("El testigo vio la demostración", world.persuasion.witnessed_load_at),
            ("El testigo te vio cruzar el puente", world.persuasion.witnessed_pass_at),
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
            pygame.draw.circle(self.effects, (*MEMORY_COLOR, 32), observer.position, OBSERVATION_RADIUS)
            pygame.draw.circle(self.effects, (*MEMORY_COLOR, 145), observer.position, OBSERVATION_RADIUS, width=2)
        if remaining:
            radius = round(24 + (1 - remaining) * 22)
            pygame.draw.circle(self.effects, (*MEMORY_COLOR, round(255 * remaining)), observer.position, radius, width=3)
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
        topic = world.dialogue_proposition
        for index, proposition in enumerate(Proposition):
            left = x + 20 + index * 188
            active = topic is proposition
            rect = (left, y + 59, 179, 48)
            pygame.draw.rect(self.screen, (42, 43, 53) if active else BACKGROUND, rect, border_radius=5)
            pygame.draw.rect(self.screen, TEXT if active else WALL, rect, width=2 if active else 1, border_radius=5)
            self.label(TOPIC_CHOICES[proposition], (left + 27, y + 65), self.tab_font)
            color, symbol, belief = BELIEF_STYLE[npc.beliefs[proposition]]
            TOPIC_SYMBOLS[proposition](self.screen, color, (left + 15, y + 73))
            self.label(f"{symbol}  {belief}", (left + 30, y + 86), self.small, color)
            if active:
                self.label("Activa", (left + 168, y + 86), self.small, TEXT, right=True)
        self.label(f"«{topic.value}»", (x + 20, y + 116), self.medium, CLUE_COLOR)
        self.feedback.draw_dialogue_badge(self.screen, npc.position, topic, x + 340, y + 124)

        if world.withdrawal_pending:
            self.draw_withdrawal(world, x + 20, y)
            return

        self.paragraph(world.dialogue_text, (x + 20, y + 151), self.small, self.panel.get_width() - 40)

        for number, action in enumerate(world.dialogue_actions, start=1):
            name = f"Retirar apoyo al {topic.title.lower()}" if action is Action.WITHDRAW else action.value
            self.label(f"{number}   {name}", (x + 20, y + 211 + (number - 1) * 22), self.small, OPEN_COLOR)
        self.label("Tab: cambiar la creencia que intentas conseguir", (x + 20, y + 300), self.small, CLUE_COLOR)
        self.label("E / Esc  Cerrar", (x + 20, y + 321), self.small, MUTED)

    def draw_withdrawal(self, world: World, x: int, y: int) -> None:
        topic = world.dialogue_proposition
        count = world.accepting(topic)
        after = count - 1
        color = BELIEF_STYLE[Belief.ACCEPT if after >= CONSENSUS_THRESHOLD else Belief.UNKNOWN][0]
        if after >= CONSENSUS_THRESHOLD:
            outcome = "Se conserva el consenso."
            effect = "La transformación se mantendrá."
        elif world.consensus(topic):
            outcome = "Se perderá el consenso."
            effect = (
                "El puente volverá a elevarse cuando sea seguro hacerlo."
                if topic is Proposition.P1 else "El portón volverá a cerrarse cuando sea seguro hacerlo."
            )
        else:
            outcome = "La creencia seguirá sin consenso."
            effect = "El estado físico se mantendrá."
        before_unit = "apoyo" if count == 1 else "apoyos"
        after_unit = "apoyo" if after == 1 else "apoyos"
        self.label(f"Retirar apoyo al {topic.title.lower()}", (x, y + 151), self.medium, CLUE_COLOR)
        self.label(f"Ahora: {count} {before_unit}. Después: {after} {after_unit}.", (x, y + 186), self.small)
        self.label(outcome, (x, y + 217), self.small, color)
        self.paragraph(effect, (x, y + 242), self.small, self.panel.get_width() - 40)
        self.label("Enter  Confirmar    ·    Esc  Cancelar", (x, y + 306), self.small, CLUE_COLOR)

    def draw_journal(self, world: World) -> None:
        notes = world.persuasion
        area = pygame.Rect(205, 103, 550, 369)
        self.screen.blit(self.shade, (0, 96), area=pygame.Rect(0, 96, 960, 384))
        pygame.draw.rect(self.screen, BACKGROUND, area, border_radius=8)
        pygame.draw.rect(self.screen, MEMORY_COLOR, area, width=1, border_radius=8)
        self.label("Diario de descubrimientos", (232, 125), self.large)
        sections = (
            ("Vestigios", CLUE_COLOR, (
                f"{EVIDENCE_NAME} · {'recogido' if notes.has_evidence else 'por hallar'}",
                f"{PLAN_NAME} · {'recogido' if notes.has_plan else 'por hallar'}",
                INSPECTION.identifier + " · " + ("inspeccionados" if notes.inspected_bridge else "por inspeccionar"),
            )),
            ("Memoria del testigo", MEMORY_COLOR, (
                "Presentación del fragmento · " + ("observada" if notes.witnessed_at is not None else "sin registro"),
                "Cruce del puente · " + ("observado" if notes.witnessed_pass_at is not None else "en espera" if notes.watching_pass else "sin registro"),
                "Demostración de carga · " + ("observada" if notes.witnessed_load_at is not None else "sin registro"),
            )),
            ("Máquina y contrapeso", OPEN_COLOR, (
                MACHINE_NAME + " · " + ("disponible" if world.mechanism_available else "bloqueada por el puente"),
                ("+ disponible / × bloqueada · señal violeta " +
                 ("registrada" if notes.mechanism_active else "aún sin registrar")),
                LOAD_TEST.identifier + " · " + ("prueba realizada" if notes.load_test_done else "prueba pendiente"),
            )),
        )
        y = 169
        for title, color, entries in sections:
            self.label(title, (232, y), self.medium, color)
            y += 26
            for entry in entries:
                self.label(entry, (248, y), self.small)
                y += 18
            y += 10
        self.label("F11  Pantalla completa    ·    " + self.feedback.sound.status, (232, 433), self.tab_font, MUTED)
        self.label("J / Esc  Cerrar    ·    El tiempo sigue corriendo", (232, 451), self.tab_font, MUTED)

    def draw_menu(self, page: int) -> None:
        self.screen.blit(self.scenery.terrain, (0, 0))
        self.screen.blit(self.shade, (0, 0))
        self.label(TITLE, (52, 29), self.medium, CLUE_COLOR)
        self.label("F11  Pantalla completa", (620, 31), self.small, MUTED, right=True)
        self.label(self.feedback.sound.status, (820, 31), self.small, MUTED, right=True)
        self.label(f"{page + 1}/{len(INTRO_TITLES)}", (908, 29), self.medium, MUTED, right=True)
        card = (52, 70, 856, 385)
        pygame.draw.rect(self.screen, BACKGROUND, card, border_radius=9)
        pygame.draw.rect(self.screen, WALL, card, width=1, border_radius=9)
        self.label(INTRO_TITLES[page], (82, 119), self.large)
        draw_illustration(self.screen, page)
        if page == 0:
            self.paragraph("Despiertas entre ruinas suspendidas sobre el vacío. Un extraño portal parece ser tu única salida.",
                           (82, 182), self.medium, 365)
            self.label("Portal del Velo", (793, 263), self.small, MEMORY_COLOR, center=True)
        elif page == 1:
            self.paragraph("Cuando tres habitantes creen en lo mismo, la realidad se transforma. Explora y conversa con ellos para conseguir su apoyo.",
                           (82, 182), self.medium, 365)
            self.label("«Tres personas hacen un tigre»", (82, 332), self.medium, CLUE_COLOR)
        elif page == 2:
            self.paragraph("Primero baja el puente. Después abre el portón del templo.",
                           (82, 182), self.medium, 365)
            self.label("Puente", (695, 151), self.medium, CLUE_COLOR, center=True)
            self.label("Portón", (695, 293), self.medium, CLUE_COLOR, center=True)
        else:
            self.paragraph("Pulsa Tab durante una conversación para cambiar la creencia que intentas defender.",
                           (82, 167), self.medium, 365)
            controls = ("WASD o flechas  Mover", "E  Interactuar    ·    Tab  Cambiar creencia",
                        "1–4  Elegir acciones    ·    J  Diario")
            for index, control in enumerate(controls):
                self.label(control, (82, 240 + index * 21), self.small)
            self.paragraph("Retirar un apoyo puede deshacer una transformación. Hazlo solo cuando necesites cambiar tu estrategia.",
                           (82, 310), self.small, 365, CLUE_COLOR)
            self.label("270 segundos (4:30) al comenzar", (82, 395), self.medium, CLUE_COLOR)
            self.label("El erudito", (550, 159), self.medium)
            self.label(TOPIC_CHOICES[Proposition.P1], (578, 203), self.tab_font)
            self.label(TOPIC_CHOICES[Proposition.P2], (729, 203), self.tab_font, MUTED)
            TOPIC_SYMBOLS[Proposition.P1](self.screen, BELIEF_STYLE[Belief.ACCEPT][0], (564, 210))
            TOPIC_SYMBOLS[Proposition.P2](self.screen, BELIEF_STYLE[Belief.UNKNOWN][0], (715, 210))
            self.label("+ Acepta", (578, 225), self.tab_font, BELIEF_STYLE[Belief.ACCEPT][0])
            self.label("? Duda", (729, 225), self.tab_font, BELIEF_STYLE[Belief.UNKNOWN][0])
            self.label(f"«{Proposition.P1.value}»", (550, 263), self.small, CLUE_COLOR)
            self.label("1  Conversar", (550, 294), self.small)
            self.label("Tab  Cambiar la creencia", (550, 337), self.small, CLUE_COLOR)
            for x, belief, name in ((585, Belief.ACCEPT, "Aceptación"), (695, Belief.UNKNOWN, "Duda"),
                                    (805, Belief.REJECT, "Rechazo")):
                color, symbol, _ = BELIEF_STYLE[belief]
                self.label(f"{symbol} {name}", (x, 398), self.small, color, center=True)

        last_page = page == len(INTRO_TITLES) - 1
        action = "Comenzar partida" if last_page else "Enter / Espacio  Continuar"
        width, height = self.medium.size(action)
        button = pygame.Rect(0, 0, width + 48, height + 20)
        button.center = (480, 485)
        pygame.draw.rect(self.screen, (40, 76, 73), button, border_radius=5)
        pygame.draw.rect(self.screen, OPEN_COLOR, button, width=1, border_radius=5)
        self.label(action, button.center, self.medium, center=True)
        if page > 0:
            self.label("Flecha izquierda  Regresar", (52, 480), self.small, MUTED)
        self.label("S  Omitir introducción", (908, 480), self.small, MUTED, right=True)
        if last_page:
            self.label("Pulsa Enter o Espacio", (480, 520), self.small, MUTED, center=True)

    def draw_result(self, world: World) -> None:
        self.screen.blit(self.shade, (0, 0))
        won = world.result is Result.WON
        color = OPEN_COLOR if won else CLOSED_COLOR
        diamond(self.screen, color, (480, 160), 19, 19, 2)
        self.label("Victoria" if won else "El tiempo se agotó", (480, 211), self.large, color, center=True)
        if won:
            minutes, seconds = divmod(int(DURATION - world.time_left), 60)
            self.label(f"Tiempo empleado  {minutes:02d}:{seconds:02d}", (480, 252), self.medium, center=True)
            self.label(f"Consensos vigentes   Puente {world.accepting(Proposition.P1)}   ·   Portón {world.accepting(Proposition.P2)}",
                       (480, 283), self.medium, CLUE_COLOR, center=True)
            self.label("Atravesaste el Portal del Velo hacia una realidad desconocida.", (480, 320), self.medium, center=True)
            self.label("¿Descubriste un nuevo mundo o ayudaste a crearlo?", (480, 350), self.medium, MEMORY_COLOR, center=True)
        else:
            self.label("El vacío conserva las ruinas. Todavía puedes volver al umbral.", (480, 278), self.medium, center=True)
        self.label("R  Volver al recinto     Esc  Salir", (480, 405), self.small, MUTED, center=True)

    def paragraph(self, text, position, font, width, color=TEXT):
        x, y = position
        line = ""
        for word in text.split():
            candidate = f"{line} {word}".strip()
            if line and font.size(candidate)[0] > width:
                self.label(line, (x, y), font, color)
                y += font.get_height() + 5
                line = word
            else:
                line = candidate
        self.label(line, (x, y), font, color)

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

    def tag_label(self, text, position, font, color=TEXT, *, center=False, right=False) -> None:
        surface = font.render(text, True, color)
        rect = surface.get_rect()
        if center:
            rect.center = position
        elif right:
            rect.topright = position
        else:
            rect.topleft = position
        pill = rect.inflate(10, 4)
        pygame.draw.rect(self.screen, BACKGROUND, pill, border_radius=4)
        pygame.draw.rect(self.screen, STONE, pill, width=1, border_radius=4)
        self.label(text, position, font, color, center=center, right=right)


def run() -> None:
    pygame.mixer.pre_init(44100, -16, 1, 512)
    pygame.init()
    try:
        display = GameDisplay(WINDOW_SIZE)
        pygame.display.set_caption(TITLE)
        pygame.key.set_repeat()
        frame_clock = pygame.time.Clock()
        view = View(display.scene)
        world: World | None = None
        page = 0

        while True:
            dt = frame_clock.tick(60) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type != pygame.KEYDOWN:
                    continue
                if event.key == pygame.K_F11:
                    display.toggle_fullscreen()
                    continue
                if event.key == pygame.K_m:
                    view.feedback.sound.toggle()
                    continue
                if world is None:
                    if event.key == pygame.K_ESCAPE:
                        return
                    if event.key == pygame.K_LEFT:
                        page = max(0, page - 1)
                    elif event.key == pygame.K_s:
                        world = World()
                        dt = 0.0
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if page < len(INTRO_TITLES) - 1:
                            page += 1
                        else:
                            world = World()
                            dt = 0.0
                    continue
                if world.withdrawal_pending and event.key != pygame.K_r:
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        world.resolve_withdrawal(confirm=True)
                    elif event.key == pygame.K_ESCAPE:
                        world.resolve_withdrawal(confirm=False)
                    continue
                if event.key == pygame.K_ESCAPE:
                    if world.journal_open:
                        world.toggle_journal()
                    elif world.dialogue_npc is not None:
                        world.close_dialogue()
                    else:
                        return
                elif event.key == pygame.K_r:
                    world.reset()
                    view.reset_animation()
                    dt = 0.0
                elif event.key == pygame.K_e:
                    world.interact()
                elif event.key == pygame.K_j:
                    world.toggle_journal()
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

            if world is None:
                view.draw_menu(page)
            else:
                before = (world.player.x, world.player.y)
                world.update(movement_direction(pygame.key.get_pressed()), dt)
                view.travel.advance(before, (world.player.x, world.player.y), dt)
                view.feedback.update(world.take_feedback(), dt)
                view.animate_transformations(world, dt if world.result is Result.PLAYING else 0.0)
                view.draw(world)
            display.present()
    finally:
        pygame.quit()
