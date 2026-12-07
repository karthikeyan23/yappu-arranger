"""FastAPI playground on port 43173."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from yaappu.venpaa import parse_venpaa

app = FastAPI(title="Yaappu Acoustic Parser", version="0.2.0")

STATIC = Path(__file__).parent / "static"
app.mount("/engine", StaticFiles(directory=STATIC / "engine"), name="engine")
SEED_SPACED = "கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக"
SAMPLE = "கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக"
_WS = re.compile(r"[\s\u200b\u200c\u200d\ufeff]+")


class ParseRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=20000)
    ignore_gaps: bool = Field(
        False, description="Treat the text as continuous: ignore spaces and newlines."
    )
    meter: Literal["venpaa", "asiriyappaa", "kalipaa", "vanjipaa"] | None = Field(
        None, description="Read the text as this paa instead of the best fit."
    )


def strip_whitespace(text: str) -> str:
    return _WS.sub("", text)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/parse")
def parse(req: ParseRequest) -> dict:
    return parse_venpaa(req.text, ignore_gaps=req.ignore_gaps, meter=req.meter).to_dict()


@app.get("/theme.css")
def theme() -> Response:
    return Response((STATIC / "theme.css").read_text(encoding="utf-8"), media_type="text/css")


@app.get("/ui.js")
def ui_js() -> Response:
    return Response((STATIC / "ui.js").read_text(encoding="utf-8"), media_type="text/javascript")


@app.get("/icons.js")
def icons_js() -> Response:
    return Response((STATIC / "icons.js").read_text(encoding="utf-8"), media_type="text/javascript")


@app.get("/urimangal", response_class=HTMLResponse)
@app.get("/urimangal.html", response_class=HTMLResponse)
def licences() -> str:
    """Licence of this app and the open-source projects it uses."""
    return (STATIC / "urimangal.html").read_text(encoding="utf-8")


@app.get("/ilakkanam", response_class=HTMLResponse)
@app.get("/ilakkanam.html", response_class=HTMLResponse)
def grammar() -> str:
    return (STATIC / "ilakkanam.html").read_text(encoding="utf-8")


@app.get("/alavi", response_class=HTMLResponse)
@app.get("/alavi.html", response_class=HTMLResponse)
def playground() -> str:
    """The analyser: paste a poem, scan it, read the result."""
    return (STATIC / "alavi.html").read_text(encoding="utf-8")


@app.get("/", response_class=HTMLResponse)
@app.get("/index.html", response_class=HTMLResponse)
def home() -> str:
    """Landing page."""
    return (STATIC / "index.html").read_text(encoding="utf-8")
