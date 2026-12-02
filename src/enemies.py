import math

import pygame
import settings

from src import visual_effects as fx
from src.enemy_attacks import AttackHit


def _cue_tikbalang(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 55)
    for dx, dy in ((-0.45, -0.35), (-0.15, 0.15), (0.15, -0.15),
                   (0.45, 0.35)):
        px = round(cx + dx * reach)
        py = round(cy + dy * reach)
        pygame.draw.circle(screen, bright, (px, py), 3, 1)
        pygame.draw.circle(screen, bright, (px + 5, py + 4), 2, 1)
    pygame.draw.line(
        screen,
        bright,
        (round(cx), round(cy - reach * 0.92)),
        (round(cx - reach * 0.16), round(cy - reach * 0.72)),
        2,
    )
    pygame.draw.line(
        screen,
        bright,
        (round(cx), round(cy - reach * 0.92)),
        (round(cx + reach * 0.16), round(cy - reach * 0.72)),
        2,
    )


def _cue_kapre(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 45)
    for index in range(3):
        angle = -math.pi / 2.0 + (index - 1) * 0.55
        inner = reach * 0.62
        outer = reach * 0.95
        end = (
            round(cx + math.cos(angle) * outer),
            round(cy + math.sin(angle) * outer),
        )
        pygame.draw.line(
            screen,
            bright,
            (
                round(cx + math.cos(angle) * inner),
                round(cy + math.sin(angle) * inner),
            ),
            end,
            2,
        )
        pygame.draw.circle(screen, bright, end, 3, 1)


def _cue_engkanto(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 60)
    for index in range(6):
        angle = index * math.pi / 3.0
        px = round(cx + math.cos(angle) * reach * 0.80)
        py = round(cy + math.sin(angle) * reach * 0.80)
        pygame.draw.circle(screen, bright, (px, py), 3, 1)
        pygame.draw.line(
            screen,
            bright,
            (round(cx + math.cos(angle) * reach * 0.55),
             round(cy + math.sin(angle) * reach * 0.55)),
            (px, py),
            1,
        )
    pygame.draw.circle(screen, bright, center, 3)


def _cue_nuno(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.darken(color, 0)
    bright = fx.brighten(bright, 35)
    for index in range(8):
        angle = index * math.pi / 4.0
        px = round(cx + math.cos(angle) * reach * 0.86)
        py = round(cy + math.sin(angle) * reach * 0.86)
        pygame.draw.circle(screen, bright, (px, py), 3, 1)
    for offset in (-0.30, 0.0, 0.30):
        pygame.draw.line(
            screen,
            bright,
            (round(cx + offset * reach), round(cy + reach * 0.45)),
            (round(cx + offset * reach), round(cy + reach * 0.70)),
            2,
        )


def _cue_sigbin(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 60)
    span = reach * 0.85
    points = []
    for index in range(7):
        t = index / 6.0
        points.append((
            round(cx - span + span * 2 * t),
            round(cy + (6 if index % 2 else -6)),
        ))
    pygame.draw.lines(screen, bright, False, points, 2)
    for sign in (-1, 1):
        pygame.draw.line(
            screen,
            bright,
            (round(cx + sign * reach * 0.72), round(cy + reach * 0.55)),
            (round(cx + sign * reach * 0.52), round(cy + reach * 0.80)),
            2,
        )


def _cue_wakwak(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 55)
    for sign in (-1, 1):
        left = cx - reach * 0.88 if sign < 0 else cx + reach * 0.08
        wing = pygame.Rect(
            round(left),
            round(cy - reach * 0.72),
            round(reach * 0.80),
            round(reach * 0.72),
        )
        pygame.draw.arc(screen, bright, wing, 0.0, math.pi, 2)
    pygame.draw.line(
        screen, bright,
        (round(cx - reach * 0.55), round(cy - reach * 0.30)),
        (round(cx + reach * 0.55), round(cy - reach * 0.30)),
        1,
    )


def _cue_tiyanak(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 55)
    for offset in (-0.35, 0.0, 0.35):
        pygame.draw.line(
            screen,
            bright,
            (round(cx + offset * reach - reach * 0.22),
             round(cy - reach * 0.10)),
            (round(cx + offset * reach + reach * 0.10),
             round(cy + reach * 0.48)),
            2,
        )
        pygame.draw.line(
            screen,
            bright,
            (round(cx + offset * reach + reach * 0.10),
             round(cy + reach * 0.48)),
            (round(cx + offset * reach + reach * 0.20),
             round(cy + reach * 0.36)),
            2,
        )


def _cue_mangkukulam(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 60)
    radius = reach * 0.62
    for start in (0.0, math.pi / 3.0):
        points = [
            (
                round(cx + math.cos(start + i * 2 * math.pi / 3) * radius),
                round(cy + math.sin(start + i * 2 * math.pi / 3) * radius),
            )
            for i in range(3)
        ]
        pygame.draw.lines(screen, bright, True, points, 1)
    for index in range(3):
        angle = index * 2 * math.pi / 3.0
        pygame.draw.circle(
            screen,
            bright,
            (
                round(cx + math.cos(angle) * reach * 0.85),
                round(cy + math.sin(angle) * reach * 0.85),
            ),
            2,
        )


def _cue_multo(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 30)
    fx.draw_dashed_circle(
        screen, bright, center, max(2, int(reach * 0.66)), 1, 12, 12
    )
    for index in range(2):
        points = []
        base_y = cy - reach * 0.35 + index * reach * 0.45
        for step in range(9):
            x = cx - reach * 0.55 + step * reach * 0.1375
            y = base_y + math.sin(step * 0.9 + index) * 4
            points.append((round(x), round(y)))
        pygame.draw.lines(screen, bright, False, points, 1)


def _cue_pugot(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 55)
    points = []
    base_y = cy + reach * 0.20
    for index in range(7):
        x = cx - reach * 0.55 + index * reach * 0.183
        y = base_y - (reach * 0.38 if index % 2 else reach * 0.12)
        points.append((round(x), round(y)))
    points.append((round(cx + reach * 0.55), round(base_y)))
    points.append((round(cx - reach * 0.55), round(base_y)))
    pygame.draw.lines(screen, bright, False, points, 2)
    pygame.draw.line(
        screen,
        bright,
        (round(cx - reach * 0.35), round(cy + reach * 0.55)),
        (round(cx + reach * 0.35), round(cy + reach * 0.55)),
        1,
    )


def _cue_manananggal(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 45)
    for sign in (-1, 1):
        wing = pygame.Rect(
            round(cx - reach * (0.95 if sign < 0 else 0.15)),
            round(cy - reach * 0.85),
            round(reach * 0.80),
            round(reach * 0.60),
        )
        pygame.draw.arc(screen, bright, wing, 0.0, math.pi, 2)
    pygame.draw.polygon(
        screen,
        bright,
        [
            (round(cx - reach * 0.28), round(cy + reach * 0.30)),
            (round(cx + reach * 0.28), round(cy + reach * 0.30)),
            (round(cx), round(cy + reach * 0.82)),
        ],
        1,
    )


def _cue_siyokoy(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 50)
    for index in range(4):
        angle = math.pi * (0.20 + index * 0.20)
        px = cx + math.cos(angle) * reach * 0.82
        py = cy + math.sin(angle) * reach * 0.82
        pygame.draw.polygon(
            screen,
            bright,
            [
                (round(cx + (px - cx) * 0.72), round(cy + (py - cy) * 0.72)),
                (round(px), round(py)),
                (round(px + 5), round(py - 3)),
            ],
            1,
        )
    for offset in (-0.25, 0.30):
        pygame.draw.circle(
            screen,
            bright,
            (round(cx + offset * reach), round(cy + reach * 0.35)),
            2,
            1,
        )


def _cue_magindara(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 45)
    for index in range(3):
        radius = int(reach * (0.50 + index * 0.13))
        rect = pygame.Rect(
            round(cx - radius), round(cy - radius),
            radius * 2, radius * 2,
        )
        pygame.draw.arc(screen, bright, rect, 0.15 * math.pi, 0.85 * math.pi, 1)
    pygame.draw.line(
        screen,
        bright,
        (round(cx), round(cy - reach * 0.85)),
        (round(cx), round(cy - reach * 0.55)),
        2,
    )


def _cue_berberoka(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 45)
    for factor in (0.45, 0.66, 0.86):
        fx.draw_dashed_circle(
            screen, bright, center, max(2, int(reach * factor)),
            1, 10, 12,
        )
    for offset in (-0.40, 0.0, 0.40):
        pygame.draw.circle(
            screen,
            bright,
            (round(cx + offset * reach), round(cy + reach * 0.30)),
            2,
        )


def _cue_kataw(self, screen, center, reach, phase, color):
    if phase == "recovery":
        return
    cx, cy = center
    bright = fx.brighten(color, 50)
    points = []
    for index in range(18):
        t = index / 17.0
        angle = t * math.pi * 2.35
        radius = reach * (0.20 + 0.62 * t)
        points.append((
            round(cx + math.cos(angle) * radius),
            round(cy + math.sin(angle) * radius),
        ))
    pygame.draw.lines(screen, bright, False, points, 1)
    for index in range(3):
        angle = index * 2.1
        pygame.draw.circle(
            screen,
            bright,
            (
                round(cx + math.cos(angle) * reach * 0.85),
                round(cy + math.sin(angle) * reach * 0.85),
            ),
            2,
            1,
        )


class Enemy:
    RADIUS = 18
    SPEED = 0
    HEALTH = 1
    XP_VALUE = 15
    DETECTION_RADIUS = 0
    CONTACT_DAMAGE = 1
    ATTACK_RADIUS = None
    ATTACK_COOLDOWN = 0.0
    POWER_ATTACK_DAMAGE = None
    VISUAL_STYLE = "melee"
    TELEGRAPH_COLOR = (255, 130, 130)
    ATTACK_COLOR = (255, 225, 140)
    RECOVERY_COLOR = (165, 175, 190)
    COLOR = (200, 200, 200)
    OUTLINE_COLOR = (0, 0, 0)
    MELEE_WINDUP = 0.30
    MELEE_ACTIVE = 0.18
    MELEE_RECOVERY = 0.35
    ATTACK_TRIGGER_RADIUS = None

    def __init__(self, x, y, radius=None, speed=None, health=None,
                 detection_radius=None, xp_value=None, contact_damage=None,
                 attack_radius=None, attack_cooldown=None):
        self.position = pygame.Vector2(x, y)
        self.radius = self.RADIUS if radius is None else radius
        self.speed = self.SPEED if speed is None else speed
        self.max_health = self.HEALTH if health is None else health
        self.health = self.max_health
        self.detection_radius = (
            self.DETECTION_RADIUS
            if detection_radius is None else detection_radius
        )
        self.xp_value = self.XP_VALUE if xp_value is None else xp_value
        self.rewarded = False
        self.chasing = False

        self.contact_damage = (
            self.CONTACT_DAMAGE if contact_damage is None else contact_damage
        )
        self.attack_radius = (
            self.ATTACK_RADIUS if attack_radius is None else attack_radius
        )
        self.attack_cooldown = (
            self.ATTACK_COOLDOWN if attack_cooldown is None else attack_cooldown
        )
        self.attack_timer = 0.0
        self.attack_active = False
        self.attack_active_timer = 0.0
        self.telegraph_timer = 0.0
        self.attack_hit_registered = False
        self.attack_recovery_timer = 0.0
        self.melee_state = "idle"

    @property
    def is_alive(self):
        return self.health > 0

    @property
    def current_contact_damage(self):
        if self.attack_active and self.POWER_ATTACK_DAMAGE is not None:
            return self.POWER_ATTACK_DAMAGE
        return self.contact_damage

    @property
    def current_attack_damage(self):
        return self.current_contact_damage

    @property
    def melee_trigger_radius(self):
        configured = getattr(self, "ATTACK_TRIGGER_RADIUS", None)
        if configured is not None:
            return max(0.0, float(configured))
        return float(self.radius) + 20.0

    def _player_within_attack_trigger(self, player):
        if player is None:
            return False
        dx = player.position.x - self.position.x
        dy = player.position.y - self.position.y
        reach = self.melee_trigger_radius
        return dx * dx + dy * dy <= reach * reach

    def _register_attack_hit(self):
        self.attack_hit_registered = True

    def _begin_recovery_visual(self, duration=0.25):
        self.attack_recovery_timer = max(
            self.attack_recovery_timer, max(0.0, duration)
        )

    def tick_attack_visuals(self, dt):
        if self.attack_recovery_timer > 0:
            self.attack_recovery_timer = max(
                0.0, self.attack_recovery_timer - max(0.0, dt)
            )

    def get_attack_hits(self, player, maze=None):
        """Return active melee hit areas; never called while idle/patrolling."""

        if (not self.is_alive or not self.attack_active
                or self.attack_hit_registered or player is None):
            return []
        damage = self.current_attack_damage
        if damage <= 0:
            return []
        extra = max(0.0, self.attack_radius or 0.0)
        reach = self.radius + player.radius + extra
        return [AttackHit(
            source=self,
            damage=damage,
            center=self.position.copy(),
            radius=reach,
            origin=self.position.copy(),
            register=self._register_attack_hit,
        )]

    def _update_melee_attack(self, dt, player, can_attack=True):
        """Drive a simple windup/active/recovery cycle for chase-style enemies."""

        if not self.is_alive or dt <= 0:
            return False

        if self.melee_state == "recover":
            self.attack_recovery_timer = max(
                0.0, self.attack_recovery_timer - dt
            )
            if self.attack_recovery_timer <= 0:
                self.melee_state = "idle"
                self.attack_recovery_timer = 0.0
            return False

        if self.attack_active:
            ended = self._update_active_attack(dt, self.attack_cooldown)
            if ended:
                self.melee_state = "recover"
                self._begin_recovery_visual(self.MELEE_RECOVERY)
            return ended

        if self.telegraph_timer > 0:
            started = self._update_telegraph(dt, self.MELEE_ACTIVE)
            if started:
                self.melee_state = "active"
            return started

        self.attack_timer = max(0.0, self.attack_timer - dt)
        if (can_attack and self.attack_timer == 0.0
                and self._player_within_attack_trigger(player)):
            self.melee_state = "windup"
            self._begin_telegraph(self.MELEE_WINDUP)
            return True
        return False

    def take_damage(self, amount=1):
        if not self.is_alive or amount <= 0:
            return False
        self.health = max(0, self.health - amount)
        if not self.is_alive:
            self.chasing = False
            self.attack_active = False
            self.telegraph_timer = 0.0
        return True

    def update(self, dt, maze=None, player=None):
        # Base enemies are stationary; subclasses can override this.
        self.chasing = False
        if not self.is_alive:
            return None
        return None

    def _begin_telegraph(self, duration):
        self.telegraph_timer = max(0.0, duration)
        self.attack_active = False
        self.attack_active_timer = 0.0
        self.attack_hit_registered = False
        self.attack_recovery_timer = 0.0

    def _update_telegraph(self, dt, active_duration):
        if self.telegraph_timer <= 0:
            return False
        self.telegraph_timer = max(0.0, self.telegraph_timer - dt)
        if self.telegraph_timer == 0.0:
            self.attack_active = True
            self.attack_active_timer = max(0.0, active_duration)
            self.attack_hit_registered = False
            return True
        return False

    def _update_active_attack(self, dt, cooldown):
        if not self.attack_active:
            return False
        self.attack_active_timer = max(0.0, self.attack_active_timer - dt)
        if self.attack_active_timer == 0.0:
            self.attack_active = False
            self.attack_timer = max(0.0, cooldown)
            self._begin_recovery_visual(0.25)
            return True
        return False

    def _move_axis(self, distance, axis, maze):
        if distance == 0:
            return

        steps = max(1, math.ceil(abs(distance) / max(1, self.radius / 2)))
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

    def _attack_reach(self):
        """Exact centre-to-centre reach used by ``get_attack_hits``."""

        extra = max(0.0, self.attack_radius or 0.0)
        return max(
            1.0,
            float(self.radius) + float(settings.PLAYER_RADIUS) + extra,
        )

    def _attack_visual_phase(self):
        """Read-only phase label for drawing (never changes combat state)."""

        if not self.is_alive:
            return None
        if self.telegraph_timer > 0:
            return "windup"
        if self.attack_active:
            return "active"
        if self._recovery_visual_remaining() > 0:
            return "recovery"
        return None

    def _recovery_visual_remaining(self):
        for attribute in ("ambush_state", "charge_state", "dive_state"):
            if getattr(self, attribute, None) == "recover":
                return max(0.0, float(getattr(self, "state_timer", 0.0)))
        return max(0.0, float(self.attack_recovery_timer))

    def _attack_direction(self):
        """Return the current attack heading if one is tracked, else None."""

        for state_attr, direction_attr in (
            ("ambush_state", "ambush_direction"),
            ("charge_state", "charge_direction"),
            ("dive_state", "dive_direction"),
        ):
            if getattr(self, state_attr, None) not in (
                    "windup", "burst", "charge", "dive"):
                continue
            direction = getattr(self, direction_attr, None)
            if direction is not None and direction.length_squared() > 0:
                return direction.normalize()
        return None

    def _attack_sweep_length(self):
        duration = getattr(
            self,
            "CHARGE_DURATION",
            getattr(
                self,
                "BURST_DURATION",
                getattr(self, "DIVE_DURATION", 0.30),
            ),
        )
        speed = float(getattr(self, "speed", 0.0))
        multiplier = float(
            getattr(self, "CHARGE_SPEED_MULTIPLIER", 1.0)
        )
        multiplier = max(
            multiplier,
            float(getattr(self, "BURST_SPEED_MULTIPLIER", 1.0)),
            float(getattr(self, "DIVE_SPEED_MULTIPLIER", 1.0)),
        )
        travel = speed * multiplier * float(duration)
        return max(self.radius, travel)

    def _attack_visual_color(self, phase):
        if phase == "windup":
            return self.TELEGRAPH_COLOR
        if phase == "active":
            return self.ATTACK_COLOR
        return self.RECOVERY_COLOR

    def _draw_attack_indicator(self, screen):
        phase = self._attack_visual_phase()
        if phase is None:
            return
        center = (round(self.position.x), round(self.position.y))
        reach = max(1, int(round(self._attack_reach())))
        color = self._attack_visual_color(phase)
        bright = fx.brighten(color, 55)

        if phase == "windup":
            fx.draw_translucent_circle(
                screen, self.TELEGRAPH_COLOR, center, reach, 36
            )
            pygame.draw.circle(
                screen, self.TELEGRAPH_COLOR, center, reach, 2
            )
            fx.draw_dashed_circle(
                screen, bright, center, reach, 2, 14, 10
            )
            inner = max(3, int(reach * 0.55))
            pygame.draw.circle(screen, bright, center, inner, 1)
        elif phase == "active":
            fx.draw_translucent_circle(
                screen, self.ATTACK_COLOR, center, reach, 54
            )
            pygame.draw.circle(screen, self.ATTACK_COLOR, center, reach, 3)
            fx.draw_translucent_ring(
                screen, (255, 255, 255), center,
                max(1, reach - 3), 1, 150,
            )
        else:
            fx.draw_dashed_circle(
                screen, self.RECOVERY_COLOR, center, reach, 1, 10, 14
            )

        direction = self._attack_direction()
        if direction is not None and phase in ("windup", "active"):
            self._draw_sweep_cue(
                screen, center, reach, phase, color, direction
            )

        self._draw_archetype_cue(screen, center, reach, phase, color)

    def _draw_sweep_cue(self, screen, center, reach, phase, color,
                        direction):
        length = self._attack_sweep_length()
        start = (float(center[0]), float(center[1]))
        end = (
            start[0] + direction.x * length,
            start[1] + direction.y * length,
        )
        if phase == "windup":
            points = fx.lane_polygon(start, end, reach)
            fx.draw_translucent_polygon(
                screen, self.TELEGRAPH_COLOR, points, 24
            )
            fx.draw_translucent_circle(
                screen, self.TELEGRAPH_COLOR, end, reach, 24
            )
            fx.draw_warning_lane(
                screen, self.TELEGRAPH_COLOR, start, end, reach,
                2, 24, 9,
            )
            pygame.draw.circle(
                screen,
                fx.brighten(self.TELEGRAPH_COLOR, 30),
                (round(end[0]), round(end[1])),
                reach,
                1,
            )
            position = reach + 26
            while position < length:
                sample = (
                    start[0] + direction.x * position,
                    start[1] + direction.y * position,
                )
                fx.draw_chevron(
                    screen,
                    fx.brighten(self.TELEGRAPH_COLOR, 60),
                    sample,
                    (direction.x, direction.y),
                    size=7,
                    width=2,
                )
                position += 52
        else:
            trail = min(length, reach * 2.0)
            end = (
                start[0] + direction.x * trail,
                start[1] + direction.y * trail,
            )
            fx.draw_translucent_polygon(
                screen,
                self.ATTACK_COLOR,
                fx.lane_polygon(start, end, max(2, reach // 3)),
                34,
            )
            for index in range(3):
                sample = (
                    start[0] + direction.x * (index + 1) * reach * 0.55,
                    start[1] + direction.y * (index + 1) * reach * 0.55,
                )
                fx.draw_chevron(
                    screen,
                    fx.brighten(self.ATTACK_COLOR, 40),
                    sample,
                    (direction.x, direction.y),
                    size=6,
                    width=2,
                )

    def _draw_archetype_cue(self, screen, center, reach, phase, color):
        """Archetype-specific flourish; subclasses override as needed."""

        if phase == "recovery":
            return
        cx, cy = center
        bright = fx.brighten(color, 55)
        for index in range(4):
            angle = math.pi / 4.0 + index * math.pi / 2.0
            inner = reach * 0.72
            outer = reach * 0.94
            pygame.draw.line(
                screen,
                bright,
                (
                    round(cx + math.cos(angle) * inner),
                    round(cy + math.sin(angle) * inner),
                ),
                (
                    round(cx + math.cos(angle) * outer),
                    round(cy + math.sin(angle) * outer),
                ),
                2,
            )

    def draw(self, screen):
        center = (round(self.position.x), round(self.position.y))
        pygame.draw.circle(screen, self.OUTLINE_COLOR, center, self.radius + 2)
        pygame.draw.circle(screen, self.COLOR, center, self.radius)
        self._draw_attack_indicator(screen)


class ChaserEnemy(Enemy):
    APPROACH_SPEED_MULTIPLIER = 1.0

    def _move_behavior(self, dt, maze, player):
        if player is None or dt <= 0:
            self.chasing = False
            return

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        if distance_squared > self.detection_radius * self.detection_radius:
            self.chasing = False
            return

        self.chasing = True
        if distance_squared == 0:
            return

        direction = offset.normalize()
        movement = (
            direction
            * self.speed
            * self.APPROACH_SPEED_MULTIPLIER
            * dt
        )
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)

    def update(self, dt, maze=None, player=None):
        if not self.is_alive:
            self.chasing = False
            return
        if dt <= 0:
            return
        self._update_melee_attack(dt, player, player is not None)
        self._move_behavior(dt, maze, player)


class PatrolEnemy(Enemy):
    PATROL_OFFSETS = [
        (0, 0),
        (-120, 0),
        (-120, 80),
        (80, 80),
        (80, 0),
    ]
    ARRIVAL_TOLERANCE = 2.0

    def __init__(self, x, y, radius=None, speed=None, health=None,
                 detection_radius=None, patrol_points=None, xp_value=None,
                 contact_damage=None, attack_radius=None,
                 attack_cooldown=None):
        super().__init__(
            x, y, radius, speed, health, detection_radius, xp_value,
            contact_damage, attack_radius, attack_cooldown,
        )
        if patrol_points is None:
            patrol_points = [
                (x + dx, y + dy) for dx, dy in self.PATROL_OFFSETS
            ]
        self.patrol_points = [pygame.Vector2(point) for point in patrol_points]
        self.patrol_index = 0

    @property
    def patrol_target(self):
        if not self.patrol_points:
            return self.position.copy()
        return self.patrol_points[self.patrol_index].copy()

    def _advance_patrol(self):
        if self.patrol_points:
            self.patrol_index = (
                self.patrol_index + 1
            ) % len(self.patrol_points)

    def update(self, dt, maze=None, player=None):
        # Patrol enemies follow their route only; the player is ignored.
        self.chasing = False
        if not self.is_alive:
            return

        if not self.patrol_points or dt <= 0:
            return

        self._update_melee_attack(dt, player, player is not None)

        target = self.patrol_points[self.patrol_index]
        offset = pygame.Vector2(
            target.x - self.position.x,
            target.y - self.position.y,
        )
        if offset.length_squared() <= self.ARRIVAL_TOLERANCE ** 2:
            self._advance_patrol()
            target = self.patrol_points[self.patrol_index]
            offset = pygame.Vector2(
                target.x - self.position.x,
                target.y - self.position.y,
            )

        distance = offset.length()
        if distance == 0:
            return

        direction = offset.normalize()
        travel = min(self.speed * dt, distance)
        movement = direction * travel
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)

        remaining = pygame.Vector2(
            target.x - self.position.x,
            target.y - self.position.y,
        )
        if remaining.length_squared() <= self.ARRIVAL_TOLERANCE ** 2:
            self._advance_patrol()


class AmbushEnemy(Enemy):
    WINDUP_DURATION = 0.25
    BURST_DURATION = 0.30
    RECOVERY_DURATION = 0.35
    BURST_SPEED_MULTIPLIER = 1.0
    RETURN_SPEED_MULTIPLIER = 0.45
    HOME_TOLERANCE = 2.0

    def __init__(self, x, y, *args, **kwargs):
        super().__init__(x, y, *args, **kwargs)
        self.home = pygame.Vector2(x, y)
        self.ambush_state = "idle"
        self.ambush_direction = pygame.Vector2(1, 0)
        self.state_timer = 0.0
        self.attack_timer = max(0.0, self.attack_cooldown)

    def _cancel_ambush(self):
        self.ambush_state = "recover"
        self.state_timer = self.RECOVERY_DURATION
        self.attack_active = False
        self.attack_active_timer = 0.0
        self.telegraph_timer = 0.0
        self.attack_timer = max(0.0, self.attack_cooldown)
        self.chasing = False

    def _return_home(self, dt, maze):
        offset = pygame.Vector2(
            self.home.x - self.position.x,
            self.home.y - self.position.y,
        )
        if offset.length_squared() <= self.HOME_TOLERANCE ** 2:
            self.ambush_state = "idle"
            return
        self.ambush_state = "return"
        direction = offset.normalize()
        movement = (
            direction
            * self.speed
            * self.RETURN_SPEED_MULTIPLIER
            * dt
        )
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)

    def update(self, dt, maze=None, player=None):
        if not self.is_alive:
            self.chasing = False
            return
        if dt <= 0:
            return

        self.attack_timer = max(0.0, self.attack_timer - dt)

        if player is None:
            if self.ambush_state in ("windup", "burst"):
                self._cancel_ambush()
            elif self.ambush_state == "recover":
                self.state_timer = max(0.0, self.state_timer - dt)
                if self.state_timer == 0.0:
                    self.ambush_state = "idle"
            self.chasing = False
            self._return_home(dt, maze)
            return

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        in_range = (
            distance_squared
            <= self.detection_radius * self.detection_radius
        )

        if self.ambush_state == "idle":
            self.chasing = in_range
            if not in_range:
                self._return_home(dt, maze)
                return
            if self.attack_timer == 0.0:
                self.ambush_state = "windup"
                self._begin_telegraph(self.WINDUP_DURATION)
                self.ambush_direction = (
                    offset.normalize() if distance_squared > 0
                    else pygame.Vector2(1, 0)
                )
                self.chasing = True
            return

        if self.ambush_state == "windup":
            self.chasing = True
            if self._update_telegraph(dt, self.BURST_DURATION):
                self.ambush_state = "burst"
            return

        if self.ambush_state == "burst":
            self.chasing = True
            movement = (
                self.ambush_direction
                * self.speed
                * self.BURST_SPEED_MULTIPLIER
                * dt
            )
            self._move_axis(movement.x, "x", maze)
            self._move_axis(movement.y, "y", maze)
            if self._update_active_attack(dt, self.attack_cooldown):
                self.ambush_state = "recover"
                self.state_timer = self.RECOVERY_DURATION
            return

        if self.ambush_state == "recover":
            self.chasing = False
            self.state_timer = max(0.0, self.state_timer - dt)
            if self.state_timer == 0.0:
                self.ambush_state = "idle"
            return

        if self.ambush_state == "return":
            self.chasing = False
            self._return_home(dt, maze)


class HoverEnemy(Enemy):
    HOVER_AMPLITUDE = 0.45
    HOVER_FREQUENCY = 4.0

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.hover_phase = 0.0

    def _move_hover(self, dt, maze, player):
        if player is None or dt <= 0:
            self.chasing = False
            return

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        if distance_squared > self.detection_radius * self.detection_radius:
            self.chasing = False
            return

        self.chasing = True
        if distance_squared == 0:
            return

        base_direction = offset.normalize()
        perpendicular = pygame.Vector2(
            -base_direction.y,
            base_direction.x,
        )
        wave = math.sin(self.hover_phase) * self.HOVER_AMPLITUDE
        direction = base_direction + perpendicular * wave
        if direction.length_squared() > 0:
            direction = direction.normalize()
        movement = direction * self.speed * dt
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)

    def update(self, dt, maze=None, player=None):
        if not self.is_alive:
            self.chasing = False
            return
        if dt <= 0:
            return
        self._update_melee_attack(dt, player, player is not None)
        self.hover_phase += dt * self.HOVER_FREQUENCY
        self._move_hover(dt, maze, player)


class DivingHoverEnemy(HoverEnemy):
    WINDUP_DURATION = 0.50
    DIVE_DURATION = 0.35
    RECOVERY_DURATION = 0.55
    DIVE_SPEED_MULTIPLIER = 1.8

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.dive_state = "hover"
        self.dive_direction = pygame.Vector2(1, 0)
        self.state_timer = 0.0
        self.attack_timer = max(0.0, self.attack_cooldown)

    def _cancel_dive(self):
        self.dive_state = "recover"
        self.state_timer = self.RECOVERY_DURATION
        self.attack_active = False
        self.attack_active_timer = 0.0
        self.telegraph_timer = 0.0
        self.attack_timer = max(0.0, self.attack_cooldown)
        self.chasing = False

    def update(self, dt, maze=None, player=None):
        if not self.is_alive:
            self.chasing = False
            return
        if dt <= 0:
            return

        self.hover_phase += dt * self.HOVER_FREQUENCY
        self.attack_timer = max(0.0, self.attack_timer - dt)

        if self.dive_state == "hover":
            self._move_hover(dt, maze, player)
            if player is not None and self.chasing and self.attack_timer == 0.0:
                offset = pygame.Vector2(
                    player.position.x - self.position.x,
                    player.position.y - self.position.y,
                )
                if offset.length_squared() > 0:
                    self.dive_direction = offset.normalize()
                self.dive_state = "windup"
                self._begin_telegraph(self.WINDUP_DURATION)
                self.chasing = True
            return

        if player is None:
            if self.dive_state in ("windup", "dive"):
                self._cancel_dive()
            elif self.dive_state == "recover":
                self.state_timer = max(0.0, self.state_timer - dt)
                if self.state_timer == 0.0:
                    self.dive_state = "hover"
            self.chasing = False
            return

        if self.dive_state == "windup":
            self.chasing = True
            if self._update_telegraph(dt, self.DIVE_DURATION):
                self.dive_state = "dive"
            return

        if self.dive_state == "dive":
            self.chasing = True
            movement = (
                self.dive_direction
                * self.speed
                * self.DIVE_SPEED_MULTIPLIER
                * dt
            )
            self._move_axis(movement.x, "x", maze)
            self._move_axis(movement.y, "y", maze)
            if self._update_active_attack(dt, self.attack_cooldown):
                self.dive_state = "recover"
                self.state_timer = self.RECOVERY_DURATION
            return

        if self.dive_state == "recover":
            self.chasing = False
            self.state_timer = max(0.0, self.state_timer - dt)
            if self.state_timer == 0.0:
                self.dive_state = "hover"


class AreaAttackEnemy(Enemy):
    TELEGRAPH_DURATION = 0.60
    ATTACK_DURATION = 0.25
    INITIAL_ATTACK_DELAY = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        initial = (
            self.attack_cooldown if self.INITIAL_ATTACK_DELAY is None
            else self.INITIAL_ATTACK_DELAY
        )
        self.attack_timer = max(0.0, initial)

    def _move_behavior(self, dt, maze, player):
        # Subclasses provide movement; area timing is handled here.
        return

    def update(self, dt, maze=None, player=None):
        if not self.is_alive:
            self.chasing = False
            return
        if dt <= 0:
            return

        if self.attack_active:
            self._update_active_attack(dt, self.attack_cooldown)
        elif self.telegraph_timer > 0:
            self._update_telegraph(dt, self.ATTACK_DURATION)
        else:
            self.attack_timer = max(0.0, self.attack_timer - dt)
            if self.attack_timer == 0.0:
                self._begin_telegraph(self.TELEGRAPH_DURATION)

        self._move_behavior(dt, maze, player)


class KitingEnemy(AreaAttackEnemy):
    MIN_PREFERRED_DISTANCE = 140.0
    MAX_PREFERRED_DISTANCE = 260.0
    STRAFE_SPEED_MULTIPLIER = 0.60
    KITE_FLIP_INTERVAL = 2.0

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.kite_side = 1.0
        self.kite_timer = self.KITE_FLIP_INTERVAL

    def _move_behavior(self, dt, maze, player):
        if player is None or dt <= 0:
            self.chasing = False
            return

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        if distance_squared > self.detection_radius * self.detection_radius:
            self.chasing = False
            return
        if distance_squared == 0:
            self.chasing = True
            return

        self.chasing = True
        self.kite_timer = max(0.0, self.kite_timer - dt)
        if self.kite_timer == 0.0:
            self.kite_side *= -1.0
            self.kite_timer = self.KITE_FLIP_INTERVAL

        to_player = offset.normalize()
        distance = math.sqrt(distance_squared)
        if distance < self.MIN_PREFERRED_DISTANCE:
            direction = -to_player
            speed_multiplier = 1.0
        elif distance > self.MAX_PREFERRED_DISTANCE:
            direction = to_player
            speed_multiplier = 1.0
        else:
            perpendicular = pygame.Vector2(-to_player.y, to_player.x)
            direction = perpendicular * self.kite_side
            speed_multiplier = self.STRAFE_SPEED_MULTIPLIER
            if direction.length_squared() > 0:
                direction = direction.normalize()

        movement = (
            direction
            * self.speed
            * speed_multiplier
            * dt
        )
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)


class ChargerEnemy(Enemy):
    WINDUP_DURATION = 0.35
    CHARGE_DURATION = 0.35
    RECOVERY_DURATION = 0.60
    APPROACH_SPEED_MULTIPLIER = 0.55
    CHARGE_SPEED_MULTIPLIER = 1.0

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.charge_state = "idle"
        self.charge_direction = pygame.Vector2(1, 0)
        self.state_timer = 0.0
        self.attack_timer = max(0.0, self.attack_cooldown)

    def _charge_speed_multiplier(self, dt):
        return self.CHARGE_SPEED_MULTIPLIER

    def _charge_direction(self, dt):
        return self.charge_direction.copy()

    def _charge_step(self, dt, maze):
        direction = self._charge_direction(dt)
        if direction.length_squared() > 0:
            direction = direction.normalize()
        movement = (
            direction
            * self.speed
            * self._charge_speed_multiplier(dt)
            * dt
        )
        before = self.position.copy()
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)
        return before != self.position

    def _end_charge(self):
        self.charge_state = "recover"
        self.state_timer = self.RECOVERY_DURATION
        self.attack_active = False
        self.attack_active_timer = 0.0
        self.telegraph_timer = 0.0
        self.attack_timer = max(0.0, self.attack_cooldown)
        self.chasing = False

    def update(self, dt, maze=None, player=None):
        if not self.is_alive:
            self.chasing = False
            return
        if dt <= 0:
            return

        self.attack_timer = max(0.0, self.attack_timer - dt)

        if player is None:
            if self.charge_state in ("windup", "charge"):
                self._end_charge()
            elif self.charge_state == "recover":
                self.state_timer = max(0.0, self.state_timer - dt)
                if self.state_timer == 0.0:
                    self.charge_state = "idle"
            self.chasing = False
            return

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        in_range = (
            distance_squared
            <= self.detection_radius * self.detection_radius
        )

        if self.charge_state == "idle":
            self.chasing = in_range
            if not in_range:
                return
            if distance_squared > 0:
                direction = offset.normalize()
                movement = (
                    direction
                    * self.speed
                    * self.APPROACH_SPEED_MULTIPLIER
                    * dt
                )
                self._move_axis(movement.x, "x", maze)
                self._move_axis(movement.y, "y", maze)
            if self.attack_timer == 0.0:
                self.charge_state = "windup"
                self._begin_telegraph(self.WINDUP_DURATION)
                self.charge_direction = (
                    offset.normalize() if distance_squared > 0
                    else pygame.Vector2(1, 0)
                )
            return

        if self.charge_state == "windup":
            self.chasing = True
            if self._update_telegraph(dt, self.CHARGE_DURATION):
                self.charge_state = "charge"
            return

        if self.charge_state == "charge":
            self.chasing = True
            moved = self._charge_step(dt, maze)
            ended = self._update_active_attack(dt, self.attack_cooldown)
            if ended or not moved:
                self._end_charge()
            return

        if self.charge_state == "recover":
            self.chasing = False
            self.state_timer = max(0.0, self.state_timer - dt)
            if self.state_timer == 0.0:
                self.charge_state = "idle"


class OrbitEnemy(Enemy):
    PREFERRED_DISTANCE = 170.0
    ORBIT_FLIP_INTERVAL = 2.5
    HOVER_FREQUENCY = 3.0

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.orbit_side = 1.0
        self.orbit_timer = self.ORBIT_FLIP_INTERVAL
        self.orbit_phase = 0.0

    def update(self, dt, maze=None, player=None):
        if not self.is_alive:
            self.chasing = False
            return
        if dt <= 0:
            return

        self._update_melee_attack(dt, player, player is not None)
        self.orbit_phase += dt * self.HOVER_FREQUENCY
        if player is None:
            self.chasing = False
            return

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        if distance_squared > self.detection_radius * self.detection_radius:
            self.chasing = False
            return
        if distance_squared == 0:
            self.chasing = True
            return

        self.chasing = True
        self.orbit_timer = max(0.0, self.orbit_timer - dt)
        if self.orbit_timer == 0.0:
            self.orbit_side *= -1.0
            self.orbit_timer = self.ORBIT_FLIP_INTERVAL

        to_player = offset.normalize()
        distance = math.sqrt(distance_squared)
        if distance > self.PREFERRED_DISTANCE * 1.25:
            direction = to_player
        elif distance < self.PREFERRED_DISTANCE * 0.75:
            direction = -to_player
        else:
            perpendicular = pygame.Vector2(-to_player.y, to_player.x)
            drift = math.sin(self.orbit_phase) * 0.20
            direction = perpendicular * self.orbit_side + to_player * drift
            if direction.length_squared() > 0:
                direction = direction.normalize()

        movement = direction * self.speed * dt
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)


class Tikbalang(Enemy):
    RADIUS = 18
    SPEED = 110
    HEALTH = 2
    XP_VALUE = 25
    DETECTION_RADIUS = 260
    COLOR = (130, 85, 50)
    OUTLINE_COLOR = (35, 25, 20)
    MANE_COLOR = (45, 35, 30)
    MUZZLE_COLOR = (195, 155, 105)
    EYE_COLOR = (255, 220, 120)
    VISUAL_STYLE = "tikbalang"
    _draw_archetype_cue = _cue_tikbalang

    def update(self, dt, maze=None, player=None):
        if not self.is_alive:
            self.chasing = False
            return

        if player is None or dt <= 0:
            self.chasing = False
            return

        self._update_melee_attack(dt, player, True)
        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        if distance_squared > self.detection_radius * self.detection_radius:
            self.chasing = False
            return

        self.chasing = True
        if distance_squared == 0:
            return

        direction = offset.normalize()
        movement = direction * self.speed * dt
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)

    def draw(self, screen):
        x, y = round(self.position.x), round(self.position.y)
        r = self.radius

        pygame.draw.circle(screen, self.MANE_COLOR, (x, y - r // 3), r)
        pygame.draw.circle(screen, self.OUTLINE_COLOR, (x, y), r + 2)
        pygame.draw.circle(screen, self.COLOR, (x, y), r)

        pygame.draw.polygon(
            screen,
            self.MANE_COLOR,
            [
                (x - r, y - r // 2),
                (x - r // 2, y - r - r // 3),
                (x - r // 4, y - r // 2),
            ],
        )
        pygame.draw.polygon(
            screen,
            self.MANE_COLOR,
            [
                (x + r, y - r // 2),
                (x + r // 2, y - r - r // 3),
                (x + r // 4, y - r // 2),
            ],
        )

        pygame.draw.circle(
            screen,
            self.MUZZLE_COLOR,
            (x, y + r // 2),
            max(5, r // 2),
        )
        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x - r // 3, y - r // 4),
            max(2, r // 6),
        )
        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x + r // 3, y - r // 4),
            max(2, r // 6),
        )
        self._draw_attack_indicator(screen)


class Kapre(PatrolEnemy):
    RADIUS = 20
    SPEED = 70
    HEALTH = 6
    XP_VALUE = 35
    PATROL_OFFSETS = [
        (0, 0),
        (-120, 0),
        (-120, 80),
        (80, 80),
        (80, 0),
    ]
    COLOR = (65, 100, 75)
    OUTLINE_COLOR = (30, 50, 38)
    BARK_COLOR = (45, 65, 50)
    LEAF_COLOR = (95, 145, 90)
    EYE_COLOR = (255, 120, 80)
    VISUAL_STYLE = "kapre"
    _draw_archetype_cue = _cue_kapre

    def draw(self, screen):
        x, y = round(self.position.x), round(self.position.y)
        r = self.radius

        pygame.draw.rect(
            screen,
            self.BARK_COLOR,
            pygame.Rect(x - r // 3, y, max(6, 2 * r // 3), r),
        )
        pygame.draw.circle(screen, self.OUTLINE_COLOR, (x, y - r // 3), r + 2)
        pygame.draw.circle(screen, self.COLOR, (x, y - r // 3), r)

        pygame.draw.polygon(
            screen,
            self.LEAF_COLOR,
            [
                (x - r, y - r // 2),
                (x, y - r - r // 2),
                (x + r, y - r // 2),
                (x, y - r // 3),
            ],
        )
        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x - r // 3, y - r // 4),
            max(2, r // 6),
        )
        pygame.draw.circle(
            screen,
            self.EYE_COLOR,
            (x + r // 3, y - r // 4),
            max(2, r // 6),
        )
        self._draw_attack_indicator(screen)


class Engkanto(ChaserEnemy):
    RADIUS = 17
    SPEED = 80
    HEALTH = 2
    DETECTION_RADIUS = 180
    COLOR = (95, 190, 175)
    OUTLINE_COLOR = (35, 75, 70)
    VISUAL_STYLE = "engkanto"
    _draw_archetype_cue = _cue_engkanto


class NunoSaPunso(AmbushEnemy):
    RADIUS = 18
    SPEED = 125
    HEALTH = 3
    DETECTION_RADIUS = 110
    WINDUP_DURATION = 0.30
    BURST_DURATION = 0.28
    RECOVERY_DURATION = 0.45
    COLOR = (120, 95, 65)
    OUTLINE_COLOR = (55, 40, 25)
    VISUAL_STYLE = "nuno"
    _draw_archetype_cue = _cue_nuno


class Sigbin(ChargerEnemy):
    RADIUS = 16
    SPEED = 150
    HEALTH = 3
    DETECTION_RADIUS = 140
    WINDUP_DURATION = 0.22
    CHARGE_DURATION = 0.30
    RECOVERY_DURATION = 0.45
    ZIGZAG_AMPLITUDE = 0.65
    ZIGZAG_FREQUENCY = 14.0
    COLOR = (120, 80, 130)
    OUTLINE_COLOR = (45, 25, 55)
    VISUAL_STYLE = "sigbin"
    _draw_archetype_cue = _cue_sigbin

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.zigzag_phase = 0.0

    def _charge_direction(self, dt):
        direction = self.charge_direction.copy()
        if direction.length_squared() == 0:
            return pygame.Vector2(1, 0)
        self.zigzag_phase += dt * self.ZIGZAG_FREQUENCY
        perpendicular = pygame.Vector2(-direction.y, direction.x)
        wobble = math.sin(self.zigzag_phase) * self.ZIGZAG_AMPLITUDE
        steered = direction + perpendicular * wobble
        return steered.normalize() if steered.length_squared() > 0 else direction


class Wakwak(HoverEnemy):
    RADIUS = 16
    SPEED = 95
    HEALTH = 3
    DETECTION_RADIUS = 240
    COLOR = (95, 100, 140)
    OUTLINE_COLOR = (35, 35, 60)
    VISUAL_STYLE = "wakwak"
    _draw_archetype_cue = _cue_wakwak


class Tiyanak(AmbushEnemy):
    RADIUS = 17
    SPEED = 140
    HEALTH = 4
    DETECTION_RADIUS = 170
    WINDUP_DURATION = 0.45
    BURST_DURATION = 0.40
    RECOVERY_DURATION = 0.50
    COLOR = (185, 105, 105)
    OUTLINE_COLOR = (70, 30, 35)
    VISUAL_STYLE = "tiyanak"
    _draw_archetype_cue = _cue_tiyanak


class Mangkukulam(KitingEnemy):
    RADIUS = 18
    SPEED = 85
    HEALTH = 4
    DETECTION_RADIUS = 300
    ATTACK_RADIUS = 22
    ATTACK_COOLDOWN = 2.5
    TELEGRAPH_DURATION = 0.50
    ATTACK_DURATION = 0.25
    COLOR = (130, 70, 155)
    OUTLINE_COLOR = (45, 25, 60)
    VISUAL_STYLE = "mangkukulam"
    _draw_archetype_cue = _cue_mangkukulam


class Multo(AreaAttackEnemy):
    RADIUS = 20
    SPEED = 60
    HEALTH = 5
    DETECTION_RADIUS = 220
    ATTACK_RADIUS = 26
    ATTACK_COOLDOWN = 3.0
    TELEGRAPH_DURATION = 0.60
    ATTACK_DURATION = 0.30
    DRIFT_AMPLITUDE = 0.70
    DRIFT_FREQUENCY = 2.2
    COLOR = (175, 210, 225)
    OUTLINE_COLOR = (75, 105, 125)
    VISUAL_STYLE = "multo"
    _draw_archetype_cue = _cue_multo

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.drift_phase = 0.0

    def _move_behavior(self, dt, maze, player):
        self.drift_phase += dt * self.DRIFT_FREQUENCY
        if player is None or dt <= 0:
            self.chasing = False
            return

        offset = pygame.Vector2(
            player.position.x - self.position.x,
            player.position.y - self.position.y,
        )
        distance_squared = offset.length_squared()
        if distance_squared > self.detection_radius * self.detection_radius:
            self.chasing = False
            return
        if distance_squared == 0:
            self.chasing = True
            return

        self.chasing = True
        to_player = offset.normalize()
        perpendicular = pygame.Vector2(-to_player.y, to_player.x)
        drift = math.sin(self.drift_phase) * self.DRIFT_AMPLITUDE
        direction = to_player + perpendicular * drift
        if direction.length_squared() > 0:
            direction = direction.normalize()
        movement = direction * self.speed * dt
        self._move_axis(movement.x, "x", maze)
        self._move_axis(movement.y, "y", maze)


class Pugot(ChargerEnemy):
    RADIUS = 18
    SPEED = 130
    HEALTH = 5
    DETECTION_RADIUS = 250
    WINDUP_DURATION = 0.40
    CHARGE_DURATION = 0.40
    RECOVERY_DURATION = 0.70
    COLOR = (150, 45, 45)
    OUTLINE_COLOR = (60, 20, 20)
    VISUAL_STYLE = "pugot"
    _draw_archetype_cue = _cue_pugot


class Manananggal(DivingHoverEnemy):
    RADIUS = 18
    SPEED = 120
    HEALTH = 6
    DETECTION_RADIUS = 300
    ATTACK_RADIUS = 10
    ATTACK_COOLDOWN = 3.0
    POWER_ATTACK_DAMAGE = 2
    WINDUP_DURATION = 0.55
    DIVE_DURATION = 0.40
    RECOVERY_DURATION = 0.65
    COLOR = (190, 120, 170)
    OUTLINE_COLOR = (75, 40, 70)
    VISUAL_STYLE = "manananggal"
    _draw_archetype_cue = _cue_manananggal


class Siyokoy(ChargerEnemy):
    RADIUS = 19
    SPEED = 130
    HEALTH = 7
    DETECTION_RADIUS = 280
    WINDUP_DURATION = 0.28
    CHARGE_DURATION = 0.45
    RECOVERY_DURATION = 0.50
    APPROACH_SPEED_MULTIPLIER = 0.70
    SURGE_BASE_MULTIPLIER = 0.75
    SURGE_BONUS_MULTIPLIER = 0.35
    SURGE_FREQUENCY = 10.0
    COLOR = (70, 145, 170)
    OUTLINE_COLOR = (25, 60, 75)
    VISUAL_STYLE = "siyokoy"
    _draw_archetype_cue = _cue_siyokoy

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.surge_phase = 0.0

    def _charge_speed_multiplier(self, dt):
        self.surge_phase += dt * self.SURGE_FREQUENCY
        pulse = max(0.0, math.sin(self.surge_phase))
        return (
            self.SURGE_BASE_MULTIPLIER
            + self.SURGE_BONUS_MULTIPLIER * pulse
        )


class Magindara(OrbitEnemy):
    RADIUS = 17
    SPEED = 115
    HEALTH = 7
    DETECTION_RADIUS = 320
    COLOR = (90, 180, 150)
    OUTLINE_COLOR = (30, 75, 65)
    VISUAL_STYLE = "magindara"
    _draw_archetype_cue = _cue_magindara


class Berberoka(AreaAttackEnemy):
    RADIUS = 22
    SPEED = 65
    HEALTH = 9
    DETECTION_RADIUS = 200
    APPROACH_SPEED_MULTIPLIER = 1.0
    ATTACK_RADIUS = 40
    ATTACK_COOLDOWN = 3.5
    TELEGRAPH_DURATION = 0.80
    ATTACK_DURATION = 0.35
    POWER_ATTACK_DAMAGE = 2
    COLOR = (110, 125, 80)
    OUTLINE_COLOR = (45, 55, 30)
    VISUAL_STYLE = "berberoka"
    _draw_archetype_cue = _cue_berberoka

    def _move_behavior(self, dt, maze, player):
        ChaserEnemy._move_behavior(self, dt, maze, player)


class Kataw(ChargerEnemy):
    RADIUS = 21
    SPEED = 145
    HEALTH = 10
    DETECTION_RADIUS = 300
    WINDUP_DURATION = 0.70
    CHARGE_DURATION = 0.45
    RECOVERY_DURATION = 0.85
    ATTACK_RADIUS = 6
    ATTACK_COOLDOWN = 3.2
    POWER_ATTACK_DAMAGE = 2
    COLOR = (155, 105, 70)
    OUTLINE_COLOR = (60, 40, 25)
    VISUAL_STYLE = "kataw"
    _draw_archetype_cue = _cue_kataw
