from anthropic import Anthropic
from anthropic.types import Message

from code_agent import config

_client = Anthropic(base_url=config.API_URL, api_key=config.API_KEY)

SYSTEM_PROMPT = "You are a concise and precise coding agent."


def complete(messages: list[dict], tools: list[dict] | None = None) -> Message:
    """
    Send a list of messages to the LLM and return the response.
    """
    kwargs = {
        "model": config.MODEL,
        "system": SYSTEM_PROMPT,
        "messages": messages,
        "max_tokens": 1024,
    }

    if tools:
        kwargs["tools"] = tools

    return _client.messages.create(**kwargs)


def extract_text(message: Message) -> str:
    """
    Extract the text content from a message.
    """
    return "".join(block.text for block in message.content if block.type == "text")
