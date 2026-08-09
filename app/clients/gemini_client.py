from collections.abc import Awaitable, Callable
from typing import TypeVar

from google import genai
from google.genai import errors, types

from app.core.config import settings

T = TypeVar("T")

_clients: list[genai.Client] | None = None
# Index of the key that last worked — start subsequent calls there instead
# of always retrying from key 0, so a burned-out first key doesn't eat a
# failed attempt on every single request.
_last_good_index = 0


def _get_clients() -> list[genai.Client]:
    global _clients
    if _clients is None:
        pool = settings.gemini_api_key_pool
        if not pool:
            raise RuntimeError("No Gemini API key configured (GEMINI_API_KEY).")
        _clients = [genai.Client(api_key=key) for key in pool]
    return _clients


def _is_quota_error(err: Exception) -> bool:
    # 429 = rate limit / free-tier quota exceeded — the one case where
    # rotating to another key can actually help. Other errors (400 bad
    # request, 403 invalid key) will just fail again on every key.
    return isinstance(err, errors.APIError) and err.code == 429


async def _call_with_fallback(call: Callable[[genai.Client], Awaitable[T]]) -> T:
    clients = _get_clients()
    global _last_good_index

    last_error: Exception | None = None
    for offset in range(len(clients)):
        index = (_last_good_index + offset) % len(clients)
        try:
            result = await call(clients[index])
            _last_good_index = index
            return result
        except Exception as err:
            if not _is_quota_error(err) or offset == len(clients) - 1:
                raise
            last_error = err
            continue

    # Unreachable (the loop above always returns or raises), but keeps the
    # type checker happy about a guaranteed return/raise.
    assert last_error is not None
    raise last_error


async def generate_structured(*, contents: list, response_schema: type):
    response = await _call_with_fallback(
        lambda client: client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=contents,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=response_schema,
            ),
        )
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
    return await _call_with_fallback(
        lambda client: client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                tools=[types.Tool(function_declarations=tools)],
            ),
        )
    )
