from ollama import AsyncClient, ChatResponse

# A cold start of a large model on CPU, plus reading a diff, can take minutes.
ollama_client = AsyncClient(timeout=300)


async def llm_response(model: str, system_text: str, user_text: str) -> str:
    response: ChatResponse = await ollama_client.chat(
        model=model,
        messages=[
            {"role": "system", "content": system_text},
            {"role": "user", "content": user_text},
        ],
        keep_alive="30m",
        options={
            "num_ctx": 8192,
        },
    )
    return response.message.content or ""
