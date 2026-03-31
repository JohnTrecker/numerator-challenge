from pydantic import BaseModel

from app.domain.enums import Color, PieceType


class SquareState(BaseModel):
    piece_type: PieceType
    color: Color
    has_moved: bool


class BoardState(BaseModel):
    squares: dict[str, SquareState]  # key = algebraic square like "e4"


class PlacePieceRequest(BaseModel):
    square: str
    piece_type: PieceType
    color: Color
