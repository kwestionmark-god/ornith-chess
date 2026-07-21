"""Tests for chess.ui.move_animation."""
import copy
from chess.engine.board import Board
from chess.engine.types import Color, Piece, PieceType
from chess.ui.board_renderer import BoardRenderer, PLAIN_THEME
from chess.ui.move_animation import MoveAnimation


def test_animation_generates_frames():
    """Animation should generate at least 2 frames for a move."""
    renderer = BoardRenderer(theme=PLAIN_THEME)
    board = Board(Board.get_initial_position())
    anim = MoveAnimation()

    frames = anim.animate_move(board, (4, 1), (4, 3), renderer)
    assert len(frames) >= 2
    # First frame should be the original board
    assert frames[0] == renderer.render(board)


def test_animation_knight_jump():
    """Knight moves should have simple 2-frame animation."""
    renderer = BoardRenderer(theme=PLAIN_THEME)
    board = Board()
    board.set_piece(1, 0, Piece(PieceType.KNIGHT, Color.WHITE))

    anim = MoveAnimation()
    frames = anim.animate_move(board, (1, 0), (2, 2), renderer)
    assert len(frames) == 2


def test_animation_capture():
    """Capture animation should work."""
    renderer = BoardRenderer(theme=PLAIN_THEME)
    board = Board()
    board.set_piece(4, 1, Piece(PieceType.PAWN, Color.WHITE))
    board.set_piece(5, 2, Piece(PieceType.PAWN, Color.BLACK))

    anim = MoveAnimation()
    frames = anim.animate_move(board, (4, 1), (5, 2), renderer)
    assert len(frames) >= 2


def test_animation_castling():
    """Castling should use special 2-frame animation."""
    renderer = BoardRenderer(theme=PLAIN_THEME)
    board = Board(Board.get_initial_position())
    anim = MoveAnimation()

    # King side castling for white
    frames = anim.animate_move(board, (4, 0), (6, 0), renderer)
    assert len(frames) == 2


def test_animation_empty_move():
    """Moving from an empty square should return single frame."""
    renderer = BoardRenderer(theme=PLAIN_THEME)
    board = Board()
    anim = MoveAnimation()

    frames = anim.animate_move(board, (0, 0), (1, 1), renderer)
    assert len(frames) == 1


def test_animation_play_animation():
    """play_animation should not raise."""
    renderer = BoardRenderer(theme=PLAIN_THEME)
    board = Board()
    board.set_piece(4, 1, Piece(PieceType.PAWN, Color.WHITE))

    anim = MoveAnimation()
    printed = []
    anim.play_animation(
        board, (4, 1), (4, 2), renderer,
        print_frame=lambda f: printed.append(f),
    )
    assert len(printed) >= 2
