from pathlib import Path

import httpx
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
    return templates.TemplateResponse(request, "index.html", {})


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

    try:
        article = fetch_and_extract(payload.url)
    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="网页抓取失败。下一步：请确认链接可公开访问后重试。",
        )

    full_text = "".join(article["paragraphs"])
    sentences = split_chinese_sentences(full_text)

    return {
        "title": article["title"],
        "paragraphs": article["paragraphs"],
        "sentences": sentences,
        "chunks": to_chunks(sentences, chunk_size=2),
    }
