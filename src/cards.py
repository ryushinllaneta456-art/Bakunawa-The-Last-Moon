"""Moon Blessing Card definitions and validation for Phase 19.

This module prepares card data only. It does not generate selections, trigger
rewards, or apply effects to gameplay.
"""

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Mapping, Tuple

from src.weapons import (
    WEAPON_BY_ID,
    WEAPON_ID_CELESTIAL_AXE,
    WEAPON_ID_CRESCENT_SCYTHE,
    WEAPON_ID_LUNAR_BOW,
    WEAPON_ID_MOONBLADE,
)


class CardCategory:
    WEAPON = "Weapon Blessing"
    LUNAR = "Lunar Blessing"
    GUARDIAN = "Guardian Blessing"
    HEALING = "Healing Blessing"
    MOVEMENT = "Movement Blessing"
    SPECIAL = "Special Blessing"


CARD_CATEGORIES: Tuple[str, ...] = (
    CardCategory.WEAPON,
    CardCategory.LUNAR,
    CardCategory.GUARDIAN,
    CardCategory.HEALING,
    CardCategory.MOVEMENT,
    CardCategory.SPECIAL,
)


class CardRarity:
    COMMON = "Common"
    RARE = "Rare"
    EPIC = "Epic"


CARD_RARITIES: Tuple[str, ...] = (
    CardRarity.COMMON,
    CardRarity.RARE,
    CardRarity.EPIC,
)

MAX_CARD_CHOICES = 3

# Cards may tune progression speed but must never directly grant a skill,
# skill point, mastery level, or otherwise skip the fixed unlock order.
FORBIDDEN_EFFECT_KEYS = frozenset({
    "unlock_skill",
    "unlock_skills",
    "grant_skill",
    "grant_skill_point",
    "grant_skill_points",
    "set_mastery",
    "increase_mastery",
    "bypass_skill_unlock",
    "skill_unlock",
})


@dataclass(frozen=True)
class CardDefinition:
    """Static definition for one Moon Blessing Card."""

    card_id: str
    display_name: str
    description: str
    category: str
    rarity: str
    effect_params: Mapping[str, object] = field(default_factory=dict)
    weapon_compatibility: Tuple[str, ...] = ()
    max_rank: int = 1

    def allows_weapon(self, weapon_id: str) -> bool:
        return (
            not self.weapon_compatibility
            or weapon_id in self.weapon_compatibility
        )


def _card(card_id: str, display_name: str, description: str, category: str,
          rarity: str, max_rank: int = 1,
          weapon_compatibility: Tuple[str, ...] = (),
          **effect_params: object) -> CardDefinition:
    return CardDefinition(
        card_id=card_id,
        display_name=display_name,
        description=description,
        category=category,
        rarity=rarity,
        effect_params=dict(effect_params),
        weapon_compatibility=weapon_compatibility,
        max_rank=max_rank,
    )


CARD_DEFINITIONS: Tuple[CardDefinition, ...] = (
    _card(
        "weapon_moonblade_focus",
        "Moonblade Focus",
        "Moonblade gains bonus Weapon EXP from cleared enemies.",
        CardCategory.WEAPON,
        CardRarity.COMMON,
        weapon_compatibility=(WEAPON_ID_MOONBLADE,),
        weapon_exp_bonus=2,
    ),
    _card(
        "weapon_scythe_harvest",
        "Scythe Harvest",
        "Crescent Scythe gains bonus Weapon EXP from cleared enemies.",
        CardCategory.WEAPON,
        CardRarity.RARE,
        weapon_compatibility=(WEAPON_ID_CRESCENT_SCYTHE,),
        weapon_exp_bonus=4,
    ),
    _card(
        "weapon_bow_aim",
        "Bow Aim",
        "Lunar Bow gains bonus Weapon EXP from cleared enemies.",
        CardCategory.WEAPON,
        CardRarity.COMMON,
        weapon_compatibility=(WEAPON_ID_LUNAR_BOW,),
        weapon_exp_bonus=2,
    ),
    _card(
        "weapon_axe_fury",
        "Axe Fury",
        "Celestial Axe gains bonus Weapon EXP from cleared enemies.",
        CardCategory.WEAPON,
        CardRarity.EPIC,
        weapon_compatibility=(WEAPON_ID_CELESTIAL_AXE,),
        weapon_exp_bonus=6,
    ),
    _card(
        "lunar_duration",
        "Longer Moon",
        "Lunar Shift effects last longer.",
        CardCategory.LUNAR,
        CardRarity.COMMON,
        max_rank=2,
        lunar_duration_multiplier=1.20,
    ),
    _card(
        "lunar_cooldown",
        "Quick Moon",
        "Lunar Shift cooldown is reduced.",
        CardCategory.LUNAR,
        CardRarity.RARE,
        max_rank=2,
        lunar_cooldown_multiplier=0.85,
    ),
    _card(
        "lunar_rank",
        "Moon Ascendant",
        "Raises the current story Lunar Shift by one rank, up to Rank III.",
        CardCategory.LUNAR,
        CardRarity.EPIC,
        max_rank=2,
        lunar_rank_increase=1,
    ),
    _card(
        "guardian_hardened",
        "Hardened Guardian",
        "Reduces incoming damage for the rest of the run.",
        CardCategory.GUARDIAN,
        CardRarity.COMMON,
        max_rank=3,
        damage_reduction_bonus=0.05,
    ),
    _card(
        "guardian_vigilance",
        "Moonlit Vigilance",
        "Extends invulnerability after taking a hit.",
        CardCategory.GUARDIAN,
        CardRarity.RARE,
        max_rank=2,
        invulnerability_multiplier=1.20,
    ),
    _card(
        "guardian_heart",
        "Guardian Heart",
        "Increases maximum health.",
        CardCategory.GUARDIAN,
        CardRarity.EPIC,
        max_rank=2,
        max_health_bonus=1,
    ),
    _card(
        "healing_moon_heal",
        "Stronger Moon Heal",
        "Moon Heal restores a larger portion of maximum health.",
        CardCategory.HEALING,
        CardRarity.COMMON,
        max_rank=3,
        moon_heal_percent_bonus=0.05,
    ),
    _card(
        "healing_cooldown",
        "Swift Recovery",
        "Moon Heal cooldown is reduced.",
        CardCategory.HEALING,
        CardRarity.RARE,
        max_rank=2,
        moon_heal_cooldown_multiplier=0.85,
    ),
    _card(
        "healing_shards",
        "Restorative Shards",
        "Heart Shards restore additional health when collected.",
        CardCategory.HEALING,
        CardRarity.EPIC,
        max_rank=2,
        heart_shard_heal_bonus=1,
    ),
    _card(
        "movement_stride",
        "Moonlit Stride",
        "Increases movement speed for the rest of the run.",
        CardCategory.MOVEMENT,
        CardRarity.COMMON,
        max_rank=3,
        movement_speed_multiplier=1.08,
    ),
    _card(
        "movement_lunar_haste",
        "Lunar Haste Echo",
        "Lunar Haste grants additional movement speed.",
        CardCategory.MOVEMENT,
        CardRarity.RARE,
        max_rank=2,
        lunar_haste_multiplier_bonus=0.10,
    ),
    _card(
        "movement_edge",
        "Moonstep Edge",
        "Briefly increases speed after defeating an enemy.",
        CardCategory.MOVEMENT,
        CardRarity.EPIC,
        max_rank=2,
        speed_buff_on_kill=1.25,
        speed_buff_duration=2.0,
    ),
    _card(
        "special_weapon_exp",
        "Echoed Battles",
        "All Weapon EXP gains are increased.",
        CardCategory.SPECIAL,
        CardRarity.RARE,
        max_rank=2,
        weapon_exp_multiplier=1.15,
    ),
    _card(
        "special_hero_xp",
        "Hero's Memory",
        "All hero XP gains are increased.",
        CardCategory.SPECIAL,
        CardRarity.COMMON,
        max_rank=2,
        hero_xp_multiplier=1.15,
    ),
)

CARD_BY_ID: Dict[str, CardDefinition] = {
    card.card_id: card for card in CARD_DEFINITIONS
}


def _iter_effect_keys(params: Mapping[str, object]) -> Iterable[str]:
    for key, value in params.items():
        yield key
        if isinstance(value, Mapping):
            yield from _iter_effect_keys(value)


def validate_card_definitions() -> Tuple[str, ...]:
    errors: List[str] = []

    ids = [card.card_id for card in CARD_DEFINITIONS]
    if len(set(ids)) != len(ids):
        errors.append("Card ids are not unique.")

    for card in CARD_DEFINITIONS:
        if not card.display_name or not card.description:
            errors.append(f"{card.card_id}: missing display name or description.")
        if card.category not in CARD_CATEGORIES:
            errors.append(
                f"{card.card_id}: invalid category {card.category!r}."
            )
        if card.rarity not in CARD_RARITIES:
            errors.append(f"{card.card_id}: invalid rarity {card.rarity!r}.")
        if card.max_rank < 1:
            errors.append(f"{card.card_id}: max_rank must be at least 1.")

        for weapon_id in card.weapon_compatibility:
            if weapon_id not in WEAPON_BY_ID:
                errors.append(
                    f"{card.card_id}: unknown weapon compatibility "
                    f"{weapon_id!r}."
                )

        for key in _iter_effect_keys(card.effect_params):
            if key in FORBIDDEN_EFFECT_KEYS:
                errors.append(
                    f"{card.card_id}: forbidden skill-unlock effect key "
                    f"{key!r}."
                )

    categories = {card.category for card in CARD_DEFINITIONS}
    missing_categories = set(CARD_CATEGORIES) - categories
    if missing_categories:
        errors.append(
            "Missing card categories: "
            + ", ".join(sorted(missing_categories))
        )

    rarities = {card.rarity for card in CARD_DEFINITIONS}
    missing_rarities = set(CARD_RARITIES) - rarities
    if missing_rarities:
        errors.append(
            "Missing card rarities: " + ", ".join(sorted(missing_rarities))
        )

    return tuple(errors)


def assert_card_definitions() -> None:
    errors = validate_card_definitions()
    if errors:
        raise ValueError("Invalid card definitions: " + "; ".join(errors))


def compatible_cards_for_weapon(weapon_id: str) -> Tuple[CardDefinition, ...]:
    """Return data-only cards usable with a weapon."""

    return tuple(
        card for card in CARD_DEFINITIONS
        if card.allows_weapon(weapon_id)
    )
