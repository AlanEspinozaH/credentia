from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable


CONSENSUS_THRESHOLD = 3


class Proposition(Enum):
    P1 = "Existe un paso transitable"
    P2 = "La pasarela es estable"


class Belief(Enum):
    REJECT = 0
    UNKNOWN = 1
    ACCEPT = 2


@dataclass
class NPC:
    identifier: str
    position: tuple[float, float]
    beliefs: dict[Proposition, Belief] = field(
        default_factory=lambda: dict.fromkeys(Proposition, Belief.UNKNOWN)
    )


def count_accepting(npcs: Iterable[NPC], proposition: Proposition) -> int:
    return len({npc.identifier for npc in npcs if npc.beliefs[proposition] is Belief.ACCEPT})
