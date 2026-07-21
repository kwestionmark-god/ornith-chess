"""Game state detection: checkmate, stalemate, draw conditions."""
from __future__ import annotations

from collections import Counter

from .board import Board
from .move_gen import get_legal_moves
from .types import Color, GameState, PieceType


def get_game_state(board: Board) -> GameState:
    """Determine the current game state.

    Returns CHECKMATE, STALEMATE, INSUFFICIENT_MATERIAL, or IN_PROGRESS.
    """
    # Check checkmate or stalemate for both colors
    for color in (Color.WHITE, Color.BLACK):
        legal = get_legal_moves(board, color)
        if len(legal) == 0:
            if board.is_in_check(color):
                return GameState.CHECKMATE
            else:
                return GameState.STALEMATE

    # Check insufficient material
    if is_insufficient_material(board):
        return GameState.INSUFFICIENT_MATERIAL

    return GameState.IN_PROGRESS


def is_checkmate(board: Board, color: Color) -> bool:
    """Return True if the given color is checkmated."""
    legal = get_legal_moves(board, color)
    return len(legal) == 0 and board.is_in_check(color)


def is_stalemate(board: Board, color: Color) -> bool:
    """Return True if the given color is stalemated."""
    legal = get_legal_moves(board, color)
    return len(legal) == 0 and not board.is_in_check(color)


def is_insufficient_material(board: Board) -> bool:
    """Return True if the position has insufficient material to mate.

    Covers:
    - K vs K
    - K+B vs K or K vs K+B
    - K+N vs K or K vs K+N
    - K+B vs K+B with both bishops on same color squares
    """
    white_pieces: list[PieceType] = []
    black_pieces: list[PieceType] = []

    for f in range(8):
        for r in range(8):
            piece = board.get_piece(f, r)
            if piece is None:
                continue
            if piece.piece_type == PieceType.KING:
                continue
            if piece.color == Color.WHITE:
                white_pieces.append(piece.piece_type)
            else:
                black_pieces.append(piece.piece_type)

    # K vs K
    if len(white_pieces) == 0 and len(black_pieces) == 0:
        return True

    # K+B vs K or K vs K+B
    if len(white_pieces) == 1 and len(black_pieces) == 0:
        if white_pieces[0] in (PieceType.BISHOP, PieceType.KNIGHT):
            return True
    if len(black_pieces) == 1 and len(white_pieces) == 0:
        if black_pieces[0] in (PieceType.BISHOP, PieceType.KNIGHT):
            return True

    # K+B vs K+B: insufficient only if both bishops are on the same color
    if (len(white_pieces) == 1 and white_pieces[0] == PieceType.BISHOP and
            len(black_pieces) == 1 and black_pieces[0] == PieceType.BISHOP):
        # Find bishop positions to determine square colors
        white_bishop_sq = None
        black_bishop_sq = None
        for f in range(8):
            for r in range(8):
                p = board.get_piece(f, r)
                if p is None:
                    continue
                if p.piece_type == PieceType.BISHOP:
                    if p.color == Color.WHITE:
                        white_bishop_sq = (f, r)
                    else:
                        black_bishop_sq = (f, r)

        if white_bishop_sq and black_bishop_sq:
            # Same color square if parity of (f+r) matches for both bishops.
            white_color = (white_bishop_sq[0] + white_bishop_sq[1]) % 2
            black_color = (black_bishop_sq[0] + black_bishop_sq[1]) % 2
            if white_color == black_color:
                return True

    return False
