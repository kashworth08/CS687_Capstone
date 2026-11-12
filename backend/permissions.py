from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from backend.auth import verify_microsoft_token
from backend.database import get_db
from backend.models import User

# System roles
HR_ADMIN = "HR Administrator"
HR_REP = "HR Representative"
BUSINESS_MANAGER = "Manager"
EMPLOYEE = "Employee"

def get_current_user(
    microsoft_user = Depends(verify_microsoft_token),
    db: Session = Depends(get_db)
):
    microsoft_id = microsoft_user.get("oid")

    user = db.query(User).filter(
        User.microsoft_id == microsoft_id
    ).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code = 403,
            detail = "No active HR system account found."
        )
    return user

def require_roles(*allowed_roles):
    def role_checker(
        current_user: User = Depends(get_current_user)
    ):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code = 403,
                detail = "You do not have permission to access this resource."
            )
        return current_user
    return role_checker