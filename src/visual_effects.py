"""Reusable, non-gameplay visual helpers for attack readability.

Nothing in this module mutates combat state.  The helpers only draw shapes and
keep a small cache of translucent surfaces so per-frame allocations stay low.
"""

import math

import pygame


_TRANSLUCENT_CACHE = {}
_CACHE_LIMIT = 256


def brighten(color, amount=48):
    """Return a lighter version of ``color`` (clamped to 255)."""

    return tuple(min(255, int(channel) + int(amount)) for channel in color)


def darken(color, amount=48):
    """Return a darker version of ``color`` (clamped to 0)."""

    return tuple(max(0, int(channel) - int(amount)) for channel in color)


def _cache_store(key, surface):
    if len(_TRANSLUCENT_CACHE) >= _CACHE_LIMIT:
        _TRANSLUCENT_CACHE.clear()
    _TRANSLUCENT_CACHE[key] = surface


def draw_translucent_circle(screen, color, center, radius, alpha):
    """Draw a filled circle blended over the screen."""

    radius = int(round(radius))
    alpha = int(alpha)
    if radius <= 0 or alpha <= 0:
        return
    color = tuple(color)
    key = ("circle", radius, color, alpha)
    surface = _TRANSLUCENT_CACHE.get(key)
    if surface is None:
        size = radius * 2 + 1
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(
            surface,
            (*color, alpha),
            (radius, radius),
            radius,
        )
        _cache_store(key, surface)
    screen.blit(
        surface,
        (int(round(center[0])) - radius, int(round(center[1])) - radius),
    )


def draw_translucent_ring(screen, color, center, radius, width, alpha):
    """Draw a filled band / outline with alpha blending."""

    radius = int(round(radius))
    width = max(1, int(round(width)))
    alpha = int(alpha)
    if radius <= 0 or alpha <= 0:
        return
    color = tuple(color)
    key = ("ring", radius, width, color, alpha)
    surface = _TRANSLUCENT_CACHE.get(key)
    if surface is None:
        margin = width + 1
        size = (radius + margin) * 2 + 1
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        middle = (radius + margin, radius + margin)
        pygame.draw.circle(
            surface,
            (*color, alpha),
            middle,
            radius,
            width,
        )
        _cache_store(key, surface)
    else:
        margin = width + 1
    screen.blit(
        surface,
        (
            int(round(center[0])) - (radius + margin),
            int(round(center[1])) - (radius + margin),
        ),
    )


def draw_translucent_polygon(screen, color, points, alpha):
    """Draw a filled polygon blended over the screen."""

    alpha = int(alpha)
    if alpha <= 0 or len(points) < 3:
        return
    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    left = int(math.floor(min(xs)))
    top = int(math.floor(min(ys)))
    width = max(1, int(math.ceil(max(xs))) - left + 1)
    height = max(1, int(math.ceil(max(ys))) - top + 1)
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    local = [(round(x - left), round(y - top)) for x, y in points]
    pygame.draw.polygon(surface, (*tuple(color), alpha), local)
    screen.blit(surface, (left, top))


def arc_points(center, radius, start_degrees, end_degrees, segments=28):
    """Return points along a circular arc in screen coordinates."""

    radius = float(radius)
    if radius <= 0:
        return []
    if end_degrees < start_degrees:
        start_degrees, end_degrees = end_degrees, start_degrees
    segments = max(1, int(segments))
    start = math.radians(start_degrees)
    end = math.radians(end_degrees)
    points = []
    for index in range(segments + 1):
        angle = start + (end - start) * (index / segments)
        points.append((
            center[0] + math.cos(angle) * radius,
            center[1] + math.sin(angle) * radius,
        ))
    return points


def draw_arc(screen, color, center, radius, start_degrees, end_degrees,
             width=2, segments=28):
    """Draw a circular arc outline."""

    points = arc_points(
        center, radius, start_degrees, end_degrees, segments=segments
    )
    if len(points) >= 2:
        pygame.draw.lines(screen, color, False, points, max(1, int(width)))


def draw_translucent_sector(screen, color, center, radius, start_degrees,
                            end_degrees, alpha, segments=28):
    """Draw a filled sector blended over the screen."""

    if int(alpha) <= 0:
        return
    points = [(center[0], center[1])]
    points.extend(arc_points(
        center, radius, start_degrees, end_degrees, segments=segments
    ))
    if len(points) >= 3:
        draw_translucent_polygon(screen, color, points, alpha)


def draw_dashed_line(screen, color, start, end, width=2, dash=10, gap=6):
    """Draw a dashed line between two points."""

    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length <= 0:
        return
    ux = dx / length
    uy = dy / length
    position = 0.0
    dash = max(1.0, float(dash))
    gap = max(1.0, float(gap))
    while position < length:
        segment_end = min(length, position + dash)
        pygame.draw.line(
            screen,
            color,
            (
                round(start[0] + ux * position),
                round(start[1] + uy * position),
            ),
            (
                round(start[0] + ux * segment_end),
                round(start[1] + uy * segment_end),
            ),
            width,
        )
        position += dash + gap


def draw_dashed_circle(screen, color, center, radius, width=2,
                       dash_degrees=18, gap_degrees=12):
    """Draw a dashed circle using short arc segments."""

    radius = max(1.0, float(radius))
    if radius <= 0:
        return
    step = math.radians(max(1.0, dash_degrees + gap_degrees))
    dash = math.radians(max(1.0, dash_degrees))
    angle = 0.0
    while angle < math.tau:
        end_angle = min(math.tau, angle + dash)
        steps = max(2, int((end_angle - angle) / 0.18) + 1)
        points = []
        for index in range(steps + 1):
            sample = angle + (end_angle - angle) * (index / steps)
            points.append((
                round(center[0] + math.cos(sample) * radius),
                round(center[1] + math.sin(sample) * radius),
            ))
        pygame.draw.lines(screen, color, False, points, width)
        angle += step


def draw_chevron(screen, color, center, direction, size=8, width=2):
    """Draw an arrowhead centred on ``center`` pointing along ``direction``."""

    dx, dy = direction
    length = math.hypot(dx, dy)
    if length <= 0:
        return
    ux = dx / length
    uy = dy / length
    px = -uy
    py = ux
    tip = (
        round(center[0] + ux * size),
        round(center[1] + uy * size),
    )
    back = (
        round(center[0] - ux * size),
        round(center[1] - uy * size),
    )
    left = (
        round(back[0] + px * size),
        round(back[1] + py * size),
    )
    right = (
        round(back[0] - px * size),
        round(back[1] - py * size),
    )
    pygame.draw.lines(screen, color, False, [left, tip, right], width)


def lane_polygon(start, end, half_width):
    """Return the four corners of a body-width swept lane."""

    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length <= 0:
        return []
    px = -dy / length * half_width
    py = dx / length * half_width
    return [
        (start[0] + px, start[1] + py),
        (end[0] + px, end[1] + py),
        (end[0] - px, end[1] - py),
        (start[0] - px, start[1] - py),
    ]


def draw_warning_lane(screen, color, start, end, half_width, width=2,
                      spacing=18, tick=7):
    """Draw a body-width attack lane with dashed edges and warning ticks."""

    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length <= 0:
        return
    ux = dx / length
    uy = dy / length
    px = -uy * half_width
    py = ux * half_width

    draw_dashed_line(
        screen,
        color,
        (start[0] + px, start[1] + py),
        (end[0] + px, end[1] + py),
        width,
        12,
        7,
    )
    draw_dashed_line(
        screen,
        color,
        (start[0] - px, start[1] - py),
        (end[0] - px, end[1] - py),
        width,
        12,
        7,
    )

    position = spacing
    flip = 1
    while position < length:
        cx = start[0] + ux * position
        cy = start[1] + uy * position
        tick_half = tick * flip
        pygame.draw.line(
            screen,
            color,
            (
                round(cx - px / max(1.0, half_width) * tick_half),
                round(cy - py / max(1.0, half_width) * tick_half),
            ),
            (
                round(cx + px / max(1.0, half_width) * tick_half),
                round(cy + py / max(1.0, half_width) * tick_half),
            ),
            max(1, width - 1),
        )
        position += spacing
        flip *= -1


def draw_sequence_pips(screen, color, center, count, active_index,
                       radius=14, spacing=6):
    """Small dots that show the order of a multi-impact attack."""

    if count <= 0:
        return
    total = count * spacing
    start_x = center[0] - total / 2 + spacing / 2
    for index in range(count):
        x = round(start_x + index * spacing)
        y = round(center[1] - radius)
        dot_radius = 3 if index == active_index else 2
        pygame.draw.circle(screen, color, (x, y), dot_radius)


class DamageBurst:
    """Brief, non-blocking confirmation that the hero lost health."""

    DURATION = 0.42
    COLOR = (255, 95, 85)
    CORE_COLOR = (255, 235, 180)

    def __init__(self, position, radius=10):
        self.position = pygame.Vector2(position)
        self.radius = max(1.0, float(radius))
        self.elapsed = 0.0

    @property
    def active(self):
        return self.elapsed < self.DURATION

    def update(self, dt):
        self.elapsed = min(self.DURATION, self.elapsed + max(0.0, dt))

    def draw(self, screen):
        if not self.active:
            return
        progress = self.elapsed / self.DURATION
        center = (
            round(self.position.x),
            round(self.position.y),
        )
        ring_radius = self.radius + 6.0 + 30.0 * progress
        alpha = int(225 * (1.0 - progress))
        draw_translucent_ring(
            screen, self.COLOR, center, ring_radius, 3, alpha
        )
        if progress < 0.45:
            core_radius = self.radius + 2.0 + 12.0 * progress
            draw_translucent_ring(
                screen,
                self.CORE_COLOR,
                center,
                core_radius,
                2,
                int(200 * (1.0 - progress / 0.45)),
            )
        spark_inner = self.radius + 2.0 + 12.0 * progress
        spark_outer = spark_inner + 7.0 * (1.0 - progress)
        for index in range(4):
            angle = math.pi / 4.0 + index * math.pi / 2.0
            start = (
                center[0] + math.cos(angle) * spark_inner,
                center[1] + math.sin(angle) * spark_inner,
            )
            end = (
                center[0] + math.cos(angle) * spark_outer,
                center[1] + math.sin(angle) * spark_outer,
            )
            pygame.draw.line(screen, self.COLOR, start, end, 2)
