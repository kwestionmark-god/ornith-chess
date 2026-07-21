# Chess Game Design

> **Topic:** Full-featured AI chess game in pygame-ce with procedural assets

**Goal:** Build a complete, polished chess game with a custom AI engine, Stockfish fallback, procedural rendering, and polished UI.

**Architecture:** Modular Python package with clean separation between game logic, AI engine, and UI rendering. Procedural asset generation via pygame primitives with xAI Imagine as optional enhancement.

**Tech Stack:** Python 3.11+, pygame-ce, stockfish (pip), optional xAI Imagine API

---

## Module Architecture

The project is organized as a Python package `chess/` with these modules:

| Module | File(s) | Responsibility |
|---|---|---|
| Chess Logic | `chess/engine.py` | Board state, legal move generation, FEN/PGN parsing, game state detection |
| Custom AI | `chess/engine_ai/custom.py` | Minimax + alpha-beta + move ordering + iterative deepening + killer moves |
| Stockfish AI | `chess/engine_ai/stockfish.py` | Stockfish engine wrapper with fallback to custom engine |
| Board Rendering | `chess/ui/board.py` | Procedural board/piece rendering, movement animations, themes |
| HUD | `chess/ui/hud.py` | Evaluation bar, move list, game status, difficulty selector |
| Menu | `chess/ui/menu.py` | Start menu, settings, configuration persistence |

### Data Flow

```
Player Input → Event Handler → Board.move() → Game State Update
                                          ↓
                               AI Engine (custom or Stockfish)
                                          ↓
                               UI Render (board + HUD + animations)
```

---

## Module 1: Chess Logic (`chess/engine.py`)

### Board Representation
- 8x8 2D array of piece objects or `None`
- Each piece has: `color` (WHITE/BLACK enum), `piece_type` (KING/QUEEN/ROOK/BISHOP/KNIGHT/PAWN), `has_moved` (bool)
- Board coordinates: (file, rank) where file=a-h (0-7), rank=1-8 (0-7)

### Core Methods
- `__init__(self)`: Initialize starting position
- `move(self, from_sq, to_sq) -> bool`: Execute a move. Returns True on success. Updates board state and game state.
- `get_legal_moves(self, color=None) -> list[(from, to)]`: Return all legal moves for given color (or all colors). Filters out moves that leave king in check.
- `get_piece(self, sq) -> Piece|None`: Return piece at square
- `fen_to_board(self, fen) -> Board`: Parse FEN string into board state
- `board_to_fen(self) -> str`: Export current position as FEN
- `pgn_to_board(self, pgn) -> Board`: Parse PGN game into board state at final position
- `is_check(self, color) -> bool`: Check if given color's king is in check
- `is_checkmate(self, color) -> bool`: Check for checkmate
- `is_stalemate(self, color) -> bool`: Check for stalemate
- `is_insufficient_material(self) -> bool`: Check for draw by insufficient material
- `get_game_state(self) -> GameState`: Return current game state (IN_PROGRESS/CHECKMATE/STALEMATE/DRAW/INSUFFICIENT_MATERIAL)

### Move Notation
- Implement algebraic notation: "e2e4", "Nb1c3", "Rxe5", "O-O", "O-O-O", "Qd8#"
- Track move history as list of dicts: `{"from": (f,r), "to": (f,r), "notation": "e4", "piece": "P", "color": "W", "captures": None}`

### Piece-Square Tables
- Pre-computed evaluation tables for each piece type giving positional value based on square
- Tables stored as 8x8 integer arrays, indexed by (file, rank)

---

## Module 2: Custom AI Engine (`chess/engine_ai/custom.py`)

### Engine Class
```python
class CustomEngine:
    def __init__(self, depth: int = 4):
        self.depth = depth
    
    def get_best_move(self, board: Board) -> tuple[(int,int), (int,int)]:
        """Return (from_sq, to_sq) for best move at current depth."""
    
    def evaluate(self, board: Board) -> float:
        """Return evaluation score from AI's color perspective (positive = good for AI)."""
    
    def _search(self, board: Board, depth: int, alpha: float, beta: float, is_maximizing: bool) -> float:
        """Negamax with alpha-beta pruning."""
    
    def _move_ordering(self, moves: list) -> list:
        """Sort moves using MVV-LVA heuristic."""
    
    def _add_killer_moves(self, moves: list, killer_table: dict) -> list:
        """Insert killer moves for current ply into move list."""
```

### Evaluation Function
- **Material:** P=100, N=320, B=330, R=500, Q=900, K=20000
- **Piece-Square Tables:** Positional value per piece type (stored in `engine_ai/psqt.py`)
- **Mobility:** Count of legal moves per side (weighted: 2 pts per extra move)
- **King Safety:** Penalize king exposure based on nearby empty squares
- **Pawn Structure:** Bonus for connected passed pawns, penalty for isolated/doubled pawns

### Move Ordering
- **MVV-LVA:** Most Valuable Victim - Least Aggressive Attacker. Priority: queen captures first, pawn captures last.
- **Killer moves:** Track top 2 killer moves per ply depth. Insert them before MVV-LVA ordering.

### Search Enhancements
- **Iterative deepening:** Search at increasing depths, use previous results for move ordering
- **Time management:** Limit search time based on difficulty setting
- **Null move pruning:** Skip a turn if evaluation is already above beta (at depth >= 3)

### Difficulty Mapping
- Easy (depth 1-2): Basic minimax, minimal move ordering
- Medium (depth 3-4): Full engine with all heuristics
- Hard (depth 5-6): Deeper search with null move pruning
- Expert: Falls back to Stockfish

### Engine AI Module Structure
```
chess/engine_ai/
├── __init__.py          # Engine factory: choose custom or stockfish
├── custom.py            # Custom engine implementation
├── psqt.py              # Piece-square tables
└── stockfish.py         # Stockfish wrapper
```

---

## Module 3: Stockfish Integration (`chess/engine_ai/stockfish.py`)

### StockfishEngine Class
```python
class StockfishEngine:
    def __init__(self, depth: int = 15, param_path: str = None):
        """Initialize Stockfish. param_path allows customizing engine binary location."""
    
    def get_best_move(self, fen: str) -> str:
        """Return best move in UCI format (e.g., 'e2e4')."""
    
    def set_depth(self, depth: int):
        """Set search depth."""
    
    def get_evaluation(self, fen: str) -> dict:
        """Return evaluation in centipawns or 'mate' status."""
```

### Fallback Behavior
- If `stockfish` pip package is not installed or Stockfish binary not found → use CustomEngine
- Log warning on fallback
- Difficulty mapping: Easy/Medium/Hard use custom engine, Expert uses Stockfish at depth 15+

---

## Module 4: Board Rendering (`chess/ui/board.py`)

### BoardRenderer Class
```python
class BoardRenderer:
    def __init__(self, board_size: int, theme: str = "classic"):
        self.board_size = board_size
        self.theme = theme
        self.piece_size = board_size // 8
    
    def render(self, surface: Surface, board: Board, highlight_sqs: list[(int,int)],
               last_move: tuple[(int,int), (int,int)]|None = None) -> None:
        """Draw the board, pieces, highlights, and annotations."""
    
    def get_square_rect(self, file: int, rank: int) -> Rect:
        """Return the Rect for a given square."""
    
    def get_square_from_pixel(self, x: int, y: int) -> tuple[int,int]|None:
        """Convert pixel coordinates to board coordinates. Returns (file, rank) or None."""
```

### Procedural Rendering
- **Board squares:** Two-tone rectangles with optional gradient using `pygame.gfxdraw`
- **Coordinates:** File labels (a-h) and rank numbers (1-8) rendered with `pygame.font`
- **Highlight squares:** Semi-transparent overlay rectangles for selected piece and last move
- **Check indicator:** Red semi-transparent overlay on king in check

### Piece Drawing (Procedural)
Each piece drawn as composition of geometric shapes:

| Piece | Construction |
|---|---|
| Pawn | Sphere head + cone body + flat base disc |
| Knight | Angled polygon head + rectangular body + flat base (distinctive horse silhouette) |
| Bishop | Rounded top with slit (mitre shape) + cone body + flat base |
| Rook | Crenellated top (3 towers) + rectangular body + flat base |
| Queen | Crown with 5 small circles on top + cone body + flat base |
| King | Cross on top + rounded body + flat base |

- Colors: White pieces use off-white/cream fill with dark outline; Black pieces use dark gray fill with light outline
- Each piece centered in its square at `piece_size` resolution

### Themes
| Theme | Light Squares | Dark Squares |
|---|---|---|
| Classic | #F0D9B5 (cream) | #B58863 (brown) |
| Modern | #E8D4B8 (warm beige) | #7B9E7B (sage green) |
| High Contrast | #FFFFFF (white) | #000000 (black) |

### Animation System
```python
class PieceAnimation:
    def __init__(self, from_sq: (int,int), to_sq: (int,int), duration: int = 200):
        """200ms smooth linear interpolation."""
    
    def update(self, elapsed_ms: int) -> tuple[int,int]:
        """Return (x, y) pixel position for current frame."""
    
    def is_complete(self) -> bool:
        """Return True when animation finishes."""
```

---

## Module 5: HUD (`chess/ui/hud.py`)

### HUD Components

#### Evaluation Bar
- Vertical bar (40px wide, board height) on left of board
- White fills from bottom, black fills from top
- Range: -1000 to +1000 centipawns
- Current evaluation shown as number below bar

#### Move History Panel
- Scrollable list of moves on right side
- Format: "1. e4 e5 2. Nf3 Nc6" (two columns)
- Current move highlighted
- Click a move to jump to that position

#### Game Status Bar
- Above or below the board
- Displays: "White to move", "Check!", "Checkmate - White wins!", "Stalemate - Draw"
- Color-coded: white text for normal, red for check/checkmate, gray for draw

#### Difficulty Selector
- Dropdown or buttons: Easy (depth 1-2), Medium (3-4), Hard (5-6), Expert (Stockfish)
- Changes AI engine and search parameters immediately

#### Timers (optional)
- Chess clocks for both sides
- Default: 10 minutes per side (rapid)
- Configurable: 1, 3, 5, 10, 30 minutes, or unlimited

### HUD Layout
```
+-----------------------------------+
|  [Difficulty ▼]  [Settings] [New] |  ← Top bar
+-----------+---------+-------------+
| Eval Bar  |         |  Move List  |
|           | Board   |             |
|  +5.2     |         | 1. e4 e5   |
|           |         | 2. Nf3 Nc6 |
|           |         | 3. Bb5 ... |
+-----------+---------+-------------+
| Status: White to move              |  ← Bottom status bar
+-----------------------------------+
```

---

## Module 6: Menu & Settings (`chess/ui/menu.py`)

### Main Menu
- Game title: "Ornith Chess" (large, centered)
- Buttons: "New Game", "Load Game", "Settings", "How to Play", "Quit"
- Background: subtle animated pattern (e.g., slowly rotating chess piece silhouettes)

### Settings Dialog
- Engine: Custom / Stockfish (toggle)
- Difficulty: Easy / Medium / Hard / Expert
- Theme: Classic / Modern / High Contrast
- Sound: On / Off
- Time Control: Unlimited / 1min / 3min / 5min / 10min / 30min
- "Apply" / "Cancel" buttons

### Configuration Persistence
- Save to `~/.config/ornith-chess/config.json`
- Format:
```json
{
    "engine": "custom",
    "difficulty": "medium",
    "theme": "classic",
    "sound_enabled": true,
    "time_control": "unlimited",
    "window_width": 1200,
    "window_height": 800
}
```
- Load on startup, save on settings change

### PGN Loading
- File dialog to load .pgn files
- Parse and display game in move history
- Allow playing through the game move-by-move
- Export current game as PGN

---

## Sound Design

All sounds generated procedurally via `pygame.mixer.Sound` using `numpy` arrays or raw wave data:

| Event | Description | Implementation |
|---|---|---|
| Move | Soft wood-block click | Short noise burst + low sine (100ms) |
| Capture | Deeper thud | Longer noise burst + lower sine (150ms) |
| Check | Alert chime | High sine with quick decay (200ms) |
| Checkmate (win) | Victory fanfare | Ascending major chord arpeggio (500ms) |
| Checkmate (loss) | Defeat tone | Descending minor tone (400ms) |
| Draw | Neutral tone | Single mid-frequency tone (300ms) |

---

## Project Structure

```
chess/
├── pyproject.toml              # Package config, dependencies
├── README.md                   # Project documentation
├── run.py                      # Entry point
├── assets/                     # Generated assets (if any from xAI Imagine)
│   ├── pieces/
│   └── sounds/
├── chess/
│   ├── __init__.py
│   ├── engine.py               # Chess logic
│   ├── engine_ai/
│   │   ├── __init__.py
│   │   ├── custom.py           # Custom AI engine
│   │   ├── psqt.py             # Piece-square tables
│   │   └── stockfish.py        # Stockfish wrapper
│   └── ui/
│       ├── __init__.py
│       ├── board.py            # Board rendering
│       ├── hud.py              # HUD elements
│       ├── menu.py             # Menu & settings
│       └── animation.py        # Animation system
└── docs/
    └── superpowers/
        ├── specs/
        │   └── 2026-07-21-chess-game-design.md
        └── plans/
            └── 2026-07-21-chess-game-plan.md
```

## Dependencies

```toml
[project]
dependencies = [
    "pygame-ce>=3.2.0",
    "stockfish>=3.29.0",
]

[project.optional-dependencies]
imagining = []  # xAI Imagine API (if available)

[project.scripts]
ornith-chess = "run:main"
```

---

## Testing Strategy

- **Unit tests for chess engine:** Legal move generation, check/checkmate/stalemate detection, FEN round-trip, PGN parsing
- **Unit tests for AI engine:** Evaluation correctness, depth-limited search produces valid moves, move ordering improves pruning
- **Integration tests:** Full game playthrough, PGN import/export round-trip, settings persistence
- **UI tests:** Render without errors at various window sizes, animation frame timing

---

## Self-Review Checklist

1. **Placeholder scan:** No TBD/TODO markers — all features have concrete implementation details
2. **Internal consistency:** Module boundaries are clear; data flow is one-directional (logic → AI → UI)
3. **Scope check:** Full-featured scope is appropriately scoped for a single implementation plan
4. **Ambiguity check:** Engine difficulty levels, themes, sound design, and layout are all explicitly defined
