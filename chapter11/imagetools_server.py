"""이미지 편집 MCP 서버 — Pillow 기반 도구 3개를 streamable HTTP로 노출."""
from __future__ import annotations

from pathlib import Path

from PIL import Image
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("image-tools")


def _load(path: str) -> Image.Image:
    return Image.open(Path(path).expanduser()).convert("RGB")


def _save(img: Image.Image, src_path: str, suffix: str) -> str:
    """입력 경로 옆에 변환 결과를 저장한다('<원본_stem>_<suffix>.png')."""
    src = Path(src_path).expanduser().resolve()
    out = src.with_name(f"{src.stem}_{suffix}.png")
    img.save(out)
    return str(out)


@mcp.tool()
def resize(path: str, width: int, height: int) -> dict:
    """이미지를 주어진 width/height로 리사이즈해 같은 폴더에 _resized.png로 저장한다."""
    img = _load(path).resize((width, height))
    out = _save(img, path, f"resized_{width}x{height}")
    return {"saved_path": out, "size": img.size}


@mcp.tool()
def rotate(path: str, angle: int) -> dict:
    """이미지를 angle도(반시계) 회전해 같은 폴더에 _rotated.png로 저장한다."""
    img = _load(path).rotate(angle, expand=True, fillcolor="white")
    out = _save(img, path, f"rotated_{angle}")
    return {"saved_path": out, "size": img.size}


@mcp.tool()
def grayscale(path: str) -> dict:
    """이미지를 흑백으로 변환해 같은 폴더에 _grayscale.png로 저장한다."""
    img = _load(path).convert("L")
    out = _save(img, path, "grayscale")
    return {"saved_path": out, "size": img.size, "mode": img.mode}


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
