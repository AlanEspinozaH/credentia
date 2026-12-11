"""Exploración E07-F1. Ejecutar con python -m experiments.introduction_preview."""

import argparse
from pathlib import Path

import pygame

from experiments.introduction_art import fault_plate
from game.introduction import IntroductionCards
from game.introduction_art import CONSENSUS_CYCLE
from game.ruins import BACKGROUND, MUTED, OPEN_COLOR, TEXT


SIZE = (960, 540)
WAKE_NAMES = ("A · Santuario distante", "B · La falla suspendida")


class Preview:
    def __init__(self):
        self.cards = IntroductionCards()
        self._fault = None
        self.page = 0
        self.variant = 0
        self.elapsed = 0.0
        self.paused = False
        self._prose = pygame.font.SysFont("georgia", 19)
        self._small = pygame.font.Font(None, 22)

    def go_to(self, page, variant=None):
        self.page = page
        if variant is not None:
            self.variant = variant
        self.elapsed = 0.0

    def update(self, dt):
        if not self.paused:
            self.elapsed += dt

    def handle_key(self, key):
        if pygame.K_1 <= key <= pygame.K_3:
            self.go_to(key - pygame.K_1)
        elif key in (pygame.K_a, pygame.K_b):
            self.go_to(0, int(key == pygame.K_b))
        elif key == pygame.K_SPACE:
            self.paused = not self.paused
        elif key in (pygame.K_LEFT, pygame.K_RIGHT):
            self.paused = True
            period = CONSENSUS_CYCLE if self.page == 1 else 10.0
            self.elapsed = (self.elapsed + (.4 if key == pygame.K_RIGHT else -.4)) % period
        elif key == pygame.K_r:
            self.elapsed = 0.0

    def draw(self, screen):
        screen.fill(BACKGROUND)
        wake = None
        if self.page == 0 and self.variant == 1:
            if self._fault is None:
                self._fault = fault_plate()
            wake = self._fault
        self.cards.draw(screen, self.page, self.elapsed, wake=wake)

        screen.blit(self._prose.render("Credentia · El umbral de las certezas", True, TEXT), (32, 25))
        label = WAKE_NAMES[self.variant] if self.page == 0 else f"Ficha {self.page + 1} de 3"
        tag = self._small.render(label, True, MUTED)
        screen.blit(tag, tag.get_rect(topright=(928, 30)))

        controls = "1–3 Fichas     A/B Despertar     Espacio Pausa     Izq/Der Tiempo     R Reiniciar     Esc Salir"
        screen.blit(self._small.render(controls, True, MUTED), (32, 481))
        if self.page == 1:
            timing = f"{self.elapsed % CONSENSUS_CYCLE:04.1f} s"
            if self.paused:
                timing += " · Pausa"
            stamp = self._small.render(timing, True, OPEN_COLOR)
            screen.blit(stamp, stamp.get_rect(topright=(928, 483)))


def capture(screen, preview, directory):
    directory.mkdir(parents=True, exist_ok=True)
    shots = (
        ("01-despertar-santuario", 0, 0, 1.2),
        ("02-despertar-falla", 0, 1, 1.2),
        ("03-mural-en-reposo", 1, 0, 0.0),
        ("04-mural-primer-apoyo", 1, 0, .68),
        ("05-mural-segundo-apoyo", 1, 0, 1.32),
        ("06-mural-convergencia", 1, 0, 2.0),
        ("07-mural-materializado", 1, 0, 3.9),
        ("08-dos-obstaculos", 2, 0, 0.0),
    )
    contact = pygame.Surface((960, 1080))
    for index, (name, page, variant, elapsed) in enumerate(shots):
        preview.go_to(page, variant)
        preview.elapsed = elapsed
        preview.draw(screen)
        pygame.image.save(screen, directory / f"{name}.png")
        contact.blit(pygame.transform.smoothscale(screen, (480, 270)), (480 * (index % 2), 270 * (index // 2)))
    pygame.image.save(contact, directory / "contacto.png")


def run(capture_directory=None):
    pygame.display.init()
    pygame.font.init()
    try:
        screen = pygame.display.set_mode(SIZE)
        pygame.display.set_caption("Credentia · Exploración narrativa E07-F1")
        preview = Preview()
        if capture_directory is not None:
            capture(screen, preview, capture_directory)
            return
        clock = pygame.time.Clock()
        while True:
            dt = clock.tick(60) / 1000
            preview.update(dt)
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    return
                if event.type == pygame.KEYDOWN:
                    preview.handle_key(event.key)
            preview.draw(screen)
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Exploración artística de las tres primeras fichas.")
    parser.add_argument("--capture", type=Path, metavar="CARPETA", help="Guardar ocho fotogramas y la hoja de contacto.")
    run(parser.parse_args().capture)
