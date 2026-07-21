"""Tests for chess.ui.main_loop."""
from chess.engine.board import Board
from chess.engine.types import Color, Piece, PieceType
from chess.ui.main_loop import ChessGame
from chess.ui.start_menu import EngineType, Difficulty, PlayerColor


def test_game_initializes():
    """ChessGame should initialize with default settings."""
    game = ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )
    assert game.board is not None
    assert game.renderer is not None
    assert game.hud is not None
    assert game.animation is not None


def test_game_render():
    """ChessGame should render without error."""
    game = ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )
    output = game.render()
    assert isinstance(output, str)
    assert len(output) > 0


def test_game_parse_move():
    """ChessGame should parse valid moves."""
    game = ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )

    # e2e4 is a valid pawn move
    move = game._parse_move("e2e4")
    assert move is not None
    assert move.from_sq == (4, 1)
    assert move.to_sq == (4, 3)


def test_game_parse_invalid_move():
    """ChessGame should reject invalid moves."""
    game = ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )

    # Invalid move (off the board)
    move = game._parse_move("a9a9")
    assert move is None

    # Too short
    move = game._parse_move("e2")
    assert move is None


def test_game_make_move():
    """ChessGame should make a valid move."""
    game = ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )

    from chess.engine.move import Move
    # Get a piece first
    piece = game.board.get_piece(4, 1)  # e2 pawn
    move = Move(from_sq=(4, 1), to_sq=(4, 3), piece=piece)
    result = game.make_move(move)
    assert result is True


def test_game_make_illegal_move():
    """ChessGame should reject illegal moves."""
    game = ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )

    from chess.engine.move import Move
    # Knight moving like a rook (illegal)
    piece = game.board.get_piece(1, 0)  # b1 knight
    move = Move(from_sq=(1, 0), to_sq=(1, 3), piece=piece)
    result = game.make_move(move)
    assert result is False


def test_game_evaluation():
    """ChessGame should get evaluation from engine."""
    game = ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )
    eval_score = game._get_evaluation()
    assert isinstance(eval_score, float)


def test_game_engine_name():
    """ChessGame should get engine name."""
    game = ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )
    name = game._engine_name()
    assert isinstance(name, str)
    assert len(name) > 0


def test_game_active_color():
    """ChessGame should track active color correctly."""
    game = ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )
    # Initially white's turn
    assert game._get_active_color() == Color.WHITE
    # After one move, it should be black's turn
    from chess.engine.move import Move
    piece = game.board.get_piece(4, 1)
    move = Move(from_sq=(4, 1), to_sq=(4, 2), piece=piece)
    game.make_move(move)
    assert game._get_active_color() == Color.BLACK


def test_game_not_over_initially():
    """ChessGame should not be over at the start."""
    game = ChessGame(
        engine_type=EngineType.NEGAMAX,
        difficulty=Difficulty.EASY,
        player_color=PlayerColor.WHITE,
    )
    assert game.is_game_over() is False
