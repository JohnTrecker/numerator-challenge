from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas.common import ApiResponse
from app.api.schemas.player_schemas import PlayerCreate, PlayerRead
from app.dependencies import get_game_service
from app.services.game_service import GameService

router = APIRouter(prefix="/players", tags=["players"])


@router.post("", response_model=ApiResponse[PlayerRead], status_code=201)
def create_player(
    body: PlayerCreate,
    svc: GameService = Depends(get_game_service),
):
    player = svc.create_player(body.username)
    return ApiResponse.ok(
        PlayerRead(
            player_id=player.player_id,
            username=player.username,
            color=player.color.value,
        )
    )


@router.get("/{player_id}", response_model=ApiResponse[PlayerRead])
def get_player(
    player_id: str,
    svc: GameService = Depends(get_game_service),
):
    from app.domain.exceptions import PlayerNotFoundError

    try:
        player = svc.get_player(player_id)
    except PlayerNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return ApiResponse.ok(
        PlayerRead(
            player_id=player.player_id,
            username=player.username,
            color=player.color.value,
        )
    )
