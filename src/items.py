import pygame


class MoonShard:
    RADIUS = 12
    COLOR = (150, 220, 255)
    HIGHLIGHT = (255, 255, 255)
    OUTLINE = (70, 130, 180)

    def __init__(self, x, y):
        self.position = pygame.Vector2(x, y)
        self.radius = self.RADIUS
        self.collected = False

    def touches(self, player):
        dx = player.position.x - self.position.x
        dy = player.position.y - self.position.y
        reach = player.radius + self.radius
        return dx * dx + dy * dy <= reach * reach

    def check_collection(self, player):
        if self.collected or not self.touches(player):
            return False
        self.collected = True
        return True

    def draw(self, screen):
        if self.collected:
            return

        x = round(self.position.x)
        y = round(self.position.y)
        r = self.radius
        points = [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]

        pygame.draw.circle(screen, self.OUTLINE, (x, y), r + 3, 2)
        pygame.draw.polygon(screen, self.COLOR, points)
        pygame.draw.circle(screen, self.HIGHLIGHT, (x, y), max(2, r // 4))


class HeartShard(MoonShard):
    RADIUS = 12
    COLOR = (255, 105, 140)
    HIGHLIGHT = (255, 220, 230)
    OUTLINE = (145, 45, 75)

    def draw(self, screen):
        if self.collected:
            return

        x = round(self.position.x)
        y = round(self.position.y)
        r = self.radius
        points = [
            (x, y + r),
            (x - r, y - r // 3),
            (x - r // 2, y - r),
            (x, y - r // 3),
            (x + r // 2, y - r),
            (x + r, y - r // 3),
        ]

        pygame.draw.circle(screen, self.OUTLINE, (x, y), r + 3, 2)
        pygame.draw.polygon(screen, self.COLOR, points)
        pygame.draw.circle(screen, self.HIGHLIGHT, (x, y + r // 3), 2)
