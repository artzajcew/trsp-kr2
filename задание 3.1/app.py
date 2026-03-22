from fastapi import FastAPI
from models import UserCreate

my_application = FastAPI()

@my_application.post('/create_user')
async def root(user: UserCreate):
    user_data = {
        "name": user.name,
        "email": user.email,
        "age": user.age,
        "is_subscribed": user.is_subscribed
    }
    return user_data