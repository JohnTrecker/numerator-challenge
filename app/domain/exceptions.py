class ChessError(Exception):
    pass


class InvalidMoveError(ChessError):
    pass


class NotPlayersTurnError(ChessError):
    pass


class GameNotFoundError(ChessError):
    pass


class PlayerNotFoundError(ChessError):
    pass


class GameAlreadyFinishedError(ChessError):
    pass


class InvalidPositionError(ChessError):
    pass


class SetupNotAllowedError(ChessError):
    pass
