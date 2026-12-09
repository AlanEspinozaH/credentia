from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto
from math import dist
from time import monotonic

from game.beliefs import CONSENSUS_THRESHOLD, Belief, NPC, Proposition, count_accepting
from game.player import Box, Player
from game.persuasion import EVIDENCE_NAME, PLAN_NAME, Action, Persuasion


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
INSPECTION = Landmark("Soportes", (673, 217))
LOAD_TEST = Landmark("Prueba de carga", (670, 370))


class Result(Enum):
    PLAYING = auto()
    WON = auto()
    LOST = auto()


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
        self.notice = ""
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
        self.dialogue_proposition = Proposition.P1
        self.dialogue_text = ""

    def select_proposition(self, proposition: Proposition) -> None:
        if self._still_playing(self.clock()) and self.dialogue_npc is not None:
            self.dialogue_proposition = proposition
            self.dialogue_text = f"Hablemos de {proposition.name}. Elige una acción."

    def interact(self) -> None:
        if not self._still_playing(self.clock()):
            return
        if self.dialogue_npc is not None:
            self.close_dialogue()
            return
        target = self.nearby_target()
        if target is EVIDENCE:
            self.persuasion.has_evidence = True
            self.notice = f"Recogiste el {EVIDENCE_NAME.lower()}. Llévaselo a B."
        elif target is MECHANISM:
            if not self.mechanism_available:
                self.notice = "El Paso P1 debe cerrarse por completo para liberar el mecanismo."
            else:
                self.persuasion.mechanism_active = True
                self.notice = "Demostración registrada. Muéstrasela a D aunque el paso se abra."
        elif target is PLAN:
            self.persuasion.has_plan = True
            self.notice = "Recogiste el plano actualizado de los anclajes."
        elif target is INSPECTION:
            self.persuasion.inspected_bridge = True
            self.notice = "Viste marcas de tránsito junto al umbral y apoyos que reparten la carga."
        elif target is LOAD_TEST:
            if self.persuasion.inspected_bridge:
                self.persuasion.load_test_done = True
                self.notice = "Aplicaste la carga de prueba. Ambos apoyos la repartieron."
            else:
                self.notice = "Inspecciona los soportes antes de aplicar la carga de prueba."
        elif isinstance(target, NPC):
            self.dialogue_npc = target
            self.dialogue_text = f"Estás hablando con {target.identifier}. Elige una acción."
            self.notice = ""

    def choose_action(self, action: Action) -> None:
        now = self.clock()
        if not self._still_playing(now) or self.dialogue_npc is None or action not in self.dialogue_actions:
            return
        position = (self.player.x, self.player.y)
        self.dialogue_text = self.persuasion.respond(
            action, self.dialogue_npc, self.npcs, self.dialogue_proposition, position, now
        )
        self._sync_transformations()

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
        if self.dialogue_npc is None:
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

    def _still_playing(self, now: float) -> bool:
        if self.result is not Result.PLAYING:
            return False
        if now - self.started_at >= DURATION:
            self.result = Result.LOST
            self.finished_at = now
            self.close_dialogue()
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
        # El muro une ambos límites. Cambiar de lado con el cuerpo completo
        # exige atravesar su abertura, incluso con un solo paso de simulación.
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
