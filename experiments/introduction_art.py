"""Composición alternativa de El despertar, reservada a la preview."""

import pygame

from game.introduction_art import column, draw_traveler, island, moon, paving, sanctuary, shelf, sky, traveler_portrait


def fault_plate():
    surface = sky(561, (260, 86), (42, 74, 91))
    moon(surface, (237, 52), 37, (117, 162, 176), .24)
    for i, (x, y, w, h) in enumerate(((134, 122, 164, 92), (206, 81, 61, 45), (256, 100, 66, 72),
                                      (318, 123, 96, 65), (421, 137, 95, 82))):
        shelf(surface, (x, y), w, 14, h, (36, 59, 77), 327 + i)
    for (x, y, h) in ((155, 110, 61), (177, 115, 47), (246, 92, 34), (307, 116, 57), (329, 110, 33)):
        column(surface, (x, y), h, 8, (56, 81, 97))
    island(surface, ((114, -4), (188, -4), (211, 4), (206, 22), (179, 30), (170, 45), (146, 42)),
           31, (26, 44, 62), 213)
    shelf(surface, (387, 75), 93, 21, 44, (72, 91, 100), 4)
    sanctuary(surface, 386, 65, .61)
    for i, (x, y, w) in enumerate(((353, 93, 34), (338, 105, 28), (305, 115, 36), (292, 130, 44),
                                  (318, 140, 22), (330, 153, 24))):
        shelf(surface, (x, y), w, 7, 18 + i, (64, 84, 94), i + 238)
        if i != 2:
            pygame.draw.line(surface, (157, 140, 105), (x - w // 4, y - 2), (x + w // 4, y - 3))
    island(surface, ((306, 172), (327, 162), (345, 162), (370, 154), (411, 146), (448, 130),
                     (459, 181), (418, 190), (369, 194), (352, 187), (325, 187)), 62, (50, 68, 82), 51)
    for x, y, h, w in ((411, 161, 82, 17), (438, 149, 118, 20), (393, 166, 25, 7)):
        column(surface, (x, y), h, w, (71, 87, 100))
    shelf(surface, (265, 167), 27, 8, 29, (66, 81, 100), 15)
    paving(surface, ((332, 177), (342, 172), (352, 169), (366, 166), (380, 164)))
    foot = (356, 168)
    draw_traveler(surface, traveler_portrait(), foot)
    return surface
