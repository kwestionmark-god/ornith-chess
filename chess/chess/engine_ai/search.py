"""Negamax search with alpha-beta pruning for the chess engine."""
from __future__ import annotations

import time
from contextlib import contextmanager

from chess.engine.board import Board
from chess.engine.types import Color, PieceType
from chess.engine.move_gen import get_legal_moves
from chess.engine_ai.evaluate import evaluate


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

    Sets module-level _search_start so recursive calls can check it.
    """
    global _search_start
    _search_start = time.time()
    try:
        yield
    finally:
        _search_start = 0.0


_search_start: float = 0.0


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

    with _time_budget(time_limit):
        for d in range(1, depth + 1):
            if time.time() - _search_start > time_limit:
                break

            result = _alphabeta_root(
                board, ai_color, d, float("-inf"), float("inf")
            )
            if result is not None:
                best_move = result[0]
                best_score = result[1]

    return SearchResult(best_move=best_move, score=best_score, depth=d)


def _is_timed_out() -> bool:
    """Return True if the search time limit has been exceeded."""
    if _search_start == 0.0:
        return False
    return time.time() - _search_start > 10.0  # Hard safety limit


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
    """Negamax alpha-beta search."""
    if _is_timed_out():
        return 0.0

    if depth == 0:
        return evaluate(board, color)

    moves = get_legal_moves(board, color)
    if not moves:
        # Check if checkmate or stalemate
        if board.is_in_check(color):
            return float("-inf") - depth  # Faster checkmate
        return 0.0  # Stalemate

    # Move ordering: captures first (MVV-LVA)
    ordered_moves = _move_ordering_mvv_lva(board, moves)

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
        if alpha >= beta:
            return beta  # Beta cutoff

    return alpha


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
