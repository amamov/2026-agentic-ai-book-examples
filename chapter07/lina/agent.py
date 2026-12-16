from __future__ import annotations

from typing import Optional

from dotenv import load_dotenv

load_dotenv()

from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.adk.models.lite_llm import LiteLlm
from google.genai import types

from .prompt import INSTRUCTION
from .safety import CRISIS_RESPONSE, detect_crisis

MODEL = LiteLlm(
    model="openai/gpt-6-luna",
    extra_body={"reasoning_effort": "none"},
)


def lina_before_model(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
) -> Optional[LlmResponse]:
    """LLM 호출 직전 위기 신호를 검사한다.

    위기 키워드가 감지되면 LLM을 호출하지 않고 사전 정의된 안내 메시지를
    반환한다. 'None'을 반환하면 LLM 호출을 진행하고,
    'LlmResponse'를 반환하면 LLM 호출을 우회한다.
    """
    contents = llm_request.contents or []
    if not contents:
        return None

    last = contents[-1]
    if getattr(last, "role", None) != "user":
        return None

    user_text = ""
    for part in (last.parts or []):
        if getattr(part, "text", None):
            user_text += part.text

    if detect_crisis(user_text):
        return LlmResponse(
            content=types.Content(
                role="model",
                parts=[types.Part(text=CRISIS_RESPONSE)],
            )
        )
    return None


root_agent = Agent(
    name="lina_agent",
    model=MODEL,
    instruction=INSTRUCTION,
    before_model_callback=lina_before_model,
)
