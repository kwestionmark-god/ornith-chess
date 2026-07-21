"""Algebraic chess notation conversion.

Converts :class:`Move` objects to standard algebraic notation strings
(e.g. "Nf3", "O-O", "dxe6", "e8=Q").
"""
from __future__ import annotations

from copy import deepcopy
from typing import Optional

from .board import Board
from .types import PieceType, Color, Coord, Piece


def _file_letter(file: int) -> str:
    """Convert file index 0-7 to letter a-h."""
    return "abcdefgh"[file]


def _rank_letter(rank: int) -> str:
    """Convert rank index 0-7 to string '1'-'8'."""
    return str(rank + 1)


def _can_reach(piece_type: PieceType, from_sq: Coord, to_sq: Coord,
               color: Color, board: Optional[Board] = None) -> bool:
    """Check if a piece of given type/color could theoretically reach
    (to_sq) from (from_sq), accounting for blocking pieces on the board.

    Used for move disambiguation in algebraic notation.
    """
    # King (non-castling): 1 square in any direction
    if piece_type == PieceType.KING:
        df = to_sq[0] - from_sq[0]
        dr = to_sq[1] - from_sq[1]
        return abs(df) <= 1 and abs(dr) <= 1 and (df, dr) != (0, 0)

    # Knight: L-shaped moves
    if piece_type == PieceType.KNIGHT:
        knight_offsets = [
            (2, 1), (2, -1), (-2, 1), (-2, -1),
            (1, 2), (1, -2), (-1, 2), (-1, -2),
        ]
        return (to_sq[0] - from_sq[0], to_sq[1] - from_sq[1]) in knight_offsets

    # Pawn: diagonal capture only (no forward push)
    if piece_type == PieceType.PAWN:
        direction = 1 if color == Color.WHITE else -1
        df = to_sq[0] - from_sq[0]
        dr = to_sq[1] - from_sq[1]
        if abs(df) == 1 and dr == direction:
            return Board.is_valid_coord(to_sq[0], to_sq[1])
        return False

    # Sliding pieces (rook, bishop, queen)
    if piece_type in (PieceType.ROOK, PieceType.BISHOP, PieceType.QUEEN):
        df = to_sq[0] - from_sq[0]
        dr = to_sq[1] - from_sq[1]
        if df == 0 and dr == 0:
            return False

        step_f = (1 if df > 0 else -1) if df != 0 else 0
        step_r = (1 if dr > 0 else -1) if dr != 0 else 0

        is_diagonal = abs(df) == abs(dr)
        is_cardinal = df == 0 or dr == 0

        if piece_type == PieceType.ROOK and not is_cardinal:
            return False
        if piece_type == PieceType.BISHOP and not is_diagonal:
            return False

        # Check path is clear (excluding source and target squares)
        f, r = from_sq[0] + step_f, from_sq[1] + step_r
        while (f, r) != to_sq:
            if not Board.is_valid_coord(f, r):
                return False
            piece_on_path = board.get_piece(f, r) if board is not None else None
            if piece_on_path is not None:
                return False
            f += step_f
            r += step_r
        return True

    return False


def _piece_type_letter(piece_type: PieceType) -> str:
    """Return the uppercase letter for a piece type in algebraic notation."""
    mapping = {
        PieceType.KING: "K",
        PieceType.QUEEN: "Q",
        PieceType.ROOK: "R",
        PieceType.BISHOP: "B",
        PieceType.KNIGHT: "N",
    }
    return mapping[piece_type]


def _promotion_piece_letter(promotion: object) -> str:
    """Return the letter for a promotion piece type."""
    from .move import PromotionPiece as PP
    mapping = {
        PP.QUEEN: "Q",
        PP.ROOK: "R",
        PP.BISHOP: "B",
        PP.KNIGHT: "N",
    }
    return mapping[promotion]


def _get_disambiguation(piece_type: PieceType, from_sq: Coord,
                        to_sq: Coord, color: Color,
                        board: Board) -> str:
    """Determine the disambiguation string for a move.

    Returns "" if no disambiguation needed, otherwise the file letter,
    rank digit, or both.
    """
    # Check if any other friendly piece of the same type can also reach to_sq
    for f in range(8):
        for r in range(8):
            other_sq = (f, r)
            if other_sq == from_sq:
                continue
            other_piece = board.get_piece(f, r)
            if (other_piece is not None
                    and other_piece.piece_type == piece_type
                    and other_piece.color == color
                    and _can_reach(piece_type, other_sq, to_sq, color, board)):
                # Another piece can reach the same target — disambiguate
                from_file = from_sq[0]
                from_rank = from_sq[1]
                if from_file != f:
                    return _file_letter(from_file)
                else:
                    return _rank_letter(from_rank)
    return ""


def _simulate_move(board: Board, move: object) -> None:
    """Simulate a move on a board copy (does not validate legality)."""
    from .move import PromotionPiece, CastlingSide, Move as MoveCls

    piece = board.get_piece(*move.from_sq)
    if piece is None:
        return

    target = board.get_piece(*move.to_sq)

    # Handle castling
    if piece.piece_type == PieceType.KING and abs(
            move.to_sq[0] - move.from_sq[0]) == 2:
        board._do_castling(move.from_sq, move.to_sq)
        return

    # Handle en passant
    if (piece.piece_type == PieceType.PAWN
            and target is None
            and move.is_en_passant):
        board._do_en_passant(move.from_sq, move.to_sq)
        return

    # Normal move / capture
    board.set_piece(*move.to_sq, piece)
    board.set_piece(*move.from_sq, None)

    # Promotion
    if (piece.piece_type == PieceType.PAWN
            and move.to_sq[1] in (0, 7)
            and move.promotion is not None):
        promo_map = {
            PromotionPiece.QUEEN: PieceType.QUEEN,
            PromotionPiece.ROOK: PieceType.ROOK,
            PromotionPiece.BISHOP: PieceType.BISHOP,
            PromotionPiece.KNIGHT: PieceType.KNIGHT,
        }
        promo_type = promo_map[move.promotion]
        board.set_piece(move.to_sq[0], move.to_sq[1],
                        Piece(promo_type, move.piece.color))


def _is_checkmate(board: Board, color: Color) -> bool:
    """Return True if the given color is in checkmate (no legal king moves)."""
    king_sq = board.find_king(color)
    if king_sq is None:
        return False

    # Check all squares the king can move to
    for df in (-1, 0, 1):
        for dr in (-1, 0, 1):
            if df == 0 and dr == 0:
                continue
            nf, nr = king_sq[0] + df, king_sq[1] + dr
            if not Board.is_valid_coord(nf, nr):
                continue
            target = board.get_piece(nf, nr)
            if target is not None and target.color == color:
                continue
            sim = board.copy()
            sim.set_piece(king_sq[0], king_sq[1], None)
            sim.set_piece(nf, nr,
                          Piece(PieceType.KING, color))
            opponent = Color.BLACK if color == Color.WHITE else Color.WHITE
            if not sim.is_in_check(color):
                return False
    return True


def move_to_algebraic(move: object,
                      board: Optional[Board] = None) -> str:
    """Convert a :class:`Move` to algebraic notation.

    Parameters
    ----------
    move : Move
        The move to convert.
    board : Board, optional
        Current board state. Required for disambiguation and check detection.

    Returns
    -------
    str
        Standard algebraic notation (e.g. "Nf3", "O-O", "dxe6", "e8=Q").
    """
    from .move import CastlingSide, PromotionPiece

    # Castling
    if move.castling_side == CastlingSide.KING_SIDE:
        result = "O-O"
    elif move.castling_side == CastlingSide.QUEEN_SIDE:
        result = "O-O-O"
    else:
        piece_type = move.piece.piece_type
        target_file = _file_letter(move.to_sq[0])
        target_rank = _rank_letter(move.to_sq[1])
        target_sq_str = target_file + target_rank

        # Non-castling king move (2-square king move without castling flag)
        if piece_type == PieceType.KING and abs(
                move.to_sq[0] - move.from_sq[0]) == 2:
            result = "O-O"
            result = _add_check_suffix(result, move, board)
            return result

        # Pawn moves
        if piece_type == PieceType.PAWN:
            if move.captured is not None:
                # Pawn capture: file of source + x + destination
                result = _file_letter(move.from_sq[0]) + "x" + target_sq_str
            else:
                # Pawn push
                result = target_sq_str

            # Promotion
            if move.promotion is not None:
                promo_letter = _promotion_piece_letter(move.promotion)
                result += "=" + promo_letter
        else:
            # Piece move: piece letter + (disambiguation) + (x) + destination
            piece_letter = _piece_type_letter(piece_type)

            # Disambiguation
            disambig = ""
            if board is not None:
                disambig = _get_disambiguation(
                    piece_type, move.from_sq, move.to_sq,
                    move.piece.color, board
                )

            if move.captured is not None:
                result = piece_letter + disambig + "x" + target_sq_str
            else:
                result = piece_letter + disambig + target_sq_str

    result = _add_check_suffix(result, move, board)
    return result


def _add_check_suffix(alg: str, move: object,
                      board: Optional[Board]) -> str:
    """Append '+' (check) or '#' (checkmate) if applicable."""
    if board is None:
        return alg

    # Simulate the move to check for check
    sim_board = board.copy()
    _simulate_move(sim_board, move)

    opponent = Color.BLACK if move.piece.color == Color.WHITE else Color.WHITE
    if sim_board.is_in_check(opponent):
        if _is_checkmate(sim_board, opponent):
            return alg + "#"
        return alg + "+"
    return alg
