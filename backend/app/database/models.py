from sqlalchemy import Column, Float, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

class DocumentRecord(Base):
    __tablename__ = 'documents'
    id = Column(String, primary_key=True)
    filename = Column(String, nullable=False)
    sha256 = Column(String, nullable=False, unique=True)
    chunk_count = Column(Integer, nullable=False, default=0)

class ChunkRecord(Base):
    __tablename__ = 'chunks'
    id = Column(String, primary_key=True)
    document_id = Column(String, nullable=False, index=True)
    filename = Column(String, nullable=False)
    page_number = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
