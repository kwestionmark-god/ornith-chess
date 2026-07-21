"""Start menu: interactive text-based menu for game setup.

Provides a menu system for selecting game options such as:
- Player color (White/Black/Random)
- Engine type (Stockfish/Negamax/Human vs Human)
- Difficulty level (Easy/Medium/Hard/Expert)
- Board theme (default/monochrome/custom)
- Sound on/off
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Callable, Optional


class EngineType(Enum):
    """Type of chess engine to use."""
    STOCKFISH = auto()
    NEGAMAX = auto()
    HUMAN = auto()  # Human vs Human


class Difficulty(Enum):
    """Difficulty level for the AI engine."""
    EASY = 1
    MEDIUM = 2
    HARD = 3
    EXPERT = 4


class PlayerColor(Enum):
    """Player color selection."""
    WHITE = auto()
    BLACK = auto()
    RANDOM = auto()


class MenuOption:
    """A single menu option with a label and optional value."""
    def __init__(self, label: str, value=None, action: Optional[Callable] = None) -> None:
        self.label = label
        self.value = value
        self.action = action


@dataclass
class MenuState:
    """Tracks the current state of menu selections."""
    engine_type: EngineType = EngineType.STOCKFISH
    difficulty: Difficulty = Difficulty.MEDIUM
    player_color: PlayerColor = PlayerColor.WHITE
    theme: str = "default"
    sound_enabled: bool = True
    stockfish_depth: int = 15


class StartMenu:
    """Text-based start menu for chess game configuration.

    Allows players to configure:
    - Engine type (Stockfish, Negamax, Human vs Human)
    - Difficulty level
    - Player color
    - Board theme
    - Sound settings
    """

    def __init__(self) -> None:
        self.state = MenuState()
        self._options: list[tuple[str, str]] = []
        self._build_options()

    def _build_options(self) -> None:
        """Build the menu options based on current state."""
        self._options = [
            ("1", f"Engine: {self._engine_label()}"),
            ("2", f"Difficulty: {self.state.difficulty.name}"),
            ("3", f"Your Color: {self._color_label()}"),
            ("4", f"Theme: {self.state.theme}"),
            ("5", f"Sound: {'ON' if self.state.sound_enabled else 'OFF'}"),
            ("6", f"Stockfish Depth: {self.state.stockfish_depth}"),
        ]

    def _engine_label(self) -> str:
        labels = {
            EngineType.STOCKFISH: "Stockfish",
            EngineType.NEGAMAX: "Negamax",
            EngineType.HUMAN: "Human vs Human",
        }
        return labels.get(self.state.engine_type, "Unknown")

    def _color_label(self) -> str:
        labels = {
            PlayerColor.WHITE: "White",
            PlayerColor.BLACK: "Black",
            PlayerColor.RANDOM: "Random",
        }
        return labels.get(self.state.player_color, "Unknown")

    def render(self) -> str:
        """Render the menu as a string.

        Returns:
            Multi-line string showing the menu.
        """
        self._build_options()
        lines: list[str] = []
        lines.append("╔══════════════════════════════════╗")
        lines.append("║       CHESS GAME SETUP           ║")
        lines.append("╠══════════════════════════════════╣")
        for key, label in self._options:
            lines.append(f"║  [{key}] {label:<30} ║")
        lines.append("╠══════════════════════════════════╣")
        lines.append("║  [R] Reset to Defaults            ║")
        lines.append("║  [Q] Quit                         ║")
        lines.append("╚══════════════════════════════════╝")
        return "\n".join(lines)

    def handle_input(self, key: str) -> bool:
        """Handle a key press from the user.

        Args:
            key: The key pressed by the user (e.g., '1', '2', 'R', 'Q').

        Returns:
            True if the game should start, False if the user quit.
        """
        key = key.upper()

        if key == "Q":
            return False
        elif key == "R":
            self._reset()
        elif key == "1":
            self._cycle_engine()
        elif key == "2":
            self._cycle_difficulty()
        elif key == "3":
            self._cycle_color()
        elif key == "4":
            self._cycle_theme()
        elif key == "5":
            self.state.sound_enabled = not self.state.sound_enabled
        elif key == "6":
            self._cycle_stockfish_depth()

        self._build_options()
        return False

    def _cycle_engine(self) -> None:
        """Cycle through engine types."""
        engines = list(EngineType)
        current_idx = engines.index(self.state.engine_type)
        self.state.engine_type = engines[(current_idx + 1) % len(engines)]

    def _cycle_difficulty(self) -> None:
        """Cycle through difficulty levels."""
        difficulties = list(Difficulty)
        current_idx = difficulties.index(self.state.difficulty)
        self.state.difficulty = difficulties[(current_idx + 1) % len(difficulties)]

    def _cycle_color(self) -> None:
        """Cycle through color options."""
        colors = list(PlayerColor)
        current_idx = colors.index(self.state.player_color)
        self.state.player_color = colors[(current_idx + 1) % len(colors)]

    def _cycle_theme(self) -> None:
        """Cycle through themes."""
        themes = ["default", "monochrome", "high_contrast", "retro"]
        if self.state.theme in themes:
            idx = themes.index(self.state.theme)
            self.state.theme = themes[(idx + 1) % len(themes)]
        else:
            self.state.theme = themes[0]

    def _cycle_stockfish_depth(self) -> None:
        """Cycle through Stockfish depth options."""
        depths = [5, 10, 15, 20, 25]
        if self.state.stockfish_depth in depths:
            idx = depths.index(self.state.stockfish_depth)
            self.state.stockfish_depth = depths[(idx + 1) % len(depths)]
        else:
            self.state.stockfish_depth = depths[0]

    def _reset(self) -> None:
        """Reset all settings to defaults."""
        self.state = MenuState()
        self._build_options()

    def get_config(self) -> dict:
        """Get the current configuration as a dictionary.

        Returns:
            Dictionary with all current settings.
        """
        return {
            "engine_type": self.state.engine_type,
            "difficulty": self.state.difficulty,
            "player_color": self.state.player_color,
            "theme": self.state.theme,
            "sound_enabled": self.state.sound_enabled,
            "stockfish_depth": self.state.stockfish_depth,
        }
