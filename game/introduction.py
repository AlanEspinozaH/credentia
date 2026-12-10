"""Composición de las fichas narrativas de Credentia."""

import pygame

from game.introduction_art import IntroductionArt
from game.ruins import BACKGROUND, CLOSED_COLOR, CLUE_COLOR, OPEN_COLOR, TEXT, VOID, WALL, eased


TITLES = ("El despertar", "La ley de las tres creencias", "Dos obstáculos", "Cómo intervenir")
FRAME = pygame.Rect(32, 72, 896, 384)
ART_BOX = (515, 110, 360, 320)
STORIES = (
    "Despiertas entre ruinas suspendidas sobre el vacío. Un extraño portal parece ser tu única salida.",
    "Cuando tres habitantes creen en lo mismo, la realidad se transforma. Explora y conversa con ellos para conseguir su apoyo.",
    "Primero baja el Puente del Olvido para llegar al templo. Después abre el Sello de las Certezas para continuar hacia el Portal del Velo.",
)


def _paragraph(surface, value, font, x, y, width, color):
    line = ""
    for word in value.split():
        trial = f"{line} {word}".strip()
        if line and font.size(trial)[0] > width:
            surface.blit(font.render(line, True, color), (x, y))
            y += font.get_linesize() + 6
            line = word
        else:
            line = trial
    surface.blit(font.render(line, True, color), (x, y))
    return y + font.get_linesize()


def _caption(surface, title, center, color, font):
    text = font.render(title, True, color)
    surface.blit(text, text.get_rect(center=center))


class IntroductionCards:
    def __init__(self):
        self.art = IntroductionArt()
        self._art_frame = pygame.Surface(FRAME.size)
        title = pygame.font.SysFont("georgia", 40)
        prose = pygame.font.SysFont("georgia", 19)
        small = pygame.font.Font(None, 22)
        mini = pygame.font.Font(None, 18)
        shade = pygame.Surface(FRAME.size, pygame.SRCALPHA)
        for x in range(409):
            progress = max(0.0, (x - 224) / 185)
            alpha = round(247 * (1 - eased(progress)))
            pygame.draw.line(shade, (18, 18, 31, alpha), (x, 0), (x, FRAME.height - 1))
        pygame.draw.rect(shade, (105, 89, 108), shade.get_rect(), width=1)
        overlays = []
        for page, story in enumerate(STORIES):
            overlay = shade.copy()
            title_y = 57 if page == 1 else 77
            end = _paragraph(overlay, TITLES[page], title, 23, title_y, 314, TEXT)
            pygame.draw.line(overlay, (152, 114, 78), (25, end + 13), (82, end + 13))
            end = _paragraph(overlay, story, prose, 24, end + 37, 269, (218, 210, 209))
            if page == 1:
                overlay.blit(small.render("«Tres personas hacen un tigre»", True, CLUE_COLOR), (24, end + 24))
            elif page == 2:
                for x, name in ((441, "Puente del Olvido"), (729, "Sello de las Certezas")):
                    _caption(overlay, name, (x, 31), TEXT, prose)
                    _caption(overlay, "Bloqueado", (x, 187), CLOSED_COLOR, mini)
                    _caption(overlay, "Transitable", (x, 349), OPEN_COLOR, mini)
            overlays.append(overlay)
        self._overlays = tuple(overlays)

    def draw(self, screen, page, elapsed, *, wake=None):
        painting = self.art.render(page, elapsed, wake=wake)
        pygame.transform.scale(painting, FRAME.size, self._art_frame)
        screen.blit(self._art_frame, FRAME)
        screen.blit(self._overlays[page], FRAME)


def draw_dialogue_card(screen):
    pygame.draw.rect(screen, VOID, ART_BOX, border_radius=8)
    pygame.draw.rect(screen, WALL, ART_BOX, width=1, border_radius=8)
    pygame.draw.rect(screen, BACKGROUND, (534, 143, 322, 231), border_radius=8)
    pygame.draw.rect(screen, WALL, (534, 143, 322, 231), width=1, border_radius=8)
    pygame.draw.rect(screen, (42, 43, 53), (550, 193, 143, 51), border_radius=5)
    pygame.draw.rect(screen, TEXT, (550, 193, 143, 51), width=2, border_radius=5)
    pygame.draw.rect(screen, WALL, (701, 193, 140, 51), width=1, border_radius=5)
