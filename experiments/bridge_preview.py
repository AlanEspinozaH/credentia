"""Ejecutar desde la raíz con python -m experiments.bridge_preview."""

import pygame

from game.beliefs import Belief, Proposition
from game.bridge import BLOCKED, DEFERRED, OPEN, SELECTED_VARIANT, VARIANT_NAMES, BridgeView
from game.display import GameDisplay
from game.world import GATE, World


SIZE = (960, 540)
GATE_RECT = pygame.Rect(GATE.left, GATE.top, GATE.right - GATE.left, GATE.bottom - GATE.top)
DETAIL = pygame.Rect(398, 204, 164, 168)
BACKGROUND = (19, 21, 31)
PANEL = (25, 28, 41)
LINE = (67, 74, 91)
TEXT = (232, 229, 220)
MUTED = (174, 182, 194)


class Preview:
    def __init__(self):
        self.world = World(clock=lambda: 0.0)
        self.bridge = BridgeView(GATE_RECT)
        self.small = pygame.font.Font(None, 21)
        self.medium = pygame.font.Font(None, 26)
        self.title = pygame.font.Font(None, 42)
        self.samples = tuple(pygame.transform.scale_by(brick, 3) for brick in self.bridge.bricks)
        self.reset()

    def reset(self) -> None:
        self.world.reset()
        self.world.player.x, self.world.player.y = (GATE.left - 19, GATE.center[1])
        self.bridge.reset()
        self.paused = False

    def set_supports(self, count: int) -> None:
        # Drive only the preview's isolated world, then let its existing rules resolve GATE.
        for index, npc in enumerate(self.world.npcs):
            npc.beliefs[Proposition.P1] = Belief.ACCEPT if index < count else Belief.UNKNOWN

    def toggle_occupancy(self) -> None:
        if self.world.player.box.overlaps(GATE):
            self.world.player.x = GATE.left - 19
        elif not self.world.gate_solid:
            self.world.player.x = GATE.center[0]

    def update(self, dt: float) -> None:
        self.world.update((0, 0), 0)
        self.bridge.update(0 if self.paused else dt, self.world.accepting(Proposition.P1), self.world.gate_solid)

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND)
        pygame.draw.rect(screen, (29, 33, 46), (20, 133, 920, 319), border_radius=4)
        pygame.draw.line(screen, LINE, (20, 102), (939, 102))
        pygame.draw.line(screen, LINE, (20, 468), (939, 468))
        for edge, sign in ((GATE_RECT.left, -1), (GATE_RECT.right, 1)):
            for offset in (0, 8, 16):
                x = edge + offset * sign - (sign == 1)
                pygame.draw.line(screen, (35 + offset, 39 + offset, 53 + offset), (x, 188), (x, 395))
        for y, height in ((188, GATE_RECT.top - 188), (GATE_RECT.bottom, 396 - GATE_RECT.bottom)):
            pygame.draw.rect(screen, (40, 45, 61), (GATE_RECT.left, y, GATE_RECT.width, height))
            pygame.draw.line(screen, LINE, (GATE_RECT.centerx, y), (GATE_RECT.centerx, y + height))

        self.bridge.draw(screen)
        player = self.world.player
        marker = (round(player.x), round(player.y))
        pygame.draw.circle(screen, BACKGROUND, marker, 7)
        pygame.draw.circle(screen, TEXT, marker, 5, 1)
        pygame.draw.circle(screen, TEXT, marker, 2)

        enlarged = pygame.transform.scale_by(screen.subsurface(DETAIL), 2)
        screen.blit(enlarged, (608, 114))
        pygame.draw.rect(screen, LINE, (608, 114, *enlarged.get_size()), width=1, border_radius=3)

        self.label(screen, "Puente del Olvido", (20, 21), self.title)
        self.label(screen, "Prueba de material y movimiento", (20, 65), self.medium, MUTED)
        for index in range(3):
            color = OPEN if index < self.bridge.supports else LINE
            pygame.draw.rect(screen, color, (633 + index * 16, 33, 12, 5), border_radius=2)
        self.label(screen, f"{self.bridge.supports} apoyos · mínimo 3", (691, 26), self.medium)
        if self.bridge.solid:
            status, color = "Bloqueado", BLOCKED
        elif self.bridge.deferred:
            status, color = "Cierre diferido · transitable", DEFERRED
        else:
            status, color = "Transitable", OPEN
        self.label(screen, status, (690, 62), self.medium, color)
        self.label(screen, f"Órbita {self.bridge.orbit_period:g} s/vuelta · {self.bridge.orbit_speed:.3f} rad/s",
                   (690, 83), self.small, MUTED)

        pygame.draw.rect(screen, PANEL, (20, 116, 312, 336), border_radius=4)
        pygame.draw.rect(screen, LINE, (20, 116, 312, 336), width=1, border_radius=4)
        self.label(screen, "Ladrillos de piedra", (38, 132), self.medium)
        self.label(screen, "1×", (62, 168), self.small, MUTED)
        self.label(screen, "3×", (184, 168), self.small, MUTED)
        for index, name in enumerate(VARIANT_NAMES):
            y = 204 + index * 77
            selected = index == SELECTED_VARIANT
            if selected:
                pygame.draw.rect(screen, (33, 49, 55), (32, y - 11, 288, 74), border_radius=4)
            self.label(screen, f"{'ABC'[index]}  {name}", (43, y - 5), self.small, OPEN if selected else TEXT)
            if selected:
                self.label(screen, "Provisional", (225, y - 5), self.small, OPEN)
            screen.blit(self.bridge.bricks[index], (55, y + 28))
            screen.blit(self.samples[index], (143, y + 13))

        self.label(screen, "Escena lógica · 1×", (380, 135), self.medium, MUTED)
        self.label(screen, "GATE · 36 × 88", (389, 422), self.small, MUTED)
        self.label(screen, "Detalle · 2×", (608, 451), self.small, MUTED)
        self.label(screen, "0–5  Apoyos     Espacio  Ocupar / despejar     P  Pausar     R  Reiniciar     Esc  Salir",
                   (20, 484), self.small, TEXT)
        status = "Animación en pausa" if self.paused else "El círculo marca la ocupación del paso"
        hint = f"Flechas arriba / abajo  Cambiar período en 1 s     ·     {status}"
        self.label(screen, hint, (20, 513), self.small, MUTED)

    @staticmethod
    def label(screen, message, position, font, color=TEXT) -> None:
        screen.blit(font.render(message, True, color), position)


def run() -> None:
    pygame.display.init()
    pygame.font.init()
    try:
        pygame.display.set_caption("Credentia · E07-D1")
        display = GameDisplay(SIZE)
        preview = Preview()
        clock = pygame.time.Clock()
        while True:
            dt = clock.tick(60) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    return
                if event.type != pygame.KEYDOWN:
                    continue
                if pygame.K_0 <= event.key <= pygame.K_5:
                    preview.set_supports(event.key - pygame.K_0)
                    preview.update(0)
                elif event.key == pygame.K_SPACE:
                    preview.toggle_occupancy()
                    preview.update(0)
                elif event.key == pygame.K_p:
                    preview.paused = not preview.paused
                elif event.key == pygame.K_r:
                    preview.reset()
                elif event.key in (pygame.K_UP, pygame.K_DOWN):
                    preview.bridge.adjust_orbit_period(1 if event.key == pygame.K_UP else -1)
            preview.update(dt)
            preview.draw(display.scene)
            display.present()
    finally:
        pygame.quit()


if __name__ == "__main__":
    run()
