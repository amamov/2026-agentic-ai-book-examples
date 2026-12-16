"""가장 단순한 A2A 서버 — Agent Card + JSON-RPC text/text 한 엔드포인트.

A2A 의 핵심 두 자리만 보인다:
  - GET /.well-known/agent-card.json → Agent의 '명함'
  - POST / (jsonrpc) → 작업 실행 (message/send)
"""
from __future__ import annotations

import uuid

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request
from openai import OpenAI

PORT = 9001
BASE_URL = f"http://localhost:{PORT}/"

AGENT_CARD = {
    "name": "translator-agent",
    "description": "한국어 텍스트를 영어로 번역한다.",
    "url": BASE_URL,
    "version": "0.1.0",
    "protocolVersion": "0.3.0",
    "capabilities": {"streaming": False},
    "defaultInputModes": ["text/plain"],
    "defaultOutputModes": ["text/plain"],
    "skills": [
        {
            "id": "translate_ko_en",
            "name": "Korean to English Translator",
            "description": "Translates Korean text to English.",
            "tags": ["translation", "korean", "english"],
        }
    ],
}

app = FastAPI()
client = OpenAI()


@app.get("/.well-known/agent-card.json")
def agent_card():
    return AGENT_CARD


@app.post("/")
async def jsonrpc(req: Request):
    payload = await req.json()
    rid = payload.get("id", str(uuid.uuid4()))
    method = payload.get("method")
    if method != "message/send":
        return {"jsonrpc": "2.0", "id": rid,
                "error": {"code": -32601, "message": f"method {method} not supported"}}

    parts = payload.get("params", {}).get("message", {}).get("parts", [])
    user_text = next((p.get("text", "") for p in parts if p.get("kind") == "text"), "")

    completion = client.chat.completions.create(
        model="gpt-6-luna",
        messages=[
            {"role": "system", "content": "You translate Korean to English. Return only the translation."},
            {"role": "user", "content": user_text},
        ],
    )
    translated = completion.choices[0].message.content.strip()

    return {
        "jsonrpc": "2.0", "id": rid,
        "result": {
            "kind": "message",
            "messageId": str(uuid.uuid4()),
            "role": "agent",
            "parts": [{"kind": "text", "text": translated}],
        },
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="error")
