import pygame
import pytest

from experiments.seal_preview import GATE_RECT, SIZE, Preview
from game.beliefs import Belief, Proposition
from game.prototype import WINDOW_SIZE, View
from game.seal import CLOSE_SECONDS, OPEN_SECONDS, PAVING, SealView
from game.ruins import CLOSED_COLOR, OPEN_COLOR
from game.world import BRIDGE, World


@pytest.mark.parametrize("supports", range(6))
def test_seal_lights_one_glyph_per_support_up_to_three(supports):
    seal = SealView(GATE_RECT)
    seal.update(0, supports, solid=supports < 3)
    surface = pygame.Surface((960, 540))
    seal.draw(surface)
    for i, x in enumerate((GATE_RECT.centerx - 16, GATE_RECT.centerx, GATE_RECT.centerx + 16)):
        assert (surface.get_at((x, GATE_RECT.top + 6))[:3] == OPEN_COLOR) == (i < supports)


def test_seal_switches_physical_path_before_interpolation():
    seal = SealView(GATE_RECT)
    surface = pygame.Surface((960, 540))
    seal.draw(surface)
    assert surface.get_at(GATE_RECT.center)[:3] == CLOSED_COLOR
    seal.update(0, 3, solid=False)
    seal.draw(surface)
    assert seal.opening == 0 and surface.get_at(GATE_RECT.center)[:3] == PAVING
    seal.update(OPEN_SECONDS, 5, solid=False)
    seal.update(0, 2, solid=True)
    seal.draw(surface)
    assert seal.opening == 1 and surface.get_at(GATE_RECT.center)[:3] == CLOSED_COLOR


def test_seal_interpolation_is_partition_invariant_and_reversible():
    direct, partitioned = SealView(GATE_RECT), SealView(GATE_RECT)
    direct.update(OPEN_SECONDS / 2, 3, solid=False)
    for _ in range(4):
        partitioned.update(OPEN_SECONDS / 8, 3, solid=False)
    assert direct.opening == pytest.approx(partitioned.opening)
    assert direct.attunement == pytest.approx(partitioned.attunement)
    direct.update(CLOSE_SECONDS / 4, 2, solid=True)
    assert direct.opening == pytest.approx(0.25)
    direct.update(OPEN_SECONDS / 4, 4, solid=False)
    assert direct.opening == pytest.approx(0.5)
    direct.update(OPEN_SECONDS / 2, 5, solid=False)
    assert direct.opening == 1
    direct.reset()
    assert direct.solid and direct.supports == direct.attunement == direct.opening == 0


def test_preview_uses_real_deferred_closure_and_renders_under_sdl(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.init()
    try:
        preview = Preview()
        screen = pygame.display.set_mode(SIZE)
        preview.set_supports(3)
        preview.update(OPEN_SECONDS)
        preview.toggle_occupancy()
        preview.set_supports(2)
        preview.update(CLOSE_SECONDS)
        preview.draw(screen)
        pygame.display.flip()
        assert preview.seal.deferred and preview.seal.opening == 1
        assert preview.tile.get_at(preview.tile.get_rect().center)[:3] == PAVING
        preview.toggle_occupancy()
        preview.update(0)
        assert preview.seal.solid and not preview.seal.deferred
        preview.reset()
        assert not preview.occupied and preview.seal.opening == 0
    finally:
        pygame.quit()


def test_main_view_opens_p2_independently_and_waits_for_player_to_leave(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.init()
    try:
        world = World()
        screen = pygame.display.set_mode(WINDOW_SIZE)
        view = View(screen)
        for npc in world.npcs[:3]:
            npc.beliefs[Proposition.P2] = Belief.ACCEPT
        world.update((0, 0), 0)
        view.animate_transformations(world, 0)
        view.draw(world)
        pygame.display.flip()
        assert view.bridge.solid and view.bridge.supports == 0
        assert not view.seal.solid and view.seal.supports == 3
        assert screen.get_at(GATE_RECT.center)[:3] == PAVING

        world.player.x, world.player.y = BRIDGE.center
        world.npcs[0].beliefs[Proposition.P2] = Belief.UNKNOWN
        world.update((0, 0), OPEN_SECONDS)
        view.animate_transformations(world, OPEN_SECONDS)
        assert view.seal.deferred and view.seal.opening == 1
        world.update((1, 0), 0.25)
        view.animate_transformations(world, 0)
        view.draw(world)
        assert view.seal.solid and screen.get_at(GATE_RECT.center)[:3] == CLOSED_COLOR

        world.reset()
        view.reset_animation()
        assert view.seal.solid and view.seal.supports == view.seal.opening == 0
    finally:
        pygame.quit()
