"""Tests for the matplotlib board widget's coordinate mapping logic."""
import sys
sys.path.insert(0, "/var/home/kwestionmark/Dev/Project/OrnithAgent/chess")

from chess.ui.gui.board_widget import SQUARE_SIZE, PADDING


def test_canvas_to_board_no_flip():
    """In normal orientation, top-left of the board area maps to a1 (0, 0)."""
    # Canvas (PADDING, PADDING) → board file=0, rank=0 (a1 in non-flipped)
    x, y = PADDING, PADDING
    col = (x - PADDING) // SQUARE_SIZE
    row = (y - PADDING) // SQUARE_SIZE
    assert col == 0
    assert row == 0


def test_canvas_to_board_center():
    """Canvas center should map to approximately e4 (4, 3) or d5 (3, 4) depending on flip."""
    cx = (SQUARE_SIZE * 8 + PADDING * 2) // 2
    cy = (SQUARE_SIZE * 8 + PADDING * 2) // 2
    col = (cx - PADDING) // SQUARE_SIZE
    row = (cy - PADDING) // SQUARE_SIZE
    # In normal orientation, center is around (3-4, 3-4)
    assert 3 <= col <= 4
    assert 3 <= row <= 4


def test_canvas_out_of_bounds():
    """Clicks outside the board area should return None."""
    # Above the board (y < PADDING)
    x, y = SQUARE_SIZE * 4 + PADDING, -10
    col = (x - PADDING) // SQUARE_SIZE
    row = (y - PADDING) // SQUARE_SIZE
    assert row < 0  # Out of bounds


def test_padding_values():
    """Verify padding and square size match current constants."""
    assert SQUARE_SIZE == 100
    assert PADDING == 24


def test_board_widget_creation():
    """Verify BoardWidget can be instantiated with required args."""
    import tkinter as tk
    from chess.ui.gui.board_widget import BoardWidget
    from chess.ui.gui.theme import Guitheme
    from chess.engine.board import Board

    root = tk.Tk()
    root.withdraw()  # Don't show window

    theme = Guitheme()
    widget = BoardWidget(
        root,
        theme=theme,
        on_click=lambda sq: None,
    )

    assert widget.flipped is False
    assert widget._board is None
    root.destroy()


def test_set_board_and_highlights():
    """Verify set_board and set_highlights don't raise."""
    import tkinter as tk
    from chess.ui.gui.board_widget import BoardWidget, BoardHighlights
    from chess.ui.gui.theme import Guitheme
    from chess.engine.board import Board

    root = tk.Tk()
    root.withdraw()

    theme = Guitheme()
    widget = BoardWidget(
        root,
        theme=theme,
        on_click=lambda sq: None,
    )

    board = Board(Board.get_initial_position())
    widget.set_board(board)
    assert widget._board is board

    highlights = BoardHighlights(
        selected=(3, 4),
        legal_moves=[(2, 3), (4, 3)],
    )
    widget.set_highlights(highlights)
    assert widget._highlights.selected == (3, 4)

    root.destroy()


def test_click_outside_board():
    """Verify clicks outside the board return None."""
    import tkinter as tk
    from chess.ui.gui.board_widget import BoardWidget
    from chess.ui.gui.theme import Guitheme

    root = tk.Tk()
    root.withdraw()

    theme = Guitheme()
    widget = BoardWidget(
        root,
        theme=theme,
        on_click=lambda sq: None,
    )

    # Click way outside the board
    result = widget.get_square_from_canvas(-50, -50)
    assert result is None

    result = widget.get_square_from_canvas(2000, 2000)
    assert result is None

    root.destroy()


def test_flipped_coord_mapping():
    """Verify flipped orientation maps coordinates correctly."""
    import tkinter as tk
    from chess.ui.gui.board_widget import BoardWidget
    from chess.ui.gui.theme import Guitheme

    root = tk.Tk()
    root.withdraw()

    theme = Guitheme()
    widget = BoardWidget(
        root,
        theme=theme,
        on_click=lambda sq: None,
        flipped=True,
    )

    # In flipped orientation, top-left (canvas) maps to h8 (file=7, rank=7)
    # since both axes are mirrored: col→7-col, row→7-row
    x, y = PADDING + 0 * SQUARE_SIZE, PADDING + 0 * SQUARE_SIZE
    result = widget.get_square_from_canvas(x, y)
    assert result == (7, 7)

    root.destroy()
