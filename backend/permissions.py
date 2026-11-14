from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from backend.auth import verify_microsoft_token
from backend.database import get_db
from backend.models import User

# System roles
HR_ADMIN = "HR Administrator"
HR_REP = "HR Representative"
BUSINESS_MANAGER = "Business Manager"
EMPLOYEE = "Employee"

def get_current_user(
    microsoft_user = Depends(verify_microsoft_token),
    db: Session = Depends(get_db)
):
    microsoft_id = microsoft_user.get("oid")

    email = (
        microsoft_user.get("email")
        or microsoft_user.get("preferred_username")
    )

    if not microsoft_id or not email:
        raise HTTPException(
            status_code = 401,
            detail = "Microsoft account information is incomplete."
        )

    # Check if account is already linked
    user = db.query(User).filter(
        User.microsoft_id == microsoft_id
    ).first()

    if user:
        if not user.is_active:
            raise HTTPException(
                status_code = 403,
                detail = "No active HR system account found."
            )

        return user

    # Find existing account with pre-created email
    user = db.query(User).filter(
        User.email.ilike(email.strip())
    ).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code = 403,
            detail = "No active HR system account found."
        )

    # Prohibit overwriting Microsoft ID linked to other accounts
    if user.microsoft_id and user.microsoft_id != microsoft_id:
        raise HTTPException(
            status_code = 403,
            detail = "HR account is already linked to another Microsoft account."
        )

    # Link Microsoft to existing HR account
    user.microsoft_id = microsoft_id
    db.commit()
    db.refresh(user)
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