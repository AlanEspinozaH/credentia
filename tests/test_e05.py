import pytest

from game.beliefs import Belief, Proposition
from game.persuasion import Action
from game.world import DURATION, EXIT, GATE, MECHANISM, Result, World
from test_e02 import Clock, act, npc, use_object, walk
from test_e03 import explore_and_return, fragment_route
from test_e04 import open_pass


P1 = Proposition.P1
P2 = Proposition.P2


@pytest.fixture
def world():
    return World(clock=Clock())


def stabilize_and_win(world):
    act(world, "A", Action.ANALYZE_SUPPORTS, proposition=P2)
    act(world, "D", Action.SHOW_LOAD_TEST, proposition=P2)
    assert world.consensus(P1) and world.consensus(P2)
    assert not world.mechanism_available and not world.bridge_solid
    walk(world, 430, GATE.center[1])
    walk(world, *EXIT.center)
    assert world.player.box.overlaps(EXIT) and world.result is Result.WON
    assert 0 < world.time_left < DURATION


def test_mechanism_starts_available_with_no_demonstration(world):
    assert world.gate_solid and world.mechanism_available
    assert not world.persuasion.mechanism_active
    use_object(world, MECHANISM)
    assert world.mechanism_available and world.persuasion.mechanism_active
    assert npc(world, "D").beliefs[P1] is Belief.UNKNOWN


def test_open_pass_blocks_activation_and_d_still_requires_demonstration(world):
    fragment_route(world)
    assert not world.gate_solid and not world.mechanism_available
    use_object(world, MECHANISM)
    assert "cerrarse por completo" in world.notice
    assert not world.persuasion.mechanism_active
    assert "activa el mecanismo" in act(world, "D", Action.SHOW_DEMONSTRATION)
    assert npc(world, "D").beliefs[P1] is Belief.UNKNOWN


def test_deferred_closure_keeps_mechanism_blocked_until_player_exits(world):
    open_pass(world)
    walk(world, 430, GATE.center[1])
    act(world, "D", Action.WITHDRAW, GATE.center)
    assert world.player.box.overlaps(GATE) and not world.consensus(P1)
    assert not world.gate_solid and not world.mechanism_available
    assert world.persuasion.mechanism_active
    world.update((0, 0), 1)
    assert not world.mechanism_available

    walk(world, 430, GATE.center[1])
    assert world.gate_solid and world.mechanism_available
    use_object(world, MECHANISM)
    assert world.persuasion.mechanism_active
    assert npc(world, "D").beliefs[P1] is Belief.UNKNOWN


def test_p2_can_reverse_without_changing_mechanism_availability(world):
    fragment_route(world)
    explore_and_return(world)
    act(world, "A", Action.ANALYZE_SUPPORTS, proposition=P2)
    act(world, "D", Action.SHOW_LOAD_TEST, proposition=P2)
    act(world, "C", Action.ASK_SUPPORT, proposition=P2)
    assert world.consensus(P2) and not world.mechanism_available
    act(world, "C", Action.WITHDRAW, proposition=P2)
    assert world.bridge_solid and not world.mechanism_available
    act(world, "C", Action.ASK_SUPPORT, proposition=P2)
    act(world, "A", Action.WITHDRAW)
    assert world.consensus(P2) and not world.bridge_solid
    assert world.gate_solid and world.mechanism_available
    use_object(world, MECHANISM)
    assert world.persuasion.mechanism_active


def test_anticipation_wins_using_demonstration_after_mechanism_blocks(world):
    use_object(world, MECHANISM)
    fragment_route(world)
    use_object(world, MECHANISM)
    assert not world.mechanism_available and world.persuasion.mechanism_active
    assert npc(world, "D").beliefs[P1] is Belief.UNKNOWN
    act(world, "D", Action.SHOW_DEMONSTRATION)
    assert world.accepting(P1) == 4
    explore_and_return(world)
    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    assert world.consensus(P1) and npc(world, "B").beliefs[P1] is Belief.UNKNOWN
    stabilize_and_win(world)


def test_recovery_wins_by_returning_withdrawing_and_reopening_pass(world):
    fragment_route(world)
    use_object(world, MECHANISM)
    assert not world.persuasion.mechanism_active
    explore_and_return(world)
    fragment_memory = world.persuasion.witnessed_at
    assert world.player.box.right < GATE.left and not world.mechanism_available

    act(world, "A", Action.WITHDRAW)
    assert not world.consensus(P1) and world.gate_solid and world.mechanism_available
    assert world.persuasion.witnessed_at == fragment_memory
    assert world.persuasion.has_evidence and world.persuasion.has_plan and world.persuasion.load_test_done
    use_object(world, MECHANISM)
    assert world.persuasion.mechanism_active
    act(world, "D", Action.SHOW_DEMONSTRATION)
    assert world.consensus(P1) and not world.mechanism_available
    act(world, "A", Action.ARGUE)
    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    assert world.consensus(P1) and npc(world, "B").beliefs[P1] is Belief.UNKNOWN
    stabilize_and_win(world)


def test_direct_witness_preserves_consensus_and_both_memories_until_reset(world):
    open_pass(world, show_from_east=True)
    fragment_memory = world.persuasion.witnessed_at
    act(world, "E", Action.WATCH_PASS)
    explore_and_return(world)
    pass_memory = world.persuasion.witnessed_pass_at
    assert fragment_memory is not None and pass_memory is not None
    assert npc(world, "E").beliefs[P1] is Belief.UNKNOWN
    assert "Te vi atravesar" in act(world, "E", Action.TALK)
    act(world, "E", Action.TALK)
    assert world.accepting(P1) == 4
    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    use_object(world, MECHANISM)
    assert not world.mechanism_available and world.persuasion.mechanism_active
    assert world.persuasion.witnessed_at == fragment_memory
    assert world.persuasion.witnessed_pass_at == pass_memory
    assert {person.identifier for person in world.npcs if person.beliefs[P1] is Belief.ACCEPT} == set("ADE")
    stabilize_and_win(world)

    world.reset()
    assert world.gate_solid and world.bridge_solid and world.mechanism_available
    assert world.accepting(P1) == world.accepting(P2) == 0 and world.time_left == DURATION
    assert world.persuasion == type(world.persuasion)()
