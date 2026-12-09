from dataclasses import dataclass
from enum import Enum
from math import dist

from game.beliefs import Belief, NPC, Proposition


OBSERVATION_RADIUS = 125
EVIDENCE_NAME = "Fragmento del Olvido"
PLAN_NAME = "Plano del templo"
SUPPORTS_NAME = "Soportes del portón"
COUNTERWEIGHT_NAME = "Contrapeso del portón"


class Action(Enum):
    TALK = "Conversar"
    ARGUE = "Comparar las guías del puente"
    SHOW_EVIDENCE = "Mostrar el fragmento"
    REPORT_PASS_INSPECTION = "Describir las marcas del puente"
    ASK_SUPPORT = "Pedir el respaldo de A y D"
    SHOW_DEMONSTRATION = "Señalar el mecanismo activado"
    ANALYZE_SUPPORTS = f"Explicar los {SUPPORTS_NAME.lower()}"
    SHOW_PLAN = f"Mostrar el {PLAN_NAME.lower()}"
    SHOW_LOAD_TEST = "Explicar la prueba del contrapeso"
    WITHDRAW = "Retirar apoyo"
    WATCH_PASS = "Pedir que observe el puente"


class PassBasis(Enum):
    FRAGMENT = "fragmento"
    INSPECTION = "inspección"


PROFILES = {
    "A": ("El erudito", Action.ARGUE, "Las guías talladas muestran cómo se mueve el puente. Fíjate en sus bisagras."),
    "B": ("El investigador", Action.SHOW_EVIDENCE, "Quiero ver de qué piedra salió esa pieza. Busca un vestigio entre las losas del noroeste."),
    "C": ("El mediador", Action.ASK_SUPPORT, "El erudito y el artesano miran estas ruinas de forma distinta. Si A y D coinciden, tráeme su respaldo."),
    "D": ("El artesano", Action.SHOW_DEMONSTRATION, "Prueba la máquina ancestral antes de que el puente baje y trabe su palanca."),
    "E": ("El testigo", None, "Pídeme que mire el puente al cruzar. También puedo observar si le muestras el fragmento a B desde mi lado."),
}

P2_PROFILES = {
    "A": (Action.ANALYZE_SUPPORTS, f"Inspecciona los {SUPPORTS_NAME.lower()}. Quiero saber si permiten mover el portón."),
    "B": (Action.SHOW_PLAN, f"Tráeme el {PLAN_NAME.lower()}. Quiero comparar sus trazos con los anclajes del portón."),
    "C": (Action.ASK_SUPPORT, "Tráeme el respaldo de A y D sobre el portón. Quiero saber si coinciden también sobre esto."),
    "D": (Action.SHOW_LOAD_TEST, f"Aplica una carga al {COUNTERWEIGHT_NAME.lower()} y muéstrame cómo la reparten los soportes."),
    "E": (None, "Reproduce la prueba con el artesano desde mi lado. Necesito ver qué ocurre al cargar los apoyos."),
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
            return "Miraré el puente. Crúzalo por completo y vuelve a conversar conmigo."
        if action is Action.TALK:
            if npc.identifier == "E":
                if self.witnessed_pass_at is not None:
                    return self._accept(npc, proposition, "Te vi atravesar el puente descendido. Ahora creo que puede bajar.")
                if self.witnessed_at is not None:
                    return self._accept(npc, proposition, "Vi cómo le mostraste el fragmento a B. Por lo que observé, respaldo la propuesta.")
            if npc.beliefs[proposition] is Belief.ACCEPT:
                return "Sigo respaldando la propuesta."
            return PROFILES[npc.identifier][2]
        if action is Action.ARGUE:
            return self._accept(npc, proposition, "Las guías coinciden a ambos lados. Las bisagras tienen espacio para bajar el puente.")
        if action is Action.REPORT_PASS_INSPECTION:
            if not self.inspected_bridge:
                return "Cruza el puente e inspecciona el templo. Cuéntame qué marcas ves al otro lado."
            self.b_pass_basis = PassBasis.INSPECTION
            return self._accept(npc, proposition, "Las marcas continúan al otro lado. El puente debió bajar para que alguien cruzara.")
        if action is Action.SHOW_EVIDENCE:
            if not self.has_evidence:
                return "Aún te falta el fragmento. Explora el noroeste del recinto."
            if self.b_reviewed_plan:
                return f"El {PLAN_NAME.lower()} cambió cómo interpreto el fragmento. Cuéntame qué viste al cruzar el puente."
            if self._observed(npcs, position):
                self.witnessed_at = now
            if self.b_pass_basis is not PassBasis.INSPECTION:
                self.b_pass_basis = PassBasis.FRAGMENT
            return self._accept(npc, proposition, "El desgaste del vestigio parece venir de una bisagra. Por ahora, creo que el puente puede bajar.")
        if not self.mechanism_active:
            return "Primero activa el mecanismo al sur. La palanca de la máquina ancestral se libera con el puente alzado."
        return self._accept(npc, proposition, "La señal de la máquina llega a la bisagra del puente. Su eje todavía puede girar. Cuenten con mi respaldo.")

    def _respond_p2(
        self, action: Action, npc: NPC, npcs: tuple[NPC, ...], position: tuple[float, float], now: float
    ) -> str:
        proposition = Proposition.P2
        if action is Action.TALK:
            if npc.identifier == "E" and self.witnessed_load_at is not None:
                return self._accept(npc, proposition, f"Vi con D cómo el {COUNTERWEIGHT_NAME.lower()} repartía la carga. Creo que el portón puede abrirse.")
            if npc.beliefs[proposition] is Belief.ACCEPT:
                return "Sigo creyendo que el portón puede abrirse."
            return P2_PROFILES[npc.identifier][1]
        if action is Action.ANALYZE_SUPPORTS:
            if not self.inspected_bridge:
                return f"Primero inspecciona los {SUPPORTS_NAME.lower()} en el templo."
            return self._accept(npc, proposition, "Los soportes reparten el peso y dejan libres las guías. El portón puede abrirse.")
        if action is Action.SHOW_PLAN:
            if not self.has_plan:
                return f"Necesito el {PLAN_NAME.lower()}. Búscalo en la zona intermedia."
            self.b_reviewed_plan = True
            if npc.beliefs[Proposition.P1] is Belief.ACCEPT and self.b_pass_basis is PassBasis.FRAGMENT:
                npc.beliefs[Proposition.P1] = Belief.UNKNOWN
                self.b_pass_basis = None
                return self._accept(npc, proposition, f"El {PLAN_NAME.lower()} muestra cómo abrir el portón. El fragmento podría ser del templo, así que ya no me basta para creer que el puente baja.")
            return self._accept(npc, proposition, f"El {PLAN_NAME.lower()} muestra el movimiento del portón. Acepto que puede abrirse.")
        if not self.load_test_done:
            return f"Haz primero la prueba de carga en el {COUNTERWEIGHT_NAME.lower()}."
        if self._observed(npcs, position):
            self.witnessed_load_at = now
        return self._accept(npc, proposition, f"Los soportes resisten la carga. El {COUNTERWEIGHT_NAME.lower()} puede mover el portón.")

    @staticmethod
    def _observed(npcs: tuple[NPC, ...], position: tuple[float, float]) -> bool:
        observer = next(person for person in npcs if person.identifier == "E")
        return dist(position, observer.position) <= OBSERVATION_RADIUS

    @staticmethod
    def _accept(npc: NPC, proposition: Proposition, reply: str) -> str:
        npc.beliefs[proposition] = Belief.ACCEPT
        return reply
