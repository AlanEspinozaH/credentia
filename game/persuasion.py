from dataclasses import dataclass
from enum import Enum
from math import dist

from game.beliefs import Belief, NPC, Proposition


OBSERVATION_RADIUS = 125
EVIDENCE_NAME = "Fragmento del umbral"
PLAN_NAME = "Plano actualizado"


class Action(Enum):
    TALK = "Conversar"
    ARGUE = "Comparar las guías del muro"
    SHOW_EVIDENCE = "Mostrar el fragmento"
    REPORT_PASS_INSPECTION = "Describir las marcas del umbral"
    ASK_SUPPORT = "Pedir el respaldo de A y D"
    SHOW_DEMONSTRATION = "Señalar el mecanismo activado"
    ANALYZE_SUPPORTS = "Explicar la geometría de los soportes"
    SHOW_PLAN = "Mostrar el plano actualizado"
    SHOW_LOAD_TEST = "Reproducir la prueba de carga"
    WITHDRAW = "Pedir que retire su respaldo"
    WATCH_PASS = "Pedir que observe el paso"


class PassBasis(Enum):
    FRAGMENT = "fragmento"
    INSPECTION = "inspección"


PROFILES = {
    "A": ("Analítico", Action.ARGUE, "Si el muro oculta un paso, su estructura debería dar alguna pista."),
    "B": ("Empírico", Action.SHOW_EVIDENCE, "Busca una pieza en la zona de exploración, al noroeste."),
    "C": ("Social", Action.ASK_SUPPORT, "Escucharé la propuesta si A y D la respaldan. Pídemelo cuando estén de acuerdo."),
    "D": ("Pragmático", Action.SHOW_DEMONSTRATION, "Activa el mecanismo al sur y muéstrame la señal. Al abrirse el Paso P1, el muro bloquea la palanca."),
    "E": ("Observador", None, "Pídeme que mire el paso cuando vayas a cruzar o muéstrale a B el fragmento desde mi lado."),
}

P2_PROFILES = {
    "A": (Action.ANALYZE_SUPPORTS, "Inspecciona los soportes al otro lado del paso. Quiero saber cómo reparten el peso."),
    "B": (Action.SHOW_PLAN, "Trae el plano actualizado de la zona intermedia para que pueda examinar los apoyos."),
    "C": (Action.ASK_SUPPORT, "Pídeme el respaldo de A y D cuando ambos acepten que la pasarela es estable."),
    "D": (Action.SHOW_LOAD_TEST, "Prueba la carga en la zona intermedia y muéstrame cómo responden los apoyos."),
    "E": (None, "Reproduce la prueba de carga con D desde mi lado. Así podré observarla."),
}


@dataclass
class Persuasion:
    has_evidence: bool = False
    mechanism_active: bool = False
    witnessed_at: float | None = None
    witnessed_load_at: float | None = None
    watching_pass: bool = False
    witnessed_pass_at: float | None = None
    has_plan: bool = False
    inspected_bridge: bool = False
    load_test_done: bool = False
    b_reviewed_plan: bool = False
    b_pass_basis: PassBasis | None = None

    def actions_for(self, npc: NPC, proposition: Proposition) -> tuple[Action, ...]:
        primary = PROFILES[npc.identifier][1] if proposition is Proposition.P1 else P2_PROFILES[npc.identifier][0]
        actions = (Action.TALK,) if primary is None else (Action.TALK, primary)
        if npc.identifier == "B" and proposition is Proposition.P1:
            actions += (Action.REPORT_PASS_INSPECTION,)
        if npc.beliefs[proposition] is Belief.ACCEPT:
            actions += (Action.WITHDRAW,)
        if npc.identifier == "E" and proposition is Proposition.P1:
            actions += (Action.WATCH_PASS,)
        return actions

    def respond(
        self, action: Action, npc: NPC, npcs: tuple[NPC, ...], proposition: Proposition,
        position: tuple[float, float], now: float,
    ) -> str:
        if action is Action.WITHDRAW:
            npc.beliefs[proposition] = Belief.UNKNOWN
            if npc.identifier == "B" and proposition is Proposition.P1:
                self.b_pass_basis = None
            return "Retiro mi respaldo por ahora. Podemos volver a hablar."
        if action is Action.ASK_SUPPORT:
            supporters = {person.identifier for person in npcs if person.beliefs[proposition] is Belief.ACCEPT}
            missing = [name for name in ("A", "D") if name not in supporters]
            if missing:
                return f"Todavía falta el respaldo de {' y '.join(missing)}. Vuelve cuando ambos acepten esta proposición."
            return self._accept(npc, proposition, "A y D lo respaldan. Puedes contar también conmigo.")
        if proposition is Proposition.P2:
            return self._respond_p2(action, npc, npcs, position, now)

        if action is Action.WATCH_PASS:
            if self.witnessed_pass_at is not None:
                return "Ya te vi cruzar. Podemos conversar sobre lo que observé."
            self.watching_pass = True
            return "Miraré la abertura del muro. Atraviesa el paso por completo y vuelve a conversar conmigo."
        if action is Action.TALK:
            if npc.identifier == "E":
                if self.witnessed_pass_at is not None:
                    return self._accept(npc, proposition, "Te vi atravesar el muro por el paso abierto. Ahora respaldo que hay un paso transitable.")
                if self.witnessed_at is not None:
                    return self._accept(npc, proposition, "Vi cómo le mostraste el fragmento a B. Por lo que observé, respaldo la propuesta.")
            if npc.beliefs[proposition] is Belief.ACCEPT:
                return "Sigo respaldando la propuesta."
            return PROFILES[npc.identifier][2]
        if action is Action.ARGUE:
            return self._accept(npc, proposition, "Las guías a ambos lados están alineadas. Tiene sentido que el muro oculte un paso.")
        if action is Action.REPORT_PASS_INSPECTION:
            if not self.inspected_bridge:
                return "Cruza el paso e inspecciona la zona intermedia. Cuéntame qué marcas ves junto al umbral."
            self.b_pass_basis = PassBasis.INSPECTION
            return self._accept(npc, proposition, "Las marcas de tránsito continúan al otro lado del umbral. Eso respalda la existencia del paso.")
        if action is Action.SHOW_EVIDENCE:
            if not self.has_evidence:
                return "Aún te falta el fragmento. Explora el noroeste del recinto."
            if self.b_reviewed_plan:
                return "El plano cambió cómo interpreto el fragmento. Cuéntame qué observaste al cruzar el umbral."
            if self._observed(npcs, position):
                self.witnessed_at = now
            if self.b_pass_basis is not PassBasis.INSPECTION:
                self.b_pass_basis = PassBasis.FRAGMENT
            return self._accept(npc, proposition, "El desgaste de este fragmento coincide con el umbral. Acepto que hay un paso.")
        if not self.mechanism_active:
            return "Primero activa el mecanismo al sur. La palanca se libera cuando el Paso P1 está cerrado."
        return self._accept(npc, proposition, "La señal del mecanismo termina justo en la barrera. Ahora sí respaldo la propuesta.")

    def _respond_p2(
        self, action: Action, npc: NPC, npcs: tuple[NPC, ...], position: tuple[float, float], now: float
    ) -> str:
        proposition = Proposition.P2
        if action is Action.TALK:
            if npc.identifier == "E" and self.witnessed_load_at is not None:
                return self._accept(npc, proposition, "Vi cómo reprodujiste con D el reparto de la carga. Respaldo la estabilidad.")
            if npc.beliefs[proposition] is Belief.ACCEPT:
                return "Sigo respaldando la estabilidad de la pasarela."
            return P2_PROFILES[npc.identifier][1]
        if action is Action.ANALYZE_SUPPORTS:
            if not self.inspected_bridge:
                return "Primero inspecciona los soportes en la zona intermedia."
            return self._accept(npc, proposition, "Los soportes triangulados reparten el peso entre los dos extremos. Respaldo la estabilidad.")
        if action is Action.SHOW_PLAN:
            if not self.has_plan:
                return "Necesito el plano actualizado. Búscalo en la zona intermedia."
            self.b_reviewed_plan = True
            if npc.beliefs[Proposition.P1] is Belief.ACCEPT and self.b_pass_basis is PassBasis.FRAGMENT:
                npc.beliefs[Proposition.P1] = Belief.UNKNOWN
                self.b_pass_basis = None
                return self._accept(npc, proposition, "El plano respalda la pasarela. El fragmento pudo venir del refuerzo del muro: ya no me basta para creer en el paso.")
            return self._accept(npc, proposition, "El plano identifica los dos anclajes de la pasarela. Acepto que es estable.")
        if not self.load_test_done:
            return "Haz primero la prueba de carga junto a la pasarela."
        if self._observed(npcs, position):
            self.witnessed_load_at = now
        return self._accept(npc, proposition, "Tu demostración en el modelo reproduce el reparto de la carga entre ambos apoyos. Respaldo la estabilidad.")

    @staticmethod
    def _observed(npcs: tuple[NPC, ...], position: tuple[float, float]) -> bool:
        observer = next(person for person in npcs if person.identifier == "E")
        return dist(position, observer.position) <= OBSERVATION_RADIUS

    @staticmethod
    def _accept(npc: NPC, proposition: Proposition, reply: str) -> str:
        npc.beliefs[proposition] = Belief.ACCEPT
        return reply
