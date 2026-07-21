#!/usr/bin/env python3
"""Generate chess piece and board square sprites for Ornith Chess GUI."""

import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as path_effects
import numpy as np
from PIL import Image
import os

ASSETS_DIR = "/var/home/kwestionmark/Dev/Project/OrnithAgent/chess/chess/ui/gui/assets"
SIZE = 100

# ── Board Squares ──────────────────────────────────────────────────────────────

def make_square(color_hex: str, filename: str):
    """Create a solid-color square sprite."""
    fig, ax = plt.subplots(1, 1, figsize=(SIZE/100, SIZE/100), dpi=100)
    ax.set_xlim(0, SIZE)
    ax.set_ylim(0, SIZE)
    ax.set_aspect("equal")
    ax.axis("off")
    rect = patches.Rectangle((0, 0), SIZE, SIZE, facecolor=color_hex, edgecolor="none")
    ax.add_patch(rect)
    # Use bbox_inches='tight' and pad_inches=0 to avoid extra padding
    fig.savefig(os.path.join(ASSETS_DIR, filename), dpi=100, bbox_inches="tight", pad_inches=0)
    plt.close(fig)
    # Resize to exactly 100x100 if needed
    img = Image.open(os.path.join(ASSETS_DIR, filename))
    if img.size != (SIZE, SIZE):
        img = img.resize((SIZE, SIZE), Image.LANCZOS)
        img.save(os.path.join(ASSETS_DIR, filename))
    print(f"  Created: {filename}")

print("Generating board squares...")
make_square("#F0D9B5", "light_square.png")
make_square("#B58863", "dark_square.png")

# ── Chess Pieces ───────────────────────────────────────────────────────────────

# Unicode symbols and their filenames
PIECES = {
    "white": {
        "king":   "♔",
        "queen":  "♕",
        "rook":   "♖",
        "bishop": "♗",
        "knight": "♘",
        "pawn":   "♙",
    },
    "black": {
        "king":   "♚",
        "queen":  "♛",
        "rook":   "♜",
        "bishop": "♝",
        "knight": "♞",
        "pawn":   "♟",
    },
}

# Try to find a font that renders chess symbols well
FONTS_TO_TRY = [
    "DejaVu Sans",
    "Liberation Sans",
    "Arial",
    "Noto Sans",
    "FreeSans",
    "Wingdings",
]

def find_chess_font():
    """Find the best font for chess symbols."""
    import matplotlib.font_manager as fm
    available = [f.fname for f in fm.fontManager.ttflist]
    for font_name in FONTS_TO_TRY:
        for f in fm.fontManager.ttflist:
            if f.name == font_name:
                return font_name
    # Fall back to first available
    for f in fm.fontManager.ttflist:
        if f.name == "DejaVu Sans":
            return f.name
    return None

def make_piece(symbol: str, fill_color: str, outline_color: str, filename: str):
    """Render a chess symbol as a PNG sprite with given fill/outline colors."""
    fig, ax = plt.subplots(1, 1, figsize=(SIZE/100, SIZE/100), dpi=100)
    ax.set_xlim(0, SIZE)
    ax.set_ylim(0, SIZE)
    ax.set_aspect("equal")
    ax.axis("off")

    # Determine background color (contrast with fill)
    if fill_color == "#FFFFFF":
        bg_color = "#FFFFFF"
    elif fill_color == "#000000":
        bg_color = "#FFFFFF"
    else:
        bg_color = "#FFFFFF"

    # Create axes with background
    ax.set_facecolor(bg_color)
    fig.patch.set_facecolor(bg_color)

    font_name = find_chess_font()
    print(f"  Using font: {font_name}")

    # Draw the symbol with stroke to create outline effect
    # For white pieces: black outline + white fill
    # For black pieces: black outline + black fill
    # We achieve this by drawing with a thick black stroke (outline) and then
    # drawing the same text with the fill color on top, slightly smaller.

    # Draw with black outline using path_effects
    outline_effect = [
        path_effects.withStroke(linewidth=3, foreground=outline_color),
        path_effects.Normal(),
    ]
    ax.text(
        SIZE / 2, SIZE / 2,
        symbol,
        fontsize=65,
        fontfamily=font_name,
        color=fill_color,
        ha="center",
        va="center",
        path_effects=outline_effect,
    )

    fig.savefig(os.path.join(ASSETS_DIR, filename), dpi=100, bbox_inches="tight", pad_inches=0)
    plt.close(fig)
    # Resize to exactly 100x100 if needed
    img = Image.open(os.path.join(ASSETS_DIR, filename))
    if img.size != (SIZE, SIZE):
        img = img.resize((SIZE, SIZE), Image.LANCZOS)
        img.save(os.path.join(ASSETS_DIR, filename))
    print(f"  Created: {filename}")

print("\nGenerating chess pieces...")
for color, pieces in PIECES.items():
    for piece_type, symbol in pieces.items():
        fill = "#FFFFFF" if color == "white" else "#000000"
        outline = "#000000"  # always black outline
        filename = f"{color}_{piece_type}.png"
        make_piece(symbol, fill, outline, filename)

print("\nDone!")
