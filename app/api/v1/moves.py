from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.schemas.common import ApiResponse
from app.api.schemas.move_schemas import (
    AllLegalMovesResponse,
    LegalMovesResponse,
    MoveRecord,
    MoveRequest,
)
from app.api.schemas.game_schemas import GameState
from app.api.serializers import game_to_schema, move_to_legal
from app.dependencies import get_move_service
from app.domain.exceptions import (
    GameAlreadyFinishedError,
    GameNotFoundError,
    InvalidMoveError,
    NotPlayersTurnError,
)
from app.services.move_service import MoveService

router = APIRouter(prefix="/games/{game_id}/moves", tags=["moves"])


@router.get("/legal", response_model=ApiResponse[LegalMovesResponse | AllLegalMovesResponse])
def get_legal_moves(
    game_id: str,
    square: str | None = Query(default=None, description="Algebraic square, e.g. 'e2'"),
    svc: MoveService = Depends(get_move_service),
):
    try:
        if square:
            from app.domain.position import Position

            moves = svc.get_legal_moves(game_id, square)
            game = svc._get_game(game_id)
            pos = Position.from_algebraic(square)
            piece = game.board.piece_at(pos)
            if piece is None:
                raise HTTPException(status_code=400, detail=f"No piece at {square}")
            return ApiResponse.ok(
                LegalMovesResponse(
                    square=square,
                    piece_type=piece.piece_type,
                    color=piece.color.value,
                    legal_moves=[move_to_legal(m) for m in moves],
                )
            )
        else:
            game = svc._get_game(game_id)
            moves_by_pos = svc.get_all_legal_moves(game_id)
            return ApiResponse.ok(
                AllLegalMovesResponse(
                    color=game.current_turn.value,
                    moves_by_square={
                        pos.to_algebraic(): [move_to_legal(m) for m in mvs]
                        for pos, mvs in moves_by_pos.items()
                    },
                )
            )
    except GameNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("", response_model=ApiResponse[GameState], status_code=200)
def execute_move(
    game_id: str,
    body: MoveRequest,
    svc: MoveService = Depends(get_move_service),
):
    try:
        updated_game, _ = svc.execute_move(
            game_id=game_id,
            player_id=body.player_id,
            from_square=body.from_square,
            to_square=body.to_square,
            promotion_piece_str=body.promotion_piece.value if body.promotion_piece else None,
        )
    except GameNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except NotPlayersTurnError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except InvalidMoveError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except GameAlreadyFinishedError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return ApiResponse.ok(game_to_schema(updated_game))


@router.get("", response_model=ApiResponse[list[MoveRecord]])
def get_move_history(
    game_id: str,
    svc: MoveService = Depends(get_move_service),
):
    try:
        game = svc._get_game(game_id)
    except GameNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    history = [
        MoveRecord(
            move_number=i + 1,
            color=(game.white_player.color if i % 2 == 0 else game.black_player.color).value,
            from_square=m.from_pos.to_algebraic(),
            to_square=m.to_pos.to_algebraic(),
            move_type=m.move_type,
            promotion_piece=m.promotion_piece,
        )
        for i, m in enumerate(game.move_history)
    ]
    return ApiResponse.ok(history)
