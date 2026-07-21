"""Tests for chess.ui.help."""
from chess.ui.help import HelpSystem


def test_help_system_init():
    """HelpSystem should initialize."""
    help_sys = HelpSystem()
    assert help_sys is not None


def test_move_help():
    """HelpSystem should return move help."""
    help_sys = HelpSystem()
    help_text = help_sys.move_help()
    assert isinstance(help_text, str)
    assert "Move Format" in help_text
    assert "e2e4" in help_text


def test_rules_help():
    """HelpSystem should return rules help."""
    help_sys = HelpSystem()
    help_text = help_sys.rules_help()
    assert isinstance(help_text, str)
    assert "Chess Rules" in help_text
    assert "King" in help_text


def test_commands_help():
    """HelpSystem should return commands help."""
    help_sys = HelpSystem()
    help_text = help_sys.commands_help()
    assert isinstance(help_text, str)
    assert "Commands" in help_text
    assert "help" in help_text.lower()


def test_about():
    """HelpSystem should return about info."""
    help_sys = HelpSystem()
    help_text = help_sys.about()
    assert isinstance(help_text, str)
    assert "Ornith Chess" in help_text


def test_show_help_all():
    """HelpSystem should show all help."""
    help_sys = HelpSystem()
    help_text = help_sys.show_help("all")
    assert isinstance(help_text, str)
    assert "Move Format" in help_text
    assert "Chess Rules" in help_text


def test_show_help_move():
    """HelpSystem should show move help."""
    help_sys = HelpSystem()
    help_text = help_sys.show_help("move")
    assert "Move Format" in help_text


def test_show_help_rules():
    """HelpSystem should show rules help."""
    help_sys = HelpSystem()
    help_text = help_sys.show_help("rules")
    assert "Chess Rules" in help_text


def test_show_help_unknown():
    """HelpSystem should show all help for unknown topics."""
    help_sys = HelpSystem()
    help_text = help_sys.show_help("unknown")
    assert "Move Format" in help_text
    assert "Chess Rules" in help_text
