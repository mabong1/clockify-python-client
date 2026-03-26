"""Clockify API client."""

from __future__ import annotations

from typing import Any

import httpx

from clockify_python_client.models import (
    CreateProjectRequest,
    CreateTimeEntryRequest,
    Project,
    StopTimeEntryRequest,
    Tag,
    TimeEntry,
    User,
    Workspace,
)

BASE_URL = "https://api.clockify.me/api/v1"


class ClockifyClient:
    def __init__(self, api_key: str, *, base_url: str = BASE_URL, timeout: float = 30.0):
        self._client = httpx.Client(
            base_url=base_url,
            headers={"X-Api-Key": api_key, "Content-Type": "application/json"},
            timeout=timeout,
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> ClockifyClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def _request(
        self, method: str, path: str, *, json: Any = None, params: dict[str, Any] | None = None
    ) -> httpx.Response:
        response = self._client.request(method, path, json=json, params=params)
        response.raise_for_status()
        return response

    # ── User ──────────────────────────────────────────────────────────

    def get_current_user(self) -> User:
        response = self._request("GET", "/user")
        return User.model_validate(response.json())

    # ── Workspaces ────────────────────────────────────────────────────

    def list_workspaces(self) -> list[Workspace]:
        response = self._request("GET", "/workspaces")
        return [Workspace.model_validate(item) for item in response.json()]

    # ── Projects ──────────────────────────────────────────────────────

    def list_projects(
        self, workspace_id: str, *, archived: bool | None = None, page: int = 1, page_size: int = 200
    ) -> list[Project]:
        params: dict[str, Any] = {"page": page, "page-size": page_size}
        if archived is not None:
            params["archived"] = str(archived).lower()
        response = self._request("GET", f"/workspaces/{workspace_id}/projects", params=params)
        return [Project.model_validate(item) for item in response.json()]

    def get_project(self, workspace_id: str, project_id: str) -> Project:
        response = self._request("GET", f"/workspaces/{workspace_id}/projects/{project_id}")
        return Project.model_validate(response.json())

    def create_project(self, workspace_id: str, data: CreateProjectRequest) -> Project:
        json_data = data.model_dump(mode="json", by_alias=True, exclude_none=True)
        response = self._request("POST", f"/workspaces/{workspace_id}/projects", json=json_data)
        return Project.model_validate(response.json())

    def delete_project(self, workspace_id: str, project_id: str) -> None:
        self._request("DELETE", f"/workspaces/{workspace_id}/projects/{project_id}")

    # ── Tags ──────────────────────────────────────────────────────────

    def list_tags(self, workspace_id: str, *, page: int = 1, page_size: int = 200) -> list[Tag]:
        params: dict[str, Any] = {"page": page, "page-size": page_size}
        response = self._request("GET", f"/workspaces/{workspace_id}/tags", params=params)
        return [Tag.model_validate(item) for item in response.json()]

    # ── Time entries ──────────────────────────────────────────────────

    def list_time_entries(
        self,
        workspace_id: str,
        user_id: str,
        *,
        project: str | None = None,
        description: str | None = None,
        start: str | None = None,
        end: str | None = None,
        page: int = 1,
        page_size: int = 200,
    ) -> list[TimeEntry]:
        params: dict[str, Any] = {"page": page, "page-size": page_size}
        if project is not None:
            params["project"] = project
        if description is not None:
            params["description"] = description
        if start is not None:
            params["start"] = start
        if end is not None:
            params["end"] = end
        response = self._request("GET", f"/workspaces/{workspace_id}/user/{user_id}/time-entries", params=params)
        return [TimeEntry.model_validate(item) for item in response.json()]

    def start_timer(self, workspace_id: str, data: CreateTimeEntryRequest) -> TimeEntry:
        json_data = data.model_dump(mode="json", by_alias=True, exclude_none=True)
        response = self._request("POST", f"/workspaces/{workspace_id}/time-entries", json=json_data)
        return TimeEntry.model_validate(response.json())

    def stop_timer(self, workspace_id: str, user_id: str, data: StopTimeEntryRequest) -> TimeEntry:
        json_data = data.model_dump(mode="json", by_alias=True, exclude_none=True)
        response = self._request("PATCH", f"/workspaces/{workspace_id}/user/{user_id}/time-entries", json=json_data)
        return TimeEntry.model_validate(response.json())

    def delete_time_entry(self, workspace_id: str, time_entry_id: str) -> None:
        self._request("DELETE", f"/workspaces/{workspace_id}/time-entries/{time_entry_id}")
