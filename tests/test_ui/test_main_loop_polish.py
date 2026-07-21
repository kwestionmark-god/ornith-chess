"""Tests for polish features in chess.ui.main_loop: undo, error messages, coord_to_str."""
from chess.engine.board import Board
from chess.engine.types import Color, Piece, PieceType
from chess.ui.main_loop import ChessGame
from chess.ui.start_menu import EngineType, Difficulty, PlayerColor
from chess.engine.move import Move


def _make_game() -> ChessGame:
    """Create a ChessGame with negamax engine for testing."""
    return ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )


def test_undo_move_initially() -> None:
    """undo_move should return False when there's nothing to undo."""
    game = _make_game()
    assert game.undo_move() is False


def test_undo_after_move() -> None:
    """undo_move should revert the last move."""
    game = _make_game()

    # Make a move: e2-e4
    piece = game.board.get_piece(4, 1)  # e2 pawn
    move = Move(from_sq=(4, 1), to_sq=(4, 3), piece=piece)
    game.make_move(move)

    # Undo should work now
    assert game.undo_move() is True

    # After undo, the pawn should be back on e2
    assert game.board.get_piece(4, 1) is not None
    assert game.board.get_piece(4, 1).piece_type == PieceType.PAWN


def test_undo_restores_board_state() -> None:
    """undo_move should restore the board to the previous state."""
    game = _make_game()

    # Make a move
    piece = game.board.get_piece(4, 1)  # e2 pawn
    move = Move(from_sq=(4, 1), to_sq=(4, 3), piece=piece)
    game.make_move(move)

    # Undo
    game.undo_move()

    # After undo, the board should be back to initial position
    assert game.board.get_piece(4, 3) is None  # e4 should be empty
    assert game.board.get_piece(4, 1) is not None  # e2 should have pawn


def test_coord_to_str() -> None:
    """_coord_to_str should convert coordinates to algebraic notation."""
    game = _make_game()
    assert game._coord_to_str((0, 0)) == "a1"
    assert game._coord_to_str((7, 7)) == "h8"
    assert game._coord_to_str((4, 1)) == "e2"


def test_error_message_too_short() -> None:
    """_get_move_error_message should detect too-short input."""
    game = _make_game()
    msg = game._get_move_error_message("e2")
    assert "too short" in msg.lower() or "e2" in msg


def test_error_message_invalid_file() -> None:
    """_get_move_error_message should detect invalid file."""
    game = _make_game()
    msg = game._get_move_error_message("i2e4")
    assert "file" in msg.lower() or "invalid" in msg.lower()


def test_error_message_no_piece() -> None:
    """_get_move_error_message should detect empty square."""
    game = _make_game()
    # d5 is empty in the initial position
    msg = game._get_move_error_message("d5e5")
    assert "no piece" in msg.lower() or "empty" in msg.lower() or "invalid" in msg.lower()
