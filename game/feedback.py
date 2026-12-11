from dataclasses import dataclass
from math import cos, sin, tau

import pygame

from game.beliefs import Proposition
from game.ruins import CLUE_COLOR, OPEN_COLOR, drawbridge_symbol, screen_rect, seal_symbol
from game.sound import SoundFeedback
from game.world import BOUNDS, BRIDGE, EVIDENCE, GATE, MECHANISM, FeedbackEvent, FeedbackKind


SUPPORT_COLOR = (74, 222, 128)
LOSS_COLOR = (240, 82, 96)
SUPPORT_KINDS = (FeedbackKind.SUPPORT, FeedbackKind.LOST_SUPPORT)
CONSENSUS_KINDS = (FeedbackKind.CONSENSUS, FeedbackKind.LOST_CONSENSUS)
COLORS = {
    FeedbackKind.SUPPORT: SUPPORT_COLOR, FeedbackKind.CONSENSUS: OPEN_COLOR,
    FeedbackKind.DISCOVERY: CLUE_COLOR, FeedbackKind.LOST_SUPPORT: LOSS_COLOR,
    FeedbackKind.LOST_CONSENSUS: LOSS_COLOR,
}
DURATIONS = {
    FeedbackKind.SUPPORT: 0.8, FeedbackKind.LOST_SUPPORT: 0.8, FeedbackKind.DISCOVERY: 1.05,
    FeedbackKind.CONSENSUS: 1.5, FeedbackKind.LOST_CONSENSUS: 1.5,
}
PULSES = {
    FeedbackKind.SUPPORT: 63, FeedbackKind.LOST_SUPPORT: 65,
    FeedbackKind.CONSENSUS: 104, FeedbackKind.LOST_CONSENSUS: 76,
}
SYMBOLS = {Proposition.P1: drawbridge_symbol, Proposition.P2: seal_symbol}


@dataclass(frozen=True)
class Effect:
    event: FeedbackEvent
    age: float = 0.0

    @property
    def progress(self) -> float:
        return self.age / DURATIONS[self.event.kind]

    @property
    def intensity(self) -> float:
        u = self.progress
        return (1 - u * u * (3 - 2 * u)) * min(1.0, 0.45 + self.age / 0.13)

    @property
    def color(self):
        return COLORS[self.event.kind]


class Feedback:
    def __init__(self, size, font):
        self.font = font
        self.sound = SoundFeedback()
        self.active: list[Effect] = []
        self._layer = pygame.Surface(size, pygame.SRCALPHA)
        self._count_halo = pygame.Surface((198, 21), pygame.SRCALPHA)

    def reset(self) -> None:
        self.active.clear()
        self.sound.stop()

    def update(self, events: tuple[FeedbackEvent, ...], dt: float) -> None:
        self.active = [Effect(effect.event, effect.age + dt) for effect in self.active
                       if effect.age + dt < DURATIONS[effect.event.kind]]
        for event in events:
            if event.kind in CONSENSUS_KINDS:
                self.active = [effect for effect in self.active if not (
                    effect.event.kind in CONSENSUS_KINDS and effect.event.proposition is event.proposition
                )]
            if event.kind in DURATIONS:
                self.active.append(Effect(event))
        self.sound.play(events)

    def consensus_notice(self) -> Effect | None:
        return next((effect for effect in reversed(self.active) if effect.event.kind in CONSENSUS_KINDS), None)

    def draw_edges(self, screen) -> None:
        pulse = max((effect for effect in self.active if effect.event.kind in PULSES),
                    key=lambda effect: PULSES[effect.event.kind] * effect.intensity, default=None)
        if pulse is None:
            return
        self._layer.fill((0, 0, 0, 0))
        peak = PULSES[pulse.event.kind] * pulse.intensity
        border = self._layer.get_rect()
        for inset in range(0, 45, 3):
            alpha = round(peak * (1 - inset / 45) ** 2)
            pygame.draw.rect(self._layer, (*pulse.color, alpha), border.inflate(-2 * inset, -2 * inset), width=3)
        screen.blit(self._layer, (0, 0))

    def draw_world(self, screen) -> None:
        if not self.active:
            return
        self._layer.fill((0, 0, 0, 0))
        for effect in self.active:
            event = effect.event
            x, y = event.position
            strength = effect.intensity
            if event.kind is FeedbackKind.CONSENSUS:
                box = GATE if event.proposition is Proposition.P1 else BRIDGE
                outline = screen_rect(box).inflate(10, 10)
                pygame.draw.rect(self._layer, (*effect.color, round(140 * strength)), outline, 3, border_radius=6)
            elif event.kind in (*SUPPORT_KINDS, FeedbackKind.DISCOVERY):
                halo = round(19 + 15 * effect.progress)
                pygame.draw.circle(self._layer, (*effect.color, round(36 * strength)), (x, y), halo)
                pygame.draw.circle(self._layer, (*effect.color, round(140 * strength)), (x, y), halo, width=2)
                if event.kind is FeedbackKind.SUPPORT:
                    radius = halo + 5
                    for index in range(6):
                        angle = tau * index / 6 + effect.progress * 0.35
                        center = (x + radius * cos(angle), y + radius * sin(angle))
                        pygame.draw.circle(self._layer, (*effect.color, round(190 * strength)), center, 2)
                message = event.name if event.kind is FeedbackKind.DISCOVERY else self._support_text(event)
                offset = self.font.get_height() + 7 if event.proposition is Proposition.P2 else 0
                center = (x, y - 28 - offset - round(13 * effect.progress))
                if event.kind is FeedbackKind.DISCOVERY and event.position == EVIDENCE.position:
                    center = (x, y + 27)
                elif event.kind is FeedbackKind.DISCOVERY and event.position == MECHANISM.position:
                    center = (x, y + 53)
                self._draw_badge(self._layer, message, center, effect, map_limits=screen_rect(BOUNDS))
        bounds = screen_rect(BOUNDS)
        screen.blit(self._layer, bounds.topleft, area=bounds)

    def draw_counter(self, screen, proposition, position) -> None:
        effect = next((item for item in reversed(self.active) if item.event.proposition is proposition), None)
        if effect is not None:
            self._count_halo.fill((*effect.color, round(78 * effect.intensity)))
            screen.blit(self._count_halo, position)

    def draw_dialogue_badge(self, screen, npc_position, topic, left, y) -> None:
        effects = [effect for effect in self.active if effect.event.kind in SUPPORT_KINDS
                   and effect.event.position == npc_position]
        effect = max(reversed(effects), key=lambda item: item.event.proposition is topic, default=None)
        if effect is not None:
            self._draw_badge(screen, self._support_text(effect.event), (left, y), effect, map_limits=None)

    @staticmethod
    def _support_text(event: FeedbackEvent) -> str:
        return "+1 apoyo" if event.kind is FeedbackKind.SUPPORT else "−1 apoyo"

    def _draw_badge(self, surface, message, center, effect, *, map_limits) -> None:
        text = self.font.render(message, True, effect.color)
        text.set_alpha(round(255 * (1 - effect.progress ** 3)))
        proposition = effect.event.proposition
        icon_width = 23 if proposition is not None else 0
        rect = pygame.Rect(0, 0, text.get_width() + icon_width + 12, text.get_height() + 6)
        rect.center = center
        if map_limits is not None:
            rect.clamp_ip(map_limits.inflate(-8, -8))
            pygame.draw.rect(surface, (20, 19, 28, round(215 * effect.intensity)), rect, border_radius=4)
        else:
            pygame.draw.rect(surface, (31, 34, 43), rect, border_radius=4)
        if proposition is not None:
            color = effect.color if map_limits is None else (*effect.color, round(245 * effect.intensity))
            SYMBOLS[proposition](surface, color, (rect.left + 13, rect.centery))
        surface.blit(text, (rect.left + icon_width + 6, rect.top + 3))
