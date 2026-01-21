from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime


class PokemonType(str, Enum):
    FIRE = "fire"
    WATER = "water"
    GRASS = "grass"
    ELECTRIC = "electric"
    PSYCHIC = "psychic"
    NORMAL = "normal"
    FIGHTING = "fighting"
    FLYING = "flying"
    POISON = "poison"
    GROUND = "ground"
    ROCK = "rock"
    BUG = "bug"
    GHOST = "ghost"
    DRAGON = "dragon"
    ICE = "ice"
    STEEL = "steel"
    FAIRY = "fairy"


class PokemonBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    pokemon_type: PokemonType
    secondary_type: Optional[PokemonType] = None
    hp: int = Field(..., ge=1, le=255)
    attack: int = Field(50, ge=1, le=255)
    defense: int = Field(50, ge=1, le=255)
    speed: int = Field(50, ge=1, le=255)
    description: Optional[str] = Field(None, max_length=500)


class PokemonCreate(PokemonBase):
    pass


class PokemonUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    pokemon_type: Optional[PokemonType] = None
    secondary_type: Optional[PokemonType] = None
    hp: Optional[int] = Field(None, ge=1, le=255)
    attack: Optional[int] = Field(None, ge=1, le=255)
    defense: Optional[int] = Field(None, ge=1, le=255)
    speed: Optional[int] = Field(None, ge=1, le=255)
    description: Optional[str] = Field(None, max_length=500)


class Pokemon(PokemonBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PokemonList(BaseModel):
    total: int
    count: int
    skip: int
    limit: int
    pokemon: List[Pokemon]


class Message(BaseModel):
    message: str
    detail: Optional[str] = None
