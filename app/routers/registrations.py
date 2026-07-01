from fastapi import APIRouter, HTTPException
from sqlmodel import select
from typing import List
from app.models.registration import Registration
from app.data import SessionDep

# Router per le operazioni sulle registrazioni, con prefisso /registrations
router = APIRouter(prefix="/registrations", tags=["registrations"])


# Restituisce tutte le registrazioni presenti nel database
@router.get("", response_model=List[Registration], include_in_schema=False)
@router.get("/", response_model=List[Registration])
async def get_registrations(session: SessionDep):
    registrations = session.exec(select(Registration)).all()
    return registrations


# Elimina una registrazione specifica in base a username ed event_id
@router.delete("", response_model=str, include_in_schema=False)
@router.delete("/", response_model=str)
async def delete_registrations(username: str, event_id: int, session: SessionDep):
    # Crea la chiave primaria composta da username e event_id
    request = (username, event_id)

    # Recupera la registrazione dal database
    registration = session.get(Registration, request)

    # Se non esiste, restituisce errore 404
    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")

    # Elimina la registrazione dal database e conferma
    session.delete(registration)
    session.commit()
    return "the registration is successfully deleted"
