"""Tests for chess.engine.move_gen."""
from chess.engine.board import Board
from chess.engine.types import Piece, PieceType, Color
from chess.engine.move_gen import get_pseudo_legal_moves, get_legal_moves


def _start_board() -> Board:
    return Board(Board.get_initial_position())


def test_pawn_can_push_forward():
    """White e-pawn at e2 (4, 1) can push to e3 (4, 2)."""
    board = _start_board()
    moves = get_pseudo_legal_moves(board, Color.WHITE)
    e2_moves = [m for m in moves if m[0] == (4, 1)]
    assert len(e2_moves) >= 1
    assert (4, 2) in [m[1] for m in e2_moves]


def test_pawn_can_double_push_from_start():
    """White e-pawn at e2 can push to e4 (4, 3) on first move."""
    board = _start_board()
    moves = get_pseudo_legal_moves(board, Color.WHITE)
    e2_moves = [m for m in moves if m[0] == (4, 1)]
    assert (4, 3) in [m[1] for m in e2_moves]


def test_pawn_cannot_jump_over_piece():
    """White e-pawn blocked by own piece at e3 (4, 2)."""
    board = _start_board()
    board.set_piece(4, 2, Piece(PieceType.PAWN, Color.WHITE))
    moves = get_pseudo_legal_moves(board, Color.WHITE)
    e2_moves = [m for m in moves if m[0] == (4, 1)]
    assert (4, 2) not in [m[1] for m in e2_moves]
    assert (4, 3) not in [m[1] for m in e2_moves]


def test_pawn_cannot_capture_into_empty_square():
    """White pawn at e4 can push to e5 but cannot capture diagonally into empty squares."""
    board = Board()
    board.set_piece(4, 3, Piece(PieceType.PAWN, Color.WHITE))
    moves = get_pseudo_legal_moves(board, Color.WHITE)
    e4_moves = [m for m in moves if m[0] == (4, 3)]
    targets = [m[1] for m in e4_moves]
    assert (4, 4) in targets  # push forward: valid
    assert (3, 4) not in targets  # diagonal capture: invalid (empty)
    assert (5, 4) not in targets  # diagonal capture: invalid (empty)


def test_pawn_diagonal_capture():
    """White pawn at d4 (3, 3) can capture black pawn on c5 (2, 4)."""
    board = Board()
    board.set_piece(3, 3, Piece(PieceType.PAWN, Color.WHITE))
    board.set_piece(2, 4, Piece(PieceType.PAWN, Color.BLACK))
    moves = get_pseudo_legal_moves(board, Color.WHITE)
    d4_moves = [m for m in moves if m[0] == (3, 3)]
    assert (2, 4) in [m[1] for m in d4_moves]


def test_black_pawn_pushes_down():
    """Black e-pawn at e7 (4, 6) pushes to e6 (4, 5)."""
    board = _start_board()
    moves = get_pseudo_legal_moves(board, Color.BLACK)
    e7_moves = [m for m in moves if m[0] == (4, 6)]
    assert (4, 5) in [m[1] for m in e7_moves]


def test_knight_moves_from_start():
    """White knight at b1 (1, 0) has 2 possible moves: a3 (0, 2) and c3 (2, 2)."""
    board = _start_board()
    moves = get_pseudo_legal_moves(board, Color.WHITE)
    b1_moves = [m for m in moves if m[0] == (1, 0)]
    assert len(b1_moves) == 2
    assert (0, 2) in [m[1] for m in b1_moves]
    assert (2, 2) in [m[1] for m in b1_moves]


def test_bishop_blocked_by_own_piece():
    """White f1 bishop (5, 0) boxed in — e2 pawn and g2 bishop block all diagonals."""
    board = _start_board()
    moves = get_pseudo_legal_moves(board, Color.WHITE)
    f1_moves = [m for m in moves if m[0] == (5, 0)]
    targets = [m[1] for m in f1_moves]
    assert (4, 1) not in targets  # e2 blocked by own pawn
    assert (6, 1) not in targets  # g2 blocked by friendly bishop
    assert len(targets) == 0  # bishop has no legal moves from starting pos


def test_rook_blocked_by_own_pieces():
    """White rook at a1 (0, 0) blocked by a2 pawn and b1 knight."""
    board = _start_board()
    moves = get_pseudo_legal_moves(board, Color.WHITE)
    a1_moves = [m for m in moves if m[0] == (0, 0)]
    targets = [m[1] for m in a1_moves]
    assert (0, 1) not in targets  # a2 pawn blocks
    assert (1, 0) not in targets  # b1 knight blocks
    # Can move along diagonal? No, rooks don't move diagonally.
    assert (1, 1) not in targets


def test_queen_moves():
    """White queen at d1 (3, 0) boxed in by pawns on c2, d2, e2."""
    board = _start_board()
    moves = get_pseudo_legal_moves(board, Color.WHITE)
    d1_moves = [m for m in moves if m[0] == (3, 0)]
    targets = [m[1] for m in d1_moves]
    assert (3, 1) not in targets  # d2 blocked by own pawn
    assert (4, 1) not in targets  # e2 blocked by own pawn
    assert (2, 1) not in targets  # c2 blocked by own pawn
    assert len(targets) == 0  # queen has no moves from starting pos


def test_king_moves_from_start():
    """White king at e1 (4, 0): boxed in by own pieces and pawns."""
    board = _start_board()
    moves = get_pseudo_legal_moves(board, Color.WHITE)
    e1_moves = [m for m in moves if m[0] == (4, 0)]
    targets = [m[1] for m in e1_moves]
    assert (3, 0) not in targets  # d1 queen blocks
    assert (5, 0) not in targets  # f1 bishop blocks
    assert (3, 1) not in targets  # d2 pawn blocks
    assert (4, 1) not in targets  # e2 pawn blocks
    assert (5, 1) not in targets  # f2 pawn blocks
    assert len(targets) == 0  # king has no moves from starting position


def test_get_legal_moves_both_colors():
    """get_legal_moves without color returns moves for both sides."""
    board = _start_board()
    moves = get_legal_moves(board)
    white_count = sum(1 for m in moves if board.get_piece(*m[0]).color == Color.WHITE)
    black_count = sum(1 for m in moves if board.get_piece(*m[0]).color == Color.BLACK)
    assert white_count > 0
    assert black_count > 0
    assert len(moves) == white_count + black_count


def test_king_in_check():
    """White king at e1 is in check from black rook on open e-file."""
    board = Board()
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))
    board.set_piece(4, 7, Piece(PieceType.ROOK, Color.BLACK))
    assert board.is_in_check(Color.WHITE) is True


def test_king_not_in_check():
    """White king at e1 with no attackers nearby."""
    board = Board()
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))
    assert board.is_in_check(Color.WHITE) is False


def test_legal_moves_filter_illegal():
    """Moving king into check should produce illegal move."""
    board = Board()
    # White king at d1, black queen at d3
    board.set_piece(3, 0, Piece(PieceType.KING, Color.WHITE))
    board.set_piece(3, 2, Piece(PieceType.QUEEN, Color.BLACK))
    moves = get_legal_moves(board, Color.WHITE)
    # King cannot move to d2 (attacked by queen)
    king_moves = [m for m in moves if m[0] == (3, 0)]
    targets = [m[1] for m in king_moves]
    assert (3, 1) not in targets


def test_pinned_piece_cannot_move_off_line():
    """Pinned piece cannot move off the pin line — it can only move along it."""
    board = Board()
    # White king at e1, white rook at e2 (pinned), black rook at e8
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))
    board.set_piece(4, 1, Piece(PieceType.ROOK, Color.WHITE))
    board.set_piece(4, 7, Piece(PieceType.ROOK, Color.BLACK))
    moves = get_legal_moves(board, Color.WHITE)
    # White rook at e2 is pinned — can only move along e-file, not off it
    rook_moves = [m for m in moves if m[0] == (4, 1)]
    # All moves must stay on e-file (file=4)
    for from_sq, to_sq in rook_moves:
        assert to_sq[0] == 4, f"Pinned rook moved off e-file: {from_sq}->{to_sq}"


def test_get_legal_moves_only_valid():
    """All returned legal moves, when executed, should not leave king in check."""
    board = Board(Board.get_initial_position())
    moves = get_legal_moves(board, Color.WHITE)
    for from_sq, to_sq in moves:
        test_board = board.copy()
        piece = test_board.get_piece(*from_sq)
        test_board.set_piece(*to_sq, piece)
        test_board.set_piece(*from_sq, None)
        assert not test_board.is_in_check(Color.WHITE), f"Move {from_sq}->{to_sq} leaves king in check"
