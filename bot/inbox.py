import json
import re
from collections import deque
from datetime import datetime, timezone

import discord
from aiohttp import web

from bot.commits import Commit

BOT_KEY = web.AppKey("bot", discord.Client)
CHANNEL_KEY = web.AppKey("channel_id", int)
COMMIT_KEY = web.AppKey("commit_key", deque[Commit])

MAX_MESSAGE_LENGTH = 1900

# The SHA ends up in a git command, so accept only a full lowercase hex SHA-1.
SHA_PATTERN = re.compile(r"[0-9a-f]{40}")


async def commit_handler(request: web.Request) -> web.Response:
    try:
        body = await request.json()
    except json.JSONDecodeError:
        return web.Response(text="body must be JSON", status=400)

    if not isinstance(body, dict):
        return web.Response(text="body must be a JSON object", status=400)

    repo = body.get("repo")
    message = body.get("message")
    path = body.get("path")
    sha = body.get("sha")
    if not isinstance(repo, str) or not repo:
        return web.Response(text="'repo' is required", status=400)
    if not isinstance(message, str) or not message:
        return web.Response(text="'message' is required", status=400)
    if not isinstance(path, str) or not path:
        return web.Response(text="'path' is required", status=400)
    if not isinstance(sha, str) or not SHA_PATTERN.fullmatch(sha):
        return web.Response(text="'sha' must be a 40-character hex SHA", status=400)

    bot = request.app[BOT_KEY]
    channel = bot.get_channel(request.app[CHANNEL_KEY])
    if not isinstance(channel, discord.TextChannel):
        return web.Response(text="channel not ready", status=503)

    text = f"**{repo}**: {message}"[:MAX_MESSAGE_LENGTH]
    commits = request.app[COMMIT_KEY]
    try:
        await channel.send(text, allowed_mentions=discord.AllowedMentions.none())
    except discord.HTTPException:
        return web.Response(text="failed to send to Discord", status=502)
    commits.append(
        Commit(
            repo=repo,
            message=message,
            time=datetime.now(timezone.utc),
            path=path,
            sha=sha,
        )
    )
    return web.Response(text="ok")
