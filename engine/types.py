"""Core data types for the chess engine."""
from __future__ import annotations
from copy import deepcopy
from dataclasses import dataclass
from enum import Enum, auto


class Color(Enum):
    WHITE = auto()
    BLACK = auto()


class PieceType(Enum):
    KING = auto()
    QUEEN = auto()
    ROOK = auto()
    BISHOP = auto()
    KNIGHT = auto()
    PAWN = auto()


class GameState(Enum):
    IN_PROGRESS = auto()
    CHECKMATE = auto()
    STALEMATE = auto()
    DRAW = auto()
    INSUFFICIENT_MATERIAL = auto()


@dataclass(frozen=True, slots=True)
class Piece:
    """An immutable piece on the board."""
    piece_type: PieceType
    color: Color

    def __str__(self) -> str:
        symbols = {
            (PieceType.KING, Color.WHITE): "K",
            (PieceType.QUEEN, Color.WHITE): "Q",
            (PieceType.ROOK, Color.WHITE): "R",
            (PieceType.BISHOP, Color.WHITE): "B",
            (PieceType.KNIGHT, Color.WHITE): "N",
            (PieceType.PAWN, Color.WHITE): "P",
            (PieceType.KING, Color.BLACK): "k",
            (PieceType.QUEEN, Color.BLACK): "q",
            (PieceType.ROOK, Color.BLACK): "r",
            (PieceType.BISHOP, Color.BLACK): "b",
            (PieceType.KNIGHT, Color.BLACK): "n",
            (PieceType.PAWN, Color.BLACK): "p",
        }
        return symbols[(self.piece_type, self.color)]

    def __deepcopy__(self, memo: dict[int, object]) -> Piece:
        return Piece(self.piece_type, self.color)


# Type alias for board coordinates (file 0-7, rank 0-7)
Coord = tuple[int, int]
