from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
import bcrypt
from datetime import datetime, timedelta
from jose import jwt
from storage.mongo_client import db

SECRET_KEY = "secretkey123"
ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_HOURS = 48
REFRESH_TOKEN_EXPIRE_DAYS = 7

router = APIRouter()

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    email = form_data.username   # username = email
    password = form_data.password

    # 1️⃣ Find user
    user = db.users.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # 2️⃣ Check verification
    if not user.get("is_verified", False):
        raise HTTPException(status_code=403, detail="Email not verified")

    # 3️⃣ Check password
    if not bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
        raise HTTPException(status_code=401, detail="Incorrect password")

    # 4️⃣ Access token
    access_payload = {
        "sub": str(user["_id"]),
        "email": user["email"],
        "role": user["role"],
        "exp": datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)

    }

    access_token = jwt.encode(access_payload, SECRET_KEY, algorithm=ALGORITHM)

    # 5️⃣ Refresh token
    refresh_payload = {
        "sub": str(user["_id"]),
        "type": "refresh",
        "exp": datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    }

    refresh_token = jwt.encode(refresh_payload, SECRET_KEY, algorithm=ALGORITHM)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }
