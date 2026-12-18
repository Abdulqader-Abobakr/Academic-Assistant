from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

path = settings.path(settings.sqlite_db_path)
path.parent.mkdir(parents=True, exist_ok=True)
engine = create_engine(f"sqlite:///{path}", connect_args={'check_same_thread': False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

from app.database.models import Base

def init_db():
    Base.metadata.create_all(engine)
