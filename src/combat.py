"""Reusable basic-weapon combat execution for Phase 19 M3.

This module receives explicit context from ``Game``. It never imports or
mutates ``Game``, and it never changes enemy or boss health directly: every
melee hit is sent through a caller-provided damage resolver. Ranged attacks
return projectile instances so the existing projectile update loop can apply
damage through the same resolver.
"""

import math
from dataclasses import dataclass
from typing import Callable, Iterable, Optional, Tuple

import pygame

from src.projectiles import MoonArrow
from src.weapons import ATTACK_TYPE_MELEE, ATTACK_TYPE_RANGED, WeaponDefinition

WEAPON_DAMAGE_SCALE_PER_RANK = 0.08
MAX_DAMAGE_RANK = 5


@dataclass(frozen=True)
class BasicAttackResult:
    """Summary of one basic attack attempt."""

    weapon_id: Optional[str] = None
    attack_name: Optional[str] = None
    attack_type: Optional[str] = None
    damage: int = 0
    cooldown: float = 0.0
    hit_targets: Tuple[object, ...] = ()
    projectiles: Tuple[object, ...] = ()


@dataclass(frozen=True)
class AttackGeometry:
    """Read-only geometry values used by combat and range rendering."""

    attack_type: str = ""
    reach: float = 0.0
    arc_degrees: float = 0.0
    range: float = 0.0


def attack_geometry(weapon: Optional[WeaponDefinition]) -> AttackGeometry:
    """Return the exact basic-attack geometry configured for a weapon."""

    if weapon is None:
        return AttackGeometry()

    if weapon.attack_type == ATTACK_TYPE_MELEE:
        try:
            reach = float(weapon.stats.get("reach", 0.0))
        except (TypeError, ValueError):
            reach = 0.0
        try:
            arc_degrees = float(weapon.stats.get("front_arc_degrees", 0.0))
        except (TypeError, ValueError):
            arc_degrees = 0.0
        arc_degrees = max(0.0, min(360.0, arc_degrees))
        return AttackGeometry(
            attack_type=ATTACK_TYPE_MELEE,
            reach=reach,
            arc_degrees=arc_degrees,
        )

    if weapon.attack_type == ATTACK_TYPE_RANGED:
        try:
            attack_range = float(weapon.stats.get("range", 520.0))
        except (TypeError, ValueError):
            attack_range = 520.0
        return AttackGeometry(
            attack_type=ATTACK_TYPE_RANGED,
            range=max(1.0, attack_range),
        )

    return AttackGeometry(attack_type=weapon.attack_type)


def _vector(value):
    """Return a Vector2 copy for Vector2-compatible values."""

    if isinstance(value, pygame.Vector2):
        return value.copy()
    return pygame.Vector2(value)


def attack_facing(player) -> pygame.Vector2:
    """Return the normalized direction used by directional attacks."""

    direction = _vector(getattr(player, "last_direction", (1, 0)))
    if direction.length_squared() == 0:
        direction = _vector(getattr(player, "DEFAULT_FACING", (1, 0)))
    if direction.length_squared() == 0:
        return pygame.Vector2(1, 0)
    return direction.normalize()


def combat_rank(player) -> int:
    """Read and clamp the Combat upgrade rank from the player."""

    ranks = getattr(player, "upgrade_ranks", None)
    if ranks is None:
        return 0
    try:
        rank = int(ranks.get("combat", 0))
    except (AttributeError, TypeError, ValueError):
        return 0
    return max(0, min(MAX_DAMAGE_RANK, rank))


def calculate_weapon_damage(base_damage, rank=0) -> int:
    """Apply Phase 19 percentage scaling with half-up integer conversion."""

    base = max(0, int(base_damage))
    scaled_rank = max(0, min(MAX_DAMAGE_RANK, int(rank)))
    multiplier = 1.0 + WEAPON_DAMAGE_SCALE_PER_RANK * scaled_rank
    return max(1, int(math.floor(base * multiplier + 0.5)))


def resolve_weapon_damage(weapon: WeaponDefinition, player,
                          rank=None) -> int:
    """Calculate basic attack damage from weapon data and Combat rank."""

    base = weapon.stats.get("basic_damage", 1)
    if rank is None:
        rank = combat_rank(player)
    return calculate_weapon_damage(base, rank)


def attack_cooldown_for(weapon: WeaponDefinition) -> float:
    """Read the configured basic attack cooldown."""

    try:
        cooldown = float(weapon.stats.get("attack_cooldown", 0.0))
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, cooldown)


def has_line_of_sight(start, end, maze) -> bool:
    """Return whether the straight segment avoids solid maze tiles."""

    if maze is None:
        return True

    start_point = _vector(start)
    end_point = _vector(end)
    delta = end_point - start_point
    distance = delta.length()
    if distance <= 0:
        return True

    tile_size = max(1.0, float(getattr(maze, "tile_size", 40)))
    steps = max(1, math.ceil(distance / (tile_size * 0.25)))
    for step_index in range(1, steps):
        point = start_point + delta * (step_index / steps)
        col = int(point.x // tile_size)
        row = int(point.y // tile_size)
        if maze.is_wall(col, row):
            return False
    return True


def _is_valid_target(target) -> bool:
    return bool(getattr(target, "is_alive", True))


def melee_targets(player, targets: Iterable[object], weapon: WeaponDefinition,
                  facing=None, maze=None) -> Tuple[object, ...]:
    """Return valid targets inside the configured directional melee arc."""

    if facing is None:
        facing = attack_facing(player)
    facing = _vector(facing)
    if facing.length_squared() == 0:
        facing = pygame.Vector2(1, 0)
    facing = facing.normalize()

    geometry = attack_geometry(weapon)
    reach = geometry.reach
    cutoff = math.cos(math.radians(geometry.arc_degrees / 2.0))
    player_position = _vector(player.position)
    found = []
    seen_ids = set()

    for target in targets:
        if not _is_valid_target(target) or id(target) in seen_ids:
            continue
        seen_ids.add(id(target))

        target_position = _vector(target.position)
        offset = target_position - player_position
        distance = offset.length()
        target_radius = float(getattr(target, "radius", 0) or 0)
        if distance > reach + target_radius:
            continue
        if distance <= 1e-9:
            to_target = facing.copy()
        else:
            to_target = offset / distance
        if facing.dot(to_target) + 1e-9 < cutoff:
            continue
        if not has_line_of_sight(player_position, target_position, maze):
            continue
        found.append(target)

    return tuple(found)


def nearest_target(player, targets: Iterable[object], max_range):
    """Return the closest living target within the configured range."""

    try:
        max_range = float(max_range)
    except (TypeError, ValueError):
        return None
    if max_range < 0:
        return None

    player_position = _vector(player.position)
    best_target = None
    best_distance = float("inf")
    for target in targets:
        if not _is_valid_target(target):
            continue
        distance = (_vector(target.position) - player_position).length()
        if distance > max_range or distance >= best_distance:
            continue
        best_target = target
        best_distance = distance
    return best_target


def perform_melee_attack(player, targets: Iterable[object],
                         weapon: WeaponDefinition, maze=None,
                         damage_resolver=None, rank=None,
                         facing=None) -> BasicAttackResult:
    """Resolve an instant directional melee attack once per valid target."""

    damage = resolve_weapon_damage(weapon, player, rank=rank)
    cooldown = attack_cooldown_for(weapon)
    if facing is None:
        facing = attack_facing(player)

    applied = []
    for target in melee_targets(player, targets, weapon,
                                facing=facing, maze=maze):
        if damage_resolver is None:
            applied.append(target)
            continue
        if damage_resolver(target, damage) is not False:
            applied.append(target)

    return BasicAttackResult(
        weapon_id=weapon.weapon_id,
        attack_name=weapon.basic_attack_name,
        attack_type=ATTACK_TYPE_MELEE,
        damage=damage,
        cooldown=cooldown,
        hit_targets=tuple(applied),
    )


def perform_ranged_attack(player, targets: Iterable[object],
                          weapon: WeaponDefinition, maze=None,
                          rank=None, facing=None) -> BasicAttackResult:
    """Create a basic projectile aimed at the nearest target or facing."""

    damage = resolve_weapon_damage(weapon, player, rank=rank)
    cooldown = attack_cooldown_for(weapon)
    stats = weapon.stats

    try:
        speed = float(stats.get("projectile_speed", MoonArrow.SPEED))
    except (TypeError, ValueError):
        speed = float(MoonArrow.SPEED)
    speed = max(1.0, speed)

    try:
        max_range = attack_geometry(weapon).range
    except (TypeError, ValueError):
        max_range = 520.0
    max_range = max(1.0, max_range)

    try:
        projectile_radius = float(
            stats.get("projectile_radius", MoonArrow.RADIUS)
        )
    except (TypeError, ValueError):
        projectile_radius = float(MoonArrow.RADIUS)
    projectile_radius = max(1.0, projectile_radius)

    player_position = _vector(player.position)
    target = nearest_target(player, targets, max_range)
    if target is None:
        direction = attack_facing(player) if facing is None else _vector(facing)
        if direction.length_squared() == 0:
            direction = pygame.Vector2(1, 0)
        direction = direction.normalize()
        spawn_distance = player.radius + projectile_radius + 2
    else:
        target_position = _vector(target.position)
        target_offset = target_position - player_position
        target_distance = target_offset.length()
        direction = target_offset if target_distance > 0 else attack_facing(player)
        direction = direction.normalize()
        spawn_distance = min(
            player.radius + projectile_radius + 2,
            target_distance,
        )

    spawn = player_position + direction * spawn_distance
    lifetime = max(0.05, max_range / speed)
    projectile = MoonArrow(
        spawn.x,
        spawn.y,
        direction,
        speed=speed,
        radius=projectile_radius,
        lifetime=lifetime,
        damage=damage,
    )

    return BasicAttackResult(
        weapon_id=weapon.weapon_id,
        attack_name=weapon.basic_attack_name,
        attack_type=ATTACK_TYPE_RANGED,
        damage=damage,
        cooldown=cooldown,
        hit_targets=(),
        projectiles=(projectile,),
    )


def perform_basic_attack(player, targets: Iterable[object],
                         weapon: Optional[WeaponDefinition], maze=None,
                         damage_resolver: Optional[Callable] = None,
                         rank=None, facing=None) -> BasicAttackResult:
    """Dispatch one basic attack using the selected weapon definition."""

    if weapon is None:
        return BasicAttackResult()

    if weapon.attack_type == ATTACK_TYPE_MELEE:
        return perform_melee_attack(
            player,
            targets,
            weapon,
            maze=maze,
            damage_resolver=damage_resolver,
            rank=rank,
            facing=facing,
        )
    if weapon.attack_type == ATTACK_TYPE_RANGED:
        return perform_ranged_attack(
            player,
            targets,
            weapon,
            maze=maze,
            rank=rank,
            facing=facing,
        )
    return BasicAttackResult()
