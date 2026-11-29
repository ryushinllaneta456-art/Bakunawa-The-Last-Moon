from collections import deque

import pygame
import settings


class Maze:
    TILE_SIZE = 40
    WALL_COLOR = (72, 76, 86)
    FLOOR_COLOR = (26, 28, 34)

    ROWS = [
        "################################",  # 0
        "#......#.......#.......#.......#",  # 1
        "#......#.......#...............#",  # 2  (col 23 door)
        "#..............................#",  # 3  (cols 7, 15, 23 doors)
        "#......................#.......#",  # 4  (cols 7, 15 doors)
        "###..######..######..######..###",  # 5  (2-tile doors)
        "#......#.......#.......#.......#",  # 6
        "#......#.......#.......#.......#",  # 7
        "#..............................#",  # 8  (full-width corridor)
        "#..............................#",  # 9  (player starts here)
        "#......#.......#.......#.......#",  # 10
        "#####..######..######..######..#",  # 11 (2-tile doors)
        "#......#.......#.......#.......#",  # 12
        "#......#.......#...............#",  # 13 (col 23 door)
        "#..............#...............#",  # 14 (cols 7, 23 doors)
        "#......................#.......#",  # 15 (cols 7, 15 doors)
        "#......#...............#.......#",  # 16 (col 15 door)
        "################################",  # 17
    ]

    def __init__(self, rows=None, wall_color=None, floor_color=None):
        self.tile_size = self.TILE_SIZE
        self.rows = list(rows) if rows is not None else list(self.ROWS)
        self.wall_color = self.WALL_COLOR if wall_color is None else wall_color
        self.floor_color = self.FLOOR_COLOR if floor_color is None else floor_color
        self.columns = len(self.rows[0])
        self.row_count = len(self.rows)

        if any(len(row) != self.columns for row in self.rows):
            raise ValueError("All maze rows must have the same length.")
        if (self.columns * self.tile_size != settings.SCREEN_WIDTH or
                self.row_count * self.tile_size != settings.SCREEN_HEIGHT):
            raise ValueError("Maze dimensions must match the screen size.")

        start_col = (settings.SCREEN_WIDTH // 2) // self.tile_size
        start_row = (settings.SCREEN_HEIGHT // 2) // self.tile_size
        if not self.is_walkable(start_col, start_row):
            raise ValueError("Player start position must be on a walkable tile.")

    @property
    def start_tile(self):
        return (
            (settings.SCREEN_WIDTH // 2) // self.tile_size,
            (settings.SCREEN_HEIGHT // 2) // self.tile_size,
        )

    def reachable_tiles(self, start_col=None, start_row=None):
        if start_col is None or start_row is None:
            start_col, start_row = self.start_tile
        start = (start_col, start_row)
        if not self.is_walkable(*start):
            return set()

        reached = {start}
        queue = deque([start])
        while queue:
            col, row = queue.popleft()
            for next_col, next_row in (
                (col + 1, row),
                (col - 1, row),
                (col, row + 1),
                (col, row - 1),
            ):
                tile = (next_col, next_row)
                if (tile in reached
                        or not self.is_walkable(next_col, next_row)):
                    continue
                reached.add(tile)
                queue.append(tile)
        return reached

    def is_reachable(self, col, row, start_col=None, start_row=None):
        return (col, row) in self.reachable_tiles(start_col, start_row)

    def is_wall(self, col, row):
        if col < 0 or col >= self.columns or row < 0 or row >= self.row_count:
            return True
        return self.rows[row][col] == "#"

    def is_walkable(self, col, row):
        return not self.is_wall(col, row)

    def draw(self, screen):
        for row in range(self.row_count):
            for col in range(self.columns):
                color = (
                    self.wall_color
                    if self.is_wall(col, row)
                    else self.floor_color
                )
                rect = pygame.Rect(
                    col * self.tile_size,
                    row * self.tile_size,
                    self.tile_size,
                    self.tile_size,
                )
                pygame.draw.rect(screen, color, rect)
