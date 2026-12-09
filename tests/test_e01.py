from math import hypot

import pytest

from game.beliefs import Belief, Proposition, count_accepting
from game.persuasion import Action
from game.player import Box, Player
from game.world import BOUNDS, DURATION, GATE, INTERACTION_RADIUS, SPAWN, Result, World


@pytest.fixture
def world():
    return World(clock=lambda: 0.0)


@pytest.fixture
def timed_world():
    class Clock:
        now = 10.0

        def __call__(self):
            return self.now

    clock = Clock()
    return World(clock=clock), clock


def open_gate_for_physics(world):
    for npc in world.npcs[:4]:
        npc.beliefs[Proposition.P1] = Belief.ACCEPT if npc.identifier != "C" else Belief.UNKNOWN
    world.player.x = GATE.left - world.player.half_size
    world.player.y = GATE.center[1]
    world.update((0, 0), 0)


def withdraw_at_gate(world):
    world.interact()
    assert world.dialogue_npc.identifier == "D"
    world.choose_action(Action.WITHDRAW)
    world.resolve_withdrawal(confirm=True)
    world.close_dialogue()


@pytest.mark.parametrize("accepting", range(6))
def test_consensus_requires_three_distinct_acceptances(world, accepting):
    for index, npc in enumerate(world.npcs):
        npc.beliefs[Proposition.P1] = Belief.ACCEPT if index < accepting else Belief.UNKNOWN
    assert world.accepting(Proposition.P1) == accepting
    assert world.consensus(Proposition.P1) is (accepting >= 3)


def test_repeated_npc_does_not_count_twice(world):
    a, b, *_ = world.npcs
    a.beliefs[Proposition.P1] = b.beliefs[Proposition.P1] = Belief.ACCEPT
    assert count_accepting([a, b, a], Proposition.P1) == 2


def test_interaction_opens_dialogue_only_within_the_npc_radius(world):
    a = world.npcs[0]
    world.interact()
    assert world.dialogue_npc is None

    world.player.x, world.player.y = a.position
    world.player.x += INTERACTION_RADIUS + 1
    world.interact()
    assert world.dialogue_npc is None

    world.player.x -= 1
    world.interact()
    assert world.dialogue_npc is a
    assert a.beliefs[Proposition.P1] is Belief.UNKNOWN


def test_nearest_npc_wins_and_equal_distance_uses_identifier(world):
    a, b, *_ = world.npcs
    a.position = (100, 287)
    b.position = (120, 287)
    world.npcs = tuple(reversed(world.npcs))
    world.player.x = 113
    world.interact()
    assert world.dialogue_npc is b
    world.close_dialogue()

    world.player.x = 110
    world.interact()
    assert world.dialogue_npc is a


def test_diagonal_movement_is_normalized():
    player = Player(250, 250)
    player.move((1, 1), 0.2, BOUNDS, ())
    assert player.x - 250 == pytest.approx(player.y - 250)
    assert hypot(player.x - 250, player.y - 250) == pytest.approx(player.speed * 0.2)


def test_free_movement_depends_on_elapsed_time_instead_of_frame_count():
    player = Player(150, 230)
    one_frame = Player(150, 230)
    for _ in range(20):
        player.move((1, 1), 0.01, BOUNDS, ())
    one_frame.move((1, 1), 0.2, BOUNDS, ())
    assert (player.x, player.y) == pytest.approx((one_frame.x, one_frame.y))


def test_bounds_limit_both_axes():
    player = Player(250, 250)
    player.move((-1, -1), 10, BOUNDS, ())
    assert (player.box.left, player.box.top) == (BOUNDS.left, BOUNDS.top)
    player.move((1, 1), 10, BOUNDS, ())
    assert (player.box.right, player.box.bottom) == (BOUNDS.right, BOUNDS.bottom)


def test_obstacles_block_large_steps_from_either_side_on_both_axes():
    obstacle = Box(340, 200, 360, 230)
    left = Player(250, 215)
    right = Player(450, 215)
    above = Player(350, 160)
    below = Player(350, 310)
    moves = ((left, (1, 0)), (right, (-1, 0)), (above, (0, 1)), (below, (0, -1)))
    for player, direction in moves:
        player.move(direction, 1, BOUNDS, (obstacle,))
    assert left.box.right == obstacle.left
    assert right.box.left == obstacle.right
    assert above.box.bottom == obstacle.top
    assert below.box.top == obstacle.bottom


def test_gate_blocks_without_consensus_and_opens_for_three_acceptances(world):
    world.update((1, 0), 4.0)
    assert world.gate_solid
    assert world.player.box.right == GATE.left
    assert world.result is Result.PLAYING

    open_gate_for_physics(world)
    assert world.consensus(Proposition.P1)
    assert not world.gate_solid
    withdraw_at_gate(world)
    assert not world.consensus(Proposition.P1)
    assert world.gate_solid


def test_losing_consensus_inside_gate_defers_closure_until_player_leaves(world):
    open_gate_for_physics(world)
    world.update((1, 0), (GATE.center[0] - world.player.x) / world.player.speed)
    assert world.player.box.overlaps(GATE)
    withdraw_at_gate(world)
    assert not world.consensus(Proposition.P1)
    assert not world.gate_solid
    world.update((0, 0), 0.1)
    assert not world.gate_solid

    world.update((1, 0), 0.15)
    assert world.player.box.left >= GATE.right
    assert world.gate_solid
    world.update((-1, 0), 0.2)
    assert world.player.box.left == GATE.right


def test_victory_requires_crossing_and_reaching_exit(timed_world):
    world, clock = timed_world
    open_gate_for_physics(world)
    for person in world.npcs[:3]:
        person.beliefs[Proposition.P2] = Belief.ACCEPT
    world.update((1, 0), 0.5)
    assert world.player.box.left >= GATE.right
    assert world.result is Result.PLAYING

    clock.now += 5
    world.update((1, 0), 1.5)
    assert world.result is Result.WON
    last_box = world.player.box
    clock.now += DURATION
    world.update((-1, 0), 1)
    assert world.player.box == last_box
    assert world.result is Result.WON
    assert world.time_left == DURATION - 5


def test_timer_expires_without_movement_and_freezes_interactions(timed_world):
    world, clock = timed_world
    a = world.npcs[0]
    world.player.x, world.player.y = a.position
    world.interact()
    clock.now += DURATION - 0.25
    world.update((0, 0), 0)
    assert world.result is Result.PLAYING
    assert world.time_left == 0.25

    clock.now += 0.25
    world.update((1, 0), 1)
    world.choose_action(Action.ARGUE)
    assert world.result is Result.LOST
    assert world.time_left == 0
    assert (world.player.x, world.player.y) == a.position
    assert a.beliefs[Proposition.P1] is Belief.UNKNOWN
    assert world.dialogue_npc is None


def test_timeout_takes_priority_when_the_frame_would_reach_exit(timed_world):
    world, clock = timed_world
    open_gate_for_physics(world)
    for person in world.npcs[:3]:
        person.beliefs[Proposition.P2] = Belief.ACCEPT
    world.update((1, 0), 1.5)
    assert world.player.box.left >= GATE.right
    assert world.result is Result.PLAYING

    clock.now += DURATION
    world.update((1, 0), 0.5)
    assert world.result is Result.LOST


def test_reset_restores_the_initial_state_and_restarts_the_clock(timed_world):
    world, clock = timed_world
    open_gate_for_physics(world)
    world.update((1, 0), 0.5)
    clock.now += DURATION
    world.update((0, 0), 0)
    assert world.result is Result.LOST

    world.reset()
    assert (world.player.x, world.player.y) == SPAWN
    assert [npc.identifier for npc in world.npcs] == list("ABCDE")
    assert [npc.beliefs[Proposition.P1] for npc in world.npcs] == [
        Belief.UNKNOWN, Belief.REJECT, Belief.UNKNOWN, Belief.UNKNOWN, Belief.UNKNOWN
    ]
    assert world.accepting(Proposition.P1) == 0
    assert world.gate_solid
    assert world.bridge_solid
    assert world.result is Result.PLAYING
    assert world.time_left == DURATION
    clock.now += 1
    assert world.time_left == DURATION - 1
