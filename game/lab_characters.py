from __future__ import annotations

import pygame

from game.beliefs import NPC
from game.ruins import TEXT

# Paleta común pixel art
PALETTE = {
    ".": None,  # Transparente
    "K": (18, 20, 28),      # Contorno oscuro (garantiza contraste sobre cualquier fondo)
    "S": (222, 194, 166),   # Piel clara
    "F": (26, 30, 42),      # Rostro en penumbra (Viajero)
    "E": (102, 236, 220),   # Ojos turquesa / lente óptico
    "W": (236, 234, 224),   # Capucha marfil / papel
    "w": (192, 190, 182),   # Sombra marfil
    "G": (226, 186, 98),    # Detalle dorado / hebilla / herramienta
    # Ropajes por personaje
    "A": (92, 156, 162),    # Erudito (azul verdoso)
    "a": (58, 106, 114),    # Sombra Erudito
    "B": (108, 122, 162),   # Investigador (gris azulado)
    "b": (68, 80, 112),     # Sombra Investigador
    "C": (196, 146, 98),    # Mediador (manto ocre)
    "c": (146, 102, 64),    # Sombra Mediador
    "D": (164, 136, 84),    # Artesano (túnica tierra)
    "d": (96, 76, 52),      # Delantal cuero oscuro
    "V": (148, 106, 204),   # Testigo (capucha violeta)
    "v": (98, 66, 148),     # Sombra Testigo
}

# Matriz 16x18 del Viajero del Velo (capucha marfil, rostro oscuro, ojos turquesa, capa asimétrica)
PLAYER_GRID = (
    "......KKKK......",
    ".....KWWWWK.....",
    "....KWWWWWWK....",
    "...KWWFFFFWWK...",
    "...KWFFFFFFWK...",
    "...KWFEEFFEFK...",
    "....KWFFFFWK....",
    "...KKwwwwwwKK...",
    "..KWWWWWWWWWWK..",
    ".KWWWWwWWwWWWWK.",
    ".KWWWwWWWWwWWWK.",
    ".KWWwWWWWWWwWWK.",
    "..KwWWWWWWWWwK..",
    "..KwwWWWWWWwwK..",
    "...KwwWWWWwwK...",
    "....KKwwwwKK....",
    ".....KK..KK.....",
    "................",
)

# Matrices 16x18 de los 5 habitantes con sus atributos
NPC_GRIDS: dict[str, tuple[str, ...]] = {
    # A: Erudito (túnica azul verdoso + libro/manuscrito)
    "A": (
        ".....KKKKKK.....",
        "....KaaaaaaK....",
        "....KSSSSSSK....",
        "....KSKSSKSK....",
        "....KSSSSSSK....",
        "...KKAAAAAAKK...",
        "..KAAAAAAAAAAK..",
        ".KAAAaAAAAaAAAK.",
        ".KAAaAAAAAAaWWK.",
        ".KAAaAAAAAAWWWK.",
        "..KaAAAAAAAWWWK.",
        "..KaaaaaaaaaKK..",
        "..KaaaaaaaaaaK..",
        "..KaaaaaaaaaaK..",
        "...KKaaaaaaKK...",
        "....KK....KK....",
        "................",
        "................",
    ),
    # B: Investigador (gris azulado + lente óptico turquesa)
    "B": (
        ".....KKKKKK.....",
        "....KbbbbbbK....",
        "....KSSSSSSK....",
        "....KSKSSKEK....",
        "....KSSSSSSK....",
        "...KKBBBBBBKK...",
        "..KBBBBBBBBBBK..",
        ".KBBBbBBBBbBBBK.",
        ".KBBbBBBBBBbEEK.",
        ".KBBbBBBBBBbEEK.",
        "..KbBBBBBBBBbK..",
        "..KbbbbbbbbbbK..",
        "..KbbbbbbbbbbK..",
        "..KbbbbbbbbbbK..",
        "...KKbbbbbbKK...",
        "....KK....KK....",
        "................",
        "................",
    ),
    # C: Mediador (manto ocre abierto + postura acogedora)
    "C": (
        ".....KKKKKK.....",
        "....KccccccK....",
        "....KSSSSSSK....",
        "....KSKSSKSK....",
        "....KSSSSSSK....",
        "...KKCCCCCCKK...",
        "..KCCCCCCCCCCK..",
        ".KCCCcGGGGcCCCK.",
        ".KCCcCCCCCCcCCK.",
        ".KCCcCCCCCCcCCK.",
        "..KcCCCCCCCCcK..",
        "..KccccccccccK..",
        "..KccccccccccK..",
        "..KccccccccccK..",
        "...KKccccccKK...",
        "....KK....KK....",
        "................",
        "................",
    ),
    # D: Artesano (delantal de cuero + herramienta ancestral dorada)
    "D": (
        ".....KKKKKK.....",
        "....KddddddK....",
        "....KSSSSSSK....",
        "....KSKSSKSK....",
        "....KSSSSSSK....",
        "...KKDDDDDDKK...",
        "..KDDDDDDDDDDK..",
        ".KDDdDDDDDDdGGK.",
        ".KDDdDDDDDDdGGK.",
        ".KDDdDDDDDDdGGK.",
        "..KdDDDDDDDDdK..",
        "..KddGGGGGGddK..",
        "..KddddddddddK..",
        "..KddddddddddK..",
        "...KKddddddKK...",
        "....KK....KK....",
        "................",
        "................",
    ),
    # E: Testigo (capucha violeta + emblema de observación)
    "E": (
        "......KKKK......",
        ".....KVVVVK.....",
        "....KVVVVVVK....",
        "...KVVFFFFVVK...",
        "...KVFFFFFFVK...",
        "...KVFFWWFFVK...",
        "....KVFFFFVK....",
        "...KKvvvvvvKK...",
        "..KVVVVVVVVVVK..",
        ".KVVVvVVVVvVVVK.",
        ".KVVvVVGGVVvVVK.",
        ".KVVvVVVVVVvVVK.",
        "..KvVVVVVVVVvK..",
        "..KvvVVVVVVvvK..",
        "...KvvVVVVvvK...",
        "....KKvvvvKK....",
        ".....KK..KK.....",
        "................",
    ),
}

_SPRITE_CACHE: dict[tuple[str, int], pygame.Surface] = {}


def _build_pixel_sprite(key: str, grid: tuple[str, ...], scale: int = 2) -> pygame.Surface:
    cache_key = (key, scale)
    cached = _SPRITE_CACHE.get(cache_key)
    if cached is not None:
        return cached

    height = len(grid)
    width = max(len(row) for row in grid)
    base = pygame.Surface((width, height), pygame.SRCALPHA)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            color = PALETTE.get(ch)
            if color is not None:
                base.set_at((x, y), (*color, 255))

    scaled = pygame.transform.scale(base, (width * scale, height * scale))
    _SPRITE_CACHE[cache_key] = scaled
    return scaled


def _draw_contact_shadow(surface: pygame.Surface, x: int, y: int, rx: int = 13, ry: int = 5) -> None:
    shadow = pygame.Surface((rx * 2, ry * 2), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (8, 10, 16, 165), (0, 0, rx * 2, ry * 2))
    surface.blit(shadow, (x - rx, y + 10))


def draw_player_sprite(surface: pygame.Surface, position: tuple[float, float]) -> None:
    x, y = round(position[0]), round(position[1])
    _draw_contact_shadow(surface, x, y, rx=12, ry=5)
    sprite = _build_pixel_sprite("PLAYER", PLAYER_GRID, scale=2)
    rect = sprite.get_rect(center=(x, y - 2))
    surface.blit(sprite, rect)


def draw_npc_sprite(surface: pygame.Surface, npc: NPC, *, highlighted: bool = False) -> None:
    x, y = round(npc.position[0]), round(npc.position[1])
    if highlighted:
        pygame.draw.circle(surface, TEXT, (x, y), 24, width=2)
    _draw_contact_shadow(surface, x, y, rx=13, ry=5)
    sprite = _build_pixel_sprite(npc.identifier, NPC_GRIDS[npc.identifier], scale=2)
    rect = sprite.get_rect(center=(x, y - 2))
    surface.blit(sprite, rect)