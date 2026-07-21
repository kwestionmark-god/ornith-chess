"""Tests for chess.ui.board_renderer."""
from chess.engine.board import Board
from chess.engine.types import Color, Piece, PieceType
from chess.ui.board_renderer import BoardRenderer, BoardTheme, _Highlight, PLAIN_THEME


def _initial_board() -> Board:
    """Return a board set up with the starting position."""
    return Board(Board.get_initial_position())


def test_renderer_renders_initial_position():
    """Renderer should produce output for the starting position."""
    renderer = BoardRenderer()
    board = _initial_board()
    output = renderer.render(board)
    assert isinstance(output, str)
    assert len(output) > 0
    # Should contain rank labels 1-8
    for rank in range(1, 9):
        assert str(rank) in output
    # Should contain file labels a through h
    for letter in "abcdefgh":
        assert letter in output


def test_renderer_shows_pieces():
    """Renderer should display Unicode piece symbols."""
    renderer = BoardRenderer(theme=PLAIN_THEME)
    board = _initial_board()
    output = renderer.render(board)
    # Should contain at least some piece characters
    assert "\u2656" in output  # White rook
    assert "\u265C" in output  # Black rook
    assert "\u2659" in output  # White pawn
    assert "\u265F" in output  # Black pawn


def test_renderer_border():
    """Renderer should include board borders."""
    renderer = BoardRenderer()
    board = _initial_board()
    output = renderer.render(board)
    lines = output.split("\n")
    # First and last content lines should be borders
    assert lines[0].startswith("  +")
    assert lines[-2].startswith("  +")


def test_renderer_flip_board():
    """Renderer should flip the board when requested."""
    renderer = BoardRenderer()
    board = _initial_board()

    renderer.flip_board(False)
    output_normal = renderer.render(board)

    renderer.flip_board(True)
    output_flipped = renderer.render(board)

    # Outputs should differ (ranks displayed in different order)
    assert output_normal != output_flipped


def test_renderer_highlights_selected():
    """Renderer should highlight the selected square."""
    renderer = BoardRenderer()
    board = Board()
    board.set_piece(4, 0, Piece(PieceType.PAWN, Color.WHITE))

    highlights = _Highlight(selected=(4, 0))
    renderer.set_highlights(highlights)

    output = renderer.render(board)
    # Should contain the yellow highlight escape sequence
    assert "\x1b[43m" in output


def test_renderer_highlights_last_move():
    """Renderer should highlight squares of the last move."""
    renderer = BoardRenderer()
    board = Board()
    board.set_piece(4, 1, Piece(PieceType.PAWN, Color.WHITE))
    board.set_piece(4, 3, Piece(PieceType.PAWN, Color.WHITE))

    highlights = _Highlight(last_move_from=(4, 1), last_move_to=(4, 3))
    renderer.set_highlights(highlights)

    output = renderer.render(board)
    assert "\x1b[44m" in output  # Blue highlight


def test_renderer_highlights_check():
    """Renderer should highlight the king in check."""
    renderer = BoardRenderer()
    board = Board()
    board.set_piece(4, 0, Piece(PieceType.KING, Color.WHITE))

    highlights = _Highlight(in_check=(4, 0))
    renderer.set_highlights(highlights)

    output = renderer.render(board)
    assert "\x1b[41m" in output  # Red highlight


def test_renderer_highlights_legal_moves():
    """Renderer should show legal move indicators on empty squares."""
    renderer = BoardRenderer()
    board = Board()
    board.set_piece(4, 1, Piece(PieceType.PAWN, Color.WHITE))

    highlights = _Highlight(legal_moves={(4, 2), (4, 3)})
    renderer.set_highlights(highlights)

    output = renderer.render(board)
    assert "\u25cf" in output  # Bullet character for legal move dots


def test_renderer_game_over():
    """Renderer should show game over message."""
    renderer = BoardRenderer()
    board = _initial_board()
    output = renderer.render(board, game_over=True, game_result="Checkmate")
    assert "Game Over" in output
    assert "Checkmate" in output


def test_renderer_clear_highlights():
    """Renderer should clear highlights."""
    renderer = BoardRenderer()
    board = _initial_board()
    renderer.set_highlights(_Highlight(selected=(4, 0)))
    renderer.clear_highlights()
    output = renderer.render(board)
    # No highlight escape sequences should remain
    assert "\x1b[43m" not in output
    assert "\x1b[44m" not in output
    assert "\x1b[41m" not in output


def test_renderer_plain_theme():
    """PLAIN_THEME should work without ANSI codes."""
    renderer = BoardRenderer(theme=PLAIN_THEME)
    board = _initial_board()
    output = renderer.render(board)
    assert "\x1b[" not in output
    assert len(output) > 0


def test_renderer_custom_theme():
    """Renderer should accept a custom theme."""
    theme = BoardTheme(
        light_square="..",
        dark_square="##",
        border="=",
    )
    renderer = BoardRenderer(theme=theme)
    board = _initial_board()
    output = renderer.render(board)
    assert ".." in output
    assert "##" in output
    assert output.split("\n")[0].startswith("  =")


def test_renderer_board_only():
    """render_board_only should return just the grid without labels."""
    renderer = BoardRenderer(theme=PLAIN_THEME)
    board = _initial_board()
    output = renderer.render_board_only(board)
    lines = output.split("\n")
    assert len(lines) == 8
    # No rank or file labels
    assert "abcdefgh" not in output
