from fastapi import FastAPI
from app.routers import auth, protected,cart
from dotenv import load_dotenv
load_dotenv()


app = FastAPI()

app.include_router(auth.router)
app.include_router(protected.router)
app.include_router(cart.router)