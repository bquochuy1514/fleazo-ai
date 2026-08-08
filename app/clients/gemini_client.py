from google import genai
from google.genai import types

from app.core.config import settings

_client: genai.Client | None = None


def get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


async def generate_structured(*, contents: list, response_schema: type):
    client = get_client()
    response = await client.aio.models.generate_content(
        model=settings.gemini_model,
        contents=contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=response_schema,
        ),
    )
    return response.parsed


# Returns the RAW response (not response.parsed like generate_structured) —
# the caller needs to check response.function_calls vs response.text itself
# to decide whether Gemini wants to call a tool or is just answering
# directly, and needs response.candidates[0].content to replay the model's
# turn back in a follow-up call. Interpreting that belongs to the caller
# (chatbot_service.py), this stays a thin, tool-agnostic wrapper.
async def generate_with_tools(
    *,
    contents: list,
    tools: list[types.FunctionDeclaration],
    system_instruction: str,
):
    client = get_client()
    return await client.aio.models.generate_content(
        model=settings.gemini_model,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=[types.Tool(function_declarations=tools)],
        ),
    )
