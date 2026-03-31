from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas.common import ApiResponse
from app.api.schemas.game_schemas import GameCreate, GameState
from app.api.serializers import game_to_schema
from app.dependencies import get_game_service
from app.domain.exceptions import GameAlreadyFinishedError, GameNotFoundError, PlayerNotFoundError
from app.services.game_service import GameService

router = APIRouter(prefix="/games", tags=["games"])


@router.post("", response_model=ApiResponse[GameState], status_code=201)
def create_game(
    body: GameCreate,
    svc: GameService = Depends(get_game_service),
):
    try:
        game = svc.create_game(body.white_player_id, body.black_player_id)
    except PlayerNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return ApiResponse.ok(game_to_schema(game))


@router.get("", response_model=ApiResponse[list[GameState]])
def list_games(svc: GameService = Depends(get_game_service)):
    games = svc.list_games()
    return ApiResponse.ok([game_to_schema(g) for g in games])


@router.get("/{game_id}", response_model=ApiResponse[GameState])
def get_game(
    game_id: str,
    svc: GameService = Depends(get_game_service),
):
    try:
        game = svc.get_game(game_id)
    except GameNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return ApiResponse.ok(game_to_schema(game))


@router.delete("/{game_id}", response_model=ApiResponse[GameState])
def resign_game(
    game_id: str,
    player_id: str,
    svc: GameService = Depends(get_game_service),
):
    try:
        game = svc.resign(game_id, player_id)
    except GameNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except GameAlreadyFinishedError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return ApiResponse.ok(game_to_schema(game))
