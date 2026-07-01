from fastapi import APIRouter, HTTPException, Path
from fastapi.templating import Jinja2Templates
from app.config import config

from sqlmodel import select, delete

from typing import List, Annotated
from app.models.event import Event, EventForm
from app.models.registration import Registration, RegistrationRequest
from app.models.user import User
from app.data import SessionDep

router = APIRouter(prefix='/events')
templates = Jinja2Templates(directory=config.root_dir / "templates")


@router.get("", response_model=List[Event], include_in_schema=False)
@router.get("/", response_model=List[Event])
async def get_events(session: SessionDep) -> List[Event]:
    # Recupera tutti gli eventi presenti nel database
    try:
        statement = select(Event)
        events: List[Event] = session.exec(statement).all()
        return events
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500,detail=f"Error retrieving events: {e}")

@router.post("", response_model=str, status_code=201, include_in_schema=False)
@router.post("/", response_model=str, status_code=201)
async def create_event(session: SessionDep, event: EventForm) -> str:
    # Crea un nuovo evento a partire dai dati ricevuti dal client
    try:
        new_event = Event(**event.dict())
        session.add(new_event)
        session.commit()
        session.refresh(new_event)
        return f"Event \'{event.title}\' successfully added!"
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500,detail=f"Error creating event: {e}")

@router.delete("", response_model=str, include_in_schema=False)
@router.delete("/", response_model=str)
async def delete_all_events(session: SessionDep) -> str:
    # Elimina tutti gli eventi e le relative registrazioni dal database
    try:
        session.exec(delete(Registration))
        session.exec(delete(Event))
        session.commit()
        return "All events and related registrations are succesfully deleted!"
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500,detail=f"Error deleting all events: {e}")

@router.get("/{event_id}", response_model=Event)
async def get_event_by_id(session: SessionDep, event_id: int, title="Event ID") -> Event:
    # Recupera un evento specifico tramite il suo ID
    try:
        event = session.get(Event, event_id)
        if not event:
            raise HTTPException(status_code=404, detail=f"Event with id {event_id} not found")
        return event
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Error retrieving event: {e}")

@router.put("/{event_id}", response_model=str)
async def update_event_by_id(session: SessionDep, event_id: Annotated[int, Path(description="ID of the event to update")], updated_event: EventForm, title="Event ID") -> str:
    # Aggiorna un evento esistente con i nuovi dati forniti
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail=f"Event with id {event_id} not found")
    try:
        former_title = event.title
        event.title = updated_event.title
        event.description = updated_event.description
        event.date = updated_event.date
        event.location = updated_event.location
        session.add(event)
        session.commit()
        session.refresh(event)
        return f"Event \'{former_title}\' successfully updated!"
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating event: {e}")

@router.delete("/{event_id}", response_model=str)
async def delete_event_by_id(session : SessionDep, event_id: Annotated[int, Path(description="ID of the event to kill")]) -> str:
    # Elimina un evento specifico e tutte le sue registrazioni associate
    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail=f"Event with id {event_id} not found")
    try:
        session.exec(delete(Registration).where(Registration.event_id == event_id))
        session.delete(event)
        session.commit()
        return f"Event \'{event.title}\' successfully deleted!"
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete event: {e}")


@router.post("/{event_id}/register", response_model=Registration, status_code=201)
async def register_event(event_id: int, reg_req: RegistrationRequest, session: SessionDep):
    # Registra un utente a un evento. Se l'utente non esiste, viene creato.
    # Evita registrazioni duplicate.

    user = session.get(User, reg_req.username)
    if not user:
        user = User(username=reg_req.username, name=reg_req.name, email=reg_req.email)
        session.add(user)
    else:
        user.name = reg_req.name
        user.email = reg_req.email

    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    session.commit()
    session.refresh(user)

    key = (user.username, event_id)
    if session.get(Registration, key):
        raise HTTPException(status_code=409, detail="Already registered")

    db_reg = Registration(username=user.username, event_id=event_id)
    session.add(db_reg)
    session.commit()
    session.refresh(db_reg)

    return db_reg
