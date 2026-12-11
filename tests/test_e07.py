from array import array
from unittest.mock import Mock

import pygame
import pytest

from game import prototype
from game.beliefs import Belief, Proposition
from game.persuasion import Action
from game.sound import MUSIC_PATH, SoundFeedback
from game.world import (
    BRIDGE, DURATION, EVIDENCE, EXIT, GATE, INSPECTION, LOAD_TEST, MECHANISM, PLAN,
    FeedbackEvent, FeedbackKind, Result, World,
)
from test_e02 import Clock, act, npc, use_object, walk
from test_e03 import explore_and_return, fragment_route
from test_e05 import stabilize_and_win


P1 = Proposition.P1
P2 = Proposition.P2


def test_new_support_once_even_when_action_is_repeated():
    world = World(clock=Clock())
    act(world, "A", Action.ARGUE)
    assert world.take_feedback() == (FeedbackEvent(FeedbackKind.SUPPORT, npc(world, "A").position, P1),)

    act(world, "A", Action.ARGUE)
    assert world.take_feedback() == ()


def test_third_fourth_and_recovered_support_have_distinct_feedback():
    world = World(clock=Clock())
    use_object(world, MECHANISM)
    fragment_route(world)
    events = world.take_feedback()
    assert events[-2:] == (
        FeedbackEvent(FeedbackKind.SUPPORT, npc(world, "E").position, P1),
        FeedbackEvent(FeedbackKind.CONSENSUS, GATE.center, P1),
    )
    assert sum(event.kind is FeedbackKind.CONSENSUS for event in events) == 1

    act(world, "D", Action.SHOW_DEMONSTRATION)
    assert world.take_feedback() == (FeedbackEvent(FeedbackKind.SUPPORT, npc(world, "D").position, P1),)
    act(world, "D", Action.WITHDRAW)
    assert world.take_feedback() == (FeedbackEvent(FeedbackKind.LOST_SUPPORT, npc(world, "D").position, P1),)
    act(world, "A", Action.WITHDRAW)
    assert world.take_feedback() == (
        FeedbackEvent(FeedbackKind.LOST_SUPPORT, npc(world, "A").position, P1),
        FeedbackEvent(FeedbackKind.LOST_CONSENSUS, GATE.center, P1),
    )
    act(world, "A", Action.ARGUE)
    assert [event.kind for event in world.take_feedback()] == [FeedbackKind.SUPPORT, FeedbackKind.CONSENSUS]


def test_first_discoveries_only_and_load_test_requires_inspection():
    world = World(clock=Clock())
    use_object(world, EVIDENCE)
    assert world.take_feedback() == (FeedbackEvent(FeedbackKind.DISCOVERY, EVIDENCE.position, name=EVIDENCE.identifier),)
    world.interact()
    assert world.take_feedback() == ()
    use_object(world, MECHANISM)
    use_object(world, MECHANISM)
    assert world.take_feedback() == (
        FeedbackEvent(FeedbackKind.DISCOVERY, MECHANISM.position, name="Señal de la máquina ancestral"),
    )

    act(world, "A", Action.ARGUE)
    act(world, "B", Action.SHOW_EVIDENCE, (188, 402))
    act(world, "E", Action.TALK)
    world.take_feedback()
    walk(world, 430, GATE.center[1])
    walk(world, 550, GATE.center[1])
    use_object(world, LOAD_TEST)
    assert world.take_feedback() == ()
    use_object(world, PLAN)
    world.interact()
    use_object(world, INSPECTION)
    use_object(world, INSPECTION)
    use_object(world, LOAD_TEST)
    use_object(world, LOAD_TEST)
    assert world.take_feedback() == (
        FeedbackEvent(FeedbackKind.DISCOVERY, PLAN.position, name=PLAN.identifier),
        FeedbackEvent(FeedbackKind.DISCOVERY, INSPECTION.position, name=INSPECTION.identifier),
        FeedbackEvent(FeedbackKind.DISCOVERY, LOAD_TEST.position, name="Prueba del contrapeso"),
    )


def test_cancelling_withdrawal_is_silent_and_losing_p2_does_not_change_p1():
    world = World(clock=Clock())
    fragment_route(world)
    explore_and_return(world)
    act(world, "A", Action.ANALYZE_SUPPORTS, proposition=P2)
    act(world, "D", Action.SHOW_LOAD_TEST, proposition=P2)
    act(world, "C", Action.ASK_SUPPORT, proposition=P2)
    world.take_feedback()
    a = npc(world, "A")
    walk(world, *a.position)
    world.interact()
    world.choose_action(Action.WITHDRAW)
    world.resolve_withdrawal(confirm=False)
    assert world.take_feedback() == () and a.beliefs[P2] is Belief.ACCEPT

    world.choose_action(Action.WITHDRAW)
    world.resolve_withdrawal(confirm=True)
    assert a.beliefs == {P1: Belief.ACCEPT, P2: Belief.UNKNOWN}
    assert world.consensus(P1) and not world.consensus(P2)
    assert world.take_feedback() == (
        FeedbackEvent(FeedbackKind.LOST_SUPPORT, a.position, P2),
        FeedbackEvent(FeedbackKind.LOST_CONSENSUS, BRIDGE.center, P2),
    )


def test_plan_review_reports_both_changes_and_victory_is_emitted_once():
    world = World(clock=Clock())
    use_object(world, MECHANISM)
    fragment_route(world)
    explore_and_return(world)
    world.take_feedback()
    act(world, "B", Action.SHOW_PLAN, proposition=P2)
    b = npc(world, "B")
    assert world.take_feedback() == (
        FeedbackEvent(FeedbackKind.LOST_SUPPORT, b.position, P1),
        FeedbackEvent(FeedbackKind.LOST_CONSENSUS, GATE.center, P1),
        FeedbackEvent(FeedbackKind.SUPPORT, b.position, P2),
    )
    act(world, "D", Action.SHOW_DEMONSTRATION)
    stabilize_and_win(world)
    assert sum(event.kind is FeedbackKind.VICTORY for event in world.take_feedback()) == 1
    world.update((0, 0), 1)
    assert world.take_feedback() == ()


def test_effects_expire_and_reset_clears_model_and_view(monkeypatch):
    monkeypatch.setattr(pygame.mixer, "get_init", lambda: None)
    pygame.font.init()
    try:
        world = World(clock=Clock())
        screen = pygame.Surface(prototype.WINDOW_SIZE)
        view = prototype.View(screen)
        act(world, "A", Action.ARGUE)
        view.feedback.update(world.take_feedback(), 0)
        view.feedback.draw_edges(screen)
        assert 0 < screen.get_at((20, 270)).g < screen.get_at((0, 270)).g
        assert screen.get_at((60, 270)).g == 0
        view.feedback.update((), 0.4)
        assert len(view.feedback.active) == 1
        view.feedback.update((), 0.4)
        assert not view.feedback.active

        fragment_route(world)
        view.feedback.update(world.take_feedback(), 0)
        view.feedback.update((), 1.1)
        assert [effect.event.kind for effect in view.feedback.active] == [FeedbackKind.CONSENSUS]
        view.feedback.update((), 0.4)
        assert not view.feedback.active
        act(world, "A", Action.WITHDRAW)
        view.feedback.update(world.take_feedback(), 0)
        act(world, "A", Action.ARGUE)
        world.reset()
        view.reset_animation()
        assert not view.feedback.active and world.take_feedback() == ()
    finally:
        pygame.font.quit()


def test_audio_prioritizes_consensus_and_muting_stops_the_channel(monkeypatch):
    played = []
    generated = []

    class Channel:
        def play(self, sound):
            played.append(sound)

        def stop(self):
            played.append(None)

    def make_sound(*, buffer):
        generated.append(buffer)
        return len(generated)

    monkeypatch.setattr(pygame.mixer, "get_init", lambda: (8000, -16, 2))
    monkeypatch.setattr(pygame.mixer, "music", Mock())
    monkeypatch.setattr(pygame.mixer, "Sound", make_sound)
    monkeypatch.setattr(pygame.mixer, "Channel", lambda _: Channel())
    sound = SoundFeedback()
    support = FeedbackEvent(FeedbackKind.SUPPORT, (0, 0), P1)
    consensus = FeedbackEvent(FeedbackKind.CONSENSUS, (0, 0), P1)
    sound.play((consensus, support))
    assert len(generated) == 5 and played == [2]
    assert len(generated[0]) == round(0.52 * 8000) * 4
    assert len(generated[1]) == round(1.22 * 8000) * 4
    samples = array("h", generated[0])
    assert samples[::2] == samples[1::2] and any(samples)
    assert samples[0] == samples[-1] == 0
    sound.play((support,))
    assert played == [2, 1]
    sound.toggle()
    sound.play((consensus,))
    assert played == [2, 1, None] and "silenciado" in sound.status


@pytest.fixture
def mixer(monkeypatch):
    music = Mock()
    channel = Mock()
    make_sound = Mock(side_effect=lambda *, buffer: object())
    monkeypatch.setattr(pygame.mixer, "get_init", lambda: (8000, -16, 2))
    monkeypatch.setattr(pygame.mixer, "music", music)
    monkeypatch.setattr(pygame.mixer, "Sound", make_sound)
    monkeypatch.setattr(pygame.mixer, "Channel", lambda _: channel)
    return music, channel


def test_soundtrack_keeps_playing_through_overlays_and_mute_until_defeat(mixer):
    music, channel = mixer
    clock = Clock()
    world = World(clock=clock)
    sound = SoundFeedback()
    music.load.assert_called_once_with(MUSIC_PATH)
    assert MUSIC_PATH.is_absolute()
    sound.start_music()
    music.set_volume.assert_called_once_with(0.35)

    world.player.x, world.player.y = npc(world, "A").position
    world.interact()
    world.choose_action(Action.ARGUE)
    world.choose_action(Action.WITHDRAW)
    assert world.dialogue_npc and world.withdrawal_pending
    sound.toggle()
    channel.stop.assert_called_once()
    music.set_volume.assert_called_with(0.0)
    clock.now += 30
    sound.update_music(world)
    world.resolve_withdrawal(confirm=False)
    world.toggle_journal()
    assert world.journal_open
    clock.now += 15
    sound.update_music(world)
    sound.toggle()
    music.set_volume.assert_called_with(0.35)
    assert world.time_left == DURATION - 45
    music.play.assert_called_once_with(loops=0)
    music.stop.assert_not_called()
    music.set_pos.assert_not_called()
    music.pause.assert_not_called()

    clock.now = world.started_at + DURATION
    world.update((0, 0), 0)
    assert world.result is Result.LOST
    sound.update_music(world)
    sound.update_music(world)
    music.stop.assert_called_once()


def test_victory_fades_music_using_world_clock_and_plays_its_effect(mixer):
    music, channel = mixer
    clock = Clock()
    world = World(clock=clock)
    sound = SoundFeedback()
    sound.start_music()
    for person in world.npcs[:3]:
        person.beliefs.update({P1: Belief.ACCEPT, P2: Belief.ACCEPT})
    world.player.x, world.player.y = EXIT.center
    clock.now += 40
    world.update((0, 0), 0)
    assert world.result is Result.WON
    sound.play(world.take_feedback())
    sound.update_music(world)
    channel.play.assert_called_once_with(sound._sounds[FeedbackKind.VICTORY])
    music.stop.assert_not_called()

    clock.now += 0.75
    sound.update_music(world)
    music.set_volume.assert_called_with(pytest.approx(0.175))
    sound.toggle()
    music.set_volume.assert_called_with(0.0)
    clock.now += 0.375
    sound.update_music(world)
    sound.toggle()
    music.set_volume.assert_called_with(pytest.approx(0.0875))
    clock.now += 0.375
    sound.update_music(world)
    sound.update_music(world)
    music.stop.assert_called_once()
    music.play.assert_called_once_with(loops=0)


@pytest.mark.parametrize("failure", ["missing", "decode", "play"])
def test_soundtrack_failure_leaves_effects_available(mixer, failure):
    music, channel = mixer
    if failure == "play":
        music.play.side_effect = pygame.error("No se pudo reproducir")
    else:
        music.load.side_effect = FileNotFoundError() if failure == "missing" else pygame.error("MP3 inválido")
    sound = SoundFeedback()
    sound.start_music()
    sound.start_music()
    assert music.play.call_count == (1 if failure == "play" else 0)
    sound.play((FeedbackEvent(FeedbackKind.SUPPORT, (0, 0), P1),))
    channel.play.assert_called_once()
    assert sound.status == "M  Audio activo"


def test_game_loop_with_no_audio_device_keeps_visual_feedback(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "unavailable")
    world = World(clock=Clock())
    draw = prototype.View.draw
    frames = 0

    def skip(view, page):
        assert pygame.mixer.get_init() is None
        assert view.feedback.sound.status == "M  Sin audio"
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s))

    def check_frame(view, current):
        nonlocal frames
        frames += 1
        assert current is world and frames <= 2
        draw(view, current)
        if frames == 1:
            act(world, "A", Action.ARGUE)
        else:
            assert [effect.event.kind for effect in view.feedback.active] == [FeedbackKind.SUPPORT]
            pygame.event.post(pygame.event.Event(pygame.QUIT))

    monkeypatch.setattr(prototype, "World", lambda: world)
    monkeypatch.setattr(prototype.View, "draw_menu", skip)
    monkeypatch.setattr(prototype.View, "draw", check_frame)
    prototype.run()
    assert frames == 2
