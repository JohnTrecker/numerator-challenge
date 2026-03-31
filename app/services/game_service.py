import uuid

from app.domain.enums import Color, GameStatus, PieceType
from app.domain.exceptions import GameNotFoundError, PlayerNotFoundError
from app.domain.game import Game
from app.domain.player import Player
from app.domain.position import Position
from app.storage.base import GameRepository, PlayerRepository


class GameService:
    def __init__(
        self,
        game_repo: GameRepository,
        player_repo: PlayerRepository,
    ) -> None:
        self._game_repo = game_repo
        self._player_repo = player_repo

    def create_player(self, username: str) -> Player:
        existing = self._player_repo.get_by_username(username)
        if existing:
            return existing
        player = Player(
            player_id=str(uuid.uuid4()),
            username=username,
            color=Color.WHITE,  # color assigned when joining a game
        )
        self._player_repo.save(player)
        return player

    def get_player(self, player_id: str) -> Player:
        player = self._player_repo.get(player_id)
        if player is None:
            raise PlayerNotFoundError(f"Player {player_id} not found")
        return player

    def list_players(self) -> list[Player]:
        return self._player_repo.list_all()

    def create_game(self, white_player_id: str, black_player_id: str) -> Game:
        white = self._player_repo.get(white_player_id)
        if white is None:
            raise PlayerNotFoundError(f"Player {white_player_id} not found")
        black = self._player_repo.get(black_player_id)
        if black is None:
            raise PlayerNotFoundError(f"Player {black_player_id} not found")

        white_player = Player(white.player_id, white.username, Color.WHITE)
        black_player = Player(black.player_id, black.username, Color.BLACK)

        game = Game(
            game_id=str(uuid.uuid4()),
            white_player=white_player,
            black_player=black_player,
        )
        self._game_repo.save(game)
        return game

    def get_game(self, game_id: str) -> Game:
        game = self._game_repo.get(game_id)
        if game is None:
            raise GameNotFoundError(f"Game {game_id} not found")
        return game

    def list_games(self) -> list[Game]:
        return self._game_repo.list_all()

    def resign(self, game_id: str, player_id: str) -> Game:
        game = self.get_game(game_id)
        updated = game.resign(player_id)
        self._game_repo.save(updated)
        return updated

    def place_piece(
        self,
        game_id: str,
        square: str,
        piece_type: PieceType,
        color: Color,
    ) -> Game:
        from app.domain.pieces import Bishop, King, Knight, Pawn, Queen, Rook

        piece_map = {
            PieceType.PAWN: Pawn,
            PieceType.KNIGHT: Knight,
            PieceType.BISHOP: Bishop,
            PieceType.ROOK: Rook,
            PieceType.QUEEN: Queen,
            PieceType.KING: King,
        }
        game = self.get_game(game_id)
        pos = Position.from_algebraic(square)
        piece = piece_map[piece_type](color)
        updated = game.place_piece(pos, piece)
        self._game_repo.save(updated)
        return updated
