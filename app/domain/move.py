from dataclasses import dataclass, field

from app.domain.enums import MoveType, PieceType
from app.domain.position import Position


@dataclass(frozen=True)
class Move:
    from_pos: Position
    to_pos: Position
    move_type: MoveType = MoveType.NORMAL
    promotion_piece: PieceType | None = None

    def __repr__(self) -> str:
        base = f"Move({self.from_pos.to_algebraic()}->{self.to_pos.to_algebraic()}"
        if self.move_type != MoveType.NORMAL:
            base += f", {self.move_type.value}"
        if self.promotion_piece:
            base += f", promotes={self.promotion_piece.value}"
        return base + ")"
