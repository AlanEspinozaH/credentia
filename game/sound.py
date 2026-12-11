from array import array
from math import exp, sin, tau
from pathlib import Path

import pygame

from game.world import FeedbackEvent, FeedbackKind, Result, World


MUSIC_PATH = Path(__file__).resolve().parent / "assets" / "audio" / "audio-credentia.mp3"
MUSIC_VOLUME = 0.35
VICTORY_FADE_SECONDS = 1.5

# Inicio, frecuencia y duración de cada nota, en segundos y Hz.
CUES = {
    FeedbackKind.SUPPORT: (0.52, ((0, 659.25, 0.32), (0.14, 880.00, 0.38))),
    FeedbackKind.CONSENSUS: (1.22, ((0, 392.00, 0.57), (0.19, 523.25, 0.60),
                                  (0.39, 659.25, 0.65), (0.62, 783.99, 0.60))),
    FeedbackKind.DISCOVERY: (0.45, ((0, 987.77, 0.45), (0.05, 1318.51, 0.36))),
    FeedbackKind.LOST_SUPPORT: (0.51, ((0, 440.00, 0.31), (0.16, 329.63, 0.35))),
    FeedbackKind.VICTORY: (1.28, ((0, 523.25, 0.88), (0.18, 659.25, 0.90), (0.38, 1046.50, 0.90))),
}
SOUND_PRIORITY = {
    FeedbackKind.SUPPORT: 1, FeedbackKind.DISCOVERY: 2, FeedbackKind.LOST_SUPPORT: 3,
    FeedbackKind.CONSENSUS: 4, FeedbackKind.VICTORY: 5,
}


def synthesize(rate, channels, duration, notes):
    samples = [0.0] * round(rate * duration)
    for start, frequency, length in notes:
        omega = tau * frequency
        offset = round(start * rate)
        note_samples = round(length * rate)
        for index in range(min(note_samples, len(samples) - offset)):
            time = index / rate
            tail = (note_samples - 1 - index) / rate
            envelope = min(1, time / 0.018, tail / 0.11) * exp(-3.8 * time)
            phase = omega * time
            tone = sin(phase) + 0.28 * sin(2.01 * phase) + 0.12 * sin(3.02 * phase)
            samples[offset + index] += envelope * tone

    pcm = array("h")
    for sample in samples:
        value = round(6500 * sample)
        pcm.extend((max(-32768, min(32767, value)),) * channels)
    return pcm.tobytes()


class SoundFeedback:
    def __init__(self):
        self.muted = False
        self._music_loaded = False
        self._music_playing = False
        self._music_gain = 1.0
        self._channel: pygame.mixer.Channel | None = None
        self._sounds = {}
        settings = pygame.mixer.get_init()
        if settings is None:
            return
        try:
            pygame.mixer.music.load(MUSIC_PATH)
            self._music_loaded = True
        except (OSError, pygame.error):
            pass
        rate, sample_format, channels = settings
        if sample_format != -16:
            return
        try:
            self._sounds = {
                kind: pygame.mixer.Sound(buffer=synthesize(rate, channels, duration, notes))
                for kind, (duration, notes) in CUES.items()
            }
            self._channel = pygame.mixer.Channel(0)
        except pygame.error:
            self._sounds.clear()

    @property
    def status(self) -> str:
        if self._channel is None and not self._music_loaded:
            return "M  Sin audio"
        return "M  Audio silenciado" if self.muted else "M  Audio activo"

    def toggle(self) -> None:
        self.muted = not self.muted
        if self.muted:
            self._stop_effect()
        if self._music_playing:
            self._apply_music_volume()

    def stop(self) -> None:
        self._stop_effect()
        self.stop_music()

    def _stop_effect(self) -> None:
        if self._channel is not None:
            try:
                self._channel.stop()
            except pygame.error:
                self._channel = None

    def start_music(self) -> None:
        if not self._music_loaded:
            return
        self._music_gain = 1.0
        try:
            pygame.mixer.music.set_volume(0.0 if self.muted else MUSIC_VOLUME)
            pygame.mixer.music.play(loops=0)
            self._music_playing = True
        except pygame.error:
            self.stop_music()
            self._music_loaded = False

    def update_music(self, world: World) -> None:
        if not self._music_playing:
            return
        if world.result is Result.LOST:
            self.stop_music()
        elif world.result is Result.WON and world.finished_at is not None:
            elapsed = world.clock() - world.finished_at
            if elapsed >= VICTORY_FADE_SECONDS:
                self.stop_music()
            else:
                self._music_gain = 1.0 - elapsed / VICTORY_FADE_SECONDS
                self._apply_music_volume()

    def _apply_music_volume(self) -> None:
        # El flujo sigue avanzando en silencio a la vez que el reloj de la partida.
        try:
            pygame.mixer.music.set_volume(0.0 if self.muted else MUSIC_VOLUME * self._music_gain)
        except pygame.error:
            self.stop_music()
            self._music_loaded = False

    def stop_music(self) -> None:
        if self._music_playing:
            self._music_playing = False
            try:
                pygame.mixer.music.stop()
            except pygame.error:
                self._music_loaded = False

    def play(self, events: tuple[FeedbackEvent, ...]) -> None:
        if self.muted or self._channel is None:
            return
        kind = max((event.kind for event in events if event.kind in self._sounds), key=SOUND_PRIORITY.get, default=None)
        if kind is None:
            return
        try:
            self._channel.play(self._sounds[kind])
        except pygame.error:
            self._channel = None
