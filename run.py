#!/usr/bin/env python3
"""Ornith Chess — terminal and GUI entry point.

Usage:
    python run.py                  # Start with interactive menu (terminal)
    python run.py --gui            # Start GUI (tkinter)
    python run.py --gui --engine negamax
    python run.py --gui --difficulty easy
    python run.py --gui --color white
    python run.py --engine negamax # Terminal mode with specific engine
    python run.py --engine stockfish
    python run.py --difficulty easy
    python run.py --difficulty medium
    python run.py --difficulty hard
    python run.py --difficulty expert
    python run.py --color white    # Play as white (terminal)
    python run.py --color black    # Play as black (terminal)
    python run.py --theme default  # Board theme (terminal)
    python run.py --theme monochrome
    python run.py --theme high_contrast
    python run.py --theme retro
    python run.py --no-sound       # Disable sound
    python run.py --stockfish-depth 20  # Stockfish search depth
"""
from __future__ import annotations

import argparse
import sys

from chess.ui import (
    ChessGame,
    Difficulty,
    EngineType,
    PlayerColor,
    run_start_menu,
)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Ornith Chess — terminal-based chess engine",
    )
    parser.add_argument(
        "--engine",
        choices=["negamax", "stockfish"],
        default=None,
        help="AI engine to use (default: interactive selection)",
    )
    parser.add_argument(
        "--difficulty",
        choices=["easy", "medium", "hard", "expert"],
        default=None,
        help="AI difficulty level (default: interactive selection)",
    )
    parser.add_argument(
        "--color",
        choices=["white", "black"],
        default=None,
        help="Player color (default: interactive selection)",
    )
    parser.add_argument(
        "--theme",
        choices=["default", "monochrome", "high_contrast", "retro"],
        default=None,
        help="Board theme (default: interactive selection)",
    )
    parser.add_argument(
        "--eval-theme",
        choices=["default", "plain", "dual"],
        default=None,
        help="Evaluation bar theme (default: interactive selection)",
    )
    parser.add_argument(
        "--no-sound",
        action="store_true",
        help="Disable sound effects",
    )
    parser.add_argument(
        "--stockfish-depth",
        type=int,
        default=None,
        help="Stockfish search depth (default: 15)",
    )
    parser.add_argument(
        "--no-menu",
        action="store_true",
        help="Skip the start menu and start a game directly",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch the tkinter GUI instead of the terminal UI",
    )
    return parser.parse_args()


def difficulty_from_str(s: str) -> Difficulty:
    """Convert a difficulty string to a Difficulty enum value."""
    mapping = {
        "easy": Difficulty.EASY,
        "medium": Difficulty.MEDIUM,
        "hard": Difficulty.HARD,
        "expert": Difficulty.EXPERT,
    }
    return mapping[s]


def engine_from_str(s: str) -> EngineType:
    """Convert an engine string to an EngineType enum value."""
    mapping = {
        "negamax": EngineType.NEGAMAX,
        "stockfish": EngineType.STOCKFISH,
    }
    return mapping[s]


def color_from_str(s: str) -> PlayerColor:
    """Convert a color string to a PlayerColor enum value."""
    mapping = {
        "white": PlayerColor.WHITE,
        "black": PlayerColor.BLACK,
    }
    return mapping[s]


def main() -> int:
    """Run the chess game."""
    args = parse_args()

    if args.gui:
        # Launch GUI
        _launch_gui(args)
    elif args.no_menu:
        # Direct game start with CLI options (terminal mode)
        engine_type = engine_from_str(args.engine) if args.engine else EngineType.STOCKFISH
        difficulty = difficulty_from_str(args.difficulty) if args.difficulty else Difficulty.MEDIUM
        player_color = color_from_str(args.color) if args.color else PlayerColor.WHITE
        theme_name = args.theme or "default"
        sound_enabled = not args.no_sound
        stockfish_depth = args.stockfish_depth or 15

        game = ChessGame(
            engine_type=engine_type,
            difficulty=difficulty,
            player_color=player_color,
            theme_name=theme_name,
            sound_enabled=sound_enabled,
            stockfish_depth=stockfish_depth,
        )
        game.play()
    else:
        # Show the interactive start menu (terminal mode)
        game = run_start_menu()
        if game is not None:
            game.play()

    return 0


def _launch_gui(args: argparse.Namespace) -> None:
    """Launch the GUI with optional CLI overrides."""
    from chess.ui.gui import (
        ChessGUI,
        ChessGUIController,
        GameConfig,
        EngineType as GUIEngineType,
        Difficulty as GUIDifficulty,
        PlayerColor as GUIPlayerColor,
    )

    # Map engine type
    if args.engine:
        if args.engine == "stockfish":
            engine_type = GUIEngineType.STOCKFISH
        else:
            engine_type = GUIEngineType.NEGAMAX
    else:
        engine_type = GUIEngineType.NEGAMAX

    # Map difficulty
    if args.difficulty:
        difficulty = GUIDifficulty[args.difficulty.upper()]
    else:
        difficulty = GUIDifficulty.MEDIUM

    # Map player color
    if args.color:
        player_color = GUIPlayerColor[args.color.upper()]
    else:
        player_color = GUIPlayerColor.WHITE

    config = GameConfig(
        engine_type=engine_type,
        difficulty=difficulty,
        player_color=player_color,
    )

    ChessGUI(config).mainloop()


if __name__ == "__main__":
    sys.exit(main())
