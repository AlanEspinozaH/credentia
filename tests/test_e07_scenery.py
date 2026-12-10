import os
from pathlib import Path

import pygame

from game.scenery import Scenery, run_preview, screen_rect
from game.world import BOUNDS, BRIDGE, EXIT, GATE, WALLS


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