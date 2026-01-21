from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from database import Base


class Pokemon(Base):
    __tablename__ = "pokemon"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True, nullable=False)
    pokemon_type = Column(String(20), nullable=False)
    secondary_type = Column(String(20), nullable=True)
    hp = Column(Integer, nullable=False)
    attack = Column(Integer, default=50)
    defense = Column(Integer, default=50)
    speed = Column(Integer, default=50)
    description = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
