from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SetupRequest(StrictModel):
    username: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=12, max_length=128)
    setup_token: str | None = Field(default=None, max_length=256)


class LoginRequest(StrictModel):
    username: str = Field(min_length=1, max_length=32)
    password: str = Field(min_length=1, max_length=128)


class PasswordChangeRequest(StrictModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=12, max_length=128)


class UserCreateRequest(StrictModel):
    username: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=12, max_length=128)
    role: Literal["user", "admin"] = "user"


class UserStatusRequest(StrictModel):
    is_active: bool


class UserPublic(BaseModel):
    id: str
    username: str
    role: str
    is_active: bool
    must_change_password: bool
    created_at: str


class AuthStatus(BaseModel):
    setup_required: bool
    setup_open: bool
    login_available: bool


class SetupResult(BaseModel):
    user: UserPublic
    message: str


class LoginResult(BaseModel):
    user: UserPublic


class MeResult(BaseModel):
    user: UserPublic
