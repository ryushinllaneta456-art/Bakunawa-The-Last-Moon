"""Run-scoped progression state for Phase 19.

This state is designed to survive level transitions and current-level restarts
via snapshots. ``Game`` creates it when a weapon is confirmed in M2. It performs
no file I/O.
"""

from typing import Dict, Mapping, Optional, Tuple

from src.cards import CARD_BY_ID, CardDefinition
from src.lunar_shift import (
    LUNAR_SHIFT_BY_ID,
    MIN_LUNAR_RANK,
    LunarShiftState,
    create_initial_lunar_states,
)
from src.weapons import (
    WEAPON_BY_ID,
    WeaponDefinition,
    WeaponProgress,
)


class RunState:
    """Mutable state for one active run of the game."""

    def __init__(self):
        self._selected_weapon_id: Optional[str] = None
        self._weapon_progress: Optional[WeaponProgress] = None
        self._lunar_states: Dict[str, LunarShiftState] = (
            create_initial_lunar_states()
        )
        self._owned_cards: Dict[str, int] = {}

    @classmethod
    def new_run(cls) -> "RunState":
        """Create a clean run-scoped state."""

        return cls()

    @property
    def selected_weapon_id(self) -> Optional[str]:
        return self._selected_weapon_id

    @property
    def selected_weapon(self) -> Optional[WeaponDefinition]:
        if self._selected_weapon_id is None:
            return None
        return WEAPON_BY_ID[self._selected_weapon_id]

    @property
    def weapon_progress(self) -> Optional[WeaponProgress]:
        return self._weapon_progress

    @property
    def weapon_exp(self) -> int:
        return 0 if self._weapon_progress is None else self._weapon_progress.exp

    @property
    def weapon_mastery(self) -> int:
        if self._weapon_progress is None:
            return 0
        return self._weapon_progress.mastery

    @property
    def skill_points_earned(self) -> int:
        if self._weapon_progress is None:
            return 0
        return self._weapon_progress.skill_points_earned

    @property
    def skill_points_spent(self) -> int:
        if self._weapon_progress is None:
            return 0
        return self._weapon_progress.skill_points_spent

    @property
    def available_skill_points(self) -> int:
        return self.skill_points_earned - self.skill_points_spent

    @property
    def unlocked_skill_ids(self) -> Tuple[str, ...]:
        if self._weapon_progress is None:
            return ()
        return self._weapon_progress.unlocked_skill_ids

    @property
    def owned_card_ids(self) -> Tuple[str, ...]:
        return tuple(sorted(self._owned_cards))

    @property
    def lunar_ranks(self) -> Dict[str, int]:
        return {
            ability_id: state.rank
            for ability_id, state in self._lunar_states.items()
        }

    def select_weapon(self, weapon_id: str) -> bool:
        """Select the run weapon once; later different selections are refused."""

        if weapon_id not in WEAPON_BY_ID:
            raise ValueError(f"Unknown weapon id: {weapon_id!r}")

        if self._selected_weapon_id is None:
            self._selected_weapon_id = weapon_id
            self._weapon_progress = WeaponProgress(weapon_id)
            return True

        return self._selected_weapon_id == weapon_id

    def can_select_weapon(self, weapon_id: str) -> bool:
        return (
            weapon_id in WEAPON_BY_ID
            and self._selected_weapon_id in (None, weapon_id)
        )

    def reset(self) -> None:
        self.__init__()

    def grant_weapon_exp(self, amount: int) -> int:
        if self._weapon_progress is None:
            return 0
        return self._weapon_progress.add_exp(amount)

    def set_weapon_mastery(self, mastery: int) -> None:
        if self._weapon_progress is None:
            raise ValueError("No weapon has been selected for this run.")
        self._weapon_progress.set_mastery(mastery)

    def is_skill_unlocked(self, skill_id: str) -> bool:
        if self._weapon_progress is None:
            return False
        return self._weapon_progress.is_skill_unlocked(skill_id)

    def lunar_rank(self, ability_id: str) -> int:
        if ability_id not in self._lunar_states:
            raise ValueError(f"Unknown Lunar Shift ability id: {ability_id!r}")
        return self._lunar_states[ability_id].rank

    def set_lunar_rank(self, ability_id: str, rank: int) -> None:
        if ability_id not in self._lunar_states:
            raise ValueError(f"Unknown Lunar Shift ability id: {ability_id!r}")
        self._lunar_states[ability_id].set_rank(rank)

    def advance_lunar_rank(self, ability_id: str) -> bool:
        if ability_id not in self._lunar_states:
            raise ValueError(f"Unknown Lunar Shift ability id: {ability_id!r}")
        return self._lunar_states[ability_id].advance_rank()

    def unlock_story_rank_for_level(self, level: int) -> None:
        """Ensure eligible story abilities have Rank I for a reached level.

        Ranks II and III come from cards, so this never lowers an already
        upgraded ability back to Rank I.
        """

        for state in self._lunar_states.values():
            if (
                state.is_story_unlocked_for_level(level)
                and state.rank < MIN_LUNAR_RANK
            ):
                state.set_rank(MIN_LUNAR_RANK)

    def card_definition(self, card_id: str) -> CardDefinition:
        if card_id not in CARD_BY_ID:
            raise ValueError(f"Unknown card id: {card_id!r}")
        return CARD_BY_ID[card_id]

    def card_rank(self, card_id: str) -> int:
        self.card_definition(card_id)
        return self._owned_cards.get(card_id, 0)

    def add_card(self, card_id: str, stacks: int = 1) -> bool:
        """Record owned card stacks; effect application is deferred."""

        card = self.card_definition(card_id)
        amount = int(stacks)
        if amount <= 0:
            return False

        current = self._owned_cards.get(card_id, 0)
        if current + amount > card.max_rank:
            return False

        self._owned_cards[card_id] = current + amount
        return True

    def snapshot(self) -> Dict[str, object]:
        return {
            "selected_weapon_id": self._selected_weapon_id,
            "weapon_progress": (
                None if self._weapon_progress is None
                else self._weapon_progress.snapshot()
            ),
            "lunar_ranks": self.lunar_ranks,
            "owned_cards": dict(self._owned_cards),
        }

    def restore(self, snapshot: Mapping[str, object]) -> None:
        self.reset()

        weapon_id = snapshot.get("selected_weapon_id")
        if weapon_id is not None:
            if weapon_id not in WEAPON_BY_ID:
                raise ValueError(f"Unknown weapon id in snapshot: {weapon_id!r}")
            self.select_weapon(weapon_id)

        weapon_snapshot = snapshot.get("weapon_progress")
        if weapon_snapshot is not None:
            if self._weapon_progress is None:
                raise ValueError(
                    "Snapshot has weapon progress but no selected weapon."
                )
            if not isinstance(weapon_snapshot, Mapping):
                raise ValueError("Invalid weapon_progress snapshot.")
            self._weapon_progress.restore(weapon_snapshot)

        lunar_snapshot = snapshot.get("lunar_ranks", {})
        if not isinstance(lunar_snapshot, Mapping):
            raise ValueError("Invalid lunar_ranks snapshot.")
        for ability_id, rank in lunar_snapshot.items():
            if ability_id not in LUNAR_SHIFT_BY_ID:
                raise ValueError(
                    f"Unknown Lunar Shift ability in snapshot: {ability_id!r}"
                )
            self._lunar_states[ability_id].set_rank(int(rank))

        card_snapshot = snapshot.get("owned_cards", {})
        if not isinstance(card_snapshot, Mapping):
            raise ValueError("Invalid owned_cards snapshot.")
        for card_id, stacks in card_snapshot.items():
            card = self.card_definition(card_id)
            value = int(stacks)
            if value < 0 or value > card.max_rank:
                raise ValueError(
                    f"Invalid stack count for card {card_id!r}: {value}."
                )
            if value:
                self._owned_cards[card_id] = value

    def copy(self) -> "RunState":
        restored = RunState()
        restored.restore(self.snapshot())
        return restored
