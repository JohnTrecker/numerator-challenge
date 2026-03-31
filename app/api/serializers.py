"""Converts domain objects to API schema models."""
from app.api.schemas.board_schemas import BoardState, SquareState
from app.api.schemas.game_schemas import GameState
from app.api.schemas.move_schemas import LegalMove, MoveRecord
from app.api.schemas.player_schemas import PlayerRead
from app.domain.enums import MoveType
from app.domain.game import Game
from app.domain.move import Move
from app.domain.position import Position


def game_to_schema(game: Game) -> GameState:
    board_dict = game.board.to_dict()
    squares = {
        sq: SquareState(
            piece_type=data["piece_type"],
            color=data["color"],
            has_moved=data["has_moved"],
        )
        for sq, data in board_dict["squares"].items()
    }

    history: list[MoveRecord] = []
    for i, move in enumerate(game.move_history):
        color = game.white_player.color if i % 2 == 0 else game.black_player.color
        history.append(
            MoveRecord(
                move_number=i + 1,
                color=color.value,
                from_square=move.from_pos.to_algebraic(),
                to_square=move.to_pos.to_algebraic(),
                move_type=move.move_type,
                promotion_piece=move.promotion_piece,
            )
        )

    return GameState(
        game_id=game.game_id,
        white_player=PlayerRead(
            player_id=game.white_player.player_id,
            username=game.white_player.username,
            color=game.white_player.color.value,
        ),
        black_player=PlayerRead(
            player_id=game.black_player.player_id,
            username=game.black_player.username,
            color=game.black_player.color.value,
        ),
        current_turn=game.current_turn,
        status=game.status,
        board=BoardState(squares=squares),
        move_history=history,
        created_at=game.created_at,
        updated_at=game.updated_at,
    )


def move_to_legal(move: Move) -> LegalMove:
    captures_square: str | None = None
    if move.move_type == MoveType.EN_PASSANT:
        # The captured pawn is on from_pos.rank, to_pos.file
        captures_square = Position(
            rank=move.from_pos.rank, file=move.to_pos.file
        ).to_algebraic()

    return LegalMove(
        to_square=move.to_pos.to_algebraic(),
        move_type=move.move_type,
        promotion_piece=move.promotion_piece,
        captures_square=captures_square,
    )
