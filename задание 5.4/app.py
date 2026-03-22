from fastapi import FastAPI, Header, HTTPException, Request
import re

app = FastAPI()

ACCEPT_LANGUAGE_PATTERN = re.compile(
    r'^[a-zA-Z]{2}(-[a-zA-Z]{2})?(,[a-zA-Z]{2}(-[a-zA-Z]{2})?;q=0\.[0-9]{1,3})*$'
)

def validate_accept_language(accept_language: str) -> bool:
    if not accept_language:
        return False
    
    parts = accept_language.split(',')
    for part in parts:
        part = part.strip()
        if ';q=' in part:
            locale, quality = part.split(';q=')
            if not locale or not quality:
                return False
            try:
                float(quality)
            except ValueError:
                return False
        else:
            if not part:
                return False
    
    return True

@app.get("/headers")
async def get_headers(
    request: Request,
    user_agent: str = Header(None, alias="User-Agent"),
    accept_language: str = Header(None, alias="Accept-Language")
):
    if not user_agent:
        raise HTTPException(
            status_code=400,
            detail="Missing required header: User-Agent"
        )
    
    if not accept_language:
        raise HTTPException(
            status_code=400,
            detail="Missing required header: Accept-Language"
        )
    
    if not validate_accept_language(accept_language):
        raise HTTPException(
            status_code=400,
            detail="Invalid Accept-Language format. Expected format: en-US,en;q=0.9,es;q=0.8"
        )
    
    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language
    }