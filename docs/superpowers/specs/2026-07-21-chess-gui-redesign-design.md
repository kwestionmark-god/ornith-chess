# Chess GUI Redesign: Matplotlib Board

**Date:** 2026-07-21
**Status:** Approved

## Overview

Replace the current tkinter Canvas-based board widget with a matplotlib-based renderer embedded in tkinter. This delivers a properly checkered board with wood tones, Unicode chess pieces, and highlight overlays — all rendered in a single scalable canvas. The surrounding UI (menu, eval bar, move history, captured pieces, status bar) remains tkinter.

## Design Decisions

### Board Rendering: matplotlib Figure on FigureCanvasTkAgg

**Why matplotlib:**
- The existing board widget uses a fixed-size (800x800) tkinter Canvas, which doesn't scale to the window and produces a broken layout
- matplotlib handles text rendering (labels, pieces), patches (squares, highlights), and circles (move indicators) uniformly on one canvas
- Automatic scaling: the matplotlib figure fits its container, eliminating the sizing mismatch
- The user already uses matplotlib for other rendering; embedding in tkinter is straightforward via `FigureCanvasTkAgg`

**Why not other options:**
- Pure tkinter Canvas: same sizing problems as current implementation
- pygame-ce / moderngl: adds a second rendering pipeline; overkill for 2D chess board
- ursina: requires a separate window context, conflicts with tkinter's event loop

### Piece Assets: Unicode Symbols (v1), PNG Sprites (v2)

**v1 — Unicode:**
- Use Unicode chess symbols: ♔♕♖♗♘♙ (white) and ♚♛♜♝♞♟ (black)
- Rendered as matplotlib text with font control (size, color, positioning)
- Automatic text color derived from square brightness (fixes current `_is_light` hex bug where 5-char hex strings default to True)
- No external asset dependency; works immediately

**v2 — PNG sprites (future):**
- Load piece PNGs and render as `AxesImages` on the matplotlib axes
- Swappable without changing the board rendering pipeline
- Not in this implementation

### Layout

The layout structure remains unchanged from the current implementation:

```
┌─────────────────────────────────────────┐
│  File  Game  Help        ← menu bar     │
├──────┬──────────────────┬───────────────┤
│ Eval │                Board              │
│ Bar  │   (matplotlib figure)            │
│      │                                  │
├──────┴──────────────────┴───────────────┤
│  Move History      │  Captured Pieces   │
├─────────────────────────────────────────┤
│  Status bar                              │
└─────────────────────────────────────────┘
```

- **Window size:** 920×740 (unchanged, works correctly with the new layout)
- **Eval bar:** 50px wide, left side
- **Board:** fills remaining space between eval bar and move panel
- **Move history:** expands horizontally below the board
- **Captured pieces:** ~150px wide, right side of move panel
- **Status bar:** bottom of window

### Color Theme

- **Board squares:** Classic wood — light `#F0D9B5`, dark `#B58863`
- **Board border/background:** `#3a3a4a` (dark gray, matches UI)
- **Highlights:** Same as current theme (selected: gold `#ACA852`, last move: yellow `#CDD26A`, check: red `#FC5A5A`)
- **Legal move indicators:** Dots for empty squares, rings for capture squares
- **Text:** File labels (bottom), rank labels (left), rendered by matplotlib

## Architecture

### New Component: `BoardRenderer` (replaces `BoardWidget`)

A new module `chess/ui/gui/board_renderer_matplotlib.py` (or rename `board_widget.py`) that:

1. Creates a matplotlib `Figure` with one `Axes` for the board
2. Draws 64 squares with alternating colors
3. Draws file/rank labels at edges
4. Draws pieces as text annotations with position and color
5. Draws highlights as `Rectangle` patches and `Circle` patches
6. Handles mouse clicks by mapping canvas coordinates to board squares

### Integration with Existing Code

- The `ChessGUI` controller creates the matplotlib board renderer instead of the tkinter `BoardWidget`
- `FigureCanvasTkAgg` provides the tkinter `Canvas` widget that gets packed into the layout
- Highlight data (`BoardHighlights` dataclass) is reused — just rendered differently
- Piece data comes from `Board.get_piece()` as before
- Mouse click handling: matplotlib's `button_press_event` maps (x, y) to board coordinates, same as current `get_square_from_canvas`

### What Stays the Same

- `ChessGUIController` — game logic, move execution, engine interaction
- `EvaluationPanel`, `MovePanel`, `CapturedPanel` — existing tkinter widgets
- `StartMenu`, `PromotionDialog`, game-over dialogs
- `Theme` dataclass — same color palette
- Engine interaction (`_game_loop`, `_engine_think`, etc.)
- All game logic in `chess/engine/`

### What Changes

- Board rendering: tkinter Canvas → matplotlib Figure + Axes
- Piece rendering: canvas text items → matplotlib text annotations
- Highlight rendering: canvas rectangles/circles → matplotlib patches
- Click coordinate mapping: adapted for matplotlib figure coordinates
- Layout packing: `FigureCanvasTkAgg` widget packed into `board_frame` instead of `BoardWidget`

## Data Flow

```
ChessGUI → _render_board()
  → board_renderer.set_board(board)       # draws squares + pieces
  → board_renderer.set_highlights(h)       # draws highlight patches
  → board_renderer.draw_pieces(board)      # Unicode text on each square
  → board_renderer.draw_labels()           # file/rank labels
  → board_renderer.draw_highlights(h)      # selected, last move, check, legal moves
```

## Error Handling

- Matplotlib import fallback: if matplotlib is unavailable, fall back to current tkinter Canvas implementation
- Piece Unicode fallback: if a symbol doesn't render, show "?" with a warning
- Click coordinate clamping: handle clicks outside the board area gracefully (ignore)

## Testing Considerations

- Board rendering: verify all 64 squares alternate correctly
- Piece display: verify all 12 piece types render on correct squares with correct text color
- Highlight rendering: verify selected, last move, check, and legal move indicators appear correctly
- Click handling: verify square-to-coordinate mapping works after matplotlib coordinate conversion
- Layout: verify board fills the available space without clipping

## Future: PNG Sprite Replacement

When proper piece assets are ready:
1. Add a piece asset loader (`chess/ui/gui/piece_assets.py`)
2. Load PNG images for each piece type
3. Replace `ax.text()` calls with `ax.imshow()` or `AxesImages`
4. Update `set_board()` to render images instead of text
5. Keep Unicode as fallback for when assets aren't loaded

The matplotlib architecture makes this swap trivial — only the rendering calls change, not the board structure.
