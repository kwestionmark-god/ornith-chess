"""Move representation and special move tracking."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

from .types import Coord, Color, PieceType, Piece


class PromotionPiece(Enum):
    QUEEN = auto()
    ROOK = auto()
    BISHOP = auto()
    KNIGHT = auto()


class CastlingSide(Enum):
    KING_SIDE = auto()    # O-O
    QUEEN_SIDE = auto()  # O-O-O


@dataclass
class Move:
    """Represents a single chess move with optional special move data."""
    from_sq: Coord
    to_sq: Coord
    piece: Piece
    captured: Optional[Piece] = None
    promotion: Optional[PromotionPiece] = None
    castling_side: Optional[CastlingSide] = None
    is_en_passant: bool = False
    is_castling: bool = False

    def to_algebraic(self, board=None) -> str:
        """Convert to algebraic notation string.

        Parameters
        ----------
        board : Board, optional
            Current board state. Needed for disambiguation and
            check/checkmate suffix detection.
        """
        from .notation import move_to_algebraic
        return move_to_algebraic(self, board)


@dataclass
class CastlingRights:
    """Tracks castling availability for both sides."""
    king_side_white: bool = False
    queen_side_white: bool = False
    king_side_black: bool = False
    queen_side_black: bool = False
