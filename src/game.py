import pygame
import settings
from src import visual_effects as fx
from src import attack_visuals
from src.boss import (
    BakunawaBoss,
    BatibatBoss,
    Boss,
    BungisngisBoss,
    MinokawaBoss,
    TikbalangBoss,
)
from src.combat import perform_basic_attack
from src.enemies import Kapre, Tikbalang
from src.enemy_attacks import resolve_attack_hits
from src.items import HeartShard, MoonShard
from src.levels import LEVELS, ExitGate, LevelManager
from src.maze import Maze
from src.player import Player
from src.projectiles import MoonBlast
from src.run_state import RunState
from src.ui import HUD
from src.weapons import WEAPON_BY_ID, WEAPONS


class Game:
    LOCKED_MESSAGE = "Defeat all {required} enemies to unlock the exit."
    UNLOCKED_MESSAGE = "All enemies defeated! The exit is unlocked."
    BOSS_MESSAGE = "{name} awakens!"
    BOSS_DEFEATED_MESSAGE = "{name} is defeated! The exit is unlocked."
    BOSS_LOCKED_MESSAGE = "Defeat the {name} to unlock the exit."
    HEART_SHARD_MESSAGE = "Heart Shard! Maximum health increased."
    LEVEL_UP_MESSAGE = "Level Up! HERO LV {level}"
    UPGRADE_MENU_KEY = pygame.K_u
    UPGRADE_KEYS = {
        pygame.K_1: "combat",
        pygame.K_2: "survival",
        pygame.K_3: "lunar_mastery",
        pygame.K_4: "agility",
    }
    UPGRADE_PURCHASE_MESSAGE = "{name} upgraded to rank {rank}!"
    UPGRADE_MAX_MESSAGE = "{name} is already at maximum rank."
    UPGRADE_NO_POINTS_MESSAGE = "Not enough Upgrade Points."
    UPGRADE_INVALID_MESSAGE = "Invalid upgrade."
    BOSS_TYPES = {
        "tikbalang": TikbalangBoss,
        "bungisngis": BungisngisBoss,
        "batibat": BatibatBoss,
        "minokawa": MinokawaBoss,
        "bakunawa": BakunawaBoss,
    }
    RESTART_KEY = pygame.K_r
    CONTINUE_KEY = pygame.K_RETURN
    ATTACK_KEY = pygame.K_j
    RANGE_TOGGLE_KEY = pygame.K_v
    MOON_BLAST_COOLDOWN = 0.25
    NEXT_PHASE_KEY = pygame.K_q
    LUNAR_SHIFT_KEY = pygame.K_SPACE
    WEAPON_SELECT_LEFT_KEYS = (pygame.K_LEFT, pygame.K_a)
    WEAPON_SELECT_RIGHT_KEYS = (pygame.K_RIGHT, pygame.K_d)
    WEAPON_SELECT_CONFIRM_KEY = pygame.K_RETURN
    WEAPON_SELECT_CANCEL_KEY = pygame.K_ESCAPE
    LUNAR_SHIFT_DURATION = settings.BASE_LUNAR_SHIFT_DURATION
    LUNAR_SHIFT_COOLDOWN = settings.BASE_LUNAR_SHIFT_COOLDOWN
    LUNAR_PHASES = (
        "New Moon",
        "Crescent Moon",
        "Half Moon",
        "Full Moon",
    )
    # Legacy Phase 5 defaults, retained for compatibility. Phase 9 loads
    # encounter data from each LevelConfig instead.
    ENEMY_SPAWNS = [
        (Tikbalang, (4, 6)),
        (Kapre, (27, 13)),
    ]
    KAPRE_PATROL_TILES = [
        (27, 13),
        (24, 13),
        (24, 15),
        (29, 15),
        (29, 13),
    ]
    ALLOWED_ENEMY_STATS = frozenset({
        "radius",
        "speed",
        "health",
        "detection_radius",
        "contact_damage",
        "attack_radius",
        "attack_cooldown",
    })

    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        )
        pygame.display.set_caption("Bakunawa: The Last Moon")

        self.clock = pygame.time.Clock()
        self.upgrade_menu_open = False
        self.player = Player()
        self.hud = HUD()
        self.level_manager = LevelManager(LEVELS)
        self.run_state = RunState()
        self.weapon_selection_active = False
        self.weapon_selection_index = 0
        self.damage_bursts = []
        self.attack_visual = None
        self.range_indicator_visible = False
        self._load_level()

    def _start_tile(self):
        return self.maze.start_tile

    @classmethod
    def _unpack_enemy_spawn(cls, entry):
        if len(entry) == 2:
            enemy_class, spawn = entry
            stats = {}
        elif len(entry) == 3:
            enemy_class, spawn, stats = entry
        else:
            raise ValueError(f"Invalid enemy spawn entry: {entry!r}")

        if stats is None:
            stats = {}
        if not isinstance(stats, dict):
            raise ValueError(f"Invalid enemy stat overrides: {stats!r}")
        unknown = set(stats) - cls.ALLOWED_ENEMY_STATS
        if unknown:
            raise ValueError(
                f"Unsupported enemy stat override(s): {sorted(unknown)}"
            )
        return enemy_class, tuple(spawn), dict(stats)

    def _validate_level_config(self, config):
        start = self.maze.start_tile
        reachable = self.maze.reachable_tiles(start)
        occupied = {}

        def claim(tile, label):
            tile = tuple(tile)
            if not self.maze.is_walkable(*tile):
                raise ValueError(f"{label} tile {tile} is not walkable.")
            if tile not in reachable:
                raise ValueError(
                    f"{label} tile {tile} is unreachable from the start."
                )
            if tile == start:
                raise ValueError(
                    f"{label} cannot overlap the player's start tile."
                )
            if tile in occupied:
                raise ValueError(
                    f"{label} overlaps {occupied[tile]} at {tile}."
                )
            occupied[tile] = label

        for tile in config.shard_tiles:
            claim(tile, "Moon Shard")
        for tile in config.heart_shard_tiles:
            claim(tile, "Heart Shard")
        claim(config.exit_tile, "Exit Gate")
        for entry in config.enemy_spawns:
            enemy_class, spawn, _ = self._unpack_enemy_spawn(entry)
            claim(spawn, enemy_class.__name__)
        if config.boss_spawn is not None:
            claim(config.boss_spawn, config.boss_name or "Boss")

        for tile in config.kapre_patrol_tiles:
            tile = tuple(tile)
            if not self.maze.is_walkable(*tile):
                raise ValueError(f"Patrol tile {tile} is not walkable.")
            if tile not in reachable:
                raise ValueError(
                    f"Patrol tile {tile} is unreachable from the start."
                )

    def _load_level(self, config=None, show_notice=True, health_snapshot=None,
                    progress_snapshot=None):
        self.boss = None
        self.boss_active = False
        self.boss_defeated = False
        if config is None:
            config = self.level_manager.current
        self.current_level = config
        self.damage_bursts = []
        self.attack_visual = None

        self.maze = Maze(
            rows=config.rows,
            wall_color=config.wall_color,
            floor_color=config.floor_color,
        )
        self._validate_level_config(config)

        if health_snapshot is not None:
            max_health = max(1, health_snapshot[1])
            self.player.max_health = max_health
            self.player.health = max(
                0, min(health_snapshot[0], max_health)
            )
        self.player.health = max(
            0, min(self.player.health, self.player.max_health)
        )
        self.player.invulnerable_timer = 0.0
        self.player.reset_damage_accumulation()
        if progress_snapshot is not None:
            self.player.restore_progression(progress_snapshot)
        self.level_start_progress = self.player.progression_snapshot()
        self.level_start_health = self.player.health
        self.level_start_max_health = self.player.max_health

        self.player.position = pygame.Vector2(
            settings.SCREEN_WIDTH / 2,
            settings.SCREEN_HEIGHT / 2,
        )
        self.player.direction = pygame.Vector2(0, 0)
        self.player.last_direction = pygame.Vector2(
            self.player.DEFAULT_FACING
        )

        self.shards = self._create_shards(config)
        self.total_shards = len(self.shards)
        self.required_shards = config.required_shards
        self.heart_shards = self._create_heart_shards(config)
        self.collected_shards = 0
        self.exit_gate = self._create_exit(config)
        self.enemies = self._create_enemies(config)
        self.boss = self._create_boss(config)
        self.boss_active = False
        self.boss_defeated = False
        self.total_enemies = len(self.enemies)
        self._refresh_enemy_counts()
        self._unlock_gate_if_clear(show_message=False)
        self.projectiles = []
        self.attack_cooldown = 0.0
        self.selected_lunar_phase = 0
        self.active_lunar_phase = None
        self.lunar_timer = 0.0
        self.lunar_cooldown = 0.0
        self.upgrade_menu_open = False
        self.player.reset_lunar_shift()
        self.player.clear_sleep()

        self.level_complete = False
        self.game_complete = False
        self.game_over = False
        if show_notice:
            self._show_message(config.notice, 2.5)
        else:
            self.message = None
            self.message_timer = 0.0

    def _create_shards(self, config):
        tile = self.maze.tile_size
        start = self._start_tile()
        shards = []
        seen = set()

        for col, row in config.shard_tiles:
            if not self.maze.is_walkable(col, row):
                raise ValueError(f"Shard tile ({col}, {row}) is not walkable.")
            if (col, row) == start:
                raise ValueError("A shard cannot overlap the player's start tile.")
            if (col, row) == tuple(config.exit_tile):
                raise ValueError("A shard cannot overlap the exit.")
            if (col, row) in seen:
                raise ValueError(f"Duplicate shard tile ({col}, {row}).")
            seen.add((col, row))
            shards.append(MoonShard(col * tile + tile / 2, row * tile + tile / 2))

        return shards

    def _create_heart_shards(self, config):
        tile = self.maze.tile_size
        start = self._start_tile()
        shard_tiles = {tuple(item) for item in config.shard_tiles}
        exit_tile = tuple(config.exit_tile)
        heart_shards = []
        seen = set()

        for col, row in config.heart_shard_tiles:
            position = (col, row)
            if not self.maze.is_walkable(col, row):
                raise ValueError(
                    f"Heart Shard tile {position} is not walkable."
                )
            if position == start:
                raise ValueError(
                    "A Heart Shard cannot overlap the player's start tile."
                )
            if position == exit_tile:
                raise ValueError("A Heart Shard cannot overlap the exit.")
            if position in shard_tiles:
                raise ValueError(
                    f"Heart Shard overlaps a Moon Shard at {position}."
                )
            if position in seen:
                raise ValueError(f"Duplicate Heart Shard tile {position}.")
            seen.add(position)
            heart_shards.append(
                HeartShard(col * tile + tile / 2, row * tile + tile / 2)
            )

        return heart_shards

    def _create_exit(self, config):
        tile = self.maze.tile_size
        col, row = config.exit_tile

        if not self.maze.is_walkable(col, row):
            raise ValueError(f"Exit tile ({col}, {row}) is not walkable.")
        if (col, row) == self._start_tile():
            raise ValueError("The exit cannot overlap the player's start tile.")
        if (col, row) in config.shard_tiles:
            raise ValueError("The exit cannot overlap a Moon Shard.")
        if (col, row) in config.heart_shard_tiles:
            raise ValueError("The exit cannot overlap a Heart Shard.")

        return ExitGate(col * tile + tile / 2, row * tile + tile / 2, tile)

    def _create_enemies(self, config):
        tile = self.maze.tile_size
        start = self._start_tile()
        used = set()
        enemies = []

        for entry in config.enemy_spawns:
            enemy_class, spawn, stats = self._unpack_enemy_spawn(entry)
            col, row = spawn
            if not self.maze.is_walkable(col, row):
                raise ValueError(f"Enemy tile ({col}, {row}) is not walkable.")
            if spawn == start:
                raise ValueError("An enemy cannot overlap the player's start tile.")
            if spawn in config.shard_tiles:
                raise ValueError("An enemy cannot overlap a Moon Shard.")
            if spawn in config.heart_shard_tiles:
                raise ValueError("An enemy cannot overlap a Heart Shard.")
            if spawn == tuple(config.exit_tile):
                raise ValueError("An enemy cannot overlap the exit.")
            if spawn in used:
                raise ValueError(f"Duplicate enemy tile ({col}, {row}).")
            used.add(spawn)
            x = col * tile + tile / 2
            y = row * tile + tile / 2

            options = dict(stats)
            if enemy_class is Kapre:
                patrol_points = []
                for patrol_col, patrol_row in config.kapre_patrol_tiles:
                    if not self.maze.is_walkable(patrol_col, patrol_row):
                        raise ValueError(
                            f"Kapre patrol tile ({patrol_col}, {patrol_row}) "
                            "is not walkable."
                        )
                    patrol_points.append(pygame.Vector2(
                        patrol_col * tile + tile / 2,
                        patrol_row * tile + tile / 2,
                    ))
                options.setdefault("patrol_points", patrol_points)
            enemies.append(enemy_class(x, y, **options))

        return enemies

    def _create_boss(self, config):
        if config.boss_spawn is None:
            return None
        tile = self.maze.tile_size
        col, row = config.boss_spawn
        if not self.maze.is_walkable(col, row):
            raise ValueError(f"Boss tile ({col}, {row}) is not walkable.")
        if config.boss_spawn == self._start_tile():
            raise ValueError("The boss cannot overlap the player's start tile.")
        if config.boss_spawn in config.shard_tiles:
            raise ValueError("The boss cannot overlap a Moon Shard.")
        if config.boss_spawn in config.heart_shard_tiles:
            raise ValueError("The boss cannot overlap a Heart Shard.")
        if config.boss_spawn == tuple(config.exit_tile):
            raise ValueError("The boss cannot overlap the exit.")
        boss_type = getattr(config, "boss_type", "") or "tikbalang"
        boss_class = self.BOSS_TYPES.get(boss_type, TikbalangBoss)
        name = config.boss_name or boss_class.BOSS_NAME
        return boss_class(
            col * tile + tile / 2,
            row * tile + tile / 2,
            name=name,
        )

    def _damage_enemy(self, enemy, amount):
        was_alive = enemy.is_alive
        applied = enemy.take_damage(amount)
        if applied and was_alive and not enemy.is_alive and not enemy.rewarded:
            enemy.rewarded = True
            if enemy is self.boss and not self.boss_defeated:
                self.boss_defeated = True
                self.boss_active = False
            self._unlock_gate_if_clear()
        return applied

    def _remaining_enemy_count(self):
        return sum(1 for enemy in self.enemies if enemy.is_alive)

    def _refresh_enemy_counts(self):
        self.enemies_remaining = self._remaining_enemy_count()
        return self.enemies_remaining

    def _boss_pending(self):
        return (
            self.boss is not None
            and self.boss.is_alive
            and not self.boss_defeated
        )

    def _combatants(self):
        combatants = [enemy for enemy in self.enemies if enemy.is_alive]
        if self.boss is not None and self.boss.is_engaged:
            combatants.append(self.boss)
        return combatants

    def _activate_boss_if_ready(self, show_message=True):
        self._refresh_enemy_counts()
        if (self.boss is None or self.enemies_remaining != 0
                or self.boss_active or self.boss_defeated
                or not self.boss.is_alive):
            return False
        if not self.boss.activate():
            return False
        self.boss_active = True
        if show_message:
            self._show_message(
                self.BOSS_MESSAGE.format(name=self.boss.name),
                2.5,
            )
        return True

    def _unlock_gate_if_clear(self, show_message=True):
        self._refresh_enemy_counts()
        self._activate_boss_if_ready(show_message=show_message)
        if (self.enemies_remaining != 0 or self._boss_pending()
                or self.exit_gate.unlocked):
            return
        self.exit_gate.unlock()
        if show_message:
            if self.boss is not None and self.boss_defeated:
                self._show_message(
                    self.BOSS_DEFEATED_MESSAGE.format(name=self.boss.name),
                    2.5,
                )
            else:
                self._show_message(self.UNLOCKED_MESSAGE, 2.5)

    def _award_xp(self, amount):
        levels_gained = self.player.award_xp(amount)
        if levels_gained > 0:
            self._show_message(
                self.LEVEL_UP_MESSAGE.format(level=self.player.level),
                2.0,
            )
        return levels_gained

    def _toggle_upgrade_menu(self):
        if self.game_over or self.level_complete or self.game_complete:
            return False
        self.upgrade_menu_open = not self.upgrade_menu_open
        return True

    def _purchase_upgrade(self, category):
        name = settings.UPGRADE_LABELS.get(category)
        if name is None:
            self._show_message(self.UPGRADE_INVALID_MESSAGE, 1.5)
            return False
        if self.player.upgrade_points < settings.UPGRADE_COST:
            self._show_message(self.UPGRADE_NO_POINTS_MESSAGE, 1.5)
            return False
        if self.player.upgrade_ranks[category] >= settings.MAX_UPGRADE_RANK:
            self._show_message(
                self.UPGRADE_MAX_MESSAGE.format(name=name),
                1.5,
            )
            return False
        if not self.player.purchase_upgrade(category):
            self._show_message(self.UPGRADE_INVALID_MESSAGE, 1.5)
            return False
        self._show_message(
            self.UPGRADE_PURCHASE_MESSAGE.format(
                name=name,
                rank=self.player.upgrade_ranks[category],
            ),
            1.5,
        )
        return True

    def _show_message(self, text, duration):
        self.message = text
        self.message_timer = duration

    def _locked_message(self):
        if (self.boss is not None and not self.boss_defeated
                and self.enemies_remaining == 0):
            return self.BOSS_LOCKED_MESSAGE.format(name=self.boss.name)
        return self.LOCKED_MESSAGE.format(required=self.total_enemies)

    def _gameplay_blocked(self):
        return (
            self.weapon_selection_active
            or self.game_over
            or self.level_complete
            or self.game_complete
            or self.upgrade_menu_open
        )

    def _restart_level(self):
        self.boss = None
        self.boss_active = False
        self.boss_defeated = False
        self._load_level(
            config=self.level_manager.current,
            show_notice=False,
            health_snapshot=(
                self.level_start_health,
                self.level_start_max_health,
            ),
            progress_snapshot=self.level_start_progress,
        )

    def _advance_level(self):
        if not self.level_complete or self.game_over or self.game_complete:
            return False

        if not self.level_manager.advance():
            self.game_complete = True
            self.level_complete = False
            return False

        self.boss = None
        self.boss_active = False
        self.boss_defeated = False
        self._load_level(self.level_manager.current, show_notice=True)
        return True

    @property
    def selected_weapon_id(self):
        return self.run_state.selected_weapon_id

    @property
    def selected_weapon(self):
        return self.run_state.selected_weapon

    def toggle_range_indicator(self):
        """Toggle the visual-only weapon range overlay."""

        if self.selected_weapon is None:
            return False
        self.range_indicator_visible = not self.range_indicator_visible
        return self.range_indicator_visible

    def set_range_indicator_visible(self, visible):
        """Set range visibility for keyboard or future touchscreen input."""

        self.range_indicator_visible = bool(visible)
        return self.range_indicator_visible

    def show_weapon_selection(self):
        """Open the pre-run weapon selection screen."""

        self.weapon_selection_active = True
        self.weapon_selection_index = 0
        self.upgrade_menu_open = False
        return True

    def _selected_weapon_definition(self):
        if not 0 <= self.weapon_selection_index < len(WEAPONS):
            return None
        return WEAPONS[self.weapon_selection_index]

    def _move_weapon_selection(self, direction):
        if not self.weapon_selection_active:
            return False
        self.weapon_selection_index = (
            self.weapon_selection_index + direction
        ) % len(WEAPONS)
        return True

    def request_weapon_change(self, weapon_id):
        """Select a weapon during selection; refuse changes during a run."""

        if not self.weapon_selection_active:
            return False
        if weapon_id not in WEAPON_BY_ID:
            return False
        for index, weapon in enumerate(WEAPONS):
            if weapon.weapon_id == weapon_id:
                self.weapon_selection_index = index
                return True
        return False

    def _cancel_weapon_selection(self):
        """ESC is a no-op here because there is no safe previous menu."""

        if not self.weapon_selection_active:
            return False
        return False

    def _confirm_weapon_selection(self):
        weapon = self._selected_weapon_definition()
        if not self.weapon_selection_active or weapon is None:
            return False

        self.run_state = RunState()
        if not self.run_state.select_weapon(weapon.weapon_id):
            return False

        self.weapon_selection_active = False
        self._start_new_game()
        return True

    def _handle_weapon_selection_event(self, event):
        if event.type != pygame.KEYDOWN:
            return False
        if event.key in self.WEAPON_SELECT_LEFT_KEYS:
            return self._move_weapon_selection(-1)
        if event.key in self.WEAPON_SELECT_RIGHT_KEYS:
            return self._move_weapon_selection(1)
        if event.key == self.WEAPON_SELECT_CONFIRM_KEY:
            return self._confirm_weapon_selection()
        if event.key == self.WEAPON_SELECT_CANCEL_KEY:
            return self._cancel_weapon_selection()
        return False

    def _start_new_game(self):
        self.level_manager.reset()
        self.player.reset_for_new_game()
        self.boss = None
        self.boss_active = False
        self.boss_defeated = False
        self._load_level(self.level_manager.current, show_notice=True)

    def _cycle_lunar_phase(self):
        self.selected_lunar_phase = (
            self.selected_lunar_phase + 1
        ) % len(self.LUNAR_PHASES)

    def _activate_lunar_shift(self):
        if (self._gameplay_blocked()
                or self.active_lunar_phase is not None
                or self.lunar_cooldown > 0):
            return False

        phase = self.LUNAR_PHASES[self.selected_lunar_phase]
        self.active_lunar_phase = phase
        self.lunar_timer = self.player.lunar_shift_duration
        self.lunar_cooldown = self.player.lunar_shift_cooldown

        if phase == "New Moon":
            self.player.is_lunar_invisible = True
        elif phase == "Crescent Moon":
            self.player.speed_multiplier = self.player.LUNAR_SPEED_MULTIPLIER
        elif phase == "Half Moon":
            self.player.is_shielded = True

        return True

    def _clear_lunar_effects(self):
        self.player.reset_lunar_shift()
        self.active_lunar_phase = None
        self.lunar_timer = 0.0

    def _update_lunar_shift(self, dt):
        if self._gameplay_blocked():
            return

        if self.lunar_cooldown > 0:
            self.lunar_cooldown = max(0.0, self.lunar_cooldown - dt)
            if self.lunar_cooldown < 1e-9:
                self.lunar_cooldown = 0.0

        if self.active_lunar_phase is not None:
            self.lunar_timer = max(0.0, self.lunar_timer - dt)
            if self.lunar_timer < 1e-9:
                self.lunar_timer = 0.0
            if self.lunar_timer == 0.0:
                self._clear_lunar_effects()

    def damage_player(self, amount=1):
        if self._gameplay_blocked():
            return False
        applied = self.player.take_damage(amount)
        if applied:
            self.damage_bursts.append(
                fx.DamageBurst(self.player.position, self.player.radius)
            )
            self._check_game_over()
        return applied

    def _update_damage_bursts(self, dt):
        for burst in self.damage_bursts:
            burst.update(dt)
        self.damage_bursts = [
            burst for burst in self.damage_bursts if burst.active
        ]

    def _check_game_over(self):
        if self.player.health <= 0 and not self.game_over:
            self.game_over = True
            self.message = None
            self.message_timer = 0.0

    def _resolve_enemy_attack_hits(self):
        """Apply damage only from active enemy/boss attack hit areas."""

        if (self._gameplay_blocked()
                or self.active_lunar_phase == "Full Moon"
                or self.player.health <= 0):
            return False

        for enemy in self._combatants():
            hits = enemy.get_attack_hits(self.player, self.maze)
            if not hits:
                continue
            if resolve_attack_hits(
                    hits, self.player, self.maze, self.damage_player):
                return True
        return False

    def _check_enemy_contact(self):
        """Legacy hook retained for compatibility; now active-attacks only."""

        return self._resolve_enemy_attack_hits()

    def _update_attack_visual(self, dt):
        if self.attack_visual is None:
            return
        self.attack_visual.update(dt)
        if not self.attack_visual.active:
            self.attack_visual = None

    def _perform_basic_attack(self):
        """Execute the selected weapon's basic attack for the J key."""

        if self._gameplay_blocked() or self.attack_cooldown > 0:
            return False

        weapon = self.selected_weapon
        if weapon is None:
            return False

        result = perform_basic_attack(
            player=self.player,
            targets=self._combatants(),
            weapon=weapon,
            maze=self.maze,
            damage_resolver=self._damage_enemy,
            rank=self.player.upgrade_ranks.get("combat", 0),
        )
        if result.weapon_id is None:
            return False

        self.projectiles.extend(result.projectiles)
        self.attack_cooldown = max(0.0, float(result.cooldown))
        self.attack_visual = attack_visuals.create_attack_visual(
            result, self.player, weapon
        )
        return True

    def _fire_moon_blast(self):
        """Legacy compatibility helper; J no longer calls this during play."""

        if self._gameplay_blocked() or self.attack_cooldown > 0:
            return False

        direction = self.player.last_direction
        if direction.length_squared() == 0:
            direction = pygame.Vector2(self.player.DEFAULT_FACING)
        else:
            direction = direction.copy()

        spawn_distance = self.player.radius + MoonBlast.RADIUS + 2
        spawn = self.player.position + direction * spawn_distance
        self.projectiles.append(MoonBlast(
            spawn.x,
            spawn.y,
            direction,
            damage=self.player.moon_blast_damage,
        ))
        self.attack_cooldown = self.MOON_BLAST_COOLDOWN
        return True

    def _update_projectiles(self, dt):
        if self._gameplay_blocked():
            return

        self.attack_cooldown = max(0.0, self.attack_cooldown - dt)
        for projectile in self.projectiles:
            projectile.update(dt, self.maze)
            if not projectile.active:
                continue

            for enemy in self._combatants():
                if projectile.hits(enemy):
                    self._damage_enemy(enemy, projectile.damage)
                    projectile.active = False
                    break

        self.projectiles = [
            projectile for projectile in self.projectiles
            if projectile.active
        ]

    def _update_combatants(self, dt, detection_target):
        if self.active_lunar_phase == "Full Moon":
            return
        for enemy in self.enemies:
            if enemy.is_alive:
                enemy.update(dt, self.maze, detection_target)
                enemy.tick_attack_visuals(dt)
        if self.boss is not None:
            self.boss.update(dt, self.maze, detection_target)
            self.boss.tick_attack_visuals(dt)

    def _update_shards(self):
        if (self.game_over or self.level_complete
                or self.game_complete or self.player.health <= 0):
            return

        for shard in self.shards:
            if shard.check_collection(self.player):
                self.collected_shards += 1
                self._award_xp(settings.MOON_SHARD_XP)

    def _update_heart_shards(self):
        if (self.game_over or self.level_complete
                or self.game_complete or self.player.health <= 0):
            return

        for shard in self.heart_shards:
            if shard.check_collection(self.player):
                self.player.increase_max_health(1)
                self._show_message(self.HEART_SHARD_MESSAGE, 2.0)

    def _update_exit(self):
        if (self.game_over or self.level_complete
                or self.game_complete or self.player.health <= 0):
            return
        if not self.exit_gate.unlocked:
            return
        if not self.exit_gate.touches(self.player):
            return

        if self.exit_gate.unlocked:
            if self.level_manager.is_last:
                self.game_complete = True
            else:
                self.level_complete = True
        else:
            self._show_message(self._locked_message(), 2.0)

    def _draw(self):
        if self.weapon_selection_active:
            self.hud.draw_weapon_selection(
                self.screen,
                WEAPONS,
                self.weapon_selection_index,
            )
            pygame.display.flip()
            return

        self.screen.fill((30, 30, 30))
        self.maze.draw(self.screen)
        if self.range_indicator_visible and not self._gameplay_blocked():
            attack_visuals.draw_range_indicator(
                self.screen,
                self.player,
                self.selected_weapon,
                self._combatants(),
                self.maze,
            )
        for shard in self.shards:
            shard.draw(self.screen)
        for shard in self.heart_shards:
            shard.draw(self.screen)
        for enemy in self.enemies:
            if enemy.is_alive:
                enemy.draw(self.screen)
        if self.boss is not None:
            self.boss.draw(self.screen)
        if not self._gameplay_blocked():
            for projectile in self.projectiles:
                projectile.draw(self.screen)
        if self.exit_gate.unlocked:
            self.exit_gate.draw(self.screen)
        if self.selected_weapon is not None:
            attack_visuals.draw_held_weapon(
                self.screen,
                self.player.position,
                self.player.radius,
                self.selected_weapon,
                self.player.last_direction,
            )
        self.player.draw(self.screen)
        if self.attack_visual is not None:
            self.attack_visual.draw(
                self.screen, self.player.position, self.player.radius
            )
        for burst in self.damage_bursts:
            burst.draw(self.screen)

        message = self.message if self.message_timer > 0 else None
        self.hud.draw(
            self.screen,
            self.collected_shards,
            self.total_shards,
            message,
            self.current_level.number,
            self.current_level.name,
            self.player.health,
            self.player.max_health,
            player_level=self.player.level,
            xp=self.player.xp,
            xp_required=self.player.xp_to_next,
            upgrade_points=self.player.upgrade_points,
            enemies_remaining=self.enemies_remaining,
            enemies_total=self.total_enemies,
        )
        self.hud.draw_lunar_shift(
            self.screen,
            self.LUNAR_PHASES[self.selected_lunar_phase],
            self.active_lunar_phase,
            self.lunar_timer,
            self.lunar_cooldown,
        )
        self.hud.draw_range_status(
            self.screen,
            self.range_indicator_visible,
            self.selected_weapon,
        )
        if self.boss is not None and self.boss.is_engaged:
            self.hud.draw_boss_bar(
                self.screen,
                self.boss.name,
                self.boss.health,
                self.boss.max_health,
            )

        if self.upgrade_menu_open:
            self.hud.draw_upgrade_menu(
                self.screen,
                self.player.upgrade_points,
                self.player.upgrade_ranks,
            )

        if self.game_over:
            self.hud.draw_game_over(self.screen)
        elif self.game_complete:
            self.hud.draw_game_complete(self.screen)
        elif self.level_complete:
            next_config = self.level_manager.levels[self.level_manager.index + 1]
            self.hud.draw_level_complete(
                self.screen,
                self.total_enemies,
                next_config.number,
                next_config.name,
            )

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break
                if self.weapon_selection_active:
                    self._handle_weapon_selection_event(event)
                    continue
                if (event.type == pygame.KEYDOWN
                    and event.key == self.UPGRADE_MENU_KEY):
                    self._toggle_upgrade_menu()
                elif (event.type == pygame.KEYDOWN
                      and self.upgrade_menu_open
                      and event.key in self.UPGRADE_KEYS):
                    self._purchase_upgrade(self.UPGRADE_KEYS[event.key])
                elif (event.type == pygame.KEYDOWN
                      and event.key == self.RESTART_KEY
                      and self.game_over
                      and not self.upgrade_menu_open):
                    self._restart_level()
                elif (event.type == pygame.KEYDOWN
                      and event.key == self.CONTINUE_KEY
                      and not self.upgrade_menu_open):
                    if self.level_complete:
                        self._advance_level()
                    elif self.game_complete:
                        self.show_weapon_selection()
                elif (event.type == pygame.KEYDOWN
                      and event.key == self.NEXT_PHASE_KEY
                      and not self._gameplay_blocked()):
                    self._cycle_lunar_phase()
                elif (event.type == pygame.KEYDOWN
                      and event.key == self.LUNAR_SHIFT_KEY
                      and not self._gameplay_blocked()):
                    self._activate_lunar_shift()
                elif (event.type == pygame.KEYDOWN
                      and event.key == self.RANGE_TOGGLE_KEY):
                    self.toggle_range_indicator()
                elif (event.type == pygame.KEYDOWN
                      and event.key == self.ATTACK_KEY
                      and not self._gameplay_blocked()):
                    self._perform_basic_attack()

            dt = self.clock.tick(settings.FPS) / 1000
            self._check_game_over()

            if not self._gameplay_blocked():
                self._update_lunar_shift(dt)
                self.player.update(dt, self.maze)
                detection_target = (
                    None if self.player.is_lunar_invisible else self.player
                )
                self._update_combatants(dt, detection_target)
                self._update_projectiles(dt)
                self._resolve_enemy_attack_hits()
                self._update_damage_bursts(dt)
                self._update_attack_visual(dt)

                if not self._gameplay_blocked():
                    self._update_shards()
                    self._update_heart_shards()
                    self._update_exit()
            else:
                self.player.update_invulnerability(dt)

            if self.message_timer > 0:
                self.message_timer = max(0.0, self.message_timer - dt)

            self._draw()

        pygame.quit()
