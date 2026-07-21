"""Tests for chess.engine_ai.psqt."""


def test_psqt_dimensions():
    """All PSTs should be 8x8."""
    from chess.engine_ai.psqt import (
        PAWN_PST, KNIGHT_PST, BISHOP_PST,
        ROOK_PST, QUEEN_PST, KING_PST_MID,
    )
    for table in [PAWN_PST, KNIGHT_PST, BISHOP_PST,
                  ROOK_PST, QUEEN_PST, KING_PST_MID]:
        assert len(table) == 8
        for row in table:
            assert len(row) == 8


def test_psqt_symmetric_knight():
    """Knight PST should be symmetric (same for both colors)."""
    from chess.engine_ai.psqt import KNIGHT_PST
    for r in range(8):
        for f in range(8):
            assert KNIGHT_PST[r][f] == KNIGHT_PST[7 - r][7 - f]


def test_psqt_pawn_advancement():
    """Pawn PST should reward advancement (higher values toward center)."""
    from chess.engine_ai.psqt import PAWN_PST
    # Center pawn values should be higher than edge
    assert PAWN_PST[3][3] > PAWN_PST[0][3]
    assert PAWN_PST[4][3] > PAWN_PST[7][3]


def test_psqt_king_safety():
    """King PST should penalize exposed king positions."""
    from chess.engine_ai.psqt import KING_PST_MID
    # Center king should be penalized
    assert KING_PST_MID[4][4] < 0
    # Corner king should be penalized heavily
    assert KING_PST_MID[0][0] < KING_PST_MID[4][4]
