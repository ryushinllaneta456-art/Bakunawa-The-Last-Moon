"""Story-driven Lunar Shift data definitions for Phase 19.

This module is data/state only. It does not change the existing Q/Space Lunar
Shift gameplay, which remains in ``src.game`` until a later milestone.
"""

from dataclasses import dataclass, field
from typing import Dict, Mapping, Tuple


MIN_LUNAR_RANK = 1
MAX_LUNAR_RANK = 3
RANK_LABELS: Mapping[int, str] = {
    1: "Rank I",
    2: "Rank II",
    3: "Rank III",
}

LUNAR_ABILITY_NEW_MOON = "new_moon"
LUNAR_ABILITY_CRESCENT_MOON = "crescent_moon"
LUNAR_ABILITY_HALF_MOON = "half_moon"
LUNAR_ABILITY_WAXING_GIBBOUS = "waxing_gibbous"
LUNAR_ABILITY_FULL_MOON = "full_moon"

STORY_UNLOCK_LEVELS = (
    (LUNAR_ABILITY_NEW_MOON, 1),
    (LUNAR_ABILITY_CRESCENT_MOON, 2),
    (LUNAR_ABILITY_HALF_MOON, 3),
    (LUNAR_ABILITY_WAXING_GIBBOUS, 4),
    (LUNAR_ABILITY_FULL_MOON, 5),
)


@dataclass(frozen=True)
class LunarShiftAbility:
    """Static definition for one story Lunar Shift ability."""

    ability_id: str
    display_name: str
    subtitle: str
    description: str
    story_unlock_level: int
    duration: float
    cooldown: float
    effect_params: Mapping[str, object] = field(default_factory=dict)

    @property
    def full_name(self) -> str:
        return f"{self.display_name} — {self.subtitle}"


LUNAR_SHIFT_ABILITIES: Tuple[LunarShiftAbility, ...] = (
    LunarShiftAbility(
        ability_id=LUNAR_ABILITY_NEW_MOON,
        display_name="New Moon",
        subtitle="Shadow Veil",
        description="Veils the hero in shadow so enemies lose track of them.",
        story_unlock_level=1,
        duration=6.0,
        cooldown=15.0,
        effect_params={
            "invisible_to_enemies": True,
            "enemy_detection_disabled": True,
        },
    ),
    LunarShiftAbility(
        ability_id=LUNAR_ABILITY_CRESCENT_MOON,
        display_name="Crescent Moon",
        subtitle="Lunar Haste",
        description="Quickens the hero's steps with crescent moonlight.",
        story_unlock_level=2,
        duration=5.5,
        cooldown=15.0,
        effect_params={
            "movement_speed_multiplier": 1.35,
        },
    ),
    LunarShiftAbility(
        ability_id=LUNAR_ABILITY_HALF_MOON,
        display_name="Half Moon",
        subtitle="Lunar Shield",
        description="Wraps the hero in a protective half-moon barrier.",
        story_unlock_level=3,
        duration=5.0,
        cooldown=15.0,
        effect_params={
            "shield": True,
            "damage_reduction": 0.25,
        },
    ),
    LunarShiftAbility(
        ability_id=LUNAR_ABILITY_WAXING_GIBBOUS,
        display_name="Waxing Gibbous",
        subtitle="Lunar Empowerment",
        description="Charges the hero's attacks with growing lunar power.",
        story_unlock_level=4,
        duration=5.0,
        cooldown=15.0,
        effect_params={
            "attack_damage_multiplier": 1.35,
        },
    ),
    LunarShiftAbility(
        ability_id=LUNAR_ABILITY_FULL_MOON,
        display_name="Full Moon",
        subtitle="Lunar Time Freeze",
        description="Slows the world under a full moon while limiting bosses to a brief resistance window.",
        story_unlock_level=5,
        duration=3.5,
        cooldown=15.0,
        effect_params={
            "enemy_movement_multiplier": 0.0,
            "boss_movement_multiplier": 0.25,
            "boss_effect_cap": 1.0,
        },
    ),
)

LUNAR_SHIFT_BY_ID: Dict[str, LunarShiftAbility] = {
    ability.ability_id: ability for ability in LUNAR_SHIFT_ABILITIES
}


class LunarShiftState:
    """Mutable rank state for one Lunar Shift ability."""

    def __init__(self, ability_id: str,
                 rank: int = MIN_LUNAR_RANK):
        if ability_id not in LUNAR_SHIFT_BY_ID:
            raise ValueError(f"Unknown Lunar Shift ability id: {ability_id!r}")
        self.ability_id = ability_id
        self.rank = MIN_LUNAR_RANK
        self.set_rank(rank)

    @property
    def definition(self) -> LunarShiftAbility:
        return LUNAR_SHIFT_BY_ID[self.ability_id]

    @property
    def rank_label(self) -> str:
        return RANK_LABELS[self.rank]

    def set_rank(self, rank: int) -> None:
        value = int(rank)
        if value < MIN_LUNAR_RANK or value > MAX_LUNAR_RANK:
            raise ValueError(
                f"Lunar Shift rank must be between {MIN_LUNAR_RANK} and "
                f"{MAX_LUNAR_RANK}; got {value}."
            )
        self.rank = value

    def advance_rank(self) -> bool:
        """Advance one rank; card-driven upgrades will use this later."""

        if self.rank >= MAX_LUNAR_RANK:
            return False
        self.rank += 1
        return True

    def is_story_unlocked_for_level(self, level: int) -> bool:
        return int(level) >= self.definition.story_unlock_level

    def snapshot(self) -> Dict[str, object]:
        return {
            "ability_id": self.ability_id,
            "rank": self.rank,
        }

    def restore(self, snapshot: Mapping[str, object]) -> None:
        snapshot_id = snapshot.get("ability_id")
        if snapshot_id != self.ability_id:
            raise ValueError(
                f"Cannot restore {self.ability_id!r} from {snapshot_id!r}."
            )
        self.set_rank(int(snapshot.get("rank", MIN_LUNAR_RANK)))


def create_initial_lunar_states() -> Dict[str, LunarShiftState]:
    """Create fresh Rank I state for every story ability."""

    return {
        ability.ability_id: LunarShiftState(ability.ability_id)
        for ability in LUNAR_SHIFT_ABILITIES
    }


def validate_lunar_shift_definitions() -> Tuple[str, ...]:
    errors = []

    if len(LUNAR_SHIFT_ABILITIES) != 5:
        errors.append(
            f"Expected exactly 5 Lunar Shift abilities; found "
            f"{len(LUNAR_SHIFT_ABILITIES)}."
        )

    ids = [ability.ability_id for ability in LUNAR_SHIFT_ABILITIES]
    if len(set(ids)) != len(ids):
        errors.append("Lunar Shift ability ids are not unique.")

    expected = dict(STORY_UNLOCK_LEVELS)
    actual = {
        ability.ability_id: ability.story_unlock_level
        for ability in LUNAR_SHIFT_ABILITIES
    }
    if actual != expected:
        errors.append(
            "Lunar Shift story unlock levels do not match "
            f"{expected}; got {actual}."
        )

    for ability in LUNAR_SHIFT_ABILITIES:
        if not ability.display_name or not ability.subtitle:
            errors.append(
                f"{ability.ability_id}: missing display name or subtitle."
            )
        if not ability.description:
            errors.append(f"{ability.ability_id}: missing description.")
        if ability.duration <= 0 or ability.cooldown <= 0:
            errors.append(
                f"{ability.ability_id}: duration and cooldown must be positive."
            )

    return tuple(errors)


def assert_lunar_shift_definitions() -> None:
    errors = validate_lunar_shift_definitions()
    if errors:
        raise ValueError(
            "Invalid Lunar Shift definitions: " + "; ".join(errors)
        )
