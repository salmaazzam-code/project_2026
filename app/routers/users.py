
from fastapi import APIRouter, HTTPException
from typing import List
from sqlmodel import select, delete
from app.models.user import User, UserCreate
from app.models.registration import Registration
from app.data import SessionDep

# Inizializzazione del router con prefisso /users e gruppo "users" per la documentazione Swagger
router = APIRouter(prefix="/users", tags=["users"])

# Endpoint per ottenere la lista di tutti gli utenti nel database
@router.get("", response_model=List[User], include_in_schema=False)
@router.get("/", response_model=List[User])
async def list_users(session: SessionDep) -> List[User]:
    users = session.exec(select(User)).all()
    return list(users)

# Endpoint per creare un nuovo utente
@router.post("", response_model=User, status_code=201, include_in_schema=False)
@router.post("/", response_model=User, status_code=201)
async def create_user(new_user: UserCreate, session: SessionDep) -> User:
    # Controlla se esiste già uno user con lo stesso username
    existing_user = session.exec(select(User).where(User.username == new_user.username)).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    # Crea l'oggetto User a partire dai dati ricevuti
    user = User(**new_user.dict())
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

# Endpoint per cancellare tutti gli utenti e le loro registrazioni
@router.delete("", response_model=str, include_in_schema=False)
@router.delete("/", response_model=str)
async def delete_all_users(session: SessionDep) -> None:
    # Elimina prima tutte le registrazioni utente
    session.exec(delete(Registration))
    # Elimina tutti gli utenti dal database
    session.exec(delete(User))
    session.commit()
    return "All users and related registrations successfully deleted"

# Endpoint per ottenere un singolo utente tramite username
@router.get("/{username}", response_model=User)
async def created_user(session: SessionDep, username: str):
    user = session.get(User, username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Endpoint per eliminare un utente specifico e tutte le sue registrazioni
@router.delete("/{username}", response_model=str)
async def delete_user(username: str, session: SessionDep):
    user = session.get(User, username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Cancella prima tutte le registrazioni collegate all'utente
    registrations = session.exec(select(Registration).where(Registration.username == username)).all()
    for reg in registrations:
        session.delete(reg)

    # Cancella l'utente dal database
    session.delete(user)
    session.commit()
    return f"User '{username}' successfully deleted"
