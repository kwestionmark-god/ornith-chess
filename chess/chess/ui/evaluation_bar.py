"""Evaluation bar: vertical text-based display of engine evaluation.

Shows the current evaluation score as a vertical bar (like a thermometer),
with white on top and black on bottom. Useful for displaying Stockfish
engine evaluation during gameplay.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class EvaluationBarTheme:
    """Theme configuration for the evaluation bar."""
    # Bar dimensions
    height: int = 18  # Number of rows in the bar
    width: int = 2    # Number of characters per column

    # Colors (ANSI escape sequences)
    white_active: str = "\x1b[47m"   # White background for white advantage
    black_active: str = "\x1b[40m"   # Black background for black advantage
    neutral: str = "\x1b[47m"        # White background for neutral
    label: str = "\x1b[2m"           # Dimmed labels
    reset: str = "\x1b[0m"           # Reset all formatting

    # Characters
    active_char: str = "  "          # Character for active (advantage) side
    neutral_char: str = "\u2588"     # Block character for neutral
    border_char: str = "\u2502"      # Vertical bar for borders
    label_prefix: str = ""           # Prefix for labels (e.g., "+")

    # Evaluation display
    show_score: bool = True          # Whether to show the numeric score
    score_format: str = "+{:.1f}"    # Format string for positive scores
    score_neg_format: str = "{:.1f}"  # Format string for negative scores


# Default theme with no ANSI codes
PLAIN_EVALUATION_THEME = EvaluationBarTheme(
    white_active="  ",
    black_active="  ",
    neutral="\u2588",
    label="",
    reset="",
    active_char="  ",
    neutral_char="\u2588",
    border_char="|",
    label_prefix="",
)


class EvaluationBar:
    """Renders an evaluation bar showing the current engine score.

    The bar is vertical, with white advantage at the top and black
    advantage at the bottom. The neutral line (evaluation = 0) is in
    the middle.
    """

    def __init__(self, theme: Optional[EvaluationBarTheme] = None) -> None:
        self.theme = theme or EvaluationBarTheme()

    def render(
        self,
        evaluation: float,
        label_white: str = "W",
        label_black: str = "B",
        show_score: bool = True,
    ) -> str:
        """Render the evaluation bar.

        Args:
            evaluation: The current evaluation score in pawns.
                Positive = white advantage, negative = black advantage, 0 = equal.
            label_white: Label for the white side (top).
            label_black: Label for the black side (bottom).
            show_score: Whether to show the numeric score.

        Returns:
            Multi-line string rendering of the evaluation bar.
        """
        lines: list[str] = []
        h = self.theme.height
        half_h = h // 2

        # Clamp evaluation to [-half_h, half_h] range for display
        clamped_eval = max(-half_h, min(half_h, round(evaluation)))

        # Calculate the neutral line position (0-based from top)
        neutral_row = half_h if clamped_eval == 0 else half_h - clamped_eval

        # Build the bar
        for row in range(h):
            # Determine what to show on this row
            if row < neutral_row:
                # Above neutral: white advantage
                content = self.theme.white_active + self.theme.white_active
                side = label_white
            elif row > neutral_row:
                # Below neutral: black advantage
                content = self.theme.black_active + self.theme.black_active
                side = label_black
            else:
                # At neutral: equal
                content = self.theme.neutral + self.theme.neutral
                side = ""

            # Add the border and label
            if row == 0:
                # Top label
                lines.append(
                    f"{self.theme.label}{side}{self.theme.reset} "
                    f"{self.theme.border_char}{content}{self.theme.border_char}"
                )
            elif row == h - 1:
                # Bottom label
                lines.append(
                    f"{self.theme.label}{side}{self.theme.reset} "
                    f"{self.theme.border_char}{content}{self.theme.border_char}"
                )
            else:
                # Middle rows
                lines.append(
                    f"  {self.theme.border_char}{content}{self.theme.border_char}"
                )

        # Add score display at the bottom if requested
        if show_score and self.theme.show_score:
            if evaluation > 0:
                score_str = self.theme.score_format.format(evaluation)
            elif evaluation < 0:
                score_str = self.theme.score_neg_format.format(abs(evaluation))
            else:
                score_str = "0.0"
            lines.append(f"  {self.theme.label}{score_str}{self.theme.reset}")

        return "\n".join(lines)

    def render_compact(
        self,
        evaluation: float,
    ) -> str:
        """Render a compact one-line evaluation display.

        Args:
            evaluation: The current evaluation score.

        Returns:
            Single-line string showing evaluation in a compact format.
        """
        if evaluation > 0:
            return f"{self.theme.white_active}+{abs(evaluation):.1f}{self.theme.reset}"
        elif evaluation < 0:
            return f"{self.theme.black_active}{abs(evaluation):.1f}{self.theme.reset}"
        else:
            return " 0.0 "

    def evaluation_to_visual_row(self, evaluation: float) -> int:
        """Convert an evaluation score to a visual row number.

        Args:
            evaluation: The evaluation score in pawns.

        Returns:
            The row number (0=top, height-1=bottom) where the neutral line
            should be displayed.
        """
        h = self.theme.height
        half_h = h // 2
        clamped_eval = max(-half_h, min(half_h, round(evaluation)))
        row = half_h - clamped_eval
        # Clamp to valid range [0, height-1]
        return max(0, min(h - 1, row))
