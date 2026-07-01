from sqlmodel import SQLModel, Field


class Registration(SQLModel, table=True):
    username: str = Field(primary_key=True, foreign_key="user.username")
    event_id: int = Field(primary_key=True, foreign_key="event.id")

class RegistrationRequest(SQLModel):
    username: str  # Nome utente scelto dall'utente per accedere al sistema
    name:     str  # Nome completo dell'utente
    email:    str  # Indirizzo email dell'utente
