"""Tests for chess.engine.types."""
from chess.engine.types import Color, Piece, PieceType, GameState


def test_color_enum():
    assert Color.WHITE != Color.BLACK
    assert Color.WHITE.value != Color.BLACK.value


def test_piece_type_enum():
    types = list(PieceType)
    assert len(types) == 6
    assert PieceType.KING in types
    assert PieceType.PAWN in types


def test_piece_str():
    white_pawn = Piece(PieceType.PAWN, Color.WHITE)
    assert str(white_pawn) == "P"
    black_knight = Piece(PieceType.KNIGHT, Color.BLACK)
    assert str(black_knight) == "n"


def test_piece_frozen():
    p = Piece(PieceType.QUEEN, Color.WHITE)
    try:
        p.piece_type = PieceType.KING
        assert False, "Should not be able to modify frozen dataclass"
    except AttributeError:
        pass


def test_game_state_values():
    states = list(GameState)
    assert len(states) == 5
    assert GameState.IN_PROGRESS in states
    assert GameState.CHECKMATE in states
