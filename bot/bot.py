import os
from collections import deque

import discord
import httpx
import ollama
from aiohttp import web
from discord.ext import tasks
from dotenv import load_dotenv

from bot.commits import Commit, format_commits
from bot.diffs import get_diff
from bot.inbox import BOT_KEY, CHANNEL_KEY, COMMIT_KEY, commit_handler
from bot.llm import llm_response
from bot.system_prompt import SYSTEM_PROMPT

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN", "")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:latest")


class LineBot(discord.Client):
    def __init__(self, *, intents: discord.Intents) -> None:
        super().__init__(intents=intents)
        self._runner: web.AppRunner | None = None
        self.recent_commits: deque[Commit] = deque(maxlen=20)

    async def setup_hook(self) -> None:
        app = web.Application()
        app[BOT_KEY] = self
        app[CHANNEL_KEY] = CHANNEL_ID
        app[COMMIT_KEY] = self.recent_commits
        app.router.add_post("/commit", commit_handler)
        self._runner = web.AppRunner(app)
        await self._runner.setup()
        site = web.TCPSite(self._runner, "127.0.0.1", 8765)
        await site.start()
        print("hook running on 127.0.0.1:8765")
        health_task.start()

    async def close(self) -> None:
        if self._runner:
            await self._runner.cleanup()
        await super().close()


intents = discord.Intents.default()
intents.message_content = True
client = LineBot(intents=intents)

@client.event
async def on_ready() -> None:
    print(f"{client.user} has connected to Discord!")

@client.event
async def on_message(msg: discord.Message) -> None:
    if msg.author == client.user:
        return
    try:
        async with msg.channel.typing():
            diff = ""
            if client.recent_commits:
                last_commit = client.recent_commits[-1]
                diff = await get_diff(last_commit.path, last_commit.sha)
            # Order matters for speed: the parts that rarely change (prompt,
            # diff) go first, so Ollama can reuse them; the commit ages and
            # the time change every minute, so they go last.
            system_text = SYSTEM_PROMPT
            if diff:
                system_text += "\n\nDiff of the latest commit:\n" + diff
            else:
                # Stated explicitly: small models invent code when told nothing.
                system_text += (
                    "\n\nDiff of the latest commit: not available. "
                    "You cannot see their code."
                )
            system_text += "\n\n" + format_commits(client.recent_commits)
            llm_message = await llm_response(OLLAMA_MODEL, system_text, msg.content)
    except ollama.ResponseError:
        llm_message = "local llm response failed"
    except ConnectionError:
        llm_message = "local llm is down"
    except httpx.TimeoutException:
        llm_message = "local llm took too long to answer"
    await msg.channel.send(llm_message)

@tasks.loop(seconds=6000)
async def health_task() -> None:
    channel = client.get_channel(CHANNEL_ID)
    if isinstance(channel, discord.TextChannel):
        await channel.send("channel is healthy")

client.run(TOKEN)
