"""A2A 클라이언트 — a2a-sdk 의 A2ACardResolver + httpx 로 호출."""
import asyncio
import uuid

import httpx
from a2a.client import A2ACardResolver


async def main():
    async with httpx.AsyncClient() as http:
        # 1) Agent Card 디스커버리
        resolver = A2ACardResolver(httpx_client=http, base_url="http://localhost:9001")
        card = await resolver.get_agent_card()
        print(f"발견한 Agent: {card.name}")
        print(f"  설명: {card.description}")
        print(f"  스킬: {[s.id for s in (card.skills or [])]}")
        print()

        # 2) Agent 호출(직접 JSON-RPC, 학습용으로 단순)
        url = "http://localhost:9001/"
        payload = {
            "jsonrpc": "2.0", "id": "req-2", "method": "message/send",
            "params": {"message": {
                "messageId": str(uuid.uuid4()), "role": "user",
                "parts": [{"kind": "text", "text": "감사합니다."}],
            }},
        }
        r = await http.post(url, json=payload, timeout=20)
        data = r.json()
        text = data["result"]["parts"][0]["text"]
        print(f"입력: 감사합니다.")
        print(f"번역: {text}")


asyncio.run(main())
