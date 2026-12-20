"""Tests for wnp_templates.template_colors."""

import pytest

import wnp_templates.template_colors

BASE_HTML: str = "<html><head></head><body></body></html>"


@pytest.mark.parametrize(
    "value",
    [
        "#ff6600",
        "rgba(0, 0, 0, 0.5)",
        "2px 2px 4px #000000",
        "'Bebas Neue', sans-serif",
        "48px",
        "var(--wnp-font-family)",
    ],
)
def test_css_value_accepted(value: str) -> None:
    """Ordinary CSS values are written into the user style block unchanged."""
    html = wnp_templates.template_colors.assemble_named_template(
        BASE_HTML, {"wnp-accent-color": value}
    )
    assert f"--wnp-accent-color: {value};" in html


@pytest.mark.parametrize(
    "value",
    [
        "</style>",
        "red<b>",
        "red; color: blue",
        "red} body {",
        "{",
        "\\3c",
        "red\ncolor: blue",
        "red\r",
        "red\t",
        "red\x00",
        "red\x7f",
    ],
)
def test_css_value_with_structural_character_rejected(value: str) -> None:
    """Input validation: a value that could leave its declaration raises ValueError."""
    with pytest.raises(ValueError, match="Invalid CSS variable value"):
        wnp_templates.template_colors.assemble_named_template(
            BASE_HTML, {"wnp-accent-color": value}
        )


@pytest.mark.parametrize("value", [12, 1.5, None, ["#fff"], {"a": "b"}])
def test_css_value_non_string_rejected(value: object) -> None:
    """Input validation: a non-string value raises ValueError."""
    with pytest.raises(ValueError, match="Invalid CSS variable value"):
        wnp_templates.template_colors.assemble_named_template(
            BASE_HTML,
            {"wnp-accent-color": value},  # type: ignore[dict-item]
        )


@pytest.mark.parametrize("name", ["not-wnp", "wnp-accent-color\n", "wnp-a b"])
def test_invalid_css_name_rejected(name: str) -> None:
    """Input validation: a name that is not exactly wnp-<word chars> raises ValueError."""
    with pytest.raises(ValueError, match="Invalid CSS variable name"):
        wnp_templates.template_colors.assemble_named_template(BASE_HTML, {name: "#fff"})
