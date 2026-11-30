import pygame

import settings


class HUD:
    TEXT_COLOR = (225, 240, 255)
    MESSAGE_COLOR = (255, 225, 140)
    COMPLETE_COLOR = (255, 235, 150)
    GAME_OVER_COLOR = (255, 110, 110)
    HEALTH_COLOR = (255, 90, 110)
    EMPTY_HEALTH_COLOR = (70, 40, 48)
    HEALTH_OUTLINE_COLOR = (255, 190, 195)
    HEART_SPACING = 30
    HEART_SIZE = 10
    FONT_SIZE = 28
    BIG_FONT_SIZE = 48
    PADDING = 16
    LUNAR_READY_COLOR = (150, 255, 180)
    LUNAR_ACTIVE_COLOR = (255, 225, 140)
    LUNAR_COOLDOWN_COLOR = (175, 185, 200)
    LUNAR_LINE_SPACING = 22
    PROGRESSION_TOP = 126
    XP_BAR_WIDTH = 220
    XP_BAR_HEIGHT = 12
    XP_BAR_COLOR = (120, 220, 180)
    XP_BAR_BACKGROUND = (40, 55, 65)
    XP_BAR_OUTLINE = (180, 220, 230)
    UPGRADE_COLOR = (255, 225, 140)
    ENEMY_CLEAR_COLOR = (150, 255, 180)
    MENU_FONT_SIZE = 24
    MENU_WIDTH = 860
    MENU_HEIGHT = 300
    MENU_PADDING = 20
    MENU_LINE_SPACING = 34
    MENU_BACKGROUND = (18, 22, 30, 235)
    MENU_BORDER_COLOR = (150, 220, 255)
    MENU_TITLE_COLOR = (255, 235, 150)
    MENU_INSTRUCTION_COLOR = (150, 255, 180)
    MENU_MAX_COLOR = (255, 225, 140)
    BOSS_NAME_COLOR = (255, 215, 170)
    BOSS_BAR_COLOR = (220, 80, 90)
    BOSS_BAR_BACKGROUND = (55, 30, 36)
    BOSS_BAR_OUTLINE = (255, 190, 195)
    BOSS_BAR_WIDTH = 420
    BOSS_BAR_HEIGHT = 16
    BOSS_BAR_TOP = 52
    WEAPON_SELECT_BG = (12, 16, 24)
    WEAPON_SELECT_PANEL = (22, 28, 40)
    WEAPON_SELECTED_PANEL = (38, 54, 76)
    WEAPON_SELECT_BORDER = (150, 220, 255)
    WEAPON_SELECT_HIGHLIGHT = (255, 225, 140)
    WEAPON_SELECT_MUTED = (175, 190, 210)
    WEAPON_SELECT_INSTRUCTION = (150, 255, 180)
    WEAPON_SELECT_FONT_SIZE = 24
    WEAPON_SELECT_SMALL_FONT_SIZE = 20

    def __init__(self):
        pygame.font.init()
        self.font = pygame.font.Font(None, self.FONT_SIZE)
        self.big_font = pygame.font.Font(None, self.BIG_FONT_SIZE)
        self.menu_font = pygame.font.Font(None, self.MENU_FONT_SIZE)
        self.weapon_select_font = pygame.font.Font(
            None, self.WEAPON_SELECT_FONT_SIZE
        )
        self.weapon_select_small_font = pygame.font.Font(
            None, self.WEAPON_SELECT_SMALL_FONT_SIZE
        )

    def draw(self, screen, collected, total, message=None,
             level_number=None, level_name=None,
             health=None, max_health=None, required=None,
             player_level=None, xp=None, xp_required=None,
             upgrade_points=None,
             enemies_remaining=None, enemies_total=None):
        shard_total = total if total is not None else required
        label = f"Moon Shards: {collected}/{shard_total}"
        text = self.font.render(label, True, self.TEXT_COLOR)
        screen.blit(text, (self.PADDING, self.PADDING))

        if health is not None:
            slots = max_health if max_health is not None else 3
            filled = max(0, min(health, slots))
            heart_x = self.PADDING + text.get_width() + 20
            heart_y = self.PADDING + self.HEART_SIZE
            for index in range(filled):
                x = heart_x + index * self.HEART_SPACING
                self._draw_heart(screen, x, heart_y, True)

        if level_number is not None:
            level_label = f"Level {level_number} - {level_name}"
            level_text = self.font.render(level_label, True, self.TEXT_COLOR)
            rect = level_text.get_rect(
                topright=(screen.get_width() - self.PADDING, self.PADDING)
            )
            screen.blit(level_text, rect)

        if enemies_remaining is not None:
            self._draw_enemy_progress(
                screen,
                enemies_remaining,
                enemies_total if enemies_total is not None else enemies_remaining,
            )

        if player_level is not None:
            self._draw_progression(
                screen,
                player_level,
                xp,
                xp_required,
                upgrade_points,
            )

        if message:
            notice = self.font.render(message, True, self.MESSAGE_COLOR)
            rect = notice.get_rect(
                center=(screen.get_width() // 2, screen.get_height() - 36)
            )
            screen.blit(notice, rect)

    def draw_lunar_shift(self, screen, selected_phase,
                         active_phase=None, active_remaining=0.0,
                         cooldown_remaining=0.0):
        x = self.PADDING
        y = self.PADDING + self.FONT_SIZE + 8

        selection_color = (
            self.LUNAR_ACTIVE_COLOR
            if active_phase is not None else self.TEXT_COLOR
        )
        self._draw_lunar_text(
            screen,
            f"Lunar Shift: {selected_phase}  [Q: switch | Space: activate]",
            x,
            y,
            selection_color,
        )
        y += self.LUNAR_LINE_SPACING

        if active_phase is not None:
            active_label = f"Active: {active_phase} - {active_remaining:.1f}s"
            active_color = self.LUNAR_ACTIVE_COLOR
        else:
            active_label = "Active: None"
            active_color = self.LUNAR_READY_COLOR
        self._draw_lunar_text(screen, active_label, x, y, active_color)
        y += self.LUNAR_LINE_SPACING

        if cooldown_remaining > 0:
            cooldown_label = f"Cooldown: {cooldown_remaining:.1f}s"
            cooldown_color = self.LUNAR_COOLDOWN_COLOR
        else:
            cooldown_label = "Cooldown: Ready"
            cooldown_color = self.LUNAR_READY_COLOR
        self._draw_lunar_text(screen, cooldown_label, x, y, cooldown_color)

    def draw_boss_bar(self, screen, name, health, max_health):
        center_x = screen.get_width() // 2
        name_text = self.font.render(str(name), True, self.BOSS_NAME_COLOR)
        screen.blit(
            name_text,
            name_text.get_rect(center=(center_x, self.BOSS_BAR_TOP - 18)),
        )

        bar_rect = pygame.Rect(
            center_x - self.BOSS_BAR_WIDTH // 2,
            self.BOSS_BAR_TOP,
            self.BOSS_BAR_WIDTH,
            self.BOSS_BAR_HEIGHT,
        )
        pygame.draw.rect(screen, self.BOSS_BAR_BACKGROUND, bar_rect)

        current = max(0, int(health))
        maximum = max(1, int(max_health))
        fill_width = int(bar_rect.width * min(1.0, current / maximum))
        if fill_width > 0:
            fill_rect = pygame.Rect(
                bar_rect.left,
                bar_rect.top,
                fill_width,
                bar_rect.height,
            )
            pygame.draw.rect(screen, self.BOSS_BAR_COLOR, fill_rect)
        pygame.draw.rect(screen, self.BOSS_BAR_OUTLINE, bar_rect, 2)

    def _draw_enemy_progress(self, screen, remaining, total):
        remaining = max(0, int(remaining))
        total = max(0, int(total))
        label = f"Enemies: {remaining}/{total} remaining"
        color = (
            self.ENEMY_CLEAR_COLOR if remaining == 0 else self.TEXT_COLOR
        )
        text = self.font.render(label, True, color)
        rect = text.get_rect(
            topright=(
                screen.get_width() - self.PADDING,
                self.PADDING + self.FONT_SIZE + 6,
            )
        )
        screen.blit(text, rect)

    def draw_upgrade_menu(self, screen, upgrade_points, upgrade_ranks):
        surface = pygame.Surface(
            (self.MENU_WIDTH, self.MENU_HEIGHT),
            pygame.SRCALPHA,
        )
        surface.fill(self.MENU_BACKGROUND)
        pygame.draw.rect(
            surface,
            self.MENU_BORDER_COLOR,
            pygame.Rect(0, 0, self.MENU_WIDTH, self.MENU_HEIGHT),
            2,
        )

        x = self.MENU_PADDING
        y = self.MENU_PADDING

        title = self.font.render("UPGRADE MENU", True, self.MENU_TITLE_COLOR)
        surface.blit(title, (x, y))
        y += self.FONT_SIZE + 8

        points_text = self.menu_font.render(
            f"Upgrade Points: {upgrade_points}",
            True,
            self.UPGRADE_COLOR,
        )
        surface.blit(points_text, (x, y))
        y += self.MENU_FONT_SIZE + 6

        for index, category in enumerate(settings.UPGRADE_CATEGORIES, start=1):
            rank = int(upgrade_ranks.get(
                category,
                settings.START_UPGRADE_RANK,
            ))
            label = settings.UPGRADE_LABELS[category]
            effect = settings.UPGRADE_EFFECTS[category]
            if rank >= settings.MAX_UPGRADE_RANK:
                status = f"Rank {rank}/{settings.MAX_UPGRADE_RANK} - MAX"
                color = self.MENU_MAX_COLOR
            else:
                status = f"Rank {rank}/{settings.MAX_UPGRADE_RANK}"
                color = self.TEXT_COLOR

            row = (
                f"{index}. {label}: {status}   "
                f"Cost: {settings.UPGRADE_COST}   {effect}"
            )
            row_text = self.menu_font.render(row, True, color)
            surface.blit(row_text, (x, y))
            y += self.MENU_LINE_SPACING

        instruction = self.menu_font.render(
            "Press 1-4 to purchase | Press U to close",
            True,
            self.MENU_INSTRUCTION_COLOR,
        )
        surface.blit(instruction, (x, y + 6))

        rect = surface.get_rect(
            center=(screen.get_width() // 2, screen.get_height() // 2)
        )
        screen.blit(surface, rect)

    def _draw_progression(self, screen, player_level, xp, xp_required,
                          upgrade_points):
        x = self.PADDING
        y = self.PROGRESSION_TOP

        label = f"HERO LV {player_level}"
        label_text = self.font.render(label, True, self.TEXT_COLOR)
        screen.blit(label_text, (x, y))

        y += self.FONT_SIZE + 4
        current_xp = max(0, int(xp if xp is not None else 0))
        required_xp = max(1, int(xp_required if xp_required is not None else 1))
        ratio = min(1.0, current_xp / required_xp)

        bar_rect = pygame.Rect(x, y, self.XP_BAR_WIDTH, self.XP_BAR_HEIGHT)
        pygame.draw.rect(screen, self.XP_BAR_BACKGROUND, bar_rect)
        fill_width = int(bar_rect.width * ratio)
        if fill_width > 0:
            fill_rect = pygame.Rect(x, y, fill_width, self.XP_BAR_HEIGHT)
            pygame.draw.rect(screen, self.XP_BAR_COLOR, fill_rect)
        pygame.draw.rect(screen, self.XP_BAR_OUTLINE, bar_rect, 1)

        detail = (
            f"XP: {current_xp}/{required_xp}   "
            f"Upgrade Points: {max(0, int(upgrade_points or 0))}"
        )
        detail_color = (
            self.UPGRADE_COLOR if upgrade_points else self.TEXT_COLOR
        )
        detail_text = self.font.render(detail, True, detail_color)
        screen.blit(detail_text, (x, y + self.XP_BAR_HEIGHT + 4))

    def _draw_lunar_text(self, screen, text, x, y, color):
        surface = self.font.render(text, True, color)
        screen.blit(surface, (x, y))

    def _draw_heart(self, screen, x, y, filled):
        color = self.HEALTH_COLOR if filled else self.EMPTY_HEALTH_COLOR
        r = self.HEART_SIZE
        points = [
            (x, y + r),
            (x - r, y),
            (x - r // 2, y - r),
            (x, y - r // 2),
            (x + r // 2, y - r),
            (x + r, y),
        ]
        pygame.draw.polygon(screen, color, points)
        pygame.draw.polygon(screen, self.HEALTH_OUTLINE_COLOR, points, 1)

    def draw_level_complete(self, screen, total, next_level_number=None,
                            next_level_name=None):
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))

        center_x = screen.get_width() // 2
        center_y = screen.get_height() // 2

        title = self.big_font.render("LEVEL COMPLETE", True, self.COMPLETE_COLOR)
        screen.blit(title, title.get_rect(center=(center_x, center_y - 55)))

        if total:
            detail_text = f"All {total} enemies defeated. The gate is open!"
        else:
            detail_text = "The area is clear. The gate is open!"
        detail = self.font.render(
            detail_text,
            True,
            self.TEXT_COLOR,
        )
        screen.blit(detail, detail.get_rect(center=(center_x, center_y - 5)))

        if next_level_number is not None and next_level_name is not None:
            next_label = f"Next: Level {next_level_number} - {next_level_name}"
        else:
            next_label = "Press Enter to continue."
        next_text = self.font.render(next_label, True, self.COMPLETE_COLOR)
        screen.blit(next_text, next_text.get_rect(center=(center_x, center_y + 35)))

        instruction = self.font.render(
            "Press Enter to continue.",
            True,
            self.TEXT_COLOR,
        )
        screen.blit(
            instruction,
            instruction.get_rect(center=(center_x, center_y + 70)),
        )

    def draw_game_complete(self, screen):
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        center_x = screen.get_width() // 2
        center_y = screen.get_height() // 2

        title = self.big_font.render("GAME COMPLETE", True, self.COMPLETE_COLOR)
        screen.blit(title, title.get_rect(center=(center_x, center_y - 35)))

        detail = self.font.render(
            "All five levels cleared. The five-level journey is complete!",
            True,
            self.TEXT_COLOR,
        )
        screen.blit(detail, detail.get_rect(center=(center_x, center_y + 20)))

        instruction = self.font.render(
            "Press Enter to begin a new journey.",
            True,
            self.COMPLETE_COLOR,
        )
        screen.blit(
            instruction,
            instruction.get_rect(center=(center_x, center_y + 60)),
        )

    def draw_game_over(self, screen):
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        screen.blit(overlay, (0, 0))

        center_x = screen.get_width() // 2
        center_y = screen.get_height() // 2

        title = self.big_font.render("GAME OVER", True, self.GAME_OVER_COLOR)
        screen.blit(title, title.get_rect(center=(center_x, center_y - 45)))

        detail = self.font.render(
            "You have been defeated. Your light fades in the dark.",
            True,
            self.TEXT_COLOR,
        )
        screen.blit(detail, detail.get_rect(center=(center_x, center_y + 5)))

        instruction = self.font.render(
            "Press R to restart the current level.",
            True,
            self.COMPLETE_COLOR,
        )
        screen.blit(
            instruction,
            instruction.get_rect(center=(center_x, center_y + 55)),
        )

    def draw_weapon_selection(self, screen, weapons, selected_index):
        """Draw the pre-run weapon selection screen."""

        width = screen.get_width()
        height = screen.get_height()
        screen.fill(self.WEAPON_SELECT_BG)

        title = self.big_font.render(
            "Choose Your Weapon", True, self.WEAPON_SELECT_HIGHLIGHT
        )
        screen.blit(title, title.get_rect(center=(width // 2, 48)))

        subtitle = self.weapon_select_font.render(
            "Bakunawa: The Last Moon", True, self.TEXT_COLOR
        )
        screen.blit(subtitle, subtitle.get_rect(center=(width // 2, 98)))

        if not weapons:
            return

        selected_index = max(0, min(selected_index, len(weapons) - 1))
        card_width = 560
        card_height = 150
        left_x = 80
        top_y = 140
        gap_x = 40
        gap_y = 20

        for index, weapon in enumerate(weapons):
            column = index % 2
            row = index // 2
            x = left_x + column * (card_width + gap_x)
            y = top_y + row * (card_height + gap_y)
            is_selected = index == selected_index
            rect = pygame.Rect(x, y, card_width, card_height)

            background = (
                self.WEAPON_SELECTED_PANEL
                if is_selected else self.WEAPON_SELECT_PANEL
            )
            border_color = (
                self.WEAPON_SELECT_HIGHLIGHT
                if is_selected else self.WEAPON_SELECT_BORDER
            )
            border_width = 3 if is_selected else 1
            pygame.draw.rect(screen, background, rect)
            pygame.draw.rect(screen, border_color, rect, border_width)

            marker = "> " if is_selected else "  "
            name_color = (
                self.WEAPON_SELECT_HIGHLIGHT
                if is_selected else self.TEXT_COLOR
            )
            name = self.weapon_select_font.render(
                f"{marker}{weapon.display_name}", True, name_color
            )
            basic = self.weapon_select_small_font.render(
                f"Basic Attack: {weapon.basic_attack_name}",
                True,
                self.TEXT_COLOR,
            )
            attack_type = self.weapon_select_small_font.render(
                f"Type: {weapon.attack_type.title()}",
                True,
                self.WEAPON_SELECT_MUTED,
            )
            description = self.weapon_select_small_font.render(
                weapon.description, True, self.WEAPON_SELECT_MUTED
            )

            screen.blit(name, (x + 18, y + 14))
            screen.blit(basic, (x + 18, y + 52))
            screen.blit(attack_type, (x + 18, y + 80))
            screen.blit(description, (x + 18, y + 108))

        selected = weapons[selected_index]
        details_rect = pygame.Rect(
            left_x, 490, card_width * 2 + gap_x, 140
        )
        pygame.draw.rect(screen, self.WEAPON_SELECT_PANEL, details_rect)
        pygame.draw.rect(
            screen, self.WEAPON_SELECT_HIGHLIGHT, details_rect, 2
        )

        details = [
            f"Selected: {selected.display_name}",
            f"Description: {selected.description}",
            f"Basic Attack: {selected.basic_attack_name}",
            "Press ENTER to confirm and begin Level 1.",
        ]
        for line_index, line in enumerate(details):
            color = (
                self.WEAPON_SELECT_INSTRUCTION
                if line_index == len(details) - 1 else self.TEXT_COLOR
            )
            text = self.weapon_select_font.render(line, True, color)
            screen.blit(text, (left_x + 20, 506 + line_index * 30))

        controls = self.weapon_select_small_font.render(
            "LEFT/RIGHT or A/D: change selection    "
            "ENTER: confirm    ESC: back (unavailable at launch)",
            True,
            self.WEAPON_SELECT_MUTED,
        )
        screen.blit(
            controls,
            controls.get_rect(center=(width // 2, height - 24)),
        )
