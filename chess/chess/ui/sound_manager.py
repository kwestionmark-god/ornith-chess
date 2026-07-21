"""Sound manager: plays sound effects for chess events.

Uses terminal bell character and/or external commands for sound effects.
"""
from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional


class SoundEvent(Enum):
    """Events that trigger sound effects."""
    MOVE = auto()
    CAPTURE = auto()
    CHECK = auto()
    CHECKMATE = auto()
    STALEMATE = auto()
    CASTLING = auto()
    PROMOTION = auto()


@dataclass
class SoundConfig:
    """Configuration for sound effects."""
    enabled: bool = True
    volume: int = 50  # 0-100
    use_terminal_bell: bool = True
    move_sound: str = ""
    capture_sound: str = ""
    check_sound: str = ""
    checkmate_sound: str = ""


class SoundManager:
    """Manages sound effects for chess events.

    Supports terminal bell character and optional external sound commands.
    """

    # Bell character for terminal
    BELL = "\x07"

    # Default sound event mappings
    _DEFAULT_EVENTS: dict[SoundEvent, str] = {
        SoundEvent.MOVE: "bell",
        SoundEvent.CAPTURE: "bell",
        SoundEvent.CHECK: "bell",
        SoundEvent.CHECKMATE: "bell",
        SoundEvent.STALEMATE: "bell",
        SoundEvent.CASTLING: "bell",
        SoundEvent.PROMOTION: "bell",
    }

    def __init__(self, config: Optional[SoundConfig] = None) -> None:
        self.config = config or SoundConfig()
        self._sound_map: dict[SoundEvent, str] = dict(self._DEFAULT_EVENTS)

    def play(self, event: SoundEvent) -> None:
        """Play sound for the given event.

        Args:
            event: The game event to play sound for.
        """
        if not self.config.enabled:
            return

        sound_type = self._sound_map.get(event, "bell")

        if sound_type == "bell" and self.config.use_terminal_bell:
            self._play_bell()
        elif sound_type == "custom" and self.config.move_sound:
            self._play_custom(self.config.move_sound)

    def _play_bell(self) -> None:
        """Play terminal bell sound."""
        if self.config.use_terminal_bell:
            # Write bell character to stderr to avoid interfering with stdout
            try:
                os.write(2, self.BELL.encode())
            except (OSError, IOError):
                pass

    def _play_custom(self, command: str) -> None:
        """Play a custom sound command."""
        try:
            subprocess.run(
                command.split(),
                capture_output=True,
                timeout=1.0,
            )
        except (subprocess.SubprocessError, FileNotFoundError, ValueError):
            pass

    def set_sound(self, event: SoundEvent, sound_type: str, command: str = "") -> None:
        """Configure sound for a specific event.

        Args:
            event: The game event.
            sound_type: Either 'bell' or 'custom'.
            command: Command to run for custom sounds.
        """
        self._sound_map[event] = sound_type
        if sound_type == "custom" and command:
            if event == SoundEvent.MOVE:
                self.config.move_sound = command
            elif event == SoundEvent.CAPTURE:
                self.config.capture_sound = command
            elif event == SoundEvent.CHECK:
                self.config.check_sound = command
            elif event == SoundEvent.CHECKMATE:
                self.config.checkmate_sound = command

    def enable(self) -> None:
        """Enable all sounds."""
        self.config.enabled = True

    def disable(self) -> None:
        """Disable all sounds."""
        self.config.enabled = False
