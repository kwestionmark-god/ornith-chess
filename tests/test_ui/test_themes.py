"""Tests for chess.ui.themes."""
from chess.ui.themes import (
    ThemeManager, DifficultyManager, THEMES, EVALUATION_THEMES,
    DIFFICULTY_DEPTH, DIFFICULTY_SKILL_LEVEL,
)
from chess.ui.start_menu import Difficulty
from chess.ui.board_renderer import BoardTheme
from chess.ui.evaluation_bar import EvaluationBarTheme


def test_themes_exist():
    """Pre-defined themes should exist."""
    assert "default" in THEMES
    assert "monochrome" in THEMES
    assert "high_contrast" in THEMES
    assert "retro" in THEMES


def test_evaluation_themes_exist():
    """Pre-defined evaluation themes should exist."""
    assert "default" in EVALUATION_THEMES
    assert "monochrome" in EVALUATION_THEMES
    assert "high_contrast" in EVALUATION_THEMES


def test_theme_manager_gets_board_theme():
    """ThemeManager should return board themes."""
    manager = ThemeManager()
    theme = manager.get_board_theme("default")
    assert isinstance(theme, BoardTheme)


def test_theme_manager_gets_evaluation_theme():
    """ThemeManager should return evaluation bar themes."""
    manager = ThemeManager()
    theme = manager.get_evaluation_theme("default")
    assert isinstance(theme, EvaluationBarTheme)


def test_theme_manager_lists_themes():
    """ThemeManager should list available themes."""
    manager = ThemeManager()
    themes = manager.list_themes()
    assert "default" in themes
    assert "monochrome" in themes


def test_theme_manager_lists_eval_themes():
    """ThemeManager should list available evaluation themes."""
    manager = ThemeManager()
    themes = manager.list_evaluation_themes()
    assert "default" in themes


def test_difficulty_depth_mapping():
    """Difficulty to depth mapping should be correct."""
    assert DIFFICULTY_DEPTH[Difficulty.EASY] == 3
    assert DIFFICULTY_DEPTH[Difficulty.MEDIUM] == 5
    assert DIFFICULTY_DEPTH[Difficulty.HARD] == 7
    assert DIFFICULTY_DEPTH[Difficulty.EXPERT] == 9


def test_difficulty_skill_level_mapping():
    """Difficulty to skill level mapping should be correct."""
    assert DIFFICULTY_SKILL_LEVEL[Difficulty.EASY] == 5
    assert DIFFICULTY_SKILL_LEVEL[Difficulty.MEDIUM] == 10
    assert DIFFICULTY_SKILL_LEVEL[Difficulty.HARD] == 15
    assert DIFFICULTY_SKILL_LEVEL[Difficulty.EXPERT] == 20


def test_difficulty_manager_get_depth():
    """DifficultyManager should return correct depth."""
    manager = DifficultyManager()
    assert manager.get_depth(Difficulty.EASY) == 3
    assert manager.get_depth(Difficulty.MEDIUM) == 5
    assert manager.get_depth(Difficulty.HARD) == 7
    assert manager.get_depth(Difficulty.EXPERT) == 9


def test_difficulty_manager_get_skill_level():
    """DifficultyManager should return correct skill level."""
    manager = DifficultyManager()
    assert manager.get_skill_level(Difficulty.EASY) == 5
    assert manager.get_skill_level(Difficulty.MEDIUM) == 10
    assert manager.get_skill_level(Difficulty.HARD) == 15
    assert manager.get_skill_level(Difficulty.EXPERT) == 20


def test_difficulty_manager_cycle():
    """DifficultyManager should cycle through difficulties."""
    manager = DifficultyManager()
    initial = manager.get_current_difficulty()
    new = manager.cycle_difficulty()
    assert new != initial


def test_difficulty_manager_set():
    """DifficultyManager should set difficulty."""
    manager = DifficultyManager()
    manager.set_difficulty(Difficulty.HARD)
    assert manager.get_current_difficulty() == Difficulty.HARD


def test_difficulty_manager_label():
    """DifficultyManager should return correct labels."""
    manager = DifficultyManager()
    assert manager.difficulty_label(Difficulty.EASY) == "Easy"
    assert manager.difficulty_label(Difficulty.MEDIUM) == "Medium"
    assert manager.difficulty_label(Difficulty.HARD) == "Hard"
    assert manager.difficulty_label(Difficulty.EXPERT) == "Expert"
