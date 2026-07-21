"""FEN (Forsyth-Edwards Notation) parsing and export."""
from __future__ import annotations
from .board import Board
from .types import Piece, PieceType, Color
from .move import CastlingRights


def board_to_fen(board: Board, active_color: Color = Color.WHITE) -> str:
    """Convert board state to FEN string."""
    # Rank strings
    rank_strings: list[str] = []
    for rank in range(7, -1, -1):
        rank_str = ""
        empty = 0
        for file in range(8):
            piece = board.grid[file][rank]
            if piece is None:
                empty += 1
            else:
                if empty > 0:
                    rank_str += str(empty)
                    empty = 0
                rank_str += _piece_to_fen_symbol(piece)
        if empty > 0:
            rank_str += str(empty)
        rank_strings.append(rank_str)

    fen_parts = ["/".join(rank_strings)]

    # Active color
    fen_parts.append("w" if active_color == Color.WHITE else "b")

    # Castling rights
    cr = board.castling_rights
    castling = ""
    if cr.king_side_white:
        castling += "K"
    if cr.queen_side_white:
        castling += "Q"
    if cr.king_side_black:
        castling += "k"
    if cr.queen_side_black:
        castling += "q"
    fen_parts.append(castling if castling else "-")

    # En passant target
    ep = board.get_en_passant_target()
    if ep is not None:
        fen_parts.append(f"{chr(ord('a') + ep[0])}{ep[1] + 1}")
    else:
        fen_parts.append("-")

    # Halfmove clock and fullmove number
    fen_parts.append(str(board._halfmove_clock))
    fen_parts.append(str(board._fullmove_number))

    return " ".join(fen_parts)


def fen_to_board(fen: str) -> Board:
    """Parse FEN string into a Board."""
    parts = fen.split(" ")
    if len(parts) < 4:
        raise ValueError(f"Invalid FEN: {fen}")

    rank_strings = parts[0].split("/")
    if len(rank_strings) != 8:
        raise ValueError(f"Invalid FEN: expected 8 ranks, got {len(rank_strings)}")

    board = Board()

    # Place pieces
    for rank_idx, rank_str in enumerate(rank_strings):
        rank = 7 - rank_idx  # FEN rank 8 = board rank 7
        file = 0
        for ch in rank_str:
            if ch.isdigit():
                file += int(ch)
            else:
                piece = _fen_symbol_to_piece(ch)
                if piece is None:
                    raise ValueError(f"Invalid FEN piece symbol: {ch}")
                board.set_piece(file, rank, piece)
                file += 1

    # Active color
    active = Color.WHITE if parts[1] == "w" else Color.BLACK

    # Castling rights
    cr_str = parts[2]
    board.castling_rights = CastlingRights(
        king_side_white="K" in cr_str,
        queen_side_white="Q" in cr_str,
        king_side_black="k" in cr_str,
        queen_side_black="q" in cr_str,
    )

    # En passant
    ep_str = parts[3]
    if ep_str != "-":
        file = ord(ep_str[0]) - ord("a")
        rank = int(ep_str[1]) - 1
        board.set_en_passant_target((file, rank))

    # Halfmove and fullmove
    if len(parts) > 4:
        board._halfmove_clock = int(parts[4])
    if len(parts) > 5:
        board._fullmove_number = int(parts[5])

    return board


def _piece_to_fen_symbol(piece: Piece) -> str:
    """Convert a Piece to its FEN symbol."""
    mapping = {
        (PieceType.KING, Color.WHITE): "K",
        (PieceType.QUEEN, Color.WHITE): "Q",
        (PieceType.ROOK, Color.WHITE): "R",
        (PieceType.BISHOP, Color.WHITE): "B",
        (PieceType.KNIGHT, Color.WHITE): "N",
        (PieceType.PAWN, Color.WHITE): "P",
        (PieceType.KING, Color.BLACK): "k",
        (PieceType.QUEEN, Color.BLACK): "q",
        (PieceType.ROOK, Color.BLACK): "r",
        (PieceType.BISHOP, Color.BLACK): "b",
        (PieceType.KNIGHT, Color.BLACK): "n",
        (PieceType.PAWN, Color.BLACK): "p",
    }
    return mapping[(piece.piece_type, piece.color)]


def _fen_symbol_to_piece(symbol: str) -> Piece | None:
    """Convert a FEN symbol to a Piece."""
    mapping = {
        "K": (PieceType.KING, Color.WHITE),
        "Q": (PieceType.QUEEN, Color.WHITE),
        "R": (PieceType.ROOK, Color.WHITE),
        "B": (PieceType.BISHOP, Color.WHITE),
        "N": (PieceType.KNIGHT, Color.WHITE),
        "P": (PieceType.PAWN, Color.WHITE),
        "k": (PieceType.KING, Color.BLACK),
        "q": (PieceType.QUEEN, Color.BLACK),
        "r": (PieceType.ROOK, Color.BLACK),
        "b": (PieceType.BISHOP, Color.BLACK),
        "n": (PieceType.KNIGHT, Color.BLACK),
        "p": (PieceType.PAWN, Color.BLACK),
    }
    result = mapping.get(symbol)
    if result is None:
        return None
    return Piece(result[0], result[1])
