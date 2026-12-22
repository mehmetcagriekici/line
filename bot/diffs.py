import asyncio

GIT_TIMEOUT_SECONDS = 10


async def get_diff(path: str, sha: str, max_chars: int = 4000) -> str:
    """Return the stats and patch of one commit, or "" if git fails."""
    try:
        proc = await asyncio.create_subprocess_exec(
            "git",
            "-C",
            path,
            "show",
            "--stat",
            "--patch",
            "--no-color",
            "--format=",
            sha,
            "--",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
    except OSError:
        # git is not installed or cannot be started.
        return ""

    try:
        stdout, _ = await asyncio.wait_for(
            proc.communicate(), timeout=GIT_TIMEOUT_SECONDS
        )
    except TimeoutError:
        proc.kill()
        await proc.wait()
        return ""

    # Only the exit code says whether git failed; git also prints
    # harmless warnings to stderr.
    if proc.returncode != 0:
        return ""

    output = stdout.decode(errors="replace")
    if len(output) > max_chars:
        return output[:max_chars] + "\n[diff truncated]"
    return output
