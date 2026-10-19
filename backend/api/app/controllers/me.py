from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import CurrentUser, get_current_user
from app.schemas import MeResponse
from app.services.profile_service import get_role

router = APIRouter(tags=["auth"])


@router.get("/me", response_model=MeResponse)
def read_me(
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MeResponse:
    """The signed-in user's id and email (from the verified JWT) and their
    trusted role (from public.profiles)."""
    return MeResponse(id=user.id, email=user.email, role=get_role(db, user.id))
