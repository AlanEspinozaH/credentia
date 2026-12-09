from dataclasses import dataclass
from enum import Enum
from typing import Iterable


CONSENSUS_THRESHOLD = 3


class Belief(Enum):
    REJECT = 0
    UNKNOWN = 1
    ACCEPT = 2

    def next(self) -> "Belief":
        return Belief((self.value + 1) % len(Belief))


@dataclass
class NPC:
    identifier: str
    position: tuple[float, float]
    belief: Belief


def count_accepting(npcs: Iterable[NPC]) -> int:
    return len({npc.identifier for npc in npcs if npc.belief is Belief.ACCEPT})
