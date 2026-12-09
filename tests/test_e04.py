import pytest

from game.beliefs import Belief, Proposition
from game.persuasion import Action
from game.world import DURATION, EVIDENCE, EXIT, GATE, MECHANISM, Result, World
from test_e02 import Clock, act, npc, use_object, walk
from test_e03 import explore_and_return


P1 = Proposition.P1
P2 = Proposition.P2
PASS_Y = GATE.center[1]


@pytest.fixture
def world():
    return World(clock=Clock())


def open_pass(world, *, show_from_east=False):
    act(world, "A", Action.ARGUE)
    use_object(world, EVIDENCE)
    position = (188, 402) if show_from_east else (110, 402)
    act(world, "B", Action.SHOW_EVIDENCE, position)
    use_object(world, MECHANISM)
    act(world, "D", Action.SHOW_DEMONSTRATION)
    assert world.accepting(P1) == 3


def test_without_invitation_e_does_not_remember_an_open_pass_crossing(world):
    open_pass(world)
    walk(world, 430, PASS_Y)
    walk(world, 550, PASS_Y)
    assert world.persuasion.witnessed_pass_at is None


def test_invitation_and_approaching_a_blocked_pass_are_not_a_memory(world):
    act(world, "E", Action.WATCH_PASS)
    walk(world, 430, PASS_Y)
    world.update((1, 0), 1)
    assert world.player.box.right == GATE.left
    assert world.persuasion.watching_pass and world.persuasion.witnessed_pass_at is None


def test_approaching_entering_waiting_and_retreating_do_not_count(world):
    open_pass(world)
    act(world, "E", Action.WATCH_PASS)
    walk(world, 430, PASS_Y)
    assert world.persuasion.witnessed_pass_at is None
    walk(world, *GATE.center)
    world.update((0, 0), 2)
    assert world.player.box.overlaps(GATE) and world.persuasion.witnessed_pass_at is None
    walk(world, 430, PASS_Y)
    assert world.persuasion.watching_pass and world.persuasion.witnessed_pass_at is None
    act(world, "E", Action.TALK)
    assert npc(world, "E").beliefs[P1] is Belief.UNKNOWN


@pytest.mark.parametrize("restore_before_leaving", [False, True])
def test_interrupted_consensus_invalidates_crossing_even_with_delayed_closure(world, restore_before_leaving):
    open_pass(world)
    act(world, "E", Action.WATCH_PASS)
    walk(world, 430, PASS_Y)
    act(world, "D", Action.WITHDRAW, GATE.center)
    assert not world.consensus(P1) and not world.gate_solid
    if restore_before_leaving:
        act(world, "D", Action.SHOW_DEMONSTRATION, GATE.center)
        assert world.consensus(P1)
    walk(world, 550, PASS_Y)
    assert world.persuasion.witnessed_pass_at is None and world.persuasion.watching_pass
    assert world.gate_solid is not restore_before_leaving

    if not restore_before_leaving:
        act(world, "D", Action.SHOW_DEMONSTRATION, (509, PASS_Y))
    walk(world, 430, PASS_Y)
    assert world.persuasion.witnessed_pass_at is not None


def test_e_remembers_one_complete_crossing_and_accepts_only_after_talking(world):
    open_pass(world)
    act(world, "E", Action.WATCH_PASS)
    walk(world, 430, PASS_Y)
    # El cuerpo atraviesa el paso entero en una actualización.
    world.update((1, 0), 0.6)
    memory = world.persuasion.witnessed_pass_at
    assert memory is not None and not world.persuasion.watching_pass
    e = npc(world, "E")
    assert e.beliefs[P1] is Belief.UNKNOWN and world.persuasion.witnessed_at is None
    assert world.accepting(P1) == 3

    walk(world, 430, PASS_Y)
    world.clock.now += 10
    act(world, "E", Action.TALK, proposition=P2)
    assert e.beliefs[P2] is Belief.UNKNOWN
    assert "Te vi atravesar" in act(world, "E", Action.TALK)
    assert world.accepting(P1) == 4 and world.accepting(P2) == 0
    assert world.persuasion.witnessed_pass_at == memory


def test_a_second_reason_does_not_duplicate_e_support_or_pass_memory(world):
    open_pass(world, show_from_east=True)
    act(world, "E", Action.TALK)
    fragment_memory = world.persuasion.witnessed_at
    assert fragment_memory is not None and world.accepting(P1) == 4
    act(world, "E", Action.WATCH_PASS)
    walk(world, 430, PASS_Y)
    walk(world, 550, PASS_Y)
    pass_memory = world.persuasion.witnessed_pass_at
    assert pass_memory is not None and pass_memory > fragment_memory
    walk(world, 430, PASS_Y)
    act(world, "E", Action.WATCH_PASS)
    assert not world.persuasion.watching_pass
    act(world, "E", Action.TALK)
    walk(world, 430, PASS_Y)
    walk(world, 550, PASS_Y)
    assert world.accepting(P1) == 4
    assert world.persuasion.witnessed_at == fragment_memory
    assert world.persuasion.witnessed_pass_at == pass_memory


@pytest.mark.parametrize("talk_before_plan", [True, False], ids=["reinforce", "recover"])
def test_witnessed_crossing_reinforces_or_restores_p1_and_allows_victory(world, talk_before_plan):
    open_pass(world)
    act(world, "E", Action.WATCH_PASS)
    explore_and_return(world)
    assert world.persuasion.witnessed_pass_at is not None
    assert npc(world, "E").beliefs[P1] is Belief.UNKNOWN
    if talk_before_plan:
        act(world, "E", Action.TALK)

    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    assert npc(world, "B").beliefs[P1] is Belief.UNKNOWN
    assert world.consensus(P1) is talk_before_plan
    assert world.gate_solid is not talk_before_plan
    assert world.accepting(P2) == 1 and world.bridge_solid
    if not talk_before_plan:
        act(world, "E", Action.TALK)

    assert {person.identifier for person in world.npcs if person.beliefs[P1] is Belief.ACCEPT} == set("ADE")
    assert not world.gate_solid and world.bridge_solid
    act(world, "A", Action.ANALYZE_SUPPORTS, proposition=P2)
    act(world, "D", Action.SHOW_LOAD_TEST, proposition=P2)
    walk(world, 430, PASS_Y)
    walk(world, *EXIT.center)
    assert world.result is Result.WON and world.player.box.overlaps(EXIT)
    assert 0 < world.time_left < DURATION


def test_reset_clears_invitation_and_crossing_memory(world):
    open_pass(world)
    act(world, "E", Action.WATCH_PASS)
    walk(world, 430, PASS_Y)
    walk(world, *GATE.center)
    world.reset()
    assert not world.persuasion.watching_pass and world.persuasion.witnessed_pass_at is None
    open_pass(world)
    act(world, "E", Action.WATCH_PASS)
    walk(world, 430, PASS_Y)
    walk(world, 550, PASS_Y)
    assert world.persuasion.witnessed_pass_at is not None

    world.reset()
    assert not world.persuasion.watching_pass and world.persuasion.witnessed_pass_at is None
    act(world, "E", Action.TALK)
    assert npc(world, "E").beliefs[P1] is Belief.UNKNOWN and world.accepting(P2) == 0
