from sqlmodel import SQLModel, Field  # Importa la base per i modelli e il campo per definire proprietà come primary_key
from datetime import datetime  # Importa il tipo datetime per gestire date e orari

# Modello che rappresenta una tabella del database per gli eventi
class Event(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)  # Chiave primaria della tabella, opzionale per permettere l'autoincremento
    title: str  # Titolo dell'evento
    description: str  # Descrizione testuale dell'evento
    date: datetime  # Data e ora in cui si svolge l'evento
    location: str  # Luogo dell'evento

# Modello usato per la validazione dei dati in input, ad esempio nei form o nelle richieste API
class EventForm(SQLModel):
    title: str  # Titolo dell'evento fornito dall'utente
    description: str  # Descrizione fornita dall'utente
    date: datetime  # Data e ora fornite dall'utente
    location: str  # Luogo specificato dall'utente
