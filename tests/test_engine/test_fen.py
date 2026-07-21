"""Tests for chess.engine.fen."""
from chess.engine.board import Board
from chess.engine.types import Color
from chess.engine.fen import board_to_fen, fen_to_board


def test_initial_position_fen():
    """Standard starting position FEN should round-trip."""
    start_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
    board = fen_to_board(start_fen)
    result = board_to_fen(board)
    assert result == start_fen


def test_fen_with_en_passant():
    """FEN with en passant target should parse and export correctly."""
    fen = "rnbqkbnr/pp1ppppp/8/2pP4/8/8/PPP1PPPP/RNBQKBNR w KQkq c6 0 3"
    board = fen_to_board(fen)
    assert board.get_en_passant_target() == (2, 5)  # c6 = file=2, rank=5
    result = board_to_fen(board)
    assert result == fen


def test_fen_halfmove_clock():
    """Halfmove clock and fullmove number should round-trip."""
    fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 1 2"
    board = fen_to_board(fen)
    assert board._halfmove_clock == 1
    assert board._fullmove_number == 2


def test_fen_no_castling():
    """FEN with '-' castling should round-trip."""
    fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w - - 0 1"
    board = fen_to_board(fen)
    result = board_to_fen(board)
    assert result == fen


def test_fen_partial_castling():
    """FEN with only kingside castling for white."""
    fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w K - 0 1"
    board = fen_to_board(fen)
    assert board.castling_rights.king_side_white is True
    assert board.castling_rights.queen_side_white is False
    assert board.castling_rights.king_side_black is False
    assert board.castling_rights.queen_side_black is False
    result = board_to_fen(board)
    assert result == fen
