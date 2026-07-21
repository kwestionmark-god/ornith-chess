"""Stockfish chess engine integration via UCI protocol."""
from __future__ import annotations

import os
import select
import subprocess
import threading
import time
from dataclasses import dataclass
from typing import Optional

from chess.engine.board import Board
from chess.engine.types import Color
from chess.engine.fen import board_to_fen


@dataclass
class StockfishMoveResult:
    """Result from Stockfish search."""
    best_move: tuple[tuple[int, int], tuple[int, int]]
    score: float
    depth: int
    is_checkmate: bool


class StockfishEngine:
    """Wrapper around Stockfish chess engine via UCI protocol."""

    def __init__(self, stockfish_path: str = "stockfish",
                 skill_level: int = 10) -> None:
        """Initialize Stockfish engine.

        Args:
            stockfish_path: Path to stockfish binary.
            skill_level: Stockfish skill level (0-20).
        """
        self.stockfish_path = stockfish_path
        self.skill_level = skill_level
        self.process: Optional[subprocess.Popen] = None
        self._lock = threading.Lock()
        self._ready = False
        self._init_engine()

    def _init_engine(self) -> None:
        """Initialize Stockfish subprocess with UCI protocol."""
        self.process = subprocess.Popen(
            [self.stockfish_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        # Send UCI command to enter UCI mode
        self._send_command("uci")
        time.sleep(0.5)
        self._clear_buffer()

        # Set skill level
        self._send_command(
            f"setoption name Skill Level value {self.skill_level}"
        )
        time.sleep(0.3)
        self._clear_buffer()

        # Enable UCI mode features
        self._send_command("ucinewgame")
        time.sleep(0.3)
        self._clear_buffer()

        self._ready = True

    def _send_command(self, command: str) -> None:
        """Send command to Stockfish stdin."""
        if self.process and self.process.stdin:
            self.process.stdin.write((command + "\n").encode())
            self.process.stdin.flush()

    def _read_lines(self, timeout: float = 0.0) -> list[str]:
        """Read lines from Stockfish stdout using select + os.read.

        Bypasses Python's BufferedReader.readline() which blocks on partial
        lines. Uses select() to wait for data, then os.read() to read raw bytes.

        Args:
            timeout: Max seconds to wait for data (0 = non-blocking).

        Returns:
            List of stripped output lines.
        """
        if not self.process or not self.process.stdout:
            return []

        end = time.time() + timeout
        chunks = []

        while time.time() < end:
            ready, _, _ = select.select(
                [self.process.stdout], [], [],
                min(0.1, max(0.0, end - time.time())),
            )
            if not ready:
                if timeout <= 0:
                    break
                continue

            try:
                chunk = os.read(self.process.stdout.fileno(), 4096)
            except (OSError, ValueError):
                break

            if not chunk:
                break  # EOF

            chunks.append(chunk)

        raw = b"".join(chunks).decode("utf-8", errors="replace")
        lines = [l.strip() for l in raw.split("\n") if l.strip()]
        return lines

    def _clear_buffer(self, timeout: float = 0.5) -> None:
        """Drain any pending output from stdout."""
        self._read_lines(timeout=timeout)

    def _read_until_bestmove(self, timeout: float = 15.0) -> list[str]:
        """Read all output until a bestmove line appears or timeout."""
        start = time.time()
        all_lines: list[str] = []

        while time.time() - start < timeout:
            lines = self._read_lines(timeout=0.2)
            all_lines.extend(lines)
            for line in lines:
                if line.startswith("bestmove"):
                    return all_lines
        return all_lines

    def _parse_move(
        self, move_str: str
    ) -> tuple[tuple[int, int], tuple[int, int]]:
        """Parse Stockfish move string (e.g., 'e2e4') to coordinates.

        Handles standard moves like 'e2e4' and promotion moves like 'e7e8q'.
        Also handles full lines like 'bestmove e2e4 ponder e7e5'.
        """
        # Handle full "bestmove" line format
        if move_str.startswith("bestmove"):
            parts = move_str.split()
            if len(parts) < 2:
                raise ValueError(f"Invalid bestmove line: {move_str}")
            move_str = parts[1]

        if len(move_str) < 4:
            raise ValueError(f"Invalid move format: {move_str}")

        def _alg_to_coord(alg: str) -> tuple[int, int]:
            """Convert algebraic notation to (file, rank) coordinates."""
            file_idx = ord(alg[0]) - ord("a")  # 'a' -> 0, 'h' -> 7
            rank_idx = int(alg[1]) - 1          # '1' -> 0, '8' -> 7
            return (file_idx, rank_idx)

        from_alg = move_str[0:2]
        to_alg = move_str[2:4]
        from_sq = _alg_to_coord(from_alg)
        to_sq = _alg_to_coord(to_alg)
        return (from_sq, to_sq)

    def get_best_move(
        self,
        board: Board,
        ai_color: Color,
        depth: int = 15,
        time_limit: Optional[float] = None,
    ) -> StockfishMoveResult:
        """Get best move from Stockfish.

        Args:
            board: Current board state.
            ai_color: AI's color (the side to search for).
            depth: Search depth.
            time_limit: Optional time limit in seconds (overrides depth).

        Returns:
            StockfishMoveResult with best move found.
        """
        if not self._ready or not self.process:
            raise RuntimeError("Stockfish engine not initialized")

        with self._lock:
            # Convert board to FEN
            fen = board_to_fen(board, active_color=ai_color)

            # Try standard search first
            result = self._try_search(fen, depth, time_limit)

            # Fallback: if Stockfish crashed or returned no move, use perft
            if result is None:
                result = self._try_perft_fallback(fen, ai_color)

            if result is None:
                raise RuntimeError("Stockfish failed to find a best move")

            return result

    def _try_search(
        self,
        fen: str,
        depth: int,
        time_limit: Optional[float],
    ) -> Optional[StockfishMoveResult]:
        """Try standard UCI search (go depth/movetime). Returns None if Stockfish
        crashes or returns no bestmove (e.g. SIGSEGV on certain positions)."""
        self._send_command(f"position fen {fen}")
        time.sleep(0.2)

        if time_limit:
            movetime_ms = int(time_limit * 1000)
            self._send_command(f"go movetime {movetime_ms}")
        else:
            self._send_command(f"go depth {depth}")

        # Read ALL output until bestmove (with timeout)
        all_lines = self._read_until_bestmove(timeout=15.0)

        # Check if Stockfish crashed (segfault = exit code -11)
        if self.process.poll() is not None and self.process.poll() != 0:
            # Process exited abnormally - likely crashed on this position
            return None

        # Find bestmove
        best_move_str = ""
        score_lines = []
        for line in all_lines:
            if line.startswith("bestmove"):
                best_move_str = line
            elif line.startswith("info") and "score" in line:
                score_lines.append(line)

        if not best_move_str:
            # Fallback: extract best move from last info line's PV
            if score_lines:
                last_info = score_lines[-1]
                if " pv " in last_info:
                    pv_part = last_info.split(" pv ")[1].split()[0]
                    best_move_str = f"bestmove {pv_part}"
                else:
                    return None
            else:
                return None

        best_move = self._parse_move(best_move_str)

        # Parse score from the last info line
        score = 0.0
        is_checkmate = False
        current_depth = 0

        if score_lines:
            score, is_checkmate, current_depth = self._parse_score(
                score_lines[-1], current_depth
            )

        return StockfishMoveResult(
            best_move=best_move,
            score=score,
            depth=current_depth,
            is_checkmate=is_checkmate,
        )

    def _try_perft_fallback(
        self, fen: str, ai_color: Color
    ) -> Optional[StockfishMoveResult]:
        """Fallback: use perft to get legal moves if standard search fails.
        Picks the first legal move (a reasonable heuristic for simple positions)."""
        self._send_command(f"position fen {fen}")
        time.sleep(0.2)
        self._send_command("go perft 1")

        all_lines = self._read_until_bestmove(timeout=10.0)

        if self.process.poll() is not None and self.process.poll() != 0:
            return None

        # Parse perft output: lines like "e2e4: 48"
        legal_moves = []
        for line in all_lines:
            if ":" in line and not line.startswith("info"):
                parts = line.split(":")
                if len(parts) == 2:
                    move_str = parts[0].strip()
                    if len(move_str) >= 4:
                        try:
                            coord = self._parse_move(move_str)
                            legal_moves.append(coord)
                        except ValueError:
                            pass

        if legal_moves:
            # Pick the first legal move as a reasonable fallback
            return StockfishMoveResult(
                best_move=legal_moves[0],
                score=0.0,
                depth=0,
                is_checkmate=False,
            )

        return None

    def _parse_score(
        self, line: str, default_depth: int
    ) -> tuple[float, bool, int]:
        """Parse score from info line.

        Returns:
            Tuple of (score, is_checkmate, depth).
        """
        score = 0.0
        is_checkmate = False
        depth = default_depth

        # Parse depth
        if "depth" in line:
            try:
                depth_part = line.split("depth")[1].split()[0]
                depth = int(depth_part)
            except (ValueError, IndexError):
                pass

        # Parse score
        if "score cp" in line:
            try:
                idx = line.index("score cp")
                score_str = line[idx + 9:].split()[0]
                score = float(score_str)
            except (ValueError, IndexError):
                pass
        elif "score mate" in line:
            is_checkmate = True
            try:
                idx = line.index("score mate")
                mate_str = line[idx + 10:].split()[0]
                score = -100000 if int(mate_str) < 0 else 100000
            except (ValueError, IndexError):
                pass

        return score, is_checkmate, depth

    def set_position(self, fen: str) -> None:
        """Set board position for Stockfish."""
        self._send_command(f"position fen {fen}")

    def go(self, depth: Optional[int] = None,
           time_limit: Optional[float] = None) -> None:
        """Start search with given parameters."""
        if time_limit:
            movetime_ms = int(time_limit * 1000)
            self._send_command(f"go movetime {movetime_ms}")
        elif depth:
            self._send_command(f"go depth {depth}")

    def stop(self) -> None:
        """Stop current search."""
        self._send_command("stop")

    def quit(self) -> None:
        """Clean up Stockfish process."""
        if self.process:
            try:
                self._send_command("quit")
            except (BrokenPipeError, OSError):
                pass  # Process already exited
            try:
                self.process.wait(timeout=2.0)
            except (subprocess.TimeoutExpired, OSError):
                try:
                    self.process.kill()
                except OSError:
                    pass
            self.process = None
            self._ready = False

    def __del__(self) -> None:
        """Cleanup on destruction."""
        try:
            self.quit()
        except Exception:
            pass
