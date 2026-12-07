import pytest

import cfxmark
from cfxmark.normalize import canonicalize_cfx


@pytest.mark.parametrize("tag", ["td", "th"])
@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("a<div><div>x</div></div><div>y</div>z", "a<br/>x<br/>y<br/>z"),
        ("<div/>a<div/>b<div/>", "a<br/>b"),
        ('a<div class="content-wrapper"><p>b</p><p>c</p></div>d', "a<br/>b<br/>c<br/>d"),
        ("<div>a<br/> </div>b", "a<br/>b"),
        (" <div> lead \n<p>para</p></div> tail", "lead<br/>para<br/>tail"),
        ("<div>a<strong>b</strong>c</div>d", "a<strong>b</strong>c<br/>d"),
        ("a<div>x<!-- comment -->y</div>z", "a<br/>xy<br/>z"),
    ],
)
def test_cell_div_boundaries(tag: str, source: str, expected: str) -> None:
    def table(body: str) -> str:
        if tag == "th":
            return f"<table><tbody><tr><th>{body}</th></tr><tr><td>d</td></tr></tbody></table>"
        return f"<table><tbody><tr><th>h</th></tr><tr><{tag}>{body}</{tag}></tr></tbody></table>"

    canonical = canonicalize_cfx(table(source))
    assert canonical == canonicalize_cfx(table(expected))
    rendered = cfxmark.to_cfx(cfxmark.to_md(table(source)).markdown).xhtml
    assert canonical == canonicalize_cfx(rendered)


@pytest.mark.parametrize("attrs", ['id="keep"', 'class="other content-wrapper"', 'style="text-align:left"'])
def test_attributed_cell_div_stays_wrapped(attrs: str) -> None:
    assert "<div" in canonicalize_cfx(f"<td>a<div {attrs}>b</div>c</td>")
