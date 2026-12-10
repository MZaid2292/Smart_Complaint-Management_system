"""Profile lookups. The role logic mirrors the database's private.has_role():

    SELECT EXISTS (SELECT 1 FROM public.profiles p
                   WHERE p.id = auth.uid() AND p.role = ANY(allowed_roles))

i.e. the trusted role is public.profiles.role for the authenticated user id.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Profile

# Exact values allowed by the profiles_role_check constraint.
ROLES = frozenset({"citizen", "contractor", "municipal_admin", "inspector", "finance"})


def get_role(db: Session, user_id: uuid.UUID) -> str | None:
    """The user's trusted role, or None if no profile row exists."""
    return db.scalar(select(Profile.role).where(Profile.id == user_id))
