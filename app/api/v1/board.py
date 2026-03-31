from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas.board_schemas import BoardState, PlacePieceRequest, SquareState
from app.api.schemas.common import ApiResponse
from app.dependencies import get_game_service
from app.domain.exceptions import GameAlreadyFinishedError, GameNotFoundError
from app.services.game_service import GameService

router = APIRouter(prefix="/games/{game_id}/board", tags=["board"])


@router.get("", response_model=ApiResponse[BoardState])
def get_board(
    game_id: str,
    svc: GameService = Depends(get_game_service),
):
    try:
        game = svc.get_game(game_id)
    except GameNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    board_dict = game.board.to_dict()
    squares = {
        sq: SquareState(
            piece_type=data["piece_type"],
            color=data["color"],
            has_moved=data["has_moved"],
        )
        for sq, data in board_dict["squares"].items()
    }
    return ApiResponse.ok(BoardState(squares=squares))


@router.put("/pieces", response_model=ApiResponse[BoardState])
def place_piece(
    game_id: str,
    body: PlacePieceRequest,
    svc: GameService = Depends(get_game_service),
):
    try:
        game = svc.place_piece(game_id, body.square, body.piece_type, body.color)
    except GameNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except GameAlreadyFinishedError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    board_dict = game.board.to_dict()
    squares = {
        sq: SquareState(
            piece_type=data["piece_type"],
            color=data["color"],
            has_moved=data["has_moved"],
        )
        for sq, data in board_dict["squares"].items()
    }
    return ApiResponse.ok(BoardState(squares=squares))
