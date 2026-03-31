from app.domain.exceptions import GameNotFoundError, InvalidMoveError
from app.domain.move import Move
from app.domain.move_generator import MoveGenerator
from app.domain.position import Position
from app.storage.base import GameRepository


class MoveService:
    def __init__(self, game_repo: GameRepository) -> None:
        self._game_repo = game_repo

    def get_legal_moves(self, game_id: str, square: str) -> list[Move]:
        game = self._get_game(game_id)
        pos = Position.from_algebraic(square)
        return MoveGenerator.legal_moves(pos, game.board, game.current_turn)

    def get_all_legal_moves(self, game_id: str) -> dict[Position, list[Move]]:
        game = self._get_game(game_id)
        return MoveGenerator.all_legal_moves(game.board, game.current_turn)

    def execute_move(
        self,
        game_id: str,
        player_id: str,
        from_square: str,
        to_square: str,
        promotion_piece_str: str | None = None,
    ):
        from app.domain.enums import MoveType, PieceType
        from app.domain.move import Move

        from app.domain.exceptions import NotPlayersTurnError

        game = self._get_game(game_id)

        if not game.is_players_turn(player_id):
            raise NotPlayersTurnError(
                f"It is {game.current_turn.value}'s turn, not player {player_id}"
            )

        from_pos = Position.from_algebraic(from_square)
        to_pos = Position.from_algebraic(to_square)

        # Find the matching legal move (handles move type and promotion resolution)
        legal = MoveGenerator.legal_moves(from_pos, game.board, game.current_turn)

        promotion_piece = None
        if promotion_piece_str:
            try:
                promotion_piece = PieceType(promotion_piece_str)
            except ValueError:
                raise InvalidMoveError(f"Invalid promotion piece: {promotion_piece_str}")

        # Filter to matching destination; if promotion, also filter by piece type
        candidates = [
            m for m in legal
            if m.to_pos == to_pos
            and (promotion_piece is None or m.promotion_piece == promotion_piece)
        ]

        if not candidates:
            raise InvalidMoveError(
                f"No legal move from {from_square} to {to_square}"
                + (f" with promotion={promotion_piece_str}" if promotion_piece_str else "")
            )

        # If multiple candidates (pawn promotion without specifying piece), default to queen
        move = candidates[0]
        if len(candidates) > 1 and promotion_piece is None:
            from app.domain.enums import PieceType
            queen_candidates = [m for m in candidates if m.promotion_piece == PieceType.QUEEN]
            if queen_candidates:
                move = queen_candidates[0]

        updated_game = game.apply_move(move, player_id)
        self._game_repo.save(updated_game)
        return updated_game, move

    def _get_game(self, game_id: str):
        game = self._game_repo.get(game_id)
        if game is None:
            raise GameNotFoundError(f"Game {game_id} not found")
        return game
