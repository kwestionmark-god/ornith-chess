"""Tests for chess.ui.game_hud."""
from chess.engine.types import Color, PieceType
from chess.ui.game_hud import GameHUD, GameInfo, CapturedPieces


def test_hud_renders_basic():
    """HUD should render a non-empty string."""
    hud = GameHUD()
    info = GameInfo()
    output = hud.render(info)
    assert isinstance(output, str)
    assert len(output) > 0


def test_hud_shows_status():
    """HUD should show the game status."""
    hud = GameHUD()
    info = GameInfo(status="In Progress")
    output = hud.render(info)
    assert "Status" in output
    assert "In Progress" in output


def test_hud_shows_check_status():
    """HUD should show CHECK! when in check."""
    hud = GameHUD()
    info = GameInfo(is_check=True)
    output = hud.render(info)
    assert "CHECK!" in output


def test_hud_shows_checkmate():
    """HUD should show CHECKMATE for checkmate."""
    hud = GameHUD()
    info = GameInfo(is_checkmate=True)
    output = hud.render(info)
    assert "CHECKMATE" in output


def test_hud_shows_stalemate():
    """HUD should show STALEMATE."""
    hud = GameHUD()
    info = GameInfo(is_stalemate=True)
    output = hud.render(info)
    assert "STALEMATE" in output


def test_hud_shows_draw():
    """HUD should show DRAW."""
    hud = GameHUD()
    info = GameInfo(is_draw=True)
    output = hud.render(info)
    assert "DRAW" in output


def test_hud_shows_turn():
    """HUD should show current turn."""
    hud = GameHUD()
    info = GameInfo(turn=Color.WHITE, move_number=5)
    output = hud.render(info)
    assert "White" in output
    assert "5" in output


def test_hud_shows_move_history():
    """HUD should show move history."""
    hud = GameHUD()
    info = GameInfo(move_history=["e4", "e5", "Nf3", "Nc6"])
    output = hud.render(info)
    assert "Moves" in output
    assert "e4" in output


def test_hud_captures_captured_pieces():
    """HUD should show captured pieces."""
    hud = GameHUD()
    captured = CapturedPieces()
    captured.add_captured(Color.WHITE, PieceType.PAWN)
    captured.add_captured(Color.BLACK, PieceType.KNIGHT)
    info = GameInfo(captured=captured)
    output = hud.render(info)
    assert "Captured" in output


def test_hud_shows_evaluation():
    """HUD should show evaluation when enabled."""
    hud = GameHUD()
    info = GameInfo(evaluation=1.5)
    output = hud.render(info)
    assert "1.5" in output


def test_hud_hides_evaluation():
    """HUD should not show evaluation when disabled."""
    hud = GameHUD(show_evaluation=False)
    info = GameInfo(evaluation=1.5)
    output = hud.render(info)
    assert "1.5" not in output


def test_hud_shows_engine_info():
    """HUD should show engine information."""
    hud = GameHUD()
    info = GameInfo(engine_name="Stockfish", engine_depth=20)
    output = hud.render(info)
    assert "Stockfish" in output
    assert "depth 20" in output


def test_hud_captured_pieces_display():
    """HUD should display captured pieces with Unicode symbols."""
    hud = GameHUD()
    captured = CapturedPieces()
    captured.add_captured(Color.WHITE, PieceType.ROOK)
    info = GameInfo(captured=captured)
    output = hud.render(info)
    # Should contain the rook symbol
    assert "\u265C" in output  # Black rook symbol


def test_hud_empty_history():
    """HUD should handle empty move history."""
    hud = GameHUD()
    info = GameInfo(move_history=[])
    output = hud.render(info)
    assert "Moves" in output
    assert "(none)" in output
