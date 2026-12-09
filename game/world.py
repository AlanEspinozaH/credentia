from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto
from math import dist
from time import monotonic

from game.beliefs import CONSENSUS_THRESHOLD, Belief, NPC, Proposition, count_accepting
from game.player import Box, Player
from game.persuasion import COUNTERWEIGHT_NAME, EVIDENCE_NAME, PLAN_NAME, SUPPORTS_NAME, Action, Persuasion


BOUNDS = Box(20, 96, 940, 480)
GATE = Box(462, 244, 498, 332)
BRIDGE = Box(720, 244, 790, 332)
EXIT = Box(828, 246, 911, 330)
WALLS = (
    Box(GATE.left, BOUNDS.top, GATE.right, GATE.top),
    Box(GATE.left, GATE.bottom, GATE.right, BOUNDS.bottom),
    Box(BRIDGE.left, BOUNDS.top, BRIDGE.right, BRIDGE.top),
    Box(BRIDGE.left, BRIDGE.bottom, BRIDGE.right, BOUNDS.bottom),
)
SPAWN = (82, 287)
INTERACTION_RADIUS = 68
OBJECT_RADIUS = 40
DURATION = 270


@dataclass(frozen=True)
class Landmark:
    identifier: str
    position: tuple[float, float]


EVIDENCE = Landmark(EVIDENCE_NAME, (72, 208))
MECHANISM = Landmark("Mecanismo", (365, 398))
PLAN = Landmark(PLAN_NAME, (562, 174))
INSPECTION = Landmark(SUPPORTS_NAME, (673, 217))
LOAD_TEST = Landmark(COUNTERWEIGHT_NAME, (670, 370))


class Result(Enum):
    PLAYING = auto()
    WON = auto()
    LOST = auto()


class FeedbackKind(Enum):
    SUPPORT = auto()
    CONSENSUS = auto()
    DISCOVERY = auto()
    LOST_SUPPORT = auto()
    LOST_CONSENSUS = auto()
    VICTORY = auto()


@dataclass(frozen=True)
class FeedbackEvent:
    kind: FeedbackKind
    position: tuple[float, float]
    proposition: Proposition | None = None
    name: str = ""


class World:
    def __init__(self, clock: Callable[[], float] = monotonic):
        self.clock = clock
        self.reset()

    def reset(self) -> None:
        self.player = Player(*SPAWN)
        self.npcs = (
            NPC("A", (146, 160)),
            NPC("B", (158, 402), {Proposition.P1: Belief.REJECT, Proposition.P2: Belief.UNKNOWN}),
            NPC("C", (325, 195)),
            NPC("D", (444, 292)),
            NPC("E", (272, 330)),
        )
        self.persuasion = Persuasion()
        self.dialogue_npc: NPC | None = None
        self.dialogue_proposition = Proposition.P1
        self.dialogue_text = ""
        self.withdrawal_pending = False
        self.journal_open = False
        self.notice = ""
        self._feedback: list[FeedbackEvent] = []
        self.gate_solid = True
        self.bridge_solid = True
        self._pass_entry_side: int | None = None
        self.result = Result.PLAYING
        self.started_at = self.clock()
        self.finished_at: float | None = None

    def accepting(self, proposition: Proposition) -> int:
        return count_accepting(self.npcs, proposition)

    def consensus(self, proposition: Proposition) -> bool:
        return self.accepting(proposition) >= CONSENSUS_THRESHOLD

    def take_feedback(self) -> tuple[FeedbackEvent, ...]:
        events = tuple(self._feedback)
        self._feedback.clear()
        return events

    @property
    def mechanism_available(self) -> bool:
        return self.gate_solid

    @property
    def time_left(self) -> float:
        now = self.finished_at if self.finished_at is not None else self.clock()
        return max(0.0, DURATION - (now - self.started_at))

    def nearby_target(self) -> NPC | Landmark | None:
        position = (self.player.x, self.player.y)
        targets = [*self.npcs, MECHANISM, INSPECTION, LOAD_TEST]
        if not self.persuasion.has_evidence:
            targets.append(EVIDENCE)
        if not self.persuasion.has_plan:
            targets.append(PLAN)
        candidates = []
        for target in targets:
            distance = dist(position, target.position)
            radius = INTERACTION_RADIUS if isinstance(target, NPC) else OBJECT_RADIUS
            if distance <= radius:
                candidates.append((distance, target.identifier, target))
        return min(candidates, key=lambda entry: entry[:2])[2] if candidates else None

    @property
    def dialogue_actions(self) -> tuple[Action, ...]:
        if self.dialogue_npc is None:
            return ()
        return self.persuasion.actions_for(self.dialogue_npc, self.dialogue_proposition)

    def close_dialogue(self) -> None:
        self.dialogue_npc = None
        self.dialogue_text = ""
        self.withdrawal_pending = False

    def toggle_journal(self) -> None:
        if self._still_playing(self.clock()) and not self.withdrawal_pending:
            self.close_dialogue()
            self.journal_open = not self.journal_open

    def select_proposition(self, proposition: Proposition) -> None:
        if self._still_playing(self.clock()) and self.dialogue_npc is not None and not self.withdrawal_pending:
            self.dialogue_proposition = proposition
            self.dialogue_text = f"Tema de conversación · {proposition.title}"

    def interact(self) -> None:
        if not self._still_playing(self.clock()) or self.journal_open or self.withdrawal_pending:
            return
        if self.dialogue_npc is not None:
            self.close_dialogue()
            return
        target = self.nearby_target()
        if target is EVIDENCE:
            self.persuasion.has_evidence = True
            self._discover(target)
            self.notice = f"Recogiste el {EVIDENCE_NAME.lower()}. El investigador puede reconocer su origen."
        elif target is MECHANISM:
            if not self.mechanism_available:
                self.notice = "El acceso debe cerrarse por completo. Solo el puente alzado libera la máquina."
            else:
                if not self.persuasion.mechanism_active:
                    self._discover(target, "Señal de la máquina ancestral")
                self.persuasion.mechanism_active = True
                self.notice = "La máquina dejó una señal. Descríbesela al artesano aunque el puente haya bajado."
        elif target is PLAN:
            self.persuasion.has_plan = True
            self._discover(target)
            self.dialogue_proposition = Proposition.P2
            self.notice = "Nueva creencia por defender: abrir el portón\nTab cambia de creencia durante el diálogo."
        elif target is INSPECTION:
            if not self.persuasion.inspected_bridge:
                self._discover(target)
            self.persuasion.inspected_bridge = True
            self.notice = f"Viste marcas del puente y cómo los {SUPPORTS_NAME.lower()} reparten el peso."
        elif target is LOAD_TEST:
            if self.persuasion.inspected_bridge:
                if not self.persuasion.load_test_done:
                    self._discover(target, "Prueba del contrapeso")
                self.persuasion.load_test_done = True
                self.notice = f"Probaste el {COUNTERWEIGHT_NAME.lower()}. Los soportes repartieron el peso."
            else:
                self.notice = f"Inspecciona los {SUPPORTS_NAME.lower()} antes de aplicar la carga de prueba."
        elif isinstance(target, NPC):
            self.dialogue_npc = target
            self.dialogue_text = "Elige una acción para defender la creencia activa."
            self.notice = ""

    def choose_action(self, action: Action) -> None:
        now = self.clock()
        if not self._still_playing(now) or self.withdrawal_pending or action not in self.dialogue_actions:
            return
        if action is Action.WITHDRAW:
            self.withdrawal_pending = True
            return
        self._apply_dialogue_action(action, now)

    def resolve_withdrawal(self, *, confirm: bool) -> None:
        now = self.clock()
        if not self._still_playing(now) or not self.withdrawal_pending:
            return
        self.withdrawal_pending = False
        if confirm and Action.WITHDRAW in self.dialogue_actions:
            self._apply_dialogue_action(Action.WITHDRAW, now)

    def _apply_dialogue_action(self, action: Action, now: float) -> None:
        npc = self.dialogue_npc
        assert npc is not None
        before = npc.beliefs.copy()
        before_consensus = {proposition: self.consensus(proposition) for proposition in Proposition}
        position = (self.player.x, self.player.y)
        self.dialogue_text = self.persuasion.respond(
            action, npc, self.npcs, self.dialogue_proposition, position, now
        )
        self._sync_transformations()
        # B puede aceptar una proposición y revisar la otra en la misma acción.
        for proposition in Proposition:
            accepted = npc.beliefs[proposition] is Belief.ACCEPT
            if accepted == (before[proposition] is Belief.ACCEPT):
                continue
            kind = FeedbackKind.SUPPORT if accepted else FeedbackKind.LOST_SUPPORT
            self._feedback.append(FeedbackEvent(kind, npc.position, proposition))
            consensus = self.consensus(proposition)
            if consensus != before_consensus[proposition]:
                kind = FeedbackKind.CONSENSUS if consensus else FeedbackKind.LOST_CONSENSUS
                obstacle = GATE if proposition is Proposition.P1 else BRIDGE
                self._feedback.append(FeedbackEvent(kind, obstacle.center, proposition))

    def _discover(self, landmark: Landmark, name: str = "") -> None:
        self._feedback.append(FeedbackEvent(FeedbackKind.DISCOVERY, landmark.position, name=name or landmark.identifier))

    def update(self, direction: tuple[float, float], dt: float) -> None:
        now = self.clock()
        if not self._still_playing(now):
            return

        self._sync_transformations()
        obstacles = WALLS
        if self.gate_solid:
            obstacles += (GATE,)
        if self.bridge_solid:
            obstacles += (BRIDGE,)
        if self.dialogue_npc is None and not self.journal_open:
            before = self.player.box
            self.player.move(direction, dt, BOUNDS, obstacles)
            if self.persuasion.watching_pass and self.consensus(Proposition.P1):
                self._observe_pass_crossing(before, now)
        self._sync_transformations()

        if self.player.box.overlaps(EXIT) and all(self.consensus(proposition) for proposition in Proposition):
            now = self.clock()
            if self._still_playing(now):
                self.result = Result.WON
                self.finished_at = now
                self._feedback.append(FeedbackEvent(FeedbackKind.VICTORY, EXIT.center))

    def _still_playing(self, now: float) -> bool:
        if self.result is not Result.PLAYING:
            return False
        if now - self.started_at >= DURATION:
            self.result = Result.LOST
            self.finished_at = now
            self.close_dialogue()
            self.journal_open = False
            return False
        return True

    def _sync_transformations(self) -> None:
        pass_consensus = self.consensus(Proposition.P1)
        if not pass_consensus:
            self._pass_entry_side = None
        self.gate_solid = not pass_consensus and not self.player.box.overlaps(GATE)
        self.bridge_solid = not self.consensus(Proposition.P2) and not self.player.box.overlaps(BRIDGE)

    def _observe_pass_crossing(self, before: Box, now: float) -> None:
        before_side = self._pass_side(before)
        if before_side is not None:
            self._pass_entry_side = before_side
        after_side = self._pass_side(self.player.box)
        # La división une ambos límites. Cambiar de lado con el cuerpo completo
        # exige cruzar el puente, incluso en una sola actualización.
        if self._pass_entry_side is not None and after_side is not None and after_side != self._pass_entry_side:
            self.persuasion.witnessed_pass_at = now
            self.persuasion.watching_pass = False
            self._pass_entry_side = None

    @staticmethod
    def _pass_side(box: Box) -> int | None:
        if box.right <= GATE.left:
            return -1
        if box.left >= GATE.right:
            return 1
        return None
