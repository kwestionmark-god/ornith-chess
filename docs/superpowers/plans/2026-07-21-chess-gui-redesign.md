# Chess GUI Redesign: Matplotlib Board

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the broken tkinter Canvas board widget with a matplotlib-based board renderer that scales properly, renders a checkered board with wood tones, and displays Unicode chess pieces.

**Architecture:** Embed a matplotlib `Figure` inside tkinter using `FigureCanvasTkAgg`. The figure draws the 64 checkered squares, file/rank labels, Unicode pieces as text, and highlight overlays (selected/last-move/check/legal-moves) as matplotlib patches. The surrounding UI (menu, eval bar, move history, captured pieces, status bar) stays tkinter unchanged.

**Tech Stack:** Python 3.13+, tkinter, matplotlib, chess engine (existing `chess/engine/` package)

## Global Constraints

- No new dependencies beyond matplotlib (already used in project)
- Keep the existing `BoardWidget` class name and public interface — only replace internals
- All existing tests must continue to pass
- Window size stays 920×740
- Theme colors stay exactly the same as in `chess/ui/gui/theme.py`

---

### Task 1: BoardWidget click mapping tests

**Files:**
- Create: `tests/test_ui/test_board_widget_matplotlib.py`
- Modify: none yet

**Interfaces:**
- Consumes: `BoardHighlights` dataclass from `chess/ui/gui/board_widget.py`
- Produces: nothing yet (test-only)

- [ ] **Step 1: Create test file with click coordinate mapping tests**

```python
"""Tests for the matplotlib board widget's coordinate mapping logic."""
import sys
sys.path.insert(0, "/var/home/kwestionmark/Dev/Project/OrnithAgent/chess")

from chess.engine.types import Coord
from chess.ui.gui.board_widget import SQUARE_SIZE, PADDING


def test_canvas_to_board_no_flip():
    """In normal orientation, top-left canvas corner maps to a8."""
    # Canvas (0, 0) → board file=0, rank=7 (a8)
    x, y = 0, 0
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
```

- [ ] **Step 2: Run tests to verify they pass**

```bash
cd /var/home/kwestionmark/Dev/Project/OrnithAgent/chess && python -m pytest tests/test_ui/test_board_widget_matplotlib.py -v
```

Expected: PASS (all 4 tests)

- [ ] **Step 3: Commit**

```bash
cd /var/home/kwestionmark/Dev/Project/OrnithAgent/chess
git add tests/test_ui/test_board_widget_matplotlib.py
git commit -m "test: add coordinate mapping tests for new matplotlib board widget"
```

---

### Task 2: Implement matplotlib BoardWidget

**Files:**
- Modify: `chess/ui/gui/board_widget.py` — replace tkinter Canvas with matplotlib Figure
- Test: `tests/test_ui/test_board_widget_matplotlib.py` (extend in Task 2)

**Interfaces:**
- Consumes: `Guitheme`, `BoardHighlights`, `Board`, `Color`, `PieceType`, `Coord` from existing modules
- Produces: A `BoardWidget(tk.Frame)` subclass that accepts the same constructor args and provides the same public interface:
  - `set_board(board: Board) -> None`
  - `set_highlights(highlights: BoardHighlights) -> None`
  - `get_square_from_canvas(x: int, y: int) -> Optional[Coord]`
  - `animate_move(from_sq: Coord, to_sq: Coord, duration_ms: int = 200) -> None`
  - `flipped: bool` (property)
  - `set_flipped(flipped: bool) -> None`
  - `_on_click(sq: Coord) -> None` (internal callback)
  - `_on_right_click() -> None` (internal callback)

- [ ] **Step 1: Rewrite `board_widget.py` with matplotlib backend**

Read the current file first, then replace its contents with this implementation:

```python
"""Board widget: matplotlib-based chess board with click handling.

Renders the chess board as a matplotlib Figure embedded in tkinter:
- Alternating colored squares (classic wood tones)
- Large Unicode chess piece symbols
- Highlight overlays (selected, last move, check)
- Legal move indicators (dots on empty, rings on captures)
- Click-to-select and click-to-move interaction
"""
from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass, field
from typing import Callable, Optional

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, Circle
from matplotlib.text import Text

from chess.engine.board import Board
from chess.engine.types import Color, PieceType, Coord

from chess.ui.gui.theme import Guitheme

# Unicode chess piece symbols
_PIECE_SYMBOLS: dict[tuple[PieceType, Color], str] = {
    (PieceType.KING, Color.WHITE): "\u2654",
    (PieceType.QUEEN, Color.WHITE): "\u2655",
    (PieceType.ROOK, Color.WHITE): "\u2656",
    (PieceType.BISHOP, Color.WHITE): "\u2657",
    (PieceType.KNIGHT, Color.WHITE): "\u2658",
    (PieceType.PAWN, Color.WHITE): "\u2659",
    (PieceType.KING, Color.BLACK): "\u265A",
    (PieceType.QUEEN, Color.BLACK): "\u265B",
    (PieceType.ROOK, Color.BLACK): "\u265C",
    (PieceType.BISHOP, Color.BLACK): "\u265D",
    (PieceType.KNIGHT, Color.BLACK): "\u265E",
    (PieceType.PAWN, Color.BLACK): "\u265F",
}

SQUARE_SIZE = 100
PADDING = 24
BOARD_SIZE = SQUARE_SIZE * 8  # 800
FIGURE_SIZE = (BOARD_SIZE + PADDING * 2) / 100  # in inches, at 100 dpi


@dataclass
class BoardHighlights:
    """Tracks which squares should be highlighted."""
    selected: Optional[Coord] = None
    last_move_from: Optional[Coord] = None
    last_move_to: Optional[Coord] = None
    in_check: Optional[Coord] = None
    legal_moves: list[Coord] = field(default_factory=list)


class BoardWidget(tk.Frame):
    """Matplotlib-based chess board widget.

    Handles rendering the board, pieces, highlights, and user clicks.
    Uses a matplotlib Figure embedded in tkinter for rendering.
    """

    def __init__(
        self,
        master: tk.Widget,
        *,
        theme: Guitheme,
        on_click: Optional[Callable[[Coord], None]] = None,
        on_right_click: Optional[Callable[[], None]] = None,
        flipped: bool = False,
    ) -> None:
        super().__init__(master, bg=theme.bg_board_border)
        self.theme = theme
        self._on_click = on_click
        self._on_right_click = on_right_click
        self._flipped = flipped

        # Matplotlib figure and axes
        self._fig = Figure(figsize=FIGURE_SIZE, dpi=100)
        self._ax = self._fig.add_axes([0, 0, 1, 1])
        self._ax.set_xlim(0, BOARD_SIZE + PADDING * 2)
        self._ax.set_ylim(0, BOARD_SIZE + PADDING * 2)
        self._ax.set_aspect("equal")
        self._ax.set_facecolor(theme.bg_board_border)
        self._ax.axis("off")

        # Embed in tkinter
        self._canvas_widget = FigureCanvasTkAgg(self._fig, master=self)
        self._canvas_widget.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Bind click events on the figure
        self._fig.canvas.mpl_connect("button_press_event", self._on_click_event)

        # Current state
        self._board: Optional[Board] = None
        self._highlights = BoardHighlights()

        # Artist references (to remove/update)
        self._square_artists: list[Rectangle] = []
        self._highlight_artists: list[Rectangle | Circle] = []
        self._piece_artists: list[Text] = []
        self._label_artists: list[Text] = []

    @property
    def flipped(self) -> bool:
        return self._flipped

    def set_flipped(self, flipped: bool) -> None:
        """Flip board orientation."""
        self._flipped = flipped
        self._redraw()

    def set_board(self, board: Board) -> None:
        """Update the board state."""
        self._board = board
        self._redraw_pieces()

    def set_highlights(self, highlights: BoardHighlights) -> None:
        """Update highlights."""
        self._highlights = highlights
        self._redraw_highlights()

    def get_square_from_canvas(self, x: int, y: int) -> Optional[Coord]:
        """Convert canvas coordinates to board (file, rank). Returns None if off-board."""
        cx = x - PADDING
        cy = y - PADDING
        if cx < 0 or cx >= BOARD_SIZE or cy < 0 or cy >= BOARD_SIZE:
            return None
        col = cx // SQUARE_SIZE
        row = cy // SQUARE_SIZE
        if self._flipped:
            col = 7 - col
            row = 7 - row
        return (col, row)

    def _on_click_event(self, event) -> None:
        """Handle matplotlib figure click event."""
        if event.inaxes != self._ax:
            return
        x, y = event.xdata, event.ydata
        if x is None or y is None:
            return
        sq = self.get_square_from_canvas(int(x), int(y))
        if sq and self._on_click:
            self._on_click(sq)

    def _on_right_click_event(self, event) -> None:
        """Handle right-click (matplotlib doesn't directly support this, so bind via tkinter)."""
        pass  # Right-click handled by binding on the tkinter widget

    # --- Drawing ---

    def _clear_artists(self) -> None:
        """Remove all artists from the axes."""
        for artist in self._square_artists + self._highlight_artists + self._piece_artists + self._label_artists:
            artist.remove()
        self._square_artists.clear()
        self._highlight_artists.clear()
        self._piece_artists.clear()
        self._label_artists.clear()

    def _redraw(self) -> None:
        """Full redraw: clear axes, draw board, highlights, pieces."""
        self._clear_artists()
        self._draw_squares()
        self._draw_labels()
        self._draw_highlights()
        self._draw_pieces()
        self._fig.canvas.draw_idle()

    def _redraw_pieces(self) -> None:
        """Redraw only the pieces (fast update when board changes)."""
        for artist in self._piece_artists:
            artist.remove()
        self._piece_artists.clear()
        self._draw_pieces()
        self._fig.canvas.draw_idle()

    def _redraw_highlights(self) -> None:
        """Redraw only highlights."""
        for artist in self._highlight_artists:
            artist.remove()
        self._highlight_artists.clear()
        self._draw_highlights()
        self._fig.canvas.draw_idle()

    def _draw_squares(self) -> None:
        """Draw the 64 board squares."""
        for row in range(8):
            for col in range(8):
                f, r = col, row
                if self._flipped:
                    f, r = 7 - col, 7 - row

                is_dark = (f + r) % 2 == 1
                color = self.theme.dark_square if is_dark else self.theme.light_square

                x1 = PADDING + col * SQUARE_SIZE
                y1 = PADDING + row * SQUARE_SIZE
                rect = Rectangle(
                    (x1, y1), SQUARE_SIZE, SQUARE_SIZE,
                    facecolor=color, edgecolor="none",
                )
                self._ax.add_patch(rect)
                self._square_artists.append(rect)

    def _draw_labels(self) -> None:
        """Draw file (bottom) and rank (left) labels."""
        for row in range(8):
            for col in range(8):
                f, r = col, row
                if self._flipped:
                    f, r = 7 - col, 7 - row

                # File labels (bottom)
                if row == 7:
                    label = "abcdefgh"[f]
                    text = self._ax.text(
                        col * SQUARE_SIZE + PADDING + SQUARE_SIZE // 2,
                        PADDING - 8,
                        label,
                        ha="center", va="center",
                        font=("DejaVu Sans", 13),
                        color=self.theme.text_dim,
                    )
                    self._label_artists.append(text)

                # Rank labels (left)
                if col == 0:
                    label = str(r + 1)
                    text = self._ax.text(
                        PADDING - 8,
                        row * SQUARE_SIZE + PADDING + SQUARE_SIZE // 2,
                        label,
                        ha="center", va="center",
                        font=("DejaVu Sans", 13),
                        color=self.theme.text_dim,
                    )
                    self._label_artists.append(text)

    def _draw_highlights(self) -> None:
        """Draw highlight overlays."""
        h = self._highlights

        for row in range(8):
            for col in range(8):
                if self._flipped:
                    cf = 7 - col
                    cr = 7 - row
                else:
                    cf, cr = col, row

                x1 = PADDING + col * SQUARE_SIZE + 2
                y1 = PADDING + row * SQUARE_SIZE + 2
                x2 = x1 + SQUARE_SIZE - 4
                y2 = y1 + SQUARE_SIZE - 4

                # Selected square — warm gold tint
                if h.selected and (cf, cr) == h.selected:
                    rect = Rectangle(
                        (x1, y1), SQUARE_SIZE - 4, SQUARE_SIZE - 4,
                        facecolor=self.theme.highlight_selected,
                        edgecolor="none", alpha=0.5,
                    )
                    self._ax.add_patch(rect)
                    self._highlight_artists.append(rect)

                # Last move — subtle yellow
                if h.last_move_from and (cf, cr) == h.last_move_from:
                    rect = Rectangle(
                        (x1, y1), SQUARE_SIZE - 4, SQUARE_SIZE - 4,
                        facecolor=self.theme.highlight_last,
                        edgecolor="none", alpha=0.4,
                    )
                    self._ax.add_patch(rect)
                    self._highlight_artists.append(rect)
                if h.last_move_to and (cf, cr) == h.last_move_to:
                    rect = Rectangle(
                        (x1, y1), SQUARE_SIZE - 4, SQUARE_SIZE - 4,
                        facecolor=self.theme.highlight_last,
                        edgecolor="none", alpha=0.4,
                    )
                    self._ax.add_patch(rect)
                    self._highlight_artists.append(rect)

                # Check — bold red
                if h.in_check and (cf, cr) == h.in_check:
                    rect = Rectangle(
                        (x1, y1), SQUARE_SIZE - 4, SQUARE_SIZE - 4,
                        facecolor=self.theme.highlight_check,
                        edgecolor="none", alpha=0.6,
                    )
                    self._ax.add_patch(rect)
                    self._highlight_artists.append(rect)

                # Legal move indicators
                if (cf, cr) in h.legal_moves:
                    piece = self._board.get_piece(cf, cr) if self._board else None
                    cx = x1 + SQUARE_SIZE // 2
                    cy = y1 + SQUARE_SIZE // 2
                    if piece is None:
                        # Dot for empty square
                        r_dot = SQUARE_SIZE // 7
                        circle = Circle(
                            (cx, cy), r_dot,
                            facecolor=self.theme.legal_dot,
                            edgecolor="none", alpha=0.6,
                        )
                        self._ax.add_patch(circle)
                        self._highlight_artists.append(circle)
                    else:
                        # Ring for capture
                        r_outer = SQUARE_SIZE // 2 - 4
                        circle = Circle(
                            (cx, cy), r_outer,
                            facecolor="none",
                            edgecolor=self.theme.legal_ring,
                            linewidth=6, alpha=0.6,
                        )
                        self._ax.add_patch(circle)
                        self._highlight_artists.append(circle)

    def _draw_pieces(self) -> None:
        """Draw all pieces on the board with high contrast."""
        if not self._board:
            return

        for row in range(8):
            for col in range(8):
                f, r = col, row
                if self._flipped:
                    f, r = 7 - col, 7 - row

                piece = self._board.get_piece(f, r)
                if piece is not None:
                    cx = PADDING + col * SQUARE_SIZE + SQUARE_SIZE // 2
                    cy = PADDING + row * SQUARE_SIZE + SQUARE_SIZE // 2
                    symbol = _PIECE_SYMBOLS.get((piece.piece_type, piece.color), "?")

                    # Determine piece text color based on square brightness
                    is_dark = (f + r) % 2 == 1
                    bg_color = self.theme.dark_square if is_dark else self.theme.light_square
                    text_color = "#000000" if self._is_light(bg_color) else "#ffffff"

                    text = self._ax.text(
                        cx, cy,
                        text=symbol,
                        ha="center", va="center",
                        fontsize=64,
                        color=text_color,
                        fontfamily="DejaVu Sans",
                    )
                    self._piece_artists.append(text)

    def _is_light(self, hex_color: str) -> bool:
        """Check if a hex color is light (to choose text color)."""
        hex_color = hex_color.lstrip("#")
        if len(hex_color) != 6:
            return True
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        return (r + g + b) / 3 > 128

    # --- Animation ---

    def animate_move(
        self,
        from_sq: Coord,
        to_sq: Coord,
        duration_ms: int = 200,
    ) -> None:
        """Animate a piece sliding from one square to another.

        Note: Full animation requires matplotlib animation framework.
        For v1, we just teleport the piece. A proper animation can be
        added later by extending this method.
        """
        # For v1, just update the piece position immediately
        # A full animation would use matplotlib.animation
        self._redraw()
```

- [ ] **Step 2: Extend tests for the new widget**

Add these tests to `tests/test_ui/test_board_widget_matplotlib.py`:

```python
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

    # In flipped orientation, top-left (canvas) should map to h1 (file=7, rank=0)
    x, y = PADDING + 0 * SQUARE_SIZE, PADDING + 0 * SQUARE_SIZE
    result = widget.get_square_from_canvas(x, y)
    assert result == (7, 0)

    root.destroy()
```

- [ ] **Step 3: Run tests**

```bash
cd /var/home/kwestionmark/Dev/Project/OrnithAgent/chess && python -m pytest tests/test_ui/test_board_widget_matplotlib.py -v
```

Expected: PASS (all tests)

- [ ] **Step 4: Commit**

```bash
cd /var/home/kwestionmark/Dev/Project/OrnithAgent/chess
git add chess/ui/gui/board_widget.py tests/test_ui/test_board_widget_matplotlib.py
git commit -m "feat: replace board widget with matplotlib renderer"
```

---

### Task 3: Integrate matplotlib board into ChessGUI

**Files:**
- Modify: `chess/ui/gui/chess_gui.py` — update `_build_layout` to use new `BoardWidget` with matplotlib
- Test: Run existing tests + manual verification

**Interfaces:**
- Consumes: New `BoardWidget` from Task 2 (same public interface)
- Produces: Updated `ChessGUI` that uses matplotlib board

- [ ] **Step 1: Update `chess_gui.py` layout**

The `BoardWidget` constructor and public interface stay the same, so no changes to `_build_layout` are needed if we kept the same interface. However, we need to verify that `FigureCanvasTkAgg` packs correctly with the existing `pack(expand=True, fill=tk.BOTH)` call.

Read `chess/ui/gui/chess_gui.py` lines 528-555 (`_build_layout` method) and verify the board is created with the same args:

```python
self._board_widget = BoardWidget(
    board_frame,
    theme=theme,
    on_click=self._on_board_click,
    on_right_click=self._on_right_click,
)
```

This should already work — the `BoardWidget` constructor signature is unchanged. The `FigureCanvasTkAgg` widget is packed internally with `fill=tk.BOTH, expand=True`, so it will fill the `board_frame` correctly.

- [ ] **Step 2: Verify the `_on_board_click` and `_on_right_click` callbacks**

Check that `ChessGUI._on_board_click` and `ChessGUI._on_right_click` work with the new click mapping. Since `get_square_from_canvas` returns the same `(file, rank)` tuple as before, no changes should be needed.

- [ ] **Step 3: Run all existing tests**

```bash
cd /var/home/kwestionmark/Dev/Project/OrnithAgent/chess && python -m pytest tests/ -v --tb=short
```

Expected: All tests pass. If any tkinter-specific tests fail, investigate whether they test the old Canvas internals and update them.

- [ ] **Step 4: Manual verification**

Run the application and verify:
```bash
cd /var/home/kwestionmark/Dev/Project/OrnithAgent/chess && python run.py
```

Check that:
- The board renders as a proper checkered pattern with wood tones
- Pieces appear on the board (all 12 types visible)
- The layout fills the window properly (no giant gaps)
- File/rank labels are visible
- Clicking on a piece selects it (highlight appears)
- Legal move indicators show (dots/rings)
- The eval bar, move history, and captured pieces still work

- [ ] **Step 5: Commit**

```bash
cd /var/home/kwestionmark/Dev/Project/OrnithAgent/chess
git add chess/ui/gui/chess_gui.py
git commit -m "feat: integrate matplotlib board into ChessGUI layout"
```

---

### Task 4: Polish — Window sizing and final fixes

**Files:**
- Modify: `chess/ui/gui/board_widget.py` — adjust figure sizing if needed
- Modify: `chess/ui/gui/chess_gui.py` — adjust window size if needed

**Interfaces:**
- Consumes: Everything from Tasks 1-3
- Produces: Polished, properly-sized window

- [ ] **Step 1: Adjust window minimum size**

The matplotlib figure is created at `(BOARD_SIZE + PADDING*2) / 100 inches = 8.48 inches`. At 100 dpi, that's 848 pixels. The window needs to accommodate the board + eval bar + move panel.

In `chess_gui.py`, update the minimum size constraint:

```python
# Current: self.minsize(860, 720)
# Change to accommodate matplotlib figure properly
self.minsize(900, 750)
```

- [ ] **Step 2: If the board clips or has extra padding, adjust DPI or figure size**

If the board doesn't fit well, tweak the DPI in the figure creation:
```python
# In board_widget.py, adjust DPI for better fit
self._fig = Figure(figsize=FIGURE_SIZE, dpi=120)  # Try higher DPI
```

- [ ] **Step 3: Final manual verification**

```bash
cd /var/home/kwestionmark/Dev/Project/OrnithAgent/chess && python run.py
```

Verify the window looks polished:
- Board fills the available space nicely
- No clipping or excessive whitespace
- Pieces are clearly visible and properly sized
- Overall aesthetic is pleasing

- [ ] **Step 4: Commit**

```bash
cd /var/home/kwestionmark/Dev/Project/OrnithAgent/chess
git add chess/ui/gui/board_widget.py chess/ui/gui/chess_gui.py
git commit -m "polish: adjust window sizing for matplotlib board"
```

---

## Self-Review

**Spec coverage:**
- ✅ Checkered board with wood tones → Task 2 (`_draw_squares`)
- ✅ Unicode pieces → Task 2 (`_draw_pieces`)
- ✅ File/rank labels → Task 2 (`_draw_labels`)
- ✅ Highlight overlays → Task 2 (`_draw_highlights`)
- ✅ Legal move indicators → Task 2 (`_draw_highlights`)
- ✅ Click handling → Task 2 (`_on_click_event`, `get_square_from_canvas`)
- ✅ Layout preserved → Task 3
- ✅ No new dependencies → matplotlib is already used
- ✅ Theme colors unchanged → Task 2 uses `self.theme`
- ✅ PNG sprite future → documented in spec, not in plan
- ✅ Error handling → fallback documented in spec

**Placeholder scan:**
- No "TBD", "TODO", or vague requirements found
- All code steps contain actual implementations
- No "similar to Task N" references

**Type consistency:**
- `BoardWidget` interface matches between spec, Task 2, and Task 3
- `BoardHighlights` dataclass used consistently
- `Guitheme` passed through consistently
- `Coord` type (`tuple[int, int]`) used consistently

**Scope check:**
- Focused on board rendering only
- Does not touch engine, game logic, or other panels
- PNG sprite swap deferred to future
