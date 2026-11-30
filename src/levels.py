import pygame

from src.enemies import (
    Berberoka,
    Engkanto,
    Kapre,
    Kataw,
    Magindara,
    Manananggal,
    Mangkukulam,
    Multo,
    NunoSaPunso,
    Pugot,
    Siyokoy,
    Sigbin,
    Tiyanak,
    Tikbalang,
    Wakwak,
)


class ExitGate:
    LOCKED_COLOR = (180, 70, 70)
    UNLOCKED_COLOR = (120, 255, 170)
    FRAME_COLOR = (18, 22, 30)
    DETAIL_COLOR = (245, 245, 235)
    ARROW_COLOR = (12, 70, 40)

    def __init__(self, x, y, size):
        self.position = pygame.Vector2(x, y)
        self.rect = pygame.Rect(0, 0, size, size)
        self.rect.center = (round(x), round(y))
        self.unlocked = False

    def unlock(self):
        self.unlocked = True

    def touches(self, player):
        closest_x = max(self.rect.left, min(player.position.x, self.rect.right))
        closest_y = max(self.rect.top, min(player.position.y, self.rect.bottom))
        dx = player.position.x - closest_x
        dy = player.position.y - closest_y
        return dx * dx + dy * dy <= player.radius * player.radius

    def draw(self, screen):
        color = self.UNLOCKED_COLOR if self.unlocked else self.LOCKED_COLOR
        pygame.draw.rect(screen, self.FRAME_COLOR, self.rect)
        pygame.draw.rect(screen, color, self.rect.inflate(-8, -8))

        cx, cy = self.rect.center
        if self.unlocked:
            points = [
                (cx, cy - 13),
                (cx + 12, cy - 1),
                (cx + 5, cy - 1),
                (cx + 5, cy + 13),
                (cx - 5, cy + 13),
                (cx - 5, cy - 1),
                (cx - 12, cy - 1),
            ]
            pygame.draw.polygon(screen, self.ARROW_COLOR, points)
        else:
            pygame.draw.circle(screen, self.DETAIL_COLOR, (cx, cy - 5), 7, 2)
            pygame.draw.rect(
                screen,
                self.DETAIL_COLOR,
                pygame.Rect(cx - 9, cy - 4, 18, 15),
            )


class LevelConfig:
    def __init__(self, number, name, rows, shard_tiles, exit_tile,
                 wall_color, floor_color, notice, heart_shard_tiles=(),
                 enemy_spawns=(), kapre_patrol_tiles=(), difficulty="",
                 boss_name="", boss_spawn=None, boss_type=""):
        self.number = number
        self.name = name
        self.rows = rows
        self.shard_tiles = shard_tiles
        self.heart_shard_tiles = list(heart_shard_tiles)
        self.exit_tile = exit_tile
        self.wall_color = wall_color
        self.floor_color = floor_color
        self.notice = notice
        self.required_shards = len(shard_tiles)
        self.enemy_spawns = list(enemy_spawns)
        self.kapre_patrol_tiles = list(kapre_patrol_tiles)
        self.difficulty = difficulty
        self.boss_name = boss_name
        self.boss_spawn = None if boss_spawn is None else tuple(boss_spawn)
        self.boss_type = boss_type


LEVELS = [
    LevelConfig(
        number=1,
        name="Enchanted Forest",
        difficulty="Easy",
        boss_name="Tikbalang Chieftain",
        boss_spawn=(28, 8),
        boss_type="tikbalang",
        rows=[
            "################################",
            "#......#.......#.......#.......#",
            "#......#.......#...............#",
            "#..............................#",
            "#......................#.......#",
            "###..######..######..######..###",
            "#......#.......#.......#.......#",
            "#......#.......#.......#.......#",
            "#..............................#",
            "#..............................#",
            "#......#.......#.......#.......#",
            "#####..######..######..######..#",
            "#......#.......#.......#.......#",
            "#......#.......#...............#",
            "#..............#...............#",
            "#......................#.......#",
            "#......#...............#.......#",
            "################################",
        ],
        shard_tiles=[
            (3, 2), (12, 3), (20, 3), (28, 2), (4, 14), (22, 14),
        ],
        heart_shard_tiles=[(28, 14)],
        exit_tile=(29, 1),
        enemy_spawns=[
            (Engkanto, (4, 6)),
            (NunoSaPunso, (27, 13)),
        ],
        kapre_patrol_tiles=[],
        wall_color=(72, 104, 80),
        floor_color=(26, 42, 32),
        notice="Level 1: Enchanted Forest",
    ),
    LevelConfig(
        number=2,
        name="Dark Cavern",
        difficulty="Easy-Medium",
        boss_name="Bungisngis",
        boss_spawn=(28, 8),
        boss_type="bungisngis",
        rows=[
            "################################",
            "#......#.......#.......#.......#",
            "#..............#...............#",
            "#..............................#",
            "#......#...............#.......#",
            "#####..######..######..######..#",
            "#......#.......#.......#.......#",
            "#..............#.......#.......#",
            "#..............................#",
            "#..............................#",
            "#......#...............#.......#",
            "###..######..######..######..###",
            "#......#.......#...............#",
            "#..............#...............#",
            "#..............#...............#",
            "#......#...............#.......#",
            "#......#...............#.......#",
            "################################",
        ],
        shard_tiles=[
            (4, 2), (12, 3), (20, 4), (28, 2),
            (5, 13), (17, 14), (26, 16),
        ],
        heart_shard_tiles=[(29, 16)],
        exit_tile=(3, 1),
        enemy_spawns=[
            (Sigbin, (4, 6)),
            (Wakwak, (20, 7)),
            (Sigbin, (27, 13)),
        ],
        kapre_patrol_tiles=[],
        wall_color=(70, 72, 82),
        floor_color=(24, 24, 30),
        notice="Level 2: Dark Cavern",
    ),
    LevelConfig(
        number=3,
        name="Forgotten Ruins",
        difficulty="Medium-Hard",
        boss_name="Batibat",
        boss_spawn=(28, 8),
        boss_type="batibat",
        rows=[
            "################################",
            "#......#.......#.......#.......#",
            "#..............#.......#.......#",
            "#......................#.......#",
            "#......#...............#.......#",
            "####..######..######..######..##",
            "#......#.......#...............#",
            "#......#.......#...............#",
            "#..............................#",
            "#..............................#",
            "#......#.......#.......#.......#",
            "#####..######..######..######..#",
            "#......#.......#.......#.......#",
            "#......#.......#.......#.......#",
            "#......#...............#.......#",
            "#......................#.......#",
            "#..............#.......#.......#",
            "################################",
        ],
        shard_tiles=[
            (4, 2), (13, 3), (20, 4), (28, 3),
            (6, 6), (14, 10), (21, 14), (27, 16),
        ],
        heart_shard_tiles=[(3, 16)],
        exit_tile=(30, 1),
        enemy_spawns=[
            (Tiyanak, (4, 6)),
            (Mangkukulam, (25, 7)),
            (Multo, (10, 12)),
            (Pugot, (27, 13)),
        ],
        kapre_patrol_tiles=[],
        wall_color=(100, 92, 72),
        floor_color=(34, 32, 28),
        notice="Level 3: Forgotten Ruins",
    ),
    LevelConfig(
        number=4,
        name="Lunar Temple",
        difficulty="Hard",
        boss_name="Minokawa",
        boss_spawn=(28, 8),
        boss_type="minokawa",
        rows=[
            "################################",
            "#....#....#..........#....#....#",
            "#.........#..........#....#....#",
            "#..............#...............#",
            "#..###..##....##....#..###..####",
            "#......#...............#.......#",
            "#......#..###....###..#........#",
            "#.........#......#.............#",
            "#..............................#",
            "#..............................#",
            "#.........#......#.............#",
            "#......#..###....###..#........#",
            "#......#...............#.......#",
            "#..###..##....##....#..###..####",
            "#..............#...............#",
            "#....................#....#....#",
            "#....#....#..........#....#....#",
            "################################",
        ],
        shard_tiles=[
            (3, 1), (11, 3), (28, 1), (5, 6),
            (15, 6), (26, 6), (5, 12), (15, 12), (26, 12),
        ],
        heart_shard_tiles=[(16, 16)],
        exit_tile=(30, 1),
        enemy_spawns=[
            (Manananggal, (3, 6)),
            (
                Wakwak,
                (10, 14),
                {"health": 6, "speed": 110, "detection_radius": 280},
            ),
            (Kapre, (28, 6)),
        ],
        kapre_patrol_tiles=[
            (24, 6), (24, 8), (29, 8), (29, 6),
        ],
        wall_color=(88, 96, 130),
        floor_color=(26, 30, 44),
        notice="Level 4: Lunar Temple",
    ),
    LevelConfig(
        number=5,
        name="Bakunawa's Lair",
        difficulty="Very Hard",
        boss_name="Bakunawa, the Moon-Eater",
        boss_spawn=(12, 8),
        boss_type="bakunawa",
        rows=[
            "################################",
            "#......#....#..........#.......#",
            "#......#....#...####...#.......#",
            "#..............#..#............#",
            "#..###..###....#..#....###..##.#",
            "#....#....#....#..#....#.......#",
            "#....#....#.......#....#.......#",
            "#.................#............#",
            "#..............................#",
            "#..............................#",
            "#.................#............#",
            "#....#....#.......#....#.......#",
            "#....#....#....#..#....#.......#",
            "#..###..###....#..#....###..##.#",
            "#..............#..#............#",
            "#......#....#...####...#.......#",
            "#......#....#..........#.......#",
            "################################",
        ],
        shard_tiles=[
            (3, 1), (11, 3), (20, 3), (28, 1), (8, 6),
            (16, 6), (26, 6), (8, 12), (16, 12), (26, 12),
        ],
        heart_shard_tiles=[(28, 14)],
        exit_tile=(3, 16),
        enemy_spawns=[
            (Siyokoy, (3, 6)),
            (Magindara, (10, 14)),
            (Berberoka, (22, 14)),
            (Kataw, (28, 6)),
        ],
        kapre_patrol_tiles=[],
        wall_color=(110, 45, 65),
        floor_color=(34, 16, 26),
        notice="Level 5: Bakunawa's Lair",
    ),
]


# Backwards-compatible alias for older Phase 5 imports. Phase 9 progression
# always uses LEVELS through LevelManager.
PHASE5_LEVEL = LEVELS[0]


class LevelManager:
    def __init__(self, levels):
        self.levels = list(levels)
        self.index = 0

    @property
    def current(self):
        return self.levels[self.index]

    @property
    def is_last(self):
        return self.index >= len(self.levels) - 1

    def advance(self):
        if self.is_last:
            return False
        self.index += 1
        return True

    def reset(self):
        self.index = 0
