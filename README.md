# Daylist

A small Flask todo app with a responsive interface and a local SQLite database.

## Run locally

```bash
uv sync
uv run python main.py
```

Open http://127.0.0.1:5000. Tasks are stored in `instance/todos.sqlite3`.
Set `TODO_DATABASE` to use a different database path. Set `SECRET_KEY` to a
private value before deploying. For local debugging, run with `FLASK_DEBUG=1`.

Dependencies are managed in `pyproject.toml` and pinned in `uv.lock`. This
project includes Anthropic’s Claude Agent SDK for Python (`claude-agent-sdk`),
the current package name for the Claude Code SDK.

## Features

- Add, complete, and delete tasks
- Filter the list by all, to do, or done
- Clear completed tasks
- SQLite persistence across restarts
