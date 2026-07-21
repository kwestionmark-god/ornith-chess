"""Tests for chess.ui.config."""
import json
import os
import tempfile
from chess.ui.config import Config, ConfigKey


def test_config_defaults():
    """Config should have default values."""
    config = Config()
    assert config.get_engine_type() == "negamax"
    assert config.get_difficulty() == "medium"
    assert config.get_player_color() == "white"
    assert config.is_sound_enabled() is True
    assert config.get_stockfish_depth() == 15


def test_config_set_get():
    """Config should save and retrieve values."""
    config = Config()
    config.set_engine_type("stockfish")
    assert config.get_engine_type() == "stockfish"

    config.set_difficulty("hard")
    assert config.get_difficulty() == "hard"

    config.set_player_color("black")
    assert config.get_player_color() == "black"


def test_config_save_load():
    """Config should save and load from file."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        config_path = f.name

    try:
        config = Config(config_path=config_path)
        config.set_engine_type("stockfish")
        config.set_stockfish_depth(20)
        config.save()

        # Load from file
        config2 = Config(config_path=config_path)
        assert config2.get_engine_type() == "stockfish"
        assert config2.get_stockfish_depth() == 20
    finally:
        os.unlink(config_path)


def test_config_reset_to_defaults():
    """Config should reset to defaults."""
    config = Config()
    config.set_engine_type("stockfish")
    config.set_stockfish_depth(20)
    config.reset_to_defaults()
    assert config.get_engine_type() == "negamax"
    assert config.get_stockfish_depth() == 15


def test_config_to_dict():
    """Config should convert to dictionary."""
    config = Config()
    d = config.to_dict()
    assert isinstance(d, dict)
    assert ConfigKey.ENGINE_TYPE in d
    assert ConfigKey.DIFFICULTY in d


def test_config_sound_toggle():
    """Config should toggle sound on/off."""
    config = Config()
    assert config.is_sound_enabled() is True
    config.set_sound_enabled(False)
    assert config.is_sound_enabled() is False
    config.set_sound_enabled(True)
    assert config.is_sound_enabled() is True


def test_config_theme():
    """Config should handle theme settings."""
    config = Config()
    assert config.get_theme() == "default"
    config.set_theme("monochrome")
    assert config.get_theme() == "monochrome"


def test_config_missing_file():
    """Config should use defaults if file doesn't exist."""
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
        config_path = f.name
    os.unlink(config_path)  # Delete the file

    config = Config(config_path=config_path)
    assert config.get_engine_type() == "negamax"


def test_config_invalid_file():
    """Config should use defaults if file is invalid JSON."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        f.write("invalid json{{{")
        config_path = f.name

    config = Config(config_path=config_path)
    assert config.get_engine_type() == "negamax"

    os.unlink(config_path)


def test_config_repr():
    """Config should have a readable repr."""
    config = Config()
    r = repr(config)
    assert "Config" in r
