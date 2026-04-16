from pathlib import Path

import pytest

from adhd_reader.extractor import extract_article_from_html, validate_url


def test_extract_article_from_html_prefers_article_tag():
    html = Path("tests/fixtures/sample-article.html").read_text(encoding="utf-8")
    article = extract_article_from_html(html)
    assert article["title"] == "专注阅读练习"
    assert article["paragraphs"] == ["第一段内容。", "第二段内容。"]


def test_validate_url_rejects_non_http_scheme():
    with pytest.raises(ValueError, match="URL must start with http:// or https://"):
        validate_url("ftp://example.com/a")
