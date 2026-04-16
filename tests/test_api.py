from fastapi.testclient import TestClient

from adhd_reader import app as app_module
from adhd_reader.app import app


def test_health_check():
    client = TestClient(app)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index_page_served():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert "ADHD 中文网页阅读器" in response.text


def test_read_api_rejects_invalid_url_with_actionable_message():
    client = TestClient(app)
    response = client.post("/api/read", json={"url": "ftp://bad"})
    assert response.status_code == 400
    assert response.json()["detail"] == "无效链接。下一步：请粘贴以 http:// 或 https:// 开头的公开网页链接。"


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
