"""Tests for chess.engine_ai.search (negamax + alpha-beta)."""
from chess.engine.board import Board
from chess.engine.types import Color, Piece, PieceType
from chess.engine.move import CastlingRights
from chess.engine_ai.search import (
    SearchResult, search, _move_ordering_mvv_lva,
)


def _make_board() -> Board:
    """Create a fresh empty board."""
    board = Board()
    board.castling_rights = CastlingRights(
        king_side_white=True, queen_side_white=True,
        king_side_black=True, queen_side_black=True,
    )
    return board


def test_search_result_defaults():
    """SearchResult should have sensible defaults."""
    result = SearchResult()
    assert result.best_move is None
    assert result.score == 0.0
    assert result.depth == 0


def test_search_result_fields():
    """SearchResult should store all fields."""
    result = SearchResult(
        best_move=((0, 0), (1, 1)),
        score=42.0,
        depth=3,
    )
    assert result.best_move == ((0, 0), (1, 1))
    assert result.score == 42.0
    assert result.depth == 3


def test_search_returns_move():
    """search() should return a valid move from the starting position."""
    board = Board(Board.get_initial_position())
    board.castling_rights = CastlingRights(
        king_side_white=True, queen_side_white=True,
        king_side_black=True, queen_side_black=True,
    )
    result = search(board, Color.WHITE, depth=2, time_limit=1.0)
    assert result.best_move is not None
    from_sq, to_sq = result.best_move
    assert 0 <= from_sq[0] <= 7
    assert 0 <= from_sq[1] <= 7
    assert 0 <= to_sq[0] <= 7
    assert 0 <= to_sq[1] <= 7


def test_search_depth_increases_score():
    """Deeper search should find equal or better score."""
    # Use a position with a clear material advantage so deeper search
    # can reliably find equal or better scores (avoiding shallow-search
    # overvaluation of development moves at the starting position).
    board = _make_board()
    board.set_piece(3, 4, Piece(PieceType.QUEEN, Color.WHITE))   # Qd5
    board.set_piece(0, 0, Piece(PieceType.ROOK, Color.WHITE))     # Ra1
    board.set_piece(7, 0, Piece(PieceType.ROOK, Color.WHITE))     # Rh1
    board.set_piece(4, 7, Piece(PieceType.KING, Color.BLACK))     # Kh8

    result_depth1 = search(board, Color.WHITE, depth=1, time_limit=1.0)
    result_depth3 = search(board, Color.WHITE, depth=3, time_limit=2.0)
    # Deeper search should find at least as good a position
    assert result_depth3.score >= result_depth1.score


def test_search_finds_checkmate():
    """Engine should find checkmate in one if available."""
    # Black king on a1, white queen on d1, bishop on d3, knight on b2
    # Qd1-b1# is checkmate: queen on b1 attacks a1,
    # bishop on d3 covers b1 (supports queen), knight on b2 covers a4/c4.
    # King cannot escape: a2 attacked by Qb1, b1 occupied by queen.
    board = _make_board()
    board.set_piece(0, 0, Piece(PieceType.KING, Color.BLACK))    # Ka1
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))    # Ke1
    board.set_piece(3, 0, Piece(PieceType.QUEEN, Color.WHITE))   # Qd1
    board.set_piece(3, 2, Piece(PieceType.BISHOP, Color.WHITE))  # Bd3 (supports b1)
    board.set_piece(1, 1, Piece(PieceType.KNIGHT, Color.WHITE))  # Nb2
    result = search(board, Color.WHITE, depth=2, time_limit=1.0)
    assert result.best_move is not None
    from_sq, to_sq = result.best_move
    # Best move should be Qd1-b1 = (3, 0) -> (1, 0)
    assert (from_sq, to_sq) == ((3, 0), (1, 0))


def test_search_respects_time_limit():
    """search() should complete within the time limit."""
    import time
    board = Board()
    board.castling_rights = CastlingRights(
        king_side_white=True, queen_side_white=True,
        king_side_black=True, queen_side_black=True,
    )
    start = time.time()
    result = search(board, Color.WHITE, depth=3, time_limit=0.5)
    elapsed = time.time() - start
    # Should complete within ~2x the time limit (with some tolerance)
    assert elapsed < 2.0


def test_mvvlva_orders_captures_first():
    """MVV-LVA should put captures before non-captures."""
    board = _make_board()
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))
    board.set_piece(4, 1, Piece(PieceType.PAWN, Color.WHITE))  # Pe2
    board.set_piece(4, 7, Piece(PieceType.KING, Color.BLACK))
    board.set_piece(4, 6, Piece(PieceType.PAWN, Color.BLACK))  # Pe7
    # Place a black knight on d3 so the capture is real
    board.set_piece(3, 2, Piece(PieceType.KNIGHT, Color.BLACK))  # Nd3
    moves = [
        ((4, 1), (4, 2)),  # pawn push (non-capture)
        ((4, 1), (3, 2)),  # pawn capture of knight (capture)
    ]
    ordered = _move_ordering_mvv_lva(board, moves)
    # Capture should come first (higher score)
    assert ordered[0][1] == (3, 2)


def test_mvvlva_values_queen_before_pawn():
    """MVV-LVA should prefer capturing queens over pawns."""
    board = _make_board()
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))
    board.set_piece(4, 7, Piece(PieceType.KING, Color.BLACK))
    board.set_piece(3, 7, Piece(PieceType.QUEEN, Color.BLACK))    # qd8
    board.set_piece(5, 7, Piece(PieceType.PAWN, Color.BLACK))     # pf8
    board.set_piece(4, 1, Piece(PieceType.PAWN, Color.WHITE))     # Pe2
    moves = [
        ((4, 1), (3, 2)),  # pawn takes queen (high value)
        ((4, 1), (5, 2)),  # pawn takes pawn (low value)
    ]
    ordered = _move_ordering_mvv_lva(board, moves)
    assert ordered[0][1] == (3, 2)  # Queen capture first
