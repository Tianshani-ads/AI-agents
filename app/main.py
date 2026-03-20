from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.auth.schemas import LoginRequest, RegisterRequest
from app.auth.router import router as auth_router
from app.database import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Cleanup on shutdown
    await engine.dispose()


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)

@app.get("/")
async def root():
    return {"hello"}
#
# @app.get("/hello/{name}")
# async def say_hello(name: str):
#     return {"message": f"Hello {name}"}
#
# @app.get("/Nin")
# async def ragaca_url():
#     return {"message": "Success"}
#
# @app.post("/login")
# async def login(request:LoginRequest):
#     return {"user": request.email, "password": request.password}
#
# @app.post("register")
# async def register(request:RegisterRequest):
