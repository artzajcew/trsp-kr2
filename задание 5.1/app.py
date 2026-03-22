from fastapi import FastAPI, Cookie, HTTPException, Response
from pydantic import BaseModel
from uuid import uuid4
from typing import Optional

app = FastAPI()

sessions = {}

users = {
    "user123": "password123",
    "alice": "alice123",
    "bob": "bob123"
}

class LoginData(BaseModel):
    username: str
    password: str

@app.post("/login")
async def login(response: Response, login_data: LoginData):
    if login_data.username not in users or users[login_data.username] != login_data.password:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    session_token = str(uuid4())
    sessions[session_token] = login_data.username
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=3600,
        secure=False
    )
    
    return {"message": "Login successful", "session_token": session_token}

@app.get("/user")
async def get_user(session_token: Optional[str] = Cookie(default=None)):
    if not session_token:
        raise HTTPException(status_code=401, detail={"message": "Unauthorized"})
    
    if session_token not in sessions:
        raise HTTPException(status_code=401, detail={"message": "Unauthorized"})
    
    username = sessions[session_token]
    
    return {
        "username": username,
        "profile": {
            "name": username,
            "status": "active"
        }
    }

@app.post("/logout")
async def logout(response: Response, session_token: Optional[str] = Cookie(default=None)):
    if session_token and session_token in sessions:
        del sessions[session_token]
    
    response.delete_cookie("session_token")
    
    return {"message": "Logout successful"}