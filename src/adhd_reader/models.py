from pydantic import BaseModel


class ReadRequest(BaseModel):
    url: str


class ReadResponse(BaseModel):
    title: str
    paragraphs: list[str]
    sentences: list[str]
    chunks: list[list[str]]
