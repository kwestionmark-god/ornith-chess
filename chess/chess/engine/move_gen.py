"""Pseudo-legal move generation for all piece types.

Coordinates: (file, rank) where file=0-7, rank=0-7.
White pushes toward higher ranks (+1), Black toward lower ranks (-1).
White pieces at ranks 0-1, Black pieces at ranks 6-7.
"""
from __future__ import annotations

from .board import Board
from .types import Piece, PieceType, Color, Coord

# Direction vectors for sliding pieces
_SLIDER_DELTAS: list[tuple[int, int]] = [
    (1, 0), (-1, 0), (0, 1), (0, -1),  # Cardinal
    (1, 1), (1, -1), (-1, 1), (-1, -1),  # Diagonal
]

# Knight move offsets
_KNIGHT_DELTAS: list[tuple[int, int]] = [
    (2, 1), (2, -1), (-2, 1), (-2, -1),
    (1, 2), (1, -2), (-1, 2), (-1, -2),
]

# Pawn push direction: white goes +1 (toward rank 7), black goes -1 (toward rank 0)
_PAWN_PUSH: dict[Color, int] = {Color.WHITE: 1, Color.BLACK: -1}
# Starting ranks for double push: white pawns at rank 1, black at rank 6
_PAWN_START_RANK: dict[Color, int] = {Color.WHITE: 1, Color.BLACK: 6}


def get_pseudo_legal_moves(board: Board, color: Color) -> list[tuple[Coord, Coord]]:
    """Return all pseudo-legal moves for given color.

    Returns list of (from_sq, to_sq) tuples. Does NOT filter for
    moves that leave the king in check.
    """
    moves: list[tuple[Coord, Coord]] = []
    for f in range(8):
        for r in range(8):
            piece = board.get_piece(f, r)
            if piece is None or piece.color != color:
                continue
            from_sq = (f, r)
            piece_moves = _get_piece_moves(board, from_sq, piece)
            moves.extend(piece_moves)
    return moves


def get_legal_moves(board: Board, color: Color | None = None) -> list[tuple[Coord, Coord]]:
    """Return all legal moves (pseudo-legal moves that don't leave king in check)."""
    legal: list[tuple[Coord, Coord]] = []

    if color is not None:
        candidates = get_pseudo_legal_moves(board, color)
    else:
        candidates = (
            get_pseudo_legal_moves(board, Color.WHITE) +
            get_pseudo_legal_moves(board, Color.BLACK)
        )

    for from_sq, to_sq in candidates:
        piece = board.get_piece(*from_sq)
        if piece is None:
            continue
        move_color = piece.color
        test_board = board.copy()
        test_board.set_piece(*to_sq, piece)
        test_board.set_piece(*from_sq, None)

        # En passant: also remove the captured pawn at the en passant target.
        # The captured pawn sits at the en passant target's file,
        # one rank in the capturing pawn's direction of movement.
        ep_target = board.get_en_passant_target()
        if ep_target is not None and to_sq == ep_target:
            ep_file, ep_rank = ep_target
            # Captured pawn is at (ep_file, ep_rank + direction)
            # where direction points away from the capturing pawn's origin.
            # Since ep_target is one rank behind the capturing pawn in the
            # capturing direction, the captured pawn is one rank ahead
            # of the en passant target in the same direction.
            # Direction: white captures forward (-1), black captures forward (+1).
            cap_rank = ep_rank + (1 if move_color == Color.BLACK else -1)
            test_board.set_piece(ep_file, cap_rank, None)

        if not test_board.is_in_check(move_color):
            legal.append((from_sq, to_sq))

    return legal


def _get_piece_moves(
    board: Board, from_sq: Coord, piece: Piece
) -> list[tuple[Coord, Coord]]:
    """Generate pseudo-legal moves for a specific piece."""
    if piece.piece_type == PieceType.PAWN:
        return _pawn_moves(board, from_sq, piece)
    elif piece.piece_type == PieceType.KNIGHT:
        return _knight_moves(board, from_sq, piece)
    elif piece.piece_type == PieceType.BISHOP:
        return _slider_moves(board, from_sq, piece, _get_diagonal_dirs())
    elif piece.piece_type == PieceType.ROOK:
        return _slider_moves(board, from_sq, piece, _get_cardinal_dirs())
    elif piece.piece_type == PieceType.QUEEN:
        return _slider_moves(board, from_sq, piece, _SLIDER_DELTAS)
    elif piece.piece_type == PieceType.KING:
        return _king_moves(board, from_sq, piece)
    return []


def _get_cardinal_dirs() -> list[tuple[int, int]]:
    return [(1, 0), (-1, 0), (0, 1), (0, -1)]


def _get_diagonal_dirs() -> list[tuple[int, int]]:
    return [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def _is_on_board(f: int, r: int) -> bool:
    return 0 <= f <= 7 and 0 <= r <= 7


def _is_friendly(board: Board, f: int, r: int, color: Color) -> bool:
    piece = board.get_piece(f, r)
    return piece is not None and piece.color == color


def _knight_moves(board: Board, from_sq: Coord, piece: Piece) -> list[tuple[Coord, Coord]]:
    """Generate pseudo-legal knight moves."""
    f, r = from_sq
    color = piece.color
    moves: list[tuple[Coord, Coord]] = []
    for df, dr in _KNIGHT_DELTAS:
        nf, nr = f + df, r + dr
        if _is_on_board(nf, nr) and not _is_friendly(board, nf, nr, color):
            moves.append((from_sq, (nf, nr)))
    return moves


def _slider_moves(
    board: Board,
    from_sq: Coord,
    piece: Piece,
    directions: list[tuple[int, int]],
) -> list[tuple[Coord, Coord]]:
    """Generate pseudo-legal slider moves (bishop, rook, queen)."""
    color = piece.color
    moves: list[tuple[Coord, Coord]] = []
    for df, dr in directions:
        nf, nr = from_sq[0] + df, from_sq[1] + dr
        while _is_on_board(nf, nr):
            target = board.get_piece(nf, nr)
            if target is not None:
                if target.color != color:
                    moves.append((from_sq, (nf, nr)))
                break  # Stop at any piece
            moves.append((from_sq, (nf, nr)))
            nf += df
            nr += dr
    return moves


def _king_moves(board: Board, from_sq: Coord, piece: Piece) -> list[tuple[Coord, Coord]]:
    """Generate pseudo-legal king moves (without castling or check filtering)."""
    f, r = from_sq
    color = piece.color
    moves: list[tuple[Coord, Coord]] = []
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if df == 0 and dr == 0:
                continue
            nf, nr = f + df, r + dr
            if _is_on_board(nf, nr) and not _is_friendly(board, nf, nr, color):
                moves.append((from_sq, (nf, nr)))
    return moves


def _pawn_moves(board: Board, from_sq: Coord, piece: Piece) -> list[tuple[Coord, Coord]]:
    """Generate pseudo-legal pawn moves."""
    f, r = from_sq
    color = piece.color
    direction = _PAWN_PUSH[color]
    start_rank = _PAWN_START_RANK[color]
    moves: list[tuple[Coord, Coord]] = []

    # Single push forward
    nr = r + direction
    if _is_on_board(f, nr) and board.get_piece(f, nr) is None:
        moves.append((from_sq, (f, nr)))
        # Double push from starting rank
        if r == start_rank:
            nnr = r + 2 * direction
            if _is_on_board(f, nnr) and board.get_piece(f, nnr) is None:
                moves.append((from_sq, (f, nnr)))

    # Diagonal captures (normal)
    for df in (-1, 1):
        nf = f + df
        nr2 = r + direction
        if _is_on_board(nf, nr2):
            target = board.get_piece(nf, nr2)
            if target is not None and target.color != color:
                moves.append((from_sq, (nf, nr2)))

    # En passant: if the destination diagonal square matches the
    # en passant target, generate the capture move.
    ep_target = board.get_en_passant_target()
    if ep_target is not None:
        ep_file, ep_rank = ep_target
        for df in (-1, 1):
            nf = f + df
            if (nf, ep_rank) == ep_target:
                moves.append((from_sq, (nf, ep_rank)))

    return moves
