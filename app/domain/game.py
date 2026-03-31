from __future__ import annotations

from datetime import datetime, timezone

from app.domain.board import Board
from app.domain.check_detector import CheckDetector
from app.domain.enums import Color, GameStatus
from app.domain.exceptions import (
    GameAlreadyFinishedError,
    InvalidMoveError,
    NotPlayersTurnError,
)
from app.domain.move import Move
from app.domain.move_generator import MoveGenerator
from app.domain.player import Player
from app.domain.position import Position


class Game:
    def __init__(
        self,
        game_id: str,
        white_player: Player,
        black_player: Player,
    ) -> None:
        self.game_id = game_id
        self.white_player = white_player
        self.black_player = black_player
        self.board: Board = Board.initial_setup()
        self.current_turn: Color = Color.WHITE
        self.status: GameStatus = GameStatus.ACTIVE
        self.move_history: list[Move] = []
        self.created_at: datetime = datetime.now(tz=timezone.utc)
        self.updated_at: datetime = datetime.now(tz=timezone.utc)

    # ----------------------------------------------------------------- queries

    def current_player(self) -> Player:
        return self.white_player if self.current_turn == Color.WHITE else self.black_player

    def is_players_turn(self, player_id: str) -> bool:
        return self.current_player().player_id == player_id

    def get_legal_moves(self, pos: Position) -> list[Move]:
        return MoveGenerator.legal_moves(pos, self.board, self.current_turn)

    def get_all_legal_moves(self, color: Color) -> dict[Position, list[Move]]:
        return MoveGenerator.all_legal_moves(self.board, color)

    # --------------------------------------------------------- state transitions

    def apply_move(self, move: Move, player_id: str) -> "Game":
        if self.status not in (GameStatus.ACTIVE, GameStatus.CHECK):
            raise GameAlreadyFinishedError(f"Game {self.game_id} is already finished")

        if not self.is_players_turn(player_id):
            raise NotPlayersTurnError(
                f"It is {self.current_turn.value}'s turn, not player {player_id}"
            )

        legal = self.get_legal_moves(move.from_pos)
        if move not in legal:
            raise InvalidMoveError(
                f"Move {move} is not legal for {self.current_turn.value}"
            )

        new_board = self.board.apply_move(move)
        next_turn = self.current_turn.opponent()
        new_history = self.move_history + [move]

        new_game = self._clone()
        new_game.board = new_board
        new_game.current_turn = next_turn
        new_game.move_history = new_history
        new_game.updated_at = datetime.now(tz=timezone.utc)
        new_game.status = _compute_status(new_board, next_turn)
        return new_game

    def resign(self, player_id: str) -> "Game":
        if self.status not in (GameStatus.ACTIVE, GameStatus.CHECK):
            raise GameAlreadyFinishedError(f"Game {self.game_id} is already finished")
        new_game = self._clone()
        new_game.status = GameStatus.RESIGNED
        new_game.updated_at = datetime.now(tz=timezone.utc)
        return new_game

    def place_piece(self, pos: Position, piece) -> "Game":
        if self.status not in (GameStatus.WAITING,):
            raise GameAlreadyFinishedError(
                "Piece placement is only allowed before the game starts (status=waiting)"
            )
        new_game = self._clone()
        new_game.board = self.board.place_piece(pos, piece)
        new_game.updated_at = datetime.now(tz=timezone.utc)
        return new_game

    def to_dict(self) -> dict:
        return {
            "game_id": self.game_id,
            "white_player": self.white_player.to_dict(),
            "black_player": self.black_player.to_dict(),
            "current_turn": self.current_turn.value,
            "status": self.status.value,
            "board": self.board.to_dict(),
            "move_history": [
                {
                    "from": m.from_pos.to_algebraic(),
                    "to": m.to_pos.to_algebraic(),
                    "move_type": m.move_type.value,
                    "promotion_piece": m.promotion_piece.value if m.promotion_piece else None,
                }
                for m in self.move_history
            ],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def _clone(self) -> "Game":
        new_game = object.__new__(Game)
        new_game.game_id = self.game_id
        new_game.white_player = self.white_player
        new_game.black_player = self.black_player
        new_game.board = self.board
        new_game.current_turn = self.current_turn
        new_game.status = self.status
        new_game.move_history = list(self.move_history)
        new_game.created_at = self.created_at
        new_game.updated_at = self.updated_at
        return new_game


def _compute_status(board: Board, color_to_move: Color) -> GameStatus:
    if CheckDetector.is_checkmate(board, color_to_move):
        return GameStatus.CHECKMATE
    if CheckDetector.is_stalemate(board, color_to_move):
        return GameStatus.STALEMATE
    if CheckDetector.is_in_check(board, color_to_move):
        return GameStatus.CHECK
    return GameStatus.ACTIVE
