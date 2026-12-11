"""Ilustraciones procedurales de la introducción narrativa."""

from math import cos, pi, sin, sqrt
from random import Random

import pygame

from game.bridge import ASSEMBLY_DURATION, BridgeView
from game.characters import CharacterSprites, Facing, TravelAnimation
from game.ruins import OPEN_COLOR, diamond, eased
from game.seal import OPEN_SECONDS, SealView


ART_SIZE = (448, 192)
MINIATURE_SIZE = (192, 164)
CONSENSUS_CYCLE = 7.2
SUPPORT_TIMES = (0.4, 1.04, 1.68)
WARM = (210, 170, 112)


def tint(color, step):
    return tuple(max(0, min(255, value + step)) for value in color)


def mix(start, end, u):
    return tuple(round(a + (b - a) * u) for a, b in zip(start, end))


def sky(seed, light, mist):
    """Bandas de niebla con grano ordenado y brillo localizado."""
    rng = Random(seed)
    w, h = ART_SIZE
    sky = pygame.Surface(ART_SIZE)
    cx, cy = light
    for y in range(h):
        violet = mix((12, 14, 32), mist, (y / h) ** 1.55)
        for x in range(w):
            cloud = max(0, 1 - ((x - cx) / 245) ** 2 - ((y - cy) / 111) ** 2)
            ribbon = 0.5 + 0.5 * sin(y / 7 + cos(x / 63) * 2)
            dither = ((0, 2), (3, 1))[y % 2][x % 2] - 1
            sky.set_at((x, y), tint(violet, round(14 * cloud + 6 * ribbon * cloud) + dither))
    for _ in range(155):
        x, y = rng.randrange(w), rng.randrange(146)
        color = tint(sky.get_at((x, y))[:3], rng.choice((12, 19, 31, 48, 78)))
        sky.set_at((x, y), color)
    for x, y in ((204, 21), (287, 42), (406, 24), (380, 102)):
        pygame.draw.line(sky, (104, 118, 155), (x - 2, y), (x + 2, y))
        pygame.draw.line(sky, (128, 143, 168), (x, y - 2), (x, y + 2))
        sky.set_at((x, y), (201, 193, 182))
    return sky


def moon(surface, center, radius, color, phase):
    cx, cy = center
    haze = pygame.Surface((radius * 3, radius * 3), pygame.SRCALPHA)
    for extra, alpha in ((radius // 3, 10), (radius // 5, 18), (radius // 10, 25)):
        pygame.draw.circle(haze, (*color, alpha), haze.get_rect().center, radius + extra)
    surface.blit(haze, haze.get_rect(center=center))
    for j in range(-radius, radius + 1):
        for i in range(-radius, radius + 1):
            x, y = i / radius, j / radius
            n = 1 - x * x - y * y
            if n >= 0:
                relief = sin(i * .23 + cos(j * .21)) * sin(j * .37 - i * .11)
                diffuse = max(0, -.72 * x - .3 * y + phase * sqrt(n))
                pixel = mix((34, 37, 61), color, min(1, diffuse))
                surface.set_at((cx + i, cy + j), tint(pixel, round(6 * relief * diffuse)))


def island(surface, rim, depth, color, seed):
    """Caras rocosas facetadas bajo un borde irregular pintado a mano."""
    rng = Random(seed)
    cx = sum(x for x, _ in rim) / len(rim)
    edge = [(round(cx + (x - cx) * rng.uniform(.56, .88)), y + round(depth * rng.uniform(.28, .63)))
            for x, y in rim]
    foot = [(round(cx + (x - cx) * rng.uniform(.37, .68)), y + round(depth * rng.uniform(.69, 1.18)))
            for x, y in edge]
    pygame.draw.polygon(surface, tint(color, -34), (*rim, *reversed(foot)))
    for i, a in enumerate(rim):
        j = (i + 1) % len(rim)
        b, c, d = rim[j], edge[j], edge[i]
        side = tint(color, rng.randint(-30, -10))
        pygame.draw.polygon(surface, tint(side, -11), (d, c, foot[j], foot[i]))
        pygame.draw.polygon(surface, side, (a, b, c, d))
        pygame.draw.polygon(surface, tint(side, -8), (a, c, d))
        if abs(b[0] - a[0]) > 9 and depth > 15:
            for level in (.26, .49, .74):
                p, q = mix(a, d, level), mix(b, c, level)
                beginning, end = rng.uniform(.05, .22), rng.uniform(.59, .94)
                start = mix(p, q, beginning)
                seam = mix(p, q, end)
                pygame.draw.line(surface, tint(side, 8), start, seam)
                pygame.draw.line(surface, tint(side, -12), (start[0], start[1] + 1), (seam[0], seam[1] + 1))
        for _ in range(max(1, round(abs(b[0] - a[0]) / 7))):
            u = rng.uniform(.08, .93)
            p, q = mix(a, b, u), mix(d, c, u)
            pygame.draw.line(surface, tint(side, rng.choice((-12, -6, 6, 12))), p, mix(q, p, rng.random() * .72))

    top = tint(color, 10)
    area = pygame.Rect(0, 0, *ART_SIZE).clip(pygame.draw.polygon(surface, top, rim))
    if area.width and area.height:
        texture = pygame.Surface(area.size, pygame.SRCALPHA)
        pygame.draw.polygon(texture, top, [(x - area.x, y - area.y) for x, y in rim])
        for _ in range(area.width * area.height // 15):
            x, y = rng.randrange(area.width), rng.randrange(area.height)
            if texture.get_at((x, y)).a:
                texture.set_at((x, y), tint(top, rng.choice((-12, -8, -4, 4, 8, 13))))
        surface.blit(texture, area)
    pygame.draw.lines(surface, tint(color, 22), True, rim)
    for a, b in zip(rim, rim[1:]):
        if rng.random() < .65:
            pygame.draw.line(surface, tint(color, 39), mix(a, b, .13), mix(a, b, .55))


def shelf(surface, center, width, rise, depth, color, seed):
    x, y = center
    rim = ((x - width // 2, y), (x - width // 3, y - rise // 2), (x + width // 5, y - rise),
           (x + 2 * width // 5, y - rise + 3), (x + width // 2, y - 4),
           (x + width // 4, y + 4), (x - width // 4, y + 8))
    island(surface, rim, depth, color, seed)


def column(surface, foot, height, width, color):
    x, y = foot
    cap, dark, light = tint(color, 12), tint(color, -22), tint(color, 24)
    for dy, extra in ((0, 4), (-4, 2), (-8, 0)):
        pygame.draw.rect(surface, dark, (x - extra, y + dy - 3, width + 2 * extra, 4))
        pygame.draw.line(surface, cap, (x - extra, y + dy - 3), (x + width + extra - 1, y + dy - 3))
    top = y - height
    pygame.draw.polygon(surface, color, ((x + 1, top), (x + width - 2, top), (x + width, y - 7), (x, y - 7)))
    pygame.draw.polygon(surface, dark, ((x + width - 4, top), (x + width - 1, top), (x + width, y - 7), (x + width - 4, y - 7)))
    for xi in range(x + 2, x + width - 3, 4):
        pygame.draw.line(surface, light, (xi, top + 4), (xi - 1, y - 8))
    pygame.draw.polygon(surface, cap, ((x - 3, top - 2), (x + width + 4, top - 2), (x + width, top + 3), (x, top + 3)))
    if height > 25:
        pygame.draw.lines(surface, dark, False, ((x, top + 9), (x + 4, top + 13), (x + 3, top + 18), (x + 8, top + 21)))


def sanctuary(surface, x, y, scale):
    """Espejo violeta visto en perspectiva al pie de una columnata erosionada."""
    for dx, height in ((-37, 57), (24, 57), (-22, 29), (39, 36)):
        column(surface, (x + round(dx * scale), y - round(abs(dx) * .13 * scale)),
               round(height * scale), max(3, round(9 * scale)), (112, 108, 125))
    points = [(x + round(scale * 34 * cos(i * pi / 16)), y - round(scale * (41 + 20 * sin(i * pi / 16))))
              for i in range(17)]
    pygame.draw.lines(surface, (61, 59, 80), False, points, max(2, round(8 * scale)))
    pygame.draw.lines(surface, (150, 142, 149), False, points, max(1, round(3 * scale)))
    rim = pygame.Rect(0, 0, round(79 * scale), round(27 * scale))
    rim.center = (x, y)
    pygame.draw.ellipse(surface, (56, 49, 70), rim.move(0, max(1, round(3 * scale))))
    pygame.draw.ellipse(surface, (151, 138, 147), rim)
    inner = rim.inflate(-max(2, round(8 * scale)), -max(2, round(6 * scale)))
    pygame.draw.ellipse(surface, (24, 20, 42), inner)
    pygame.draw.arc(surface, (148, 122, 170), inner.inflate(-2, -1), .2, 2.5, 1)
    pygame.draw.line(surface, (118, 94, 151), (x - round(9 * scale), y + 1), (x + round(11 * scale), y + 1))
    for dx, dy, w in ((-16, -1, 5), (-6, 2, 7), (11, 4, 3)):
        p = (x + round(dx * scale), y + round(dy * scale))
        pygame.draw.line(surface, (126, 109, 162), p, (p[0] + round(w * scale), p[1]))


def paving(surface, centers):
    for i, (x, y) in enumerate(centers):
        outline = ((x - 7, y + 1), (x - 3, y - 3), (x + 6, y - 4),
                   (x + 9, y - 1), (x + 5, y + 2), (x - 2, y + 3))
        pygame.draw.polygon(surface, (76 + i * 2, 74 + i * 2, 79 + i), outline)
        pygame.draw.lines(surface, (131, 110, 86), False, outline[:3])


def traveler_portrait():
    traveler = TravelAnimation()
    traveler.facing = Facing.NORTH
    return CharacterSprites((28, 28)).traveler(traveler)


def draw_traveler(surface, traveler, foot):
    pygame.draw.ellipse(surface, (25, 29, 47), (foot[0] - 8, foot[1] - 2, 17, 5))
    pygame.draw.line(surface, WARM, (foot[0] - 19, foot[1] + 3), (foot[0] - 10, foot[1] + 1))
    surface.blit(traveler, traveler.get_rect(midbottom=foot))


def sanctuary_plate():
    surface = sky(116, (331, 76), (32, 57, 79))
    moon(surface, (327, 44), 43, (158, 164, 186), .33)
    for i, (x, y, w, h) in enumerate(((166, 86, 81, 42), (393, 70, 74, 64), (152, 149, 134, 51), (413, 145, 86, 64))):
        shelf(surface, (x, y), w, 10, h, (40, 52, 74), i + 68)
    for x, y, h in ((116, 91, 41), (154, 85, 33), (367, 72, 37), (394, 67, 27), (416, 140, 47)):
        column(surface, (x, y), h, 7, (58, 67, 86))
    shelf(surface, (336, 109), 132, 24, 58, (72, 79, 94), 93)
    sanctuary(surface, 335, 99, .81)
    for i, (x, y, w) in enumerate(((312, 117, 33), (298, 127, 24), (283, 138, 22), (265, 146, 18))):
        shelf(surface, (x, y), w, 6, 13 + i * 2, (83, 84, 94), i + 5)
        pygame.draw.line(surface, (165, 138, 105), (x - w // 4, y - 2), (x + w // 4, y - 3))
    island(surface, ((30, 167), (131, 151), (177, 144), (229, 154), (253, 150), (269, 155),
                     (251, 170), (218, 175), (199, 190), (125, 192), (37, 183)), 72, (50, 61, 75), 18)
    column(surface, (163, 161), 111, 19, (48, 57, 75))
    column(surface, (188, 161), 36, 9, (82, 84, 96))
    paving(surface, ((192, 168), (208, 167), (221, 164), (242, 160), (256, 156)))
    shelf(surface, (279, 168), 13, 4, 13, (63, 66, 87), 616)
    shelf(surface, (303, 185), 24, 7, 19, (50, 64, 83), 24)
    foot = (235, 160)
    draw_traveler(surface, traveler_portrait(), foot)
    return surface


def mural_base(npcs):
    surface = pygame.Surface(ART_SIZE)
    rng = Random(19)
    for y in range(ART_SIZE[1]):
        pygame.draw.line(surface, mix((38, 42, 56), (53, 47, 57), y / 192), (0, y), (447, y))
    for row in range(6):
        for x in range(-19 + row % 2 * 21, 448, 43):
            y = row * 32
            face = tint((51, 50, 60), rng.randint(-7, 8))
            pygame.draw.rect(surface, face, (x, y, 42, 31), border_radius=2)
            pygame.draw.line(surface, tint(face, 9), (x + 2, y + 1), (x + 37, y + 1))
            for _ in range(20):
                px, py = x + rng.randrange(3, 40), y + rng.randrange(3, 30)
                if 0 <= px < 448:
                    surface.set_at((px, py), tint(face, rng.randint(-15, 12)))

    for x, color, sprite in zip((215, 290, 365), ((95, 111, 116), (133, 110, 88), (101, 94, 120)), npcs):
        pygame.draw.polygon(surface, (30, 31, 45), ((x - 28, 101), (x - 28, 56), (x - 24, 43),
                            (x, 27), (x + 24, 43), (x + 28, 56), (x + 28, 101)))
        halo = pygame.Rect(x - 22, 38, 44, 54)
        for inset in range(0, 15, 3):
            pygame.draw.ellipse(surface, tint(color, -53 + inset), halo.inflate(-inset, -inset).move(0, inset // 3))
        pygame.draw.arc(surface, tint(color, -9), halo, .1, pi - .1, 1)
        for angle in (.45, .8, 1.15, 1.55, 1.9, 2.25, 2.6):
            p = (round(x + 27 * cos(angle)), round(65 - 32 * sin(angle)))
            q = (round(x + 31 * cos(angle)), round(65 - 36 * sin(angle)))
            pygame.draw.line(surface, tint(color, 10), p, q)
        for dx in (-31, 27):
            column(surface, (x + dx, 104), 44, 5, tint(color, -13))
        pygame.draw.rect(surface, (73, 66, 74), (x - 28, 102, 56, 7))
        pygame.draw.line(surface, (117, 102, 103), (x - 26, 102), (x + 26, 102))
        sprite = sprite.copy()
        sprite.fill((*tint(color, 123), 255), special_flags=pygame.BLEND_RGBA_MULT)
        surface.blit(sprite, sprite.get_rect(midbottom=(x, 103)))

    for x, y in ((183, 24), (207, 126), (317, 18), (401, 102), (433, 36), (379, 172)):
        pygame.draw.lines(surface, (32, 34, 44), False,
                          ((x, y), (x - 4, y + 10), (x + 2, y + 16), (x - 1, y + 25), (x + 8, y + 33)))
        pygame.draw.line(surface, (97, 83, 85), (x + 1, y + 3), (x - 2, y + 10))

    for y in (17, 177):
        pygame.draw.line(surface, (112, 90, 76), (152, y), (432, y))
        for x in range(159, 427, 13):
            diamond(surface, (93, 75, 76), (x, y), 3, 2, 1)
    return surface


def basin(box, seed, gold=False):
    """Base de la miniatura a escala, con las dos orillas al nivel de la caja."""
    surface = pygame.Surface(MINIATURE_SIZE, pygame.SRCALPHA)
    y = box.centery
    color = (91, 82, 66) if gold else (75, 75, 90)
    island(surface, ((3, y + 18), (23, y - 15), (box.left + 1, y - 22),
                     (box.left + 1, y + 25), (18, y + 30)), 20, color, seed)
    island(surface, ((box.right - 1, y - 23), (157, y - 26), (187, y - 19),
                     (182, y + 13), (155, y + 27), (box.right - 1, y + 24)), 20, color, seed + 1)
    for x0, x1 in ((19, box.left), (box.right, 174)):
        pygame.draw.rect(surface, tint(color, 16), (x0, y - 12, x1 - x0, 23))
        pygame.draw.line(surface, tint(color, 34), (x0, y - 12), (x1 - 1, y - 12))
        for row in range(3):
            ry = y - 10 + row * 7
            pygame.draw.line(surface, tint(color, -10), (x0, ry + 5), (x1 - 1, ry + 5))
            for x in range(x0 + 4 + 4 * (row % 2), x1, 10):
                pygame.draw.line(surface, tint(color, -10), (x, ry), (x, ry + 4))
    return surface


class IntroductionArt:
    """Capas precalculadas y un reloj de muestra sin acceso a una partida."""

    def __init__(self):
        self.wake = sanctuary_plate()
        self._flecks = [(249 + (i * 73) % 188, 31 + (i * 51) % 137) for i in range(18)]
        self._canvas = pygame.Surface(ART_SIZE)
        self._glow = pygame.Surface(ART_SIZE, pygame.SRCALPHA)
        figures = CharacterSprites((38, 38)).npcs
        self._mural = mural_base([figures[name] for name in "ACE"])
        self._bridge_box = pygame.Rect(78, 38, 36, 88)
        self._seal_box = pygame.Rect(61, 38, 70, 88)
        self._bridge_base = basin(self._bridge_box, 9)
        self._seal_base = basin(self._seal_box, 18, gold=True)
        self._miniature = self._bridge_base.copy()
        self._bridge = BridgeView(self._bridge_box)
        self.obstacles = self._obstacle_plate()

    def _obstacle_plate(self):
        surface = sky(604, (292, 100), (40, 55, 67))
        bridge = BridgeView(self._bridge_box)
        seal = SealView(self._seal_box)
        for x, prop, base in ((154, bridge, self._bridge_base), (298, seal, self._seal_base)):
            for y, solid in ((24, True), (105, False)):
                tile = base.copy()
                dt = .55 if solid else max(ASSEMBLY_DURATION, OPEN_SECONDS)
                prop.update(dt, 0 if solid else 3, solid)
                prop.draw(tile)
                tray = pygame.Rect(x, y, 133, 76)
                pygame.draw.rect(surface, (26, 29, 43), tray, border_radius=3)
                pygame.draw.rect(surface, (84, 82, 97), tray, width=1, border_radius=3)
                surface.blit(pygame.transform.scale(tile, (111, 66)), (x + 11, y + 2))
        return surface

    def _mural_bridge(self, phase):
        self._bridge.reset()
        previous = 0.0
        for count, reached in enumerate(SUPPORT_TIMES):
            if phase < reached:
                self._bridge.update(phase - previous, count, True)
                break
            self._bridge.update(reached - previous, count, True)
            previous = reached
        else:
            self._bridge.update(phase - previous, len(SUPPORT_TIMES), False)
        self._miniature.fill((0, 0, 0, 0))
        self._miniature.blit(self._bridge_base, (0, 0))
        self._bridge.draw(self._miniature)
        self._canvas.blit(pygame.transform.scale(self._miniature, (145, 96)), (218, 91))

    def _mural_light(self, phase):
        self._glow.fill((0, 0, 0, 0))
        end = (290, 116)
        for x, start in zip((215, 290, 365), SUPPORT_TIMES):
            if phase < start:
                diamond(self._glow, (177, 154, 132, 100), (x, 22), 5, 4, 1)
                continue
            alpha = round(65 + 25 * cos((phase - start) * pi))
            pygame.draw.circle(self._glow, (*OPEN_COLOR, alpha), (x, 22), 10)
            diamond(self._glow, (*OPEN_COLOR, 255), (x, 22), 6, 5, 1)
            self._glow.set_at((x, 22), (209, 236, 213, 255))
            origin = (x, 91)
            control = (mix(origin, end, .34)[0], 127)
            growth = min(1, (phase - start) / .84)
            for i in range(25):
                t = growth * i / 24
                px, py = (round((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c)
                          for a, b, c in zip(origin, control, end))
                pulse = 0.5 + 0.5 * cos(t * 19 - (phase - start) * 8)
                self._glow.set_at((px, py), (*OPEN_COLOR, round(75 + 125 * pulse)))
                if i in (12, 20, 24):
                    self._glow.set_at((px + 1, py), (171, 230, 205, 195))
        if phase >= SUPPORT_TIMES[-1]:
            light = eased(min(1, (phase - SUPPORT_TIMES[-1]) / .72))
            pygame.draw.circle(self._glow, (*OPEN_COLOR, round(49 * light)), end, 10)
            diamond(self._glow, (*OPEN_COLOR, round(250 * light)), end, 5, 4, 1)
        self._canvas.blit(self._glow, (0, 0))

    def render(self, page, elapsed, *, wake=None):
        if page == 0:
            self._canvas.blit(self.wake if wake is None else wake, (0, 0))
            for i, (x, y) in enumerate(self._flecks):
                yy = y + round(2 * sin(elapsed * .62 + i))
                color = (115, 127, 149) if i % 5 else (159, 144, 137)
                self._canvas.set_at((x, yy), color)
        elif page == 1:
            phase = elapsed % CONSENSUS_CYCLE
            self._canvas.blit(self._mural, (0, 0))
            self._mural_bridge(phase)
            self._mural_light(phase)
        else:
            self._canvas.blit(self.obstacles, (0, 0))
        return self._canvas
