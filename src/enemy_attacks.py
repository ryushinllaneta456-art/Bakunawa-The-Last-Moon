"""Reusable enemy attack hit helpers.

This module intentionally has no dependency on Game.  Callers supply the
player, maze, and a damage callback so enemy/boss attack resolution stays
separate from hero weapon combat.
"""


class AttackHit:
    """A single, already-validated active attack area.

    ``matches`` may be supplied by attack implementations with custom shapes.
    It is only called for attacks whose state machine has already opened an
    active window and registered its one-hit flags.
    """

    def __init__(self, source, damage, center=None, radius=0.0,
                 shape="circle", origin=None, inner_radius=0.0,
                 outer_radius=0.0, start=None, end=None, width=0.0,
                 matches=None, register=None, on_hit=None):
        self.source = source
        self.damage = float(damage)
        self.center = center
        self.radius = float(radius)
        self.shape = shape
        self.origin = origin
        self.inner_radius = float(inner_radius)
        self.outer_radius = float(outer_radius)
        self.start = start
        self.end = end
        self.width = float(width)
        self.matches = matches
        self.register = register
        self.on_hit = on_hit


def _position(value):
    return getattr(value, "position", value)


def circle_contains_player(player, center, radius):
    if player is None or center is None:
        return False
    target = _position(player)
    dx = target.x - center.x
    dy = target.y - center.y
    return dx * dx + dy * dy <= radius * radius


def ring_contains_player(player, center, inner_radius, outer_radius):
    if player is None or center is None:
        return False
    target = _position(player)
    dx = target.x - center.x
    dy = target.y - center.y
    distance = (dx * dx + dy * dy) ** 0.5
    return inner_radius <= distance <= outer_radius


def segment_contains_player(player, start, end, width):
    if player is None or start is None or end is None:
        return False
    target = _position(player)
    sx = end.x - start.x
    sy = end.y - start.y
    length_squared = sx * sx + sy * sy
    if length_squared == 0:
        dx = target.x - start.x
        dy = target.y - start.y
        return dx * dx + dy * dy <= (width / 2.0) ** 2
    ratio = (
        (target.x - start.x) * sx + (target.y - start.y) * sy
    ) / length_squared
    ratio = max(0.0, min(1.0, ratio))
    closest_x = start.x + sx * ratio
    closest_y = start.y + sy * ratio
    dx = target.x - closest_x
    dy = target.y - closest_y
    return dx * dx + dy * dy <= (width / 2.0) ** 2


def segment_clear(start, end, maze):
    """Return True when a straight attack path does not cross a wall tile."""

    if maze is None or start is None or end is None:
        return True
    tile = float(getattr(maze, "tile_size", 40))
    if tile <= 0:
        return True
    dx = end.x - start.x
    dy = end.y - start.y
    distance = (dx * dx + dy * dy) ** 0.5
    steps = max(1, int(distance / (tile / 2.0)) + 1)
    for index in range(steps + 1):
        ratio = index / steps
        x = start.x + dx * ratio
        y = start.y + dy * ratio
        col = int(x // tile)
        row = int(y // tile)
        if maze.is_wall(col, row):
            return False
    return True


def hit_reaches_player(hit, player, maze=None):
    if player is None or getattr(player, "health", 1) <= 0:
        return False

    if hit.matches is not None:
        if not hit.matches(player, maze):
            return False
    elif hit.shape == "ring":
        if not ring_contains_player(
                player, hit.center, hit.inner_radius, hit.outer_radius):
            return False
    elif hit.shape == "segment":
        if not segment_contains_player(player, hit.start, hit.end, hit.width):
            return False
    elif not circle_contains_player(player, hit.center, hit.radius):
        return False

    origin = hit.origin
    if origin is None and hit.shape == "segment":
        origin = hit.start
    if origin is None:
        origin = hit.center
    return segment_clear(origin, _position(player), maze)


def resolve_attack_hits(hits, player, maze=None, damage_callback=None):
    """Resolve validated active hits through an explicit damage callback."""

    applied = False
    for hit in hits or ():
        if hit is None:
            continue
        if not hit_reaches_player(hit, player, maze):
            continue
        if hit.register is not None:
            hit.register()
        if hit.on_hit is not None:
            hit.on_hit()
        if hit.damage > 0 and damage_callback is not None:
            if damage_callback(hit.damage):
                applied = True
    return applied
