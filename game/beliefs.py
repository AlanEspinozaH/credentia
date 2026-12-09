from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable


CONSENSUS_THRESHOLD = 3


class Proposition(Enum):
    P1 = "El puente puede descender"
    P2 = "El portón puede abrirse"

    @property
    def title(self) -> str:
        return "Puente" if self is Proposition.P1 else "Portón"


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
