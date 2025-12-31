# from fastapi import APIRouter, HTTPException
# from app.schemas.user_schema import UserCreate
# from app.db.mongodb import users_collection
# from app.utils.hash import hash_password

# router = APIRouter(prefix="/auth", tags=["Auth"])

# @router.post("/signup")
# def signup(user: UserCreate):

#     existing_user = users_collection.find_one({"email": user.email})
#     if existing_user:
#         raise HTTPException(status_code=400, detail="User already exists")

#     new_user = {
#         "email": user.email,
#         "password": hash_password(user.password),
#         "is_verified": False,
#         "cart": {}   # 👈 cart default empty
#     }

#     users_collection.insert_one(new_user)

#     return {
#         "message": "Signup successful. Verification email sent."
#     }

from fastapi import APIRouter, HTTPException, Depends
from app.schemas.user_schema import UserCreate, UserLogin
from app.db.mongodb import users_collection
from app.utils.hash import hash_password, verify_password
from app.utils.jwt import create_access_token, verify_token

router = APIRouter(prefix="/auth", tags=["Auth"])


# ================= SIGNUP =================
@router.post("/signup")
def signup(user: UserCreate):
    existing_user = users_collection.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = hash_password(user.password)

    new_user = {
        "email": user.email,
        "password": hashed,
        "is_verified": False,
        "cart": {}
    }

    users_collection.insert_one(new_user)
    return {"message": "Signup OK"}


# ================= LOGIN =================
@router.post("/login")
def login(user: UserLogin):
    db_user = users_collection.find_one({"email": user.email})

    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid email or password")

    if not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=400, detail="Invalid email or password")

    token = create_access_token({"sub": db_user["email"]})

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# ================= PROFILE =================
@router.get("/me")
def get_me(current_user_email: str = Depends(verify_token)):
    user = users_collection.find_one(
        {"email": current_user_email},
        {"_id": 0, "password": 0}
    )

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user
