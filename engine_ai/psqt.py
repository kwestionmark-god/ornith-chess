"""Piece-square tables for positional evaluation.

Tables are indexed by `[rank][file]` (rank 0 = rank 1, file 0 = file a).
Values are symmetric for both colors — the black table is the white
table flipped vertically.
"""
from __future__ import annotations

# Pawn PST — pawns want to advance and control the center
PAWN_PST: list[list[int]] = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [5,  5, 10, 25, 25, 10,  5,  5],
    [0,  0,  0, 20, 20,  0,  0,  0],
    [5, -5,-10,  0,  0,-10, -5,  5],
    [5, 10, 10,-20,-20, 10, 10,  5],
    [0,  0,  0,  0,  0,  0,  0,  0],
]

# Knight PST — knights prefer center squares (symmetric)
KNIGHT_PST: list[list[int]] = [
    [-50,-40,-30,-30,-30,-30,-40,-50],
    [-40,-20, -5, -5, -5, -5,-20,-40],
    [-30, -5,  5, 10, 10,  5, -5,-30],
    [-30, -5, 10, 15, 15, 10, -5,-30],
    [-30, -5, 10, 15, 15, 10, -5,-30],
    [-30, -5,  5, 10, 10,  5, -5,-30],
    [-40,-20, -5, -5, -5, -5,-20,-40],
    [-50,-40,-30,-30,-30,-30,-40,-50],
]

# Bishop PST — bishops prefer open diagonals
BISHOP_PST: list[list[int]] = [
    [-20,-10,-10,-10,-10,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5, 10, 10,  5,  0,-10],
    [-10,  5,  5, 10, 10,  5,  5,-10],
    [-10,  0, 10, 10, 10, 10,  0,-10],
    [-10,  5, 10, 10, 10, 10,  5,-10],
    [-10,  0, 10,  5,  5, 10,  0,-10],
    [-20,-10,-10,-10,-10,-10,-10,-20],
]

# Rook PST — rooks prefer open files and 7th/2nd rank
ROOK_PST: list[list[int]] = [
    [0,  0,  0,  0,  0,  0,  0,  0],
    [5, 10, 10, 10, 10, 10, 10,  5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [0,  0,  0,  5,  5,  0,  0,  0],
]

# Queen PST — queens prefer center and active positions
QUEEN_PST: list[list[int]] = [
    [-20,-10,-10, -5, -5,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5,  5,  5,  5,  0,-10],
    [-5,  0,  5,  5,  5,  5,  0, -5],
    [0,  0,  5,  5,  5,  5,  0, -5],
    [-10,  5,  5,  5,  5,  5,  0,-10],
    [-10,  0,  5,  0,  0,  0,  0,-10],
    [-20,-10,-10, -5, -5,-10,-10,-20],
]

# King PST — king wants to be safe in corners early, active late
# Center squares are penalized (exposed to attacks), corners reward safety
KING_PST_MID: list[list[int]] = [
    [-50,-40,-40,-50,-50,-40,-40,-50],
    [-40,-30,-30,-40,-40,-30,-30,-40],
    [-40,-30,-30,-40,-40,-30,-30,-40],
    [-40,-30,-30,-40,-40,-30,-30,-40],
    [-30,-20,-20,-30,-30,-20,-20,-30],
    [-20,-10,-10,-20,-20,-10,-10,-20],
    [10, 20, 10,  0,  0, 10, 20, 10],
    [20, 30, 10,  0,  0, 10, 30, 20],
]
