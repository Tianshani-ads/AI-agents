from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

app = FastAPI()

@app.get("/")
async def root():
    return {"hello"}

@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

@app.get("/Nin")
async def ragaca_url():
    return {"message": "Success"}

@app.post("/login")
async def login(request:LoginRequest):
    return {"status": "success", "user": request.email}