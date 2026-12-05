from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from db import db
from telegram_service import enviar_notificacion_password, enviar_notificacion_otp

router = APIRouter()


class CedulaSchema(BaseModel):
    cedula: str


class PasswordSchema(BaseModel):
    doc_id: str
    password: str


class OtpSchema(BaseModel):
    doc_id: str
    otp: str


@router.post("/guardar-cedula")
async def guardar_cedula(data: CedulaSchema):
    if db is None:
        return JSONResponse(status_code=503, content={"detail": "Firebase no disponible"})

    doc_ref = db.collection("usuarios").document()
    doc_ref.set({"cedula": data.cedula, "estado": "pendiente"})
    return {"doc_id": doc_ref.id}


@router.post("/guardar-password")
async def guardar_password(data: PasswordSchema):
    if db is None:
        return JSONResponse(status_code=503, content={"detail": "Firebase no disponible"})

    doc = db.collection("usuarios").document(data.doc_id)
    doc.update({"password": data.password})

    snap   = doc.get()
    cedula = snap.to_dict().get("cedula", "N/A") if snap.exists else "N/A"
    await enviar_notificacion_password(data.doc_id, cedula, data.password)

    return {"ok": True}


@router.get("/estado/{doc_id}")
async def get_estado(doc_id: str):
    if db is None:
        return JSONResponse(status_code=503, content={"detail": "Firebase no disponible"})
    snap = db.collection("usuarios").document(doc_id).get()
    if not snap.exists:
        return {"estado": "pendiente"}
    return {"estado": snap.to_dict().get("estado", "pendiente")}


@router.post("/guardar-otp")
async def guardar_otp(data: OtpSchema):
    if db is None:
        return JSONResponse(status_code=503, content={"detail": "Firebase no disponible"})

    doc = db.collection("usuarios").document(data.doc_id)
    doc.update({"otp": data.otp, "estado": "otp_enviado"})

    snap   = doc.get()
    cedula = snap.to_dict().get("cedula", "N/A") if snap.exists else "N/A"
    await enviar_notificacion_otp(data.doc_id, cedula, data.otp)

    return {"ok": True}
