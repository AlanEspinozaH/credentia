from math import ceil

import pygame

from game.beliefs import CONSENSUS_THRESHOLD, Belief, NPC, Proposition
from game.feedback import Feedback, LOSS_COLOR, SUPPORT_COLOR
from game.introduction import TITLES as INTRO_TITLES, draw_illustration
from game.lab_characters import draw_npc_sprite, draw_player_sprite
from game.persuasion import EVIDENCE_NAME, OBSERVATION_RADIUS, PLAN_NAME, PROFILES, Action
from game.ruins import (
    BACKGROUND, CLUE_COLOR, CLOSED_COLOR, MEMORY_COLOR, MUTED, OPEN_COLOR, STONE,
    TEXT, WALL, Ruins, diamond, draw_lift_bridge, draw_temple_gate, draw_veil,
    drawbridge_symbol, screen_rect, seal_symbol,
)
from game.scenery import Scenery
from game.world import (
    BOUNDS, BRIDGE, DURATION, EVIDENCE, EXIT, GATE, INSPECTION, LOAD_TEST, MECHANISM,
    PLAN, FeedbackKind, Landmark, Result, World,
)


WINDOW_SIZE = (960, 540)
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
        self.ruins = Ruins(WINDOW_SIZE)
        self.scenery = Scenery(WINDOW_SIZE)
        self.shade = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.shade.fill((*BACKGROUND, 220))
        self.effects = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        self.panel = pygame.Surface((408, 340), pygame.SRCALPHA)
        self.panel.fill((*BACKGROUND, 249))
        self.feedback = Feedback(WINDOW_SIZE, self.small)
        self.show_observation_radius = False
        self.reset_animation()

    def reset_animation(self) -> None:
        self.bridge_raise = 1.0
        self.seal_open = 0.0
        self.portal_phase = 0.0
        self.feedback.reset()

    def animate_transformations(self, world: World, dt: float) -> None:
        step = dt / FADE_SECONDS
        self.bridge_raise = min(1.0, max(0.0, self.bridge_raise + (step if world.gate_solid else -step)))
        self.seal_open = min(1.0, max(0.0, self.seal_open + (-step if world.bridge_solid else step)))
        self.portal_phase = (self.portal_phase + dt / 2.2) % 1.0

    def draw(self, world: World) -> None:
        self.screen.blit(self.scenery.terrain, (0, 0))
        portal_active = world.consensus(Proposition.P1) and world.consensus(Proposition.P2)
        draw_veil(self.screen, screen_rect(EXIT), self.portal_phase, portal_active)
        self.tag_label("Portal del Velo", (EXIT.center[0], EXIT.bottom + 14), self.small, MEMORY_COLOR, center=True)
        draw_lift_bridge(self.screen, screen_rect(GATE), world.gate_solid, self.bridge_raise)
        draw_temple_gate(self.screen, screen_rect(BRIDGE), world.bridge_solid, self.seal_open)
        self.tag_label("Templo de las certezas", (512, 107), self.small, MUTED)
        self.tag_label("Horizonte desconocido", (928, 107), self.small, MUTED, right=True)
        for topic, box in ((Proposition.P1, GATE), (Proposition.P2, BRIDGE)):
            width = self.small.size(topic.title)[0]
            x, y = round(box.center[0] - (width + 22) / 2), round(box.top - 16)
            pygame.draw.rect(self.screen, BACKGROUND, (x - 6, y - 10, width + 29, 21), border_radius=4)
            TOPIC_SYMBOLS[topic](self.screen, CLUE_COLOR, (x + 4, y))
            self.label(topic.title, (x + 19, y - 6), self.small)
        if world.persuasion.watching_pass:
            self.tag_label("El testigo mira el puente", (GATE.center[0], GATE.top - 39), self.small, MEMORY_COLOR, center=True)

        can_interact = world.result is Result.PLAYING and world.dialogue_npc is None and not world.journal_open
        nearby = world.nearby_target() if can_interact else None
        self.draw_landmarks(world, nearby)
        observed = self.draw_observation(world)
        self.feedback.draw_world(self.screen)
        self.feedback.draw_edges(self.screen)
        self.draw_consensus_notice(world)
        for npc in world.npcs:
            draw_npc_sprite(self.screen, npc, highlighted=(npc is nearby))
        draw_player_sprite(self.screen, (world.player.x, world.player.y))
        self.screen.blit(self.scenery.foreground, (0, 0))
        for npc in world.npcs:
            self.draw_npc_labels(npc)
        self.draw_hud(world)

        self.label("WASD / flechas  Mover    J  Diario    R  Reiniciar    Esc  Cerrar / salir", (20, 496), self.small, MUTED)
        if isinstance(nearby, NPC):
            prompt = f"E  Hablar con {PROFILES[nearby.identifier][0].lower()}"
        elif nearby is EVIDENCE:
            prompt = "E  Recoger fragmento"
        elif nearby is MECHANISM:
            if not world.mechanism_available:
                prompt = "E  Revisar bloqueo"
            elif world.persuasion.mechanism_active:
                prompt = "E  Revisar demostración"
            else:
                prompt = "E  Accionar la máquina"
        elif nearby is PLAN:
            prompt = f"E  Recoger el {PLAN_NAME.lower()}"
        elif nearby is INSPECTION:
            prompt = f"E  Inspeccionar los {INSPECTION.identifier.lower()}"
        elif nearby is LOAD_TEST:
            prompt = f"E  Probar el {LOAD_TEST.identifier.lower()}"
        else:
            prompt = ""
        if prompt:
            self.label(prompt, (940, 491), self.medium, right=True)
        if world.notice:
            notice_lines = world.notice.splitlines()
            if len(notice_lines) == 1:
                self.label(notice_lines[0], (20, 520), self.small, CLUE_COLOR)
            else:
                for index, line in enumerate(notice_lines):
                    self.label(line, (20, 62 + index * 16), self.small, CLUE_COLOR if index == 0 else MUTED)
        elif nearby is MECHANISM and world.mechanism_available:
            self.label("Cuando baja el puente, su eje inmoviliza la máquina.", (20, 520), self.small, CLUE_COLOR)
        if observed:
            self.label(observed, (940, 520), self.small, MEMORY_COLOR, right=True)
        if world.dialogue_npc is not None:
            self.draw_dialogue(world)
        if world.journal_open:
            self.draw_journal(world)
        if world.result is not Result.PLAYING:
            self.draw_result(world)

    def draw_consensus_notice(self, world: World) -> None:
        effect = self.feedback.consensus_notice()
        if effect is None:
            self.tag_label("Recinto del olvido", (34, 107), self.small, MUTED)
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
        width, height = self.small.size(message)
        pygame.draw.rect(self.screen, BACKGROUND, (28, 103, width + 12, height + 8), border_radius=4)
        self.label(message, (34, 107), self.small, effect.color)

    def draw_npc_labels(self, npc: NPC) -> None:
        x, y = npc.position
        if npc.identifier == "D":
            name_center, belief_y = (x - 61, y - 9), y + 13
        else:
            name_center, belief_y = (x, y + 29), y + 47
        self.tag_label(PROFILES[npc.identifier][0], name_center, self.small, NPC_COLORS[npc.identifier], center=True)
        for index, proposition in enumerate(Proposition):
            left = name_center[0] - 38 + index * 39
            color, symbol, _ = BELIEF_STYLE[npc.beliefs[proposition]]
            badge = (left, belief_y - 9, 37, 19)
            pygame.draw.rect(self.screen, BACKGROUND, badge, border_radius=4)
            pygame.draw.rect(self.screen, STONE, badge, width=1, border_radius=4)
            TOPIC_SYMBOLS[proposition](self.screen, color, (left + 10, belief_y))
            self.label(symbol, (left + 27, belief_y), self.small, color, center=True)

    def draw_hud(self, world: World) -> None:
        self.label("El umbral de las certezas", (20, 14), self.medium)
        if not world.consensus(Proposition.P1):
            objective = "Consigue tres apoyos para bajar el puente."
        elif not world.persuasion.inspected_bridge:
            objective = f"Inspecciona los {INSPECTION.identifier.lower()} en el templo."
        elif not world.consensus(Proposition.P2):
            objective = "Consigue tres apoyos para abrir el portón."
        else:
            objective = "Cruza el portón y alcanza el Portal del Velo."
        self.label(objective, (20, 44), self.small)

        for proposition, solid, x in ((Proposition.P1, world.gate_solid, 452), (Proposition.P2, world.bridge_solid, 658)):
            agreed = world.consensus(proposition)
            count = world.accepting(proposition)
            support = "apoyo" if count == 1 else "apoyos"
            consensus_color = BELIEF_STYLE[Belief.ACCEPT if agreed else Belief.UNKNOWN][0]
            if solid:
                status = "Alzado · bloqueado" if proposition is Proposition.P1 else "Cerrado · bloqueado"
            elif agreed:
                status = "Descendido · transitable" if proposition is Proposition.P1 else "Abierto · transitable"
            else:
                status = "Cierre diferido · transitable"
            TOPIC_SYMBOLS[proposition](self.screen, consensus_color, (x + 8, 23))
            self.label(proposition.title, (x + 23, 14), self.medium)
            self.feedback.draw_counter(self.screen, proposition, (x - 4, 41))
            self.label(f"{count} {support} · mínimo {CONSENSUS_THRESHOLD}", (x, 44), self.small, consensus_color)
            self.label(status, (x, 68), self.small, BELIEF_STYLE[Belief.REJECT][0] if solid else consensus_color)
        minutes, seconds = divmod(ceil(world.time_left), 60)
        self.label(f"{minutes:02d}:{seconds:02d}", (940, 12), self.large, right=True)
        self.label(self.feedback.sound.status, (940, 51), self.small, MUTED, right=True)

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

        for target, symbol, color, title in (
            (PLAN, "=", CLUE_COLOR, PLAN_NAME),
            (INSPECTION, "?", OPEN_COLOR if world.persuasion.inspected_bridge else CLUE_COLOR, INSPECTION.identifier),
            (LOAD_TEST, "+", OPEN_COLOR if world.persuasion.load_test_done else MUTED, LOAD_TEST.identifier),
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
            pygame.draw.circle(self.screen, TEXT, nearby.position, 23, width=2)

    def draw_mechanism(self, world: World) -> None:
        x, y = MECHANISM.position
        available = world.mechanism_available
        color = OPEN_COLOR if available else CLOSED_COLOR
        recorded = world.persuasion.mechanism_active
        self.ruins.draw_machine(self.screen, color, recorded, self.bridge_raise)
        status = "Disponible" if available else "Bloqueada por el puente"
        labels = [("Máquina ancestral", TEXT), (status, color)]
        if recorded:
            labels.append(("+ Demostración registrada", CLUE_COLOR))
        width = max(self.small.size(label)[0] for label, _ in labels) + 20
        pygame.draw.rect(self.screen, BACKGROUND, (x - width // 2, y + 21, width, 8 + 16 * len(labels)), border_radius=5)
        for index, (label, label_color) in enumerate(labels):
            self.label(label, (x, y + 32 + index * 16), self.small, label_color, center=True)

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
                "Máquina ancestral · " + ("disponible" if world.mechanism_available else "bloqueada por el puente"),
                "Señal de la máquina · " + ("registrada" if notes.mechanism_active else "sin registro"),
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
        self.label("J / Esc  Cerrar    ·    El tiempo sigue corriendo", (232, 447), self.small, MUTED)

    def draw_menu(self, page: int) -> None:
        self.screen.blit(self.scenery.terrain, (0, 0))
        self.screen.blit(self.shade, (0, 0))
        self.label(TITLE, (52, 29), self.medium, CLUE_COLOR)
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
        screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption(TITLE)
        pygame.key.set_repeat()
        frame_clock = pygame.time.Clock()
        view = View(screen)
        world: World | None = None
        page = 0

        while True:
            dt = frame_clock.tick(60) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type != pygame.KEYDOWN:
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
                world.update(movement_direction(pygame.key.get_pressed()), dt)
                view.feedback.update(world.take_feedback(), dt)
                if world.result is Result.PLAYING:
                    view.animate_transformations(world, dt)
                view.draw(world)
            pygame.display.flip()
    finally:
        pygame.quit()