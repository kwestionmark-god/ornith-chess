"""Tests for chess.engine.move types."""
from chess.engine.move import (
    CastlingRights, PromotionPiece, CastlingSide, Move
)
from chess.engine.types import Piece, PieceType, Color, Coord


def test_promotion_piece_enum():
    """Promotion piece options."""
    assert PromotionPiece.QUEEN.value != PromotionPiece.ROOK.value
    assert len(list(PromotionPiece)) == 4


def test_castling_side_enum():
    """Castling side options."""
    assert CastlingSide.KING_SIDE != CastlingSide.QUEEN_SIDE


def test_castling_rights_default():
    """Default castling rights should all be False."""
    cr = CastlingRights()
    assert cr.king_side_white is False
    assert cr.queen_side_white is False
    assert cr.king_side_black is False
    assert cr.queen_side_black is False


def test_castling_rights_fields():
    """Castling rights can be set individually."""
    cr = CastlingRights(king_side_white=True, queen_side_black=True)
    assert cr.king_side_white is True
    assert cr.queen_side_black is True
    assert cr.queen_side_white is False
    assert cr.king_side_black is False


def test_move_dataclass():
    """Move dataclass with default values."""
    piece = Piece(PieceType.PAWN, Color.WHITE)
    move = Move(from_sq=(1, 1), to_sq=(1, 3), piece=piece)
    assert move.from_sq == (1, 1)
    assert move.to_sq == (1, 3)
    assert move.captured is None
    assert move.promotion is None
    assert move.is_en_passant is False
    assert move.is_castling is False
