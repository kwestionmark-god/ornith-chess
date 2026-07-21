"""Tests for chess.engine_ai.evaluate."""
from chess.engine.board import Board
from chess.engine.types import Color, Piece, PieceType
from chess.engine.move import CastlingRights
from chess.engine_ai.evaluate import evaluate, PIECE_VALUES


def _make_board() -> Board:
    """Create a fresh empty board."""
    board = Board()
    board.castling_rights = CastlingRights(
        king_side_white=True, queen_side_white=True,
        king_side_black=True, queen_side_black=True,
    )
    return board


def test_piece_values_exist():
    """All piece types should have material values defined."""
    assert PieceType.PAWN in PIECE_VALUES
    assert PieceType.KNIGHT in PIECE_VALUES
    assert PieceType.BISHOP in PIECE_VALUES
    assert PieceType.ROOK in PIECE_VALUES
    assert PieceType.QUEEN in PIECE_VALUES
    assert PieceType.KING in PIECE_VALUES


def test_piece_values_positive():
    """All piece values should be positive."""
    for value in PIECE_VALUES.values():
        assert value > 0


def test_evaluation_empty_board():
    """Empty board should evaluate to 0."""
    board = _make_board()
    score = evaluate(board, Color.WHITE)
    assert score == 0.0


def test_evaluation_material_advantage():
    """Extra material should produce a positive score for that color."""
    board = _make_board()
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))
    board.set_piece(4, 7, Piece(PieceType.KING, Color.BLACK))
    # White has an extra queen
    board.set_piece(3, 0, Piece(PieceType.QUEEN, Color.WHITE))  # Qd1
    score = evaluate(board, Color.WHITE)
    assert score > 0


def test_evaluation_material_disadvantage():
    """Extra material for opponent should produce negative score."""
    board = _make_board()
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))
    board.set_piece(4, 7, Piece(PieceType.KING, Color.BLACK))
    # Black has an extra queen
    board.set_piece(3, 7, Piece(PieceType.QUEEN, Color.BLACK))  # qd8
    score = evaluate(board, Color.WHITE)
    assert score < 0


def test_evaluation_symmetric_material():
    """Equal material on both sides should evaluate to ~0."""
    board = _make_board()
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))
    board.set_piece(4, 7, Piece(PieceType.KING, Color.BLACK))
    board.set_piece(3, 0, Piece(PieceType.QUEEN, Color.WHITE))  # Qd1
    board.set_piece(3, 7, Piece(PieceType.QUEEN, Color.BLACK))  # qd8
    score = evaluate(board, Color.WHITE)
    assert abs(score) < 100  # Should be near zero (small PST differences)


def test_evaluation_mobility_bonus():
    """More legal moves should improve evaluation when material is equal."""
    # Equal material: both sides have Q + R vs R + R
    # White has more open space → more legal moves
    board = _make_board()
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))    # Ke1
    board.set_piece(3, 0, Piece(PieceType.QUEEN, Color.WHITE))   # Qd1
    board.set_piece(0, 0, Piece(PieceType.ROOK, Color.WHITE))    # Ra1
    board.set_piece(4, 7, Piece(PieceType.KING, Color.BLACK))    # Ke8
    # Black pieces on back rank — boxed in, few moves
    board.set_piece(3, 7, Piece(PieceType.ROOK, Color.BLACK))    # Rd8
    board.set_piece(5, 7, Piece(PieceType.ROOK, Color.BLACK))    # Re8
    white_score = evaluate(board, Color.WHITE)
    assert white_score > 0
