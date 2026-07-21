"""Board representation for the chess engine.

Coordinate system: (file, rank) where file=0-7 (a-h), rank=0-7 (1-8).
rank 0 = 1st rank (bottom, white's back rank)
rank 7 = 8th rank (top, black's back rank)
"""
from __future__ import annotations
from copy import deepcopy

from .move import CastlingRights, PromotionPiece, CastlingSide
from .types import Piece, PieceType, Color, Coord


class Board:
    """8x8 chess board stored as a list of lists.

    board.grid[file][rank] returns the Piece at that square, or None if empty.
    """

    def __init__(self, grid: list[list[Piece | None]] | None = None) -> None:
        if grid is not None:
            self.grid = deepcopy(grid)
        else:
            self.grid = self._make_empty_grid()
        self.castling_rights = CastlingRights()
        self._en_passant_target: Coord | None = None
        self._halfmove_clock: int = 0
        self._fullmove_number: int = 1

    @staticmethod
    def _make_empty_grid() -> list[list[Piece | None]]:
        return [[None for _ in range(8)] for _ in range(8)]

    @staticmethod
    def get_initial_position() -> list[list[Piece | None]]:
        """Return a deep copy of the starting position grid.

        White pieces at ranks 0-1, Black pieces at ranks 6-7.
        """
        grid = Board._make_empty_grid()

        # Black back rank (rank 7) and pawns (rank 6)
        back_rank = [
            PieceType.ROOK, PieceType.KNIGHT, PieceType.BISHOP, PieceType.QUEEN,
            PieceType.KING, PieceType.BISHOP, PieceType.KNIGHT, PieceType.ROOK,
        ]
        for f in range(8):
            grid[f][7] = Piece(back_rank[f], Color.BLACK)
            grid[f][6] = Piece(PieceType.PAWN, Color.BLACK)

        # White back rank (rank 0) and pawns (rank 1)
        for f in range(8):
            grid[f][0] = Piece(back_rank[f], Color.WHITE)
            grid[f][1] = Piece(PieceType.PAWN, Color.WHITE)

        return grid

    def copy(self) -> Board:
        """Return a deep copy of this board."""
        new_board = Board(deepcopy(self.grid))
        new_board.castling_rights = CastlingRights(
            king_side_white=self.castling_rights.king_side_white,
            queen_side_white=self.castling_rights.queen_side_white,
            king_side_black=self.castling_rights.king_side_black,
            queen_side_black=self.castling_rights.queen_side_black,
        )
        new_board._en_passant_target = self._en_passant_target
        new_board._halfmove_clock = self._halfmove_clock
        new_board._fullmove_number = self._fullmove_number
        return new_board

    def get_piece(self, file: int, rank: int) -> Piece | None:
        """Return the piece at (file, rank), or None if empty."""
        if not self.is_valid_coord(file, rank):
            return None
        return self.grid[file][rank]

    def set_piece(self, file: int, rank: int, piece: Piece | None) -> None:
        """Set the piece at (file, rank)."""
        if not self.is_valid_coord(file, rank):
            raise ValueError(f"Invalid coordinate: ({file}, {rank})")
        self.grid[file][rank] = piece

    @staticmethod
    def is_valid_coord(file: int, rank: int) -> bool:
        """Return True if (file, rank) is within board bounds."""
        return 0 <= file <= 7 and 0 <= rank <= 7

    def get_all_pieces(self, color: Color) -> list[Coord]:
        """Return list of (file, rank) coordinates for all pieces of given color."""
        pieces: list[Coord] = []
        for f in range(8):
            for r in range(8):
                piece = self.grid[f][r]
                if piece is not None and piece.color == color:
                    pieces.append((f, r))
        return pieces

    def find_king(self, color: Color) -> Coord | None:
        """Return (file, rank) of the king of given color, or None if not found."""
        for f in range(8):
            for r in range(8):
                piece = self.grid[f][r]
                if piece is not None and piece.piece_type == PieceType.KING and piece.color == color:
                    return (f, r)
        return None

    # --- Special move helpers ---

    def update_castling_rights(self) -> None:
        """Update castling rights based on current board state.

        Kings/rooks that have moved or been captured lose castling rights.
        """
        # Check if kings are at starting squares
        white_king = self.get_piece(4, 0)
        black_king = self.get_piece(4, 7)

        if white_king is not None and white_king.piece_type == PieceType.KING:
            self.castling_rights.king_side_white = True
            self.castling_rights.queen_side_white = True
        else:
            self.castling_rights.king_side_white = False
            self.castling_rights.queen_side_white = False

        if black_king is not None and black_king.piece_type == PieceType.KING:
            self.castling_rights.king_side_black = True
            self.castling_rights.queen_side_black = True
        else:
            self.castling_rights.king_side_black = False
            self.castling_rights.queen_side_black = False

        # Rooks that have been captured lose their side's castling
        h1 = self.get_piece(7, 0)
        if h1 is None or h1.piece_type != PieceType.ROOK or h1.color != Color.WHITE:
            self.castling_rights.king_side_white = False
        a1 = self.get_piece(0, 0)
        if a1 is None or a1.piece_type != PieceType.ROOK or a1.color != Color.WHITE:
            self.castling_rights.queen_side_white = False
        h8 = self.get_piece(7, 7)
        if h8 is None or h8.piece_type != PieceType.ROOK or h8.color != Color.BLACK:
            self.castling_rights.king_side_black = False
        a8 = self.get_piece(0, 7)
        if a8 is None or a8.piece_type != PieceType.ROOK or a8.color != Color.BLACK:
            self.castling_rights.queen_side_black = False

    def set_en_passant_target(self, sq: Coord | None) -> None:
        """Set or clear en passant target square."""
        self._en_passant_target = sq

    def get_en_passant_target(self) -> Coord | None:
        """Return the en passant target square, or None."""
        return self._en_passant_target

    def can_castle(self, color: Color, side: str) -> bool:
        """Check if castling is legal for given color and side.

        side: 'kingside' or 'queenside'
        Returns True only if all conditions are met.
        """
        if color == Color.WHITE:
            king_rank = 0
            if side == "kingside":
                if not self.castling_rights.king_side_white:
                    return False
                pass_through_files = [5, 6]  # f, g files
                dest_file = 6  # king moves to g
            else:  # queenside
                if not self.castling_rights.queen_side_white:
                    return False
                pass_through_files = [3, 2]  # d, c files (king passes through d)
                dest_file = 2  # king moves to c
        else:
            king_rank = 7
            if side == "kingside":
                if not self.castling_rights.king_side_black:
                    return False
                pass_through_files = [5, 6]
                dest_file = 6
            else:
                if not self.castling_rights.queen_side_black:
                    return False
                pass_through_files = [3, 2]
                dest_file = 2

        opponent = Color.BLACK if color == Color.WHITE else Color.WHITE

        # Check squares between king and rook are empty
        king_file = 4
        rook_file = 7 if side == "kingside" else 0
        start = min(king_file, rook_file)
        end = max(king_file, rook_file)
        for f in range(start + 1, end):
            if self.get_piece(f, king_rank) is not None:
                return False

        # Check king is not in check
        if self._is_square_attacked(king_file, king_rank, opponent):
            return False

        # Check king doesn't pass through or land on attacked square
        for f in pass_through_files:
            if self._is_square_attacked(f, king_rank, opponent):
                return False
        if self._is_square_attacked(dest_file, king_rank, opponent):
            return False

        return True

    def move(self, from_sq: Coord, to_sq: Coord,
             promotion: PromotionPiece = PromotionPiece.QUEEN) -> bool:
        """Execute a move on the board.

        Returns True on success, False if move is invalid.
        Handles: normal moves, captures, castling, en passant, promotion.
        """
        piece = self.get_piece(*from_sq)
        if piece is None:
            return False
        target = self.get_piece(*to_sq)

        # Handle castling (king moves 2 squares)
        if piece.piece_type == PieceType.KING and abs(to_sq[0] - from_sq[0]) == 2:
            return self._do_castling(from_sq, to_sq)

        # Handle en passant capture
        if piece.piece_type == PieceType.PAWN and target is None:
            if from_sq[0] != to_sq[0] and self._en_passant_target == to_sq:
                return self._do_en_passant(from_sq, to_sq)

        # Normal move / capture
        self.set_piece(*to_sq, piece)
        self.set_piece(*from_sq, None)

        # Handle promotion
        if piece.piece_type == PieceType.PAWN and to_sq[1] in (0, 7):
            promo_type = {
                PromotionPiece.QUEEN: PieceType.QUEEN,
                PromotionPiece.ROOK: PieceType.ROOK,
                PromotionPiece.BISHOP: PieceType.BISHOP,
                PromotionPiece.KNIGHT: PieceType.KNIGHT,
            }[promotion]
            self.set_piece(*to_sq, Piece(promo_type, piece.color))

        # Update en passant target
        if piece.piece_type == PieceType.PAWN and abs(to_sq[1] - from_sq[1]) == 2:
            ep_rank = (from_sq[1] + to_sq[1]) // 2
            self.set_en_passant_target((from_sq[0], ep_rank))
        else:
            self.set_en_passant_target(None)

        # Update castling rights
        self.update_castling_rights()
        return True

    def _do_castling(self, from_sq: Coord, to_sq: Coord) -> bool:
        """Execute castling move."""
        color = self.get_piece(*from_sq).color
        king_rank = from_sq[1]
        is_kingside = to_sq[0] > from_sq[0]

        if is_kingside:
            rook_from = (7, king_rank)
            rook_to = (5, king_rank)
        else:
            rook_from = (0, king_rank)
            rook_to = (3, king_rank)

        rook = self.get_piece(*rook_from)
        if rook is None:
            return False

        self.set_piece(*to_sq, self.get_piece(*from_sq))
        self.set_piece(*from_sq, None)
        self.set_piece(*rook_to, rook)
        self.set_piece(*rook_from, None)

        # Update en passant
        self.set_en_passant_target(None)

        # Update castling rights
        self.update_castling_rights()
        return True

    def _do_en_passant(self, from_sq: Coord, to_sq: Coord) -> bool:
        """Execute en passant capture."""
        color = self.get_piece(*from_sq).color
        direction = 1 if color == Color.BLACK else -1  # Captured pawn is behind to_sq
        captured_rank = to_sq[1] + direction
        captured_file = to_sq[0]  # Captured pawn is on same file as destination

        captured_piece = self.get_piece(captured_file, captured_rank)
        if captured_piece is None:
            return False

        self.set_piece(*to_sq, self.get_piece(*from_sq))
        self.set_piece(*from_sq, None)
        self.set_piece(captured_file, captured_rank, None)

        self.set_en_passant_target(None)
        self.update_castling_rights()
        return True

    # --- Check detection ---

    def _is_square_attacked(self, file: int, rank: int, by_color: Color) -> bool:
        """Check if (file, rank) is attacked by any piece of given color."""
        # Check knight attacks
        knight_deltas = [
            (2, 1), (2, -1), (-2, 1), (-2, -1),
            (1, 2), (1, -2), (-1, 2), (-1, -2),
        ]
        for df, dr in knight_deltas:
            nf, nr = file + df, rank + dr
            if 0 <= nf <= 7 and 0 <= nr <= 7:
                piece = self.grid[nf][nr]
                if piece is not None and piece.color == by_color and piece.piece_type == PieceType.KNIGHT:
                    return True

        # Check king attacks (1 square around)
        for df in (-1, 0, 1):
            for dr in (-1, 0, 1):
                if df == 0 and dr == 0:
                    continue
                nf, nr = file + df, rank + dr
                if 0 <= nf <= 7 and 0 <= nr <= 7:
                    piece = self.grid[nf][nr]
                    if piece is not None and piece.color == by_color and piece.piece_type == PieceType.KING:
                        return True

        # Check pawn attacks
        if by_color == Color.WHITE:
            for df in (-1, 1):
                nf, nr = file + df, rank - 1
                if 0 <= nf <= 7 and 0 <= nr <= 7:
                    piece = self.grid[nf][nr]
                    if piece is not None and piece.color == Color.WHITE and piece.piece_type == PieceType.PAWN:
                        return True
        else:
            for df in (-1, 1):
                nf, nr = file + df, rank + 1
                if 0 <= nf <= 7 and 0 <= nr <= 7:
                    piece = self.grid[nf][nr]
                    if piece is not None and piece.color == Color.BLACK and piece.piece_type == PieceType.PAWN:
                        return True

        # Check slider attacks (diagonals)
        diagonal_dirs = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        for df, dr in diagonal_dirs:
            nf, nr = file + df, rank + dr
            while 0 <= nf <= 7 and 0 <= nr <= 7:
                piece = self.grid[nf][nr]
                if piece is not None:
                    if piece.color == by_color and piece.piece_type in (PieceType.BISHOP, PieceType.QUEEN):
                        return True
                    break
                nf += df
                nr += dr

        # Check slider attacks (cardinals)
        cardinal_dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        for df, dr in cardinal_dirs:
            nf, nr = file + df, rank + dr
            while 0 <= nf <= 7 and 0 <= nr <= 7:
                piece = self.grid[nf][nr]
                if piece is not None:
                    if piece.color == by_color and piece.piece_type in (PieceType.ROOK, PieceType.QUEEN):
                        return True
                    break
                nf += df
                nr += dr

        return False

    def is_in_check(self, color: Color) -> bool:
        """Return True if the king of given color is in check."""
        king_sq = self.find_king(color)
        if king_sq is None:
            return False
        opponent = Color.BLACK if color == Color.WHITE else Color.WHITE
        return self._is_square_attacked(king_sq[0], king_sq[1], opponent)

    def can_piece_reach(self, piece_type: PieceType, from_sq: Coord,
                        to_sq: Coord, color: Color) -> bool:
        """Check if a piece of given type/color could theoretically reach
        (to_sq) from (from_sq), ignoring other pieces except blockers.

        Used for move disambiguation in algebraic notation.
        """
        # King (non-castling): 1 square in any direction
        if piece_type == PieceType.KING:
            df = to_sq[0] - from_sq[0]
            dr = to_sq[1] - from_sq[1]
            if abs(df) <= 1 and abs(dr) <= 1 and (df, dr) != (0, 0):
                return True
            return False

        # Knight
        if piece_type == PieceType.KNIGHT:
            knight_offsets = [
                (2, 1), (2, -1), (-2, 1), (-2, -1),
                (1, 2), (1, -2), (-1, 2), (-1, -2),
            ]
            return (to_sq[0] - from_sq[0], to_sq[1] - from_sq[1]) in knight_offsets

        # Pawn: diagonal capture only (no forward push, no promotion)
        if piece_type == PieceType.PAWN:
            direction = 1 if color == Color.WHITE else -1
            df = to_sq[0] - from_sq[0]
            dr = to_sq[1] - from_sq[1]
            if abs(df) == 1 and dr == direction:
                return self.is_valid_coord(to_sq[0], to_sq[1])
            return False

        # Sliding pieces (rook, bishop, queen)
        if piece_type in (PieceType.ROOK, PieceType.BISHOP, PieceType.QUEEN):
            df = to_sq[0] - from_sq[0]
            dr = to_sq[1] - from_sq[1]
            if df == 0 and dr == 0:
                return False

            # Determine direction(s)
            step_f = (1 if df > 0 else -1) if df != 0 else 0
            step_r = (1 if dr > 0 else -1) if dr != 0 else 0

            is_diagonal = abs(df) == abs(dr)
            is_cardinal = df == 0 or dr == 0

            if piece_type == PieceType.ROOK and not is_cardinal:
                return False
            if piece_type == PieceType.BISHOP and not is_diagonal:
                return False
            # Queen handles both

            # Check path is clear (excluding source and target)
            f, r = from_sq[0] + step_f, from_sq[1] + step_r
            while (f, r) != to_sq:
                if self.get_piece(f, r) is not None:
                    return False
                f += step_f
                r += step_r

            return True

        return False

    def move_gives_check(self, move: "Move") -> bool:
        """Check if a move gives check by simulating on a board copy."""
        from chess.engine.notation import move_to_algebraic
        # Use notation module's helper to detect check
        from .notation import _move_simulated_gives_check
        return _move_simulated_gives_check(move)

    def __str__(self) -> str:
        """Render board as text for debugging.

        Prints rank 8 (top) down to rank 1 (bottom), file a-h left to right.
        """
        lines: list[str] = []
        for rank in range(7, -1, -1):
            row = ""
            for file in range(8):
                piece = self.grid[file][rank]
                row += str(piece) if piece else "."
            lines.append(f"{rank + 1} {row}")
        lines.append("  abcdefgh")
        return "\n".join(lines)
