from unittest.mock import Mock, call

import pygame
import pytest

from game import prototype
from game.beliefs import Belief, Proposition
from game.bridge import VOID as BRIDGE_VOID
from game.introduction import FRAME
from game.introduction_art import CONSENSUS_CYCLE
from game.persuasion import Action
from game.ruins import CLOSED_COLOR, VOID, draw_lift_bridge, draw_temple_gate
from game.seal import PAVING
from game.world import BOUNDS, DURATION, EVIDENCE, EXIT, GATE, INSPECTION, LOAD_TEST, MECHANISM, PLAN, Result, World
from test_e02 import Clock, act, npc, use_object, walk
from test_e03 import explore_and_return, fragment_route


P1 = Proposition.P1
P2 = Proposition.P2


def test_selected_topic_persists_through_conversations_until_reset():
    world = World(clock=Clock())
    assert world.dialogue_proposition is P1
    walk(world, *npc(world, "A").position)
    world.select_proposition(P2)
    assert world.dialogue_proposition is P1
    world.interact()
    world.select_proposition(P2)
    assert Action.ANALYZE_SUPPORTS in world.dialogue_actions
    world.close_dialogue()

    walk(world, *npc(world, "B").position)
    world.interact()
    assert world.dialogue_proposition is P2 and Action.SHOW_PLAN in world.dialogue_actions
    world.reset()
    assert world.dialogue_proposition is P1 and world.dialogue_npc is None


def test_first_plan_pickup_selects_porton_once():
    world = World(clock=Clock())
    fragment_route(world)
    walk(world, 430, GATE.center[1])
    walk(world, 550, GATE.center[1])
    use_object(world, PLAN)
    assert world.persuasion.has_plan and world.dialogue_proposition is P2
    assert world.notice.splitlines() == [
        "Nueva creencia por defender: abrir el portón",
        "Tab cambia de creencia durante el diálogo.",
    ]
    pickup_notice = world.notice

    walk(world, 550, GATE.center[1])
    walk(world, 430, GATE.center[1])
    walk(world, *npc(world, "A").position)
    world.interact()
    world.select_proposition(P1)
    world.interact()
    walk(world, 430, GATE.center[1])
    walk(world, 550, GATE.center[1])
    walk(world, *PLAN.position)
    world.interact()
    assert world.dialogue_proposition is P1
    assert world.notice != pickup_notice


def test_journal_holds_movement_and_leaves_clock_running():
    world = World(clock=Clock())
    fragment_route(world)
    walk(world, *npc(world, "A").position)
    world.interact()
    world.toggle_journal()
    assert world.journal_open and world.dialogue_npc is None
    remaining = world.time_left
    previous = world.player.box
    world.clock.now += 15
    world.interact()
    world.update((1, 0), 0.5)
    assert world.player.box == previous and world.dialogue_npc is None
    assert world.time_left == remaining - 15
    assert world.persuasion.has_evidence and world.persuasion.witnessed_at is not None
    world.toggle_journal()
    world.update((1, 0), 0.5)
    assert not world.journal_open and world.player.box != previous
    world.toggle_journal()
    world.reset()
    assert not world.journal_open and world.time_left == DURATION
    assert not world.persuasion.has_evidence and world.persuasion.witnessed_at is None


def test_game_loop_menu_tab_journal_loss_restart_and_victory(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    clock = Clock()
    worlds = []
    labels = set()
    bridge_updates = []
    other_updates = []
    game_bridge = None
    frames = 0
    flip = pygame.display.flip
    label = prototype.View.label
    update_bridge = prototype.BridgeView.update
    animate = prototype.View.animate_transformations

    def capture_bridge(bridge, dt, supports, solid):
        update_bridge(bridge, dt, supports, solid)
        if bridge is game_bridge:
            bridge_updates.append((bridge.supports, bridge.solid, dt, bridge.phase))

    def capture_other_structures(view, world, dt):
        nonlocal game_bridge
        game_bridge = view.bridge
        animate(view, world, dt)
        other_updates.append((view.seal.supports, view.seal.solid, view.seal.opening,
                              view.portal.active, view.portal.phase, dt))

    def create_world():
        world = World(clock=clock)
        worlds.append(world)
        return world

    def capture_label(view, text, *args, **kwargs):
        labels.add(text)
        label(view, text, *args, **kwargs)

    def press(key):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))

    def check_frame():
        nonlocal frames
        flip()
        frames += 1
        assert frames <= 10
        if frames == 1:
            assert not worlds and {"1/4", "S  Omitir introducción"} <= labels
            clock.now = 600
        elif frames == 2:
            assert not worlds and prototype.TITLE in labels
            press(pygame.K_s)
        else:
            assert len(worlds) == 1
            world = worlds[0]
            assert len(bridge_updates) == frames - 2
            assert bridge_updates[-1][:2] == (world.accepting(P1), world.gate_solid)
            assert len(other_updates) == frames - 2
            assert other_updates[-1][:2] == (world.accepting(P2), world.bridge_solid)
            assert other_updates[-1][3] == (world.consensus(P1) and world.consensus(P2))
            if frames == 3:
                assert world.started_at == 600 and world.time_left == DURATION
                assert world.result is Result.PLAYING and {"Puente", "Portón", "Portal del Velo"} <= labels
                world.player.x, world.player.y = npc(world, "A").position
                press(pygame.K_e)
            elif frames == 4:
                assert world.dialogue_proposition is P1 and world.dialogue_npc is npc(world, "A")
                assert {"Bajar el puente", "Abrir el portón", "Activa"} <= labels
                assert f"2   {Action.ARGUE.value}" in labels
                assert f"2   {Action.ANALYZE_SUPPORTS.value}" not in labels
                press(pygame.K_TAB)
            elif frames == 5:
                assert world.dialogue_proposition is P2 and f"«{P2.value}»" in labels
                assert f"2   {Action.ANALYZE_SUPPORTS.value}" in labels
                assert f"2   {Action.ARGUE.value}" not in labels
                press(pygame.K_ESCAPE)
                press(pygame.K_e)
            elif frames == 6:
                assert world.dialogue_proposition is P2 and world.dialogue_npc is npc(world, "A")
                press(pygame.K_j)
            elif frames == 7:
                assert world.journal_open and "Diario de descubrimientos" in labels
                assert "Cruce del puente · sin registro" in labels
                clock.now = world.started_at + DURATION
            elif frames == 8:
                assert world.result is Result.LOST and "El tiempo se agotó" in labels
                assert not world.journal_open
                assert bridge_updates[-1][2:] == (0, bridge_updates[-2][3])
                assert other_updates[-1][4:] == (other_updates[-2][4], 0)
                press(pygame.K_r)
            elif frames == 9:
                assert world.result is Result.PLAYING and world.time_left == DURATION
                assert bridge_updates[-1] == (0, True, 0, 0)
                assert other_updates[-1] == (0, True, 0, False, 0, 0)
                assert world.dialogue_proposition is P1 and not world.journal_open
                # Aquí se prepara la llegada para verificar la pantalla de fin.
                for person in world.npcs[:3]:
                    person.beliefs.update({P1: Belief.ACCEPT, P2: Belief.ACCEPT})
                world.player.x, world.player.y = EXIT.center
                clock.now += 12
            elif frames == 10:
                assert world.result is Result.WON and "Victoria" in labels
                assert bridge_updates[-1] == (3, False, 0, 0)
                assert other_updates[-1] == (3, False, 0, True, 0, 0)
                assert "Tiempo empleado  00:12" in labels
                assert "Consensos vigentes   Puente 3   ·   Portón 3" in labels
                assert "¿Descubriste un nuevo mundo o ayudaste a crearlo?" in labels
                press(pygame.K_ESCAPE)
        labels.clear()

    monkeypatch.setattr(prototype, "World", create_world)
    monkeypatch.setattr(prototype.View, "label", capture_label)
    monkeypatch.setattr(prototype.BridgeView, "update", capture_bridge)
    monkeypatch.setattr(prototype.View, "animate_transformations", capture_other_structures)
    monkeypatch.setattr(pygame.display, "flip", check_frame)
    prototype.run()
    assert frames == 10 and not pygame.get_init()


@pytest.mark.parametrize("skip", [False, True], ids=["four-cards", "skip"])
def test_intro_navigation_starts_clock_and_music_together_and_restart_keeps_mute(monkeypatch, skip):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    clock = Clock()
    music = Mock()
    worlds = []
    pages = []
    frames_running = 0
    decisions = [(0, pygame.K_LEFT), (0, pygame.K_RETURN), (1, pygame.K_s)] if skip else [
        (0, pygame.K_RETURN), (1, pygame.K_SPACE), (2, pygame.K_LEFT), (1, pygame.K_RETURN),
        (2, pygame.K_SPACE), (3, pygame.K_RETURN),
    ]

    def create_world():
        worlds.append(World(clock=clock))
        return worlds[-1]

    def press(key):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))

    def check_intro(view, page):
        assert not worlds
        music.play.assert_not_called()
        expected, key = decisions[len(pages)]
        assert page == expected
        if pages and pages[-1] != page:
            assert view.intro_elapsed == 0
        pages.append(page)
        clock.now += 200
        if len(pages) == 1:
            press(pygame.K_m)
        press(key)

    def check_game(view, world):
        nonlocal frames_running
        frames_running += 1
        assert worlds == [world] and len(pages) == len(decisions)
        assert world.started_at == clock.now and world.time_left == DURATION
        if frames_running == 1:
            assert clock.now > DURATION
            assert music.method_calls[1:] == [call.set_volume(0.0), call.play(loops=0)]
            clock.now += 25
            press(pygame.K_r)
        elif frames_running == 2:
            assert music.method_calls[3:] == [call.stop(), call.set_volume(0.0), call.play(loops=0)]
            press(pygame.K_m)
        elif frames_running == 3:
            assert music.method_calls[6:] == [call.set_volume(0.35)]
            press(pygame.K_ESCAPE)
        else:
            pytest.fail("El bucle continuó tras salir")

    monkeypatch.setattr(pygame.mixer, "music", music)
    monkeypatch.setattr(prototype, "World", create_world)
    monkeypatch.setattr(prototype.View, "draw_menu", check_intro)
    monkeypatch.setattr(prototype.View, "draw", check_game)
    prototype.run()
    assert frames_running == 3
    assert music.method_calls[7:] == [call.stop()]


def test_production_intro_shows_the_approved_art_without_advancing_the_game(monkeypatch):
    from experiments.introduction_preview import Preview

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    pygame.font.init()
    try:
        screen = pygame.display.set_mode(prototype.WINDOW_SIZE)
        view = prototype.View(screen)
        preview = Preview()
        reference = pygame.Surface(prototype.WINDOW_SIZE)

        def pixels(surface):
            return pygame.image.tobytes(surface.subsurface(FRAME), "RGB")

        view.draw_menu(3)
        instructions = pygame.image.tobytes(screen, "RGB")
        view.intro_elapsed = preview.elapsed = 1.2
        view.draw_menu(0)
        sanctuary = pixels(screen)
        preview.draw(reference)
        assert sanctuary == pixels(reference)
        preview.handle_key(pygame.K_b)
        preview.elapsed = 1.2
        preview.draw(reference)
        assert sanctuary != pixels(reference)

        view.intro_elapsed = 0.0
        view.draw_menu(1)
        mural = pixels(screen)
        view.intro_elapsed = 3.9
        view.draw_menu(1)
        art = view.intro_cards.art
        assert pixels(screen) != mural
        assert art._bridge.supports == 3 and art._bridge.assembly == 1
        assert art._bridge is not view.bridge
        assert view.bridge.solid and view.bridge.supports == view.bridge.phase == 0
        assert view.seal.solid and view.seal.opening == 0 and not view.portal.active
        assert not view.feedback.active
        view.intro_elapsed = CONSENSUS_CYCLE
        view.draw_menu(1)
        assert pixels(screen) == mural

        view.draw_menu(2)
        comparison = art.obstacles
        assert comparison.get_at((220, 59))[:3] == BRIDGE_VOID
        assert comparison.get_at((220, 140))[:3] != BRIDGE_VOID
        assert comparison.get_at((365, 59))[:3] == CLOSED_COLOR
        assert comparison.get_at((365, 140))[:3] == PAVING
        view.draw_menu(3)
        assert pygame.image.tobytes(screen, "RGB") == instructions
        pygame.display.flip()
    finally:
        pygame.quit()


def test_obstacle_art_uses_effective_state_before_interpolation_finishes():
    screen = pygame.Surface((100, 100))
    rect = pygame.Rect(10, 10, 70, 78)
    bridge_gap = (rect.right - 4, rect.centery - 7)
    draw_lift_bridge(screen, rect, True, 0)
    assert screen.get_at(bridge_gap)[:3] == VOID
    draw_lift_bridge(screen, rect, False, 1)
    assert screen.get_at(bridge_gap)[:3] != VOID

    draw_temple_gate(screen, rect, True, 1)
    closed_center = screen.get_at(rect.center)
    base = screen.get_at((rect.left + 6, rect.centery))
    draw_temple_gate(screen, rect, False, 0)
    assert screen.get_at(rect.center) != closed_center
    assert screen.get_at((rect.left + 6, rect.centery)) == base


def test_menu_and_map_labels_fit_at_current_resolution(monkeypatch):
    pygame.font.init()
    try:
        screen = pygame.Surface(prototype.WINDOW_SIZE)
        view = prototype.View(screen)
        texts = []
        fills = []
        markers = []
        draw_rect = pygame.draw.rect

        def capture_rect(surface, color, rect, *args, **kwargs):
            if surface is screen and color == (40, 76, 73):
                fills.append(pygame.Rect(rect))
            return draw_rect(surface, color, rect, *args, **kwargs)

        def capture_label(text, position, font, color=prototype.TEXT, *, center=False, right=False):
            rect = font.render(text, True, color).get_rect()
            if center:
                rect.center = position
            elif right:
                rect.topright = position
            else:
                rect.topleft = position
            texts.append((text, rect))
            if font is view.small and text in ("+", "?", "−"):
                markers.append(rect)

        monkeypatch.setattr(pygame.draw, "rect", capture_rect)
        monkeypatch.setattr(view, "label", capture_label)
        for page in range(len(prototype.INTRO_TITLES)):
            texts.clear()
            fills.clear()
            view.draw_menu(page)
            assert all(screen.get_rect().contains(rect) for _, rect in texts)
            button, = fills
            name = "Comenzar partida" if page == 3 else "Enter / Espacio  Continuar"
            assert button.inflate(-32, -12).contains(dict(texts)[name])
            assert dict(texts)["S  Omitir introducción"].left > button.right
        assert dict(texts)["Pulsa Enter o Espacio"].top > button.bottom

        texts.clear()
        world = World(clock=Clock())
        use_object(world, MECHANISM)
        view.draw(world)
        map_text = dict(texts)
        assert len(markers) == 10
        assert all(identifier in map_text for identifier in "ABCDE")
        assert "El artesano" not in map_text
        assert map_text["D"].right < GATE.left
        gate_label, = [rect for name, rect in texts if name == "Portón" and rect.top > BOUNDS.top]
        assert map_text["Soportes"].right < gate_label.left
        assert map_text["Máquina"].bottom < BOUNDS.bottom
        assert map_text["Máquina ancestral"].top > BOUNDS.bottom
        assert "E  Revisar · disponible · señal registrada" in map_text
        assert all(not map_text["Máquina"].colliderect(marker) for marker in markers)
        assert all(not marker.colliderect(other)
                   for index, marker in enumerate(markers) for other in markers[index + 1:])

        texts.clear()
        walk(world, *npc(world, "D").position)
        world.interact()
        view.draw_dialogue(world)
        dialogue_text = dict(texts)
        assert pygame.Rect(540, 179, 179, 48).contains(dialogue_text["Bajar el puente"])
        assert pygame.Rect(728, 179, 179, 48).contains(dialogue_text["Abrir el portón"])
        panel = pygame.Rect(520, 120, *view.panel.get_size()).inflate(-20, -4)
        assert all(panel.contains(rect) for _, rect in texts)
    finally:
        pygame.font.quit()


def test_context_names_and_actions_fit_beside_discovery_notices(monkeypatch):
    pygame.font.init()
    try:
        view = prototype.View(pygame.Surface(prototype.WINDOW_SIZE))
        world = World(clock=Clock())
        use_object(world, EVIDENCE)
        evidence_notice = world.notice
        use_object(world, MECHANISM)
        machine_notice = world.notice
        texts = {}

        def measure(text, position, font, *args, right=False, **kwargs):
            rect = pygame.Rect((0, 0), font.size(text))
            if right:
                rect.topright = position
            else:
                rect.topleft = position
            texts[text] = rect

        monkeypatch.setattr(view, "label", measure)
        for target, name, action in (
            (EVIDENCE, EVIDENCE.identifier, "E  Recoger"),
            (PLAN, PLAN.identifier, "E  Recoger"),
            (INSPECTION, INSPECTION.identifier, "E  Inspeccionar"),
            (LOAD_TEST, LOAD_TEST.identifier, "E  Revisar · inspecciona los soportes primero"),
            (MECHANISM, prototype.MACHINE_NAME, "E  Revisar · bloqueada por el puente · señal registrada"),
        ):
            world.gate_solid = False
            for notice in (machine_notice, evidence_notice, "Nueva creencia por defender: abrir el portón\n"
                                                             "Tab cambia de creencia durante el diálogo."):
                texts.clear()
                world.notice = notice
                view.draw_context(world, target, None)
                assert all(view.screen.get_rect().contains(rect) for rect in texts.values())
                assert not texts[name].colliderect(texts[action])
                assert all(not texts[line].colliderect(texts[action]) for line in notice.splitlines())
                controls = next(text for text in texts if text.startswith("WASD"))
                assert not texts[controls].colliderect(texts[name])
    finally:
        pygame.font.quit()


@pytest.mark.parametrize("count", (2, 4, 5))
def test_hud_counts_extra_supports_and_reports_deferred_closure(monkeypatch, count):
    pygame.font.init()
    try:
        view = prototype.View(pygame.Surface(prototype.WINDOW_SIZE))
        world = World(clock=Clock())
        for person in world.npcs[:count]:
            person.beliefs[P1] = Belief.ACCEPT
        world.gate_solid = False
        texts = []
        monkeypatch.setattr(view, "label", lambda label, *args, **kwargs: texts.append(label))
        view.draw_hud(world)
        assert f"{count} apoyos · mín. 3" in texts
        assert ("Cierre diferido · transitable" if count == 2 else "Transitable") in texts
        assert "Bloqueado" in texts
    finally:
        pygame.font.quit()


def open_withdrawal(world, identifier, proposition):
    walk(world, *npc(world, identifier).position)
    world.interact()
    world.select_proposition(proposition)
    assert Action.WITHDRAW in world.dialogue_actions
    world.choose_action(Action.WITHDRAW)
    assert world.withdrawal_pending


def test_cancelling_withdrawal_preserves_the_dialogue_beliefs_and_consensus():
    world = World(clock=Clock())
    fragment_route(world)
    open_withdrawal(world, "A", P1)
    before = tuple(person.beliefs.copy() for person in world.npcs)
    previous_text = world.dialogue_text

    world.select_proposition(P2)
    world.choose_action(Action.WITHDRAW)
    assert world.dialogue_proposition is P1 and world.withdrawal_pending
    world.resolve_withdrawal(confirm=False)

    assert not world.withdrawal_pending and world.dialogue_npc is npc(world, "A")
    assert world.dialogue_text == previous_text
    assert tuple(person.beliefs for person in world.npcs) == before
    assert world.accepting(P1) == 3 and world.consensus(P1) and not world.gate_solid


def test_confirming_with_three_supports_changes_only_the_selected_belief():
    world = World(clock=Clock())
    fragment_route(world)
    explore_and_return(world)
    act(world, "A", Action.ANALYZE_SUPPORTS, proposition=P2)
    act(world, "D", Action.SHOW_LOAD_TEST, proposition=P2)
    act(world, "C", Action.ASK_SUPPORT, proposition=P2)
    open_withdrawal(world, "A", P2)
    before = tuple(person.beliefs.copy() for person in world.npcs)
    assert world.accepting(P2) == 3 and not world.bridge_solid

    world.resolve_withdrawal(confirm=True)

    before[0][P2] = Belief.UNKNOWN
    assert tuple(person.beliefs for person in world.npcs) == before
    assert world.accepting(P2) == 2 and not world.consensus(P2) and world.bridge_solid
    assert world.consensus(P1) and not world.gate_solid
    assert Action.WITHDRAW not in world.dialogue_actions


@pytest.mark.parametrize("extra", [False, True], ids=["four-supports", "five-supports"])
def test_confirming_with_more_than_three_supports_keeps_consensus(extra):
    world = World(clock=Clock())
    use_object(world, MECHANISM)
    fragment_route(world)
    act(world, "D", Action.SHOW_DEMONSTRATION)
    if extra:
        act(world, "C", Action.ASK_SUPPORT)
    initial = 5 if extra else 4
    open_withdrawal(world, "A", P1)
    assert world.accepting(P1) == initial

    world.resolve_withdrawal(confirm=True)

    assert world.accepting(P1) == initial - 1
    assert world.consensus(P1) and not world.gate_solid and not world.mechanism_available


def test_clock_runs_during_confirmation_and_expiry_or_restart_clears_it():
    clock = Clock()
    world = World(clock=clock)
    fragment_route(world)
    open_withdrawal(world, "A", P1)
    clock.now = world.started_at + DURATION - 1
    world.update((1, 0), 1)
    assert world.withdrawal_pending and world.time_left == 1
    clock.now += 1
    world.resolve_withdrawal(confirm=True)
    assert world.result is Result.LOST and not world.withdrawal_pending
    assert npc(world, "A").beliefs[P1] is Belief.ACCEPT

    world.reset()
    fragment_route(world)
    open_withdrawal(world, "A", P1)
    world.reset()
    world.resolve_withdrawal(confirm=True)
    assert not world.withdrawal_pending and world.dialogue_npc is None
    assert world.accepting(P1) == 0 and world.time_left == DURATION


def test_game_loop_escape_cancels_and_enter_confirms_withdrawal(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    world = World(clock=Clock())
    fragment_route(world)
    walk(world, *npc(world, "A").position)
    frames = 0

    def press(*keys):
        for key in keys:
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))

    def check_menu(view, page):
        press(pygame.K_s)

    def check_game(view, current):
        nonlocal frames
        frames += 1
        assert frames <= 5 and current is world
        if frames == 1:
            press(pygame.K_e, pygame.K_3)
        elif frames == 2:
            assert world.withdrawal_pending and world.accepting(P1) == 3
            press(pygame.K_TAB, pygame.K_ESCAPE)
        elif frames == 3:
            assert not world.withdrawal_pending and world.accepting(P1) == 3
            assert world.dialogue_proposition is P1 and world.dialogue_npc is npc(world, "A")
            press(pygame.K_3)
        elif frames == 4:
            assert world.withdrawal_pending
            press(pygame.K_RETURN)
        else:
            assert not world.withdrawal_pending and world.accepting(P1) == 2 and world.gate_solid
            press(pygame.K_ESCAPE, pygame.K_ESCAPE)

    monkeypatch.setattr(prototype, "World", lambda: world)
    monkeypatch.setattr(prototype.View, "draw_menu", check_menu)
    monkeypatch.setattr(prototype.View, "draw", check_game)
    prototype.run()
    assert frames == 5
