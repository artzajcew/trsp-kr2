from fastapi import FastAPI, Cookie, HTTPException, Response, Request
from pydantic import BaseModel
from uuid import uuid4
from typing import Optional, Dict
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import time
import os
from datetime import datetime

app = FastAPI()

SECRET_KEY = os.environ.get("SECRET_KEY", "my-super-secret-key-change-in-production")
serializer = URLSafeTimedSerializer(SECRET_KEY)

users_db = {
    "user123": {"username": "user123", "password": "password123", "name": "John Doe"},
    "alice": {"username": "alice", "password": "alice123", "name": "Alice Smith"}
}

username_to_user_id: Dict[str, str] = {}

class LoginData(BaseModel):
    username: str
    password: str

class SessionData:
    
    @staticmethod
    def create_token(user_id: str, timestamp: int = None) -> str:
        if timestamp is None:
            timestamp = int(time.time())
        
        data = f"{user_id}.{timestamp}"
        signature = serializer.dumps(data)
        return signature
    
    @staticmethod
    def verify_token(token: str) -> tuple[Optional[str], Optional[int]]:
        try:
            data = serializer.loads(token, max_age=None)
            parts = data.split('.')
            if len(parts) != 2:
                return None, None
            
            user_id = parts[0]
            timestamp = int(parts[1])
            return user_id, timestamp
            
        except (BadSignature, ValueError, TypeError):
            return None, None

@app.post("/login")
async def login(response: Response, login_data: LoginData):
    user_id = None
    for uid, user_data in users_db.items():
        if user_data["username"] == login_data.username and user_data["password"] == login_data.password:
            user_id = uid
            break
    
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    username_to_user_id[login_data.username] = user_id
    
    current_time = int(time.time())
    session_token = SessionData.create_token(user_id, current_time)
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=300,
        secure=False
    )
    
    return {
        "message": "Login successful",
        "user_id": user_id,
        "login_time": datetime.fromtimestamp(current_time).isoformat()
    }

@app.get("/profile")
async def get_profile(response: Response, request: Request, session_token: Optional[str] = Cookie(default=None)):
    if not session_token:
        raise HTTPException(status_code=401, detail={"message": "Unauthorized"})
    
    user_id, token_timestamp = SessionData.verify_token(session_token)
    
    if not user_id or token_timestamp is None:
        raise HTTPException(status_code=401, detail={"message": "Invalid session"})
    
    current_time = int(time.time())
    time_since_last_activity = current_time - token_timestamp
    
    if time_since_last_activity > 300:
        raise HTTPException(status_code=401, detail={"message": "Session expired"})
    
    user_data = users_db.get(user_id)
    if not user_data:
        raise HTTPException(status_code=401, detail={"message": "Invalid session"})
    
    update_session = False
    
    if time_since_last_activity >= 180 and time_since_last_activity < 300:
        update_session = True
        new_timestamp = current_time
        new_token = SessionData.create_token(user_id, new_timestamp)
        
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            max_age=300,
            secure=False
        )
    elif time_since_last_activity < 180:
        update_session = False
        new_timestamp = token_timestamp
    
    response_data = {
        "user_id": user_id,
        "username": user_data["username"],
        "name": user_data["name"],
        "session": {
            "last_activity": datetime.fromtimestamp(token_timestamp).isoformat(),
            "time_since_last_activity": time_since_last_activity,
            "session_updated": update_session,
            "new_expiry": datetime.fromtimestamp(current_time + 300).isoformat() if update_session else None
        }
    }
    
    return response_data

@app.post("/logout")
async def logout(response: Response, session_token: Optional[str] = Cookie(default=None)):
    response.delete_cookie("session_token")
    return {"message": "Logout successful"}