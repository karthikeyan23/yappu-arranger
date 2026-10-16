"""FastAPI playground on port 43173."""

from __future__ import annotations

import re
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from yaappu.venpaa import parse_venpaa

app = FastAPI(title="Yaappu Acoustic Parser", version="0.1.0")

STATIC = Path(__file__).parent / "static"
SEED_SPACED = "கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக"
SAMPLE = "கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக"
_WS = re.compile(r"[\s\u200b\u200c\u200d\ufeff]+")


class ParseRequest(BaseModel):
    text: str = Field(..., min_length=1)


def strip_whitespace(text: str) -> str:
    return _WS.sub("", text)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/parse")
def parse(req: ParseRequest) -> dict:
    return parse_venpaa(strip_whitespace(req.text)).to_dict()


@app.get("/", response_class=HTMLResponse)
def playground() -> str:
    return (STATIC / "index.html").read_text(encoding="utf-8")
