"""Tests for chess.ui.evaluation_bar."""
from chess.ui.evaluation_bar import EvaluationBar, EvaluationBarTheme, PLAIN_EVALUATION_THEME


def test_bar_renders_positive_evaluation():
    """Evaluation bar should show white advantage for positive score."""
    bar = EvaluationBar(theme=PLAIN_EVALUATION_THEME)
    output = bar.render(2.5)
    lines = output.split("\n")
    # Should have height rows + score line
    assert len(lines) >= 19
    # Should contain the score display
    assert "2.5" in output


def test_bar_renders_negative_evaluation():
    """Evaluation bar should show black advantage for negative score."""
    bar = EvaluationBar(theme=PLAIN_EVALUATION_THEME)
    output = bar.render(-1.5)
    lines = output.split("\n")
    # Should have height rows + score line
    assert len(lines) >= 19
    # Should contain the score display
    assert "1.5" in output


def test_bar_renders_zero_evaluation():
    """Evaluation bar should show equal for zero score."""
    bar = EvaluationBar(theme=PLAIN_EVALUATION_THEME)
    output = bar.render(0.0)
    lines = output.split("\n")
    assert len(lines) >= 19
    assert "0.0" in output


def test_bar_height():
    """Evaluation bar should have the configured height."""
    theme = EvaluationBarTheme(height=10)
    bar = EvaluationBar(theme=theme)
    output = bar.render(0.0)
    lines = output.split("\n")
    # 10 rows + score line
    assert len(lines) >= 11


def test_bar_clamps_evaluation():
    """Evaluation bar should clamp extreme values."""
    bar = EvaluationBar(theme=PLAIN_EVALUATION_THEME)
    output = bar.render(100.0)
    lines = output.split("\n")
    # Should still render without error
    assert len(lines) >= 19
    output = bar.render(-100.0)
    assert len(output.split("\n")) >= 19


def test_bar_compact_render():
    """Compact render should return a single line."""
    bar = EvaluationBar(theme=PLAIN_EVALUATION_THEME)
    output = bar.render_compact(1.5)
    assert isinstance(output, str)
    assert "1.5" in output


def test_bar_compact_negative():
    """Compact render should handle negative evaluations."""
    bar = EvaluationBar(theme=PLAIN_EVALUATION_THEME)
    output = bar.render_compact(-2.0)
    assert "2.0" in output


def test_bar_compact_zero():
    """Compact render should handle zero evaluation."""
    bar = EvaluationBar(theme=PLAIN_EVALUATION_THEME)
    output = bar.render_compact(0.0)
    assert "0.0" in output


def test_bar_visual_row_conversion():
    """evaluation_to_visual_row should convert correctly."""
    theme = EvaluationBarTheme(height=18)
    bar = EvaluationBar(theme=theme)
    # Positive evaluation should map to a row above the middle
    row = bar.evaluation_to_visual_row(3.0)
    assert row < 9  # Middle is at row 9
    # Negative evaluation should map to a row below the middle
    row = bar.evaluation_to_visual_row(-3.0)
    assert row > 9
    # Zero should map to the middle
    row = bar.evaluation_to_visual_row(0.0)
    assert row == 9


def test_bar_visual_row_clamping():
    """evaluation_to_visual_row should clamp extreme values."""
    theme = EvaluationBarTheme(height=18)
    bar = EvaluationBar(theme=theme)
    # Very large positive should clamp to top
    row = bar.evaluation_to_visual_row(100.0)
    assert row == 0
    # Very large negative should clamp to bottom
    row = bar.evaluation_to_visual_row(-100.0)
    assert row == 17


def test_bar_no_score_display():
    """Evaluation bar should not show score when disabled."""
    bar = EvaluationBar(theme=PLAIN_EVALUATION_THEME)
    output = bar.render(2.5, show_score=False)
    assert "2.5" not in output


def test_bar_custom_labels():
    """Evaluation bar should use custom labels."""
    bar = EvaluationBar(theme=PLAIN_EVALUATION_THEME)
    output = bar.render(2.5, label_white="White", label_black="Black")
    assert "White" in output
    assert "Black" in output
