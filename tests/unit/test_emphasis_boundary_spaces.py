import pytest

import cfxmark
from cfxmark.normalize import canonicalize_cfx


@pytest.mark.parametrize("tag", ["strong", "em"])
@pytest.mark.parametrize(
    "body", ["<p>{}</p>", "<table><thead><tr><th>h</th></tr></thead><tbody><tr><td>{}</td></tr></tbody></table>"]
)
def test_emphasis_boundary_space_round_trip(tag: str, body: str) -> None:
    source = body.format(f"before<{tag}> word </{tag}>after")
    rendered = cfxmark.to_cfx(cfxmark.to_md(source).markdown).xhtml
    assert canonicalize_cfx(source) == canonicalize_cfx(rendered)
    for missing_space in [f"before<{tag}>word</{tag}> after", f"before <{tag}>word</{tag}>after"]:
        assert canonicalize_cfx(source) != canonicalize_cfx(body.format(missing_space))


def test_nested_emphasis_moves_spaces_from_inner_to_outer() -> None:
    assert canonicalize_cfx("<p>x<strong><em> y </em></strong>z</p>") == canonicalize_cfx(
        "<p>x <strong><em>y</em></strong> z</p>"
    )


@pytest.mark.parametrize(
    ("source", "moved"),
    [
        ("<pre><strong>a </strong>b</pre>", "<pre><strong>a</strong> b</pre>"),
        ('<p><em id="x">a </em>b</p>', '<p><em id="x">a</em> b</p>'),
    ],
)
def test_preformatted_and_attributed_markup_keeps_its_spacing(source: str, moved: str) -> None:
    assert canonicalize_cfx(source) != canonicalize_cfx(moved)
