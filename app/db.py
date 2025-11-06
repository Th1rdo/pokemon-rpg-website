from sqlmodel import create_engine, SQLModel, Session
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "pokemvp.sqlite"
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    return Session(engine)