"""Offline tests for linked images and inline formatting inside Markdown links."""
from __future__ import annotations

import json
import re

from test_web_panels import run


def inline(text: str) -> str:
    return run(f"inline({json.dumps(text)})", "md.js")


def test_linked_local_image_renders_img_without_placeholder_control_chars():
    out = inline("[![logo](assets/_dark_.png)](https://example.com)")
    assert not re.search(r"[\u0000-\u0003]", out)
    assert '<img class="md-img" alt="logo" data-path="assets/_dark_.png">' in out
    assert out.startswith('<a class="web-link" href="https://example.com"')
    assert out.count("<a ") == 1


def test_linked_web_image_keeps_single_anchor_and_renders_label():
    out = inline("[![badge](https://img.shields.io/badge/x-y-blue)](https://example.com)")
    assert not re.search(r"[\u0000-\u0003]", out)
    assert out.count("<a ") == 1
    assert re.sub(r"<[^>]+>", "", out) == "badge"

    empty_alt = inline("[![](https://img.shields.io/badge/x-y-blue)](https://example.com)")
    assert not re.search(r"[\u0000-\u0003]", empty_alt)
    assert empty_alt.count("<a ") == 1
    assert re.sub(r"<[^>]+>", "", empty_alt) == "https://img.shields.io/badge/x-y-blue"


def test_emphasis_and_strikethrough_render_inside_web_and_file_links():
    bold = inline("[**bold** link](https://example.com)")
    assert "<strong>bold</strong> link" in bold
    assert ">*</span>" not in bold

    italic = inline("[*italic* link](https://example.com)")
    assert "<em>italic</em> link" in italic
    assert ">*</span>" not in italic

    under_bold = inline("[__bold__ link](https://example.com)")
    assert "<strong>bold</strong> link" in under_bold

    under_italic = inline("[_italic_ link](https://example.com)")
    assert "<em>italic</em> link" in under_italic

    strike = inline("[~~old~~ link](https://example.com)")
    assert "<del>old</del> link" in strike
    assert ">~</span>" not in strike

    file_link = inline("[**bold** file](src/app.py)")
    assert '<button type="button" class="file-open"' in file_link
    assert "<strong>bold</strong> file" in file_link


def test_standalone_images_code_in_links_and_xss_escaping_remain_safe():
    assert inline("![logo](logo.png)") == '<img class="md-img" alt="logo" data-path="logo.png">'
    standalone_web = inline("![badge](https://img.shields.io/badge/x-y-blue)")
    assert standalone_web.startswith('<a class="web-link" href="https://img.shields.io/badge/x-y-blue"')

    code_link = inline("[`code`](https://example.com)")
    assert "<code>code</code>" in code_link
    assert not re.search(r"[\u0000-\u0003]", code_link)

    xss = inline("[![<img onerror=1>](https://x.test/a.png)](https://example.com)")
    assert "<img onerror" not in xss
    assert re.sub(r"<[^>]+>", "", xss) == "&lt;img onerror=1&gt;"
    assert xss.count("<a ") == 1
