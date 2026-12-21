# Daylist

A small Flask todo app with a responsive interface and a local SQLite database.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Open http://127.0.0.1:5000. Tasks are stored in `instance/todos.sqlite3`.
Set `TODO_DATABASE` to use a different database path. Set `SECRET_KEY` to a
private value before deploying. For local debugging, run with `FLASK_DEBUG=1`.

## Features

- Add, complete, and delete tasks
- Filter the list by all, to do, or done
- Clear completed tasks
- SQLite persistence across restarts
