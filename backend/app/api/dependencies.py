from fastapi import HTTPException


def get_current_user():
    raise HTTPException(
        status_code=501,
        detail="Authentication not implemented",
    )


def require_admin():
    raise HTTPException(
        status_code=501,
        detail="Authorization not implemented",
    )
