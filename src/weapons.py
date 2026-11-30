"""Data-driven weapon and skill definitions for Phase 19.

This module stays data/progression only: ``src.combat`` reads these definitions
to execute basic attacks, while skill effects remain data-only for later
milestones.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Mapping, Optional, Sequence, Tuple


ATTACK_TYPE_MELEE = "melee"
ATTACK_TYPE_RANGED = "ranged"
ATTACK_TYPES = (ATTACK_TYPE_MELEE, ATTACK_TYPE_RANGED)

MAX_WEAPON_MASTERY = 5
BASIC_ATTACK_MASTERY = 1
FIRST_SKILL_MASTERY = 2

# Cumulative Weapon EXP required for each mastery level. These are data-only
# values; enemy/boss reward wiring is deliberately deferred.
WEAPON_EXP_REQUIREMENTS: Mapping[int, int] = {
    1: 0,
    2: 50,
    3: 130,
    4: 240,
    5: 380,
}

WEAPON_ID_MOONBLADE = "moonblade"
WEAPON_ID_CRESCENT_SCYTHE = "crescent_scythe"
WEAPON_ID_LUNAR_BOW = "lunar_bow"
WEAPON_ID_CELESTIAL_AXE = "celestial_axe"

WEAPON_IDS = (
    WEAPON_ID_MOONBLADE,
    WEAPON_ID_CRESCENT_SCYTHE,
    WEAPON_ID_LUNAR_BOW,
    WEAPON_ID_CELESTIAL_AXE,
)

EXPECTED_SKILL_MASTERY = (2, 3, 4, 5)


@dataclass(frozen=True)
class SkillDefinition:
    """Static definition for one weapon skill slot."""

    skill_id: str
    name: str
    description: str
    mastery_required: int
    ultimate: bool = False
    effect_params: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class WeaponDefinition:
    """Static definition for one selectable weapon."""

    weapon_id: str
    display_name: str
    basic_attack_name: str
    attack_type: str
    skills: Tuple[SkillDefinition, ...]
    stats: Mapping[str, object] = field(default_factory=dict)
    description: str = ""

    @property
    def basic_attack_label(self) -> str:
        return self.basic_attack_name

    @property
    def ultimate_skill(self) -> SkillDefinition:
        for skill in self.skills:
            if skill.ultimate:
                return skill
        raise ValueError(f"Weapon {self.weapon_id} has no ultimate skill.")


def _skill(skill_id: str, name: str, description: str, mastery: int,
           ultimate: bool = False, **effect_params: object) -> SkillDefinition:
    return SkillDefinition(
        skill_id=skill_id,
        name=name,
        description=description,
        mastery_required=mastery,
        ultimate=ultimate,
        effect_params=dict(effect_params),
    )


WEAPONS: Tuple[WeaponDefinition, ...] = (
    WeaponDefinition(
        weapon_id=WEAPON_ID_MOONBLADE,
        display_name="Moonblade",
        basic_attack_name="Lunar Slash",
        description="Balanced melee weapon.",
        attack_type=ATTACK_TYPE_MELEE,
        stats={
            "basic_damage": 2,
            "attack_cooldown": 0.30,
            "reach": 72,
            "front_arc_degrees": 120,
        },
        skills=(
            _skill(
                "moonblade_crescent_wave",
                "Crescent Wave",
                "A short forward crescent that sweeps enemies in front.",
                2,
                wave_damage=3,
                reach=90,
            ),
            _skill(
                "moonblade_moonlight_combo",
                "Moonlight Combo",
                "A rapid three-hit melee chain with increasing force.",
                3,
                hit_count=3,
                damage_per_hit=2,
            ),
            _skill(
                "moonblade_lunar_counter",
                "Lunar Counter",
                "Briefly guard, then answer the next incoming hit with a slash.",
                4,
                counter_damage=5,
                guard_window=0.75,
            ),
            _skill(
                "moonblade_eclipse_blade",
                "Eclipse Blade",
                "Ultimate: a wide lunar blade that cleaves through the front arc.",
                5,
                ultimate=True,
                damage=9,
                reach=130,
            ),
        ),
    ),
    WeaponDefinition(
        weapon_id=WEAPON_ID_CRESCENT_SCYTHE,
        display_name="Crescent Scythe",
        basic_attack_name="Reaper Sweep",
        description="Wide melee attacks designed for crowd control.",
        attack_type=ATTACK_TYPE_MELEE,
        stats={
            "basic_damage": 3,
            "attack_cooldown": 0.42,
            "reach": 84,
            "front_arc_degrees": 140,
        },
        skills=(
            _skill(
                "crescent_scythe_crescent_arc",
                "Crescent Arc",
                "A broad scythe arc that catches several nearby enemies.",
                2,
                damage=4,
                reach=96,
            ),
            _skill(
                "crescent_scythe_soul_reaper",
                "Soul Reaper",
                "A heavy reap that grows stronger against wounded enemies.",
                3,
                damage=6,
                wounded_bonus_multiplier=1.5,
            ),
            _skill(
                "crescent_scythe_gravitational_harvest",
                "Gravitational Harvest",
                "Pulls enemies inward before releasing a cutting shockwave.",
                4,
                pull_radius=120,
                damage=5,
            ),
            _skill(
                "crescent_scythe_lunar_requiem",
                "Lunar Requiem",
                "Ultimate: a sweeping requiem that executes weakened foes.",
                5,
                ultimate=True,
                damage=11,
                execute_threshold=0.25,
            ),
        ),
    ),
    WeaponDefinition(
        weapon_id=WEAPON_ID_LUNAR_BOW,
        display_name="Lunar Bow",
        basic_attack_name="Moon Arrow",
        description="Long-range ranged weapon.",
        attack_type=ATTACK_TYPE_RANGED,
        stats={
            "basic_damage": 2,
            "attack_cooldown": 0.34,
            "projectile_speed": 520,
            "range": 520,
            "projectile_radius": 5,
        },
        skills=(
            _skill(
                "lunar_bow_piercing_arrow",
                "Piercing Arrow",
                "A focused arrow that passes through the first two targets.",
                2,
                damage=4,
                pierce_count=2,
            ),
            _skill(
                "lunar_bow_starfall_volley",
                "Starfall Volley",
                "A spread of moonlit arrows raining down on a target area.",
                3,
                arrow_count=5,
                damage_per_arrow=2,
            ),
            _skill(
                "lunar_bow_celestial_mark",
                "Celestial Mark",
                "Marks an enemy so subsequent hits land with extra force.",
                4,
                mark_duration=5.0,
                damage_bonus=3,
            ),
            _skill(
                "lunar_bow_celestial_rain",
                "Celestial Rain",
                "Ultimate: a sustained volley of celestial arrows over a wide area.",
                5,
                ultimate=True,
                arrow_count=12,
                damage_per_arrow=3,
            ),
        ),
    ),
    WeaponDefinition(
        weapon_id=WEAPON_ID_CELESTIAL_AXE,
        display_name="Celestial Axe",
        basic_attack_name="Heavy Cleave",
        description="Heavy melee weapon with powerful attacks.",
        attack_type=ATTACK_TYPE_MELEE,
        stats={
            "basic_damage": 4,
            "attack_cooldown": 0.58,
            "reach": 78,
            "front_arc_degrees": 110,
        },
        skills=(
            _skill(
                "celestial_axe_earthshatter",
                "Earthshatter",
                "A crushing blow that sends a shockwave along the ground.",
                2,
                damage=5,
                shockwave_radius=90,
            ),
            _skill(
                "celestial_axe_charged_execution",
                "Charged Execution",
                "A short wind-up followed by a concentrated finishing strike.",
                3,
                windup=0.6,
                damage=9,
            ),
            _skill(
                "celestial_axe_lunar_breaker",
                "Lunar Breaker",
                "A heavy overhead strike that breaks through guarded targets.",
                4,
                damage=8,
                ignores_guard=True,
            ),
            _skill(
                "celestial_axe_celestial_rupture",
                "Celestial Rupture",
                "Ultimate: a violent rupture that shatters the ground beneath foes.",
                5,
                ultimate=True,
                damage=14,
                rupture_radius=130,
            ),
        ),
    ),
)

WEAPON_BY_ID: Dict[str, WeaponDefinition] = {
    weapon.weapon_id: weapon for weapon in WEAPONS
}


def mastery_for_exp(exp: int) -> int:
    """Return the highest mastery unlocked by a cumulative Weapon EXP value."""

    value = max(0, int(exp))
    unlocked = BASIC_ATTACK_MASTERY
    for mastery, requirement in sorted(WEAPON_EXP_REQUIREMENTS.items()):
        if value >= requirement:
            unlocked = mastery
    return unlocked


class WeaponProgress:
    """Mutable, run-scoped progression for one selected weapon.

    Skill Points are awarded at Masteries 2-5 and immediately consumed by the
    matching fixed-order skill. Available points therefore remain zero by
    design, preventing saved points from bypassing unlock order.
    """

    def __init__(self, weapon_id: str, exp: int = 0,
                 mastery: Optional[int] = None):
        if weapon_id not in WEAPON_BY_ID:
            raise ValueError(f"Unknown weapon id: {weapon_id!r}")

        self.weapon_id = weapon_id
        self.exp = max(0, int(exp))
        target_mastery = (
            mastery_for_exp(self.exp) if mastery is None else int(mastery)
        )
        self._rebuild_from_mastery(target_mastery)

    @property
    def definition(self) -> WeaponDefinition:
        return WEAPON_BY_ID[self.weapon_id]

    @property
    def mastery(self) -> int:
        return self._mastery

    @property
    def basic_attack_unlocked(self) -> bool:
        return self._mastery >= BASIC_ATTACK_MASTERY

    @property
    def skill_points_earned(self) -> int:
        return self._skill_points_earned

    @property
    def skill_points_spent(self) -> int:
        return self._skill_points_spent

    @property
    def available_skill_points(self) -> int:
        return self._skill_points_earned - self._skill_points_spent

    @property
    def unlocked_skill_ids(self) -> Tuple[str, ...]:
        return tuple(self._unlocked_skill_ids)

    def _rebuild_from_mastery(self, mastery: int) -> None:
        if mastery < BASIC_ATTACK_MASTERY or mastery > MAX_WEAPON_MASTERY:
            raise ValueError(
                f"Mastery must be between {BASIC_ATTACK_MASTERY} and "
                f"{MAX_WEAPON_MASTERY}; got {mastery}."
            )

        self._mastery = mastery
        unlocked = [
            skill.skill_id
            for skill in self.definition.skills
            if skill.mastery_required <= mastery
        ]
        self._unlocked_skill_ids = unlocked
        self._skill_points_earned = max(0, mastery - BASIC_ATTACK_MASTERY)
        self._skill_points_spent = len(unlocked)

    def _validate_state_invariants(self) -> None:
        expected_unlocked = [
            skill.skill_id
            for skill in self.definition.skills
            if skill.mastery_required <= self._mastery
        ]
        if self._unlocked_skill_ids != expected_unlocked:
            raise ValueError("Weapon skill unlock state is inconsistent.")
        if self.available_skill_points != 0:
            raise ValueError("Weapon Skill Points must be earned and spent together.")

    def set_mastery(self, mastery: int) -> None:
        """Set mastery directly for data/setup use and auto-unlock skills."""

        self._rebuild_from_mastery(int(mastery))
        self._validate_state_invariants()

    def advance_mastery(self, levels: int = 1) -> int:
        """Advance mastery without connecting to enemy/boss rewards."""

        steps = max(0, int(levels))
        target = min(MAX_WEAPON_MASTERY, self._mastery + steps)
        gained = target - self._mastery
        self._rebuild_from_mastery(target)
        self._validate_state_invariants()
        return gained

    def add_exp(self, amount: int) -> int:
        """Accumulate Weapon EXP and return the number of masteries gained."""

        value = int(amount)
        if value <= 0:
            return 0

        self.exp += value
        target = mastery_for_exp(self.exp)
        gained = max(0, target - self._mastery)
        if gained:
            self._rebuild_from_mastery(target)
        self._validate_state_invariants()
        return gained

    def is_skill_unlocked(self, skill_id: str) -> bool:
        return skill_id in self._unlocked_skill_ids

    def unlocked_skills(self) -> Tuple[SkillDefinition, ...]:
        unlocked = set(self._unlocked_skill_ids)
        return tuple(
            skill for skill in self.definition.skills
            if skill.skill_id in unlocked
        )

    def next_locked_skill(self) -> Optional[SkillDefinition]:
        for skill in self.definition.skills:
            if skill.skill_id not in self._unlocked_skill_ids:
                return skill
        return None

    def snapshot(self) -> Dict[str, object]:
        return {
            "weapon_id": self.weapon_id,
            "exp": self.exp,
            "mastery": self._mastery,
            "skill_points_earned": self._skill_points_earned,
            "skill_points_spent": self._skill_points_spent,
            "unlocked_skill_ids": list(self._unlocked_skill_ids),
        }

    def restore(self, snapshot: Mapping[str, object]) -> None:
        snapshot_weapon = snapshot.get("weapon_id")
        if snapshot_weapon != self.weapon_id:
            raise ValueError(
                f"Cannot restore {self.weapon_id!r} progress from "
                f"{snapshot_weapon!r}."
            )

        self.exp = max(0, int(snapshot.get("exp", 0)))
        mastery = int(snapshot.get("mastery", BASIC_ATTACK_MASTERY))
        self._rebuild_from_mastery(mastery)
        self._validate_state_invariants()


def validate_weapon_definitions() -> Tuple[str, ...]:
    """Return data-integrity errors for the static weapon definitions."""

    errors: List[str] = []

    if len(WEAPONS) != 4:
        errors.append(f"Expected exactly 4 weapons; found {len(WEAPONS)}.")

    weapon_ids = [weapon.weapon_id for weapon in WEAPONS]
    if len(set(weapon_ids)) != len(weapon_ids):
        errors.append("Weapon ids are not unique.")

    if tuple(weapon_ids) != WEAPON_IDS:
        errors.append("WEAPONS order does not match WEAPON_IDS.")

    all_skill_ids: List[str] = []
    for weapon in WEAPONS:
        if weapon.attack_type not in ATTACK_TYPES:
            errors.append(
                f"{weapon.weapon_id}: invalid attack type "
                f"{weapon.attack_type!r}."
            )
        if not weapon.display_name or not weapon.basic_attack_name:
            errors.append(f"{weapon.weapon_id}: missing display name or basic attack.")
        if not weapon.description:
            errors.append(f"{weapon.weapon_id}: missing weapon description.")

        if len(weapon.skills) != 4:
            errors.append(
                f"{weapon.weapon_id}: expected 4 skills; found "
                f"{len(weapon.skills)}."
            )
            continue

        masteries = tuple(skill.mastery_required for skill in weapon.skills)
        if masteries != EXPECTED_SKILL_MASTERY:
            errors.append(
                f"{weapon.weapon_id}: skill mastery requirements must be "
                f"{EXPECTED_SKILL_MASTERY}; got {masteries}."
            )

        ultimate_flags = tuple(skill.ultimate for skill in weapon.skills)
        if ultimate_flags != (False, False, False, True):
            errors.append(
                f"{weapon.weapon_id}: only skill 4 may be the ultimate."
            )

        for skill in weapon.skills:
            all_skill_ids.append(skill.skill_id)
            if not skill.name or not skill.description:
                errors.append(
                    f"{weapon.weapon_id}/{skill.skill_id}: missing name or "
                    "description."
                )

    if len(set(all_skill_ids)) != len(all_skill_ids):
        errors.append("Skill ids are not unique across weapons.")

    return tuple(errors)


def assert_weapon_definitions() -> None:
    errors = validate_weapon_definitions()
    if errors:
        raise ValueError("Invalid weapon definitions: " + "; ".join(errors))
