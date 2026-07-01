



from sqlmodel import create_engine, SQLModel, Session, select
from typing import Annotated
from fastapi import Depends
import os
from faker import Faker
from app.config import config
# TODO: remember to import all the DB models here
from app.models.registration import Registration  # NOQA

# Import aggiuntivi dei tuoi modelli personalizzati
from app.models.event import Event, EventForm
from app.models.user import User


sqlite_file_name = config.root_dir / "data/database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"
connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args, echo=True)


def init_database() -> None:
    ds_exists = os.path.isfile(sqlite_file_name)
    SQLModel.metadata.create_all(engine)
    if not ds_exists:
        f = Faker("it_IT")
        with Session(engine) as session:
            # TODO: (optional) initialize the database with fake data
            # Se il database non esiste, viene inizializzato con dati finti usando Faker

            # Creazione di 10 utenti fittizi
            users = [
                User(
                    username=f.user_name(),  # Nome utente generato casualmente
                    name=f.name(),  # Nome completo casuale
                    email=f.email()  # Email casuale
                )
                for _ in range(10)
            ]
            # Inserimento utenti nella tabella e commit sul DB
            session.add_all(users)
            session.commit()

            # Creazione di 10 eventi fittizi
            events = [
                Event(
                    title=f.catch_phrase(),  # Titolo accattivante (frase commerciale)
                    description=f.text(),  # Descrizione testuale casuale
                    date=f.date_time_this_year(),  # Data dell'evento entro quest'anno
                    location=f.city()  # Città casuale
                )
                for _ in range(10)
            ]
            # Inserimento eventi nella tabella e commit sul DB
            session.add_all(events)
            session.commit()



def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
