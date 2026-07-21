"""Tests for game state detection."""
from copy import deepcopy

from chess.engine.board import Board
from chess.engine.fen import fen_to_board
from chess.engine.game_state import (
    get_game_state,
    is_checkmate,
    is_insufficient_material,
    is_stalemate,
)
from chess.engine.types import (
    Color,
    GameState,
    Piece,
    PieceType,
)


def _initial_board() -> Board:
    """Create a board with the standard starting position."""
    return fen_to_board(
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    )


def _setup_board(pieces: dict[tuple[int, int], Piece]) -> Board:
    """Create a board and place pieces at given coordinates."""
    board = Board()
    for (f, r), piece in pieces.items():
        board.set_piece(f, r, piece)
    return board


class TestGetGameState:
    def test_in_progress_starting_position(self):
        """Starting position should be IN_PROGRESS."""
        board = _initial_board()
        assert get_game_state(board) == GameState.IN_PROGRESS

    def test_checkmate_back_rank(self):
        """Classic back rank mate: black king trapped on back rank."""
        # Black king at a8, white rook a1 (controls a-file),
        # white queen b2 (controls b-file, diagonals),
        # white king c6 (controls b7, c7, d7, d6, d5, b5, c5, b6)
        board = _setup_board({
            (0, 7): Piece(PieceType.KING, Color.BLACK),   # Black king a8
            (0, 0): Piece(PieceType.ROOK, Color.WHITE),    # White rook a1
            (1, 1): Piece(PieceType.QUEEN, Color.WHITE),   # White queen b2
            (2, 5): Piece(PieceType.KING, Color.WHITE),    # White king c6
        })
        assert get_game_state(board) == GameState.CHECKMATE

    def test_stalemate_corner(self):
        """Classic stalemate: black king in corner, no legal moves, not in check."""
        # Black king a1, white queen c2 (controls c-file, 2nd rank, diags),
        # white king b3 (controls a2, b2, c3, etc.)
        board = _setup_board({
            (0, 0): Piece(PieceType.KING, Color.BLACK),    # Black king a1
            (2, 1): Piece(PieceType.QUEEN, Color.WHITE),   # White queen c2
            (1, 2): Piece(PieceType.KING, Color.WHITE),    # White king b3
        })
        assert get_game_state(board) == GameState.STALEMATE


class TestIsCheckmate:
    def test_not_checkmate_normal(self):
        """Starting position is not checkmate."""
        board = _initial_board()
        assert is_checkmate(board, Color.WHITE) is False

    def test_checkmate_back_rank(self):
        """Back rank mate position."""
        board = _setup_board({
            (0, 7): Piece(PieceType.KING, Color.BLACK),    # Black king a8
            (0, 0): Piece(PieceType.ROOK, Color.WHITE),    # White rook a1
            (1, 1): Piece(PieceType.QUEEN, Color.WHITE),   # White queen b2
            (2, 5): Piece(PieceType.KING, Color.WHITE),    # White king c6
        })
        assert is_checkmate(board, Color.BLACK) is True

    def test_not_checkmate_with_escape(self):
        """King with an escape square is not checkmated."""
        board = _setup_board({
            (0, 7): Piece(PieceType.KING, Color.BLACK),    # Black king a8
            (0, 0): Piece(PieceType.ROOK, Color.WHITE),    # White rook a1
            (4, 0): Piece(PieceType.KING, Color.WHITE),    # White king e1
        })
        # Black king can escape to b7 (rook only controls a-file)
        assert is_checkmate(board, Color.BLACK) is False


class TestIsStalemate:
    def test_not_stalemate_normal(self):
        """Starting position is not stalemate."""
        board = _initial_board()
        assert is_stalemate(board, Color.WHITE) is False

    def test_stalemate_corner(self):
        """Classic stalemate position."""
        board = _setup_board({
            (0, 0): Piece(PieceType.KING, Color.BLACK),    # Black king a1
            (2, 1): Piece(PieceType.QUEEN, Color.WHITE),   # White queen c2
            (1, 2): Piece(PieceType.KING, Color.WHITE),    # White king b3
        })
        assert is_stalemate(board, Color.BLACK) is True

    def test_not_stalemate_with_move(self):
        """King with an available move is not stalemated."""
        board = _setup_board({
            (7, 0): Piece(PieceType.KING, Color.BLACK),    # Black king h1
            (5, 0): Piece(PieceType.QUEEN, Color.WHITE),   # White queen f1
            (7, 1): Piece(PieceType.KING, Color.WHITE),    # White king h2
            (4, 0): Piece(PieceType.ROOK, Color.WHITE),    # White rook e1 (not blocking)
        })
        # Black king can still move to g1
        assert is_stalemate(board, Color.BLACK) is False


class TestIsInsufficientMaterial:
    def test_king_vs_king(self):
        """K vs K is insufficient."""
        board = _setup_board({
            (4, 0): Piece(PieceType.KING, Color.WHITE),
            (4, 7): Piece(PieceType.KING, Color.BLACK),
        })
        assert is_insufficient_material(board) is True

    def test_king_bishop_vs_king(self):
        """K+B vs K is insufficient."""
        board = _setup_board({
            (4, 0): Piece(PieceType.KING, Color.WHITE),
            (2, 0): Piece(PieceType.BISHOP, Color.WHITE),
            (4, 7): Piece(PieceType.KING, Color.BLACK),
        })
        assert is_insufficient_material(board) is True

    def test_king_knight_vs_king(self):
        """K+N vs K is insufficient."""
        board = _setup_board({
            (4, 0): Piece(PieceType.KING, Color.WHITE),
            (6, 0): Piece(PieceType.KNIGHT, Color.WHITE),
            (4, 7): Piece(PieceType.KING, Color.BLACK),
        })
        assert is_insufficient_material(board) is True

    def test_king_rook_vs_king(self):
        """K+R vs K is sufficient (not a draw)."""
        board = _setup_board({
            (4, 0): Piece(PieceType.KING, Color.WHITE),
            (0, 0): Piece(PieceType.ROOK, Color.WHITE),
            (4, 7): Piece(PieceType.KING, Color.BLACK),
        })
        assert is_insufficient_material(board) is False

    def test_king_queen_vs_king(self):
        """K+Q vs K is sufficient."""
        board = _setup_board({
            (4, 0): Piece(PieceType.KING, Color.WHITE),
            (4, 1): Piece(PieceType.QUEEN, Color.WHITE),
            (4, 7): Piece(PieceType.KING, Color.BLACK),
        })
        assert is_insufficient_material(board) is False

    def test_king_bishop_king_bishop_same_color(self):
        """K+B vs K+B on same color squares is insufficient (theoretical draw)."""
        # c1 and f8 are both dark squares
        board = _setup_board({
            (4, 0): Piece(PieceType.KING, Color.WHITE),
            (2, 0): Piece(PieceType.BISHOP, Color.WHITE),    # c1 = dark square
            (4, 7): Piece(PieceType.KING, Color.BLACK),
            (5, 7): Piece(PieceType.BISHOP, Color.BLACK),    # f8 = dark square
        })
        assert is_insufficient_material(board) is True

    def test_king_bishop_king_bishop_different_color(self):
        """K+B vs K+B on different color squares IS sufficient (can mate)."""
        # c1 is dark, g8 is light
        board = _setup_board({
            (4, 0): Piece(PieceType.KING, Color.WHITE),
            (2, 0): Piece(PieceType.BISHOP, Color.WHITE),    # c1 = dark square
            (4, 7): Piece(PieceType.KING, Color.BLACK),
            (6, 7): Piece(PieceType.BISHOP, Color.BLACK),    # g8 = light square
        })
        assert is_insufficient_material(board) is False
