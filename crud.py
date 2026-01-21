from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional, List
import models, schemas


def create_pokemon(db: Session, pokemon: schemas.PokemonCreate) -> models.Pokemon:
    db_pokemon = models.Pokemon(
        name=pokemon.name,
        pokemon_type=pokemon.pokemon_type.value,
        secondary_type=pokemon.secondary_type.value if pokemon.secondary_type else None,
        hp=pokemon.hp, attack=pokemon.attack,
        defense=pokemon.defense, speed=pokemon.speed,
        description=pokemon.description
    )
    db.add(db_pokemon)
    db.commit()
    db.refresh(db_pokemon)
    return db_pokemon


def get_pokemon(db: Session, pokemon_id: int) -> Optional[models.Pokemon]:
    return db.query(models.Pokemon).filter(models.Pokemon.id == pokemon_id).first()


def get_pokemon_by_name(db: Session, name: str) -> Optional[models.Pokemon]:
    return db.query(models.Pokemon).filter(models.Pokemon.name.ilike(name)).first()


def get_all_pokemon(
        db: Session, skip: int = 0, limit: int = 10,
        pokemon_type: Optional[str] = None, min_hp: Optional[int] = None,
        search: Optional[str] = None, sort_by: Optional[str] = None, order: str = "asc"
) -> tuple[List[models.Pokemon], int]:
    query = db.query(models.Pokemon)

    if pokemon_type:
        query = query.filter(or_(
            models.Pokemon.pokemon_type == pokemon_type,
            models.Pokemon.secondary_type == pokemon_type
        ))
    if min_hp:
        query = query.filter(models.Pokemon.hp >= min_hp)
    if search:
        query = query.filter(models.Pokemon.name.ilike(f"%{search}%"))

    total = query.count()

    if sort_by and hasattr(models.Pokemon, sort_by):
        col = getattr(models.Pokemon, sort_by)
        query = query.order_by(col.desc() if order == "desc" else col.asc())

    return query.offset(skip).limit(limit).all(), total


def update_pokemon(db: Session, pokemon_id: int, pokemon: schemas.PokemonUpdate):
    db_pokemon = get_pokemon(db, pokemon_id)
    if not db_pokemon:
        return None

    update_data = pokemon.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if key in ["pokemon_type", "secondary_type"] and value:
            setattr(db_pokemon, key, value.value)
        else:
            setattr(db_pokemon, key, value)

    db.commit()
    db.refresh(db_pokemon)
    return db_pokemon


def delete_pokemon(db: Session, pokemon_id: int):
    db_pokemon = get_pokemon(db, pokemon_id)
    if not db_pokemon:
        return None
    db.delete(db_pokemon)
    db.commit()
    return db_pokemon


def init_sample_data(db: Session):
    if db.query(models.Pokemon).count() > 0:
        return

    samples = [
        models.Pokemon(name="Bulbasaur", pokemon_type="grass", secondary_type="poison",
                       hp=45, attack=49, defense=49, speed=45),
        models.Pokemon(name="Charmander", pokemon_type="fire", hp=39, attack=52, defense=43, speed=65),
        models.Pokemon(name="Squirtle", pokemon_type="water", hp=44, attack=48, defense=65, speed=43),
        models.Pokemon(name="Pikachu", pokemon_type="electric", hp=35, attack=55, defense=40, speed=90),
    ]
    db.add_all(samples)
    db.commit()
