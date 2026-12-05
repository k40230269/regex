from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from routers import telegram_webhook, login
from dotenv import load_dotenv
from db import db
import uvicorn

load_dotenv()

app = FastAPI(title="Marketplace Financiero")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
templates = Jinja2Templates(directory="frontend/templates")


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/password")
def password_page(request: Request):
    return templates.TemplateResponse("password.html", {"request": request})

@app.get("/otp/{doc_id}")
def otp_page(request: Request, doc_id: str):
    cedula = ""
    if db is not None:
        try:
            snap = db.collection("usuarios").document(doc_id).get()
            if snap.exists:
                cedula = snap.to_dict().get("cedula", "")
        except Exception:
            pass
    return templates.TemplateResponse("otp.html", {"request": request, "doc_id": doc_id, "cedula": cedula})

@app.get("/loading/{doc_id}")
def loading(request: Request, doc_id: str):
    response = templates.TemplateResponse("loading.html", {"request": request, "doc_id": doc_id})
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response

@app.get("/resultado/{estado}")
def resultado(request: Request, estado: str):
    return templates.TemplateResponse("resultado.html", {"request": request, "estado": estado})


app.include_router(login.router, prefix="/api")
app.include_router(telegram_webhook.router, prefix="/webhook")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
