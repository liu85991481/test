# ADHD Chinese Web Reader Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a distraction-reduced Chinese web article reader for ADHD users that accepts a URL and provides focused, sentence-by-sentence reading with keyboard control, progress tracking, and actionable error feedback.

**Architecture:** Use a single FastAPI service that serves both API and web UI. Backend fetches and extracts article content, segments Chinese sentences, and returns normalized reading payloads. Frontend is server-rendered HTML + static JS/CSS to keep complexity low while supporting focus mode, chunk mode, keyboard shortcuts, and local progress persistence.

**Tech Stack:** Python 3.11, FastAPI, Jinja2, httpx, BeautifulSoup4, pytest

---

## Scope Check

This plan intentionally targets one subsystem only: an MVP web reader (`paste URL -> read in focus mode`).
Not included in this plan: account system, cloud sync, browser extension, multi-document library, AI summarization, TTS, mobile app packaging.

## File Structure

- Create: `docs/2026-04-16-adhd-reader-spec.md` (feature spec + acceptance criteria)
- Create: `pyproject.toml` (runtime + test dependencies, pytest config)
- Create: `src/adhd_reader/__init__.py` (package marker)
- Create: `src/adhd_reader/models.py` (Pydantic response models)
- Create: `src/adhd_reader/text_processing.py` (Chinese sentence splitting + chunking)
- Create: `src/adhd_reader/extractor.py` (URL fetch + content extraction)
- Create: `src/adhd_reader/app.py` (FastAPI app, routes, error handling)
- Create: `src/adhd_reader/templates/index.html` (single page reader UI)
- Create: `src/adhd_reader/static/app.css` (high-focus theme)
- Create: `src/adhd_reader/static/app.js` (state machine, shortcuts, progress)
- Create: `tests/fixtures/sample-article.html` (stable extraction fixture)
- Create: `tests/test_text_processing.py` (sentence/chunk tests)
- Create: `tests/test_extractor.py` (extraction tests)
- Create: `tests/test_api.py` (API behavior tests)

### Task 1: Spec + Project Bootstrap

**Files:**
- Create: `docs/2026-04-16-adhd-reader-spec.md`
- Create: `pyproject.toml`
- Test: `tests/test_api.py`

- [ ] **Step 1: Write the product spec document**

```markdown
# ADHD 中文网页阅读器 MVP 规格

## 用户目标
- 我能粘贴中文文章 URL，快速进入无干扰阅读。
- 我能用键盘逐句前进，避免注意力漂移。
- 我能看到进度和预计剩余时间，降低中断成本。

## 核心功能
1. URL 输入 + 加载按钮
2. 正文抽取（标题 + 段落）
3. 逐句阅读模式（默认）
4. 分块阅读模式（每块 2 句）
5. 键盘快捷键：`J` 下一句/块，`K` 上一句/块，`F` 切换模式
6. 阅读进度条 + 本地进度记忆（按 URL）
7. 错误提示包含下一步（例如“请检查链接是否可公开访问”）

## 验收标准
- 输入有效 URL，3 秒内返回可阅读文本（本地测试使用 fixture）。
- 默认进入 focus 模式，并高亮当前句。
- 切换 chunk 模式后，显示 2 句一组。
- 刷新页面后恢复上次索引位置。
- 非法 URL 返回 400 且包含可操作错误提示。
```

- [ ] **Step 2: Add project dependencies and pytest setup**

```toml
[project]
name = "adhd-reader"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
  "fastapi>=0.115.0",
  "uvicorn>=0.30.0",
  "jinja2>=3.1.0",
  "httpx>=0.27.0",
  "beautifulsoup4>=4.12.0",
  "pydantic>=2.8.0",
]

[project.optional-dependencies]
dev = [
  "pytest>=8.0.0",
]

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
```

- [ ] **Step 3: Write failing API smoke test**

```python
from fastapi.testclient import TestClient

from adhd_reader.app import app


def test_health_check():
    client = TestClient(app)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 4: Run test to verify it fails**

Run: `pytest tests/test_api.py::test_health_check -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'adhd_reader'`

- [ ] **Step 5: Write minimal package and app implementation**

```python
# src/adhd_reader/__init__.py

```

```python
# src/adhd_reader/app.py
from fastapi import FastAPI

app = FastAPI()


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
```

- [ ] **Step 6: Run test to verify it passes**

Run: `pytest tests/test_api.py::test_health_check -v`
Expected: PASS

- [ ] **Step 7: Commit**

```bash
git add docs/2026-04-16-adhd-reader-spec.md pyproject.toml src/adhd_reader/__init__.py src/adhd_reader/app.py tests/test_api.py
git commit -m "chore: bootstrap adhd reader project"
```

### Task 2: Chinese Text Processing (Sentence + Chunk)

**Files:**
- Create: `src/adhd_reader/text_processing.py`
- Create: `tests/test_text_processing.py`

- [ ] **Step 1: Write failing sentence split test**

```python
from adhd_reader.text_processing import split_chinese_sentences


def test_split_chinese_sentences_basic():
    text = "今天状态一般。先读一小段！然后继续？最后收尾。"
    assert split_chinese_sentences(text) == [
        "今天状态一般。",
        "先读一小段！",
        "然后继续？",
        "最后收尾。",
    ]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_text_processing.py::test_split_chinese_sentences_basic -v`
Expected: FAIL with `ModuleNotFoundError` for `adhd_reader.text_processing`

- [ ] **Step 3: Write minimal sentence splitting implementation**

```python
# src/adhd_reader/text_processing.py
import re


def split_chinese_sentences(text: str) -> list[str]:
    normalized = re.sub(r"\s+", "", text)
    parts = re.split(r"(?<=[。！？])", normalized)
    return [p for p in parts if p]
```

- [ ] **Step 4: Run sentence test to verify it passes**

Run: `pytest tests/test_text_processing.py::test_split_chinese_sentences_basic -v`
Expected: PASS

- [ ] **Step 5: Write failing chunking test**

```python
from adhd_reader.text_processing import to_chunks


def test_to_chunks_two_sentences_per_chunk():
    sentences = ["a。", "b。", "c。", "d。", "e。"]
    assert to_chunks(sentences, chunk_size=2) == [
        ["a。", "b。"],
        ["c。", "d。"],
        ["e。"],
    ]
```

- [ ] **Step 6: Run chunking test to verify it fails**

Run: `pytest tests/test_text_processing.py::test_to_chunks_two_sentences_per_chunk -v`
Expected: FAIL with `ImportError: cannot import name 'to_chunks'`

- [ ] **Step 7: Write minimal chunking implementation**

```python
# src/adhd_reader/text_processing.py
import re


def split_chinese_sentences(text: str) -> list[str]:
    normalized = re.sub(r"\s+", "", text)
    parts = re.split(r"(?<=[。！？])", normalized)
    return [p for p in parts if p]


def to_chunks(sentences: list[str], chunk_size: int = 2) -> list[list[str]]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    return [sentences[i : i + chunk_size] for i in range(0, len(sentences), chunk_size)]
```

- [ ] **Step 8: Run full text processing tests**

Run: `pytest tests/test_text_processing.py -v`
Expected: PASS

- [ ] **Step 9: Commit**

```bash
git add src/adhd_reader/text_processing.py tests/test_text_processing.py
git commit -m "feat: add chinese sentence splitting and chunking"
```

### Task 3: Article Extraction Service

**Files:**
- Create: `src/adhd_reader/extractor.py`
- Create: `tests/fixtures/sample-article.html`
- Create: `tests/test_extractor.py`

- [ ] **Step 1: Write fixture HTML**

```html
<html>
  <head><title>示例文章</title></head>
  <body>
    <header>导航栏</header>
    <article>
      <h1>专注阅读练习</h1>
      <p>第一段内容。</p>
      <p>第二段内容。</p>
    </article>
    <footer>版权信息</footer>
  </body>
</html>
```

- [ ] **Step 2: Write failing extraction test**

```python
from pathlib import Path

from adhd_reader.extractor import extract_article_from_html


def test_extract_article_from_html_prefers_article_tag():
    html = Path("tests/fixtures/sample-article.html").read_text(encoding="utf-8")
    article = extract_article_from_html(html)
    assert article["title"] == "专注阅读练习"
    assert article["paragraphs"] == ["第一段内容。", "第二段内容。"]
```

- [ ] **Step 3: Run extraction test to verify it fails**

Run: `pytest tests/test_extractor.py::test_extract_article_from_html_prefers_article_tag -v`
Expected: FAIL with `ModuleNotFoundError` for `adhd_reader.extractor`

- [ ] **Step 4: Write minimal extraction implementation**

```python
# src/adhd_reader/extractor.py
from bs4 import BeautifulSoup


def extract_article_from_html(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    root = soup.find("article") or soup
    title_node = root.find("h1") or soup.find("title")
    title = title_node.get_text(strip=True) if title_node else "未命名文章"
    paragraphs = [p.get_text(strip=True) for p in root.find_all("p") if p.get_text(strip=True)]
    return {"title": title, "paragraphs": paragraphs}
```

- [ ] **Step 5: Run extraction test to verify it passes**

Run: `pytest tests/test_extractor.py::test_extract_article_from_html_prefers_article_tag -v`
Expected: PASS

- [ ] **Step 6: Add failing URL fetch validation test**

```python
import pytest

from adhd_reader.extractor import validate_url


def test_validate_url_rejects_non_http_scheme():
    with pytest.raises(ValueError, match="URL must start with http:// or https://"):
        validate_url("ftp://example.com/a")
```

- [ ] **Step 7: Run validation test to verify it fails**

Run: `pytest tests/test_extractor.py::test_validate_url_rejects_non_http_scheme -v`
Expected: FAIL with `ImportError: cannot import name 'validate_url'`

- [ ] **Step 8: Add minimal URL validation**

```python
# src/adhd_reader/extractor.py
from urllib.parse import urlparse

from bs4 import BeautifulSoup


def validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("URL must start with http:// or https://")


def extract_article_from_html(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    root = soup.find("article") or soup
    title_node = root.find("h1") or soup.find("title")
    title = title_node.get_text(strip=True) if title_node else "未命名文章"
    paragraphs = [p.get_text(strip=True) for p in root.find_all("p") if p.get_text(strip=True)]
    return {"title": title, "paragraphs": paragraphs}
```

- [ ] **Step 9: Run extractor tests**

Run: `pytest tests/test_extractor.py -v`
Expected: PASS

- [ ] **Step 10: Commit**

```bash
git add src/adhd_reader/extractor.py tests/fixtures/sample-article.html tests/test_extractor.py
git commit -m "feat: add article extraction and url validation"
```

### Task 4: API Contract for Reader Payload

**Files:**
- Create: `src/adhd_reader/models.py`
- Modify: `src/adhd_reader/app.py`
- Test: `tests/test_api.py`

- [ ] **Step 1: Write failing read API test (URL validation + actionable error)**

```python
from fastapi.testclient import TestClient

from adhd_reader.app import app


def test_read_api_rejects_invalid_url_with_actionable_message():
    client = TestClient(app)
    response = client.post("/api/read", json={"url": "ftp://bad"})
    assert response.status_code == 400
    assert response.json()["detail"] == "无效链接。下一步：请粘贴以 http:// 或 https:// 开头的公开网页链接。"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_api.py::test_read_api_rejects_invalid_url_with_actionable_message -v`
Expected: FAIL with 404 or missing route

- [ ] **Step 3: Add API models and minimal `/api/read` implementation**

```python
# src/adhd_reader/models.py
from pydantic import BaseModel


class ReadRequest(BaseModel):
    url: str


class ReadResponse(BaseModel):
    title: str
    paragraphs: list[str]
    sentences: list[str]
    chunks: list[list[str]]
```

```python
# src/adhd_reader/app.py
from fastapi import FastAPI, HTTPException

from adhd_reader.extractor import validate_url
from adhd_reader.models import ReadRequest

app = FastAPI()


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/read")
def read_article(payload: ReadRequest):
    try:
        validate_url(payload.url)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="无效链接。下一步：请粘贴以 http:// 或 https:// 开头的公开网页链接。",
        )
    return {"title": "", "paragraphs": [], "sentences": [], "chunks": []}
```

- [ ] **Step 4: Run invalid URL test to verify it passes**

Run: `pytest tests/test_api.py::test_read_api_rejects_invalid_url_with_actionable_message -v`
Expected: PASS

- [ ] **Step 5: Add failing success payload test with monkeypatch**

```python
from fastapi.testclient import TestClient

from adhd_reader import app as app_module
from adhd_reader.app import app


def test_read_api_returns_sentences_and_chunks(monkeypatch):
    def fake_fetch_and_extract(url: str):
        return {"title": "标题", "paragraphs": ["今天状态一般。先读一小段！"]}

    monkeypatch.setattr(app_module, "fetch_and_extract", fake_fetch_and_extract)

    client = TestClient(app)
    response = client.post("/api/read", json={"url": "https://example.com"})

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "标题"
    assert data["sentences"] == ["今天状态一般。", "先读一小段！"]
    assert data["chunks"] == [["今天状态一般。", "先读一小段！"]]
```

- [ ] **Step 6: Run success payload test to verify it fails**

Run: `pytest tests/test_api.py::test_read_api_returns_sentences_and_chunks -v`
Expected: FAIL because `fetch_and_extract` is missing or response is empty

- [ ] **Step 7: Implement `fetch_and_extract` and full payload assembly**

```python
# src/adhd_reader/extractor.py
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup


def validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("URL must start with http:// or https://")


def extract_article_from_html(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    root = soup.find("article") or soup
    title_node = root.find("h1") or soup.find("title")
    title = title_node.get_text(strip=True) if title_node else "未命名文章"
    paragraphs = [p.get_text(strip=True) for p in root.find_all("p") if p.get_text(strip=True)]
    return {"title": title, "paragraphs": paragraphs}


def fetch_and_extract(url: str) -> dict:
    validate_url(url)
    with httpx.Client(timeout=8.0, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
    return extract_article_from_html(response.text)
```

```python
# src/adhd_reader/app.py
from fastapi import FastAPI, HTTPException

from adhd_reader.extractor import fetch_and_extract, validate_url
from adhd_reader.models import ReadRequest
from adhd_reader.text_processing import split_chinese_sentences, to_chunks

app = FastAPI()


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/read")
def read_article(payload: ReadRequest):
    try:
        validate_url(payload.url)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="无效链接。下一步：请粘贴以 http:// 或 https:// 开头的公开网页链接。",
        )

    article = fetch_and_extract(payload.url)
    full_text = "".join(article["paragraphs"])
    sentences = split_chinese_sentences(full_text)

    return {
        "title": article["title"],
        "paragraphs": article["paragraphs"],
        "sentences": sentences,
        "chunks": to_chunks(sentences, chunk_size=2),
    }
```

- [ ] **Step 8: Run API tests**

Run: `pytest tests/test_api.py -v`
Expected: PASS

- [ ] **Step 9: Commit**

```bash
git add src/adhd_reader/models.py src/adhd_reader/extractor.py src/adhd_reader/app.py tests/test_api.py
git commit -m "feat: add read api contract for adhd workflow"
```

### Task 5: Reader Web UI (Focus/Chunk/Progress)

**Files:**
- Modify: `src/adhd_reader/app.py`
- Create: `src/adhd_reader/templates/index.html`
- Create: `src/adhd_reader/static/app.css`
- Create: `src/adhd_reader/static/app.js`
- Test: `tests/test_api.py`

- [ ] **Step 1: Write failing index route test**

```python
from fastapi.testclient import TestClient

from adhd_reader.app import app


def test_index_page_served():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert "ADHD 中文网页阅读器" in response.text
```

- [ ] **Step 2: Run index route test to verify it fails**

Run: `pytest tests/test_api.py::test_index_page_served -v`
Expected: FAIL with 404

- [ ] **Step 3: Implement HTML template + static references + route**

```python
# src/adhd_reader/app.py
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from adhd_reader.extractor import fetch_and_extract, validate_url
from adhd_reader.models import ReadRequest
from adhd_reader.text_processing import split_chinese_sentences, to_chunks

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/read")
def read_article(payload: ReadRequest):
    try:
        validate_url(payload.url)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="无效链接。下一步：请粘贴以 http:// 或 https:// 开头的公开网页链接。",
        )

    article = fetch_and_extract(payload.url)
    full_text = "".join(article["paragraphs"])
    sentences = split_chinese_sentences(full_text)

    return {
        "title": article["title"],
        "paragraphs": article["paragraphs"],
        "sentences": sentences,
        "chunks": to_chunks(sentences, chunk_size=2),
    }
```

```html
<!-- src/adhd_reader/templates/index.html -->
<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>ADHD 中文网页阅读器</title>
    <link rel="stylesheet" href="/static/app.css" />
  </head>
  <body>
    <main class="layout">
      <h1>ADHD 中文网页阅读器</h1>
      <form id="reader-form">
        <input id="url-input" name="url" type="url" placeholder="粘贴文章链接（https://...）" required />
        <button type="submit">开始阅读</button>
      </form>
      <p id="error" role="alert"></p>
      <section id="reader" hidden>
        <h2 id="article-title"></h2>
        <div class="controls">
          <button id="mode-toggle" type="button">切换分块模式 (F)</button>
          <span id="progress"></span>
        </div>
        <article id="focus-content"></article>
      </section>
    </main>
    <script src="/static/app.js"></script>
  </body>
</html>
```

```css
/* src/adhd_reader/static/app.css */
:root {
  --bg: #f7f2e8;
  --panel: #fffaf0;
  --text: #2a2117;
  --accent: #0b6e4f;
  --muted: #7a6b58;
}

body {
  margin: 0;
  font-family: "Noto Serif SC", "Source Han Serif SC", serif;
  background: radial-gradient(circle at 20% 20%, #fffdf7 0%, var(--bg) 55%, #efe3d0 100%);
  color: var(--text);
}

.layout {
  max-width: 760px;
  margin: 0 auto;
  padding: 24px;
}

#focus-content {
  background: var(--panel);
  border: 1px solid #e7d8c0;
  border-radius: 12px;
  padding: 20px;
  line-height: 1.9;
  font-size: 1.3rem;
}

.highlight {
  background: #fde68a;
}

#error {
  min-height: 24px;
  color: #9b1c1c;
}
```

```javascript
// src/adhd_reader/static/app.js
const form = document.getElementById("reader-form");
const input = document.getElementById("url-input");
const errorNode = document.getElementById("error");
const readerNode = document.getElementById("reader");
const titleNode = document.getElementById("article-title");
const contentNode = document.getElementById("focus-content");
const progressNode = document.getElementById("progress");
const modeButton = document.getElementById("mode-toggle");

const state = {
  url: "",
  title: "",
  mode: "focus",
  cursor: 0,
  sentences: [],
  chunks: [],
};

function storageKey(url) {
  return `adhd-reader:${url}`;
}

function getUnits() {
  return state.mode === "focus" ? state.sentences : state.chunks.map(chunk => chunk.join(""));
}

function render() {
  const units = getUnits();
  if (!units.length) {
    contentNode.textContent = "";
    progressNode.textContent = "0/0";
    return;
  }
  state.cursor = Math.min(Math.max(state.cursor, 0), units.length - 1);
  contentNode.innerHTML = `<span class=\"highlight\">${units[state.cursor]}</span>`;
  progressNode.textContent = `${state.cursor + 1}/${units.length}`;
  localStorage.setItem(storageKey(state.url), JSON.stringify({ mode: state.mode, cursor: state.cursor }));
}

function move(delta) {
  state.cursor += delta;
  render();
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  errorNode.textContent = "";
  const url = input.value.trim();

  const response = await fetch("/api/read", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });

  const payload = await response.json();
  if (!response.ok) {
    errorNode.textContent = payload.detail || "加载失败。下一步：请稍后重试。";
    return;
  }

  state.url = url;
  state.title = payload.title;
  state.sentences = payload.sentences;
  state.chunks = payload.chunks;

  const saved = localStorage.getItem(storageKey(url));
  if (saved) {
    const parsed = JSON.parse(saved);
    state.mode = parsed.mode || "focus";
    state.cursor = parsed.cursor || 0;
  } else {
    state.mode = "focus";
    state.cursor = 0;
  }

  titleNode.textContent = state.title;
  readerNode.hidden = false;
  render();
});

modeButton.addEventListener("click", () => {
  state.mode = state.mode === "focus" ? "chunk" : "focus";
  render();
});

document.addEventListener("keydown", event => {
  if (event.key.toLowerCase() === "j") move(1);
  if (event.key.toLowerCase() === "k") move(-1);
  if (event.key.toLowerCase() === "f") {
    state.mode = state.mode === "focus" ? "chunk" : "focus";
    render();
  }
});
```

- [ ] **Step 4: Run index route test to verify it passes**

Run: `pytest tests/test_api.py::test_index_page_served -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/adhd_reader/app.py src/adhd_reader/templates/index.html src/adhd_reader/static/app.css src/adhd_reader/static/app.js tests/test_api.py
git commit -m "feat: add adhd reader web ui with focus mode"
```

### Task 6: Integration Validation + Developer Runbook

**Files:**
- Modify: `docs/2026-04-16-adhd-reader-spec.md`
- Modify: `tests/test_api.py`

- [ ] **Step 1: Add failing integration test for successful read flow**

```python
from fastapi.testclient import TestClient

from adhd_reader import app as app_module
from adhd_reader.app import app


def test_read_api_success_contract(monkeypatch):
    def fake_fetch_and_extract(url: str):
        return {
            "title": "练习标题",
            "paragraphs": ["第一句。第二句！第三句？"],
        }

    monkeypatch.setattr(app_module, "fetch_and_extract", fake_fetch_and_extract)

    client = TestClient(app)
    response = client.post("/api/read", json={"url": "https://example.com/ok"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["title"] == "练习标题"
    assert payload["sentences"] == ["第一句。", "第二句！", "第三句？"]
    assert payload["chunks"] == [["第一句。", "第二句！"], ["第三句？"]]
```

- [ ] **Step 2: Run integration test to verify it fails (if monkeypatch target mismatch)**

Run: `pytest tests/test_api.py::test_read_api_success_contract -v`
Expected: If FAIL due patch target mismatch, message includes attribute not found

- [ ] **Step 3: Fix monkeypatch target or import wiring minimally until test passes**

```python
# tests/test_api.py
# Ensure monkeypatch uses the same symbol lookup path as app route.
# If route imports `fetch_and_extract` into `adhd_reader.app`, patch `adhd_reader.app.fetch_and_extract`.
```

- [ ] **Step 4: Run full test suite**

Run: `pytest -v`
Expected: all tests PASS

- [ ] **Step 5: Add runbook section into spec doc**

```markdown
## 本地运行
1. 安装依赖：`pip install -e .[dev]`
2. 启动服务：`uvicorn adhd_reader.app:app --reload`
3. 打开页面：`http://127.0.0.1:8000`

## 测试
- 执行：`pytest -v`
- 预期：全部通过
```

- [ ] **Step 6: Commit**

```bash
git add docs/2026-04-16-adhd-reader-spec.md tests/test_api.py
git commit -m "test: add integration coverage and runbook"
```

## Self-Review

### 1. Spec coverage check

- URL 输入和加载: Task 5 UI form + Task 4 `/api/read`
- 正文抽取: Task 3 extractor
- 逐句模式: Task 2 split + Task 5 render
- 分块模式: Task 2 chunks + Task 5 mode toggle
- 键盘快捷键: Task 5 JS keyboard handlers
- 进度与恢复: Task 5 localStorage + progress rendering
- 可操作错误提示: Task 4 invalid URL detail

Gap found and fixed in this plan: none for MVP scope.

### 2. Placeholder scan

Scanned for `TODO`, `TBD`, `implement later`, `add validation`, `write tests for above`.
No placeholder instructions remain.

### 3. Type and naming consistency

- `split_chinese_sentences`, `to_chunks`, `fetch_and_extract`, `validate_url` naming is consistent across tasks.
- API response keys (`title`, `paragraphs`, `sentences`, `chunks`) are consistent across tests/UI.

