from datetime import datetime

from pydantic import BaseModel, Field


class PlayerCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=32, pattern=r"^[a-zA-Z0-9_]+$")


class PlayerRead(BaseModel):
    player_id: str
    username: str
    color: str
