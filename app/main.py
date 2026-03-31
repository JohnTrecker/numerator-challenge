from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.v1.router import router
from app.domain.exceptions import (
    GameAlreadyFinishedError,
    GameNotFoundError,
    InvalidMoveError,
    NotPlayersTurnError,
    PlayerNotFoundError,
)

app = FastAPI(
    title="Chess API",
    description="REST API for a two-player chess game",
    version="0.1.0",
)

app.include_router(router)


@app.exception_handler(InvalidMoveError)
async def invalid_move_handler(request: Request, exc: InvalidMoveError):
    return JSONResponse(status_code=422, content={"success": False, "error": str(exc)})


@app.exception_handler(NotPlayersTurnError)
async def not_players_turn_handler(request: Request, exc: NotPlayersTurnError):
    return JSONResponse(status_code=403, content={"success": False, "error": str(exc)})


@app.exception_handler(GameNotFoundError)
async def game_not_found_handler(request: Request, exc: GameNotFoundError):
    return JSONResponse(status_code=404, content={"success": False, "error": str(exc)})


@app.exception_handler(PlayerNotFoundError)
async def player_not_found_handler(request: Request, exc: PlayerNotFoundError):
    return JSONResponse(status_code=404, content={"success": False, "error": str(exc)})


@app.exception_handler(GameAlreadyFinishedError)
async def game_finished_handler(request: Request, exc: GameAlreadyFinishedError):
    return JSONResponse(status_code=409, content={"success": False, "error": str(exc)})


@app.get("/health")
async def health():
    return {"status": "ok"}
