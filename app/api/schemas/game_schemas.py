from datetime import datetime

from pydantic import BaseModel

from app.api.schemas.board_schemas import BoardState
from app.api.schemas.move_schemas import MoveRecord
from app.api.schemas.player_schemas import PlayerRead
from app.domain.enums import Color, GameStatus


class GameCreate(BaseModel):
    white_player_id: str
    black_player_id: str


class GameState(BaseModel):
    game_id: str
    white_player: PlayerRead
    black_player: PlayerRead
    current_turn: Color
    status: GameStatus
    board: BoardState
    move_history: list[MoveRecord]
    created_at: datetime
    updated_at: datetime
