from sqlmodel import SQLModel, Field  # Importa SQLModel per i modelli e Field per definire proprietà avanzate dei campi
from datetime import datetime  # (Non utilizzato qui, ma utile se serviranno date nei modelli futuri)

# Modello che rappresenta la tabella 'User' nel database
class User(SQLModel, table=True):
    username: str = Field(primary_key=True)  # Campo chiave primaria: identifica in modo univoco l'utente
    name : str  # Nome completo dell'utente
    email: str  # Indirizzo email dell'utente

# Modello usato per la creazione di un nuovo utente (ad esempio tramite una richiesta API)
class UserCreate(SQLModel):
    username: str  # Username da registrare
    name: str  # Nome fornito al momento della creazione
    email: str  # Email fornita al momento della creazione
