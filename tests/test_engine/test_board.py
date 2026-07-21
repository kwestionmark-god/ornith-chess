"""Tests for chess.engine.board."""
import pytest
from chess.engine.board import Board
from chess.engine.types import Piece, PieceType, Color
from chess.engine.move import PromotionPiece


def test_empty_board():
    board = Board()
    assert board.get_piece(0, 0) is None
    assert board.get_piece(7, 7) is None


def test_initial_position():
    """White pieces at ranks 0-1, Black pieces at ranks 6-7."""
    grid = Board.get_initial_position()
    # White rook at a1 (0, 0)
    assert grid[0][0] == Piece(PieceType.ROOK, Color.WHITE)
    # White pawn at a2 (0, 1)
    assert grid[0][1] == Piece(PieceType.PAWN, Color.WHITE)
    # White queen at d1 (3, 0)
    assert grid[3][0] == Piece(PieceType.QUEEN, Color.WHITE)
    # Black rook at a8 (0, 7)
    assert grid[0][7] == Piece(PieceType.ROOK, Color.BLACK)
    # Black pawn at a7 (0, 6)
    assert grid[0][6] == Piece(PieceType.PAWN, Color.BLACK)
    # Empty e5
    assert grid[4][4] is None


def test_copy():
    grid = Board.get_initial_position()
    board = Board(grid)
    board_copy = board.copy()
    board.set_piece(0, 0, None)
    assert board.get_piece(0, 0) is None
    assert board_copy.get_piece(0, 0) is not None


def test_get_piece_valid():
    grid = Board.get_initial_position()
    board = Board(grid)
    piece = board.get_piece(0, 0)
    assert piece is not None
    assert piece.piece_type == PieceType.ROOK
    assert piece.color == Color.WHITE


def test_get_piece_invalid():
    board = Board()
    assert board.get_piece(8, 0) is None
    assert board.get_piece(-1, 0) is None


def test_set_piece():
    board = Board()
    piece = Piece(PieceType.PAWN, Color.WHITE)
    board.set_piece(4, 4, piece)
    assert board.get_piece(4, 4) == piece


def test_set_piece_invalid():
    board = Board()
    piece = Piece(PieceType.PAWN, Color.WHITE)
    with pytest.raises(ValueError):
        board.set_piece(10, 10, piece)


def test_get_all_pieces():
    grid = Board.get_initial_position()
    board = Board(grid)
    white_pieces = board.get_all_pieces(Color.WHITE)
    assert len(white_pieces) == 16
    # White pawns at rank 1
    for f in range(8):
        assert (f, 1) in white_pieces


def test_find_king():
    grid = Board.get_initial_position()
    board = Board(grid)
    white_king = board.find_king(Color.WHITE)
    assert white_king == (4, 0)  # e1
    black_king = board.find_king(Color.BLACK)
    assert black_king == (4, 7)  # e8


def test_is_valid_coord():
    assert Board.is_valid_coord(0, 0) is True
    assert Board.is_valid_coord(7, 7) is True
    assert Board.is_valid_coord(8, 0) is False
    assert Board.is_valid_coord(-1, 0) is False


def test_str():
    grid = Board.get_initial_position()
    board = Board(grid)
    text = str(board)
    # First line should be rank 8 (black back rank)
    assert text.startswith("8 ")
    # Last line should be file labels
    assert "abcdefgh" in text


# --- Special move tests ---


def test_castling_rights_initial():
    """Starting position should have all castling rights after init."""
    board = Board(Board.get_initial_position())
    board.update_castling_rights()
    assert board.castling_rights.king_side_white is True
    assert board.castling_rights.queen_side_white is True
    assert board.castling_rights.king_side_black is True
    assert board.castling_rights.queen_side_black is True


def test_castling_rights_lost_when_rook_captured():
    """If a rook is captured, that side loses castling."""
    board = Board(Board.get_initial_position())
    board.castling_rights.king_side_white = True
    board.set_piece(7, 0, None)  # White h1 rook captured
    board.update_castling_rights()
    assert board.castling_rights.king_side_white is False


def test_castling_rights_lost_when_king_moved():
    """If king is not at starting square, castling rights are lost."""
    board = Board(Board.get_initial_position())
    board.set_piece(4, 0, None)  # Remove king from e1
    board.set_piece(5, 0, Piece(PieceType.KING, Color.WHITE))  # Put at f1
    board.update_castling_rights()
    assert board.castling_rights.king_side_white is False
    assert board.castling_rights.queen_side_white is False


def test_en_passant_target_set_clear():
    """En passant target can be set and cleared."""
    board = Board()
    assert board.get_en_passant_target() is None
    board.set_en_passant_target((3, 5))
    assert board.get_en_passant_target() == (3, 5)
    board.set_en_passant_target(None)
    assert board.get_en_passant_target() is None


def test_move_normal():
    """Normal pawn push via move()."""
    board = Board(Board.get_initial_position())
    result = board.move((4, 1), (4, 2))
    assert result is True
    assert board.get_piece(4, 2) == Piece(PieceType.PAWN, Color.WHITE)
    assert board.get_piece(4, 1) is None


def test_move_capture():
    """Capture via move()."""
    board = Board()
    board.set_piece(4, 3, Piece(PieceType.PAWN, Color.WHITE))
    board.set_piece(5, 4, Piece(PieceType.PAWN, Color.BLACK))
    result = board.move((4, 3), (5, 4))
    assert result is True
    assert board.get_piece(5, 4) == Piece(PieceType.PAWN, Color.WHITE)
    assert board.get_piece(4, 3) is None


def test_move_invalid_returns_false():
    """Moving to an invalid square or no piece returns False."""
    board = Board()
    assert board.move((0, 0), (0, 1)) is False  # No piece at a1 in empty board


def test_castling_kingside():
    """White kingside castling via move()."""
    board = Board()
    # Clear f1 and g1 for castling
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))
    board.set_piece(7, 0, Piece(PieceType.ROOK, Color.WHITE))
    # Clear f2 and g2
    board.set_piece(5, 1, None)
    board.set_piece(6, 1, None)
    board.update_castling_rights()
    result = board.move((4, 0), (6, 0))
    assert result is True
    assert board.get_piece(6, 0) == Piece(PieceType.KING, Color.WHITE)
    assert board.get_piece(5, 0) == Piece(PieceType.ROOK, Color.WHITE)
    assert board.get_piece(4, 0) is None
    assert board.get_piece(7, 0) is None


def test_castling_queenside():
    """White queenside castling via move()."""
    board = Board()
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))
    board.set_piece(0, 0, Piece(PieceType.ROOK, Color.WHITE))
    # Clear b2, c2, d2
    board.set_piece(1, 1, None)
    board.set_piece(2, 1, None)
    board.set_piece(3, 1, None)
    board.update_castling_rights()
    result = board.move((4, 0), (2, 0))
    assert result is True
    assert board.get_piece(2, 0) == Piece(PieceType.KING, Color.WHITE)
    assert board.get_piece(3, 0) == Piece(PieceType.ROOK, Color.WHITE)
    assert board.get_piece(4, 0) is None
    assert board.get_piece(0, 0) is None


def test_en_passant_capture():
    """En passant capture via move()."""
    board = Board()
    board.set_piece(3, 4, Piece(PieceType.PAWN, Color.WHITE))  # White pawn at d5
    board.set_piece(4, 2, Piece(PieceType.PAWN, Color.BLACK))  # Black pawn at e3 (captured by en passant)
    board.set_en_passant_target((4, 3))  # e4 is en passant target (white pawn moves here)
    result = board.move((3, 4), (4, 3))
    assert result is True
    assert board.get_piece(4, 3) == Piece(PieceType.PAWN, Color.WHITE)  # White pawn captured
    assert board.get_piece(3, 4) is None  # White pawn left origin
    assert board.get_piece(4, 2) is None  # Captured black pawn removed


def test_promotion_on_move():
    """Pawn promotion via move()."""
    from chess.engine.move import PromotionPiece
    board = Board()
    board.set_piece(4, 6, Piece(PieceType.PAWN, Color.WHITE))
    result = board.move((4, 6), (4, 7), promotion=PromotionPiece.QUEEN)
    assert result is True
    promoted = board.get_piece(4, 7)
    assert promoted is not None
    assert promoted.piece_type == PieceType.QUEEN
    assert promoted.color == Color.WHITE
