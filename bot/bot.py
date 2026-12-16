import os

import discord
from aiohttp import web
from discord.ext import tasks
from dotenv import load_dotenv

from bot.inbox import BOT_KEY, CHANNEL_KEY, commit_handler

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN", "")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))


class LineBot(discord.Client):
    def __init__(self, *, intents: discord.Intents) -> None:
        super().__init__(intents=intents)
        self._runner: web.AppRunner | None = None

    async def setup_hook(self) -> None:
        app = web.Application()
        app[BOT_KEY] = self
        app[CHANNEL_KEY] = CHANNEL_ID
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
    await msg.channel.send("got it")

@tasks.loop(seconds=30)
async def health_task() -> None:
    channel = client.get_channel(CHANNEL_ID)
    if isinstance(channel, discord.TextChannel):
        await channel.send("channel is healthy")

client.run(TOKEN)
