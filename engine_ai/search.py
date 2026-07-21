"""Negamax search with alpha-beta pruning for the chess engine."""
from __future__ import annotations

import time
from contextlib import contextmanager

from chess.engine.board import Board
from chess.engine.types import Color, PieceType
from chess.engine.move_gen import get_legal_moves
from chess.engine_ai.evaluate import evaluate
from chess.engine_ai.transposition import (
    TranspositionTable, get_tt, FLAG_EXACT, FLAG_LOWER, FLAG_UPPER, TTEntry,
    _piece_keys, _castling_keys, _en_passant_key, _active_color_key,
)


class SearchResult:
    """Result of a search."""

    def __init__(self, best_move: tuple[tuple[int, int], tuple[int, int]]
                 | None = None, score: float = 0.0, depth: int = 0) -> None:
        self.best_move = best_move
        self.score = score
        self.depth = depth


@contextmanager
def _time_budget(time_limit: float):
    """Context manager that tracks elapsed time for search.

    Sets module-level _search_start and _time_limit so recursive calls can check them.
    """
    global _search_start, _search_time_limit
    _search_start = time.time()
    _search_time_limit = time_limit
    try:
        yield
    finally:
        _search_start = 0.0
        _search_time_limit = 0.0


_search_start: float = 0.0
_search_time_limit: float = 0.0


def _compute_zobrist_key(board: Board, active_color: Color) -> int:
    """Compute a Zobrist hash key for the current board position.

    Args:
        board: Current board state.
        active_color: The side to move.

    Returns:
        A 64-bit hash key representing the position.
    """
    key = 0
    for f in range(8):
        for r in range(8):
            piece = board.get_piece(f, r)
            if piece is not None:
                key ^= _piece_keys.get((piece.piece_type, piece.color, (f, r)), 0)

    # Castling rights
    if board.castling_rights.king_side_white:
        key ^= _castling_keys["K"]
    if board.castling_rights.queen_side_white:
        key ^= _castling_keys["Q"]
    if board.castling_rights.king_side_black:
        key ^= _castling_keys["k"]
    if board.castling_rights.queen_side_black:
        key ^= _castling_keys["q"]

    # En passant
    if board._en_passant_target is not None:
        key ^= _en_passant_key

    # Active color
    key ^= _active_color_key.get(active_color, 0)

    return key


def search(board: Board, ai_color: Color, depth: int = 4,
           time_limit: float = 5.0) -> SearchResult:
    """Perform minimax search with alpha-beta pruning.

    Args:
        board: Current board state.
        ai_color: The AI's color (the maximizing side).
        depth: Search depth.
        time_limit: Maximum time in seconds to search.

    Returns:
        SearchResult with the best move found.
    """
    best_move: tuple[tuple[int, int], tuple[int, int]] | None = None
    best_score = float("-inf")
    d = 0

    # Clear transposition table for each search to avoid interference
    tt = get_tt()
    tt.clear()

    with _time_budget(time_limit):
        for d in range(1, depth + 1):
            if _is_timed_out():
                break

            result = _alphabeta_root(
                board, ai_color, d, float("-inf"), float("inf")
            )
            if result is not None:
                best_move = result[0]
                best_score = result[1]

    return SearchResult(best_move=best_move, score=best_score, depth=d)


def _is_timed_out() -> bool:
    """Return True if the search time limit has been exceeded.

    Uses the actual time_limit if set, otherwise falls back to a hard safety limit.
    """
    if _search_start == 0.0:
        return False
    # Use the actual time limit if set, otherwise use a hard safety limit
    time_limit = _search_time_limit if _search_time_limit > 0 else 10.0
    return time.time() - _search_start > time_limit


def _alphabeta_root(
    board: Board, color: Color, depth: int,
    alpha: float, beta: float,
) -> tuple[tuple[tuple[int, int], tuple[int, int]], float] | None:
    """Root-level alpha-beta search. Returns (best_move, best_score)."""
    moves = get_legal_moves(board, color)
    if not moves:
        return None

    best_move = moves[0]
    best_score = float("-inf")

    for from_sq, to_sq in moves:
        test_board = board.copy()
        piece = test_board.get_piece(*from_sq)
        test_board.set_piece(*to_sq, piece)
        test_board.set_piece(*from_sq, None)

        score = _alphabeta(
            test_board,
            Color.BLACK if color == Color.WHITE else Color.WHITE,
            depth - 1, -beta, -alpha,
        )
        score = -score  # Negamax: flip score

        if score > best_score:
            best_score = score
            best_move = (from_sq, to_sq)
            alpha = max(alpha, score)
            if alpha >= beta:
                break

    return (best_move, best_score)


def _alphabeta(
    board: Board, color: Color, depth: int,
    alpha: float, beta: float,
) -> float:
    """Negamax alpha-beta search with transposition table."""
    if _is_timed_out():
        return 0.0

    if depth == 0:
        return evaluate(board, color)

    # Check transposition table
    tt = get_tt()
    tt_key = _compute_zobrist_key(board, color)
    tt_entry = tt.get(tt_key)

    if tt_entry is not None and tt_entry.depth >= depth:
        # Return from transposition table if depth is sufficient
        if tt_entry.flag == FLAG_EXACT:
            return tt_entry.score
        elif tt_entry.flag == FLAG_LOWER and tt_entry.score >= beta:
            return tt_entry.score
        elif tt_entry.flag == FLAG_UPPER and tt_entry.score <= alpha:
            return tt_entry.score

    moves = get_legal_moves(board, color)
    if not moves:
        # Check if checkmate or stalemate
        if board.is_in_check(color):
            return float("-inf") - depth  # Faster checkmate
        return 0.0  # Stalemate

    # Move ordering: captures first (MVV-LVA)
    ordered_moves = _move_ordering_mvv_lva(board, moves)

    # Use TT best move for move ordering if available
    if tt_entry is not None and tt_entry.best_move != ((0, 0), (0, 0)):
        tt_move = tt_entry.best_move
        try:
            tt_idx = ordered_moves.index(tt_move)
            # Move TT move to front
            ordered_moves.pop(tt_idx)
            ordered_moves.insert(0, tt_move)
        except ValueError:
            pass  # TT move not in legal moves, ignore

    best_score = float("-inf")
    best_move = ordered_moves[0] if ordered_moves else ((0, 0), (0, 0))
    orig_alpha = alpha

    for from_sq, to_sq in ordered_moves:
        test_board = board.copy()
        piece = test_board.get_piece(*from_sq)
        test_board.set_piece(*to_sq, piece)
        test_board.set_piece(*from_sq, None)

        score = _alphabeta(
            test_board,
            Color.BLACK if color == Color.WHITE else Color.WHITE,
            depth - 1, -beta, -alpha,
        )
        score = -score  # Negamax: flip score

        if score > alpha:
            alpha = score
            best_move = (from_sq, to_sq)
        if score > best_score:
            best_score = score

        if alpha >= beta:
            # Store in transposition table with lower bound
            tt.store(
                tt_key, depth, FLAG_LOWER, best_score, best_move,
            )
            return beta  # Beta cutoff

    # Store in transposition table
    if best_score <= orig_alpha:
        flag = FLAG_UPPER
    elif best_score >= beta:
        flag = FLAG_LOWER
    else:
        flag = FLAG_EXACT

    tt.store(tt_key, depth, flag, best_score, best_move)

    return best_score


def _move_ordering_mvv_lva(
    board: Board,
    moves: list[tuple[tuple[int, int], tuple[int, int]]],
) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    """Order moves by MVV-LVA: Most Valuable Victim, Least Valuable Attacker.

    Captures are ordered by: queen captures first, pawn captures last.
    Non-captures go after captures.
    """
    victim_values: dict[PieceType, int] = {
        PieceType.PAWN: 1, PieceType.KNIGHT: 3, PieceType.BISHOP: 3,
        PieceType.ROOK: 5, PieceType.QUEEN: 9, PieceType.KING: 100,
    }

    attacker_values: dict[PieceType, int] = {
        PieceType.PAWN: 1, PieceType.KNIGHT: 3, PieceType.BISHOP: 3,
        PieceType.ROOK: 5, PieceType.QUEEN: 9,
    }

    def move_score(
        move: tuple[tuple[int, int], tuple[int, int]],
    ) -> float:
        from_sq, to_sq = move
        attacker = board.get_piece(*from_sq)
        victim = board.get_piece(*to_sq)
        if victim is None:
            return -100  # Non-capture goes last
        return (
            victim_values.get(victim.piece_type, 0)
            - attacker_values.get(attacker.piece_type, 0)
        )

    return sorted(moves, key=move_score, reverse=True)
