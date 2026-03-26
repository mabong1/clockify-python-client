"""Pydantic models for the Clockify API."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class User(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    name: str
    email: str
    active_workspace: str = Field(alias="activeWorkspace")
    default_workspace: str = Field(alias="defaultWorkspace")
    status: str | None = None


class Workspace(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    name: str


class HourlyRate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    amount: int
    currency: str


class Membership(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    user_id: str = Field(alias="userId")
    hourly_rate: HourlyRate | None = Field(default=None, alias="hourlyRate")
    target_id: str | None = Field(default=None, alias="targetId")
    membership_type: str | None = Field(default=None, alias="membershipType")
    membership_status: str | None = Field(default=None, alias="membershipStatus")


class Project(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    name: str
    color: str | None = None
    client_id: str | None = Field(default=None, alias="clientId")
    client_name: str | None = Field(default=None, alias="clientName")
    workspace_id: str = Field(alias="workspaceId")
    billable: bool = False
    archived: bool = False
    note: str | None = None
    duration: str | None = None
    hourly_rate: HourlyRate | None = Field(default=None, alias="hourlyRate")
    memberships: list[Membership] | None = None
    public: bool = Field(default=True, alias="public")


class CreateProjectRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str
    color: str | None = None
    client_id: str | None = Field(default=None, alias="clientId")
    billable: bool | None = None
    is_public: bool | None = Field(default=None, alias="isPublic")
    note: str | None = None


class Tag(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    name: str
    workspace_id: str = Field(alias="workspaceId")
    archived: bool = False


class TimeInterval(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    start: datetime
    end: datetime | None = None
    duration: str | None = None


class TimeEntry(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    description: str | None = None
    billable: bool = False
    project_id: str | None = Field(default=None, alias="projectId")
    tag_ids: list[str] | None = Field(default=None, alias="tagIds")
    task_id: str | None = Field(default=None, alias="taskId")
    time_interval: TimeInterval = Field(alias="timeInterval")
    workspace_id: str = Field(alias="workspaceId")
    user_id: str = Field(alias="userId")
    is_locked: bool = Field(default=False, alias="isLocked")


class CreateTimeEntryRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    start: str
    end: str | None = None
    description: str | None = None
    project_id: str | None = Field(default=None, alias="projectId")
    tag_ids: list[str] | None = Field(default=None, alias="tagIds")
    billable: bool | None = None


class StopTimeEntryRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    end: str
