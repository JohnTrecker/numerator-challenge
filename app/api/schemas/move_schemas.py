from pydantic import BaseModel

from app.domain.enums import MoveType, PieceType


class MoveRequest(BaseModel):
    player_id: str
    from_square: str
    to_square: str
    promotion_piece: PieceType | None = None


class LegalMove(BaseModel):
    to_square: str
    move_type: MoveType
    promotion_piece: PieceType | None = None
    captures_square: str | None = None  # differs from to_square for en passant


class LegalMovesResponse(BaseModel):
    square: str
    piece_type: PieceType
    color: str
    legal_moves: list[LegalMove]


class AllLegalMovesResponse(BaseModel):
    color: str
    moves_by_square: dict[str, list[LegalMove]]


class MoveRecord(BaseModel):
    move_number: int
    color: str
    from_square: str
    to_square: str
    move_type: MoveType
    promotion_piece: PieceType | None = None
