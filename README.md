# Chess API

A REST API for a two-player chess game built with FastAPI. Supports turn-taking, legal move generation, check/checkmate/stalemate detection, castling, en passant, and pawn promotion.

---

## Quickstart

**Requirements**: Python 3.11+, Node 18+, [uv](https://github.com/astral-sh/uv)

### Backend (FastAPI)

```bash
# Create virtual environment and install dependencies
uv venv .venv
uv pip install -e ".[dev]"

# Start the API server
.venv/bin/uvicorn app.main:app --reload
```

API available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

### Frontend (React)

In a second terminal:

```bash
cd ui
npm install
npm run dev
```

UI available at `http://localhost:3000`. The dev server proxies `/api` requests to the backend automatically.

---

## Running Tests

```bash
.venv/bin/python -m pytest tests/
```

Coverage is enforced at 100%.

---

## Example Game Flow

```bash
# 1. Register two players
curl -X POST http://localhost:8000/api/v1/players -H "Content-Type: application/json" \
  -d '{"username": "Alice"}'
curl -X POST http://localhost:8000/api/v1/players -H "Content-Type: application/json" \
  -d '{"username": "Bob"}'

# 2. Create a game (use player IDs from above)
curl -X POST http://localhost:8000/api/v1/games -H "Content-Type: application/json" \
  -d '{"white_player_id": "<white-id>", "black_player_id": "<black-id>"}'

# 3. Get legal moves for a square
curl http://localhost:8000/api/v1/games/<game-id>/moves/legal?square=e2

# 4. Make a move
curl -X POST http://localhost:8000/api/v1/games/<game-id>/moves \
  -H "Content-Type: application/json" \
  -d '{"player_id": "<white-id>", "from_square": "e2", "to_square": "e4"}'
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/players` | Register a player |
| GET | `/api/v1/players/{id}` | Get player by ID |
| POST | `/api/v1/games` | Create a new game |
| GET | `/api/v1/games` | List all games |
| GET | `/api/v1/games/{id}` | Get full game state |
| DELETE | `/api/v1/games/{id}?player_id=...` | Resign a game |
| GET | `/api/v1/games/{id}/board` | Get current board state |
| PUT | `/api/v1/games/{id}/board/pieces` | Place a piece (setup mode only) |
| GET | `/api/v1/games/{id}/moves/legal?square=e2` | Legal moves for a square |
| GET | `/api/v1/games/{id}/moves/legal` | All legal moves for current player |
| POST | `/api/v1/games/{id}/moves` | Execute a move |
| GET | `/api/v1/games/{id}/moves` | Move history |

---

## File Structure

```
chess-api/
├── pyproject.toml              # Project metadata and dependencies
├── app/
│   ├── main.py                 # FastAPI app factory and exception handlers
│   ├── config.py               # Settings
│   ├── dependencies.py         # Dependency injection (swap memory -> SQLite here)
│   │
│   ├── domain/                 # Pure game logic — no framework dependencies
│   │   ├── enums.py            # Color, PieceType, GameStatus, MoveType
│   │   ├── position.py         # Position value object (rank/file, algebraic notation)
│   │   ├── move.py             # Move value object
│   │   ├── board.py            # Board — immutable-style, apply_move returns new Board
│   │   ├── player.py           # Player identity
│   │   ├── game.py             # Game state machine (orchestrates moves, status)
│   │   ├── move_generator.py   # Legal move generation (filters for self-check)
│   │   ├── check_detector.py   # is_in_check, is_checkmate, is_stalemate
│   │   └── pieces/
│   │       ├── piece.py        # Piece abstract base class
│   │       ├── pawn.py         # Forward/diagonal/en passant/promotion moves
│   │       ├── knight.py       # L-shaped jumps
│   │       ├── bishop.py       # Diagonal rays
│   │       ├── rook.py         # Orthogonal rays
│   │       ├── queen.py        # All 8 directions
│   │       └── king.py         # One step + castling
│   │
│   ├── storage/                # Repository pattern — swap backends here
│   │   ├── base.py             # GameRepository / PlayerRepository ABCs
│   │   ├── memory/             # In-memory dict implementations (default)
│   │   └── sqlite/             # SQLite implementations (drop-in replacement)
│   │
│   ├── services/               # Application layer — coordinates domain + storage
│   │   ├── game_service.py     # Player/game CRUD, piece placement, resign
│   │   └── move_service.py     # Legal move queries, move execution
│   │
│   └── api/
│       ├── serializers.py      # Domain objects -> Pydantic response schemas
│       ├── schemas/            # Pydantic request/response models
│       └── v1/                 # Route handlers (players, games, moves, board)
│
├── tests/
│   ├── unit/
│   │   ├── domain/             # Tests for pieces, board, game logic, check detection
│   │   └── services/           # Tests for game and move services
│   └── integration/            # End-to-end API tests via TestClient
│
└── ui/                         # React frontend
    ├── vite.config.js          # Dev server with /api proxy to localhost:8000
    ├── src/
    │   ├── App.jsx             # Root — setup screen vs. game view
    │   ├── api/chess.js        # Typed fetch wrappers for every API endpoint
    │   └── components/
    │       ├── Board.jsx       # 8x8 grid with rank/file labels, flip support
    │       ├── Square.jsx      # Single square — highlights selected/legal targets
    │       ├── Piece.jsx       # Circular token with P N B R Q K letter
    │       ├── GameSetup.jsx   # Enter player names, create game
    │       ├── GameView.jsx    # Main game: click to select, click to move
    │       ├── MoveHistory.jsx # Scrollable two-column move list
    │       └── PromotionDialog.jsx  # Modal piece picker on pawn promotion
    └── dist/                   # Production build output (npm run build)
```

### Switching to SQLite

Storage is behind a repository interface. To switch from in-memory to SQLite, implement `SqliteGameRepository` and `SqlitePlayerRepository` in `app/storage/sqlite/`, then update two lines in `app/dependencies.py`:

```python
# Before
_game_repo: GameRepository = InMemoryGameRepository()
_player_repo: PlayerRepository = InMemoryPlayerRepository()

# After
_game_repo: GameRepository = SqliteGameRepository(engine)
_player_repo: PlayerRepository = SqlitePlayerRepository(engine)
```

No other code changes required.
