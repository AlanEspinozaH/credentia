import pytest

from game.beliefs import Belief, Proposition, count_accepting
from game.persuasion import Action, PassBasis
from game.world import BRIDGE, DURATION, EVIDENCE, EXIT, GATE, INSPECTION, LOAD_TEST, MECHANISM, PLAN, Result, World
from test_e02 import Clock, act, npc, use_object, walk


P1 = Proposition.P1
P2 = Proposition.P2


@pytest.fixture
def world():
    return World(clock=Clock())


def set_support(world, proposition, identifiers):
    for person in world.npcs:
        person.beliefs[proposition] = Belief.ACCEPT if person.identifier in identifiers else Belief.UNKNOWN
    world.update((0, 0), 0)


def fragment_route(world):
    act(world, "A", Action.ARGUE)
    use_object(world, EVIDENCE)
    act(world, "B", Action.SHOW_EVIDENCE, (188, 402))
    act(world, "E", Action.TALK)
    assert world.consensus(P1)


def explore_and_return(world):
    walk(world, 430, GATE.center[1])
    walk(world, 550, GATE.center[1])
    use_object(world, PLAN)
    use_object(world, INSPECTION)
    use_object(world, LOAD_TEST)
    walk(world, 550, GATE.center[1])
    walk(world, 430, GATE.center[1])


@pytest.mark.parametrize("proposition", tuple(Proposition))
def test_both_consensuses_require_unique_npcs(world, proposition):
    a, b, c, *_ = world.npcs
    set_support(world, proposition, "AB")
    assert count_accepting((a, b, a), proposition) == 2
    assert not world.consensus(proposition)
    c.beliefs[proposition] = Belief.ACCEPT
    assert world.consensus(proposition)


def test_transformations_track_only_their_propositions(world):
    set_support(world, P2, "ABC")
    assert not world.consensus(P1) and world.gate_solid
    assert world.consensus(P2) and not world.bridge_solid
    set_support(world, P1, "ADE")
    assert not world.gate_solid and not world.bridge_solid
    set_support(world, P2, "AB")
    assert not world.gate_solid and world.bridge_solid
    assert all(person.beliefs[P1] is Belief.ACCEPT for person in (world.npcs[0], *world.npcs[3:]))


def test_bridge_blocks_then_defers_retraction_while_occupied(world):
    set_support(world, P1, "ABC")
    world.update((1, 0), 5)
    assert world.player.box.right == BRIDGE.left
    set_support(world, P2, "ABC")
    walk(world, *BRIDGE.center)
    set_support(world, P2, "AB")
    assert not world.consensus(P2) and not world.bridge_solid
    assert world.player.box.overlaps(BRIDGE)
    walk(world, BRIDGE.right + 12, BRIDGE.center[1])
    assert world.bridge_solid
    world.update((-1, 0), 1)
    assert world.player.box.left == BRIDGE.right


@pytest.mark.parametrize("missing", tuple(Proposition))
def test_arrival_needs_both_current_consensuses(world, missing):
    for proposition in Proposition:
        set_support(world, proposition, "ABC")
    walk(world, 800, EXIT.center[1])
    set_support(world, missing, "AB")
    walk(world, *EXIT.center)
    assert world.result is Result.PLAYING
    set_support(world, missing, "ABC")
    assert world.result is Result.WON


def test_intermediate_investigation_advances_one_global_timer(world):
    assert world.time_left == DURATION == 270
    act(world, "A", Action.ANALYZE_SUPPORTS, proposition=P2)
    act(world, "D", Action.SHOW_LOAD_TEST, proposition=P2)
    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    assert world.accepting(P2) == 0
    set_support(world, P1, "ABC")
    before_crossing = world.time_left
    walk(world, 430, GATE.center[1])
    walk(world, 550, GATE.center[1])
    assert world.time_left < before_crossing
    use_object(world, PLAN)
    use_object(world, LOAD_TEST)
    assert not world.persuasion.load_test_done
    use_object(world, INSPECTION)
    use_object(world, LOAD_TEST)
    assert world.persuasion.inspected_bridge and world.persuasion.load_test_done

    world.reset()
    assert not world.persuasion.has_plan and not world.persuasion.inspected_bridge and not world.persuasion.load_test_done
    assert world.accepting(P1) == world.accepting(P2) == 0
    assert world.gate_solid and world.bridge_solid and world.time_left == DURATION


def test_plan_revises_fragment_only_and_e_keeps_the_original_memory(world):
    fragment_route(world)
    explore_and_return(world)
    before = {person.identifier: dict(person.beliefs) for person in world.npcs if person.identifier != "B"}
    memory = world.persuasion.witnessed_at
    assert world.persuasion.b_pass_basis is PassBasis.FRAGMENT

    reply = act(world, "B", Action.SHOW_PLAN, proposition=P2)
    assert "ya no me basta" in reply
    b = npc(world, "B")
    assert b.beliefs == {P1: Belief.UNKNOWN, P2: Belief.ACCEPT}
    assert world.persuasion.b_pass_basis is None
    assert world.gate_solid and not world.consensus(P1)
    assert world.persuasion.witnessed_at == memory
    assert before == {person.identifier: person.beliefs for person in world.npcs if person.identifier != "B"}

    act(world, "B", Action.SHOW_EVIDENCE, (188, 402))
    assert b.beliefs[P1] is Belief.UNKNOWN and world.persuasion.witnessed_at == memory
    act(world, "E", Action.WITHDRAW)
    act(world, "E", Action.TALK)
    assert npc(world, "E").beliefs[P1] is Belief.ACCEPT


def test_independent_inspection_can_restore_p1_and_survives_further_plan_review(world):
    fragment_route(world)
    reply = act(world, "B", Action.REPORT_PASS_INSPECTION)
    assert "inspecciona" in reply
    assert world.persuasion.b_pass_basis is PassBasis.FRAGMENT
    explore_and_return(world)
    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    assert world.gate_solid

    act(world, "B", Action.REPORT_PASS_INSPECTION)
    assert world.consensus(P1) and world.persuasion.b_pass_basis is PassBasis.INSPECTION
    act(world, "B", Action.WITHDRAW, proposition=P2)
    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    assert npc(world, "B").beliefs == {P1: Belief.ACCEPT, P2: Belief.ACCEPT}
    assert world.persuasion.b_pass_basis is PassBasis.INSPECTION


def test_plan_leaves_b_p1_rejection_unchanged_without_prior_fragment_support(world):
    set_support(world, P1, "ACD")
    b = npc(world, "B")
    b.beliefs[P1] = Belief.REJECT
    explore_and_return(world)
    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    assert b.beliefs == {P1: Belief.REJECT, P2: Belief.ACCEPT}
    assert world.consensus(P1)


def test_c_requires_a_and_d_to_accept_the_selected_proposition(world):
    use_object(world, MECHANISM)
    fragment_route(world)
    act(world, "D", Action.SHOW_DEMONSTRATION)
    assert npc(world, "D").beliefs[P1] is Belief.ACCEPT
    explore_and_return(world)
    act(world, "A", Action.ANALYZE_SUPPORTS, proposition=P2)
    assert "de D" in act(world, "C", Action.ASK_SUPPORT, proposition=P2)
    assert npc(world, "C").beliefs[P2] is Belief.UNKNOWN
    act(world, "D", Action.SHOW_LOAD_TEST, proposition=P2)
    act(world, "C", Action.TALK, proposition=P2)
    assert npc(world, "C").beliefs[P2] is Belief.UNKNOWN
    act(world, "C", Action.ASK_SUPPORT, proposition=P2)
    assert npc(world, "C").beliefs == {P1: Belief.UNKNOWN, P2: Belief.ACCEPT}


def test_e_observes_the_load_demonstration_independently(world):
    fragment_route(world)
    explore_and_return(world)
    memory = world.persuasion.witnessed_at
    act(world, "D", Action.SHOW_LOAD_TEST, proposition=P2)
    assert world.persuasion.witnessed_load_at is None
    act(world, "E", Action.TALK, proposition=P2)
    assert npc(world, "E").beliefs[P2] is Belief.UNKNOWN

    act(world, "D", Action.SHOW_LOAD_TEST, (392, 320), proposition=P2)
    assert world.persuasion.witnessed_load_at > memory
    assert world.persuasion.witnessed_at == memory
    assert npc(world, "E").beliefs[P2] is Belief.UNKNOWN
    act(world, "E", Action.TALK, proposition=P2)
    assert npc(world, "E").beliefs == {P1: Belief.ACCEPT, P2: Belief.ACCEPT}


@pytest.mark.parametrize("secure_before_review", [False, True], ids=["recover-p1", "preserve-p1"])
def test_complete_strategies_reach_exit_before_deadline(world, secure_before_review):
    fragment_route(world)
    explore_and_return(world)
    if secure_before_review:
        act(world, "B", Action.REPORT_PASS_INSPECTION)
    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    assert world.consensus(P1) is secure_before_review

    if secure_before_review:
        assert not world.mechanism_available and not world.persuasion.mechanism_active
        act(world, "D", Action.SHOW_LOAD_TEST, (392, 320), proposition=P2)
        act(world, "E", Action.TALK, proposition=P2)
        p2_supporters = "BDE"
    else:
        # Tras cerrarse el paso, el mecanismo y D quedan del lado accesible.
        assert world.player.box.right < GATE.left and world.gate_solid
        use_object(world, MECHANISM)
        act(world, "D", Action.SHOW_DEMONSTRATION)
        assert world.consensus(P1) and not world.gate_solid
        act(world, "A", Action.ANALYZE_SUPPORTS, proposition=P2)
        act(world, "D", Action.SHOW_LOAD_TEST, proposition=P2)
        p2_supporters = "ABD"

    assert {person.identifier for person in world.npcs if person.beliefs[P2] is Belief.ACCEPT} == set(p2_supporters)
    assert not world.gate_solid and not world.bridge_solid
    walk(world, 430, GATE.center[1])
    walk(world, *EXIT.center)
    assert world.player.box.overlaps(EXIT) and world.result is Result.WON
    assert 0 < world.time_left < DURATION
    if secure_before_review:
        assert not world.persuasion.mechanism_active


def test_d_can_restore_p1_from_far_side_after_closure_in_the_passage(world):
    act(world, "A", Action.ARGUE)
    use_object(world, MECHANISM)
    act(world, "D", Action.SHOW_DEMONSTRATION)
    act(world, "C", Action.ASK_SUPPORT)
    walk(world, 430, GATE.center[1])
    act(world, "D", Action.WITHDRAW, GATE.center)
    assert not world.consensus(P1) and not world.gate_solid
    walk(world, 520, GATE.center[1])
    assert world.gate_solid
    far_mouth = (GATE.right + world.player.half_size, GATE.center[1])
    act(world, "D", Action.SHOW_DEMONSTRATION, far_mouth)
    assert world.consensus(P1) and not world.gate_solid
    walk(world, 430, GATE.center[1])


def test_reset_clears_both_memories_justification_evidence_and_transformations(world):
    use_object(world, MECHANISM)
    fragment_route(world)
    explore_and_return(world)
    act(world, "B", Action.REPORT_PASS_INSPECTION)
    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    act(world, "D", Action.SHOW_LOAD_TEST, (392, 320), proposition=P2)
    act(world, "E", Action.TALK, proposition=P2)
    assert not world.gate_solid and not world.bridge_solid
    assert world.persuasion.b_pass_basis is PassBasis.INSPECTION and world.persuasion.b_reviewed_plan
    assert world.persuasion.witnessed_at is not None and world.persuasion.witnessed_load_at is not None
    assert world.persuasion.mechanism_active
    world.interact()
    world.select_proposition(P2)
    world.reset()

    assert world.gate_solid and world.bridge_solid and world.time_left == DURATION
    assert world.accepting(P1) == world.accepting(P2) == 0
    assert world.persuasion == type(world.persuasion)()
    assert world.dialogue_npc is None and world.dialogue_proposition is P1
