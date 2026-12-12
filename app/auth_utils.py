from fastapi import Request, HTTPException, status, Depends

def get_current_user(request: Request):
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="لطفاً ابتدا وارد سیستم شوید."
        )
    return user_id

def require_admin(request: Request):
    role = request.session.get("role")
    if role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="شما دسترسی به این بخش را ندارید."
        )
    return True