from fastapi import APIRouter, Depends
from app.utils.jwt import verify_token

router = APIRouter(prefix="/protected", tags=["Protected"])


@router.get("/me")
def read_me(current_user: str = Depends(verify_token)):
    return {
        "message": "You are authorized",
        "user_email": current_user
    }
