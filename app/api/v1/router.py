from fastapi import APIRouter

from app.api.v1 import board, games, moves, players

router = APIRouter(prefix="/api/v1")
router.include_router(players.router)
router.include_router(games.router)
router.include_router(moves.router)
router.include_router(board.router)
