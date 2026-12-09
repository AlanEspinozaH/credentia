from dataclasses import dataclass
from enum import Enum
from math import dist

from game.beliefs import Belief, NPC


OBSERVATION_RADIUS = 125
EVIDENCE_NAME = "Fragmento del umbral"


class Action(Enum):
    TALK = "Conversar"
    ARGUE = "Comparar las guías del muro"
    SHOW_EVIDENCE = "Mostrar el fragmento"
    ASK_SUPPORT = "Pedir el respaldo de A y D"
    SHOW_DEMONSTRATION = "Señalar el mecanismo activado"
    WITHDRAW = "Pedir que retire su respaldo"


PROFILES = {
    "A": ("Analítico", Action.ARGUE, "Si el muro oculta un paso, su estructura debería dar alguna pista."),
    "B": ("Empírico", Action.SHOW_EVIDENCE, "Busca una pieza en la zona de exploración, al noroeste."),
    "C": ("Social", Action.ASK_SUPPORT, "Escucharé la propuesta si A y D la respaldan. Pídemelo cuando estén de acuerdo."),
    "D": ("Pragmático", Action.SHOW_DEMONSTRATION, "Activa el mecanismo al sur y vuelve a mostrarme qué revela."),
    "E": ("Observador", None, "Muéstrale a B el fragmento desde mi lado. Podré contar lo que vea."),
}


@dataclass
class Persuasion:
    has_evidence: bool = False
    mechanism_active: bool = False
    witnessed_at: float | None = None

    def actions_for(self, npc: NPC) -> tuple[Action, ...]:
        primary = PROFILES[npc.identifier][1]
        actions = (Action.TALK,) if primary is None else (Action.TALK, primary)
        if npc.belief is Belief.ACCEPT:
            actions += (Action.WITHDRAW,)
        return actions

    def respond(
        self, action: Action, npc: NPC, npcs: tuple[NPC, ...], position: tuple[float, float], now: float
    ) -> str:
        if action is Action.WITHDRAW:
            npc.belief = Belief.UNKNOWN
            return "Retiro mi respaldo por ahora. Podemos volver a hablar."
        if action is Action.TALK:
            if npc.identifier == "E" and self.witnessed_at is not None:
                return self._accept(npc, "Vi cómo le mostraste el fragmento a B. Por lo que observé, respaldo la propuesta.")
            if npc.belief is Belief.ACCEPT:
                return "Sigo respaldando la propuesta."
            return PROFILES[npc.identifier][2]
        if action is Action.ARGUE:
            return self._accept(npc, "Las guías a ambos lados están alineadas. Tiene sentido que el muro oculte un paso.")
        if action is Action.SHOW_EVIDENCE:
            if not self.has_evidence:
                return "Aún te falta el fragmento. Explora el noroeste del recinto."
            observer = next(person for person in npcs if person.identifier == "E")
            if dist(position, observer.position) <= OBSERVATION_RADIUS:
                self.witnessed_at = now
            return self._accept(npc, "El desgaste de este fragmento coincide con el umbral. Acepto que hay un paso.")
        if action is Action.ASK_SUPPORT:
            supporters = {person.identifier for person in npcs if person.belief is Belief.ACCEPT}
            missing = [name for name in ("A", "D") if name not in supporters]
            if missing:
                return f"Todavía falta el respaldo de {' y '.join(missing)}. Vuelve cuando ambos acepten."
            return self._accept(npc, "A y D lo respaldan. Puedes contar también conmigo.")
        if not self.mechanism_active:
            return "Primero activa el mecanismo al sur. Así veremos qué señala."
        return self._accept(npc, "La señal del mecanismo termina justo en la barrera. Ahora sí respaldo la propuesta.")

    @staticmethod
    def _accept(npc: NPC, reply: str) -> str:
        npc.belief = Belief.ACCEPT
        return reply
