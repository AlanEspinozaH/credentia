import pygame
import pytest

from game import prototype
from game.characters import (
    GLOW, RENDER_SIZE, SPRITE_SIZE, WALK_FRAMES, CharacterSprites, Facing, TravelAnimation, depth_order,
)
from game.world import GATE, FeedbackKind, World
from test_e02 import Clock, npc


@pytest.fixture
def sprites():
    return CharacterSprites()


def test_six_character_designs_use_transparent_cached_rasters(sprites):
    assert set(sprites.npcs) == set("ABCDE")
    frames = [sprites.idle[Facing.SOUTH], *sprites.npcs.values()]
    assert len({pygame.image.tobytes(frame, "RGBA") for frame in frames}) == 6
    for frame in frames:
        assert frame.get_size() == RENDER_SIZE == SPRITE_SIZE == (32, 32)
        assert frame.get_flags() & pygame.SRCALPHA
        assert frame.get_at((0, 0)).a == 0
        assert frame.get_bounding_rect().width > 12
    assert 0 < sprites.shadow.get_at(sprites.shadow.get_rect().center).a < 255


def test_orientations_and_all_four_walk_frames_are_distinct(sprites):
    assert set(sprites.idle) == set(sprites.walk) == set(Facing)
    assert len({pygame.image.tobytes(frame, "RGBA") for frame in sprites.idle.values()}) == 4
    for heading in Facing:
        frames = sprites.walk[heading]
        assert len(frames) == WALK_FRAMES == 4
        assert len({pygame.image.tobytes(frame, "RGBA") for frame in frames}) == 4
        assert all(frame.get_size() == RENDER_SIZE for frame in frames)

    # Se comprueba el motivo identificativo sin fijar coordenadas de dibujo.
    def has_glow(frame):
        width, height = frame.get_size()
        return any(frame.get_at((x, y)) == (*GLOW, 255) for x in range(width) for y in range(height))

    assert has_glow(sprites.idle[Facing.SOUTH])
    assert not has_glow(sprites.idle[Facing.NORTH])


def test_integer_scaling_keeps_the_anchor_and_raster_palette(sprites):
    enlarged = CharacterSprites((64, 64))
    assert enlarged.anchor == tuple(value * 2 for value in sprites.anchor)
    assert enlarged.shadow.get_size() == tuple(size * 2 for size in sprites.shadow.get_size())
    assert enlarged.idle[Facing.SOUTH].get_size() == (64, 64)
    base = sprites.idle[Facing.SOUTH]
    scaled = enlarged.idle[Facing.SOUTH]
    for point in ((0, 0), (16, 6), (13, 20)):
        x, y = point
        assert scaled.get_at((2 * x, 2 * y)) == scaled.get_at((2 * x + 1, 2 * y + 1)) == base.get_at(point)


@pytest.mark.parametrize("delta,facing", [
    ((-1, 0), Facing.WEST), ((1, 0), Facing.EAST), ((0, -1), Facing.NORTH), ((0, 1), Facing.SOUTH),
])
def test_facing_uses_effective_motion(delta, facing):
    animation = TravelAnimation()
    animation.advance((0, 0), delta, 0.016)
    assert animation.moving and animation.facing is facing


def test_diagonals_keep_prior_axis_and_stop_keeps_heading():
    animation = TravelAnimation()
    animation.advance((0, 0), (1, -1), 0.016)
    assert animation.facing is Facing.NORTH
    animation.advance((0, 0), (2, 1), 0.016)
    assert animation.facing is Facing.EAST
    animation.advance((0, 0), (-1, 1), 0.016)
    assert animation.facing is Facing.WEST
    animation.advance((0, 0), (0, 0), 0.5)
    assert animation.facing is Facing.WEST and not animation.moving and animation.frame == 0


def test_walk_speed_is_independent_of_the_render_frequency(sprites):
    animations = [TravelAnimation() for _ in range(3)]
    for animation, frames in zip(animations, (15, 30, 120)):
        for _ in range(frames):
            animation.advance((0, 0), (1, 0), 0.375 / frames)
        assert animation.frame == 3
        assert sprites.traveler(animation) is sprites.walk[Facing.EAST][3]


def test_motion_blocked_by_the_bridge_uses_idle_and_reset_clears_phase(sprites):
    world = World(clock=Clock())
    world.player.x, world.player.y = GATE.left - world.player.half_size, GATE.center[1]
    start = (world.player.x, world.player.y)
    animation = TravelAnimation()
    animation.advance((0, 0), (1, 0), 0.2)
    world.update((1, 0), 0.1)
    animation.advance(start, (world.player.x, world.player.y), 0.1)
    assert not animation.moving and sprites.traveler(animation) is sprites.idle[Facing.EAST]
    animation.reset()
    assert animation.facing is Facing.SOUTH and animation.elapsed == 0 and not animation.moving


def test_depth_order_is_vertical_with_a_deterministic_tie_breaker():
    positions = {"V": (0, 40), "D": (0, 20), "B": (20, 20), "A": (80, 18)}
    assert depth_order(positions) == depth_order(dict(reversed(tuple(positions.items())))) == ["A", "B", "D", "V"]


def test_sdl_renders_sprites_with_dialogue_and_support_feedback(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    world = World(clock=Clock())
    draw = prototype.View.draw
    seen = []

    def check_menu(view, page):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s))

    def check_scene(view, current):
        draw(view, current)
        pygame.display.flip()
        assert current is world and pygame.display.get_driver() == "dummy"
        if not seen:
            world.player.x, world.player.y = npc(world, "A").position
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e))
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2))
        else:
            assert current.dialogue_npc is npc(world, "A")
            assert [effect.event.kind for effect in view.feedback.active] == [FeedbackKind.SUPPORT]
            assert view.characters.npcs["A"].get_size() == prototype.SCENE_SPRITE_SIZE
            assert not view.travel.moving
            pygame.event.post(pygame.event.Event(pygame.QUIT))
        seen.append(view)

    monkeypatch.setattr(prototype, "World", lambda: world)
    monkeypatch.setattr(prototype.View, "draw_menu", check_menu)
    monkeypatch.setattr(prototype.View, "draw", check_scene)
    prototype.run()
    assert len(seen) == 2 and seen[0] is seen[1]
