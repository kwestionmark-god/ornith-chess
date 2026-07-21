"""Tests for chess.engine_ai.transposition (transposition table)."""
from chess.engine.board import Board
from chess.engine.types import Color, Piece, PieceType, Coord
from chess.engine.move import CastlingRights
from chess.engine_ai.transposition import (
    TranspositionTable, TTEntry, FLAG_EXACT, FLAG_LOWER, FLAG_UPPER,
    get_tt, clear_tt,
)


def test_tt_store_and_get() -> None:
    """TranspositionTable should store and retrieve entries."""
    tt = TranspositionTable(size=16)
    entry = TTEntry(
        key=12345,
        depth=5,
        flag=FLAG_EXACT,
        score=100,
        best_move=((0, 0), (1, 1)),
    )
    tt.store(12345, 5, FLAG_EXACT, 100, ((0, 0), (1, 1)))
    result = tt.get(12345)
    assert result is not None
    assert result.score == 100
    assert result.depth == 5


def test_tt_get_miss() -> None:
    """TranspositionTable.get should return None for missing keys."""
    tt = TranspositionTable(size=16)
    result = tt.get(99999)
    assert result is None


def test_tt_flag_lower_bound() -> None:
    """TranspositionTable should store lower bound flags."""
    tt = TranspositionTable(size=16)
    tt.store(1, 3, FLAG_LOWER, 50, ((0, 0), (1, 1)))
    result = tt.get(1)
    assert result is not None
    assert result.flag == FLAG_LOWER


def test_tt_flag_upper_bound() -> None:
    """TranspositionTable should store upper bound flags."""
    tt = TranspositionTable(size=16)
    tt.store(2, 3, FLAG_UPPER, -50, ((0, 0), (1, 1)))
    result = tt.get(2)
    assert result is not None
    assert result.flag == FLAG_UPPER


def test_tt_clear() -> None:
    """TranspositionTable.clear should remove all entries."""
    tt = TranspositionTable(size=16)
    tt.store(1, 3, FLAG_EXACT, 10, ((0, 0), (1, 1)))
    tt.store(2, 3, FLAG_EXACT, 20, ((0, 0), (1, 1)))
    assert len(tt) == 2
    tt.clear()
    assert len(tt) == 0


def test_tt_overwrite_policy() -> None:
    """TranspositionTable should overwrite older entries with deeper ones."""
    tt = TranspositionTable(size=16)
    tt.store(1, 2, FLAG_EXACT, 10, ((0, 0), (1, 1)))
    tt.store(1, 5, FLAG_EXACT, 20, ((2, 2), (3, 3)))  # Deeper, should overwrite
    result = tt.get(1)
    assert result is not None
    assert result.depth == 5
    assert result.score == 20


def test_get_tt_module_level() -> None:
    """get_tt() should return a TranspositionTable instance."""
    tt = get_tt()
    assert isinstance(tt, TranspositionTable)


def test_clear_tt_module_level() -> None:
    """clear_tt() should reset the module-level transposition table."""
    clear_tt()
    tt1 = get_tt()
    tt1.store(1, 3, FLAG_EXACT, 10, ((0, 0), (1, 1)))
    assert len(tt1) == 1
    clear_tt()
    tt2 = get_tt()
    assert len(tt2) == 0
