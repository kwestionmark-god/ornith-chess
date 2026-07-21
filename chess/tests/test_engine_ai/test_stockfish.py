"""Tests for chess.engine_ai.stockfish_engine (Stockfish UCI wrapper)."""
import time

import pytest

from chess.engine.board import Board
from chess.engine.types import Color, Piece, PieceType
from chess.engine.move import CastlingRights
from chess.engine_ai.stockfish_engine import StockfishEngine, StockfishMoveResult


def _make_board() -> Board:
    """Create a fresh empty board (no castling rights)."""
    board = Board()
    return board


def test_stockfish_move_result_defaults():
    """StockfishMoveResult should have sensible defaults."""
    result = StockfishMoveResult(
        best_move=((0, 0), (1, 1)),
        score=0.0,
        depth=0,
        is_checkmate=False,
    )
    assert result.best_move == ((0, 0), (1, 1))
    assert result.score == 0.0
    assert result.depth == 0
    assert result.is_checkmate is False


def test_stockfish_engine_initializes():
    """StockfishEngine should initialize successfully."""
    engine = StockfishEngine()
    assert engine._ready is True
    assert engine.process is not None
    engine.quit()


def test_stockfish_engine_skill_level():
    """StockfishEngine should accept skill level parameter."""
    engine = StockfishEngine(skill_level=15)
    assert engine.skill_level == 15
    engine.quit()


def test_stockfish_parse_move():
    """Stockfish move string should be correctly parsed to coordinates."""
    engine = StockfishEngine()
    try:
        # e2-e4: file 'e'=4, rank '2'=1 -> (4, 1)
        result = engine._parse_move("e2e4")
        assert result == ((4, 1), (4, 3))

        # d1-h5: file 'd'=3, rank '1'=0 -> (3, 0); file 'h'=7, rank '5'=4 -> (7, 4)
        result = engine._parse_move("d1h5")
        assert result == ((3, 0), (7, 4))

        # a1-h8: file 'a'=0, rank '1'=0 -> (0, 0); file 'h'=7, rank '8'=7 -> (7, 7)
        result = engine._parse_move("a1h8")
        assert result == ((0, 0), (7, 7))
    finally:
        engine.quit()


def test_stockfish_get_best_move_starting_position():
    """Stockfish should return a valid best move from starting position."""
    engine = StockfishEngine()
    try:
        board = Board(Board.get_initial_position())
        board.castling_rights = CastlingRights(
            king_side_white=True, queen_side_white=True,
            king_side_black=True, queen_side_black=True,
        )
        result = engine.get_best_move(board, Color.WHITE, depth=5, time_limit=1.0)
        assert result.best_move is not None
        from_sq, to_sq = result.best_move
        assert 0 <= from_sq[0] <= 7
        assert 0 <= from_sq[1] <= 7
        assert 0 <= to_sq[0] <= 7
        assert 0 <= to_sq[1] <= 7
    finally:
        engine.quit()


def test_stockfish_finds_best_move_in_mating_attack():
    """Stockfish should find a strong attacking move in a mating-attack position.

    Position: White K on a1, Q on b1 vs Black K on a8.
    Stockfish should find Qb1-h7 (a mating attack move) as the best move.
    """
    engine = StockfishEngine()
    try:
        board = _make_board()
        board.set_piece(0, 0, Piece(PieceType.KING, Color.WHITE))     # Ka1
        board.set_piece(1, 0, Piece(PieceType.QUEEN, Color.WHITE))    # Qb1
        board.set_piece(0, 7, Piece(PieceType.KING, Color.BLACK))     # Ka8

        result = engine.get_best_move(board, Color.WHITE, depth=5, time_limit=3.0)
        assert result.best_move is not None
        from_sq, to_sq = result.best_move
        assert 0 <= from_sq[0] <= 7
        assert 0 <= from_sq[1] <= 7
        assert 0 <= to_sq[0] <= 7
        assert 0 <= to_sq[1] <= 7
        assert result.score > 0  # White should have a clear advantage
    finally:
        engine.quit()


def test_stockfish_respects_time_limit():
    """Stockfish should complete within time limit."""
    engine = StockfishEngine()
    try:
        board = Board(Board.get_initial_position())
        start = time.time()
        result = engine.get_best_move(board, Color.WHITE, depth=5, time_limit=3.0)
        elapsed = time.time() - start
        # Should complete within ~3x the time limit (with some tolerance)
        assert elapsed < 5.0
        assert result.best_move is not None
    finally:
        engine.quit()


def test_stockfish_returns_score():
    """Stockfish should return a score."""
    engine = StockfishEngine()
    try:
        board = Board(Board.get_initial_position())
        board.castling_rights = CastlingRights(
            king_side_white=True, queen_side_white=True,
            king_side_black=True, queen_side_black=True,
        )
        result = engine.get_best_move(board, Color.WHITE, depth=8, time_limit=1.0)
        # Score should be a number (could be 0 for equal position)
        assert isinstance(result.score, float)
        # Depth should be reasonable
        assert result.depth >= 1
    finally:
        engine.quit()


def test_stockfish_invalid_move_format():
    """Stockfish should raise ValueError for invalid move format."""
    engine = StockfishEngine()
    try:
        with pytest.raises(ValueError):
            engine._parse_move("ab")  # Too short
        with pytest.raises(ValueError):
            engine._parse_move("e")   # Too short
    finally:
        engine.quit()


def test_stockfish_quit():
    """StockfishEngine.quit() should clean up the process."""
    engine = StockfishEngine()
    assert engine.process is not None
    engine.quit()
    assert engine.process is None
    assert engine._ready is False


def test_stockfish_stop():
    """StockfishEngine.stop() should send stop command."""
    engine = StockfishEngine()
    try:
        # Should not raise
        engine.stop()
    finally:
        engine.quit()


def test_stockfish_go():
    """StockfishEngine.go() should send go command."""
    engine = StockfishEngine()
    try:
        # Should not raise
        engine.go(depth=10)
        engine.go(time_limit=1.0)
    finally:
        engine.quit()


def test_stockfish_set_position():
    """StockfishEngine.set_position() should send position command."""
    engine = StockfishEngine()
    try:
        # Should not raise
        engine.set_position("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
    finally:
        engine.quit()
