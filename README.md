# Clockify Python Client

Python client library and CLI for the [Clockify](https://clockify.me) time tracking API.

## Installation

Requires Python 3.13+.

```sh
make install
```

## Configuration

Set your Clockify API key as an environment variable:

```sh
export CLOCKIFY_API_KEY="your-api-key"
```

Optionally, set a default workspace:

```sh
export CLOCKIFY_WORKSPACE_ID="your-workspace-id"
```

If `CLOCKIFY_WORKSPACE_ID` is not set, the client falls back to your active workspace.

## CLI Usage

All commands default to JSON output. Add `--pretty` for rich table formatting.

```sh
clockify me                                # Current user info
clockify workspaces list                   # List workspaces
clockify projects list [--archived]        # List projects
clockify projects create --name "My Proj"  # Create a project
clockify projects delete <id>              # Delete a project
clockify tags list [--prefix X]            # List tags, optionally filtered by prefix
clockify timer start [-d DESC] [-p PROJECT_ID] [-t TAG_ID]  # Start a timer
clockify timer stop                        # Stop the running timer
clockify timer delete <id>                 # Delete a time entry
clockify entries list [--tag-prefix X] [--project-id X] [--start X] [--end X]  # List time entries
```

## Library Usage

```python
from clockify_python_client.client import ClockifyClient

client = ClockifyClient(api_key="your-api-key")

user = client.get_current_user()
workspaces = client.list_workspaces()
projects = client.list_projects(workspace_id="...")
tags = client.list_tags(workspace_id="...")
entries = client.list_time_entries(workspace_id="...", user_id="...")
```

## Development

```sh
make install   # Install dependencies (uv sync)
make test      # Run tests
make cov       # Run tests with coverage
make check     # Lint with ruff
make format    # Auto-fix and format with ruff
```
