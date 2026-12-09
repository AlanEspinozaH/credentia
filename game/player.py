from dataclasses import dataclass
from math import hypot


@dataclass(frozen=True)
class Box:
    left: float
    top: float
    right: float
    bottom: float

    @property
    def center(self) -> tuple[float, float]:
        return (self.left + self.right) / 2, (self.top + self.bottom) / 2

    def overlaps(self, other: "Box") -> bool:
        return (
            self.left < other.right
            and self.right > other.left
            and self.top < other.bottom
            and self.bottom > other.top
        )


@dataclass
class Player:
    x: float
    y: float
    speed: float = 220
    half_size: float = 11

    @property
    def box(self) -> Box:
        size = self.half_size
        return Box(self.x - size, self.y - size, self.x + size, self.y + size)

    def move(
        self,
        direction: tuple[float, float],
        dt: float,
        bounds: Box,
        obstacles: tuple[Box, ...],
    ) -> None:
        dx, dy = direction
        magnitude = hypot(dx, dy)
        if magnitude == 0 or dt <= 0:
            return

        distance = self.speed * dt / max(1, magnitude)
        size = self.half_size

        # Cada eje recorta el recorrido en la primera cara sólida. Resolver X
        # antes de Y permite deslizarse por las paredes al moverse en diagonal.
        target_x = min(max(self.x + dx * distance, bounds.left + size), bounds.right - size)
        box = self.box
        for obstacle in obstacles:
            if box.top < obstacle.bottom and box.bottom > obstacle.top:
                if dx > 0 and box.right <= obstacle.left:
                    target_x = min(target_x, obstacle.left - size)
                elif dx < 0 and box.left >= obstacle.right:
                    target_x = max(target_x, obstacle.right + size)
        self.x = target_x

        target_y = min(max(self.y + dy * distance, bounds.top + size), bounds.bottom - size)
        box = self.box
        for obstacle in obstacles:
            if box.left < obstacle.right and box.right > obstacle.left:
                if dy > 0 and box.bottom <= obstacle.top:
                    target_y = min(target_y, obstacle.top - size)
                elif dy < 0 and box.top >= obstacle.bottom:
                    target_y = max(target_y, obstacle.bottom + size)
        self.y = target_y
