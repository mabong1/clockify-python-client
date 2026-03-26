# Clockify Python Client

## Overview

Python client library and CLI for the [Clockify](https://clockify.me) time tracking API. Follows the same architecture as `shortcut-python-client` and `linear-python-client` in sibling directories.

## Project Structure

```
clockify_python_client/
├── __init__.py      # Package version (0.1.0)
├── models.py        # Pydantic v2 models (User, Workspace, Project, Tag, TimeEntry, etc.)
├── client.py        # ClockifyClient — httpx-based API client
└── cli.py           # Click CLI with rich table support
tests/
└── test_cli.py      # 13 unit tests (all mock the client, no live API calls)
```

## Architecture

- **HTTP client:** `httpx` with `X-Api-Key` header auth, base URL `https://api.clockify.me/api/v1`
- **Models:** Pydantic v2 with `populate_by_name=True` and `Field(alias=...)` for camelCase API fields
- **CLI framework:** Click groups + commands, `--pretty` flag for rich tables (default: JSON)
- **Auth:** `CLOCKIFY_API_KEY` env var (required), `CLOCKIFY_WORKSPACE_ID` env var (optional, falls back to user's active workspace)

## CLI Commands

| Command | Description |
|---------|-------------|
| `clockify me` | Current user info |
| `clockify workspaces list` | List workspaces |
| `clockify projects list [--archived]` | List projects |
| `clockify projects create --name X` | Create a project |
| `clockify projects delete <id>` | Delete a project |
| `clockify tags list [--prefix X]` | List tags, optionally filtered by name prefix |
| `clockify timer start [-d DESC] [-p PROJECT_ID] [-t TAG_ID]` | Start a timer |
| `clockify timer stop` | Stop the running timer |
| `clockify timer delete <id>` | Delete a time entry |
| `clockify entries list [--tag-prefix X] [--project-id X] [--start X] [--end X]` | List time entries with filters |

## API Client Methods

`ClockifyClient(api_key)` exposes:

- `get_current_user()` → `User`
- `list_workspaces()` → `list[Workspace]`
- `list_projects(workspace_id)` → `list[Project]`
- `get_project(workspace_id, project_id)` → `Project`
- `create_project(workspace_id, CreateProjectRequest)` → `Project`
- `delete_project(workspace_id, project_id)` → `None`
- `list_tags(workspace_id)` → `list[Tag]`
- `list_time_entries(workspace_id, user_id)` → `list[TimeEntry]`
- `start_timer(workspace_id, CreateTimeEntryRequest)` → `TimeEntry`
- `stop_timer(workspace_id, user_id, StopTimeEntryRequest)` → `TimeEntry`
- `delete_time_entry(workspace_id, time_entry_id)` → `None`

## Development

```sh
make install       # uv sync
make test          # uv run pytest
make cov           # uv run pytest --cov
make check         # uv run ruff check .
make format        # ruff fix + format
```

## Patterns & Conventions

- Same patterns as `../shortcut-python-client`: Click CLI, httpx client, Pydantic models, Rich tables, `handle_api_errors` decorator, `pretty_option` decorator, `output_json` helper.
- All CLI commands default to JSON output; `--pretty` switches to rich tables.
- Workspace ID is resolved automatically from the current user unless `CLOCKIFY_WORKSPACE_ID` is set.
- Tag prefix filtering is done client-side after fetching all tags.
- This project is meant to interoperate with `shortcut-python-client` and `linear-python-client`.
