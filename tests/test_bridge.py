from math import tau

import pygame
import pytest

from experiments.bridge_preview import GATE_RECT, SIZE, Preview
from game.bridge import (
    ASSEMBLY_DURATION, BRICK_SIZE, CONTRACTION_DURATION, DEFERRED, DISASSEMBLY_DURATION,
    MAX_ORBIT_PERIOD, MIN_ORBIT_PERIOD, OPEN, ORBIT_DIRECTION, ORBIT_PERIOD, ORBIT_SCALE, VOID, BridgeView,
)
from game.world import GATE


def test_orbits_follow_ellipses_and_contract_with_each_support():
    bridge = BridgeView(GATE_RECT)
    center_x, center_y = GATE_RECT.center
    rx = GATE_RECT.width / 2 + 38
    ry = GATE_RECT.height / 2 + 28
    for supports, scale in enumerate(ORBIT_SCALE):
        bridge.update(CONTRACTION_DURATION, supports, solid=True)
        x, y = bridge.stone_positions()[0]
        assert bridge.orbit_scale == pytest.approx(scale)
        assert ((x - center_x) / (rx * scale)) ** 2 + ((y - center_y) / (ry * scale)) ** 2 == pytest.approx(1)
    before = bridge.stone_positions()
    bridge.update(0.4, 2, solid=True)
    assert bridge.stone_positions() != before


def test_orbit_period_adjustment_keeps_phase_and_uses_the_new_speed():
    bridge = BridgeView(GATE_RECT)
    bridge.update(ORBIT_PERIOD / 4, 0, solid=True)
    previous_phase = bridge.phase
    positions = bridge.stone_positions()
    assert previous_phase == pytest.approx((ORBIT_DIRECTION * tau / 4) % tau)
    bridge.adjust_orbit_period(1)
    assert bridge.orbit_period == ORBIT_PERIOD + 1
    assert bridge.stone_positions() == positions
    assert bridge.orbit_speed == pytest.approx(tau / (ORBIT_PERIOD + 1))

    for _ in range(8):
        bridge.update(bridge.orbit_period / 32, 0, solid=True)
    assert bridge.phase == pytest.approx((previous_phase + ORBIT_DIRECTION * tau / 4) % tau)

    bridge.adjust_orbit_period(100)
    assert bridge.orbit_period == MAX_ORBIT_PERIOD
    bridge.adjust_orbit_period(-100)
    assert bridge.orbit_period == MIN_ORBIT_PERIOD


def test_orbit_radius_retargets_from_its_current_value():
    bridge = BridgeView(GATE_RECT)
    bridge.update(CONTRACTION_DURATION / 2, 1, solid=True)
    midway = bridge.orbit_scale
    assert midway == pytest.approx((ORBIT_SCALE[0] + ORBIT_SCALE[1]) / 2)
    bridge.update(0, 2, solid=True)
    assert bridge.orbit_scale == midway
    bridge.update(CONTRACTION_DURATION / 2, 2, solid=True)
    assert bridge.orbit_scale == pytest.approx((midway + ORBIT_SCALE[2]) / 2)
    bridge.update(CONTRACTION_DURATION / 2, 2, solid=True)
    assert bridge.orbit_scale == pytest.approx(ORBIT_SCALE[2])


def test_assembly_uses_dt_and_is_reversible_without_snapping():
    direct = BridgeView(GATE_RECT)
    stepped = BridgeView(GATE_RECT)
    direct.update(0.4 * ASSEMBLY_DURATION, 3, solid=False)
    for _ in range(4):
        stepped.update(0.1 * ASSEMBLY_DURATION, 3, solid=False)
    for point, other in zip(stepped.stone_positions(), direct.stone_positions()):
        assert point == pytest.approx(other)
    previous = direct.stone_positions()
    direct.update(0, 2, solid=True)
    assert direct.stone_positions() == previous
    direct.update(0.2 * DISASSEMBLY_DURATION, 2, solid=True)
    assert direct.assembly == pytest.approx(0.2)
    direct.update(0.1 * ASSEMBLY_DURATION, 3, solid=False)
    assert direct.assembly == pytest.approx(0.3)
    direct.update(0.31 * DISASSEMBLY_DURATION, 2, solid=True)
    assert direct.assembly == pytest.approx(0)


def test_extra_support_keeps_the_final_rows_stationary():
    bridge = BridgeView(GATE_RECT)
    bridge.update(ASSEMBLY_DURATION, 3, solid=False)
    slots = tuple((GATE_RECT.centerx, GATE_RECT.top + (index + 0.5) * 11) for index in range(8))
    assert bridge.stone_positions() == slots
    for supports in (4, 5, 3):
        bridge.update(0.9, supports, solid=False)
        assert bridge.stone_positions() == slots


def test_render_uses_physical_state_at_both_edges_of_a_transition():
    bridge = BridgeView(GATE_RECT)
    screen = pygame.Surface(SIZE)

    def pixels_at_crossing():
        return [screen.get_at((x, GATE_RECT.centery))[:3] for x in range(GATE_RECT.left, GATE_RECT.right)]

    assert GATE_RECT.size == (36, 88)
    bridge.draw(screen)
    assert pixels_at_crossing()[2:-2] == [VOID] * 32

    bridge.update(0, 3, solid=False)
    bridge.draw(screen)
    assert bridge.assembly == 0
    assert VOID not in pixels_at_crossing()
    assert screen.get_at(GATE_RECT.topleft)[:3] == OPEN

    bridge.update(ASSEMBLY_DURATION / 2, 2, solid=False)
    bridge.draw(screen)
    assert bridge.deferred and VOID not in pixels_at_crossing()
    assert screen.get_at(GATE_RECT.topleft)[:3] == DEFERRED

    bridge.update(0, 2, solid=True)
    bridge.draw(screen)
    assert bridge.assembly == 0.5
    assert pixels_at_crossing()[2:-2] == [VOID] * 32
    assert all(screen.get_at((GATE_RECT.centerx, y))[:3] == VOID for y in range(GATE_RECT.top, GATE_RECT.bottom))


def test_preview_delays_closure_with_real_world_state_and_resets_cleanly():
    pygame.font.init()
    try:
        preview = Preview()
        screen = pygame.Surface(SIZE)
        preview.set_supports(3)
        preview.update(ASSEMBLY_DURATION)
        preview.toggle_occupancy()
        preview.set_supports(2)
        preview.update(DISASSEMBLY_DURATION)
        assert not preview.world.gate_solid and preview.bridge.deferred
        assert preview.bridge.assembly == 1
        preview.draw(screen)
        assert screen.get_at(GATE_RECT.topleft)[:3] == DEFERRED

        preview.toggle_occupancy()
        preview.update(0)
        assert preview.world.gate_solid and not preview.bridge.deferred
        preview.update(DISASSEMBLY_DURATION)
        assert preview.bridge.assembly == 0

        preview.paused = True
        preview.bridge.adjust_orbit_period(5)
        preview.reset()
        assert preview.world.gate_solid and preview.bridge.supports == 0
        assert not preview.world.player.box.overlaps(GATE)
        assert not preview.paused and preview.bridge.phase == 0 and preview.bridge.orbit_scale == 1
        assert preview.bridge.orbit_period == ORBIT_PERIOD
        assert all(brick.get_size() == BRICK_SIZE and brick.get_at((0, 0)).a == 0 for brick in preview.bridge.bricks)
        assert len({pygame.image.tobytes(brick, "RGBA") for brick in preview.bridge.bricks}) == 3
        preview.draw(screen)
        assert screen.get_at(GATE_RECT.center)[:3] == VOID
    finally:
        pygame.font.quit()
