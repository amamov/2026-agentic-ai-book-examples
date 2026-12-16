from __future__ import annotations

import json
import subprocess
import tempfile
import time
from pathlib import Path

from google.adk.tools.tool_context import ToolContext
from gtts import gTTS

from .schemas import PlanSchema

OUTPUT_DIR = Path("output")


def _ffmpeg_scene(mp3_path: Path, duration: float, scene_mp4: Path) -> None:
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-i", f"color=c=black:s=1080x1920:d={duration:.2f}",
        "-i", str(mp3_path),
        "-c:v", "libx264", "-c:a", "aac",
        "-pix_fmt", "yuv420p",
        "-shortest",
        str(scene_mp4),
    ]
    subprocess.run(cmd, check=True)


def _ffmpeg_concat(scene_mp4s: list[Path], final_mp4: Path) -> None:
    # 목록 파일을 신 파일과 같은 폴더에 UTF-8로 쓰고, 파일 이름만 적는다.
    list_path = scene_mp4s[0].parent / "concat_list.txt"
    with list_path.open("w", encoding="utf-8") as f:
        for p in scene_mp4s:
            f.write(f"file '{p.name}'\n")
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0",
        "-i", str(list_path),
        "-c", "copy",
        str(final_mp4),
    ]
    subprocess.run(cmd, check=True)


def compose_short_video(tool_context: ToolContext) -> dict:
    """기획안과 다듬어진 내레이션을 받아 모든 신을
    TTS + ffmpeg 합성으로 묶어 최종 mp4 한 개를 만든다.

    State에서 'content_plan'(PlanSchema dict)과
    'refined_narrations'(scene_narrations 리스트)를 읽고,
    output/ 폴더에 결과 mp4 파일을 저장한다.

    Returns:
        dict 키: final_path(생성된 mp4 경로), scene_count, total_duration_sec.
    """
    plan_raw = tool_context.state.get("content_plan")
    if not plan_raw:
        return {"error": "content_plan이 state에 없습니다."}
    plan = PlanSchema.model_validate(plan_raw)

    refined = tool_context.state.get("refined_narrations") or {}
    narrations = refined.get("scene_narrations") or [s.narration for s in plan.scenes]
    if len(narrations) < len(plan.scenes):
        narrations = list(narrations) + [s.narration for s in plan.scenes[len(narrations):]]

    OUTPUT_DIR.mkdir(exist_ok=True)
    work_dir = Path(tempfile.mkdtemp(prefix="shorts_"))
    scene_mp4s: list[Path] = []

    try:
        for scene, narration in zip(plan.scenes, narrations):
            mp3 = work_dir / f"scene_{scene.scene_id}.mp3"
            gTTS(text=narration, lang="ko").save(str(mp3))
            scene_mp4 = work_dir / f"scene_{scene.scene_id}.mp4"
            _ffmpeg_scene(mp3, scene.duration_sec, scene_mp4)
            scene_mp4s.append(scene_mp4)

        ts = int(time.time())
        slug = (
            "".join(c if c.isalnum() else "-" for c in plan.title)
            .strip("-")[:40]
            .lower()
            or "shorts"
        )
        final = OUTPUT_DIR / f"{ts}-{slug}.mp4"
        _ffmpeg_concat(scene_mp4s, final)

        meta = tool_context.state.get("meta_info") or {}
        meta_path = OUTPUT_DIR / f"{ts}-{slug}.json"
        meta_path.write_text(
            json.dumps(
                {
                    "title": plan.title, "topic": plan.topic,
                    "scenes": [s.model_dump() for s in plan.scenes],
                    "refined_narrations": narrations,
                    "hashtags": meta.get("hashtags", []),
                    "description": meta.get("description", ""),
                    "video_path": str(final),
                },
                ensure_ascii=False, indent=2,
            ),
            encoding="utf-8",
        )
        return {
            "final_path": str(final), "meta_path": str(meta_path),
            "scene_count": len(scene_mp4s),
            "total_duration_sec": plan.total_duration_sec,
        }
    except subprocess.CalledProcessError as e:
        return {"error": f"ffmpeg 실패: {e}"}
