import pygame
import pytest

from experiments.introduction_preview import SIZE, Preview
from game.introduction import FRAME
from game.introduction_art import CONSENSUS_CYCLE, SUPPORT_TIMES


@pytest.fixture
def preview_scene(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    pygame.font.init()
    try:
        yield Preview(), pygame.display.set_mode(SIZE)
    finally:
        pygame.quit()


def test_preview_displays_distinct_wake_proposals_and_all_three_cards(preview_scene):
    preview, screen = preview_scene
    renderings = []
    for key in (pygame.K_a, pygame.K_b, pygame.K_2, pygame.K_3):
        preview.handle_key(key)
        preview.update(.7)
        preview.draw(screen)
        pygame.display.flip()
        assert screen.get_rect().contains(FRAME)
        renderings.append(pygame.image.tobytes(screen.subsurface(FRAME), "RGB"))
    assert len(set(renderings)) == 4


def test_mural_only_opens_at_the_third_support_and_sweeps_deterministically(preview_scene):
    preview, _ = preview_scene
    art = preview.cards.art
    phases = (0, .7, 1.25, SUPPORT_TIMES[-1], 3.9)
    first = []
    for elapsed, count in zip(phases, (0, 1, 2, 3, 3)):
        first.append(pygame.image.tobytes(art.render(1, elapsed), "RGB"))
        assert art._bridge.supports == count
        assert art._bridge.solid is (count < 3)
    assert art._bridge.assembly == 1
    assert len(set(first)) == len(phases)
    assert pygame.image.tobytes(art.render(1, CONSENSUS_CYCLE), "RGB") == first[0]
    assert pygame.image.tobytes(art.render(1, phases[2]), "RGB") == first[2]


def test_preview_can_pause_scrub_and_reset_without_waiting_for_animation(preview_scene):
    preview, _ = preview_scene
    preview.handle_key(pygame.K_2)
    preview.update(.25)
    preview.handle_key(pygame.K_SPACE)
    preview.update(1)
    assert preview.elapsed == .25
    preview.handle_key(pygame.K_RIGHT)
    assert preview.paused and preview.elapsed == pytest.approx(.65)
    preview.handle_key(pygame.K_LEFT)
    assert preview.elapsed == pytest.approx(.25)
    preview.handle_key(pygame.K_r)
    assert preview.elapsed == 0
    preview.handle_key(pygame.K_b)
    assert preview.page == 0 and preview.variant == 1 and preview.elapsed == 0
    preview.handle_key(pygame.K_3)
    assert preview.page == 2 and preview.elapsed == 0
