SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
PLAYER_RADIUS = 20
PLAYER_SPEED = 200

# Phase 10: player progression
START_PLAYER_LEVEL = 1
START_XP = 0
START_UPGRADE_POINTS = 0
BASE_XP_REQUIREMENT = 100
XP_REQUIREMENT_STEP = 50

# Phase 11: character statistics and upgrades
START_UPGRADE_RANK = 0
MAX_UPGRADE_RANK = 5
UPGRADE_COST = 1
UPGRADE_CATEGORIES = ("combat", "survival", "lunar_mastery", "agility")
UPGRADE_LABELS = {
    "combat": "Combat",
    "survival": "Survival",
    "lunar_mastery": "Lunar Mastery",
    "agility": "Agility",
}
UPGRADE_EFFECTS = {
    "combat": "+1 damage / rank",
    "survival": "5% damage reduction / rank",
    "lunar_mastery": "+5% Lunar duration / rank",
    "agility": "+5% movement speed / rank",
}
BASE_MOON_BLAST_DAMAGE = 1
COMBAT_DAMAGE_PER_RANK = 1
SURVIVAL_DAMAGE_REDUCTION_PER_RANK = 0.05
BASE_LUNAR_SHIFT_DURATION = 5.0
LUNAR_DURATION_BONUS_PER_RANK = 0.05
BASE_LUNAR_SHIFT_COOLDOWN = 15.0
AGILITY_SPEED_BONUS_PER_RANK = 0.05

# Phase 12: Moon Shard experience and enemy-clear gate
MOON_SHARD_XP = 25