"""Translates OpenAI-shaped payloads to/from Ollama's native API format."""
import time


def openai_chat_to_ollama(payload: dict) -> dict:
    return {
        "model": payload.get("model", "qwen2.5:0.5b"),
        "messages": payload.get("messages", []),
        "stream": payload.get("stream", False),
        "options": {
            "temperature": payload.get("temperature", 0.7),
        },
    }


def ollama_chat_to_openai(ollama_response: dict, model: str) -> dict:
    message = ollama_response.get("message", {})
    return {
        "id": f"chatcmpl-{int(time.time())}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": message.get("role", "assistant"),
                    "content": message.get("content", ""),
                },
                "finish_reason": "stop",
            }
        ],
        "usage": {
            "prompt_tokens": ollama_response.get("prompt_eval_count", 0),
            "completion_tokens": ollama_response.get("eval_count", 0),
            "total_tokens": (
                ollama_response.get("prompt_eval_count", 0)
                + ollama_response.get("eval_count", 0)
            ),
        },
    }


def ollama_tags_to_openai(ollama_tags: dict) -> dict:
    models = [
        {
            "id": m["name"],
            "object": "model",
            "created": int(time.time()),
            "owned_by": "ollama",
        }
        for m in ollama_tags.get("models", [])
    ]
    return {"object": "list", "data": models}
