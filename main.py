from fastapi import FastAPI, HTTPException, Query
from typing import Optional
from datetime import datetime
from schemas import (
    Pokemon, PokemonCreate, PokemonUpdate,
    PokemonList, PokemonType, Message
)

app = FastAPI(title="Pokemon API", version="2.0.0")

# In-memory database
POKEMON_DB: dict[int, dict] = {}
next_id = 1


def init_sample_data():
    global next_id
    samples = [
        {"name": "Bulbasaur", "pokemon_type": "grass", "secondary_type": "poison",
         "hp": 45, "attack": 49, "defense": 49, "speed": 45},
        {"name": "Charmander", "pokemon_type": "fire", "secondary_type": None,
         "hp": 39, "attack": 52, "defense": 43, "speed": 65},
        {"name": "Squirtle", "pokemon_type": "water", "secondary_type": None,
         "hp": 44, "attack": 48, "defense": 65, "speed": 43},
        {"name": "Pikachu", "pokemon_type": "electric", "secondary_type": None,
         "hp": 35, "attack": 55, "defense": 40, "speed": 90},
    ]
    for p in samples:
        now = datetime.now()
        POKEMON_DB[next_id] = {"id": next_id, **p, "description": None,
                               "created_at": now, "updated_at": now}
        next_id += 1


init_sample_data()


@app.get("/")
def root():
    return {"message": "Pokemon API v2", "docs": "/docs"}


# CREATE
@app.post("/pokemon", response_model=Pokemon, status_code=201)
def create_pokemon(pokemon: PokemonCreate):
    global next_id
    for p in POKEMON_DB.values():
        if p["name"].lower() == pokemon.name.lower():
            raise HTTPException(400, f"Pokemon '{pokemon.name}' already exists")

    now = datetime.now()
    new_pokemon = {
        "id": next_id, "name": pokemon.name,
        "pokemon_type": pokemon.pokemon_type.value,
        "secondary_type": pokemon.secondary_type.value if pokemon.secondary_type else None,
        "hp": pokemon.hp, "attack": pokemon.attack,
        "defense": pokemon.defense, "speed": pokemon.speed,
        "description": pokemon.description,
        "created_at": now, "updated_at": now
    }
    POKEMON_DB[next_id] = new_pokemon
    next_id += 1
    return new_pokemon


# READ - List
@app.get("/pokemon", response_model=PokemonList)
def get_all_pokemon(
        pokemon_type: Optional[PokemonType] = None,
        skip: int = Query(0, ge=0),
        limit: int = Query(10, ge=1, le=100),
        min_hp: Optional[int] = None,
        sort_by: Optional[str] = None,
        order: str = Query("asc", regex="^(asc|desc)$")
):
    result = list(POKEMON_DB.values())
    total = len(result)

    if pokemon_type:
        result = [p for p in result
                  if p["pokemon_type"] == pokemon_type.value
                  or p.get("secondary_type") == pokemon_type.value]

    if min_hp:
        result = [p for p in result if p["hp"] >= min_hp]

    if sort_by in ["name", "hp", "attack", "defense", "speed"]:
        result = sorted(result, key=lambda x: x[sort_by], reverse=(order == "desc"))

    paginated = result[skip: skip + limit]
    return {"total": total, "count": len(paginated), "skip": skip, "limit": limit, "pokemon": paginated}


# READ - Single
@app.get("/pokemon/{pokemon_id}", response_model=Pokemon)
def get_pokemon(pokemon_id: int):
    if pokemon_id not in POKEMON_DB:
        raise HTTPException(404, "Pokemon not found")
    return POKEMON_DB[pokemon_id]


# UPDATE
@app.put("/pokemon/{pokemon_id}", response_model=Pokemon)
def update_pokemon(pokemon_id: int, pokemon: PokemonUpdate):
    if pokemon_id not in POKEMON_DB:
        raise HTTPException(404, "Pokemon not found")

    stored = POKEMON_DB[pokemon_id]
    update_data = pokemon.model_dump(exclude_unset=True)

    if "name" in update_data:
        for pid, p in POKEMON_DB.items():
            if pid != pokemon_id and p["name"].lower() == update_data["name"].lower():
                raise HTTPException(400, f"Pokemon '{update_data['name']}' already exists")

    for key, value in update_data.items():
        if key in ["pokemon_type", "secondary_type"] and value:
            stored[key] = value.value
        else:
            stored[key] = value

    stored["updated_at"] = datetime.now()
    return stored


# DELETE
@app.delete("/pokemon/{pokemon_id}", response_model=Message)
def delete_pokemon(pokemon_id: int):
    if pokemon_id not in POKEMON_DB:
        raise HTTPException(404, "Pokemon not found")
    deleted = POKEMON_DB.pop(pokemon_id)
    return {"message": "Pokemon deleted", "detail": f"Deleted: {deleted['name']}"}
