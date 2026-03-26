"""Clockify CLI - interact with your Clockify workspace from the terminal."""

from __future__ import annotations

import functools
import json
import os
import sys
from datetime import UTC, datetime

import click
import httpx
from rich.console import Console
from rich.table import Table

from clockify_python_client.client import ClockifyClient
from clockify_python_client.models import CreateProjectRequest, CreateTimeEntryRequest, StopTimeEntryRequest

console = Console()


def get_client() -> ClockifyClient:
    api_key = os.environ.get("CLOCKIFY_API_KEY")
    if not api_key:
        click.echo("Error: CLOCKIFY_API_KEY environment variable is not set.", err=True)
        sys.exit(1)
    return ClockifyClient(api_key=api_key)


def get_workspace_id() -> str:
    ws = os.environ.get("CLOCKIFY_WORKSPACE_ID")
    if ws:
        return ws
    client = get_client()
    user = client.get_current_user()
    return user.active_workspace


def handle_api_errors(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except httpx.HTTPStatusError as e:
            click.echo(f"API error {e.response.status_code}: {e.response.text}", err=True)
            sys.exit(1)

    return wrapper


def pretty_option(func):
    return click.option("--pretty", is_flag=True, default=False, help="Output as a rich table instead of JSON.")(func)


def output_json(data):
    if isinstance(data, list):
        click.echo(json.dumps([item.model_dump(mode="json") for item in data], default=str, indent=2))
    else:
        click.echo(data.model_dump_json(indent=2))


def _str(value) -> str:
    return str(value) if value is not None else ""


# ── Root ──────────────────────────────────────────────────────────────


@click.group()
def cli():
    """Clockify CLI - interact with your Clockify workspace from the terminal."""


# ── me ────────────────────────────────────────────────────────────────


@cli.command()
@pretty_option
@handle_api_errors
def me(pretty):
    """Show current user info."""
    client = get_client()
    user = client.get_current_user()
    if not pretty:
        output_json(user)
        return
    table = Table(title="Current User")
    table.add_column("Field", style="bold")
    table.add_column("Value")
    table.add_row("ID", user.id)
    table.add_row("Name", user.name)
    table.add_row("Email", user.email)
    table.add_row("Active Workspace", user.active_workspace)
    console.print(table)


# ── Workspaces ────────────────────────────────────────────────────────


@cli.group()
def workspaces():
    """Manage workspaces."""


@workspaces.command("list")
@pretty_option
@handle_api_errors
def workspaces_list(pretty):
    """List all workspaces."""
    client = get_client()
    items = client.list_workspaces()
    if not pretty:
        output_json(items)
        return
    table = Table(title="Workspaces")
    table.add_column("ID", style="bold")
    table.add_column("Name")
    for item in items:
        table.add_row(item.id, item.name)
    console.print(table)


# ── Projects ──────────────────────────────────────────────────────────


@cli.group()
def projects():
    """Manage projects."""


@projects.command("list")
@click.option("--archived", is_flag=True, default=False, help="Include archived projects.")
@pretty_option
@handle_api_errors
def projects_list(archived, pretty):
    """List projects in the active workspace."""
    client = get_client()
    workspace_id = get_workspace_id()
    items = client.list_projects(workspace_id, archived=archived if archived else None)
    if not pretty:
        output_json(items)
        return
    table = Table(title="Projects")
    table.add_column("ID", style="bold")
    table.add_column("Name")
    table.add_column("Client", style="dim")
    table.add_column("Billable")
    table.add_column("Archived")
    for item in items:
        table.add_row(item.id, item.name, _str(item.client_name), str(item.billable), str(item.archived))
    console.print(table)


@projects.command("create")
@click.option("--name", required=True, help="Project name.")
@click.option("--color", default=None, help="Project color hex (e.g. #FF0000).")
@click.option("--billable", is_flag=True, default=False, help="Mark as billable.")
@click.option("--note", default=None, help="Project note.")
@pretty_option
@handle_api_errors
def projects_create(name, color, billable, note, pretty):
    """Create a new project."""
    client = get_client()
    workspace_id = get_workspace_id()
    data = CreateProjectRequest(name=name, color=color, billable=billable if billable else None, note=note)
    project = client.create_project(workspace_id, data)
    if not pretty:
        output_json(project)
        return
    click.echo(f"Created project {project.id}: {project.name}")


@projects.command("delete")
@click.argument("project_id")
@handle_api_errors
def projects_delete(project_id):
    """Delete a project by ID."""
    client = get_client()
    workspace_id = get_workspace_id()
    client.delete_project(workspace_id, project_id)
    click.echo(f"Deleted project {project_id}")


# ── Tags ──────────────────────────────────────────────────────────────


@cli.group()
def tags():
    """Manage tags."""


@tags.command("list")
@click.option("--prefix", default=None, help="Filter tags by name prefix.")
@pretty_option
@handle_api_errors
def tags_list(prefix, pretty):
    """List tags in the active workspace."""
    client = get_client()
    workspace_id = get_workspace_id()
    items = client.list_tags(workspace_id)
    if prefix:
        items = [t for t in items if t.name.startswith(prefix)]
    if not pretty:
        output_json(items)
        return
    table = Table(title="Tags")
    table.add_column("ID", style="bold")
    table.add_column("Name")
    table.add_column("Archived")
    for item in items:
        table.add_row(item.id, item.name, str(item.archived))
    console.print(table)


# ── Timer ─────────────────────────────────────────────────────────────


@cli.group()
def timer():
    """Start, stop, and manage time tracking."""


@timer.command("start")
@click.option("--description", "-d", default=None, help="Time entry description.")
@click.option("--project-id", "-p", default=None, help="Project ID to track against.")
@click.option("--tag-id", "-t", "tag_ids", multiple=True, help="Tag ID (can be repeated).")
@click.option("--billable", is_flag=True, default=False, help="Mark as billable.")
@pretty_option
@handle_api_errors
def timer_start(description, project_id, tag_ids, billable, pretty):
    """Start a new time entry (timer)."""
    client = get_client()
    workspace_id = get_workspace_id()
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    data = CreateTimeEntryRequest(
        start=now,
        description=description,
        project_id=project_id,
        tag_ids=list(tag_ids) if tag_ids else None,
        billable=billable if billable else None,
    )
    entry = client.start_timer(workspace_id, data)
    if not pretty:
        output_json(entry)
        return
    click.echo(f"Timer started: {entry.id}")
    if entry.description:
        click.echo(f"  Description: {entry.description}")
    click.echo(f"  Started at: {entry.time_interval.start}")


@timer.command("stop")
@pretty_option
@handle_api_errors
def timer_stop(pretty):
    """Stop the currently running timer."""
    client = get_client()
    workspace_id = get_workspace_id()
    user = client.get_current_user()
    now = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    data = StopTimeEntryRequest(end=now)
    entry = client.stop_timer(workspace_id, user.id, data)
    if not pretty:
        output_json(entry)
        return
    click.echo(f"Timer stopped: {entry.id}")
    click.echo(f"  Duration: {entry.time_interval.duration}")


@timer.command("delete")
@click.argument("time_entry_id")
@handle_api_errors
def timer_delete(time_entry_id):
    """Delete a time entry by ID."""
    client = get_client()
    workspace_id = get_workspace_id()
    client.delete_time_entry(workspace_id, time_entry_id)
    click.echo(f"Deleted time entry {time_entry_id}")


# ── Time entries ──────────────────────────────────────────────────────


@cli.group()
def entries():
    """List and filter time entries."""


@entries.command("list")
@click.option("--project-id", default=None, help="Filter by project ID.")
@click.option("--description", default=None, help="Filter by description (contains).")
@click.option("--start", default=None, help="Filter entries starting after (ISO 8601).")
@click.option("--end", default=None, help="Filter entries ending before (ISO 8601).")
@click.option("--tag-prefix", default=None, help="Filter entries that have a tag with this name prefix.")
@pretty_option
@handle_api_errors
def entries_list(project_id, description, start, end, tag_prefix, pretty):
    """List time entries for the current user."""
    client = get_client()
    workspace_id = get_workspace_id()
    user = client.get_current_user()
    items = client.list_time_entries(
        workspace_id,
        user.id,
        project=project_id,
        description=description,
        start=start,
        end=end,
    )
    if tag_prefix:
        all_tags = client.list_tags(workspace_id)
        matching_tag_ids = {t.id for t in all_tags if t.name.startswith(tag_prefix)}
        items = [e for e in items if e.tag_ids and set(e.tag_ids) & matching_tag_ids]

    if not pretty:
        output_json(items)
        return

    # Resolve tag names for display
    all_tags = client.list_tags(workspace_id) if any(e.tag_ids for e in items) else []
    tag_map = {t.id: t.name for t in all_tags}

    # Resolve project names for display
    all_projects = client.list_projects(workspace_id) if any(e.project_id for e in items) else []
    project_map = {p.id: p.name for p in all_projects}

    table = Table(title="Time Entries")
    table.add_column("ID", style="bold")
    table.add_column("Description")
    table.add_column("Project")
    table.add_column("Tags")
    table.add_column("Start")
    table.add_column("End")
    table.add_column("Duration")
    for entry in items:
        tags_str = ", ".join(tag_map.get(tid, tid) for tid in (entry.tag_ids or []))
        project_name = project_map.get(entry.project_id, _str(entry.project_id)) if entry.project_id else ""
        table.add_row(
            entry.id,
            _str(entry.description),
            project_name,
            tags_str,
            str(entry.time_interval.start),
            str(entry.time_interval.end) if entry.time_interval.end else "running",
            _str(entry.time_interval.duration),
        )
    console.print(table)
