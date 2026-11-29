import math

import pygame
import settings


class Player:
    MAX_HEALTH = 3
    INVULNERABILITY_DURATION = 1.5
    FLASH_RATE = 12
    LUNAR_SPEED_MULTIPLIER = 1.5
    DEFAULT_FACING = (1, 0)
    COLOR = (255, 0, 0)

    def __init__(self):
        self.position = pygame.Vector2(
            settings.SCREEN_WIDTH / 2,
            settings.SCREEN_HEIGHT / 2
        )
        self.radius = settings.PLAYER_RADIUS
        self.speed = settings.PLAYER_SPEED
        self.speed_multiplier = 1.0
        self.is_lunar_invisible = False
        self.is_shielded = False
        self.direction = pygame.Vector2(0, 0)
        self.last_direction = pygame.Vector2(self.DEFAULT_FACING)
        self.max_health = self.MAX_HEALTH
        self.health = self.max_health
        self.invulnerable_timer = 0.0
        self.sleep_timer = 0.0
        self.reset_progression()

    @property
    def is_invulnerable(self):
        return self.invulnerable_timer > 0

    @property
    def is_drowsy(self):
        return self.sleep_timer > 0

    def update_invulnerability(self, dt):
        if self.invulnerable_timer > 0:
            self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)

    def update_sleep(self, dt):
        if self.sleep_timer > 0:
            self.sleep_timer = max(0.0, self.sleep_timer - dt)

    def apply_sleep(self, duration):
        if (duration <= 0 or self.is_invulnerable or self.is_shielded
                or self.health <= 0):
            return False
        self.sleep_timer = max(self.sleep_timer, float(duration))
        return True

    def clear_sleep(self):
        self.sleep_timer = 0.0

    def take_damage(self, amount=1):
        if (self.is_invulnerable
                or self.is_shielded
                or self.health <= 0):
            return False
        if amount <= 0:
            return False

        incoming = amount * (1.0 - self.damage_reduction)
        if incoming < 0.0:
            incoming = 0.0

        total = incoming + self.damage_remainder
        applied = int(total)
        if applied < 0:
            applied = 0
        self.damage_remainder = total - applied

        if applied == 0:
            return False
        self.health = max(0, self.health - applied)
        self.invulnerable_timer = self.INVULNERABILITY_DURATION
        return True

    def reset_health(self):
        self.health = self.max_health
        self.invulnerable_timer = 0.0
        self.reset_damage_accumulation()

    def reset_for_new_game(self):
        self.max_health = self.MAX_HEALTH
        self.reset_health()
        self.clear_sleep()
        self.reset_progression()

    def reset_progression(self):
        self.level = settings.START_PLAYER_LEVEL
        self.xp = settings.START_XP
        self.upgrade_points = settings.START_UPGRADE_POINTS
        self.reset_upgrades()
        self.reset_damage_accumulation()

    def reset_upgrades(self):
        self.upgrade_ranks = {
            category: settings.START_UPGRADE_RANK
            for category in settings.UPGRADE_CATEGORIES
        }

    def reset_damage_accumulation(self):
        self.damage_remainder = 0.0

    def upgrade_snapshot(self):
        return dict(self.upgrade_ranks)

    def restore_upgrades(self, snapshot):
        if snapshot is None:
            return
        for category in settings.UPGRADE_CATEGORIES:
            if category not in snapshot:
                continue
            try:
                value = int(snapshot[category])
            except (TypeError, ValueError):
                continue
            self.upgrade_ranks[category] = max(
                settings.START_UPGRADE_RANK,
                min(settings.MAX_UPGRADE_RANK, value),
            )

    def purchase_upgrade(self, category):
        if category not in self.upgrade_ranks:
            return False
        if self.upgrade_points < settings.UPGRADE_COST:
            return False
        if self.upgrade_ranks[category] >= settings.MAX_UPGRADE_RANK:
            return False
        self.upgrade_points -= settings.UPGRADE_COST
        self.upgrade_ranks[category] += 1
        return True

    @property
    def moon_blast_damage(self):
        return (
            settings.BASE_MOON_BLAST_DAMAGE
            + settings.COMBAT_DAMAGE_PER_RANK * self.upgrade_ranks["combat"]
        )

    @property
    def damage_reduction(self):
        return round(
            settings.SURVIVAL_DAMAGE_REDUCTION_PER_RANK
            * self.upgrade_ranks["survival"],
            4,
        )

    @property
    def lunar_shift_duration(self):
        return round(
            settings.BASE_LUNAR_SHIFT_DURATION
            * (
                1.0
                + settings.LUNAR_DURATION_BONUS_PER_RANK
                * self.upgrade_ranks["lunar_mastery"]
            ),
            3,
        )

    @property
    def lunar_shift_cooldown(self):
        return settings.BASE_LUNAR_SHIFT_COOLDOWN

    @property
    def movement_speed_multiplier(self):
        return round(
            1.0
            + settings.AGILITY_SPEED_BONUS_PER_RANK
            * self.upgrade_ranks["agility"],
            2,
        )

    @property
    def xp_to_next(self):
        return (
            settings.BASE_XP_REQUIREMENT
            + settings.XP_REQUIREMENT_STEP * (self.level - 1)
        )

    def award_xp(self, amount):
        """Add XP and return the number of levels gained."""
        amount = int(amount)
        if amount <= 0:
            return 0

        self.xp += amount
        levels_gained = 0
        while self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.level += 1
            self.upgrade_points += 1
            levels_gained += 1
        return levels_gained

    def progression_snapshot(self):
        return {
            "level": self.level,
            "xp": self.xp,
            "upgrade_points": self.upgrade_points,
            "upgrade_ranks": self.upgrade_snapshot(),
        }

    def restore_progression(self, snapshot):
        if snapshot is None:
            return
        self.level = max(1, int(snapshot.get("level", self.level)))
        self.xp = max(0, int(snapshot.get("xp", self.xp)))
        self.upgrade_points = max(
            0, int(snapshot.get("upgrade_points", self.upgrade_points))
        )
        self.restore_upgrades(snapshot.get("upgrade_ranks"))

    def increase_max_health(self, amount=1):
        if amount <= 0:
            return False
        self.max_health += amount
        self.health = min(self.max_health, self.health + amount)
        return True

    def reset_lunar_shift(self):
        self.speed_multiplier = 1.0
        self.is_lunar_invisible = False
        self.is_shielded = False

    def update(self, dt, maze=None):
        self.update_invulnerability(dt)
        self.update_sleep(dt)

        keys = pygame.key.get_pressed()
        self.direction = pygame.Vector2(0, 0)

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.direction.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.direction.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.direction.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.direction.x += 1

        if self.direction.length_squared() > 0:
            self.direction = self.direction.normalize()
            self.last_direction = self.direction.copy()

        movement = (
            self.direction
            * self.speed
            * self.movement_speed_multiplier
            * self.speed_multiplier
            * dt
        )
        if self.is_drowsy:
            movement = pygame.Vector2(0, 0)
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)

        self.position.x = max(
            self.radius,
            min(self.position.x, settings.SCREEN_WIDTH - self.radius)
        )
        self.position.y = max(
            self.radius,
            min(self.position.y, settings.SCREEN_HEIGHT - self.radius)
        )

    def _move_axis(self, distance, axis, maze):
        if distance == 0:
            return

        steps = max(1, math.ceil(abs(distance) / (self.radius / 2)))
        step = distance / steps

        for _ in range(steps):
            previous = getattr(self.position, axis)
            setattr(self.position, axis, previous + step)
            if maze is not None and self._hits_wall(maze):
                setattr(self.position, axis, previous)
                break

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
        if (self.is_invulnerable
                and int(self.invulnerable_timer * self.FLASH_RATE) % 2 == 0):
            return

        pygame.draw.circle(
            screen,
            self.COLOR,
            (round(self.position.x), round(self.position.y)),
            self.radius
        )
