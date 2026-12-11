from math import dist

import pytest

from game.beliefs import Belief, Proposition
from game.persuasion import OBSERVATION_RADIUS, Action
from game.world import DURATION, EVIDENCE, GATE, MECHANISM, SPAWN, Result, World


class Clock:
    now = 0.0

    def __call__(self):
        return self.now


@pytest.fixture
def world():
    return World(clock=Clock())


def npc(world, identifier):
    return next(person for person in world.npcs if person.identifier == identifier)


def walk(world, x, y):
    # Direcciones cardinales y pasos de hasta un fotograma a 60 FPS.
    for axis, target in enumerate((x, y)):
        current = (world.player.x, world.player.y)[axis]
        direction = [0, 0]
        direction[axis] = 1 if target >= current else -1
        remaining = abs(target - current) / world.player.speed
        while remaining > 0:
            dt = min(remaining, 1 / 60)
            world.clock.now += dt
            world.update(tuple(direction), dt)
            remaining -= dt
            if world.result is not Result.PLAYING:
                return
        assert (world.player.x, world.player.y)[axis] == pytest.approx(target)


def use_object(world, landmark):
    walk(world, *landmark.position)
    assert world.nearby_target() is landmark
    world.interact()


def act(world, identifier, action, position=None, *, proposition=Proposition.P1):
    person = npc(world, identifier)
    walk(world, *(person.position if position is None else position))
    world.interact()
    assert world.dialogue_npc is person
    if world.dialogue_proposition is not proposition:
        world.select_proposition(proposition)
    assert action in world.dialogue_actions
    world.clock.now += 2
    world.choose_action(action)
    if action is Action.WITHDRAW:
        assert world.withdrawal_pending
        world.resolve_withdrawal(confirm=True)
    reply = world.dialogue_text
    world.close_dialogue()
    return reply


def test_e_opens_and_cancels_dialogue_without_changing_beliefs(world):
    a = npc(world, "A")
    walk(world, *a.position)
    world.choose_action(Action.ARGUE)
    assert world.accepting(Proposition.P1) == 0
    world.interact()
    assert world.dialogue_npc is a
    world.choose_action(Action.SHOW_EVIDENCE)
    assert world.accepting(Proposition.P1) == 0
    world.interact()
    assert world.dialogue_npc is None
    assert world.accepting(Proposition.P1) == 0


def test_b_requires_evidence_and_can_be_shown_it_again(world):
    b = npc(world, "B")
    reply = act(world, "B", Action.SHOW_EVIDENCE)
    assert "falta el fragmento" in reply
    assert b.beliefs[Proposition.P1] is Belief.REJECT

    use_object(world, EVIDENCE)
    act(world, "B", Action.SHOW_EVIDENCE)
    assert b.beliefs[Proposition.P1] is Belief.ACCEPT
    act(world, "B", Action.WITHDRAW)
    assert b.beliefs[Proposition.P1] is Belief.UNKNOWN
    act(world, "B", Action.SHOW_EVIDENCE)
    assert b.beliefs[Proposition.P1] is Belief.ACCEPT
    assert world.persuasion.has_evidence


@pytest.mark.parametrize("position,observed", [((110, 402), False), ((188, 402), True)])
def test_observation_depends_on_reachable_presentation_position(world, position, observed):
    observer = npc(world, "E")
    assert (dist(position, observer.position) <= OBSERVATION_RADIUS) is observed
    use_object(world, EVIDENCE)
    act(world, "B", Action.SHOW_EVIDENCE, position)
    assert npc(world, "B").beliefs[Proposition.P1] is Belief.ACCEPT
    assert observer.beliefs[Proposition.P1] is Belief.UNKNOWN
    assert (world.persuasion.witnessed_at is not None) is observed
    act(world, "E", Action.TALK)
    assert observer.beliefs[Proposition.P1] is (Belief.ACCEPT if observed else Belief.UNKNOWN)


def test_e_keeps_one_memory_after_repetition_and_leaving_the_area(world):
    use_object(world, EVIDENCE)
    east_of_b = (188, 402)
    act(world, "B", Action.SHOW_EVIDENCE, east_of_b)
    first_observation = world.persuasion.witnessed_at
    world.clock.now += 3
    act(world, "B", Action.SHOW_EVIDENCE, east_of_b)
    latest_observation = world.persuasion.witnessed_at
    assert latest_observation > first_observation

    walk(world, *SPAWN)
    act(world, "B", Action.SHOW_EVIDENCE, (110, 402))
    assert world.persuasion.witnessed_at == latest_observation
    assert npc(world, "E").beliefs[Proposition.P1] is Belief.UNKNOWN
    act(world, "E", Action.TALK)
    assert npc(world, "E").beliefs[Proposition.P1] is Belief.ACCEPT


def test_c_requires_both_supporters_and_an_explicit_request(world):
    c = npc(world, "C")
    assert "A y D" in act(world, "C", Action.ASK_SUPPORT)
    act(world, "A", Action.ARGUE)
    assert "de D" in act(world, "C", Action.ASK_SUPPORT)
    assert c.beliefs[Proposition.P1] is Belief.UNKNOWN
    assert "activa el mecanismo" in act(world, "D", Action.SHOW_DEMONSTRATION)
    use_object(world, MECHANISM)
    assert world.gate_solid and npc(world, "D").beliefs[Proposition.P1] is Belief.UNKNOWN
    act(world, "D", Action.SHOW_DEMONSTRATION)
    assert c.beliefs[Proposition.P1] is Belief.UNKNOWN
    act(world, "C", Action.TALK)
    assert c.beliefs[Proposition.P1] is Belief.UNKNOWN
    act(world, "C", Action.ASK_SUPPORT)
    assert c.beliefs[Proposition.P1] is Belief.ACCEPT


@pytest.mark.parametrize("supporters", ["ABE", "ADC"])
def test_both_persuasion_routes_reach_the_intermediate_zone(world, supporters):
    act(world, "A", Action.ARGUE)
    if supporters == "ABE":
        use_object(world, EVIDENCE)
        act(world, "B", Action.SHOW_EVIDENCE, (188, 402))
        assert world.gate_solid
        act(world, "E", Action.TALK)
    else:
        use_object(world, MECHANISM)
        act(world, "D", Action.SHOW_DEMONSTRATION)
        assert world.gate_solid
        act(world, "C", Action.ASK_SUPPORT)

    assert {person.identifier for person in world.npcs if person.beliefs[Proposition.P1] is Belief.ACCEPT} == set(supporters)
    assert world.accepting(Proposition.P1) == 3 and world.consensus(Proposition.P1) and not world.gate_solid
    walk(world, 430, GATE.center[1])
    walk(world, 550, GATE.center[1])
    assert world.player.box.left >= GATE.right and world.result is Result.PLAYING
    assert world.bridge_solid
    assert world.time_left > 0


def test_withdrawal_in_dialogue_defers_gate_closure_until_player_leaves(world):
    act(world, "A", Action.ARGUE)
    use_object(world, MECHANISM)
    act(world, "D", Action.SHOW_DEMONSTRATION)
    act(world, "C", Action.ASK_SUPPORT)
    walk(world, 430, GATE.center[1])
    act(world, "D", Action.WITHDRAW, GATE.center)
    assert world.accepting(Proposition.P1) == 2 and not world.consensus(Proposition.P1) and not world.gate_solid
    assert world.player.box.overlaps(GATE)
    walk(world, 520, GATE.center[1])
    assert world.gate_solid
    world.update((-1, 0), 1)
    assert world.player.box.left == GATE.right


def test_reset_restores_persuasion_state_and_timer(world):
    use_object(world, EVIDENCE)
    use_object(world, MECHANISM)
    act(world, "B", Action.SHOW_EVIDENCE, (188, 402))
    walk(world, *npc(world, "E").position)
    world.interact()
    world.choose_action(Action.TALK)
    assert world.accepting(Proposition.P1) == 2 and world.time_left < DURATION
    assert world.persuasion.has_evidence and world.persuasion.mechanism_active
    assert world.persuasion.witnessed_at is not None and world.dialogue_npc is not None

    world.reset()
    assert world.accepting(Proposition.P1) == 0 and world.time_left == DURATION and world.gate_solid
    assert not world.persuasion.has_evidence and not world.persuasion.mechanism_active
    assert world.persuasion.witnessed_at is None and world.dialogue_npc is None
    assert world.dialogue_text == world.notice == ""
