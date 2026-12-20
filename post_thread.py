"""
One-shot script: creates a thread with a title and posts the body inside it,
using Discord's REST API. No third-party packages needed.

Run it on a schedule (see .github/workflows/daily.yml).

Environment variables required:
    DISCORD_TOKEN   your bot token
    CHANNEL_ID      the text or forum channel's ID
"""

import json
import os
import urllib.error
import urllib.request

# ---- Settings you can change -------------------------------------------------
THREAD_TITLE = "Join /𝕭𝖑𝖆𝖙𝖆𝖓𝖙"          # max 100 characters
THREAD_BODY = """join us

We offer:
Comp player for a team
Multiple rosters
Active server

We are looking for:
Comp player (low rank player arent an issue if you are good we will pick you we know that the game came out not long ago)

We are NOT looking for:
Troll
inactive player (WILL be kicked)
newbies(we do try out)
dm me jayden123_hi or 0431k"""
AUTO_ARCHIVE_MINUTES = 1440  # 60, 1440 (1 day), 4320, or 10080
# ------------------------------------------------------------------------------

API = "https://discord.com/api/v10"
TOKEN = os.environ["DISCORD_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_ID"]

CHANNEL_TYPE_FORUM = 15
THREAD_TYPE_PUBLIC = 11


def call(method: str, path: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        API + path,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bot {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "DiscordBot (daily-thread-script, 1.0)",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Discord API error {e.code}: {e.read().decode('utf-8')}")


def main() -> None:
    channel = call("GET", f"/channels/{CHANNEL_ID}")

    if channel["type"] == CHANNEL_TYPE_FORUM:
        # Forum channel: title and first post are created together
        thread = call(
            "POST",
            f"/channels/{CHANNEL_ID}/threads",
            {
                "name": THREAD_TITLE[:100],
                "auto_archive_duration": AUTO_ARCHIVE_MINUTES,
                "message": {"content": THREAD_BODY},
            },
        )
    else:
        # Normal text channel: create the thread, then post inside it
        thread = call(
            "POST",
            f"/channels/{CHANNEL_ID}/threads",
            {
                "name": THREAD_TITLE[:100],
                "type": THREAD_TYPE_PUBLIC,
                "auto_archive_duration": AUTO_ARCHIVE_MINUTES,
            },
        )
        call("POST", f"/channels/{thread['id']}/messages", {"content": THREAD_BODY})

    print(f"Created thread {thread['id']}")


if __name__ == "__main__":
    main()
