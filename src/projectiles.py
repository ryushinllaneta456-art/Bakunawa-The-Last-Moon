import math

import pygame


class MoonBlast:
    SPEED = 420
    RADIUS = 7
    LIFETIME = 1.2
    COLOR = (255, 240, 150)
    OUTLINE_COLOR = (255, 180, 70)

    def __init__(self, x, y, direction, speed=None, radius=None,
                 lifetime=None, damage=1):
        self.position = pygame.Vector2(x, y)
        self.direction = pygame.Vector2(direction)
        if self.direction.length_squared() > 0:
            self.direction = self.direction.normalize()
        else:
            self.direction = pygame.Vector2(1, 0)

        self.speed = self.SPEED if speed is None else speed
        self.radius = self.RADIUS if radius is None else radius
        self.lifetime = self.LIFETIME if lifetime is None else lifetime
        self.damage = damage
        self.active = True

    @property
    def is_active(self):
        return self.active

    def update(self, dt, maze=None):
        if not self.active or dt <= 0:
            return

        self.lifetime -= dt
        if self.lifetime <= 0:
            self.active = False
            return

        distance = self.speed * dt
        steps = max(1, math.ceil(distance / max(1, self.radius / 2)))
        step = distance / steps

        for _ in range(steps):
            previous = self.position.copy()
            self.position += self.direction * step
            if maze is not None and self._hits_wall(maze):
                self.position = previous
                self.active = False
                break

    def hits(self, enemy):
        if not self.active or not enemy.is_alive:
            return False

        dx = self.position.x - enemy.position.x
        dy = self.position.y - enemy.position.y
        reach = self.radius + enemy.radius
        return dx * dx + dy * dy <= reach * reach

    def _hits_wall(self, maze):
        tile = maze.tile_size
        left = int((self.position.x - self.radius) // tile)
        right = int((self.position.x + self.radius) // tile)
        top = int((self.position.y - self.radius) // tile)
        bottom = int((self.position.y + self.radius) // tile)

        for row in range(top, bottom + 1):
            for col in range(left, right + 1):
                if not maze.is_wall(col, row):
                    continue

                wall = pygame.Rect(col * tile, row * tile, tile, tile)
                closest_x = max(wall.left, min(self.position.x, wall.right))
                closest_y = max(wall.top, min(self.position.y, wall.bottom))
                dx = self.position.x - closest_x
                dy = self.position.y - closest_y
                if dx * dx + dy * dy < self.radius * self.radius:
                    return True

        return False

    def draw(self, screen):
        if not self.active:
            return

        center = (round(self.position.x), round(self.position.y))
        pygame.draw.circle(screen, self.OUTLINE_COLOR, center, self.radius + 2)
        pygame.draw.circle(screen, self.COLOR, center, self.radius)


class MoonArrow(MoonBlast):
    """Lunar Bow basic projectile; inherits wall and hit collision rules."""

    SPEED = 520
    RADIUS = 5
    LIFETIME = 1.0
    COLOR = (190, 225, 255)
    OUTLINE_COLOR = (120, 170, 235)
