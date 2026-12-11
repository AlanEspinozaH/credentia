import os
from pathlib import Path

import pygame

from game import prototype
from game.beliefs import Belief, Proposition
from game.bridge import OPEN, VOID
from game.ruins import CLOSED_COLOR, OPEN_COLOR
from game.scenery import Scenery, run_preview, screen_rect
from game.seal import PAVING
from game.world import BOUNDS, BRIDGE, EXIT, GATE, WALLS, World


def _ensure_headless_display() -> None:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    if not pygame.get_init():
        pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((960, 540))


def test_scenery_dimensions_and_surfaces() -> None:
    _ensure_headless_display()
    scenery = Scenery((960, 540), seed=2026)

    assert scenery.terrain.get_size() == (960, 540)
    assert scenery.foreground.get_size() == (960, 540)
    assert scenery.foreground.get_flags() & pygame.SRCALPHA


def test_scenery_is_deterministic_with_same_seed() -> None:
    _ensure_headless_display()
    first = Scenery((960, 540), seed=42)
    second = Scenery((960, 540), seed=42)

    assert pygame.image.tobytes(first.terrain, "RGB") == pygame.image.tobytes(second.terrain, "RGB")
    assert pygame.image.tobytes(first.foreground, "RGBA") == pygame.image.tobytes(second.foreground, "RGBA")


def test_scenery_differs_with_different_seed() -> None:
    _ensure_headless_display()
    first = Scenery((960, 540), seed=1)
    second = Scenery((960, 540), seed=2)

    assert pygame.image.tobytes(first.terrain, "RGB") != pygame.image.tobytes(second.terrain, "RGB")


def test_scenery_preserves_world_geometry_constants() -> None:
    # Verifica que importar scenery no altera las constantes de colisión ni las regiones
    assert screen_rect(BOUNDS) == pygame.Rect(20, 96, 920, 384)
    assert screen_rect(GATE) == pygame.Rect(462, 244, 36, 88)
    assert screen_rect(BRIDGE) == pygame.Rect(720, 244, 70, 88)
    assert screen_rect(EXIT) == pygame.Rect(828, 246, 83, 84)
    assert len(WALLS) == 4


def test_scenery_preview_capture_generates_pngs(tmp_path: Path) -> None:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    out = tmp_path / "e07c_test.png"
    run_preview(capture_path=out)

    guides = tmp_path / "e07c_test_guides.png"
    assert out.exists() and out.stat().st_size > 0
    assert guides.exists() and guides.stat().st_size > 0


def test_view_reuses_scenery_with_all_three_dynamic_structures(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.init()
    try:
        scenes = []

        def create_scenery(size):
            scenery = Scenery(size)
            scenes.append(scenery)
            return scenery

        monkeypatch.setattr(prototype, "Scenery", create_scenery)
        screen = pygame.display.set_mode(prototype.WINDOW_SIZE)
        view = prototype.View(screen)
        world = World(clock=lambda: 0.0)
        terrain = view.scenery.terrain
        foreground = view.scenery.foreground
        ground = (560, 450)
        canopy = (screen_rect(GATE).left + 1, screen_rect(BOUNDS).top - 1)
        opening = screen_rect(GATE).topleft
        portal_glyph = (screen_rect(EXIT).centerx, screen_rect(EXIT).centery - 14)

        view.draw(world)
        assert screen.get_at(ground) == terrain.get_at(ground)
        assert foreground.get_at(canopy).a and screen.get_at(canopy) != terrain.get_at(canopy)
        assert screen.get_at(screen_rect(GATE).center)[:3] == VOID
        assert screen.get_at(screen_rect(BRIDGE).center)[:3] == CLOSED_COLOR
        assert screen.get_at(portal_glyph)[:3] != OPEN_COLOR

        for npc in world.npcs[:3]:
            npc.beliefs.update(dict.fromkeys(Proposition, Belief.ACCEPT))
        world.update((0, 0), 0)
        view.animate_transformations(world, 0)
        view.draw(world)
        pygame.display.flip()
        assert screen.get_at(opening)[:3] == OPEN
        assert screen.get_at(screen_rect(BRIDGE).center)[:3] == PAVING
        assert screen.get_at(portal_glyph)[:3] == OPEN_COLOR

        world.reset()
        view.reset_animation()
        view.draw(world)
        assert scenes == [view.scenery]
        assert view.scenery.terrain is terrain and view.scenery.foreground is foreground
        assert view.bridge.solid and view.seal.solid and not view.portal.active
    finally:
        pygame.quit()


def test_foreground_preserves_map_labels_npc_badges_and_hud(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.init()
    try:
        screen = pygame.display.set_mode(prototype.WINDOW_SIZE)
        view = prototype.View(screen)
        world = World(clock=lambda: 0.0)
        view.draw(world)
        rendered = screen.copy()
        foreground_bounds = view.scenery.foreground.get_bounding_rect()
        view.scenery.foreground = pygame.Surface(prototype.WINDOW_SIZE, pygame.SRCALPHA)
        view.draw(world)

        assert 88 < foreground_bounds.top < foreground_bounds.bottom < 105
        assert rendered.get_at((screen_rect(GATE).left + 1, foreground_bounds.top)) != screen.get_at(
            (screen_rect(GATE).left + 1, foreground_bounds.top)
        )
        for top, height in ((0, 88), (105, 435)):
            region = pygame.Rect(0, top, prototype.WINDOW_SIZE[0], height)
            assert pygame.image.tobytes(rendered.subsurface(region), "RGB") == pygame.image.tobytes(
                screen.subsurface(region), "RGB"
            )
    finally:
        pygame.quit()
