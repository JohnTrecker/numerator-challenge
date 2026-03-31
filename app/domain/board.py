from __future__ import annotations

from copy import copy

from app.domain.enums import Color, MoveType, PieceType
from app.domain.move import Move
from app.domain.position import Position


class Board:
    """
    Immutable-style board: apply_move() returns a new Board instance.
    Internally stores an 8x8 grid as dict[Position, Piece | None].
    """

    def __init__(self) -> None:
        from app.domain.pieces import (
            Bishop, King, Knight, Pawn, Queen, Rook,
        )
        self._squares: dict[Position, object] = {}  # Position -> Piece
        self.en_passant_target: Position | None = None

    @classmethod
    def initial_setup(cls) -> "Board":
        from app.domain.pieces import (
            Bishop, King, Knight, Pawn, Queen, Rook,
        )

        board = cls()
        squares: dict[Position, object] = {}

        back_rank_types = [
            (1, Rook), (2, Knight), (3, Bishop), (4, Queen),
            (5, King), (6, Bishop), (7, Knight), (8, Rook),
        ]

        for file, piece_cls in back_rank_types:
            pos_w = Position(rank=1, file=file)
            pos_b = Position(rank=8, file=file)
            squares[pos_w] = piece_cls(Color.WHITE)
            squares[pos_b] = piece_cls(Color.BLACK)

        for file in range(1, 9):
            squares[Position(rank=2, file=file)] = Pawn(Color.WHITE)
            squares[Position(rank=7, file=file)] = Pawn(Color.BLACK)

        board._squares = squares
        return board

    @classmethod
    def empty(cls) -> "Board":
        return cls()

    # ------------------------------------------------------------------ queries

    def piece_at(self, pos: Position):
        return self._squares.get(pos)

    def is_empty(self, pos: Position) -> bool:
        return pos not in self._squares

    def is_occupied_by(self, pos: Position, color: Color) -> bool:
        piece = self._squares.get(pos)
        return piece is not None and piece.color == color

    def find_king(self, color: Color) -> Position:
        for pos, piece in self._squares.items():
            if piece is not None and piece.piece_type == PieceType.KING and piece.color == color:
                return pos
        raise ValueError(f"No {color.value} king on the board")

    def all_pieces(self, color: Color) -> list[tuple[Position, object]]:
        return [
            (pos, piece)
            for pos, piece in self._squares.items()
            if piece is not None and piece.color == color
        ]

    def is_rook_unmoved(self, pos: Position, color: Color) -> bool:
        piece = self._squares.get(pos)
        return (
            piece is not None
            and piece.piece_type == PieceType.ROOK
            and piece.color == color
            and not piece.has_moved
        )

    # --------------------------------------------------------------- mutations

    def place_piece(self, pos: Position, piece) -> "Board":
        new_board = self._clone()
        new_board._squares[pos] = piece
        return new_board

    def remove_piece(self, pos: Position) -> "Board":
        new_board = self._clone()
        new_board._squares.pop(pos, None)
        return new_board

    def apply_move(self, move: Move) -> "Board":
        piece = self._squares.get(move.from_pos)
        if piece is None:
            raise ValueError(f"No piece at {move.from_pos.to_algebraic()}")

        new_squares = dict(self._squares)
        new_ep_target: Position | None = None

        moved_piece = piece.with_moved()

        if move.move_type in (MoveType.PROMOTION, MoveType.PROMOTION_CAPTURE):
            from app.domain.pieces import Bishop, Knight, Queen, Rook
            promo_map = {
                PieceType.QUEEN: Queen,
                PieceType.ROOK: Rook,
                PieceType.BISHOP: Bishop,
                PieceType.KNIGHT: Knight,
            }
            promo_cls = promo_map[move.promotion_piece]
            moved_piece = promo_cls(piece.color, has_moved=True)

        elif move.move_type == MoveType.CASTLE_KINGSIDE:
            rook_from = Position(rank=move.from_pos.rank, file=8)
            rook_to = Position(rank=move.from_pos.rank, file=6)
            rook = new_squares.pop(rook_from)
            new_squares[rook_to] = rook.with_moved()

        elif move.move_type == MoveType.CASTLE_QUEENSIDE:
            rook_from = Position(rank=move.from_pos.rank, file=1)
            rook_to = Position(rank=move.from_pos.rank, file=4)
            rook = new_squares.pop(rook_from)
            new_squares[rook_to] = rook.with_moved()

        elif move.move_type == MoveType.EN_PASSANT:
            # Remove the captured pawn (same file as to_pos, same rank as from_pos)
            captured_pawn_pos = Position(rank=move.from_pos.rank, file=move.to_pos.file)
            new_squares.pop(captured_pawn_pos, None)

        # Track en passant target for double pawn push
        if (
            piece.piece_type == PieceType.PAWN
            and abs(move.to_pos.rank - move.from_pos.rank) == 2
        ):
            ep_rank = (move.from_pos.rank + move.to_pos.rank) // 2
            new_ep_target = Position(rank=ep_rank, file=move.from_pos.file)

        # Move the piece
        new_squares.pop(move.from_pos)
        new_squares[move.to_pos] = moved_piece

        new_board = Board.empty()
        new_board._squares = new_squares
        new_board.en_passant_target = new_ep_target
        return new_board

    def to_dict(self) -> dict:
        squares: dict[str, dict] = {}
        for pos, piece in self._squares.items():
            if piece is not None:
                squares[pos.to_algebraic()] = piece.to_dict()
        return {"squares": squares}

    def _clone(self) -> "Board":
        new_board = Board.empty()
        new_board._squares = dict(self._squares)
        new_board.en_passant_target = self.en_passant_target
        return new_board
