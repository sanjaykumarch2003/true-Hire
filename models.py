from datetime import datetime, timedelta
from typing import Optional
from sqlmodel import SQLModel, Field, create_engine, Session


def local_time():
    # UTC + 5:30 (IST), matching the original project's convention
    return datetime.utcnow() + timedelta(hours=5, minutes=30)


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True, max_length=30)
    password_hash: str


class ScanRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    job_text: str
    verdict: str          # "Real" or "Fake"
    confidence: float
    timestamp: datetime = Field(default_factory=local_time)


DATABASE_URL = "sqlite:///./truehire.db"
engine = create_engine(DATABASE_URL, echo=False)


def init_db():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
