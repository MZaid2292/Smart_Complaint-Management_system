"""Pydantic response/request schemas (the API's public contract)."""

import uuid

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    database: str


class MeResponse(BaseModel):
    id: uuid.UUID
    email: str | None
    # citizen | contractor | municipal_admin | inspector | finance, or None if
    # the profile row does not exist yet.
    role: str | None
