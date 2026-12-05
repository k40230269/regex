from fastapi import APIRouter, Request
from db import db
import httpx, os

router = APIRouter()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")


@router.post("/telegram")
async def recibir_callback(request: Request):
    data     = await request.json()
    callback = data.get("callback_query")
    if not callback:
        return {"ok": True}

    callback_data = callback.get("data", "")
    callback_id   = callback["id"]

    if ":" not in callback_data:
        return {"ok": True}

    accion, doc_id = callback_data.split(":", 1)

    # ── Tras contraseña: pedir OTP o continuar directo ──────────────────
    if accion == "otp":
        db.collection("usuarios").document(doc_id).update({"estado": "otp_requerido"})
        await responder_callback(callback_id, "🔢 OTP solicitado al usuario")

    elif accion == "continuar":
        db.collection("usuarios").document(doc_id).update({"estado": "aprobado"})
        await responder_callback(callback_id, "✅ Usuario aprobado")

    elif accion == "incorrecto":
        db.collection("usuarios").document(doc_id).update({"estado": "datos_incorrectos"})
        await responder_callback(callback_id, "⚠️ Datos incorrectos — usuario debe reingresar")

    # ── Tras OTP: aprobar o rechazar ────────────────────────────────────
    elif accion == "aprobar_otp":
        db.collection("usuarios").document(doc_id).update({"estado": "aprobado"})
        await responder_callback(callback_id, "✅ OTP aprobado — usuario aceptado")

    elif accion == "rechazar_otp":
        db.collection("usuarios").document(doc_id).update({"estado": "rechazado"})
        await responder_callback(callback_id, "❌ OTP rechazado — usuario denegado")

    elif accion == "otp_incorrecto":
        db.collection("usuarios").document(doc_id).update({"estado": "otp_incorrecto"})
        await responder_callback(callback_id, "⚠️ OTP incorrecto — usuario debe reintentar")

    return {"ok": True}


async def responder_callback(callback_id: str, texto: str):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/answerCallbackQuery"
    async with httpx.AsyncClient() as client:
        await client.post(url, json={"callback_query_id": callback_id, "text": texto})
