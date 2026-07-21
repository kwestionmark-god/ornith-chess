"""Board renderer: renders the chess board in the terminal.

Uses Unicode chess symbols for pieces, with theme support for square colors
and optional highlights (last move, selected piece, check, legal moves).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from chess.engine.board import Board
from chess.engine.types import Color, PieceType


# Unicode chess piece symbols
_PIECE_SYMBOLS: dict[tuple[PieceType, Color], str] = {
    (PieceType.KING, Color.WHITE): "\u2654",  # ♔
    (PieceType.QUEEN, Color.WHITE): "\u2655",  # ♕
    (PieceType.ROOK, Color.WHITE): "\u2656",  # ♖
    (PieceType.BISHOP, Color.WHITE): "\u2657",  # ♗
    (PieceType.KNIGHT, Color.WHITE): "\u2658",  # ♘
    (PieceType.PAWN, Color.WHITE): "\u2659",  # ♙
    (PieceType.KING, Color.BLACK): "\u265A",  # ♚
    (PieceType.QUEEN, Color.BLACK): "\u265B",  # ♛
    (PieceType.ROOK, Color.BLACK): "\u265C",  # ♜
    (PieceType.BISHOP, Color.BLACK): "\u265D",  # ♝
    (PieceType.KNIGHT, Color.BLACK): "\u265E",  # ♞
    (PieceType.PAWN, Color.BLACK): "\u265F",  # ♟
}


@dataclass
class BoardTheme:
    """Color theme for the board renderer.

    Colors are ANSI escape sequences or plain strings.
    For terminals without ANSI support, plain strings work fine.
    """
    light_square: str = "  "         # Light square background
    dark_square: str = "\u2588\u2588"  # Dark square (full block)
    border: str = "+"                # Border character
    highlight_last_move: str = "\x1b[44m"  # Blue background highlight
    highlight_selected: str = "\x1b[43m"   # Yellow background highlight
    highlight_check: str = "\x1b[41m"      # Red background highlight
    highlight_legal: str = "\x1b[103m"     # Light yellow for legal move dots
    reset: str = "\x1b[0m"               # Reset all formatting
    file_label: str = "\x1b[2m"          # Dimmed file labels
    rank_label: str = "\x1b[2m"          # Dimmed rank labels
    reset_label: str = "\x1b[0m"
    checkmate_overlay: str = "\x1b[91m\x1b[1m"  # Bold red
    reset_overlay: str = "\x1b[0m"


# Theme with no ANSI colors (plain text)
PLAIN_THEME = BoardTheme(
    light_square="  ",
    dark_square="▓▓",
    highlight_last_move="",
    highlight_selected="",
    highlight_check="",
    highlight_legal="",
    reset="",
    file_label="",
    rank_label="",
    reset_label="",
    checkmate_overlay="",
    reset_overlay="",
)


@dataclass
class _Highlight:
    """Tracks square highlights for the board."""
    selected: Optional[tuple[int, int]] = None
    last_move_from: Optional[tuple[int, int]] = None
    last_move_to: Optional[tuple[int, int]] = None
    in_check: Optional[tuple[int, int]] = None
    legal_moves: set[tuple[int, int]] = field(default_factory=set)


class BoardRenderer:
    """Renders the chess board as a text string for terminal display."""

    def __init__(self, theme: Optional[BoardTheme] = None) -> None:
        self.theme = theme or BoardTheme()
        self._highlights = _Highlight()
        self._flipped = False  # Whether to display board with black on top

    def flip_board(self, flipped: bool) -> None:
        """Flip the board orientation (black on top)."""
        self._flipped = flipped

    def set_highlights(self, highlights: _Highlight) -> None:
        """Set the current highlights."""
        self._highlights = highlights

    def clear_highlights(self) -> None:
        """Clear all highlights."""
        self._highlights = _Highlight()

    def render(self, board: Board, game_over: bool = False,
               game_result: str = "") -> str:
        """Render the board as a multi-line string.

        Args:
            board: The current board state.
            game_over: Whether the game has ended.
            game_result: Description of the game result (e.g., "Checkmate").

        Returns:
            Multi-line string rendering of the board.
        """
        lines: list[str] = []

        # Top/Bottom border: one border char per square, with 3-char separators
        b = self.theme.border
        square_border = b + b * 3  # e.g., "+---"
        lines.append("  " + square_border * 8)

        # Board rows (rank 8 to rank 1, or flipped)
        rank_order = range(7, -1, -1) if not self._flipped else range(8)

        for rank in rank_order:
            row = ""
            for file in range(8):
                f, r = file, rank
                piece = board.get_piece(f, r)

                # Determine square appearance
                is_dark = (f + r) % 2 == 1
                base = self.theme.dark_square if is_dark else self.theme.light_square

                # Apply highlights and get piece symbol
                base, piece_str = self._apply_highlights(
                    f, r, piece, is_dark, base
                )

                if piece is not None:
                    # If on a highlighted square, render highlight + piece together
                    # Otherwise, render piece with reset
                    orig_base = self.theme.dark_square if is_dark else self.theme.light_square
                    if base != orig_base:
                        row += base + piece_str
                    else:
                        row += self.theme.reset + piece_str
                elif piece_str:
                    # Legal move indicator dot on empty square
                    row += base + piece_str
                else:
                    row += base

            lines.append(f" {rank + 1}|{row}")

        # Bottom border
        lines.append("  " + b + (b * 3 + b) * 8)

        # File labels
        file_labels = "    " + " ".join("abcdefgh"[f] for f in range(8))
        lines.append(f"  {self.theme.file_label}{file_labels}{self.theme.reset_label}")

        # Game over overlay
        if game_over and game_result:
            lines.append("")
            lines.append(
                f"  {self.theme.checkmate_overlay}"
                f"Game Over: {game_result}"
                f"{self.theme.reset_overlay}"
            )

        return "\n".join(lines)

    def _apply_highlights(
        self,
        file: int,
        rank: int,
        piece,
        is_dark: bool,
        base: str,
    ) -> tuple[str, str]:
        """Apply highlights and return (base, piece_string_or_empty).

        Returns:
            Tuple of (background_for_square, string_to_render).
            If a piece is present, the second element is the piece symbol.
        """
        h = self._highlights

        # Determine piece symbol if a piece is present
        piece_str = ""
        if piece is not None:
            piece_str = _PIECE_SYMBOLS.get(
                (piece.piece_type, piece.color), "?"
            )

        # Check highlight (takes priority)
        if h.in_check and (file, rank) == h.in_check:
            return self.theme.highlight_check, piece_str

        # Selected square
        if h.selected and (file, rank) == h.selected:
            return self.theme.highlight_selected, piece_str

        # Last move highlight
        if h.last_move_from and (file, rank) == h.last_move_from:
            return self.theme.highlight_last_move, piece_str
        if h.last_move_to and (file, rank) == h.last_move_to:
            return self.theme.highlight_last_move, piece_str

        # Legal move dot on empty square
        if (file, rank) in h.legal_moves and piece is None:
            return self.theme.highlight_legal, " \u25cf "

        return base, piece_str

    def render_board_only(self, board: Board) -> str:
        """Render just the board grid without labels (for embedding)."""
        lines: list[str] = []
        rank_order = range(7, -1, -1) if not self._flipped else range(8)

        for rank in rank_order:
            row = ""
            for file in range(8):
                f, r = file, rank
                piece = board.get_piece(f, r)
                is_dark = (f + r) % 2 == 1
                base = self.theme.dark_square if is_dark else self.theme.light_square
                base, piece_str = self._apply_highlights(f, r, piece, is_dark, base)

                if piece is not None:
                    row += f"{self.theme.reset}{piece_str}"
                else:
                    row += base
            lines.append(row)

        return "\n".join(lines)
