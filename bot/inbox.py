import json

import discord
from aiohttp import web

BOT_KEY = web.AppKey("bot", discord.Client)
CHANNEL_KEY = web.AppKey("channel_id", int)

MAX_MESSAGE_LENGTH = 1900


async def commit_handler(request: web.Request) -> web.Response:
    try:
        body = await request.json()
    except json.JSONDecodeError:
        return web.Response(text="body must be JSON", status=400)

    if not isinstance(body, dict):
        return web.Response(text="body must be a JSON object", status=400)

    repo = body.get("repo")
    message = body.get("message")
    if not isinstance(repo, str) or not repo:
        return web.Response(text="'repo' is required", status=400)
    if not isinstance(message, str) or not message:
        return web.Response(text="'message' is required", status=400)

    bot = request.app[BOT_KEY]
    channel = bot.get_channel(request.app[CHANNEL_KEY])
    if not isinstance(channel, discord.TextChannel):
        return web.Response(text="channel not ready", status=503)

    text = f"**{repo}**: {message}"[:MAX_MESSAGE_LENGTH]
    try:
        # A commit message containing @everyone must not ping anyone.
        await channel.send(text, allowed_mentions=discord.AllowedMentions.none())
    except discord.HTTPException:
        return web.Response(text="failed to send to Discord", status=502)

    return web.Response(text="ok")
