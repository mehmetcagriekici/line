import asyncio
import os
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "")

async def fetch_events(username: str) -> list[dict[str, Any]]:
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.github.com/users/{username}/events",
            headers=headers,
        )
        response.raise_for_status()
        return response.json()

user = asyncio.run(fetch_events(GITHUB_USERNAME))
print(user)
