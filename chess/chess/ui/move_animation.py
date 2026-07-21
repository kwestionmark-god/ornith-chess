"""Move animation: animates piece movements in the terminal.

Provides text-based animation frames for move execution, including
slide animations and capture effects.
"""
from __future__ import annotations

from typing import Optional

from chess.engine.board import Board
from chess.engine.types import Coord, Piece, PieceType, Color
from chess.ui.board_renderer import BoardRenderer, _Highlight, _PIECE_SYMBOLS


class MoveAnimation:
    """Manages move animation frames for terminal display.

    Animates piece movements by generating intermediate board states
    between the source and destination squares.
    """

    # Animation speed in seconds per frame
    DEFAULT_SPEED = 0.05

    def __init__(self, speed: float = DEFAULT_SPEED) -> None:
        self.speed = speed

    def animate_move(
        self,
        board: Board,
        from_sq: Coord,
        to_sq: Coord,
        renderer: BoardRenderer,
        highlight: bool = True,
    ) -> list[str]:
        """Generate animation frames for a move.

        Args:
            board: Current board state (before move).
            from_sq: Source square (file, rank).
            to_sq: Destination square (file, rank).
            renderer: Board renderer for frame generation.
            highlight: Whether to highlight the move.

        Returns:
            List of board rendering strings (one per frame).
        """
        frames: list[str] = []
        piece = board.get_piece(*from_sq)
        if piece is None:
            return [renderer.render(board)]

        # Create a copy of the board for animation
        import copy
        anim_board = copy.deepcopy(board)

        # Clear destination (in case of capture)
        captured = anim_board.get_piece(*to_sq)
        anim_board.set_piece(*to_sq, None)

        # Calculate interpolation points
        steps = max(abs(to_sq[0] - from_sq[0]), abs(to_sq[1] - from_sq[1]))
        if steps == 0:
            return [renderer.render(board)]

        # Determine the path (straight, diagonal, or knight jump)
        df = to_sq[0] - from_sq[0]
        dr = to_sq[1] - from_sq[1]

        # For knight moves, just do start -> end (no intermediate)
        is_knight = piece.piece_type == PieceType.KNIGHT
        is_castling = abs(df) == 2 and piece.piece_type == PieceType.KING

        if is_knight or is_castling:
            # Simple two-frame animation: before and after
            frames.append(renderer.render(board))
            anim_board.set_piece(*from_sq, None)
            anim_board.set_piece(*to_sq, piece)
            if highlight:
                h = _Highlight(last_move_from=from_sq, last_move_to=to_sq)
                renderer.set_highlights(h)
            frames.append(renderer.render(anim_board))
            if highlight:
                renderer.clear_highlights()
            return frames

        # Slide animation: interpolate between start and end
        for step in range(steps + 1):
            anim_board_copy = copy.deepcopy(board)
            if step == 0:
                # First frame: piece at start
                pass
            elif step == steps:
                # Last frame: piece at destination
                anim_board_copy.set_piece(*from_sq, None)
                if captured is not None:
                    anim_board_copy.set_piece(*to_sq, piece)
                else:
                    anim_board_copy.set_piece(*to_sq, piece)
            else:
                # Intermediate: piece at interpolated position
                t = step / steps
                cur_f = round(from_sq[0] + df * t)
                cur_r = round(from_sq[1] + dr * t)
                anim_board_copy.set_piece(*from_sq, None)
                anim_board_copy.set_piece((cur_f, cur_r), piece)

            if highlight and step == steps:
                h = _Highlight(last_move_from=from_sq, last_move_to=to_sq)
                renderer.set_highlights(h)

            frame = renderer.render(anim_board_copy)
            frames.append(frame)

            if highlight:
                renderer.clear_highlights()

        return frames

    def animate_capture(
        self,
        board: Board,
        from_sq: Coord,
        to_sq: Coord,
        renderer: BoardRenderer,
    ) -> list[str]:
        """Animate a capture move with a flash effect.

        Returns frames including a flash on the capture square.
        """
        frames = self.animate_move(board, from_sq, to_sq, renderer)

        # Add a flash frame at the capture square
        if len(frames) >= 2:
            import copy
            flash_board = copy.deepcopy(board)
            flash_board.set_piece(*from_sq, None)
            flash_board.set_piece(*to_sq, flash_board.get_piece(*from_sq))
            flash_h = _Highlight(
                last_move_from=from_sq,
                last_move_to=to_sq,
            )
            renderer.set_highlights(flash_h)
            flash_frame = renderer.render(flash_board)
            renderer.clear_highlights()
            # Insert flash frame before the final frame
            frames.insert(-1, flash_frame)

        return frames

    def play_animation(
        self,
        board: Board,
        from_sq: Coord,
        to_sq: Coord,
        renderer: BoardRenderer,
        print_frame=None,
    ) -> None:
        """Play the move animation, printing each frame.

        Args:
            board: Current board state.
            from_sq: Source square.
            to_sq: Destination square.
            renderer: Board renderer.
            print_frame: Optional callback(frame: str) -> None for custom output.
                         Defaults to printing to stdout.
        """
        frames = self.animate_move(board, from_sq, to_sq, renderer)
        for frame in frames:
            if print_frame:
                print_frame(frame)
            else:
                print(frame)
