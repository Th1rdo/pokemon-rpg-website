# app/models.py
from sqlmodel import SQLModel, Field
from typing import Optional, Dict, List

class TeamMember(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user: str
    poke_id: int
    name: str
    sprite_url: Optional[str] = None
    types_csv: str = ""      # store "Fire,Flying"
    hp: int = 0
    attack: int = 0
    defense: int = 0
    sp_atk: int = 0
    sp_def: int = 0
    speed: int = 0

    @property
    def types(self) -> List[str]:
        return [t for t in self.types_csv.split(",") if t]