from math import tau

import pygame
import pytest

from game.beliefs import Belief, Proposition
from game.bridge import ASSEMBLY_DURATION, DEFERRED, DISASSEMBLY_DURATION, OPEN, ORBIT_PERIOD, VOID, BridgeView
from game.persuasion import Action
from game.prototype import FADE_SECONDS, WINDOW_SIZE, View
from game.ruins import CLOSED_COLOR, OPEN_COLOR, screen_rect
from game.world import GATE, MECHANISM, FeedbackKind, World
from test_e02 import Clock, act, use_object
from test_e03 import fragment_route


P1, P2 = Proposition


@pytest.fixture
def scene(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.mixer.pre_init(44100, -16, 1, 512)
    pygame.init()
    try:
        yield World(clock=Clock()), View(pygame.display.set_mode(WINDOW_SIZE))
    finally:
        pygame.quit()


def frame(world, view, dt=0.0, direction=(0, 0)):
    world.update(direction, dt)
    view.feedback.update(world.take_feedback(), dt)
    view.animate_transformations(world, dt)
    view.draw(world)
    pygame.display.flip()


def crossing_pixels(view):
    gate = view.bridge.gate
    return [view.screen.get_at((x, gate.centery))[:3] for x in range(gate.left, gate.right)]


def test_main_view_uses_p1_supports_and_delta_time_independently_of_p2(scene):
    world, view = scene
    assert isinstance(view.bridge, BridgeView)
    assert view.bridge.gate == screen_rect(GATE)
    for npc in world.npcs[:3]:
        npc.beliefs[P2] = Belief.ACCEPT
    frame(world, view, 0.25)
    assert not world.bridge_solid and world.gate_solid
    assert view.bridge.solid and view.bridge.supports == 0
    assert view.bridge.phase == pytest.approx(tau * 0.25 / ORBIT_PERIOD)

    for count, npc in enumerate(world.npcs[:2], start=1):
        npc.beliefs[P1] = Belief.ACCEPT
        frame(world, view)
        assert view.bridge.supports == world.accepting(P1) == count
        assert view.bridge.solid and view.bridge.assembly == 0


def test_third_support_immediately_opens_drawn_deck_and_preserves_feedback(scene):
    world, view = scene
    frame(world, view)
    initial_edge = view.screen.get_at((0, 0))
    assert crossing_pixels(view)[2:-2] == [VOID] * 32
    fragment_route(world)
    frame(world, view)

    assert view.bridge.supports == 3 and not view.bridge.solid and world.bridge_solid
    assert view.bridge.assembly == 0
    assert VOID not in crossing_pixels(view)
    assert view.screen.get_at(view.bridge.gate.topleft)[:3] == OPEN
    assert view.feedback.consensus_notice().event.kind is FeedbackKind.CONSENSUS
    assert view.screen.get_at((0, 0)) != initial_edge
    assert pygame.mixer.Channel(0).get_busy()


def test_deferred_closure_preserves_deck_until_player_leaves(scene):
    world, view = scene
    fragment_route(world)
    frame(world, view, ASSEMBLY_DURATION)
    world.player.x, world.player.y = GATE.center
    world.npcs[0].beliefs[P1] = Belief.UNKNOWN
    frame(world, view, DISASSEMBLY_DURATION)

    assert not world.gate_solid and not world.mechanism_available
    assert view.bridge.deferred and view.bridge.assembly == 1
    assert VOID not in crossing_pixels(view)
    assert view.screen.get_at(view.bridge.gate.topleft)[:3] == DEFERRED

    frame(world, view, 0.2, (1, 0))
    assert world.gate_solid and not view.bridge.deferred
    assert 0 < view.bridge.assembly < 1
    assert crossing_pixels(view)[2:-2] == [VOID] * 32
    frame(world, view, DISASSEMBLY_DURATION)
    assert view.bridge.assembly == 0


@pytest.mark.parametrize("supports", (4, 5))
def test_extra_supports_keep_deck_stationary(scene, supports):
    world, view = scene
    fragment_route(world)
    frame(world, view, ASSEMBLY_DURATION)
    positions = view.bridge.stone_positions()
    undecided = [npc for npc in world.npcs if npc.beliefs[P1] is not Belief.ACCEPT]
    for npc in undecided[:supports - 3]:
        npc.beliefs[P1] = Belief.ACCEPT
    frame(world, view, ASSEMBLY_DURATION)
    assert view.bridge.supports == supports and view.bridge.assembly == 1
    assert view.bridge.stone_positions() == positions
    assert VOID not in crossing_pixels(view)


def test_reset_restores_orbit_and_machine_progress(scene):
    world, view = scene
    fragment_route(world)
    frame(world, view, ASSEMBLY_DURATION)
    assert view.bridge.assembly == 1 and view.bridge.phase > 0 and view.bridge_raise == 0
    world.reset()
    view.reset_animation()
    frame(world, view)
    assert view.bridge.supports == 0 and view.bridge.solid and not view.bridge.deferred
    assert view.bridge.phase == view.bridge.assembly == 0
    assert view.bridge.orbit_scale == view.bridge_raise == 1
    assert view.bridge.orbit_period == ORBIT_PERIOD and not view.feedback.active


def test_machine_marker_tracks_physical_state_during_lever_animation(scene):
    world, view = scene
    x, y = MECHANISM.position
    joint = (GATE.left + 5, GATE.bottom + 24)
    use_object(world, MECHANISM)
    frame(world, view)
    assert world.persuasion.mechanism_active
    assert view.screen.get_at(joint)[:3] == OPEN_COLOR

    fragment_route(world)
    frame(world, view)
    assert not world.mechanism_available and view.bridge_raise == 1
    assert view.screen.get_at(joint)[:3] == CLOSED_COLOR
    frame(world, view, FADE_SECONDS)
    assert view.bridge_raise == 0
    view.feedback.update((), 1.5)
    view.draw(world)
    assert view.screen.get_at((x + 7, y - 7))[:3] == CLOSED_COLOR

    act(world, "A", Action.WITHDRAW)
    frame(world, view)
    assert world.mechanism_available and world.persuasion.mechanism_active
    assert view.screen.get_at(joint)[:3] == OPEN_COLOR
    assert view.bridge_raise == 0


def test_orbiting_stones_pass_behind_the_wall(scene):
    world, view = scene
    point = (view.bridge.gate.centerx, view.bridge.gate.top - 29)
    terrain = view.scenery.terrain
    isolated = terrain.copy()
    view.bridge.draw(isolated)
    assert isolated.get_at(point) != terrain.get_at(point)
    frame(world, view)
    assert view.screen.get_at(point) == terrain.get_at(point)
