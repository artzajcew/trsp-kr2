from fastapi import FastAPI, HTTPException, Request, Depends, Response
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
import re

app = FastAPI()

class CommonHeaders(BaseModel):
    user_agent: str = Field(..., alias="User-Agent")
    accept_language: str = Field(..., alias="Accept-Language")
    
    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, value: str) -> str:
        if not value:
            raise ValueError("Accept-Language header cannot be empty")
        
        parts = value.split(',')
        if not parts:
            raise ValueError("Invalid Accept-Language format")
        
        for part in parts:
            part = part.strip()
            if ';q=' in part:
                locale, quality = part.split(';q=')
                if not locale or not quality:
                    raise ValueError("Invalid Accept-Language format: malformed quality value")
                try:
                    q_value = float(quality)
                    if not (0 <= q_value <= 1):
                        raise ValueError("Quality value must be between 0 and 1")
                except ValueError:
                    raise ValueError("Invalid Accept-Language format: quality value must be a number")
        
        return value
    
    @field_validator("user_agent")
    @classmethod
    def validate_user_agent(cls, value: str) -> str:
        if not value:
            raise ValueError("User-Agent header cannot be empty")
        return value

async def extract_common_headers(request: Request) -> CommonHeaders:
    user_agent = request.headers.get("User-Agent")
    accept_language = request.headers.get("Accept-Language")
    
    if not user_agent:
        raise HTTPException(status_code=400, detail="Missing required header: User-Agent")
    
    if not accept_language:
        raise HTTPException(status_code=400, detail="Missing required header: Accept-Language")
    
    try:
        headers = CommonHeaders(
            User-Agent=user_agent,
            Accept-Language=accept_language
        )
        return headers
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/headers")
async def get_headers(headers: CommonHeaders = Depends(extract_common_headers)):
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }

@app.get("/info")
async def get_info(headers: CommonHeaders = Depends(extract_common_headers), response: Response):
    current_time = datetime.utcnow().isoformat()
    response.headers["X-Server-Time"] = current_time
    
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }