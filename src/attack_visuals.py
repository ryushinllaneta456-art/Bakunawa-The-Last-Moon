"""Visual-only hero weapon rendering, attack effects, and range indicators.

This module never changes combat state, attack timers, damage, or hit tests.
It only reads the selected weapon and draws procedural shapes around the hero.
"""

import math

import pygame

from src import visual_effects as fx
from src.combat import (
    attack_facing,
    attack_geometry,
    has_line_of_sight,
    melee_targets,
    nearest_target,
)
from src.weapons import (
    ATTACK_TYPE_MELEE,
    ATTACK_TYPE_RANGED,
    WEAPON_ID_CELESTIAL_AXE,
    WEAPON_ID_CRESCENT_SCYTHE,
    WEAPON_ID_LUNAR_BOW,
    WEAPON_ID_MOONBLADE,
)


WEAPON_COLORS = {
    WEAPON_ID_MOONBLADE: (205, 238, 255),
    WEAPON_ID_CRESCENT_SCYTHE: (150, 255, 205),
    WEAPON_ID_LUNAR_BOW: (190, 225, 255),
    WEAPON_ID_CELESTIAL_AXE: (255, 205, 120),
}

WEAPON_GLOW_COLORS = {
    WEAPON_ID_MOONBLADE: (115, 205, 255),
    WEAPON_ID_CRESCENT_SCYTHE: (85, 220, 165),
    WEAPON_ID_LUNAR_BOW: (110, 165, 235),
    WEAPON_ID_CELESTIAL_AXE: (255, 145, 65),
}

ATTACK_DURATIONS = {
    WEAPON_ID_MOONBLADE: 0.18,
    WEAPON_ID_CRESCENT_SCYTHE: 0.27,
    WEAPON_ID_LUNAR_BOW: 0.21,
    WEAPON_ID_CELESTIAL_AXE: 0.35,
}


def _normalized(vector):
    vector = pygame.Vector2(vector)
    if vector.length_squared() == 0:
        return pygame.Vector2(1, 0)
    return vector.normalize()


def _angle_degrees(vector):
    vector = _normalized(vector)
    return math.degrees(math.atan2(vector.y, vector.x))


def _ease_out(progress):
    progress = max(0.0, min(1.0, float(progress)))
    return 1.0 - (1.0 - progress) ** 3


def _polar(center, angle_degrees, radius):
    angle = math.radians(angle_degrees)
    return pygame.Vector2(
        center[0] + math.cos(angle) * radius,
        center[1] + math.sin(angle) * radius,
    )


def draw_held_weapon(screen, position, radius, weapon, facing):
    """Draw the selected weapon attached to the hero, even while idle."""

    if weapon is None:
        return

    facing = _normalized(facing)
    perpendicular = pygame.Vector2(-facing.y, facing.x)
    center = pygame.Vector2(position)
    angle = _angle_degrees(facing)
    color = WEAPON_COLORS.get(weapon.weapon_id, (220, 230, 245))
    glow = WEAPON_GLOW_COLORS.get(weapon.weapon_id, (160, 210, 245))
    hand = center + facing * (radius * 0.35) + perpendicular * (radius * 0.55)

    if weapon.weapon_id == WEAPON_ID_MOONBLADE:
        guard = hand + facing * (radius * 0.50)
        tip = hand + facing * (radius * 1.55) + perpendicular * (radius * 0.28)
        pygame.draw.line(screen, (70, 60, 55), hand, guard, 3)
        pygame.draw.line(screen, color, guard, tip, 3)
        pygame.draw.line(screen, glow, guard, tip, 1)
        fx.draw_arc(
            screen,
            color,
            tip,
            radius * 0.34,
            angle - 100.0,
            angle + 18.0,
            2,
            10,
        )
        return

    if weapon.weapon_id == WEAPON_ID_CRESCENT_SCYTHE:
        shaft_start = hand - facing * (radius * 0.55) - perpendicular * (
            radius * 0.25
        )
        shaft_end = hand + facing * (radius * 1.25) + perpendicular * (
            radius * 0.35
        )
        pygame.draw.line(screen, (70, 60, 55), shaft_start, shaft_end, 3)
        blade_center = shaft_end
        fx.draw_arc(
            screen,
            color,
            blade_center,
            radius * 0.48,
            angle - 125.0,
            angle + 25.0,
            4,
            14,
        )
        fx.draw_arc(
            screen,
            glow,
            blade_center,
            radius * 0.48,
            angle - 120.0,
            angle + 20.0,
            1,
            14,
        )
        return

    if weapon.weapon_id == WEAPON_ID_LUNAR_BOW:
        bow_center = center + facing * (radius * 0.72)
        bow_radius = radius * 0.95
        points = fx.arc_points(
            bow_center,
            bow_radius,
            angle - 82.0,
            angle + 82.0,
            segments=14,
        )
        if len(points) >= 2:
            pygame.draw.lines(screen, color, False, points, 3)
            pygame.draw.lines(screen, glow, False, points, 1)
            pygame.draw.line(screen, (230, 240, 255), points[0], points[-1], 1)
        return

    if weapon.weapon_id == WEAPON_ID_CELESTIAL_AXE:
        shaft_start = hand - facing * (radius * 0.25)
        shaft_end = hand + facing * (radius * 1.45)
        pygame.draw.line(screen, (95, 70, 45), shaft_start, shaft_end, 4)
        head_center = shaft_end + perpendicular * (radius * 0.16)
        head = [
            head_center + perpendicular * (radius * 0.45),
            head_center + facing * (radius * 0.32),
            head_center - perpendicular * (radius * 0.45),
            head_center - facing * (radius * 0.20),
        ]
        pygame.draw.polygon(screen, color, head)
        pygame.draw.polygon(screen, glow, head, 2)
        return

    pygame.draw.line(screen, color, hand, hand + facing * (radius * 1.2), 3)


class AttackVisual:
    """One short-lived, visual-only basic-attack animation."""

    def __init__(self, weapon_id, position, facing, geometry,
                 hit_positions=(), duration=None):
        self.weapon_id = weapon_id
        self.origin = pygame.Vector2(position)
        self.facing = _normalized(facing)
        self.geometry = geometry
        self.hit_positions = tuple(
            pygame.Vector2(position) for position in hit_positions
        )
        self.duration = max(
            0.01,
            float(
                ATTACK_DURATIONS.get(weapon_id, 0.20)
                if duration is None else duration
            ),
        )
        self.elapsed = 0.0

    @property
    def active(self):
        return self.elapsed < self.duration

    def update(self, dt):
        self.elapsed = min(
            self.duration, self.elapsed + max(0.0, float(dt))
        )

    def draw(self, screen, player_position, player_radius=20):
        if not self.active:
            return

        progress = max(0.0, min(1.0, self.elapsed / self.duration))
        center = pygame.Vector2(player_position)
        color = WEAPON_COLORS.get(self.weapon_id, (225, 235, 250))
        glow = WEAPON_GLOW_COLORS.get(self.weapon_id, (150, 210, 255))
        angle = _angle_degrees(self.facing)

        if self.weapon_id == WEAPON_ID_LUNAR_BOW:
            self._draw_bow(screen, center, progress, color, glow, angle)
        elif self.weapon_id == WEAPON_ID_CELESTIAL_AXE:
            self._draw_sweep(
                screen,
                center,
                progress,
                color,
                glow,
                angle,
                trail_degrees=62.0,
                width=5,
                heavy=True,
            )
        elif self.weapon_id == WEAPON_ID_CRESCENT_SCYTHE:
            self._draw_sweep(
                screen,
                center,
                progress,
                color,
                glow,
                angle,
                trail_degrees=68.0,
                width=4,
            )
        else:
            self._draw_sweep(
                screen,
                center,
                progress,
                color,
                glow,
                angle,
                trail_degrees=38.0,
                width=3,
            )

        self._draw_impacts(screen, progress, color, glow)

    def _draw_sweep(self, screen, center, progress, color, glow, angle,
                    trail_degrees, width, heavy=False):
        reach = max(1.0, float(self.geometry.reach))
        half_arc = max(1.0, float(self.geometry.arc_degrees) / 2.0)
        start = angle - half_arc
        end = angle + half_arc
        sweep = start + (end - start) * _ease_out(progress)
        trail_start = max(start, sweep - trail_degrees)
        fade = max(0.0, 1.0 - progress)

        fx.draw_translucent_sector(
            screen,
            glow,
            center,
            reach,
            start,
            end,
            int(24 * fade),
            segments=24,
        )
        if trail_start < sweep:
            fx.draw_translucent_sector(
                screen,
                color,
                center,
                reach,
                trail_start,
                sweep,
                int((68 if heavy else 52) * fade),
                segments=12,
            )
            fx.draw_arc(
                screen, color, center, reach, trail_start, sweep, width, 14
            )
            fx.draw_arc(
                screen,
                glow,
                center,
                reach * 0.72,
                trail_start,
                sweep,
                max(1, width - 1),
                14,
            )

        leading = _polar(center, sweep, reach)
        inner = _polar(center, sweep, reach * 0.38)
        pygame.draw.line(screen, color, inner, leading, width)
        if heavy:
            pygame.draw.line(
                screen, glow, center, leading, max(1, width - 2)
            )

        for fraction in (0.25, 0.5, 0.75):
            chevron_angle = start + (end - start) * fraction
            point = _polar(center, chevron_angle, reach * 0.92)
            tangent = _polar((0.0, 0.0), chevron_angle + 90.0, 1.0)
            fx.draw_chevron(
                screen, glow, point, tangent, size=6, width=2
            )

    def _draw_bow(self, screen, center, progress, color, glow, angle):
        facing = self.facing
        perpendicular = pygame.Vector2(-facing.y, facing.x)
        forward = center + facing * 18.0
        bow_radius = 24.0
        points = fx.arc_points(
            forward, bow_radius, angle - 82.0, angle + 82.0, segments=14
        )
        if len(points) >= 2:
            pygame.draw.lines(screen, color, False, points, 4)
            pygame.draw.lines(screen, glow, False, points, 2)

        pull = max(0.0, 1.0 - progress / 0.24) * 11.0
        nock = forward - facing * pull
        tip_a = pygame.Vector2(points[0]) if points else forward
        tip_b = pygame.Vector2(points[-1]) if points else forward
        pygame.draw.line(screen, (235, 245, 255), tip_a, nock, 1)
        pygame.draw.line(screen, (235, 245, 255), tip_b, nock, 1)

        release = max(0.0, 1.0 - progress / 0.68)
        if release > 0.0:
            end = center + facing * (72.0 + 42.0 * progress)
            fx.draw_dashed_line(
                screen,
                glow,
                forward + facing * 5.0,
                end,
                2,
                10,
                6,
            )
            fx.draw_chevron(
                screen, color, end, facing, size=7, width=2
            )
            pygame.draw.circle(
                screen,
                color,
                (round(center.x), round(center.y)),
                max(2, int(6 * release)),
                2,
            )
            fx.draw_translucent_ring(
                screen,
                glow,
                (round(center.x), round(center.y)),
                20.0 + 34.0 * progress,
                2,
                int(90 * release),
            )

        pygame.draw.line(
            screen,
            color,
            center + perpendicular * 5.0,
            center - perpendicular * 5.0,
            2,
        )

    def _draw_impacts(self, screen, progress, color, glow):
        if progress < 0.08:
            return
        fade = max(0.0, 1.0 - progress)
        positions = list(self.hit_positions)
        if (not positions
                and self.weapon_id == WEAPON_ID_CELESTIAL_AXE):
            fallback = self.origin + self.facing * max(
                1.0, float(self.geometry.reach) * 0.85
            )
            positions = [fallback]

        for position in positions:
            position = pygame.Vector2(position)
            ring_radius = 9.0 + 20.0 * progress
            fx.draw_translucent_ring(
                screen,
                color,
                (round(position.x), round(position.y)),
                ring_radius,
                3,
                int(150 * fade),
            )
            for index in range(4):
                spark_angle = math.pi / 4.0 + index * math.pi / 2.0
                inner = ring_radius + 2.0
                outer = inner + 8.0 * fade
                start = (
                    position.x + math.cos(spark_angle) * inner,
                    position.y + math.sin(spark_angle) * inner,
                )
                end = (
                    position.x + math.cos(spark_angle) * outer,
                    position.y + math.sin(spark_angle) * outer,
                )
                pygame.draw.line(screen, glow, start, end, 2)


def create_attack_visual(result, player, weapon):
    """Build the visual for a successful basic attack without touching combat."""

    if result is None or weapon is None:
        return None
    if getattr(result, "weapon_id", None) is None:
        return None

    facing = attack_facing(player)
    hit_positions = []
    for target in getattr(result, "hit_targets", ()):
        position = getattr(target, "position", None)
        if position is not None:
            hit_positions.append(pygame.Vector2(position))

    return AttackVisual(
        result.weapon_id,
        player.position,
        facing,
        attack_geometry(weapon),
        hit_positions=hit_positions,
    )


def _visible_arc_spans(center, radius, start, end, maze):
    if maze is None:
        return [(start, end)]

    span_length = abs(end - start)
    samples = max(4, int(span_length / 3.0) + 1)
    clear_spans = []
    span_start = None
    previous = start
    for index in range(samples + 1):
        angle = start + (end - start) * (index / samples)
        endpoint = _polar(center, angle, radius)
        clear = has_line_of_sight(center, endpoint, maze)
        if clear and span_start is None:
            span_start = angle
        elif not clear and span_start is not None:
            clear_spans.append((span_start, previous))
            span_start = None
        previous = angle
    if span_start is not None:
        clear_spans.append((span_start, end))
    return clear_spans


def _draw_melee_range(screen, player, weapon, combatants, maze):
    geometry = attack_geometry(weapon)
    reach = max(1.0, geometry.reach)
    half_arc = max(1.0, geometry.arc_degrees / 2.0)
    facing = attack_facing(player)
    center = pygame.Vector2(player.position)
    angle = _angle_degrees(facing)
    start = angle - half_arc
    end = angle + half_arc
    color = WEAPON_GLOW_COLORS.get(weapon.weapon_id, (150, 210, 255))
    light = WEAPON_COLORS.get(weapon.weapon_id, (220, 235, 255))

    for span_start, span_end in _visible_arc_spans(
            center, reach, start, end, maze):
        if span_end > span_start:
            fx.draw_translucent_sector(
                screen,
                color,
                center,
                reach,
                span_start,
                span_end,
                26,
                segments=max(3, int((span_end - span_start) / 4.0) + 2),
            )

    fx.draw_arc(screen, color, center, reach, start, end, 1, 28)
    fx.draw_arc(
        screen, light, center, reach * 0.72, start, end, 1, 28
    )
    pygame.draw.line(
        screen,
        color,
        center,
        _polar(center, start, reach),
        2,
    )
    pygame.draw.line(
        screen,
        color,
        center,
        _polar(center, end, reach),
        2,
    )
    for fraction in (0.25, 0.5, 0.75):
        chevron_angle = start + (end - start) * fraction
        point = _polar(center, chevron_angle, reach)
        tangent = _polar((0.0, 0.0), chevron_angle + 90.0, 1.0)
        fx.draw_chevron(screen, light, point, tangent, size=6, width=2)

    for target in melee_targets(
            player, combatants, weapon, facing=facing, maze=maze):
        target_position = getattr(target, "position", None)
        if target_position is None:
            continue
        target_radius = float(getattr(target, "radius", 0) or 0)
        fx.draw_dashed_circle(
            screen,
            light,
            (round(target_position.x), round(target_position.y)),
            target_radius + 4.0,
            2,
            14,
            10,
        )


def _draw_bow_range(screen, player, weapon, combatants, maze):
    geometry = attack_geometry(weapon)
    attack_range = max(1.0, geometry.range)
    center = pygame.Vector2(player.position)
    facing = attack_facing(player)
    color = WEAPON_GLOW_COLORS.get(weapon.weapon_id, (110, 165, 235))
    light = WEAPON_COLORS.get(weapon.weapon_id, (190, 225, 255))

    fx.draw_dashed_circle(
        screen,
        color,
        (round(center.x), round(center.y)),
        attack_range,
        2,
        12,
        9,
    )
    for fraction in (0.0, 0.25, 0.5, 0.75):
        angle = math.degrees(math.atan2(facing.y, facing.x)) + fraction * 90.0
        point = _polar(center, angle, attack_range)
        tangent = _polar((0.0, 0.0), angle + 90.0, 1.0)
        fx.draw_chevron(screen, light, point, tangent, size=7, width=2)

    target = nearest_target(player, combatants, attack_range)
    if target is None:
        end = center + facing * min(attack_range, 150.0)
        fx.draw_dashed_line(screen, color, center, end, 1, 9, 7)
        return

    target_position = pygame.Vector2(target.position)
    clear = has_line_of_sight(center, target_position, maze)
    path_color = (145, 255, 185) if clear else (255, 130, 115)
    fx.draw_dashed_line(
        screen, path_color, center, target_position, 2, 10, 7
    )
    target_radius = float(getattr(target, "radius", 0) or 0)
    fx.draw_dashed_circle(
        screen,
        path_color,
        (round(target_position.x), round(target_position.y)),
        target_radius + 4.0,
        2,
        14,
        10,
    )


def draw_range_indicator(screen, player, weapon, combatants, maze):
    """Draw the selected weapon's read-only attack range."""

    if player is None or weapon is None:
        return

    geometry = attack_geometry(weapon)
    if geometry.attack_type == ATTACK_TYPE_MELEE:
        _draw_melee_range(screen, player, weapon, combatants, maze)
    elif geometry.attack_type == ATTACK_TYPE_RANGED:
        _draw_bow_range(screen, player, weapon, combatants, maze)


def range_label(weapon):
    """Return the HUD label for the current weapon's exact range values."""

    if weapon is None:
        return ""
    geometry = attack_geometry(weapon)
    if geometry.attack_type == ATTACK_TYPE_MELEE:
        return (
            f"{int(round(geometry.reach))}px / "
            f"{int(round(geometry.arc_degrees))}deg"
        )
    if geometry.attack_type == ATTACK_TYPE_RANGED:
        return f"{int(round(geometry.range))}px"
    return ""
