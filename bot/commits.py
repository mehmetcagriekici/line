from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass()
class Commit:
    repo: str
    message: str
    time: datetime
    path: str
    sha: str


def _format_age(seconds: float) -> str:
    minutes = round(seconds / 60)
    if minutes < 1:
        return "just now"
    if minutes < 60:
        return f"{minutes} min ago"
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours} h {minutes} min ago" if minutes else f"{hours} h ago"
    days = hours // 24
    return f"{days} day ago" if days == 1 else f"{days} days ago"


def format_commits(commits: Iterable[Commit], now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    lines: list[str] = []

    commits = list(commits)
    if not commits:
        lines.append("No commits recorded yet.")
    else:
        lines.append("Recent commits (newest first; the first one is the latest):")
        for commit in reversed(commits):
            first_line = commit.message.splitlines()[0] if commit.message else ""
            age = _format_age((now - commit.time).total_seconds())
            lines.append(f"- {commit.repo}: {first_line} ({age})")

    # The time goes last: it changes every minute, and Ollama can only reuse
    # its work for the part of the prompt before the first change.
    lines.append(f"Current local time: {now.astimezone():%H:%M}")
    return "\n".join(lines)
