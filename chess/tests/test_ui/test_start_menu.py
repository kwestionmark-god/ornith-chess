"""Tests for chess.ui.start_menu."""
from chess.ui.start_menu import (
    StartMenu, MenuState, EngineType, Difficulty, PlayerColor,
)


def test_menu_renders():
    """Start menu should render a non-empty string."""
    menu = StartMenu()
    output = menu.render()
    assert isinstance(output, str)
    assert len(output) > 0
    # Should contain menu header
    assert "CHESS GAME SETUP" in output


def test_menu_default_settings():
    """Start menu should have default settings."""
    menu = StartMenu()
    config = menu.get_config()
    assert config["engine_type"] == EngineType.STOCKFISH
    assert config["difficulty"] == Difficulty.MEDIUM
    assert config["player_color"] == PlayerColor.WHITE
    assert config["theme"] == "default"
    assert config["sound_enabled"] is True


def test_menu_cycle_engine():
    """Menu should cycle through engine types."""
    menu = StartMenu()
    # Stockfish -> Negamax -> Human -> Stockfish
    menu.handle_input("1")
    assert menu.state.engine_type == EngineType.NEGAMAX
    menu.handle_input("1")
    assert menu.state.engine_type == EngineType.HUMAN
    menu.handle_input("1")
    assert menu.state.engine_type == EngineType.STOCKFISH


def test_menu_cycle_difficulty():
    """Menu should cycle through difficulty levels."""
    menu = StartMenu()
    # Medium -> Hard -> Expert -> Easy -> Medium
    menu.handle_input("2")
    assert menu.state.difficulty == Difficulty.HARD
    menu.handle_input("2")
    assert menu.state.difficulty == Difficulty.EXPERT
    menu.handle_input("2")
    assert menu.state.difficulty == Difficulty.EASY
    menu.handle_input("2")
    assert menu.state.difficulty == Difficulty.MEDIUM


def test_menu_cycle_color():
    """Menu should cycle through color options."""
    menu = StartMenu()
    # White -> Black -> Random -> White
    menu.handle_input("3")
    assert menu.state.player_color == PlayerColor.BLACK
    menu.handle_input("3")
    assert menu.state.player_color == PlayerColor.RANDOM
    menu.handle_input("3")
    assert menu.state.player_color == PlayerColor.WHITE


def test_menu_toggle_sound():
    """Menu should toggle sound on/off."""
    menu = StartMenu()
    assert menu.state.sound_enabled is True
    menu.handle_input("5")
    assert menu.state.sound_enabled is False
    menu.handle_input("5")
    assert menu.state.sound_enabled is True


def test_menu_cycle_stockfish_depth():
    """Menu should cycle through Stockfish depth options."""
    menu = StartMenu()
    assert menu.state.stockfish_depth == 15
    menu.handle_input("6")
    assert menu.state.stockfish_depth == 20
    menu.handle_input("6")
    assert menu.state.stockfish_depth == 25
    menu.handle_input("6")
    assert menu.state.stockfish_depth == 5
    menu.handle_input("6")
    assert menu.state.stockfish_depth == 10
    menu.handle_input("6")
    assert menu.state.stockfish_depth == 15


def test_menu_reset():
    """Menu should reset to defaults."""
    menu = StartMenu()
    menu.handle_input("1")  # Change engine
    menu.handle_input("2")  # Change difficulty
    menu.handle_input("R")  # Reset
    config = menu.get_config()
    assert config["engine_type"] == EngineType.STOCKFISH
    assert config["difficulty"] == Difficulty.MEDIUM


def test_menu_quit():
    """Menu should return False on quit."""
    menu = StartMenu()
    result = menu.handle_input("q")
    assert result is False


def test_menu_render_contains_options():
    """Menu render should contain all option labels."""
    menu = StartMenu()
    output = menu.render()
    assert "Engine" in output
    assert "Difficulty" in output
    assert "Color" in output
    assert "Theme" in output
    assert "Sound" in output
    assert "Depth" in output
