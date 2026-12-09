from collections.abc import Callable
from enum import Enum, auto
from math import hypot
from time import monotonic

from game.beliefs import CONSENSUS_THRESHOLD, Belief, NPC, count_accepting
from game.player import Box, Player


BOUNDS = Box(20, 96, 940, 480)
GATE = Box(462, 244, 498, 332)
EXIT = Box(828, 246, 911, 330)
WALLS = (
    Box(GATE.left, BOUNDS.top, GATE.right, GATE.top),
    Box(GATE.left, GATE.bottom, GATE.right, BOUNDS.bottom),
)
SPAWN = (82, 287)
INTERACTION_RADIUS = 68
DURATION = 180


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
            NPC("A", (146, 160), Belief.ACCEPT),
            NPC("B", (158, 402), Belief.ACCEPT),
            NPC("C", (325, 195), Belief.UNKNOWN),
            NPC("D", (326, 382), Belief.UNKNOWN),
            NPC("E", (428, 288), Belief.REJECT),
        )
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

    def nearest_npc(self) -> NPC | None:
        def distance(npc: NPC) -> float:
            x, y = npc.position
            return hypot(x - self.player.x, y - self.player.y)

        npc = min(self.npcs, key=lambda npc: (distance(npc), npc.identifier))
        return npc if distance(npc) <= INTERACTION_RADIUS else None

    def interact(self) -> None:
        if not self._still_playing(self.clock()):
            return
        npc = self.nearest_npc()
        if npc is not None:
            npc.belief = npc.belief.next()
            self._sync_gate()

    def update(self, direction: tuple[float, float], dt: float) -> None:
        if not self._still_playing(self.clock()):
            return

        self._sync_gate()
        obstacles = (*WALLS, GATE) if self.gate_solid else WALLS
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
            return False
        return True

    def _sync_gate(self) -> None:
        self.gate_solid = not self.consensus and not self.player.box.overlaps(GATE)
