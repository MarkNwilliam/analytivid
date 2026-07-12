"""
Unit Tests for Design System - Wrapping Functions and Helpers
Tests context-aware text wrapping, spacing constants, and overflow protection.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'videogen'))

import pytest
from scenes.design_system import (
    wrap_text,
    wrap_text_bullets,
    wrap_text_paragraph,
    wrap_text_title,
    wrap_text_callout,
    wrap_text_label,
    wrap_text_latex,
    SPACING,
    overflow_protect,
    pick_font,
    smart_text,
    get_tikz_color_defs,
    get_color_at,
    get_tint_at,
    THEMES,
    FONT_SIZES,
)


class TestWrapText:
    """Tests for the main wrap_text function."""

    def test_short_text_returns_single_line(self):
        """Text shorter than max_line_len should return as single line."""
        result = wrap_text("Hello world", max_line_len=55)
        assert result == ["Hello world"]
        assert len(result) == 1

    def test_empty_text(self):
        """Empty text should return empty string in list."""
        result = wrap_text("", max_line_len=55)
        assert result == [""]

    def test_text_exactly_at_limit(self):
        """Text exactly at max_line_len should return as single line."""
        text = "A" * 55
        result = wrap_text(text, max_line_len=55)
        assert result == [text]
        assert len(result) == 1

    def test_text_one_char_over_limit(self):
        """Text one char over limit should wrap."""
        text = "A" * 56
        result = wrap_text(text, max_line_len=55)
        assert len(result) >= 2
        for line in result:
            assert len(line) <= 55

    def test_sentence_break(self):
        """Should break at sentence endings."""
        text = "First sentence. Second sentence. Third sentence."
        result = wrap_text(text, max_line_len=30)
        assert len(result) >= 2
        for line in result:
            assert len(line) <= 30

    def test_comma_break(self):
        """Should break at commas."""
        text = "First part, second part, third part, fourth part"
        result = wrap_text(text, max_line_len=25)
        assert len(result) >= 2
        for line in result:
            assert len(line) <= 25

    def test_semicolon_break(self):
        """Should break at semicolons."""
        text = "First item; second item; third item"
        result = wrap_text(text, max_line_len=20)
        assert len(result) >= 2
        for line in result:
            assert len(line) <= 20

    def test_colon_break(self):
        """Should break at colons."""
        text = "Label: some long text that needs wrapping"
        result = wrap_text(text, max_line_len=20)
        assert len(result) >= 2

    def test_pipe_break(self):
        """Should break at pipes."""
        text = "Option A | Option B | Option C"
        result = wrap_text(text, max_line_len=15)
        assert len(result) >= 2

    def test_hard_break_no_natural_breaks(self):
        """Should hard break text with no natural break points."""
        text = "This is a very long sentence without any punctuation marks that would trigger natural line breaks"
        result = wrap_text(text, max_line_len=30)
        assert len(result) >= 2
        for line in result:
            assert len(line) <= 30

    def test_hard_break_at_word_boundary(self):
        """Hard break should prefer word boundaries."""
        text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 3  # 78 chars, no spaces
        result = wrap_text(text, max_line_len=25)
        # Should break into multiple lines
        assert len(result) >= 3

    def test_long_word_no_spaces(self):
        """Very long word with no spaces should hard break."""
        text = "Supercalifragilisticexpialidocious"
        result = wrap_text(text, max_line_len=10)
        assert len(result) >= 3
        for line in result:
            assert len(line) <= 10

    def test_multiple_break_points(self):
        """Should use multiple break points for very long text."""
        text = "Short. " * 20  # 140 chars
        result = wrap_text(text, max_line_len=30)
        assert len(result) >= 4
        for line in result:
            assert len(line) <= 30

    def test_whitespace_preservation(self):
        """Should handle leading/trailing whitespace."""
        text = "  Hello world  "
        result = wrap_text(text, max_line_len=55)
        assert result[0] == "Hello world"

    def test_numeric_text(self):
        """Should handle numeric text."""
        text = "12345 67890 12345 67890 12345"
        result = wrap_text(text, max_line_len=15)
        assert len(result) >= 2

    def test_special_characters(self):
        """Should handle special characters."""
        text = "Item with $100 and 50% discount"
        result = wrap_text(text, max_line_len=20)
        assert len(result) >= 2

    def test_non_string_input(self):
        """Should convert non-string input to string."""
        result = wrap_text(12345, max_line_len=5)
        assert result == ["12345"]

    def test_single_long_word(self):
        """Single word longer than max should wrap."""
        text = "A" * 100
        result = wrap_text(text, max_line_len=25)
        assert len(result) >= 4


class TestContextAwareWrapping:
    """Tests for context-specific wrapping functions."""

    def test_wrap_text_bullets_short(self):
        """Bullets should wrap short text as single line."""
        result = wrap_text_bullets("Short bullet point")
        assert result == ["Short bullet point"]

    def test_wrap_text_bullets_long(self):
        """Bullets should wrap long text at 45 chars."""
        text = "This is a longer bullet point that exceeds the default max line length"
        result = wrap_text_bullets(text)
        for line in result:
            assert len(line) <= 45

    def test_wrap_text_paragraph_short(self):
        """Paragraph should wrap short text as single line."""
        result = wrap_text_paragraph("Short paragraph")
        assert result == ["Short paragraph"]

    def test_wrap_text_paragraph_long(self):
        """Paragraph should wrap long text at 65 chars."""
        text = "This is a longer paragraph that should be wrapped at the default max line length for paragraphs which is 65 characters"
        result = wrap_text_paragraph(text)
        for line in result:
            assert len(line) <= 65

    def test_wrap_text_title_short(self):
        """Title should wrap short text as single line."""
        result = wrap_text_title("Short Title")
        assert result == ["Short Title"]

    def test_wrap_text_title_long(self):
        """Title should wrap long text at 40 chars."""
        text = "This is a very long title that exceeds the default max line length"
        result = wrap_text_title(text)
        for line in result:
            assert len(line) <= 40

    def test_wrap_text_callout_short(self):
        """Callout should wrap short text as single line."""
        result = wrap_text_callout("Short callout")
        assert result == ["Short callout"]

    def test_wrap_text_callout_long(self):
        """Callout should wrap long text at 55 chars."""
        text = "This is a longer callout text that should be wrapped at the default max line length"
        result = wrap_text_callout(text)
        for line in result:
            assert len(line) <= 55

    def test_wrap_text_label_short(self):
        """Label should wrap short text as single line."""
        result = wrap_text_label("Short")
        assert result == ["Short"]

    def test_wrap_text_label_long(self):
        """Label should wrap long text at 25 chars."""
        text = "This is a long label that should be wrapped"
        result = wrap_text_label(text)
        for line in result:
            assert len(line) <= 25


class TestWrapTextLatex:
    """Tests for LaTeX line break insertion."""

    def test_single_line(self):
        """Single line should return as-is without breaks."""
        result = wrap_text_latex("Hello world", max_line_len=55)
        assert result == "Hello world"

    def test_multiple_lines(self):
        """Multiple lines should be joined with LaTeX breaks."""
        text = "First sentence. Second sentence. Third sentence."
        result = wrap_text_latex(text, max_line_len=30)
        assert "\\\\\\" in result
        lines = result.split("\\\\\\")
        assert len(lines) >= 2


class TestSpacingConstants:
    """Tests for SPACING dictionary."""

    def test_spacing_keys_exist(self):
        """All expected spacing keys should exist."""
        expected_keys = ['xs', 'small', 'med', 'large', 'xlarge']
        for key in expected_keys:
            assert key in SPACING, f"Missing spacing key: {key}"

    def test_spacing_values_are_latex(self):
        """All spacing values should be LaTeX vspace commands."""
        for key, value in SPACING.items():
            assert value.startswith("\\vspace{"), f"Spacing {key} should start with \\vspace{{"
            assert value.endswith("}"), f"Spacing {key} should end with }}"

    def test_spacing_order(self):
        """Spacing should increase in size."""
        sizes = ['xs', 'small', 'med', 'large', 'xlarge']
        for i in range(len(sizes) - 1):
            # Extract numeric value
            val1 = float(SPACING[sizes[i]].split("{")[1].rstrip("}").rstrip("cm"))
            val2 = float(SPACING[sizes[i+1]].split("{")[1].rstrip("}").rstrip("cm"))
            assert val1 < val2, f"Spacing {sizes[i]} should be less than {sizes[i+1]}"


class TestOverflowProtect:
    """Tests for overflow protection helper."""

    def test_basic_wrapping(self):
        """Should wrap content in adjustbox."""
        content = ["\\begin{tikzpicture}", "node content", "\\end{tikzpicture}"]
        result = overflow_protect(content)
        
        assert result[0] == "\\begin{center}"
        assert result[1].startswith("\\begin{adjustbox}")
        assert result[-2] == "\\end{adjustbox}"
        assert result[-1] == "\\end{center}"

    def test_custom_dimensions(self):
        """Should use custom max width and height."""
        content = ["content"]
        result = overflow_protect(content, max_width='0.5\\textwidth', max_height='0.5\\textheight')
        
        assert 'max width=0.5\\textwidth' in result[1]
        assert 'max height=0.5\\textheight' in result[1]

    def test_empty_content(self):
        """Should handle empty content."""
        result = overflow_protect([])
        
        assert len(result) == 4
        assert result[0] == "\\begin{center}"
        assert result[-1] == "\\end{center}"

    def test_content_preserved(self):
        """Should preserve original content lines."""
        content = ["line1", "line2", "line3"]
        result = overflow_protect(content)
        
        # Content should be between begin/end adjustbox
        assert "line1" in result
        assert "line2" in result
        assert "line3" in result


class TestPickFont:
    """Tests for font size selection."""

    def test_short_text_returns_large(self):
        """Short text should return larger font."""
        font_cmd, max_chars = pick_font(10, item_count=1)
        assert "Large" in font_cmd or "large" in font_cmd

    def test_long_text_returns_small(self):
        """Long text should return smaller font."""
        font_cmd, max_chars = pick_font(500, item_count=1)
        assert "tiny" in font_cmd or "scriptsize" in font_cmd or "footnotesize" in font_cmd

    def test_many_items_returns_smaller(self):
        """More items should result in smaller font."""
        font1, _ = pick_font(50, item_count=1)
        font2, _ = pick_font(50, item_count=10)
        # font2 should be smaller or equal
        assert FONT_SIZES.index(font1) <= FONT_SIZES.index(font2)

    def test_max_chars_decreases_with_smaller_font(self):
        """Smaller fonts should allow more characters."""
        _, max_chars1 = pick_font(50, item_count=1)
        _, max_chars2 = pick_font(500, item_count=1)
        assert max_chars1 >= max_chars2


class TestSmartText:
    """Tests for smart text escaping."""

    def test_escapes_special_chars(self):
        """Should escape LaTeX special characters."""
        result = smart_text("100%", "\\normalsize", 100)
        assert "\\%" in result

    def test_escapes_dollar_sign(self):
        """Should escape dollar signs."""
        result = smart_text("$100", "\\normalsize", 100)
        assert "\\$" in result

    def test_escapes_ampersand(self):
        """Should escape ampersands."""
        result = smart_text("A & B", "\\normalsize", 100)
        assert "\\&" in result

    def test_truncates_long_text(self):
        """Should truncate text exceeding max_chars."""
        long_text = "A" * 200
        result = smart_text(long_text, "\\normalsize", 50)
        assert len(result) <= 53  # 50 + "..."

    def test_non_string_input(self):
        """Should convert non-string to string."""
        result = smart_text(12345, "\\normalsize", 100)
        assert result == "12345"

    def test_handles_backslash(self):
        """Should escape backslashes."""
        result = smart_text("path\\to\\file", "\\normalsize", 100)
        assert "textbackslash" in result


class TestThemes:
    """Tests for theme system."""

    def test_all_themes_have_required_keys(self):
        """All themes should have primary, secondary, accent, cycle."""
        required_keys = ['primary', 'secondary', 'accent', 'cycle']
        for theme_name, theme in THEMES.items():
            for key in required_keys:
                assert key in theme, f"Theme {theme_name} missing key: {key}"

    def test_cycle_colors_are_hex(self):
        """All cycle colors should be valid hex."""
        import re
        hex_pattern = re.compile(r'^[0-9a-fA-F]{6}$')
        for theme_name, theme in THEMES.items():
            for i, color in enumerate(theme['cycle']):
                assert hex_pattern.match(color), f"Theme {theme_name} cycle[{i}] invalid hex: {color}"

    def test_primary_secondary_accent_are_hex(self):
        """Primary, secondary, accent should be valid hex."""
        import re
        hex_pattern = re.compile(r'^[0-9a-fA-F]{6}$')
        for theme_name, theme in THEMES.items():
            for key in ['primary', 'secondary', 'accent']:
                assert hex_pattern.match(theme[key]), f"Theme {theme_name} {key} invalid hex: {theme[key]}"

    def test_get_tikz_color_defs(self):
        """Should return valid LaTeX color definitions."""
        defs = get_tikz_color_defs()
        assert len(defs) > 0
        for d in defs:
            assert d.startswith("\\definecolor{"), f"Invalid color def: {d}"
            assert "RGB" in d, f"Missing RGB in color def: {d}"

    def test_get_tikz_color_defs_with_index(self):
        """Should prefix color names with scene index."""
        defs = get_tikz_color_defs(index=5)
        assert len(defs) > 0
        for d in defs:
            assert "scene5" in d, f"Missing scene5 prefix in: {d}"

    def test_get_color_at(self):
        """Should return color name from cycle."""
        color = get_color_at(0)
        assert color.startswith("theme_")
        assert color[6:].isdigit()

    def test_get_color_at_wraps(self):
        """Should wrap around cycle."""
        color1 = get_color_at(0)
        color2 = get_color_at(5)  # Should wrap
        assert color1 == color2

    def test_get_tint_at(self):
        """Should return tinted color."""
        tint = get_tint_at(0, weight=50)
        assert "!" in tint
        assert "50" in tint


class TestSharedTikzStyles:
    """Tests for shared TikZ styles."""

    def test_returns_list(self):
        """Should return a list."""
        from scenes.design_system import get_shared_tikz_styles
        styles = get_shared_tikz_styles()
        assert isinstance(styles, list)

    def test_contains_tikzset(self):
        """Should contain tikzset command."""
        from scenes.design_system import get_shared_tikz_styles
        styles = get_shared_tikz_styles()
        assert any("\\tikzset" in s for s in styles)

    def test_has_premium_styles(self):
        """Should have premium_box, premium_shadow, premium_line, premium_dot."""
        from scenes.design_system import get_shared_tikz_styles
        styles = get_shared_tikz_styles()
        styles_text = " ".join(styles)
        assert "premium_box" in styles_text
        assert "premium_shadow" in styles_text
        assert "premium_line" in styles_text
        assert "premium_dot" in styles_text
