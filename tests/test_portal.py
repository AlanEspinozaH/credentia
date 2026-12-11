import pygame
import pytest

from experiments.portal_preview import SIZE, Preview
from game.beliefs import Belief, Proposition
from game.portal import FADE_SECONDS, RISE_SECONDS, PortalView
from game.prototype import WINDOW_SIZE, View
from game.ruins import OPEN_COLOR, screen_rect
from game.world import BRIDGE, EXIT, Result, World


def test_mask_keeps_animated_reflections_inside_mirror_and_drawing_inside_exit():
    rect = screen_rect(EXIT)
    portal = PortalView(rect)
    first = pygame.Surface(WINDOW_SIZE)
    first.fill((12, 13, 14))
    animation = first.copy()
    portal.update(0, active=True)
    portal.draw(first)
    portal.update(RISE_SECONDS, active=True)
    portal.draw(animation)

    mirror = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.ellipse(mirror, (255, 255, 255), (11, 14, 60, 50))
    changed = [(x, y) for x in range(rect.width) for y in range(rect.height)
               if first.get_at((rect.x + x, rect.y + y)) != animation.get_at((rect.x + x, rect.y + y))]
    assert changed and all(mirror.get_at(point).a for point in changed)
    background = (12, 13, 14)
    animation.fill(background, rect)
    assert pygame.image.tobytes(animation, "RGB") == bytes(background) * (WINDOW_SIZE[0] * WINDOW_SIZE[1])


def test_recovery_preserves_phase_and_loss_removes_access_signal_immediately():
    tile = pygame.Surface((83, 84))
    portal = PortalView(tile.get_rect())
    center_diamond = (tile.get_width() // 2, tile.get_height() // 2 - 14)
    portal.update(0, active=True)
    portal.draw(tile)
    assert portal.activity == 0 and tile.get_at(center_diamond)[:3] == OPEN_COLOR
    portal.update(RISE_SECONDS, active=True)
    previous = portal.phase
    portal.update(0, active=False)
    portal.draw(tile)
    assert portal.activity == 1 and portal.phase == previous
    assert tile.get_at(center_diamond)[:3] != OPEN_COLOR
    portal.update(FADE_SECONDS / 2, active=False)
    assert portal.activity == pytest.approx(0.5)
    portal.update(RISE_SECONDS / 4, active=True)
    assert portal.activity == pytest.approx(0.75)
    portal.reset()
    assert not portal.active and portal.phase == portal.activity == 0


def test_phase_and_reflections_are_deterministic_with_different_time_steps():
    a = pygame.Surface((83, 84))
    b = a.copy()
    first, second = PortalView(a.get_rect()), PortalView(b.get_rect())
    first.update(0.5, active=True)
    for _ in range(4):
        second.update(0.125, active=True)
    assert first.phase == pytest.approx(second.phase)
    assert first.activity == pytest.approx(second.activity)
    first.draw(a)
    second.draw(b)
    assert pygame.image.tobytes(a, "RGB") == pygame.image.tobytes(b, "RGB")


def test_preview_and_main_view_only_activate_with_both_consensuses(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.init()
    try:
        preview_screen = pygame.display.set_mode(SIZE)
        preview = Preview()
        preview.p1 = True
        preview.update(1 / 60)
        preview.draw(preview_screen)
        assert not preview.portal.active
        preview.p2 = True
        preview.update(1 / 60)
        preview.draw(preview_screen)
        pygame.display.flip()
        assert preview.portal.active

        world = World()
        screen = pygame.display.set_mode(WINDOW_SIZE)
        view = View(screen)
        assert view.portal.rect == screen_rect(EXIT)
        for p1, p2 in ((False, False), (True, False), (False, True), (True, True)):
            for npc in world.npcs[:3]:
                npc.beliefs[Proposition.P1] = Belief.ACCEPT if p1 else Belief.UNKNOWN
                npc.beliefs[Proposition.P2] = Belief.ACCEPT if p2 else Belief.UNKNOWN
            world.update((0, 0), 0)
            view.animate_transformations(world, 0)
            view.draw(world)
            assert view.portal.active == (p1 and p2)

        world.player.x, world.player.y = BRIDGE.center
        world.npcs[0].beliefs[Proposition.P2] = Belief.UNKNOWN
        world.update((0, 0), 0)
        view.animate_transformations(world, 0)
        assert view.seal.deferred and not view.portal.active

        world.player.x, world.player.y = EXIT.center
        world.update((0, 0), 0)
        assert world.result is Result.PLAYING
        world.npcs[0].beliefs[Proposition.P2] = Belief.ACCEPT
        world.update((0, 0), 0)
        view.animate_transformations(world, 0)
        view.draw(world)
        pygame.display.flip()
        assert view.portal.active and world.result is Result.WON

        world.reset()
        view.reset_animation()
        assert not view.portal.active and view.portal.phase == view.portal.activity == 0
    finally:
        pygame.quit()
