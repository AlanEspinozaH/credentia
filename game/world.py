from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto
from math import dist
from time import monotonic

from game.beliefs import CONSENSUS_THRESHOLD, Belief, NPC, count_accepting
from game.player import Box, Player
from game.persuasion import EVIDENCE_NAME, PROFILES, Action, Persuasion


BOUNDS = Box(20, 96, 940, 480)
GATE = Box(462, 244, 498, 332)
EXIT = Box(828, 246, 911, 330)
WALLS = (
    Box(GATE.left, BOUNDS.top, GATE.right, GATE.top),
    Box(GATE.left, GATE.bottom, GATE.right, BOUNDS.bottom),
)
SPAWN = (82, 287)
INTERACTION_RADIUS = 68
OBJECT_RADIUS = 40
DURATION = 180


@dataclass(frozen=True)
class Landmark:
    identifier: str
    position: tuple[float, float]


EVIDENCE = Landmark(EVIDENCE_NAME, (72, 208))
MECHANISM = Landmark("Mecanismo", (365, 398))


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
            NPC("A", (146, 160), Belief.UNKNOWN),
            NPC("B", (158, 402), Belief.REJECT),
            NPC("C", (325, 195), Belief.UNKNOWN),
            NPC("D", (425, 292), Belief.UNKNOWN),
            NPC("E", (265, 435), Belief.UNKNOWN),
        )
        self.persuasion = Persuasion()
        self.dialogue_npc: NPC | None = None
        self.dialogue_text = ""
        self.notice = ""
        self.gate_solid = True
        self.crossed_gate = False
        self.result = Result.PLAYING
        self.started_at = self.clock()
        self.finished_at: float | None = None

    @property
    def accepting(self) -> int:
        return count_accepting(self.npcs)

    @property
    def consensus(self) -> bool:
        return self.accepting >= CONSENSUS_THRESHOLD

    @property
    def time_left(self) -> float:
        now = self.finished_at if self.finished_at is not None else self.clock()
        return max(0.0, DURATION - (now - self.started_at))

    def nearby_target(self) -> NPC | Landmark | None:
        position = (self.player.x, self.player.y)
        targets = (*self.npcs, MECHANISM) if self.persuasion.has_evidence else (*self.npcs, MECHANISM, EVIDENCE)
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
        return self.persuasion.actions_for(self.dialogue_npc)

    def close_dialogue(self) -> None:
        self.dialogue_npc = None
        self.dialogue_text = ""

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
            self.persuasion.mechanism_active = True
            self.notice = "El mecanismo reveló una señal hacia el paso. Habla con D."
        elif isinstance(target, NPC):
            self.dialogue_npc = target
            self.dialogue_text = f"Estás hablando con {target.identifier}. Elige una acción."
            self.notice = ""

    def choose_action(self, action: Action) -> None:
        now = self.clock()
        if not self._still_playing(now) or self.dialogue_npc is None or action not in self.dialogue_actions:
            return
        position = (self.player.x, self.player.y)
        self.dialogue_text = self.persuasion.respond(action, self.dialogue_npc, self.npcs, position, now)
        self._sync_gate()

    def update(self, direction: tuple[float, float], dt: float) -> None:
        if not self._still_playing(self.clock()):
            return

        self._sync_gate()
        obstacles = (*WALLS, GATE) if self.gate_solid else WALLS
        if self.dialogue_npc is None:
            self.player.move(direction, dt, BOUNDS, obstacles)
        self._sync_gate()

        # La división une los límites del escenario. Desde el punto de inicio,
        # el jugador solo puede llegar por completo a la derecha por el paso.
        if self.player.box.left >= GATE.right:
            self.crossed_gate = True
        if self.crossed_gate and self.player.box.overlaps(EXIT):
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

    def _sync_gate(self) -> None:
        self.gate_solid = not self.consensus and not self.player.box.overlaps(GATE)
