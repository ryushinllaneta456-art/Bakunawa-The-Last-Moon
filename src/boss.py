import math

import pygame

from src.enemies import Enemy


class Boss(Enemy):
    """Reusable boss lifecycle and telegraph framework.

    Bosses inherit the existing Enemy collision/damage interface but are kept
    outside Game.enemies so regular enemy counts and progression stay intact.
    """

    STATE_DORMANT = "dormant"
    STATE_PURSUIT = "pursuit"
    STATE_CHARGE_WINDUP = "charge_windup"
    STATE_CHARGE = "charge"
    STATE_CHARGE_RECOVER = "charge_recover"
    STATE_SLAM_WINDUP = "slam_windup"
    STATE_SLAM = "slam"
    STATE_SLAM_RECOVER = "slam_recover"
    STATE_DEFEATED = "defeated"

    BOSS_NAME = "Boss"
    ATTACK_RADIUS = 0
    TELEGRAPH_LENGTH = 260
    RECOVERY_DURATION = 0.5
    INITIAL_COOLDOWNS = {}

    WINDUP_RECOVERY = {
        STATE_CHARGE_WINDUP: STATE_CHARGE_RECOVER,
        STATE_SLAM_WINDUP: STATE_SLAM_RECOVER,
    }
    ACTIVE_RECOVERY = {
        STATE_CHARGE: STATE_CHARGE_RECOVER,
        STATE_SLAM: STATE_SLAM_RECOVER,
    }
    RECOVERY_TO_PURSUIT = {
        STATE_CHARGE_RECOVER: STATE_PURSUIT,
        STATE_SLAM_RECOVER: STATE_PURSUIT,
    }

    TELEGRAPH_COLOR = (255, 120, 120)
    ATTACK_COLOR = (255, 230, 150)

    def __init__(self, x, y, name=None, **kwargs):
        super().__init__(x, y, **kwargs)
        self.name = self.BOSS_NAME if name is None else str(name)
        self.home = pygame.Vector2(x, y)
        self.active = False
        self.defeated = False
        self.state = self.STATE_DORMANT
        self.charge_direction = pygame.Vector2(1, 0)
        self._reset_runtime()

    @property
    def is_engaged(self):
        return (
            self.active
            and self.is_alive
            and self.state != self.STATE_DEFEATED
        )

    def activate(self):
        if self.active or self.defeated or not self.is_alive:
            return False
        self.active = True
        self.state = self.STATE_PURSUIT
        self._reset_runtime()
        return True

    def deactivate(self):
        self.active = False
        self.chasing = False
        self._reset_attack_fields()

    def reset(self):
        """Restore a fresh dormant encounter without reallocating the boss."""
        self.health = self.max_health
        self.rewarded = False
        self.defeated = False
        self.active = False
        self.position = self.home.copy()
        self.state = self.STATE_DORMANT
        self._reset_runtime()

    def take_damage(self, amount=1):
        applied = super().take_damage(amount)
        if applied and not self.is_alive:
            self._mark_defeated()
        return applied

    def update(self, dt, maze=None, player=None):
        if not self.is_alive:
            self._mark_defeated()
            return

        if (not self.active or self.state == self.STATE_DORMANT
                or self.state == self.STATE_DEFEATED or dt <= 0):
            return

        self._tick_cooldowns(dt)

        if player is None:
            self._handle_hidden_player(dt)
            return

        self._update_state(dt, maze, player)

    def contact_reach(self, player_radius):
        """Center-to-center reach used by Game contact checks."""
        reach = self.radius + player_radius
        if not self.attack_active:
            return reach
        if self.state == self.STATE_SLAM:
            return max(reach, float(getattr(self, "SLAM_RADIUS", reach)))
        return reach + max(0.0, self.attack_radius or 0.0)

    def hits_player(self, player):
        """Default boss collision check; preserves Tikbalang behavior."""
        if player is None or not self.is_engaged:
            return False
        dx = player.position.x - self.position.x
        dy = player.position.y - self.position.y
        reach = self.contact_reach(player.radius)
        return dx * dx + dy * dy <= reach * reach

    def draw(self, screen):
        if not self.is_alive or self.state == self.STATE_DEFEATED:
            return
        if self.active:
            self._draw_telegraphs(screen)
        self.draw_body(screen)

    def draw_body(self, screen):
        center = (round(self.position.x), round(self.position.y))
        pygame.draw.circle(screen, self.OUTLINE_COLOR, center, self.radius + 3)
        pygame.draw.circle(screen, self.COLOR, center, self.radius)

    def _reset_runtime(self):
        self.state_timer = 0.0
        self.chasing = False
        self.attack_timer = 0.0
        self.charge_direction = pygame.Vector2(1, 0)
        self.cooldowns = {
            key: float(value)
            for key, value in self.INITIAL_COOLDOWNS.items()
        }
        self._reset_attack_fields()

    def _reset_attack_fields(self):
        self.attack_active = False
        self.attack_active_timer = 0.0
        self.telegraph_timer = 0.0
        self.attack_radius = (
            self.radius if self.ATTACK_RADIUS is None
            else self.ATTACK_RADIUS
        )

    def _mark_defeated(self):
        self.defeated = True
        self.active = False
        self.chasing = False
        self._reset_attack_fields()
        self._enter_state(self.STATE_DEFEATED)

    def _update_state(self, dt, maze, player):
        """Subclasses provide the active state machine."""
        return

    def _enter_state(self, state, duration=0.0):
        self.state = state
        self.state_timer = max(0.0, duration)

    def _tick_cooldowns(self, dt):
        for key in list(self.cooldowns):
            self.cooldowns[key] = max(0.0, self.cooldowns[key] - dt)

    def _cooldown_ready(self, key):
        return self.cooldowns.get(key, 0.0) <= 0.0

    def _start_cooldown(self, key, duration):
        self.cooldowns[key] = max(0.0, duration)

    def _move_step(self, direction, speed, dt, maze):
        if dt <= 0 or direction.length_squared() == 0:
            return False
        movement = direction.normalize() * speed * dt
        before = self.position.copy()
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)
        return before != self.position

    def _face_player(self, player):
        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        if offset.length_squared() > 0:
            self.charge_direction = offset.normalize()
        return offset

    def _handle_hidden_player(self, dt):
        self.chasing = False
        previous_state = self.state

        if previous_state in self.WINDUP_RECOVERY:
            recovery = self.WINDUP_RECOVERY[previous_state]
            self._reset_attack_fields()
            self._enter_state(recovery, self.RECOVERY_DURATION)
            return

        if previous_state in self.ACTIVE_RECOVERY:
            recovery = self.ACTIVE_RECOVERY[previous_state]
            key = self._attack_key_for_state(previous_state)
            if key:
                self._start_cooldown(
                    key, self._cooldown_for_state(previous_state)
                )
            self._reset_attack_fields()
            self._enter_state(recovery, self.RECOVERY_DURATION)
            return

        if previous_state in self.RECOVERY_TO_PURSUIT:
            self.state_timer = max(0.0, self.state_timer - dt)
            if self.state_timer == 0.0:
                self._enter_state(self.STATE_PURSUIT)
            return

        if previous_state == self.STATE_PURSUIT:
            self._reset_attack_fields()

    def _attack_key_for_state(self, state):
        if state == self.STATE_CHARGE:
            return "charge"
        if state == self.STATE_SLAM:
            return "slam"
        return ""

    def _cooldown_for_state(self, state):
        if state == self.STATE_CHARGE:
            return getattr(self, "CHARGE_COOLDOWN", 0.0)
        if state == self.STATE_SLAM:
            return getattr(self, "SLAM_COOLDOWN", 0.0)
        return 0.0

    def _draw_telegraphs(self, screen):
        center = (round(self.position.x), round(self.position.y))

        if self.state in (self.STATE_CHARGE_WINDUP, self.STATE_CHARGE):
            color = (
                self.TELEGRAPH_COLOR
                if self.state == self.STATE_CHARGE_WINDUP
                else self.ATTACK_COLOR
            )
            length = getattr(self, "TELEGRAPH_LENGTH", 260)
            end = (
                round(self.position.x + self.charge_direction.x * length),
                round(self.position.y + self.charge_direction.y * length),
            )
            pygame.draw.line(screen, color, center, end, 6)
            pygame.draw.circle(screen, color, center, self.radius + 8, 2)
            return

        if self.state in (self.STATE_SLAM_WINDUP, self.STATE_SLAM):
            color = (
                self.TELEGRAPH_COLOR
                if self.state == self.STATE_SLAM_WINDUP
                else self.ATTACK_COLOR
            )
            radius = getattr(self, "SLAM_RADIUS", self.radius + 30)
            width = 3 if self.state == self.STATE_SLAM_WINDUP else 5
            pygame.draw.circle(screen, color, center, radius, width)


class TikbalangBoss(Boss):
    """First Phase 14 boss.

    Separate from the legacy Phase 5 Tikbalang regular enemy.
    """

    BOSS_NAME = "Tikbalang Chieftain"
    RADIUS = 30
    SPEED = 105
    HEALTH = 36
    DETECTION_RADIUS = 360
    CONTACT_DAMAGE = 1
    POWER_ATTACK_DAMAGE = 2
    ATTACK_RADIUS = 0

    CHARGE_SPEED = 340
    CHARGE_WINDUP = 0.65
    CHARGE_ACTIVE = 0.40
    CHARGE_RECOVER = 0.85
    CHARGE_COOLDOWN = 3.0
    CHARGE_REACH = 10
    CHARGE_PREFERRED_DISTANCE = 120

    SLAM_WINDUP = 0.75
    SLAM_ACTIVE = 0.25
    SLAM_RECOVER = 0.90
    SLAM_COOLDOWN = 4.0
    SLAM_RADIUS = 110
    SLAM_RANGE = 105

    ATTACK_SPACING = 1.0
    RECOVERY_DURATION = 0.85
    INITIAL_COOLDOWNS = {"charge": 1.2, "slam": 1.8}

    COLOR = (150, 90, 55)
    OUTLINE_COLOR = (35, 25, 20)
    MANE_COLOR = (55, 40, 30)
    MUZZLE_COLOR = (205, 165, 110)
    EYE_COLOR = (255, 225, 130)
    HOOF_COLOR = (40, 30, 25)

    def _reset_runtime(self):
        super()._reset_runtime()
        self.attack_spacing_timer = 0.0

    def _update_state(self, dt, maze, player):
        self.attack_spacing_timer = max(
            0.0, self.attack_spacing_timer - dt
        )

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        detection_squared = (
            self.detection_radius * self.detection_radius
        )
        in_range = distance_squared <= detection_squared

        if self.state == self.STATE_PURSUIT:
            self.chasing = in_range
            if not in_range:
                return
            if distance_squared > 0:
                self._move_step(offset, self.speed, dt, maze)
            if self.attack_spacing_timer > 0:
                return
            offset = pygame.Vector2(
                player.position.x - self.position.x,
                player.position.y - self.position.y,
            )
            self._choose_attack(player, offset.length_squared())
            return

        if self.state == self.STATE_CHARGE_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.CHARGE_ACTIVE):
                self.attack_radius = self.CHARGE_REACH
                self._enter_state(self.STATE_CHARGE)
            return

        if self.state == self.STATE_CHARGE:
            self.chasing = True
            moved = self._move_step(
                self.charge_direction, self.CHARGE_SPEED, dt, maze
            )
            ended = self._update_active_attack(dt, 0.0)
            if ended or not moved:
                self._start_cooldown("charge", self.CHARGE_COOLDOWN)
                self._reset_attack_fields()
                self._enter_state(
                    self.STATE_CHARGE_RECOVER, self.CHARGE_RECOVER
                )
            return

        if self.state in (self.STATE_CHARGE_RECOVER,
                          self.STATE_SLAM_RECOVER):
            self.chasing = False
            self.state_timer = max(0.0, self.state_timer - dt)
            if self.state_timer == 0.0:
                self._reset_attack_fields()
                self._enter_state(self.STATE_PURSUIT)
            return

        if self.state == self.STATE_SLAM_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.SLAM_ACTIVE):
                self.attack_radius = self.SLAM_RADIUS
                self._enter_state(self.STATE_SLAM)
            return

        if self.state == self.STATE_SLAM:
            self.chasing = True
            ended = self._update_active_attack(dt, 0.0)
            if ended:
                self._start_cooldown("slam", self.SLAM_COOLDOWN)
                self._reset_attack_fields()
                self._enter_state(
                    self.STATE_SLAM_RECOVER, self.SLAM_RECOVER
                )

    def _choose_attack(self, player, distance_squared):
        distance = distance_squared ** 0.5
        charge_ready = self._cooldown_ready("charge")
        slam_ready = self._cooldown_ready("slam")

        if distance <= self.SLAM_RANGE and slam_ready:
            self._begin_slam()
        elif distance > self.CHARGE_PREFERRED_DISTANCE and charge_ready:
            self._begin_charge(player)
        elif slam_ready:
            self._begin_slam()
        elif charge_ready:
            self._begin_charge(player)

    def _begin_charge(self, player):
        self._face_player(player)
        self._begin_telegraph(self.CHARGE_WINDUP)
        self._enter_state(self.STATE_CHARGE_WINDUP, self.CHARGE_WINDUP)
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def _begin_slam(self):
        self._begin_telegraph(self.SLAM_WINDUP)
        self._enter_state(self.STATE_SLAM_WINDUP, self.SLAM_WINDUP)
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def draw_body(self, screen):
        x, y = round(self.position.x), round(self.position.y)
        r = self.radius

        pygame.draw.circle(screen, self.OUTLINE_COLOR, (x, y), r + 4)
        pygame.draw.circle(screen, self.COLOR, (x, y), r)

        pygame.draw.polygon(
            screen,
            self.MANE_COLOR,
            [
                (x - r, y - r // 3),
                (x - r // 2, y - r - r // 3),
                (x - r // 4, y - r // 3),
            ],
        )
        pygame.draw.polygon(
            screen,
            self.MANE_COLOR,
            [
                (x + r, y - r // 3),
                (x + r // 2, y - r - r // 3),
                (x + r // 4, y - r // 3),
            ],
        )

        pygame.draw.circle(
            screen,
            self.MUZZLE_COLOR,
            (x, y + r // 2),
            max(7, r // 2),
        )
        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x - r // 3, y - r // 4),
            max(3, r // 7),
        )
        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x + r // 3, y - r // 4),
            max(3, r // 7),
        )
        pygame.draw.rect(
            screen,
            self.HOOF_COLOR,
            pygame.Rect(x - r - 3, y + r - 6, 10, 8),
        )
        pygame.draw.rect(
            screen,
            self.HOOF_COLOR,
            pygame.Rect(x + r - 7, y + r - 6, 10, 8),
        )


class BungisngisBoss(Boss):
    """Level 2 bruiser boss with smash, rock, and shockwave attacks."""

    BOSS_NAME = "Bungisngis"

    STATE_SMASH_WINDUP = "smash_windup"
    STATE_SMASH = "smash"
    STATE_SMASH_RECOVER = "smash_recover"
    STATE_ROCK_WINDUP = "rock_windup"
    STATE_ROCK = "rock"
    STATE_ROCK_RECOVER = "rock_recover"
    STATE_SHOCKWAVE_WINDUP = "shockwave_windup"
    STATE_SHOCKWAVE = "shockwave"
    STATE_SHOCKWAVE_RECOVER = "shockwave_recover"

    RADIUS = 34
    SPEED = 90
    HEALTH = 56
    DETECTION_RADIUS = 400
    CONTACT_DAMAGE = 1
    POWER_ATTACK_DAMAGE = 2
    ATTACK_RADIUS = 0
    ATTACK_SPACING = 1.2
    RECOVERY_DURATION = 1.0
    INITIAL_COOLDOWNS = {"smash": 1.0, "rock": 1.8, "shockwave": 3.0}

    SMASH_DAMAGE = 2
    SMASH_TRIGGER_DISTANCE = 120
    SMASH_RADIUS = 120
    SMASH_WINDUP = 0.85
    SMASH_ACTIVE = 0.25
    SMASH_RECOVER = 1.10
    SMASH_COOLDOWN = 4.5

    ROCK_DAMAGE = 1
    ROCK_RANGE = 400
    ROCK_IMPACT_RADIUS = 50
    ROCK_WINDUP = 0.75
    ROCK_ACTIVE = 0.60
    ROCK_RECOVER = 0.80
    ROCK_COOLDOWN = 4.0

    SHOCKWAVE_DAMAGE = 2
    SHOCKWAVE_MAX_RADIUS = 260
    SHOCKWAVE_BAND = 30
    SHOCKWAVE_WINDUP = 0.95
    SHOCKWAVE_ACTIVE = 0.85
    SHOCKWAVE_RECOVER = 1.20
    SHOCKWAVE_COOLDOWN = 6.5

    WINDUP_RECOVERY = {
        STATE_SMASH_WINDUP: STATE_SMASH_RECOVER,
        STATE_ROCK_WINDUP: STATE_ROCK_RECOVER,
        STATE_SHOCKWAVE_WINDUP: STATE_SHOCKWAVE_RECOVER,
    }
    ACTIVE_RECOVERY = {
        STATE_SMASH: STATE_SMASH_RECOVER,
        STATE_ROCK: STATE_ROCK_RECOVER,
        STATE_SHOCKWAVE: STATE_SHOCKWAVE_RECOVER,
    }
    RECOVERY_TO_PURSUIT = {
        STATE_SMASH_RECOVER: Boss.STATE_PURSUIT,
        STATE_ROCK_RECOVER: Boss.STATE_PURSUIT,
        STATE_SHOCKWAVE_RECOVER: Boss.STATE_PURSUIT,
    }
    ATTACK_KEYS = {
        STATE_SMASH: "smash",
        STATE_ROCK: "rock",
        STATE_SHOCKWAVE: "shockwave",
    }
    COOLDOWN_ATTRS = {
        STATE_SMASH: "SMASH_COOLDOWN",
        STATE_ROCK: "ROCK_COOLDOWN",
        STATE_SHOCKWAVE: "SHOCKWAVE_COOLDOWN",
    }

    ROCK_TELEGRAPH_COLOR = (255, 190, 80)
    ROCK_COLOR = (125, 105, 85)
    ROCK_OUTLINE_COLOR = (55, 45, 40)
    SHOCKWAVE_TELEGRAPH_COLOR = (150, 225, 255)
    SHOCKWAVE_COLOR = (110, 210, 255)
    SKIN_COLOR = (115, 145, 85)
    OUTLINE_COLOR = (35, 55, 35)
    BELLY_COLOR = (165, 185, 110)
    EYE_COLOR = (255, 235, 140)
    MOUTH_COLOR = (80, 45, 45)
    TOOTH_COLOR = (245, 240, 220)

    def _reset_runtime(self):
        super()._reset_runtime()
        self.attack_spacing_timer = 0.0

    def _reset_attack_fields(self):
        super()._reset_attack_fields()
        self.smash_hit_registered = False
        self.smash_impact_window = False

        self.rock_target = None
        self.rock_start = pygame.Vector2(self.position)
        self.rock_position = pygame.Vector2(self.position)
        self.rock_direction = pygame.Vector2(1, 0)
        self.rock_progress = 0.0
        self.rock_impact_ready = False
        self.rock_hit_registered = False
        self.rock_impact_window = False

        self.shockwave_radius = 0.0
        self.shockwave_progress = 0.0
        self.shockwave_hit_registered = False
        self.shockwave_impact_window = False

    def _attack_key_for_state(self, state):
        return self.ATTACK_KEYS.get(state, "")

    def _cooldown_for_state(self, state):
        attribute = self.COOLDOWN_ATTRS.get(state)
        if attribute is None:
            return 0.0
        return getattr(self, attribute, 0.0)

    def _circle_hits(self, player, center, radius):
        dx = player.position.x - center.x
        dy = player.position.y - center.y
        return dx * dx + dy * dy <= radius * radius

    def _ring_hits(self, player):
        dx = player.position.x - self.position.x
        dy = player.position.y - self.position.y
        distance = (dx * dx + dy * dy) ** 0.5
        inner = max(0.0, self.shockwave_radius - self.SHOCKWAVE_BAND / 2)
        outer = self.shockwave_radius + self.SHOCKWAVE_BAND / 2
        return inner <= distance <= outer

    @property
    def current_contact_damage(self):
        if self.state == self.STATE_SMASH:
            return self.SMASH_DAMAGE
        if self.state == self.STATE_ROCK and self.rock_impact_ready:
            return self.ROCK_DAMAGE
        if self.state == self.STATE_SHOCKWAVE:
            return self.SHOCKWAVE_DAMAGE
        return self.contact_damage

    def hits_player(self, player):
        if player is None or not self.is_engaged:
            return False

        state = self.state
        if state == self.STATE_SMASH:
            if self.smash_hit_registered:
                return False
            if self._circle_hits(player, self.position, self.SMASH_RADIUS):
                self.smash_hit_registered = True
                return True
            return False

        if state == self.STATE_ROCK and self.rock_impact_ready:
            if self.rock_hit_registered:
                return False
            if (self.rock_position is not None
                    and self._circle_hits(
                        player, self.rock_position, self.ROCK_IMPACT_RADIUS
                    )):
                self.rock_hit_registered = True
                return True
            return False

        if state == self.STATE_SHOCKWAVE:
            if self.shockwave_hit_registered:
                return False
            if self._ring_hits(player):
                self.shockwave_hit_registered = True
                return True
            return False

        return super().hits_player(player)

    def _update_state(self, dt, maze, player):
        self.attack_spacing_timer = max(
            0.0, self.attack_spacing_timer - dt
        )

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        detection_squared = (
            self.detection_radius * self.detection_radius
        )
        in_range = distance_squared <= detection_squared

        if self.state == self.STATE_PURSUIT:
            self.chasing = in_range
            if not in_range:
                return
            if distance_squared > 0:
                self._move_step(offset, self.speed, dt, maze)
            if self.attack_spacing_timer > 0:
                return
            offset = pygame.Vector2(
                player.position.x - self.position.x,
                player.position.y - self.position.y,
            )
            self._choose_attack(player, offset.length())
            return

        if self.state in (
                self.STATE_SMASH_RECOVER,
                self.STATE_ROCK_RECOVER,
                self.STATE_SHOCKWAVE_RECOVER):
            self.chasing = False
            self.state_timer = max(0.0, self.state_timer - dt)
            if self.state_timer == 0.0:
                self._reset_attack_fields()
                self._enter_state(self.STATE_PURSUIT)
            return

        if self.state == self.STATE_SMASH_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.SMASH_ACTIVE):
                self.smash_hit_registered = False
                self.smash_impact_window = False
                self.attack_radius = self.SMASH_RADIUS
                self._enter_state(self.STATE_SMASH, self.SMASH_ACTIVE)
            return

        if self.state == self.STATE_SMASH:
            self.chasing = True
            ended = self._update_active_attack(dt, 0.0)
            if ended and not self.smash_impact_window:
                self.smash_impact_window = True
                return
            if self.smash_impact_window and not self.attack_active:
                self._finish_smash()
            return

        if self.state == self.STATE_ROCK_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.ROCK_ACTIVE):
                self.attack_radius = self.ROCK_IMPACT_RADIUS
                self._enter_state(self.STATE_ROCK, self.ROCK_ACTIVE)
            return

        if self.state == self.STATE_ROCK:
            self.chasing = True
            self._update_rock(dt)
            ended = self._update_active_attack(dt, 0.0)
            if self.rock_progress >= 1.0:
                self.rock_impact_ready = True
            if ended and not self.rock_impact_window:
                self.rock_impact_window = True
                return
            if self.rock_impact_window and not self.attack_active:
                self._finish_rock()
            return

        if self.state == self.STATE_SHOCKWAVE_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.SHOCKWAVE_ACTIVE):
                self.shockwave_hit_registered = False
                self.shockwave_impact_window = False
                self.attack_radius = self.SHOCKWAVE_MAX_RADIUS
                self._enter_state(self.STATE_SHOCKWAVE, self.SHOCKWAVE_ACTIVE)
            return

        if self.state == self.STATE_SHOCKWAVE:
            self.chasing = True
            self._update_shockwave(dt)
            ended = self._update_active_attack(dt, 0.0)
            if ended and not self.shockwave_impact_window:
                self.shockwave_impact_window = True
                return
            if self.shockwave_impact_window and not self.attack_active:
                self._finish_shockwave()
            return

    def _choose_attack(self, player, distance):
        if (distance <= self.SMASH_TRIGGER_DISTANCE
                and self._cooldown_ready("smash")):
            self._begin_smash()
            return

        if (distance <= self.ROCK_RANGE
                and self._cooldown_ready("rock")):
            self._begin_rock(player)
            return

        if (distance <= self.SHOCKWAVE_MAX_RADIUS
                and self._cooldown_ready("shockwave")):
            self._begin_shockwave()
            return

    def _begin_smash(self):
        self._begin_telegraph(self.SMASH_WINDUP)
        self._enter_state(self.STATE_SMASH_WINDUP, self.SMASH_WINDUP)
        self.smash_hit_registered = False
        self.smash_impact_window = False
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def _begin_rock(self, player):
        self.rock_target = pygame.Vector2(
            player.position.x, player.position.y
        )
        self.rock_start = self.position.copy()
        self.rock_position = self.rock_start.copy()
        offset = self.rock_target - self.rock_start
        if offset.length_squared() > 0:
            self.rock_direction = offset.normalize()
        else:
            self.rock_direction = pygame.Vector2(1, 0)
        self.rock_progress = 0.0
        self.rock_impact_ready = False
        self.rock_hit_registered = False
        self.rock_impact_window = False
        self._begin_telegraph(self.ROCK_WINDUP)
        self._enter_state(self.STATE_ROCK_WINDUP, self.ROCK_WINDUP)
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def _begin_shockwave(self):
        self.shockwave_radius = 0.0
        self.shockwave_progress = 0.0
        self.shockwave_hit_registered = False
        self.shockwave_impact_window = False
        self._begin_telegraph(self.SHOCKWAVE_WINDUP)
        self._enter_state(
            self.STATE_SHOCKWAVE_WINDUP, self.SHOCKWAVE_WINDUP
        )
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def _update_rock(self, dt):
        if self.rock_target is None:
            return
        self.rock_progress = min(
            1.0, self.rock_progress + dt / self.ROCK_ACTIVE
        )
        self.rock_position = (
            self.rock_start
            + (self.rock_target - self.rock_start) * self.rock_progress
        )
        if self.rock_progress >= 1.0:
            self.rock_position = self.rock_target.copy()
            self.rock_impact_ready = True

    def _update_shockwave(self, dt):
        self.shockwave_progress = min(
            1.0, self.shockwave_progress + dt / self.SHOCKWAVE_ACTIVE
        )
        self.shockwave_radius = (
            self.SHOCKWAVE_MAX_RADIUS * self.shockwave_progress
        )

    def _finish_smash(self):
        self._start_cooldown("smash", self.SMASH_COOLDOWN)
        self._reset_attack_fields()
        self._enter_state(self.STATE_SMASH_RECOVER, self.SMASH_RECOVER)

    def _finish_rock(self):
        self._start_cooldown("rock", self.ROCK_COOLDOWN)
        self._reset_attack_fields()
        self._enter_state(self.STATE_ROCK_RECOVER, self.ROCK_RECOVER)

    def _finish_shockwave(self):
        self._start_cooldown("shockwave", self.SHOCKWAVE_COOLDOWN)
        self._reset_attack_fields()
        self._enter_state(
            self.STATE_SHOCKWAVE_RECOVER, self.SHOCKWAVE_RECOVER
        )

    def _draw_telegraphs(self, screen):
        if not self.active:
            return

        center = (round(self.position.x), round(self.position.y))
        state = self.state

        if state == self.STATE_SMASH_WINDUP:
            pygame.draw.circle(
                screen, self.TELEGRAPH_COLOR, center, self.SMASH_RADIUS, 4
            )
            pygame.draw.circle(
                screen, self.TELEGRAPH_COLOR, center, self.radius + 8, 2
            )
            return

        if state == self.STATE_SMASH:
            pygame.draw.circle(
                screen, self.ATTACK_COLOR, center, self.SMASH_RADIUS, 6
            )
            return

        if state == self.STATE_ROCK_WINDUP and self.rock_target is not None:
            target = (round(self.rock_target.x), round(self.rock_target.y))
            pygame.draw.line(
                screen, self.ROCK_TELEGRAPH_COLOR, center, target, 2
            )
            pygame.draw.circle(
                screen,
                self.ROCK_TELEGRAPH_COLOR,
                target,
                self.ROCK_IMPACT_RADIUS,
                3,
            )
            pygame.draw.circle(
                screen, self.ROCK_TELEGRAPH_COLOR, target, 6, 2
            )
            return

        if state == self.STATE_ROCK:
            if self.rock_target is not None:
                target = (
                    round(self.rock_target.x),
                    round(self.rock_target.y),
                )
                pygame.draw.circle(
                    screen,
                    self.ROCK_TELEGRAPH_COLOR,
                    target,
                    self.ROCK_IMPACT_RADIUS,
                    2,
                )
            if self.rock_position is not None:
                rock = (
                    round(self.rock_position.x),
                    round(self.rock_position.y),
                )
                pygame.draw.circle(screen, self.ROCK_OUTLINE_COLOR, rock, 14)
                pygame.draw.circle(screen, self.ROCK_COLOR, rock, 11)
            return

        if state == self.STATE_SHOCKWAVE_WINDUP:
            pygame.draw.circle(
                screen,
                self.SHOCKWAVE_TELEGRAPH_COLOR,
                center,
                self.SHOCKWAVE_MAX_RADIUS,
                3,
            )
            pygame.draw.circle(
                screen,
                self.SHOCKWAVE_TELEGRAPH_COLOR,
                center,
                self.radius + 10,
                2,
            )
            return

        if state == self.STATE_SHOCKWAVE:
            outer = round(
                self.shockwave_radius + self.SHOCKWAVE_BAND / 2
            )
            inner = max(
                1,
                round(self.shockwave_radius - self.SHOCKWAVE_BAND / 2),
            )
            pygame.draw.circle(
                screen, self.SHOCKWAVE_COLOR, center, outer, 5
            )
            pygame.draw.circle(
                screen, self.SHOCKWAVE_COLOR, center, inner, 5
            )

    def draw_body(self, screen):
        x, y = round(self.position.x), round(self.position.y)
        r = self.radius

        pygame.draw.circle(screen, self.OUTLINE_COLOR, (x, y), r + 4)
        pygame.draw.circle(screen, self.SKIN_COLOR, (x, y), r)
        pygame.draw.ellipse(
            screen,
            self.BELLY_COLOR,
            pygame.Rect(x - r // 2, y - r // 4, r, r + r // 2),
        )

        pygame.draw.ellipse(
            screen,
            self.MOUTH_COLOR,
            pygame.Rect(x - r // 2, y + r // 6, r, max(8, r // 2)),
        )
        pygame.draw.rect(
            screen,
            self.TOOTH_COLOR,
            pygame.Rect(x - r // 3, y + r // 6, 6, 6),
        )
        pygame.draw.rect(
            screen,
            self.TOOTH_COLOR,
            pygame.Rect(x + r // 6, y + r // 6, 6, 6),
        )

        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x - r // 3, y - r // 4),
            max(4, r // 6),
        )
        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x + r // 3, y - r // 4),
            max(4, r // 6),
        )
        pygame.draw.circle(
            screen,
            self.OUTLINE_COLOR,
            (x - r // 3, y - r // 4),
            max(2, r // 12),
        )
        pygame.draw.circle(
            screen,
            self.OUTLINE_COLOR,
            (x + r // 3, y - r // 4),
            max(2, r // 12),
        )


class BatibatBoss(Boss):
    """Level 3 area-control boss with slam, pulse, and sleep attacks."""

    BOSS_NAME = "Batibat"

    STATE_PULSE_WINDUP = "pulse_windup"
    STATE_PULSE = "pulse"
    STATE_PULSE_RECOVER = "pulse_recover"
    STATE_SLEEP_WINDUP = "sleep_windup"
    STATE_SLEEP = "sleep"
    STATE_SLEEP_RECOVER = "sleep_recover"

    RADIUS = 38
    SPEED = 62
    HEALTH = 72
    DETECTION_RADIUS = 380
    CONTACT_DAMAGE = 1
    ATTACK_RADIUS = 0
    ATTACK_SPACING = 1.4
    RECOVERY_DURATION = 1.1
    INITIAL_COOLDOWNS = {"slam": 1.5, "pulse": 2.8, "sleep": 4.0}

    SLAM_DAMAGE = 2
    SLAM_RADIUS = 135
    SLAM_RANGE = 125
    SLAM_WINDUP = 0.95
    SLAM_ACTIVE = 0.22
    SLAM_RECOVER = 1.25
    SLAM_COOLDOWN = 5.2

    PULSE_DAMAGE = 1
    PULSE_MAX_RADIUS = 175
    PULSE_BAND = 34
    PULSE_TRIGGER_DISTANCE = 175
    PULSE_WINDUP = 0.75
    PULSE_ACTIVE = 0.55
    PULSE_RECOVER = 1.15
    PULSE_COOLDOWN = 4.6

    SLEEP_DAMAGE = 0
    SLEEP_RADIUS = 150
    SLEEP_DURATION = 1.4
    SLEEP_WINDUP = 1.05
    SLEEP_ACTIVE = 0.35
    SLEEP_RECOVER = 1.30
    SLEEP_COOLDOWN = 7.0

    WINDUP_RECOVERY = {
        Boss.STATE_SLAM_WINDUP: Boss.STATE_SLAM_RECOVER,
        STATE_PULSE_WINDUP: STATE_PULSE_RECOVER,
        STATE_SLEEP_WINDUP: STATE_SLEEP_RECOVER,
    }
    ACTIVE_RECOVERY = {
        Boss.STATE_SLAM: Boss.STATE_SLAM_RECOVER,
        STATE_PULSE: STATE_PULSE_RECOVER,
        STATE_SLEEP: STATE_SLEEP_RECOVER,
    }
    RECOVERY_TO_PURSUIT = {
        Boss.STATE_SLAM_RECOVER: Boss.STATE_PURSUIT,
        STATE_PULSE_RECOVER: Boss.STATE_PURSUIT,
        STATE_SLEEP_RECOVER: Boss.STATE_PURSUIT,
    }
    ATTACK_KEYS = {
        Boss.STATE_SLAM: "slam",
        STATE_PULSE: "pulse",
        STATE_SLEEP: "sleep",
    }
    COOLDOWN_ATTRS = {
        Boss.STATE_SLAM: "SLAM_COOLDOWN",
        STATE_PULSE: "PULSE_COOLDOWN",
        STATE_SLEEP: "SLEEP_COOLDOWN",
    }

    TELEGRAPH_COLOR = (255, 120, 120)
    ATTACK_COLOR = (255, 230, 150)
    PULSE_TELEGRAPH_COLOR = (160, 220, 255)
    PULSE_COLOR = (120, 200, 255)
    SLEEP_TELEGRAPH_COLOR = (210, 165, 255)
    SLEEP_COLOR = (190, 150, 245)
    OUTLINE_COLOR = (30, 22, 45)
    SKIN_COLOR = (92, 70, 120)
    BELLY_COLOR = (130, 105, 155)
    EYE_COLOR = (245, 235, 190)
    MOUTH_COLOR = (55, 35, 65)
    CAP_COLOR = (65, 45, 100)

    def _reset_runtime(self):
        super()._reset_runtime()
        self.attack_spacing_timer = 0.0

    def _reset_attack_fields(self):
        super()._reset_attack_fields()
        self.slam_hit_registered = False
        self.pulse_radius = 0.0
        self.pulse_progress = 0.0
        self.pulse_hit_registered = False
        self.sleep_hit_registered = False

    def _attack_key_for_state(self, state):
        return self.ATTACK_KEYS.get(state, "")

    def _cooldown_for_state(self, state):
        attribute = self.COOLDOWN_ATTRS.get(state)
        if attribute is None:
            return 0.0
        return getattr(self, attribute, 0.0)

    @property
    def current_contact_damage(self):
        if self.state == Boss.STATE_SLAM:
            return self.SLAM_DAMAGE
        if self.state == self.STATE_PULSE:
            return self.PULSE_DAMAGE
        if self.state == self.STATE_SLEEP:
            return self.SLEEP_DAMAGE
        return self.contact_damage

    def _circle_hits(self, player, center, radius):
        dx = player.position.x - center.x
        dy = player.position.y - center.y
        return dx * dx + dy * dy <= radius * radius

    def _ring_hits(self, player):
        dx = player.position.x - self.position.x
        dy = player.position.y - self.position.y
        distance = (dx * dx + dy * dy) ** 0.5
        inner = max(0.0, self.pulse_radius - self.PULSE_BAND / 2)
        outer = self.pulse_radius + self.PULSE_BAND / 2
        return inner <= distance <= outer

    def hits_player(self, player):
        if player is None or not self.is_engaged:
            return False

        state = self.state
        if state == Boss.STATE_SLAM:
            if self.slam_hit_registered:
                return False
            if self._circle_hits(player, self.position, self.SLAM_RADIUS):
                self.slam_hit_registered = True
                return True
            return False

        if state == self.STATE_PULSE:
            if self.pulse_hit_registered:
                return False
            if self._ring_hits(player):
                self.pulse_hit_registered = True
                return True
            return False

        if state == self.STATE_SLEEP:
            if self.sleep_hit_registered:
                return False
            if self._circle_hits(player, self.position, self.SLEEP_RADIUS):
                self.sleep_hit_registered = True
                player.apply_sleep(self.SLEEP_DURATION)
                return False
            return False

        return super().hits_player(player)

    def _update_state(self, dt, maze, player):
        self.attack_spacing_timer = max(
            0.0, self.attack_spacing_timer - dt
        )

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        detection_squared = (
            self.detection_radius * self.detection_radius
        )
        in_range = distance_squared <= detection_squared

        if self.state == Boss.STATE_PURSUIT:
            self.chasing = in_range
            if not in_range:
                return
            if distance_squared > 0:
                self._move_step(offset, self.speed, dt, maze)
            if self.attack_spacing_timer > 0:
                return
            offset = pygame.Vector2(
                player.position.x - self.position.x,
                player.position.y - self.position.y,
            )
            self._choose_attack(offset.length())
            return

        if self.state in (
                Boss.STATE_SLAM_RECOVER,
                self.STATE_PULSE_RECOVER,
                self.STATE_SLEEP_RECOVER):
            self.chasing = False
            self.state_timer = max(0.0, self.state_timer - dt)
            if self.state_timer == 0.0:
                self._reset_attack_fields()
                self._enter_state(Boss.STATE_PURSUIT)
            return

        if self.state == Boss.STATE_SLAM_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.SLAM_ACTIVE):
                self.slam_hit_registered = False
                self.attack_radius = self.SLAM_RADIUS
                self._enter_state(Boss.STATE_SLAM, self.SLAM_ACTIVE)
            return

        if self.state == Boss.STATE_SLAM:
            self.chasing = True
            ended = self._update_active_attack(dt, 0.0)
            if ended:
                self._finish_attack(
                    "slam",
                    self.SLAM_COOLDOWN,
                    Boss.STATE_SLAM_RECOVER,
                    self.SLAM_RECOVER,
                )
            return

        if self.state == self.STATE_PULSE_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.PULSE_ACTIVE):
                self.pulse_radius = 0.0
                self.pulse_progress = 0.0
                self.pulse_hit_registered = False
                self.attack_radius = self.PULSE_MAX_RADIUS
                self._enter_state(self.STATE_PULSE, self.PULSE_ACTIVE)
            return

        if self.state == self.STATE_PULSE:
            self.chasing = True
            self._update_pulse(dt)
            ended = self._update_active_attack(dt, 0.0)
            if ended:
                self._finish_attack(
                    "pulse",
                    self.PULSE_COOLDOWN,
                    self.STATE_PULSE_RECOVER,
                    self.PULSE_RECOVER,
                )
            return

        if self.state == self.STATE_SLEEP_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.SLEEP_ACTIVE):
                self.sleep_hit_registered = False
                self.attack_radius = self.SLEEP_RADIUS
                self._enter_state(self.STATE_SLEEP, self.SLEEP_ACTIVE)
            return

        if self.state == self.STATE_SLEEP:
            self.chasing = True
            ended = self._update_active_attack(dt, 0.0)
            if ended:
                self._finish_attack(
                    "sleep",
                    self.SLEEP_COOLDOWN,
                    self.STATE_SLEEP_RECOVER,
                    self.SLEEP_RECOVER,
                )

    def _finish_attack(self, key, cooldown, recovery_state, duration):
        self._start_cooldown(key, cooldown)
        self._reset_attack_fields()
        self._enter_state(recovery_state, duration)

    def _choose_attack(self, distance):
        if distance <= self.SLEEP_RADIUS and self._cooldown_ready("sleep"):
            self._begin_sleep()
            return
        if distance <= self.SLAM_RANGE and self._cooldown_ready("slam"):
            self._begin_slam()
            return
        if (distance <= self.PULSE_TRIGGER_DISTANCE
                and self._cooldown_ready("pulse")):
            self._begin_pulse()

    def _begin_slam(self):
        self._begin_telegraph(self.SLAM_WINDUP)
        self._enter_state(Boss.STATE_SLAM_WINDUP, self.SLAM_WINDUP)
        self.slam_hit_registered = False
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def _begin_pulse(self):
        self.pulse_radius = 0.0
        self.pulse_progress = 0.0
        self.pulse_hit_registered = False
        self._begin_telegraph(self.PULSE_WINDUP)
        self._enter_state(self.STATE_PULSE_WINDUP, self.PULSE_WINDUP)
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def _begin_sleep(self):
        self.sleep_hit_registered = False
        self._begin_telegraph(self.SLEEP_WINDUP)
        self._enter_state(self.STATE_SLEEP_WINDUP, self.SLEEP_WINDUP)
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def _update_pulse(self, dt):
        self.pulse_progress = min(
            1.0, self.pulse_progress + dt / self.PULSE_ACTIVE
        )
        self.pulse_radius = self.PULSE_MAX_RADIUS * self.pulse_progress

    def _draw_telegraphs(self, screen):
        if not self.active:
            return

        center = (round(self.position.x), round(self.position.y))
        state = self.state

        if state in (Boss.STATE_SLAM_WINDUP, Boss.STATE_SLAM):
            super()._draw_telegraphs(screen)
            return

        if state == self.STATE_PULSE_WINDUP:
            pygame.draw.circle(
                screen,
                self.PULSE_TELEGRAPH_COLOR,
                center,
                self.PULSE_MAX_RADIUS,
                3,
            )
            pygame.draw.circle(
                screen,
                self.PULSE_TELEGRAPH_COLOR,
                center,
                self.radius + 10,
                2,
            )
            return

        if state == self.STATE_PULSE:
            outer = round(self.pulse_radius + self.PULSE_BAND / 2)
            inner = max(
                1,
                round(self.pulse_radius - self.PULSE_BAND / 2),
            )
            pygame.draw.circle(screen, self.PULSE_COLOR, center, outer, 5)
            pygame.draw.circle(screen, self.PULSE_COLOR, center, inner, 5)
            return

        if state == self.STATE_SLEEP_WINDUP:
            pygame.draw.circle(
                screen,
                self.SLEEP_TELEGRAPH_COLOR,
                center,
                self.SLEEP_RADIUS,
                4,
            )
            pygame.draw.circle(
                screen,
                self.SLEEP_TELEGRAPH_COLOR,
                center,
                self.radius + 12,
                2,
            )
            return

        if state == self.STATE_SLEEP:
            pygame.draw.circle(
                screen,
                self.SLEEP_COLOR,
                center,
                self.SLEEP_RADIUS,
                6,
            )

    def draw_body(self, screen):
        x, y = round(self.position.x), round(self.position.y)
        r = self.radius

        pygame.draw.circle(screen, self.OUTLINE_COLOR, (x, y), r + 4)
        pygame.draw.circle(screen, self.SKIN_COLOR, (x, y), r)
        pygame.draw.ellipse(
            screen,
            self.BELLY_COLOR,
            pygame.Rect(x - r // 2, y - r // 6, r, r + r // 3),
        )

        pygame.draw.polygon(
            screen,
            self.CAP_COLOR,
            [
                (x - r // 2, y - r // 2),
                (x + r // 3, y - r - r // 3),
                (x + r // 2, y - r // 4),
            ],
        )
        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x - r // 3, y - r // 5),
            max(3, r // 12),
        )
        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x + r // 3, y - r // 5),
            max(3, r // 12),
        )
        pygame.draw.ellipse(
            screen,
            self.MOUTH_COLOR,
            pygame.Rect(x - r // 4, y + r // 4, r // 2, max(6, r // 5)),
        )


class MinokawaBoss(Boss):
    """Level 4 aerial boss with dive, feather, and eclipse attacks."""

    BOSS_NAME = "Minokawa"

    STATE_SKY_WINDUP = "sky_windup"
    STATE_DIVE_WINDUP = "dive_windup"
    STATE_DIVE = "dive"
    STATE_DIVE_RECOVER = "dive_recover"
    STATE_FEATHER_WINDUP = "feather_windup"
    STATE_FEATHER = "feather"
    STATE_FEATHER_RECOVER = "feather_recover"
    STATE_ECLIPSE_WINDUP = "eclipse_windup"
    STATE_ECLIPSE = "eclipse"
    STATE_ECLIPSE_RECOVER = "eclipse_recover"

    RADIUS = 34
    SPEED = 96
    HEALTH = 88
    FLIGHT_SPEED = 200
    DETECTION_RADIUS = 430
    CONTACT_DAMAGE = 1
    ATTACK_RADIUS = 0
    ATTACK_SPACING = 1.2
    RECOVERY_DURATION = 1.0
    INITIAL_COOLDOWNS = {
        "dive": 2.0,
        "feather": 2.8,
        "eclipse": 4.0,
    }

    SKY_WINDUP = 0.70
    DIVE_WINDUP = 0.55
    DIVE_ACTIVE = 0.40
    DIVE_RECOVER = 1.05
    DIVE_COOLDOWN = 5.5
    DIVE_DAMAGE = 2
    DIVE_SPEED = 330
    DIVE_RANGE = 430
    DIVE_IMPACT_RADIUS = 70
    DIVE_STAGE_OFFSET = 220
    DIVE_TRIGGER_DISTANCE = 260

    FEATHER_COUNT = 5
    FEATHER_SPREAD = 0.45
    FEATHER_DAMAGE = 1
    FEATHER_SPEED = 300
    FEATHER_RADIUS = 10
    FEATHER_RANGE = 420
    FEATHER_WINDUP = 0.70
    FEATHER_ACTIVE = 0.80
    FEATHER_RECOVER = 0.95
    FEATHER_COOLDOWN = 4.8
    FEATHER_TRIGGER_DISTANCE = 420

    ECLIPSE_DAMAGE = 2
    ECLIPSE_MAX_RANGE = 360
    ECLIPSE_WIDTH = 100
    ECLIPSE_BAND = 42
    ECLIPSE_WINDUP = 1.00
    ECLIPSE_ACTIVE = 0.75
    ECLIPSE_RECOVER = 1.20
    ECLIPSE_COOLDOWN = 6.5
    ECLIPSE_TRIGGER_DISTANCE = 360

    WINDUP_RECOVERY = {
        STATE_SKY_WINDUP: STATE_DIVE_RECOVER,
        STATE_DIVE_WINDUP: STATE_DIVE_RECOVER,
        STATE_FEATHER_WINDUP: STATE_FEATHER_RECOVER,
        STATE_ECLIPSE_WINDUP: STATE_ECLIPSE_RECOVER,
    }
    ACTIVE_RECOVERY = {
        STATE_DIVE: STATE_DIVE_RECOVER,
        STATE_FEATHER: STATE_FEATHER_RECOVER,
        STATE_ECLIPSE: STATE_ECLIPSE_RECOVER,
    }
    RECOVERY_TO_PURSUIT = {
        STATE_DIVE_RECOVER: Boss.STATE_PURSUIT,
        STATE_FEATHER_RECOVER: Boss.STATE_PURSUIT,
        STATE_ECLIPSE_RECOVER: Boss.STATE_PURSUIT,
    }
    ATTACK_KEYS = {
        STATE_DIVE: "dive",
        STATE_FEATHER: "feather",
        STATE_ECLIPSE: "eclipse",
    }
    COOLDOWN_ATTRS = {
        STATE_DIVE: "DIVE_COOLDOWN",
        STATE_FEATHER: "FEATHER_COOLDOWN",
        STATE_ECLIPSE: "ECLIPSE_COOLDOWN",
    }

    DIVE_TELEGRAPH_COLOR = (255, 185, 120)
    DIVE_COLOR = (255, 235, 175)
    FEATHER_TELEGRAPH_COLOR = (190, 210, 255)
    FEATHER_COLOR = (235, 245, 255)
    FEATHER_OUTLINE_COLOR = (85, 105, 155)
    ECLIPSE_TELEGRAPH_COLOR = (185, 120, 255)
    ECLIPSE_COLOR = (225, 180, 255)
    OUTLINE_COLOR = (25, 28, 52)
    PLUMAGE_COLOR = (90, 110, 180)
    WING_COLOR = (60, 78, 145)
    BELLY_COLOR = (170, 190, 230)
    BEAK_COLOR = (255, 205, 95)
    EYE_COLOR = (255, 245, 210)

    def _reset_runtime(self):
        super()._reset_runtime()
        self.attack_spacing_timer = 0.0

    def _reset_attack_fields(self):
        super()._reset_attack_fields()
        self.sky_stage_target = None
        self.dive_target = None
        self.dive_hit_registered = False

        self.feather_target = None
        self.feathers = []

        self.eclipse_origin = pygame.Vector2(self.position)
        self.eclipse_direction = pygame.Vector2(1, 0)
        self.eclipse_progress = 0.0
        self.eclipse_distance = 0.0
        self.eclipse_hit_registered = False

    def _attack_key_for_state(self, state):
        return self.ATTACK_KEYS.get(state, "")

    def _cooldown_for_state(self, state):
        attribute = self.COOLDOWN_ATTRS.get(state)
        if attribute is None:
            return 0.0
        return getattr(self, attribute, 0.0)

    @property
    def current_contact_damage(self):
        if self.state == self.STATE_DIVE:
            return self.DIVE_DAMAGE
        if self.state == self.STATE_FEATHER:
            return self.FEATHER_DAMAGE
        if self.state == self.STATE_ECLIPSE:
            return self.ECLIPSE_DAMAGE
        return self.contact_damage

    def _circle_hits(self, player, center, radius):
        dx = player.position.x - center.x
        dy = player.position.y - center.y
        return dx * dx + dy * dy <= radius * radius

    def _lane_hits(self, player):
        offset = player.position - self.eclipse_origin
        along = offset.dot(self.eclipse_direction)
        if along < 0.0 or along > self.ECLIPSE_MAX_RANGE:
            return False
        if abs(along - self.eclipse_distance) > self.ECLIPSE_BAND / 2:
            return False
        perpendicular = abs(
            offset.x * self.eclipse_direction.y
            - offset.y * self.eclipse_direction.x
        )
        return perpendicular <= self.ECLIPSE_WIDTH / 2

    def hits_player(self, player):
        if player is None or not self.is_engaged:
            return False

        state = self.state
        if state == self.STATE_DIVE:
            if self.dive_hit_registered:
                return False
            if self._circle_hits(
                    player, self.position, self.DIVE_IMPACT_RADIUS):
                self.dive_hit_registered = True
                return True
            return False

        if state == self.STATE_FEATHER:
            for feather in self.feathers:
                if not feather["active"] or feather["hit_registered"]:
                    continue
                reach = self.FEATHER_RADIUS + player.radius
                if self._circle_hits(player, feather["position"], reach):
                    feather["hit_registered"] = True
                    return True
            return False

        if state == self.STATE_ECLIPSE:
            if self.eclipse_hit_registered:
                return False
            if self._lane_hits(player):
                self.eclipse_hit_registered = True
                return True
            return False

        return super().hits_player(player)

    def _update_state(self, dt, maze, player):
        self.attack_spacing_timer = max(
            0.0, self.attack_spacing_timer - dt
        )

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        detection_squared = (
            self.detection_radius * self.detection_radius
        )
        in_range = distance_squared <= detection_squared

        if self.state == Boss.STATE_PURSUIT:
            self.chasing = in_range
            if not in_range:
                return
            if distance_squared > 0:
                self._move_step(offset, self.speed, dt, maze)
            if self.attack_spacing_timer > 0:
                return
            offset = pygame.Vector2(
                player.position.x - self.position.x,
                player.position.y - self.position.y,
            )
            self._choose_attack(player, offset.length())
            return

        if self.state in (
                self.STATE_DIVE_RECOVER,
                self.STATE_FEATHER_RECOVER,
                self.STATE_ECLIPSE_RECOVER):
            self.chasing = False
            self.state_timer = max(0.0, self.state_timer - dt)
            if self.state_timer == 0.0:
                self._reset_attack_fields()
                self._enter_state(Boss.STATE_PURSUIT)
            return

        if self.state == self.STATE_SKY_WINDUP:
            self.chasing = True
            if self.sky_stage_target is not None:
                self._move_step(
                    self.sky_stage_target - self.position,
                    self.FLIGHT_SPEED,
                    dt,
                    maze,
                )
            self.state_timer = max(0.0, self.state_timer - dt)
            if self.state_timer == 0.0:
                self._lock_dive_target(player)
                self._begin_telegraph(self.DIVE_WINDUP)
                self._enter_state(self.STATE_DIVE_WINDUP, self.DIVE_WINDUP)
            return

        if self.state == self.STATE_DIVE_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.DIVE_ACTIVE):
                self.dive_hit_registered = False
                self.attack_radius = self.DIVE_IMPACT_RADIUS
                self._enter_state(self.STATE_DIVE, self.DIVE_ACTIVE)
            return

        if self.state == self.STATE_DIVE:
            self.chasing = True
            if self.dive_target is not None:
                self._move_step(
                    self.dive_target - self.position,
                    self.DIVE_SPEED,
                    dt,
                    maze,
                )
            ended = self._update_active_attack(dt, 0.0)
            if ended:
                self._finish_attack(
                    "dive",
                    self.DIVE_COOLDOWN,
                    self.STATE_DIVE_RECOVER,
                    self.DIVE_RECOVER,
                )
            return

        if self.state == self.STATE_FEATHER_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.FEATHER_ACTIVE):
                self._spawn_feathers()
                self.attack_radius = 0
                self._enter_state(self.STATE_FEATHER, self.FEATHER_ACTIVE)
            return

        if self.state == self.STATE_FEATHER:
            self.chasing = True
            self._update_feathers(dt, maze)
            ended = self._update_active_attack(dt, 0.0)
            if ended:
                self._finish_attack(
                    "feather",
                    self.FEATHER_COOLDOWN,
                    self.STATE_FEATHER_RECOVER,
                    self.FEATHER_RECOVER,
                )
            return

        if self.state == self.STATE_ECLIPSE_WINDUP:
            self.chasing = True
            if self._update_telegraph(dt, self.ECLIPSE_ACTIVE):
                self.eclipse_progress = 0.0
                self.eclipse_distance = 0.0
                self.eclipse_hit_registered = False
                self.attack_radius = 0
                self._enter_state(self.STATE_ECLIPSE, self.ECLIPSE_ACTIVE)
            return

        if self.state == self.STATE_ECLIPSE:
            self.chasing = True
            self._update_eclipse(dt)
            ended = self._update_active_attack(dt, 0.0)
            if ended:
                self._finish_attack(
                    "eclipse",
                    self.ECLIPSE_COOLDOWN,
                    self.STATE_ECLIPSE_RECOVER,
                    self.ECLIPSE_RECOVER,
                )

    def _finish_attack(self, key, cooldown, recovery_state, duration):
        self._start_cooldown(key, cooldown)
        self._reset_attack_fields()
        self._enter_state(recovery_state, duration)

    def _choose_attack(self, player, distance):
        if (distance <= self.DIVE_TRIGGER_DISTANCE
                and self._cooldown_ready("dive")):
            self._begin_sky_dive(player)
            return
        if (distance <= self.ECLIPSE_TRIGGER_DISTANCE
                and self._cooldown_ready("eclipse")):
            self._begin_eclipse(player)
            return
        if (distance <= self.FEATHER_TRIGGER_DISTANCE
                and self._cooldown_ready("feather")):
            self._begin_feathers(player)

    def _begin_sky_dive(self, player):
        if player is not None:
            self._face_player(player)
        approach = self.charge_direction.copy()
        if approach.length_squared() == 0:
            approach = pygame.Vector2(1, 0)
        self.sky_stage_target = (
            pygame.Vector2(player.position) - approach * self.DIVE_STAGE_OFFSET
            if player is not None else None
        )
        if self.sky_stage_target is None:
            self.sky_stage_target = (
                self.position + approach * self.DIVE_STAGE_OFFSET
            )
        self.dive_target = None
        self.dive_hit_registered = False
        self._begin_telegraph(self.SKY_WINDUP)
        self._enter_state(self.STATE_SKY_WINDUP, self.SKY_WINDUP)
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def _lock_dive_target(self, player):
        self.dive_target = pygame.Vector2(player.position)
        self.dive_hit_registered = False

    def _begin_feathers(self, player):
        if player is not None:
            self._face_player(player)
            self.feather_target = pygame.Vector2(player.position)
        else:
            self.feather_target = (
                self.position
                + self.charge_direction * self.FEATHER_TRIGGER_DISTANCE
            )
        self.feathers = []
        self._begin_telegraph(self.FEATHER_WINDUP)
        self._enter_state(self.STATE_FEATHER_WINDUP, self.FEATHER_WINDUP)
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def _fan_base_angle(self):
        if self.feather_target is None:
            base_direction = self.charge_direction.copy()
        else:
            base_direction = self.feather_target - self.position
        if base_direction.length_squared() == 0:
            base_direction = pygame.Vector2(1, 0)
        base_direction = base_direction.normalize()
        return math.atan2(base_direction.y, base_direction.x)

    def _spawn_feathers(self):
        self.feathers = []
        base_angle = self._fan_base_angle()
        spread_step = (
            self.FEATHER_SPREAD / (self.FEATHER_COUNT - 1)
            if self.FEATHER_COUNT > 1 else 0.0
        )
        for index in range(self.FEATHER_COUNT):
            offset = (index - (self.FEATHER_COUNT - 1) / 2.0) * spread_step
            angle = base_angle + offset
            direction = pygame.Vector2(math.cos(angle), math.sin(angle))
            position = self.position + direction * (
                self.radius + self.FEATHER_RADIUS + 2
            )
            self.feathers.append({
                "position": position,
                "direction": direction,
                "distance": 0.0,
                "active": True,
                "hit_registered": False,
            })

    def _feather_hits_wall(self, position, maze):
        if maze is None:
            return False
        tile = maze.tile_size
        radius = self.FEATHER_RADIUS
        left = int((position.x - radius) // tile)
        right = int((position.x + radius) // tile)
        top = int((position.y - radius) // tile)
        bottom = int((position.y + radius) // tile)

        for row in range(top, bottom + 1):
            for col in range(left, right + 1):
                if not maze.is_wall(col, row):
                    continue
                wall = pygame.Rect(col * tile, row * tile, tile, tile)
                closest_x = max(wall.left, min(position.x, wall.right))
                closest_y = max(wall.top, min(position.y, wall.bottom))
                dx = position.x - closest_x
                dy = position.y - closest_y
                if dx * dx + dy * dy < radius * radius:
                    return True
        return False

    def _update_feathers(self, dt, maze):
        travel = self.FEATHER_SPEED * dt
        if travel <= 0:
            return
        steps = max(
            1, math.ceil(travel / max(1.0, self.FEATHER_RADIUS / 2))
        )
        step = travel / steps

        for feather in self.feathers:
            if not feather["active"]:
                continue
            for _ in range(steps):
                previous = feather["position"].copy()
                previous_distance = feather["distance"]
                feather["position"] += feather["direction"] * step
                feather["distance"] += step
                if self._feather_hits_wall(feather["position"], maze):
                    feather["position"] = previous
                    feather["distance"] = previous_distance
                    feather["active"] = False
                    break
                if feather["distance"] >= self.FEATHER_RANGE:
                    feather["active"] = False
                    break

    def _begin_eclipse(self, player):
        if player is not None:
            self._face_player(player)
        self.eclipse_origin = self.position.copy()
        self.eclipse_direction = self.charge_direction.copy()
        if self.eclipse_direction.length_squared() == 0:
            self.eclipse_direction = pygame.Vector2(1, 0)
        else:
            self.eclipse_direction = self.eclipse_direction.normalize()
        self.eclipse_progress = 0.0
        self.eclipse_distance = 0.0
        self.eclipse_hit_registered = False
        self._begin_telegraph(self.ECLIPSE_WINDUP)
        self._enter_state(self.STATE_ECLIPSE_WINDUP, self.ECLIPSE_WINDUP)
        self.attack_spacing_timer = self.ATTACK_SPACING
        self.chasing = True

    def _update_eclipse(self, dt):
        self.eclipse_progress = min(
            1.0, self.eclipse_progress + dt / self.ECLIPSE_ACTIVE
        )
        self.eclipse_distance = (
            self.ECLIPSE_MAX_RANGE * self.eclipse_progress
        )

    def _draw_telegraphs(self, screen):
        if not self.active:
            return

        center = (round(self.position.x), round(self.position.y))
        state = self.state

        if (state in (self.STATE_SKY_WINDUP, self.STATE_DIVE_WINDUP,
                      self.STATE_DIVE)
                and self.dive_target is not None):
            color = (
                self.DIVE_TELEGRAPH_COLOR
                if state != self.STATE_DIVE else self.DIVE_COLOR
            )
            target = (
                round(self.dive_target.x), round(self.dive_target.y)
            )
            pygame.draw.line(screen, color, center, target, 3)
            pygame.draw.circle(
                screen, color, target, self.DIVE_IMPACT_RADIUS, 3
            )
            pygame.draw.circle(screen, color, target, 6, 2)
            return

        if state == self.STATE_SKY_WINDUP and self.sky_stage_target is not None:
            stage = (
                round(self.sky_stage_target.x),
                round(self.sky_stage_target.y),
            )
            pygame.draw.line(
                screen, self.FEATHER_TELEGRAPH_COLOR, center, stage, 2
            )
            pygame.draw.circle(
                screen, self.FEATHER_TELEGRAPH_COLOR, stage, 14, 3
            )
            return

        if state == self.STATE_FEATHER_WINDUP:
            if self.feather_target is not None:
                target = (
                    round(self.feather_target.x),
                    round(self.feather_target.y),
                )
                base_angle = self._fan_base_angle()
                half_spread = self.FEATHER_SPREAD / 2
                for angle in (base_angle - half_spread,
                              base_angle, base_angle + half_spread):
                    end = (
                        round(target[0] + math.cos(angle) * 20),
                        round(target[1] + math.sin(angle) * 20),
                    )
                    pygame.draw.line(
                        screen,
                        self.FEATHER_TELEGRAPH_COLOR,
                        center,
                        end,
                        2,
                    )
                pygame.draw.circle(
                    screen, self.FEATHER_TELEGRAPH_COLOR, target, 12, 3
                )
            return

        if state == self.STATE_FEATHER:
            for feather in self.feathers:
                if not feather["active"]:
                    continue
                position = (
                    round(feather["position"].x),
                    round(feather["position"].y),
                )
                pygame.draw.circle(
                    screen,
                    self.FEATHER_OUTLINE_COLOR,
                    position,
                    self.FEATHER_RADIUS + 2,
                )
                pygame.draw.circle(
                    screen,
                    self.FEATHER_COLOR,
                    position,
                    self.FEATHER_RADIUS,
                )
            return

        if state in (self.STATE_ECLIPSE_WINDUP, self.STATE_ECLIPSE):
            color = (
                self.ECLIPSE_TELEGRAPH_COLOR
                if state == self.STATE_ECLIPSE_WINDUP
                else self.ECLIPSE_COLOR
            )
            if state == self.STATE_ECLIPSE_WINDUP:
                start = (
                    round(self.eclipse_origin.x),
                    round(self.eclipse_origin.y),
                )
                end = (
                    round(
                        self.eclipse_origin.x
                        + self.eclipse_direction.x * self.ECLIPSE_MAX_RANGE
                    ),
                    round(
                        self.eclipse_origin.y
                        + self.eclipse_direction.y * self.ECLIPSE_MAX_RANGE
                    ),
                )
            else:
                inner = max(
                    0.0, self.eclipse_distance - self.ECLIPSE_BAND / 2
                )
                outer = min(
                    self.ECLIPSE_MAX_RANGE,
                    self.eclipse_distance + self.ECLIPSE_BAND / 2,
                )
                start = (
                    round(
                        self.eclipse_origin.x
                        + self.eclipse_direction.x * inner
                    ),
                    round(
                        self.eclipse_origin.y
                        + self.eclipse_direction.y * inner
                    ),
                )
                end = (
                    round(
                        self.eclipse_origin.x
                        + self.eclipse_direction.x * outer
                    ),
                    round(
                        self.eclipse_origin.y
                        + self.eclipse_direction.y * outer
                    ),
                )
            pygame.draw.line(screen, color, start, end, self.ECLIPSE_WIDTH)
            pygame.draw.line(screen, color, start, end, 4)

    def draw_body(self, screen):
        x, y = round(self.position.x), round(self.position.y)
        r = self.radius

        pygame.draw.circle(screen, self.OUTLINE_COLOR, (x, y), r + 4)
        pygame.draw.ellipse(
            screen,
            self.PLUMAGE_COLOR,
            pygame.Rect(x - r, y - r // 2, r * 2, r + r // 2),
        )
        pygame.draw.polygon(
            screen,
            self.WING_COLOR,
            [
                (x - r // 2, y - r // 4),
                (x - r - r // 2, y - r),
                (x - r // 3, y + r // 3),
            ],
        )
        pygame.draw.polygon(
            screen,
            self.WING_COLOR,
            [
                (x + r // 2, y - r // 4),
                (x + r + r // 2, y - r),
                (x + r // 3, y + r // 3),
            ],
        )
        pygame.draw.ellipse(
            screen,
            self.BELLY_COLOR,
            pygame.Rect(x - r // 2, y - r // 6, r, r // 2 + r // 3),
        )
        pygame.draw.polygon(
            screen,
            self.BEAK_COLOR,
            [
                (x, y - r // 4),
                (x + r + 6, y),
                (x, y + r // 6),
            ],
        )
        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x + r // 4, y - r // 3),
            max(3, r // 10),
        )
        pygame.draw.circle(
            screen,
            self.OUTLINE_COLOR,
            (x + r // 4, y - r // 3),
            max(2, r // 20),
        )
