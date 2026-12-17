# Ministry of Magic Bot

A Discord bot for Hogwarts house sorting and workout tracking.

## Requirements

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- A Discord bot token

## Setup

From the project directory, sync the project and its dependencies:

```bash
uv sync
```

Create a `.env` file in the project directory and add your bot token:

```env
DISCORD_TOKEN=your_token_here
```

Keep the token private; `.env` is ignored by Git.

## Run

```bash
uv run ministry-of-magic-bot
```

Alternatively, run the package as a module:

```bash
uv run python -m ministry_of_magic_bot
```

The bot creates `workouts.db` in the current working directory when it starts.