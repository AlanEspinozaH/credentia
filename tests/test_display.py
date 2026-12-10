from collections import defaultdict

import pygame
import pytest

from game import prototype
from game.beliefs import Proposition
from game.display import LETTERBOX_COLOR, GameDisplay, fit_viewport, to_logical
from game.world import DURATION, GATE, SPAWN, FeedbackKind, World
from test_e02 import Clock, npc


LOGICAL = (960, 540)


@pytest.mark.parametrize("size,expected", [
    ((960, 540), (0, 0, 960, 540)),
    ((1280, 720), (0, 0, 1280, 720)),
    ((1366, 768), (3, 1, 1360, 765)),
    ((1920, 1080), (0, 0, 1920, 1080)),
    ((1440, 900), (0, 45, 1440, 810)),
    ((1000, 650), (20, 55, 960, 540)),
    ((640, 480), (0, 60, 640, 360)),
    ((10, 8), (5, 4, 0, 0)),
])
def test_viewport_fits_and_centers_the_logical_canvas(size, expected):
    viewport = fit_viewport(size, LOGICAL)
    assert viewport == pygame.Rect(expected)
    assert viewport.width * 9 == viewport.height * 16


def test_coordinate_mapping_accounts_for_scale_offset_and_bands():
    viewport = fit_viewport((1366, 768), LOGICAL)
    assert to_logical(viewport.topleft, viewport, LOGICAL) == (0, 0)
    assert to_logical((683, 384), viewport, LOGICAL) == (480, 270)
    assert to_logical((viewport.right - 1, viewport.bottom - 1), viewport, LOGICAL) == (959, 539)
    for point in ((2, 384), (683, 0), (viewport.right, 384), (683, viewport.bottom)):
        assert to_logical(point, viewport, LOGICAL) is None
    assert to_logical((5, 4), fit_viewport((10, 8), LOGICAL), LOGICAL) is None


def test_display_uses_nearest_neighbor_and_dark_bands(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    try:
        display = GameDisplay((16, 9))
        display._window.size = (32, 24)
        pygame.event.pump()
        display.scene.fill((20, 40, 60))
        display.scene.set_at((3, 2), (90, 170, 230))
        display.present()
        target = pygame.display.get_surface()
        assert target.get_size() == (32, 24)
        assert target.get_at((16, 0))[:3] == target.get_at((16, 23))[:3] == LETTERBOX_COLOR
        # Un píxel lógico se replica en cuatro, sin mezclar el color vecino.
        assert {target.get_at((x, y))[:3] for x in (6, 7) for y in (7, 8)} == {(90, 170, 230)}
        assert target.get_at((8, 7))[:3] == (20, 40, 60)
    finally:
        pygame.display.quit()


def test_f11_and_resize_preserve_the_game_dialogue_feedback_and_clock(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    clock = Clock()
    world = World(clock=clock)
    keys = defaultdict(bool)
    displays = []
    menu_frames = 0
    game_frames = 0
    draw = prototype.View.draw
    draw_menu = prototype.View.draw_menu

    def make_display(size):
        displays.append(GameDisplay(size))
        return displays[-1]

    def press(*pressed):
        for key in pressed:
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))

    def check_menu(view, page):
        nonlocal menu_frames
        menu_frames += 1
        draw_menu(view, page)
        if menu_frames == 1:
            assert pygame.display.get_window_size() == LOGICAL and not displays[0].fullscreen
            assert pygame.display.get_surface().get_flags() & pygame.RESIZABLE
            assert not view.feedback.sound.muted
            press(pygame.K_F11, pygame.K_m)
        else:
            assert menu_frames == 2 and displays[0].fullscreen
            assert view.feedback.sound.muted
            press(pygame.K_F11, pygame.K_m, pygame.K_s)

    def check_game(view, current):
        nonlocal game_frames
        game_frames += 1
        draw(view, current)
        assert current is world and len(displays) == 1
        assert view.screen is displays[0].scene and view.screen.get_size() == LOGICAL
        a = npc(world, "A")
        if game_frames == 1:
            assert not displays[0].fullscreen and world.time_left == DURATION
            assert not view.feedback.sound.muted
            displays[0]._window.size = (1280, 720)
            world.player.x, world.player.y = a.position
            press(pygame.K_e, pygame.K_2)
        elif game_frames == 2:
            assert pygame.display.get_window_size() == (1280, 720)
            assert world.dialogue_npc is a
            assert [effect.event.kind for effect in view.feedback.active] == [FeedbackKind.SUPPORT]
            clock.now += 20
            keys[pygame.K_RIGHT] = True
            press(pygame.K_F11, pygame.K_TAB)
        elif game_frames == 3:
            assert displays[0].fullscreen and world.dialogue_npc is a
            assert world.dialogue_proposition is Proposition.P2 and world.time_left == DURATION - 20
            assert (world.player.x, world.player.y) == a.position and not view.travel.moving
            press(pygame.K_F11, pygame.K_ESCAPE)
        elif game_frames == 4:
            assert not displays[0].fullscreen and pygame.display.get_window_size() == (1280, 720)
            assert world.dialogue_npc is None and world.player.x > a.position[0] and view.travel.moving
            displays[0]._window.size = (1000, 650)
            world.player.x = GATE.left - world.player.half_size
            world.player.y = GATE.center[1]
        elif game_frames == 5:
            assert pygame.display.get_window_size() == (1000, 650)
            assert world.player.box.right == GATE.left and not view.travel.moving
            keys.clear()
            press(pygame.K_r)
        else:
            assert game_frames == 6 and pygame.display.get_window_size() == (1000, 650)
            assert (world.player.x, world.player.y) == SPAWN and world.time_left == DURATION
            assert world.dialogue_proposition is Proposition.P1 and not view.feedback.active
            press(pygame.K_ESCAPE)

    monkeypatch.setattr(prototype, "GameDisplay", make_display)
    monkeypatch.setattr(prototype, "World", lambda: world)
    monkeypatch.setattr(prototype.View, "draw_menu", check_menu)
    monkeypatch.setattr(prototype.View, "draw", check_game)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: keys)
    prototype.run()
    assert (menu_frames, game_frames) == (2, 6)
