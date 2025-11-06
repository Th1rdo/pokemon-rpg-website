# app/pokeapi.py
from typing import Dict, Any, List, Optional
import httpx
from cachetools import TTLCache
from functools import lru_cache

BASE = "https://pokeapi.co/api/v2"
# cache each Pokémon for 6 hours; tweak as you like
_cache = TTLCache(maxsize=1500, ttl=6*60*60)

def _normalize_pokemon(d: Dict[str, Any]) -> Dict[str, Any]:
    # Official artwork (PNG); Dream World (SVG) also available
    sprites = d.get("sprites", {})
    other = sprites.get("other", {}) if sprites else {}
    artwork = (other.get("official-artwork") or {}).get("front_default")
    dream_world = (other.get("dream_world") or {}).get("front_default")

    return {
        "id": d["id"],
        "name": d["name"].capitalize(),
        "types": [t["type"]["name"].capitalize() for t in d["types"]],
        "height": d["height"],    # decimeters
        "weight": d["weight"],    # hectograms
        "stats": {s["stat"]["name"]: s["base_stat"] for s in d["stats"]},
        "abilities": [a["ability"]["name"].replace("-", " ").title() for a in d["abilities"]],
        "sprite": sprites.get("front_default") or artwork or dream_world,
        "artwork": artwork,
    }

async def get_pokemon(name_or_id: str | int) -> Dict[str, Any]:
    key = str(name_or_id).lower()
    if key in _cache:
        return _cache[key]

    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(f"{BASE}/pokemon/{key}")
        r.raise_for_status()
        data = _normalize_pokemon(r.json())
        _cache[key] = data
        _cache[str(data["id"])] = data
        _cache[data["name"].lower()] = data
        return data

@lru_cache(maxsize=1)
def get_all_names_sync() -> List[Dict[str, str]]:
    # Call once at startup; list is stable.
    import requests
    r = requests.get(f"{BASE}/pokemon?limit=20000")
    r.raise_for_status()
    results = r.json()["results"]
    # [{'name': 'bulbasaur','url': '...'}, ...]  -> keep id too
    def id_from_url(u: str) -> int:
        return int(u.rstrip("/").split("/")[-1])
    return [{"id": id_from_url(x["url"]), "name": x["name"].capitalize()} for x in results]