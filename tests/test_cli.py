"""Tests for the Clockify CLI."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from clockify_python_client.cli import cli
from clockify_python_client.models import Project, Tag, TimeEntry, User, Workspace


def make_runner():
    return CliRunner(env={"CLOCKIFY_API_KEY": "test-key"})


def make_user(**overrides) -> User:
    defaults = {
        "id": "u1",
        "name": "Test User",
        "email": "test@example.com",
        "activeWorkspace": "ws1",
        "defaultWorkspace": "ws1",
    }
    defaults.update(overrides)
    return User.model_validate(defaults)


def make_workspace(**overrides) -> Workspace:
    defaults = {"id": "ws1", "name": "My Workspace"}
    defaults.update(overrides)
    return Workspace.model_validate(defaults)


def make_project(**overrides) -> Project:
    defaults = {
        "id": "p1",
        "name": "Test Project",
        "workspaceId": "ws1",
        "billable": False,
        "archived": False,
        "public": True,
    }
    defaults.update(overrides)
    return Project.model_validate(defaults)


def make_tag(**overrides) -> Tag:
    defaults = {"id": "t1", "name": "bug", "workspaceId": "ws1", "archived": False}
    defaults.update(overrides)
    return Tag.model_validate(defaults)


def make_time_entry(**overrides) -> TimeEntry:
    defaults = {
        "id": "te1",
        "description": "Working on stuff",
        "billable": False,
        "projectId": "p1",
        "tagIds": ["t1"],
        "timeInterval": {"start": "2026-01-01T10:00:00Z", "end": "2026-01-01T11:00:00Z", "duration": "PT1H"},
        "workspaceId": "ws1",
        "userId": "u1",
        "isLocked": False,
    }
    defaults.update(overrides)
    return TimeEntry.model_validate(defaults)


# ── me ────────────────────────────────────────────────────────────────


@patch("clockify_python_client.cli.get_client")
def test_me_json(mock_get_client):
    client = MagicMock()
    client.get_current_user.return_value = make_user()
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["me"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["name"] == "Test User"


@patch("clockify_python_client.cli.get_client")
def test_me_pretty(mock_get_client):
    client = MagicMock()
    client.get_current_user.return_value = make_user()
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["me", "--pretty"])
    assert result.exit_code == 0
    assert "Test User" in result.output


# ── workspaces ────────────────────────────────────────────────────────


@patch("clockify_python_client.cli.get_client")
def test_workspaces_list(mock_get_client):
    client = MagicMock()
    client.list_workspaces.return_value = [make_workspace()]
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["workspaces", "list"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert len(data) == 1
    assert data[0]["name"] == "My Workspace"


# ── projects ──────────────────────────────────────────────────────────


@patch("clockify_python_client.cli.get_workspace_id", return_value="ws1")
@patch("clockify_python_client.cli.get_client")
def test_projects_list(mock_get_client, _mock_ws):
    client = MagicMock()
    client.list_projects.return_value = [make_project()]
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["projects", "list"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data[0]["name"] == "Test Project"


@patch("clockify_python_client.cli.get_workspace_id", return_value="ws1")
@patch("clockify_python_client.cli.get_client")
def test_projects_create(mock_get_client, _mock_ws):
    client = MagicMock()
    client.create_project.return_value = make_project(name="New Project")
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["projects", "create", "--name", "New Project"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["name"] == "New Project"


@patch("clockify_python_client.cli.get_workspace_id", return_value="ws1")
@patch("clockify_python_client.cli.get_client")
def test_projects_delete(mock_get_client, _mock_ws):
    client = MagicMock()
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["projects", "delete", "p1"])
    assert result.exit_code == 0
    assert "Deleted" in result.output


# ── tags ──────────────────────────────────────────────────────────────


@patch("clockify_python_client.cli.get_workspace_id", return_value="ws1")
@patch("clockify_python_client.cli.get_client")
def test_tags_list(mock_get_client, _mock_ws):
    client = MagicMock()
    client.list_tags.return_value = [make_tag(), make_tag(id="t2", name="feature")]
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["tags", "list"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert len(data) == 2


@patch("clockify_python_client.cli.get_workspace_id", return_value="ws1")
@patch("clockify_python_client.cli.get_client")
def test_tags_list_prefix(mock_get_client, _mock_ws):
    client = MagicMock()
    client.list_tags.return_value = [make_tag(), make_tag(id="t2", name="feature")]
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["tags", "list", "--prefix", "bug"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert len(data) == 1
    assert data[0]["name"] == "bug"


# ── timer ─────────────────────────────────────────────────────────────


@patch("clockify_python_client.cli.get_workspace_id", return_value="ws1")
@patch("clockify_python_client.cli.get_client")
def test_timer_start(mock_get_client, _mock_ws):
    client = MagicMock()
    entry = make_time_entry(timeInterval={"start": "2026-01-01T10:00:00Z"})
    client.start_timer.return_value = entry
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["timer", "start", "-d", "Working"])
    assert result.exit_code == 0


@patch("clockify_python_client.cli.get_workspace_id", return_value="ws1")
@patch("clockify_python_client.cli.get_client")
def test_timer_stop(mock_get_client, _mock_ws):
    client = MagicMock()
    client.get_current_user.return_value = make_user()
    client.stop_timer.return_value = make_time_entry()
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["timer", "stop"])
    assert result.exit_code == 0


@patch("clockify_python_client.cli.get_workspace_id", return_value="ws1")
@patch("clockify_python_client.cli.get_client")
def test_timer_delete(mock_get_client, _mock_ws):
    client = MagicMock()
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["timer", "delete", "te1"])
    assert result.exit_code == 0
    assert "Deleted" in result.output


# ── entries ───────────────────────────────────────────────────────────


@patch("clockify_python_client.cli.get_workspace_id", return_value="ws1")
@patch("clockify_python_client.cli.get_client")
def test_entries_list(mock_get_client, _mock_ws):
    client = MagicMock()
    client.get_current_user.return_value = make_user()
    client.list_time_entries.return_value = [make_time_entry()]
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["entries", "list"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert len(data) == 1


@patch("clockify_python_client.cli.get_workspace_id", return_value="ws1")
@patch("clockify_python_client.cli.get_client")
def test_entries_list_tag_prefix(mock_get_client, _mock_ws):
    client = MagicMock()
    client.get_current_user.return_value = make_user()
    client.list_time_entries.return_value = [
        make_time_entry(id="te1", tagIds=["t1"]),
        make_time_entry(id="te2", tagIds=["t2"]),
    ]
    client.list_tags.return_value = [make_tag(id="t1", name="sc-123"), make_tag(id="t2", name="other")]
    mock_get_client.return_value = client

    result = make_runner().invoke(cli, ["entries", "list", "--tag-prefix", "sc-"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert len(data) == 1
    assert data[0]["id"] == "te1"
