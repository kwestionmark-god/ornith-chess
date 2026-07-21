"""Evaluation function for the chess engine."""
from __future__ import annotations

from chess.engine.board import Board
from chess.engine.types import PieceType, Color
from chess.engine.move_gen import get_legal_moves
from chess.engine_ai.psqt import (
    PAWN_PST, KNIGHT_PST, BISHOP_PST, ROOK_PST, QUEEN_PST, KING_PST_MID,
)

# Piece values in centipawns
PIECE_VALUES: dict[PieceType, int] = {
    PieceType.PAWN: 100,
    PieceType.KNIGHT: 320,
    PieceType.BISHOP: 330,
    PieceType.ROOK: 500,
    PieceType.QUEEN: 900,
    PieceType.KING: 20000,
}


def evaluate(board: Board, ai_color: Color) -> float:
    """Evaluate the board position from AI's perspective.

    Returns a positive value if good for AI, negative if bad for AI.
    Score is in centipawns (100 = 1 pawn).
    """
    opp_color = Color.BLACK if ai_color == Color.WHITE else Color.WHITE

    # Checkmate detection: if the opponent has no legal moves and is in check,
    # return a massive score favoring the AI. This ensures the search engine
    # properly recognizes forced mates even at depth 0.
    if not get_legal_moves(board, opp_color) and board.is_in_check(opp_color):
        return 100000.0

    score = 0.0

    for f in range(8):
        for r in range(8):
            piece = board.get_piece(f, r)
            if piece is None:
                continue

            # Material value
            value = PIECE_VALUES[piece.piece_type]

            # Positional value from PST
            pst_value = _get_pst_value(piece.piece_type, f, r, piece.color)

            if piece.color == ai_color:
                score += value + pst_value
            else:
                score -= value + pst_value

    # Mobility bonus (2 centipawns per extra move)
    ai_moves = len(get_legal_moves(board, ai_color))
    opp_moves = len(get_legal_moves(board, opp_color))
    score += (ai_moves - opp_moves) * 2

    return score


def _get_pst_value(piece_type: PieceType, file: int, rank: int,
                   color: Color) -> int:
    """Get positional value from piece-square table."""
    tables: dict[PieceType, list[list[int]]] = {
        PieceType.PAWN: PAWN_PST,
        PieceType.KNIGHT: KNIGHT_PST,
        PieceType.BISHOP: BISHOP_PST,
        PieceType.ROOK: ROOK_PST,
        PieceType.QUEEN: QUEEN_PST,
    }

    table = tables.get(piece_type)
    if table is None:
        # KING uses midgame table
        table = KING_PST_MID

    # Flip for black pieces (mirror vertically)
    if color == Color.BLACK:
        return table[7 - rank][file]
    return table[rank][file]
