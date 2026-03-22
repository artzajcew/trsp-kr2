from fastapi import FastAPI, Cookie, HTTPException, Response
from pydantic import BaseModel
from uuid import uuid4
from typing import Optional
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import os

app = FastAPI()

SECRET_KEY = os.environ.get("SECRET_KEY", "my-super-secret-key-change-in-production")
serializer = URLSafeTimedSerializer(SECRET_KEY)

users = {
    "user123": "password123",
    "alice": "alice123"
}

class LoginData(BaseModel):
    username: str
    password: str

@app.post("/login")
async def login(response: Response, login_data: LoginData):
    if login_data.username not in users or users[login_data.username] != login_data.password:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    user_id = str(uuid4())
    session_token = serializer.dumps(user_id)
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=3600,
        secure=False
    )
    
    return {"message": "Login successful", "user_id": user_id}

@app.get("/profile")
async def get_profile(session_token: Optional[str] = Cookie(default=None)):
    if not session_token:
        raise HTTPException(status_code=401, detail={"message": "Unauthorized"})
    
    try:
        user_id = serializer.loads(session_token, max_age=3600)
        
        return {
            "user_id": user_id,
            "profile": {
                "name": "User from session",
                "status": "active"
            }
        }
        
    except SignatureExpired:
        raise HTTPException(status_code=401, detail={"message": "Session expired"})
    except BadSignature:
        raise HTTPException(status_code=401, detail={"message": "Invalid session"})