# line

A Discord focus coach that follows your commits and talks about them, using a
local LLM through Ollama.

## Setup

1. Create a virtual environment and install `discord.py`, `python-dotenv`,
   `ollama` and `httpx`.
2. Create `.env` with `DISCORD_TOKEN`, `CHANNEL_ID` and `OLLAMA_MODEL`.
3. Create `bot/system_prompt.py` defining `SYSTEM_PROMPT`. It is not in git,
   because it describes the person using the bot.
4. Install the commit hook:

   ```bash
   mkdir -p ~/.githooks && cp hooks/post-commit ~/.githooks/
   git config --global core.hooksPath ~/.githooks
   ```

## Run

From the repository root:

```bash
python -m bot.bot
```
