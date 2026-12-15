import os

import discord
from discord.ext import tasks
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN", "")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready() -> None:
    print(f"{client.user} has connected to Discord!")
    await health_task.start()
    if not health_task.is_running():
        print("channel health check is no longer running")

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
